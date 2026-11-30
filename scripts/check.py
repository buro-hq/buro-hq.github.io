#!/usr/bin/env python3
"""Check generated pages, local links, metadata and evidence values without network access."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import csv
import io
import json
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
META=json.loads((ROOT/'pages.json').read_text())
class Document(HTMLParser):
    def __init__(self,text):
        super().__init__();self.ids=[];self.links=[];self.h1=0;self.meta={};self.canonical=[];self.lang=None;self.title='';self.in_title=False;self.in_json=False;self.json_text='';self.schemas=[];self.rows=[]
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if attrs.get('id'):self.ids.append(attrs['id'])
        if tag=='html':self.lang=attrs.get('lang')
        if tag=='h1':self.h1+=1
        if tag=='title':self.in_title=True
        if tag=='meta':self.meta[attrs.get('name') or attrs.get('property')]=attrs.get('content')
        if tag=='link' and attrs.get('rel')=='canonical':self.canonical.append(attrs.get('href'))
        if tag=='script' and attrs.get('type')=='application/ld+json':self.in_json=True;self.json_text=''
        for field in ['href','src']:
            if attrs.get(field):self.links.append(attrs[field])
        if tag=='tr' and 'benchmark-observation' in attrs.get('class','').split():self.rows.append(attrs)
    def handle_endtag(self,tag):
        if tag=='title':self.in_title=False
        if tag=='script' and self.in_json:
            self.schemas.extend(json.loads(self.json_text));self.in_json=False
    def handle_data(self,data):
        if self.in_title:self.title+=data
        if self.in_json:self.json_text+=data

pages={}
for page in META['pages']:
    file=ROOT/page['slug']/'index.html';doc=Document(file.read_text());pages[file.resolve()]=doc
    assert doc.lang=='en',file
    assert doc.h1==1,(file,'H1 count',doc.h1)
    assert len(doc.ids)==len(set(doc.ids)),(file,'Duplicate IDs')
    canonical=META['origin']+'/'+(page['slug']+'/' if page['slug'] else '')
    assert doc.canonical==[canonical],(file,'Canonical')
    assert doc.title==page['title'],(file,'Title')
    assert doc.meta['description']==page['description'],(file,'Description')
    assert doc.meta['og:url']==canonical,(file,'Open Graph URL')
    assert doc.meta['twitter:card']=='summary_large_image'
    assert len(doc.schemas)==(2 if page['slug'] else 1)
    if page['slug']:
        crumbs=next(s for s in doc.schemas if s['@type']=='BreadcrumbList')['itemListElement']
        assert [r['position'] for r in crumbs]==[1,2]
        assert crumbs[-1]['item']==canonical
    assert 'noindex' not in doc.meta.get('robots','')
assert len({doc.title for doc in pages.values()})==len(pages),'Repeated titles'
assert len({doc.meta['description'] for doc in pages.values()})==len(pages),'Repeated descriptions'

for file,doc in pages.items():
    for link in doc.links:
        parts=urlsplit(link)
        if parts.scheme or parts.netloc:continue
        target=(ROOT/parts.path.lstrip('/')) if parts.path.startswith('/') else (file.parent/parts.path)
        if not parts.path:target=file
        if target.is_dir():target/= 'index.html'
        target=target.resolve()
        assert target.is_relative_to(ROOT),(file,'Outside root',link)
        assert target.exists(),(file,'Broken link',link)
        if parts.fragment and target.suffix=='.html':
            other=pages.get(target) or Document(target.read_text())
            assert unquote(parts.fragment) in other.ids,(file,'Missing anchor',link)

sitemap=ET.parse(ROOT/'sitemap.xml').getroot()
urls={u.find('{*}loc').text:u.find('{*}lastmod').text for u in sitemap}
assert urls=={META['origin']+'/'+(p['slug']+'/' if p['slug'] else ''):p['updated'] for p in META['pages']}
assert 'Sitemap: '+META['origin']+'/sitemap.xml' in (ROOT/'robots.txt').read_text()
evidence=json.loads((ROOT/'data/product-validation.json').read_text())
rows=pages[(ROOT/'benchmarks/index.html').resolve()].rows
assert len(rows)==len(evidence['cases'])
for row in evidence['cases']:
    phase='baseline' if row['variant']=='baseline' else 'followup'
    matches=[r for r in rows if r['data-case']==row['case'] and r['data-profile']==row['profile'] and r['data-phase']==phase]
    assert len(matches)==1
    assert float(matches[0]['data-run'])==row['wholeRunSeconds']
    assert float(matches[0]['data-total'])==row['setupRunAndAutomatedAcceptanceSeconds']
    assert matches[0]['data-accepted']==str(row['sourceAccepted'] and row['checksAccepted']).lower()
exports=list(csv.DictReader(io.StringIO((ROOT/'data/task-results.csv').read_text())))
assert len(exports)==len(rows)
assert all(r['derived_off_peak_usd']=='' for r in exports if r['profile']=='native')
print(f'Checked {len(pages)} pages: links, anchors, metadata, JSON-LD, sitemap and {len(rows)} evidence rows.')
