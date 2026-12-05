# Surajit Das — Academic Research Website

GitHub Pages static website with editable research content and an interactive optics demo.

## Update academic content

Open `data/site.json` on GitHub, click the pencil icon, edit the relevant field and commit changes. The website will update after GitHub Pages redeploys.

Fields:
- `bio`: personal introduction
- `research`: research project cards
- `publications`: publication titles, venues, years and DOI identifiers
- `recognition`: verified memberships and awards
- `news`: reserved for a later news section

Changes to overall layout or a new simulation require editing `index.html`. A visual CMS is not yet included.

## Simulation World

The working two-plane-wave interference model runs locally in the browser and includes wavelength, crossing-angle and visibility controls, plus image export. It is an educational physical model rather than experimental data.

Python/MATLAB models must be ported to JavaScript or hosted separately (for example, Streamlit/FastAPI for Python or a licensed MATLAB service). GitHub Pages cannot execute MATLAB or Python processes.

## Publish

After reviewing and merging the pull request, open **Settings > Pages** in this repository and choose **Deploy from a branch**, `main`, `/ (root)`. Once deployment finishes, check `https://surajitntu.github.io/`.

## Content verification

Academic profile and publication entries were prepared using user-supplied academic links and earlier research context. Confirm paper titles, DOI metadata, and affiliation before publicizing. The IEEE graduate student membership was supported by a certificate shared in Google Drive. Other award images were not publicly published.

## Privacy

Do not commit unpublished research, credentials, unpublished experimental data or personal contact details that you do not intend to make public.

## Publications and latest research

Add `authors` (list), `abstract` (short editorial summary), `year`, `doi` and `venue` to a publication in `data/site.json`. Publications are ordered newest-first automatically. The first publication is showcased in the homepage's Latest Research feature. The short descriptions are editorial summaries, **not verbatim publisher abstracts**; consult the DOI for the official source. Update `news` to highlight new milestones.

## Scholarships, certificates and teaching

The `recognition` collection contains NTU Elite PhD Student Scholarships for academic years 113 and 114, Optica 2026 membership, and IEEE graduate student membership valid through December 2027. The certificates permitted for the portfolio are stored under `assets/`. The IEEE certificate is not hosted publicly, only the membership is described.

Teaching assistant courses are stored in `teaching`, with links to the official NTU course pages. New courses can be added using the same JSON pattern.

**Important:** The website does not automatically sync with Google Scholar or Google Drive; content is manually updated in `data/site.json`. A CMS and automated import workflow could be added later.

## Visual Content Manager (Sveltia CMS)

After this branch is merged into `main` and Pages deploys it, open **https://surajitntu.github.io/admin/**.

1. Click **Sign In with Token**. Generate a fine-grained personal access token for the repository `SurajitNTU/surajitntu.github.io`. Grant only **Contents: Read and write** as needed by the CMS.
2. Paste your token into the CMS sign-in page only. **Never share a token with ChatGPT, put it in a chat, or commit it to GitHub.** You can revoke it in your GitHub account settings. Use GitHub 2FA.
3. Select **Academic Website Content → Edit Website Content**, change fields, and save/publish. Updates are written to `data/site.json` on `main`.
4. After GitHub Pages redeploys, reload the public website to see the changes.

The CMS edits one structured JSON file with separate expandable sections for biography, links, projects, publications, news, teaching, and recognition. It is not yet a full simulation-code editor. Creating a new MATLAB/Python engine or changing website layouts still requires code changes.

**Current limits:** The CMS is a public webpage, but GitHub repository write access is required for saving content. The interface uses Sveltia's official CDN script and no password is embedded in the repository. The login flow has not yet been tested end-to-end with the owner's GitHub token; verify it once deployed.

## December 2026 editorial redesign

The site now uses a light, traditional academic theme and more concise, fact-based research descriptions. The IEEE membership certificate (`assets/ieee-membership.png`) was added after the owner supplied it in Google Drive.

### Publication statistics

The website computes the number of works listed on the site, journal articles, conference papers, and latest listed publication year from `data/site.json`. **These are website-list counts, not Google Scholar totals.**

The CMS now has optional `scholarMetrics` fields: `citations`, `hIndex`, `i10Index`, and `asOf`. Enter these only after reading the numbers from the owner's Google Scholar profile, including the date of verification. The site shows *Not verified* until these are populated. Google Scholar totals are not reliably accessible in the current automated environment and are not synchronized automatically. A public Scholar link is always provided.

When editing publications, keep author names and DOI metadata consistent with publishers/NTU records. The one-paragraph text is explicitly a **research summary**, not a verbatim official abstract. To change the theme or model engine, edit `index.html` and validate before deployment.

## Multi-page academic website

The website now uses dedicated pages:
- `index.html` — Home and latest-three publications
- `about.html` — About
- `research.html` — Research
- `publications.html` — Latest three plus expandable earlier-publications archive
- `simulations.html` — Interactive Simulation World
- `teaching.html` — Teaching
- `recognition.html` — Scholarships and memberships
- `contact.html` — Contact

Shared styling is in `assets/site.css`, and the client-side content renderer is `assets/site.js`.

Publication details are maintained in `data/site.json`, including an optional `month`, DOI and source `link`. This site currently lists the ten records visible on the owner's ResearchGate page during the December 2026 review and the separate 2026 through-glass-via review already held in the website collection. The newest three entries are shown first, sorted by year and month; the remainder appears under a collapsible archive. The author lists on some ResearchGate entries were truncated, so incomplete lists are explicitly marked as such and link to the source.

Publication statistics were removed at the owner's request. The older disclaimer paragraph beneath publications was also removed. The CMS at `/admin/` still edits the underlying data file, and changes appear across the corresponding pages after GitHub Pages deployment.
