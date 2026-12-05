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
