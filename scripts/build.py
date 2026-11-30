#!/usr/bin/env python3
"""Build the shared shell and evidence blocks around editable static HTML articles."""
import csv
import hashlib
import html
import io
import json
import math
from datetime import date
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
META = json.loads((ROOT / 'pages.json').read_text())
PAGES = META['pages']
ORIGIN = META['origin']
ESC = lambda value: html.escape(str(value), quote=True)
PUBLIC = 'https://github.com/buro-hq/buro/blob/' + META['sourceRevision'] + '/'
EVIDENCE_BYTES = (ROOT / 'data/product-validation.json').read_bytes()
PROVENANCE = json.loads((ROOT / 'data/provenance.json').read_text())
if hashlib.sha256(EVIDENCE_BYTES).hexdigest() != PROVENANCE['sha256']:
    raise SystemExit('Evidence hash mismatch. Update the data and provenance together from a reviewed public report.')
EVIDENCE = json.loads(EVIDENCE_BYTES)
CASE_LABEL = {'issueboard': 'Issue search', 'notebox': 'CSV export', 'pocketshop': 'Catalog API + UI'}
PROFILE_LABEL = {'flash': 'DeepSeek Flash', 'native': 'Native Codex in Buro'}


PILOT_BYTES = (ROOT / 'data/real-project-pilot.json').read_bytes()
PILOT_PROVENANCE = json.loads((ROOT / 'data/real-project-provenance.json').read_text())
if hashlib.sha256(PILOT_BYTES).hexdigest() != PILOT_PROVENANCE['sha256']:
    raise SystemExit('Real-project evidence hash mismatch.')
PILOT = json.loads(PILOT_BYTES)
BRIEF_BYTES = (ROOT / 'data/brief-task-pilot.json').read_bytes()
BRIEF_PROVENANCE = json.loads((ROOT / 'data/brief-task-provenance.json').read_text())
if hashlib.sha256(BRIEF_BYTES).hexdigest() != BRIEF_PROVENANCE['sha256']:
    raise SystemExit('Brief-task evidence hash mismatch.')
BRIEF = json.loads(BRIEF_BYTES)
BRIEF_REPORT = BRIEF_PROVENANCE['repository'] + '/blob/' + BRIEF_PROVENANCE['revision'] + '/docs/BRIEF-TASK-PILOT-2026-11-30.md'
PILOT_REPORT = PILOT_PROVENANCE['repository'] + '/blob/' + PILOT_PROVENANCE['revision'] + '/docs/REAL-PROJECT-PILOT-2026-11-30.md'

def pilot_metrics():
    implementation = PILOT['phases']['implementation']
    return f'''<div class="pilot-metrics"><div><strong>{implementation['runSeconds']:.1f}s</strong><span>Implementation run</span></div><div><strong>{len(PILOT['acceptance']['changedFiles'])} files</strong><span>Code, tests and docs</span></div><div><strong>{PILOT['acceptance']['unitTests']['candidate']} tests</strong><span>{PILOT['acceptance']['unitTests']['new']} added by the agent</span></div><div><strong>${PILOT['totals']['offPeakEstimateUsd']:.4f}</strong><span>Research + implementation estimate</span></div></div>'''

def pilot_content():
    return f'''<section class="section wrap real-pilot" id="real-project"><div class="section-heading"><p class="eyebrow">REAL PROJECT · 30 NOV 2026</p><h2>SRT export<br><span class="serif">in an Electron app.</span></h2><p>DeepSeek Flash added subtitle export to a copy of <a href="{PILOT['project']['repository']}">Gimme Transcript</a>: a formatter, an export menu item, typed IPC, save-dialog filters, tests and documentation.</p></div>{pilot_metrics()}<div class="pilot-outcome"><div><span class="pilot-pass">Code and checks passed</span><h3>Single-session subtitle export.</h3><p>We started with read-only project research, reviewed the notes and saved them as context. Flash then changed seven files in an isolated worktree. We checked the result and applied it to the project copy through Buro.</p><ul><li>Twelve independent formatter cases passed.</li><li>Electron checks covered SRT output, cancellation and existing MD/TXT exports.</li><li>No manual corrections to the returned implementation.</li></ul><p class="pilot-caveat">The original project was unchanged. The native save-dialog response and media-permission checks were stubbed; the UI, IPC and file writing ran for real.</p><a class="text-link" href="{PILOT_REPORT}">Read the task, checks and report caveats ↗</a></div><figure><a href="/assets/screenshots/subtitle-export.png" target="_blank" rel="noopener" aria-label="Open full-size screenshot of SRT export in Gimme Transcript"><img src="/assets/screenshots/subtitle-export-detail.png" alt="Gimme Transcript's real Export menu with Markdown, plain text and the new SubRip option" width="1100" height="280" loading="lazy" decoding="async"></a><figcaption>Detail of the real Export menu. A seeded transcript was used; open the image for the full screen.</figcaption></figure></div><p class="pilot-timing">Implementation: {PILOT['phases']['implementation']['physicalRequests']} requests. Research: {PILOT['phases']['research']['runSeconds']:.1f}s and {PILOT['phases']['research']['physicalRequests']} requests. Run times exclude setup, host checks and human review. Combined estimates: ${PILOT['totals']['offPeakEstimateUsd']:.4f} off-peak / ${PILOT['totals']['peakEstimateUsd']:.4f} peak at rates checked 30 November 2026, not a provider invoice. One detailed task does not establish general reliability.</p><div class="pilot-followup"><strong>Another task, from a short description</strong><p>Flash fixed lookalike-domain classification in a different project: {len(BRIEF['acceptance']['changedFiles'])} files, {BRIEF['acceptance']['candidateTests']} tests and {BRIEF['acceptance']['independentBehaviorCases']} independent behavior cases passed. The run took {BRIEF['runSeconds']:.1f}s, with a dated ${BRIEF['offPeakEstimateUsd']:.4f} off-peak estimate. <a href="{BRIEF_REPORT}">Read the task, environment workaround and discovered budget-input bug ↗</a>.</p></div></section>'''

def url(page):
    return ORIGIN + '/' + (page['slug'] + '/' if page['slug'] else '')

def nav(current):
    links = ''.join(f'<a href="/{p["slug"]}/"' + (' aria-current="page"' if p['slug'] == current else '') + f'>{p["label"]}</a>' for p in PAGES if p['slug'])
    return f'''<header class="header wrap"><a href="/" class="brand" aria-label="Buro home"><img src="/assets/logo.svg" alt="Buro" width="116" height="49"></a><button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav">Menu</button><nav id="site-nav" class="site-nav" aria-label="Main navigation">{links}</nav><a class="nav-source" href="https://github.com/buro-hq/buro">GitHub <span aria-hidden="true">↗</span></a></header>'''

def footer():
    links = ''.join(f'<a href="/{p["slug"]}/">{p["label"]}</a>' for p in PAGES if p['slug'])
    return f'''<footer class="footer wrap"><div><a href="/" class="brand" aria-label="Buro home"><img src="/assets/logo.svg" alt="Buro" width="105" height="44"></a><p>A local workspace for coding agents.</p></div><div class="footer-links">{links}<a href="https://github.com/buro-hq/buro">Source</a></div><span class="small">© 2026 Buro · MIT</span></footer>'''

def head(page):
    schema = [{'@context': 'https://schema.org', '@type': 'WebSite' if not page['slug'] else 'WebPage', '@id': url(page) + ('#webpage' if page['slug'] else '#website'), 'url': url(page), 'name': page['title'], 'description': page['description'], 'inLanguage': 'en'}]
    if page['slug']:
        schema[0]['dateModified'] = page['updated']
        schema[0]['isPartOf'] = {'@id': ORIGIN + '/#website'}
        schema.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Buro', 'item': ORIGIN + '/'}, {'@type': 'ListItem', 'position': 2, 'name': page['label'], 'item': url(page)}]})
    ld = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#3e60b4"><title>{ESC(page['title'])}</title><meta name="description" content="{ESC(page['description'])}"><link rel="canonical" href="{url(page)}"><meta property="og:type" content="website"><meta property="og:url" content="{url(page)}"><meta property="og:title" content="{ESC(page['title'])}"><meta property="og:description" content="{ESC(page['description'])}"><meta property="og:image" content="{ORIGIN}/assets/social.png"><meta property="og:image:alt" content="Buro: a workspace for coding agents"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/docs.css"><script src="/script.js" defer></script><script type="application/ld+json">{ld}</script></head><body class="{'home-page' if not page['slug'] else 'article-page'}"><a class="skip" href="#main">Skip to content</a>'''

def source_link(page):
    return PUBLIC + page['source']

def sidebar(page):
    links = ''.join(f'<a href="#{id}">{label}</a>' for id, label in page['toc'])
    return f'<aside class="doc-sidebar"><nav aria-label="On this page"><span class="mono">ON THIS PAGE</span>{links}</nav><a class="sidebar-source" href="{source_link(page)}">Read the source <span aria-hidden="true">↗</span></a></aside>'

def related(page):
    cards = []
    for slug in page['related']:
        target = next(p for p in PAGES if p['slug'] == slug)
        cards.append(f'<a href="/{slug}/"><span>{target["label"]}</span><p>{ESC(target["description"])}</p><span class="related-arrow" aria-hidden="true">↗</span></a>')
    return '<section class="related-pages wrap" aria-labelledby="next-reading"><h2 id="next-reading">Related guides</h2><div>' + ''.join(cards) + '</div></section>'

def money(value):
    return 'Unknown' if value is None else '$' + f'{value:.5f}'

def evidence_blocks():
    rows = EVIDENCE['cases']
    max_time = math.ceil(max(r['setupRunAndAutomatedAcceptanceSeconds'] for r in rows) / 50) * 50
    observed_count = len(rows)
    accepted_count = sum(r['sourceAccepted'] and r['checksAccepted'] for r in rows)
    flash_requests = sum(r['physicalRequests'] or 0 for r in rows if r['profile'] == 'flash')
    chart = []
    table = []
    csv_file = io.StringIO(newline='')
    writer = csv.writer(csv_file, lineterminator="\n")
    writer.writerow(['case', 'profile', 'variant', 'source_accepted', 'checks_accepted', 'report_accepted', 'strict_code_example_fidelity', 'run_seconds', 'setup_run_automatic_checks_seconds', 'peak_upper_estimate_usd', 'derived_off_peak_usd', 'as_of'])
    for case in CASE_LABEL:
        bars = []
        for row in [r for r in rows if r['case'] == case]:
            accepted = row['sourceAccepted'] and row['checksAccepted']
            phase = 'followup' if row['variant'] != 'baseline' else 'baseline'
            label = PROFILE_LABEL[row['profile']]
            if phase == 'followup':
                label += ' · separate followup'
            status = 'Code and checks passed' if accepted else 'No changes made'
            attributes = f'data-profile="{row["profile"]}" data-case="{case}" data-phase="{phase}" data-accepted="{str(accepted).lower()}" data-run="{row["wholeRunSeconds"]}" data-total="{row["setupRunAndAutomatedAcceptanceSeconds"]}"'
            time = row['setupRunAndAutomatedAcceptanceSeconds']
            bars.append(f'<div class="chart-row benchmark-observation" {attributes}><div class="chart-label"><strong>{label}</strong><span class="{"outcome-pass" if accepted else "outcome-incomplete"}">{status}</span></div><div class="bar-track" aria-hidden="true"><span class="bar-fill {row["profile"]} {"bar-incomplete" if not accepted else ""}" style="width:{time/max_time*100:.3f}%"></span></div><span class="time-value">{time:.1f}s</span></div>')
            report = 'Matches recorded actions' if row['reportAccepted'] else 'Access claim without a tool attempt'
            if row['strictCodeExampleFidelity'] is False and row['reportAccepted']:
                report = 'Minor shorthand error'
            table.append(f'<tr class="benchmark-observation" {attributes}><th scope="row">{CASE_LABEL[case]}<span class="table-tag">{ESC(label)}{ "" if phase=="followup" else " · baseline"}</span></th><td><span class="{"outcome-pass" if accepted else "outcome-incomplete"}">{status}</span></td><td class="time-value">{time:.1f}s</td><td>{row["newTests"]} new / {row["totalTests"]} total</td><td>{report}</td><td>{money(row["derivedOffPeakUsd"])}</td></tr>')
            writer.writerow([case, row['profile'], row['variant'], row['sourceAccepted'], row['checksAccepted'], row['reportAccepted'], row['strictCodeExampleFidelity'], row['wholeRunSeconds'], time, row['estimatedCostPeakUpperUsd'] if row['estimatedCostPeakUpperUsd'] is not None else '', row['derivedOffPeakUsd'] if row['derivedOffPeakUsd'] is not None else '', EVIDENCE['asOf']])
        chart.append(f'<div class="chart-group"><h3>{CASE_LABEL[case]}</h3>{"".join(bars)}</div>')
    (ROOT / 'data/task-results.csv').write_text(csv_file.getvalue())
    result = f'''<div class="bench-explorer" data-bench-explorer data-chart-max="{max_time}"><div class="bench-controls enhancement-only"><div><label for="profile-filter">Model connection</label><select id="profile-filter" data-filter="profile"><option value="all">All profiles</option><option value="flash">DeepSeek Flash</option><option value="native">Native Codex in Buro</option></select></div><div><label for="case-filter">Task</label><select id="case-filter" data-filter="case"><option value="all">All tasks</option>{''.join(f'<option value="{key}">{label}</option>' for key,label in CASE_LABEL.items())}</select></div><div><label for="outcome-filter">Code and checks</label><select id="outcome-filter" data-filter="accepted"><option value="all">All outcomes</option><option value="true">Accepted</option><option value="false">Not accepted</option></select></div><label class="followup-filter"><input type="checkbox" data-followup checked> Include separate followup</label></div><div class="time-selector enhancement-only" role="group" aria-label="Timing boundary"><button type="button" data-time="total" aria-pressed="true">Including host checks</button><button type="button" data-time="run" aria-pressed="false">Buro run only</button></div><div class="chart-caption"><p data-time-caption>Includes setup and the independent checks run afterward. Human review time was not measured.</p><span>0–{max_time}s</span></div><div class="bar-chart">{''.join(chart)}</div><p data-empty-results hidden>No runs match these filters.</p><p class="explorer-status" role="status" data-filter-status>{observed_count} recorded runs · {accepted_count} passed the code and check requirements.</p><div class="table-scroll" tabindex="0" role="region" aria-label="Detailed recorded results"><table class="results-table"><thead><tr><th scope="col">Task / profile</th><th scope="col">Code and checks</th><th scope="col" data-time-heading>Including host checks</th><th scope="col">Tests</th><th scope="col">Final report</th><th scope="col">Off-peak estimate (USD)</th></tr></thead><tbody>{''.join(table)}</tbody></table></div><p class="table-explanation">Times are seconds for individual trials, not general model speeds. Native cost is unknown. Test counts alone do not measure coverage. Native host turns can contain several internal generations.</p><div class="data-links"><a href="/data/task-results.csv" download>Download all results (CSV)</a><a href="/data/product-validation.json">View evidence JSON</a><a href="{PROVENANCE['repository']}/blob/{PROVENANCE['revision']}/{PROVENANCE['path']}">Source report ↗</a></div></div>'''
    totals = EVIDENCE['flashTotals']
    costs = f'''<div class="metric-grid"><div><span>Flash batch · applicable off-peak estimate</span><strong>${totals['derivedOffPeakUsd']:.5f}</strong><small>3 tasks passed code and check requirements</small></div><div><span>Conservative peak-rate estimate</span><strong>${totals['peakUpperEstimateUsd']:.5f}</strong><small>Includes all {flash_requests} HTTP requests</small></div><div><span>Native cost</span><strong>Unknown</strong><small>Subscription usage is not an API invoice</small></div></div><div class="table-scroll"><table class="guide-table"><tbody><tr><th scope="row">Reported Flash input</th><td>{totals['usage']['inputTokens']:,} tokens</td></tr><tr><th scope="row">Reported cached input</th><td>{totals['usage']['cachedInputTokens']:,} tokens</td></tr><tr><th scope="row">Reported output</th><td>{totals['usage']['outputTokens']:,} tokens</td></tr><tr><th scope="row">Unknown usage attempts</th><td>{totals['unknownUsageAttempts']}</td></tr><tr><th scope="row">Sum of run times</th><td>{totals['wholeRunSecondsSum']:.1f}s</td></tr><tr><th scope="row">Setup + runs + automatic acceptance</th><td>{totals['setupRunAndAutomatedAcceptanceSecondsSum']:.1f}s</td></tr><tr><th scope="row">Derived off-peak cost per accepted task</th><td>${totals['costPerAcceptedTaskAtOffPeakUsd']:.5f}</td></tr></tbody></table></div><p class="source-caption">Rates checked {EVIDENCE['asOf']}. <a href="{EVIDENCE['pricing']['source']}">Provider rate card ↗</a>. These figures are generated from the pinned evidence, without live inference or billing access.</p>'''
    return result, costs

RESULTS, COSTS = evidence_blocks()
for page in PAGES:
    file = ROOT / page['slug'] / 'index.html'
    text = file.read_text()
    found = re.search(r'<!-- content:start -->(.*?)<!-- content:end -->', text, re.S)
    if found:
        content = found.group(1).strip()
    elif not page['slug']:
        content = re.search(r'<main id="main">(.*?)</main>', text, re.S).group(1).strip()
    else:
        raise SystemExit('Content markers missing: ' + str(file))
    if not page['slug']:
        content = re.sub(r'<!-- pilot-data:start -->.*?<!-- pilot-data:end -->', '<!-- pilot-data:start -->' + pilot_content() + '<!-- pilot-data:end -->', content, flags=re.S)
    if page['slug'] == 'benchmarks':
        content = re.sub(r'<!-- pilot-metrics:start -->.*?<!-- pilot-metrics:end -->', '<!-- pilot-metrics:start -->' + pilot_metrics() + '<!-- pilot-metrics:end -->', content, flags=re.S)
        content = re.sub(r'<!-- benchmark-data:start -->.*?<!-- benchmark-data:end -->', '<!-- benchmark-data:start -->' + RESULTS + '<!-- benchmark-data:end -->', content, flags=re.S)
        content = re.sub(r'<!-- cost-data:start -->.*?<!-- cost-data:end -->', '<!-- cost-data:start -->' + COSTS + '<!-- cost-data:end -->', content, flags=re.S)
    if not page['slug']:
        body = '<main id="main"><!-- content:start -->' + content + '<!-- content:end --></main>'
        directory = '<section class="site-directory wrap"><p class="eyebrow">GUIDES</p><h2>Documentation and results</h2><div>' + ''.join(f'<a href="/{p["slug"]}/"><strong>{p["label"]}</strong><p>{ESC(p["description"])}</p><span aria-hidden="true">↗</span></a>' for p in PAGES if p['slug']) + '</div></section>'
        # The directory is inside main for landmark navigation and is regenerated once.
        body = body.replace('</main>', directory + '</main>')
    else:
        crumbs = f'<nav class="breadcrumbs wrap" aria-label="Breadcrumb"><ol><li><a href="/">Buro</a></li><li aria-current="page">{page["label"]}</li></ol></nav>'
        reviewed = date.fromisoformat(page['updated']).strftime('%d %B %Y').lstrip('0')
        hero = f'<header class="doc-hero wrap"><div><p class="eyebrow">{page["eyebrow"]}</p><h1>{page["heading"]}</h1><p class="doc-lede">{ESC(page["lede"])}</p></div><div class="doc-meta"><span>REVIEWED</span><time datetime="{page["updated"]}">{reviewed}</time><a href="{source_link(page)}">Source at {META["sourceRevision"][:7]} ↗</a></div></header>'
        mobile = '<details class="mobile-toc"><summary>On this page</summary><nav aria-label="Article sections">' + ''.join(f'<a href="#{id}">{label}</a>' for id,label in page['toc']) + '</nav></details>'
        body = f'<main id="main">{crumbs}{hero}<div class="doc-layout wrap">{sidebar(page)}<article class="doc-content" aria-label="{page["label"]} guide">{mobile}<!-- content:start -->{content}<!-- content:end --></article></div>{related(page)}</main>'
    document = head(page) + nav(page['slug']) + body + footer() + '</body></html>'
    parts = re.split(r'(<pre\b.*?</pre>|<script\b.*?</script>)', document, flags=re.S)
    document = ''.join(part if index % 2 else part.replace('><', '>\n<') for index, part in enumerate(parts))
    file.write_text(document + '\n')

(ROOT / 'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: ' + ORIGIN + '/sitemap.xml\n')
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{url(p)}</loc><lastmod>{p["updated"]}</lastmod></url>\n' for p in PAGES) + '</urlset>\n')
print('Built 5 static pages, common navigation, JSON-LD, evidence blocks, CSV and sitemap.')
