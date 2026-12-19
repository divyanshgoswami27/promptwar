# YearLens AI

YearLens turns your uploaded year records into measured summaries, evidence-grounded Gemini answers, citations, next-year plans, and downloadable HTML reports. The existing Streamlit application remains the UI.

## Local run

Python 3.12 is the deployment target; Python 3.10+ is suitable for local development.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Set GEMINI_API_KEY and GEMINI_MODEL. Set a strong ADMIN_PASSWORD (12+ characters).
streamlit run app.py
```

The app uses a single administrator account. The default ID is `admin`; the password is read only from `ADMIN_PASSWORD`. It is never stored in source code. Sessions expire after eight hours, and sign-out clears in-memory records, plans, answers, and indexes. On local development, if no admin password is set, the app explicitly operates in session-only mode. Vercel deployments refuse to serve the app until a valid admin password is configured.

Uploads and analysis work in memory when private storage is not configured. Storage failures are shown in the UI and do not claim that data was saved. With storage configured, originals and JSON records/plans/reports are stored in a **private** Vercel Blob store under the `users/admin/` prefix. Never connect a public Blob store for YearLens data. Saved items can be restored or deleted in the app; deleting all saved data is an explicit, confirmed action.

CSV, PDF, TXT, and JSON ingestion, monthly analytics, evidence retrieval, Q&A citations, planning, and HTML report export remain part of the app. Retrieval mode is displayed in the interface; without a configured embedding service the app uses lexical retrieval. Selected evidence and prompts are sent to Gemini; the optional NVIDIA Decider receives a proposed completed plan only when the admin requests its advisory review. Do not upload information you do not want processed by these providers.

## Vercel + GitHub deployment

The repository is prepared for Vercel's Python ASGI runtime through `asgi.py`. Streamlit is served with `st.App`, and `/api/health` is available for health checks. The app requires Python 3.12 and Vercel's WebSocket-capable Fluid compute for Streamlit sessions.

1. Push the project to the GitHub repository and import that repository at [Vercel New Project](https://vercel.com/new). The current workspace remote is `divyanshgoswami27/promptwar`.
2. In Vercel, create and connect a **private** Blob store to the project. Add its `BLOB_READ_WRITE_TOKEN` as a protected environment variable for Production and Preview. Do not create a public store.
3. Add these variables in Vercel Project Settings → Environment Variables:
   - `ADMIN_USERNAME` = `admin`
   - `ADMIN_PASSWORD` = a strong private password of at least 12 characters
   - `GEMINI_API_KEY` and `GEMINI_MODEL`
   - `BLOB_READ_WRITE_TOKEN` (created when connecting the private Blob store)
   - `NVIDIA_API_KEY` only if the optional safety review is enabled
   - `OPENAI_API_KEY` only if hosted embeddings are enabled
4. Deploy a Preview and verify login, upload/restore, planning, and reports before promoting to Production.

CLI equivalent after installing and linking the Vercel project:

```powershell
npm install --global vercel
vercel login
vercel link
vercel blob create-store yearlens-private --access private --yes
vercel env add ADMIN_USERNAME production
vercel env add ADMIN_PASSWORD production
vercel env add GEMINI_API_KEY production
vercel env add GEMINI_MODEL production
vercel env add NVIDIA_API_KEY production
vercel --prod
```

The `vercel env add` commands prompt for values. Enter passwords and API keys only in the Vercel prompt or dashboard, never in a command argument or committed file. Skip `NVIDIA_API_KEY` if the Decider is not configured. The Blob command must create/connect a **private** store; confirm Vercel added its read-write token to the project before deployment.

## Tests and submission archive

```powershell
python -m pytest -q
python -m compileall -q .
python scripts/build_submission.py
```

The submission script excludes `.env`, caches, local datasets, virtual environments, `.vercel`, and ZIP archives.
