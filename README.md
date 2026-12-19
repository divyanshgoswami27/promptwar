# YearLens AI

YearLens turns personal year data into measured summaries and evidence-backed answers. Python 3.10+ recommended.

## Run locally

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Set YEARLENS_PROVIDER to gemini or nvidia. Configure the matching key and model; OPENAI_API_KEY is optional for hosted embeddings.
streamlit run app.py
```

Uploads remain in Streamlit session memory. When configured, extracted text is sent to the hosted embedding API for indexing and selected evidence plus the question are sent to the explicitly selected Gemini or NVIDIA provider. Choose the provider with `YEARLENS_PROVIDER` (`gemini` or `nvidia`); the app never fails over silently. Without an embedding key, lexical retrieval is used and labeled as such. Do not upload material you do not want processed by those providers. No file content is logged or persisted by this app.

CSV/JSON record parsing and date/amount analytics are best-effort based on recognizable column names and values. Charts and totals report only what was parsed. The downloadable HTML report includes data observations and cited source excerpts; generated plans and Q&A are available in the live app.

## Submission ZIP

Run `py scripts/build_submission.py`; it excludes environments, secrets, datasets, and generated files, enforces the 5 MB target, and prints the archive contents and size.
