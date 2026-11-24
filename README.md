# Sunday Awine — academic and research website

A responsive, multi-page computer science research portfolio. Hosted for free on **GitHub Pages** at **https://sundayawine.github.io/**. Built with static HTML, CSS, a small JavaScript file, and Python's standard library. **No Node.js, Ruby, Jekyll, npm, paid themes, or build server required.**

The site has custom typography (Source Serif 4, DM Sans, IBM Plex Mono), a portrait-ready homepage, publications that link to actual papers, detailed project pages, a timeline, dark mode, mobile navigation, searchable publications and projects, and search-engine metadata.

## What changed in Version 3 (based on your November 24, 2026 résumé)

- Added **Résumé / CV** to the primary navigation, homepage, About, Contact, and footer. A dedicated `cv.html` page previews the two-page PDF and provides a direct download/view action.
- Bundled your uploaded résumé as `files/Sunday_Awine_Resume.pdf`. **This file will be publicly available**, including its phone number and email address. Remove sensitive details from the PDF before publishing if you do not want them public.
- Linked **your actual GitHub (`a-wine`), LinkedIn, and Google Scholar profiles** from hyperlinks embedded in the résumé. Your Pages account/domain can be `sundayawine` independently of your GitHub profile link.
- Updated degree details, current research assistantship, math tutoring, academic service (WF-PST and NETSER), honors, certification, and technical skills directly from the résumé.
- Added the ICAIBD thumbnail OCR paper and the Django-based PQC Benchmarking Platform, and retained your prior systems projects.
- Your résumé specifies **Summa Cum Laude**, whereas earlier material used **Cum Laude**. The site now follows your latest résumé; please double-check which distinction is officially correct.
- The existing Google Search Console verification file is retained.

### Quick replacement from Terminal (Mac)

If this ZIP is extracted into `~/Downloads/Sunday_Awine_Portfolio_V3` and you already have the site repository cloned:

```bash
cd ~/Downloads/sundayawine.github.io
cp -R ../Sunday_Awine_Portfolio_V3/. .
python3 scripts/build.py
bash scripts/publish.sh "Update résumé and research portfolio"
```

If the repository is in a different folder, `cd` there and adjust the source path accordingly. Check `git status` before pushing if you want to review changes.

To **update the CV in the future**:

```bash
cp ~/Downloads/My_New_Resume.pdf files/Sunday_Awine_Resume.pdf
bash scripts/publish.sh "Refresh résumé PDF"
```

---

## First: replace the current website without losing Google verification

Your existing GitHub Pages site is already published and Google Search Console has verified it. This package **includes the exact existing HTML verification file**, `googleb78f0f7caaee598b.html`, to preserve your verified property. Do not remove or rename it.

1. Open Mac **Terminal**.
2. Clone your existing public repository into a fresh folder (if you haven't already):

   ```bash
   cd ~/Documents
   git clone https://github.com/sundayawine/sundayawine.github.io.git
   cd sundayawine.github.io
   ```

3. Extract the new ZIP into a temporary folder, then copy **its contents**, including `.nojekyll`, into the cloned repository. For example, if you extracted the ZIP in `~/Downloads/Sunday_Awine_Portfolio_V2`:

   ```bash
   cp -R ~/Downloads/Sunday_Awine_Portfolio_V2/. .
   ```

   If macOS created a different folder name, adjust that path. Your repository root must contain `index.html`, `content/`, `css/`, `js/`, `scripts/`, and `googleb78f0f7caaee598b.html`.

4. **Before publishing:** Open `content/site.json` and review the text and links. The exact LinkedIn and Google Scholar profile URLs have now been filled from the hyperlinks in your supplied résumé. Only your portrait remains to be added. The existing original files that are no longer used may stay in the repo safely (or can be removed later). Avoid deleting your Google verification file.
5. Run:

   ```bash
   python3 scripts/build.py
   bash scripts/publish.sh "Redesign academic portfolio"
   ```

6. Keep **Settings → Pages → Deploy from a branch → main / (root)** as configured. After deployment, visit **https://sundayawine.github.io/**.

If git prompts you to authenticate, use GitHub's supported authentication method (credential manager or a GitHub token); GitHub does not accept your account password for HTTPS git pushes.

## Add your photograph

Choose a portrait photograph of yourself, ideally upright with a clean background. Recommended **1200 × 1500 px**, JPEG. In Terminal (from the repository root):

```bash
cp ~/Pictures/my-portrait.jpg assets/profile.jpg
bash scripts/publish.sh "Add profile photograph"
```

The homepage automatically replaces the tasteful "SA" artwork with `assets/profile.jpg` when the photo exists. The CSS crops it neatly inside a framed layout. The best photo is a bright, high-resolution, shoulder-up portrait with enough space around your head.

## Update GitHub, LinkedIn, Google Scholar, and CV

`GitHub` links to **https://github.com/a-wine**, matching the hyperlink in your uploaded résumé; the GitHub Pages site is hosted separately at `sundayawine.github.io`. **LinkedIn and Google Scholar now link directly to the profiles embedded in your uploaded résumé.** Change them with:

```bash
python3 scripts/manage.py set-link --field linkedin --value 'https://www.linkedin.com/in/YOUR-EXACT-PROFILE/'
python3 scripts/manage.py set-link --field scholar --value 'https://scholar.google.com/citations?user=YOUR-ID'
bash scripts/publish.sh "Connect academic profiles"
```

For résumé/CV: the latest uploaded PDF is already included at `files/Sunday_Awine_Resume.pdf`. To replace it later, copy an updated file to that path and publish. Alternatively, use a different filename and update the `cv` field with:

```bash
python3 scripts/manage.py set-link --field cv --value 'files/Sunday_Awine_Resume.pdf'
bash scripts/publish.sh "Add CV"
```

## New projects in one command

From the cloned repository root, use:

```bash
python3 scripts/manage.py add-project \
  --name "New Cloud Scheduling Project" \
  --subtitle "Online adaptation for changing workloads" \
  --category "Cloud Computing" \
  --summary "A short explanation of what this project solves." \
  --problem "What problem motivated the work?" \
  --approach "What system or algorithm did you build?" \
  --outcome "Evaluation, status, or result." \
  --technologies "Kubernetes,Python,Flink" \
  --status "Research prototype" \
  --featured
bash scripts/publish.sh "Add cloud scheduling project"
```

The command adds a card to **Projects**, creates an individual **Explore project** page, and rebuilds the static HTML. All pages link correctly without a framework.

## New paper in one command

```bash
python3 scripts/manage.py add-paper \
  --title "Your paper title" \
  --authors "Sunday Awine, Coauthor" \
  --venue "Conference name" \
  --year 2027 \
  --status "Accepted" \
  --topic "Cloud Systems" \
  --summary "One accurate sentence about the contribution." \
  --url "https://doi.org/YOUR-REAL-DOI"
bash scripts/publish.sh "Add accepted paper"
```

**Important:** Only supply a paper `--url` if it is a link to that exact paper. You can omit `--url` while waiting for a DOI or preprint. Unlinked papers are labeled *Link forthcoming* rather than having dead buttons. If a project is associated with a publication, you can put the paper ID into that project's `paper_id` field in `content/site.json` to add paper links to the project's detail page.

## New achievement in one command

```bash
python3 scripts/manage.py add-achievement \
  --title "New scholarship or conference acceptance" \
  --description "A concise factual description." \
  --date 2027-02 \
  --type Award
bash scripts/publish.sh "Update achievements"
```

## Where everything lives

| File/folder | Purpose |
| --- | --- |
| `content/site.json` | **Single source of truth** for profile, education, publications, projects, awards |
| `scripts/manage.py` | Add items or update profile URLs from Terminal |
| `scripts/build.py` | Generate fully crawlable HTML pages |
| `scripts/publish.sh` | Build, commit, and push changes to GitHub |
| `index.html`, `about.html`, `cv.html`, etc. | Generated pages for GitHub Pages and Google indexing |
| `projects/*.html` | Generated detailed project pages |
| `css/style.css` | Colors, typography, sizes, layout |
| `files/Sunday_Awine_Resume.pdf` | Your public two-page résumé; linked from every page and previewed at `cv.html` |
| `assets/profile.jpg` | Optional real portrait |
| `assets/portrait-placeholder.svg` | Elegant placeholder until photo is added |
| `sitemap.xml`, `robots.txt` | Google Search indexing assistance |
| `googleb78f0f7caaee598b.html` | **Keep!** Google Search Console ownership verification |

## Preview before publishing

```bash
python3 scripts/build.py
python3 -m http.server 8000
```

Then visit http://localhost:8000/ in your browser and check the design and links. Press **Control+C** to stop the local web server.

## SEO, professional details and acknowledgments

- Pages contain real semantic HTML, metadata, canonical URLs, structured Person data, and a sitemap.
- The homepage displays your name, university, research focus, publications, and a visible résumé/CV link prominently.
- Add your exact LinkedIn and Scholar profile links for stronger identity matching.
- Linking your site from your GitHub profile, LinkedIn, ORCID, CV, and publications can help discovery. Google indexing and ranking are not guaranteed.
- Only published/verified paper URLs are labeled “Read paper.” A link to a conference program is labeled differently.
- The website does not display a theme badge or an AI-generated byline. The code can be maintained and personalized by you.
- This is an original site informed by general academic website design conventions, not a copied commercial theme.

## Sources and confirmed content

The seed content includes your previously supplied achievements and research, plus publicly identifiable paper titles and links from IEEE CLOUD, ACMSE/DOI, and your adviser Dr. Jinwei Liu's publication page. Review all publication statuses and personal details before going live. The next publication updates should be made in `content/site.json` or with `manage.py`.
