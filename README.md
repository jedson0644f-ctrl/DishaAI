# DISHA AI — Student Career Guidance

DISHA AI helps students explore interests, identify hidden talents, demonstrate practical skills, and discover career opportunities. The project includes a static GitHub Pages edition that runs entirely in the browser and does not require Flask, SQLite, a server, or API credentials.

## Features

- Seven-dimension interest assessment with hobbies, personality preferences, and problem-solving style.
- Five interactive Hidden Talent Lab activities.
- Twenty practical challenges across ten core skills, with feedback and score summaries.
- Searchable catalogue of 27 careers across 17 domains, profile-based career matches, and opportunity details.
- Career-specific and personal development roadmaps with browser-saved checklist progress.
- English and Telugu rule-based career assistant; it uses the local profile and makes no external AI/API requests.
- Local saved-career list, student dashboard, and a temporary parent/mentor summary code.

## GitHub Pages data and privacy

The Pages build is a static site: [index.html](./index.html) is the root entry point, and the website reads its public assessment/career catalogue from `static/data/app-data.json`. Student profiles, answers, saved careers, and progress are stored in the browser's `localStorage`.

This means there is no secure sign-in or cloud synchronization. Profile labels are not accounts, and browser storage is not encrypted or protected by a password. Do not enter sensitive personal information or use a shared/public browser. The parent/mentor share code works only between profiles stored in that same browser; Pages cannot transmit data across devices. The built-in assistant is local rule-based guidance, not a hosted LLM.

The original Flask/SQLite source files are retained for the existing local prototype, but they are not included in the Pages deployment artifact. `database/*.db` and `database/.secret_key` are ignored by Git and excluded from the generated site. Never commit student records, Flask signing keys, passwords, or API keys.

## Preview locally

The static site loads JSON with `fetch`, so serve the project folder over HTTP rather than opening `index.html` directly:

```powershell
python scripts\export_static_data.py
python -m http.server 8000
```

Open `http://localhost:8000`. Stop the local preview with `Ctrl+C`.

## Deploy with GitHub Actions

The workflow at `.github/workflows/pages.yml` exports the public content, builds a clean `dist/` folder containing only the Pages site files, and deploys it whenever you push to `main`.

1. Create an empty GitHub repository.
2. From this project folder, run the following commands. Replace the URL with your repository's HTTPS URL:

   ```powershell
   git init -b main
   git add .
   git status
   git commit -m "Prepare DISHA AI for GitHub Pages"
   git remote add origin https://github.com/<USERNAME>/<REPOSITORY>.git
   git push -u origin main
   ```

   Review `git status` before committing. Local SQLite databases and Flask secrets are ignored; do not force-add them.
3. In the repository on GitHub, open **Settings → Pages**.
4. Under **Build and deployment**, set **Source** to **GitHub Actions**.
5. Open the **Actions** tab and wait for **Deploy DISHA AI to GitHub Pages** to complete.
6. Visit the Pages URL shown in the workflow deployment or in **Settings → Pages**. Later pushes to `main` deploy automatically.

If GitHub requests an Actions permission, enable workflow write permissions in **Settings → Actions → General**. The workflow needs `pages: write` and `id-token: write`, already declared in the YAML.

## Refreshing the static catalogue

Career and assessment content is exported from the existing Python source modules. After changing that content, regenerate and verify the static data before publishing:

```powershell
python scripts\export_static_data.py
python scripts\prepare_pages.py
```

`dist/` is generated output and is intentionally ignored by Git. GitHub Actions regenerates it for each deployment.
