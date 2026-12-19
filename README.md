# YearLens AI

YearLens turns your uploaded year records into measured summaries, evidence-grounded Gemini answers, citations, next-year plans, and downloadable HTML reports. The existing Streamlit application remains the UI.

## Local run

Python 3.12 is the deployment target; Python 3.10+ is suitable for local development.

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Set GEMINI_API_KEY and GEMINI_MODEL if you want Gemini features.
streamlit run app.py
```

The app has no sign-in gate. On Vercel, it is publicly accessible and keeps uploaded records and generated plans in the current browser session only. Do not upload sensitive personal information to a public deployment.

Local development can use Vercel Blob persistence by setting `BLOB_READ_WRITE_TOKEN`; storage failures are shown in the UI and do not claim that data was saved. Blob persistence is deliberately disabled on public Vercel deployments because the app has no user authentication or ownership boundary. Saved items can be restored or deleted when private storage is enabled locally.

CSV, PDF, TXT, and JSON ingestion, monthly analytics, evidence retrieval, Q&A citations, planning, and HTML report export remain part of the app. Retrieval mode is displayed in the interface; without a configured embedding service the app uses lexical retrieval. Selected evidence and prompts are sent to Gemini; the optional NVIDIA Decider receives a proposed completed plan only when requested for advisory review. Do not upload information you do not want processed by these providers.

## Vercel + GitHub deployment

The repository is prepared for Vercel's Python ASGI runtime through `asgi.py`. Streamlit is served with `st.App`, and `/api/health` is available for health checks. The app requires Python 3.12 and Vercel's WebSocket-capable Fluid compute for Streamlit sessions.

1. Push the project to the GitHub repository and import that repository at [Vercel New Project](https://vercel.com/new). The current workspace remote is `divyanshgoswami27/promptwar`.
2. Add these variables in Vercel Project Settings → Environment Variables:
   - `GEMINI_API_KEY` and `GEMINI_MODEL`
   - `NVIDIA_API_KEY` only if the optional safety review is enabled
   - `OPENAI_API_KEY` only if hosted embeddings are enabled
3. Deploy a Preview and verify upload, planning, and reports before promoting to Production. The public deployment is session-only and does not offer persistent user records.

CLI equivalent after installing and linking the Vercel project:

```powershell
npm install --global vercel
vercel login
vercel link
vercel env add GEMINI_API_KEY production
vercel env add GEMINI_MODEL production
vercel env add NVIDIA_API_KEY production
vercel --prod
```

The `vercel env add` commands prompt for values. Enter API keys only in the Vercel prompt or dashboard, never in a command argument or committed file. Skip `NVIDIA_API_KEY` if the Decider is not configured.

## Tests and submission archive

```powershell
python -m pytest -q
python -m compileall -q .
python scripts/build_submission.py
```

The submission script excludes `.env`, caches, local datasets, virtual environments, `.vercel`, and ZIP archives.
