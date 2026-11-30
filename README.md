# Buro website

Source for [burohq.dev](https://burohq.dev), hosted on GitHub Pages from the root of `main`. The site has a landing page and guides for installation, model connections, task results and architecture. Keep `CNAME` and `.nojekyll` in the published root.

The pages are static HTML and CSS. A small script adds navigation, code copying, the saved-run tabs and benchmark filters. All guide content and recorded results remain readable without JavaScript. The site makes no model requests and has no analytics or runtime dependencies.

## Edit and preview

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 4367 --bind 127.0.0.1
```

Open http://127.0.0.1:4367. Python 3 is the only build requirement; commit the generated HTML, CSV and sitemap along with their sources. Before publishing, rebuild the site and run the checker. GitHub Pages uses its existing build and deployment workflow.

- `pages.json` supplies page titles, descriptions, navigation, contents links, review dates and source revision.
- Each `index.html` has an editable article between `content:start` and `content:end` comments. The build preserves that content and replaces the shared shell.
- `scripts/build.py` generates shared navigation, metadata, breadcrumbs, related links and the homepage guide directory. It also generates the two marked evidence blocks on the Benchmarks page.
- `style.css` contains the landing-page styles. `docs.css` adds guides, navigation and responsive layouts. `script.js` handles the optional interactions.
- `assets/social.svg` is the source for the 1200 × 630 social image. Regenerate `assets/social.png` after changing it, then inspect the exported image.

Keep review dates tied to meaningful content changes. Titles, descriptions, canonical URLs, social metadata, JSON-LD and the sitemap are generated from the same page records. These files support crawling and sharing; publication does not establish that a search engine has indexed a page.

## Recorded results

`data/product-validation.json` is a byte-for-byte copy of the public application report. `data/provenance.json` records its repository, revision, path and SHA-256. To update the evidence, review a new public report and replace both files together. The build rejects a checksum mismatch.

The benchmark chart, detailed table, cost block and `data/task-results.csv` are generated from that evidence. Filters run in the browser and do not start new trials. The CSV always includes all recorded results.

The paired synthetic suite shows seven observations: three Flash runs, three original native Codex runs and one separate native followup. The original native refusal remains visible. Code acceptance, check results and final-answer accuracy are assessed separately. Native cost is unknown; CSV price fields remain blank. Flash costs are dated estimates, not verified invoices.

The browser checks use a mocked documented API; the returned API is tested separately. These are small trials inside Buro, with different model and adapter profiles. They do not rank competitors or establish general model reliability. Official competitor tutorials helped choose task categories; those tools were not run in this study.

The homepage hero reconstructs a saved run. It is not a screenshot of the current application. Comparison sources and limitations are linked on the page. All public copy is in English; prefer concrete behavior, examples and measured results over slogans.

## Validation

`python3 scripts/check.py` checks all five pages for local links and anchors, unique titles and descriptions, English language, one H1, canonical and social metadata, breadcrumbs, sitemap entries and agreement with all seven evidence records.

For layout changes, also check desktop and mobile widths, keyboard navigation, code copying and its selection fallback, benchmark filters, timing switches and pages with JavaScript disabled. Preserve readable results when no filter matches and label the failed run as a failure rather than a speed result.

## Design and source

The site uses the existing Buro Links/Cobalt identity, light surfaces and an ink-colored usage section. Behance references were reviewed for composition and product presentation; no reference artwork or layout was copied:

- https://www.behance.net/gallery/178091651/SAAS-Landing-Page-Website
- https://www.behance.net/gallery/258937819/AI-SaaS-Branding-Website-Design-UIUX-Case-Study

Application source: https://github.com/buro-hq/buro

Content reviewed 30 November 2026.

[MIT](LICENSE) © 2026 Evgenii Bykovskikh.

The homepage also shows a separate real-project SRT export pilot and three actual Buro screenshots. Its metrics come from `data/real-project-pilot.json`, verified against `data/real-project-provenance.json`. Keep it separate from the paired synthetic chart. The screenshot links open the original-size images without JavaScript. The target Electron screenshot uses seeded data and a stubbed native-dialog response; Buro screenshots show the actual saved run after the Markdown update.

Interface captures now show the compact run summary and Result/Changes/Checks tabs. Their fingerprinted image URLs and revision are recorded in `data/interface-captures.json`. A separate short-description pilot is linked from the homepage and Benchmarks; its evidence and provenance are stored separately from the paired synthetic results.
