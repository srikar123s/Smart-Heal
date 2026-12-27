# Smart Heal

Smart Heal is a web-based educational healthcare assistant with two independent tools: a symptom explorer powered by the original trained Transformer classifier, and an AI health information chat using Groq. The app is now a React/TypeScript frontend with a modular FastAPI backend, configured for Vercel Functions.

> **Not for diagnosis or clinical decision-making.** The classifier is not clinically validated and its softmax scores are not clinical probabilities. The chat may be incorrect. Seek professional medical advice and emergency help for urgent symptoms. Never enter identifying patient information.

## Features

- Free-form symptom input, example inputs, ranked top-three model scores, clear/reset, and loading/error states.
- Session-only conversational chat with bounded context and clear history. Chat is independent of prediction and optional until a Groq key is configured.
- Responsive accessible React components, light/dark modes, keyboard navigation and reduced-motion support.
- Stateless JSON APIs, validation, no-store responses, server-only keys, sanitized errors and offline model assets.

## Architecture

```text
Browser (React 19 / TypeScript / Vite / Tailwind 4)
  ├── POST /api/predict ── FastAPI ── NLTK ── NumPy singleton inference
  │                                     └── Original exported weights + labels
  ├── POST /api/chat ───── FastAPI ── asynchronous Groq REST API
  └── GET  /api/health ─── FastAPI ── service/configuration status
```

In Vercel, the frontend is served from `dist` and the three `api/*.py` entrypoints expose the common FastAPI app. No server process or runtime download is required on Vercel. Locally the Vite proxy forwards `/api` to Uvicorn.

## Local development

Prerequisites: Node.js 24 LTS, Python 3.14 for the target dependency manifest, and npm. Versions are pinned in `package.json`, `package-lock.json`, `.python-version` and `requirements.txt`.

```powershell
npm ci
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For chat, set the environment variable in the terminal that starts the backend. Do not commit the key.

```powershell
$env:GROQ_API_KEY = 'your-groq-key'
# Optional; the default is Groq's recommended successor to the retired Llama model.
$env:GROQ_MODEL = 'openai/gpt-oss-20b'
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Chat is optional, so the key may be omitted for prediction-only development. Alternatively, copy `.env.example` to `.env` and fill in the key locally; process environment variables take precedence. Never use a client `VITE_` variable for credentials. For another terminal:

```powershell
npm run dev
```

Open `http://127.0.0.1:5173`. To serve the actual production bundle instead, run `npm run build` and `npm run preview` with the backend still running. On Linux/macOS, use `.venv/bin/python` and `export GROQ_API_KEY=...`.

The offline validation used Python 3.10.11 and the direct dependency versions in `requirements-local-tested.txt`; that file is a compatibility reference, **not** the intended Vercel production environment. A clean install of the target Python dependency set must be validated before deploying.

## Vercel deployment

1. Import the repository into Vercel. Select the **Vite** framework preset and Node.js 24.x. Keep the repository root as Root Directory.
2. `vercel.json` sets `npm ci`, `npm run build`, output directory `dist`, Python asset inclusion, legacy prediction rewrite, and basic security headers. `.python-version` selects Python 3.14. No persistent services are needed.
3. Add `GROQ_API_KEY` to the Vercel server-side environment variables. Optionally set `GROQ_MODEL`. Do not add a `VITE_` prefix.
4. Deploy a preview environment and verify `/api/health`, `/api/predict`, `/api/chat`, and `/predict/`. Confirm the function bundle is below the account's limit and the Linux NumPy wheels resolve correctly.
5. Before public access, configure authentication or platform rate limiting for the paid chat endpoint and review the privacy, health-content safety, and model/data licensing requirements. Do not use this prototype as a clinical tool.

The actual Vercel deployment and clean target installation were not executed in the offline development environment. No hosted URL is claimed.

## APIs

### Prediction

`POST /api/predict` (legacy `POST /predict/` retained)

```json
{"symptoms":"fever and cough"}
```

Returns `top_3_diseases` containing `disease`, numeric `score` (0–1), and the legacy formatted `confidence` string. `limited_input` indicates no recognized tokens; `truncated` indicates more than 30 processed tokens. Scores are model output, not verified probabilities of disease.

### Chat

`POST /api/chat`

```json
{"message":"What is sleep hygiene?","history":[]}
```

Returns `{"response":"..."}`. History accepts only user/assistant roles and at most 10 prior messages, subject to a context length limit. The browser keeps the conversation in memory for the current page only. Data sent to the provider is not stored by this application, but the provider's policies apply.

### Health

`GET /api/health` returns status and whether the chat API key is configured. It does not assert that the provider is reachable or that the model is clinically valid.

## Model compatibility

The original artifacts are unchanged: `disease3_model.pt`, `tokenizer (1).pkl`, `label_encoder (1).pkl`. The exported assets in `backend/assets/` contain all 665,678 parameters, 7,426 vocabulary entries, and 1,870 output labels. The manifest records original artifact digests.

The original encoder received batch-first-shaped data with sequence-first attention. Consequently, for its original singleton requests the attention sequence is length one. NumPy evaluates this exact singleton computation, including the value/output projections, residuals, layer normalization, feed-forward layers, pooling and classifier. This removes the large PyTorch dependency from the deployment without changing the existing trained behavior. Do not batch inputs. The original preprocessing, including NLTK stop-word removal and unordered synonym selection, is intentionally retained and remains a known model limitation; changing it requires validation against training data.

The data set, training code, provenance and evaluation report are still unavailable. Model parity tests cannot establish accuracy, calibration, fairness or clinical efficacy. No retraining was performed.

## Tests

```powershell
npm run build
python -m unittest tests.test_api tests.test_golden_parity -v
```

For model export and parity in a separate Python 3.10 compatibility environment with Torch installed:

```powershell
python -m pip install -r requirements-dev.txt
python scripts/export_model.py
python -m unittest tests.test_model_parity -v
```

The export is optional because the converted assets are already provided. Parity compares full logits and top-three ranks against the original PyTorch singleton model, not the missing supervised test dataset. The saved reference fixture lets the deployed NumPy dependency set be tested without PyTorch. The GitHub Actions workflow performs target clean installation, build, dependency audit, API and golden parity tests, and HTTP smoke checks when run in a connected runner.

## Project layout

```text
src/                 React components, state and styling
api/                 Vercel Python entrypoints
backend/             FastAPI application, schemas, inference and chat
backend/assets/      Immutable model and packaged NLP corpora
scripts/             Offline model export
tests/               API and numerical parity tests
vercel.json          Vercel build and function configuration
requirements.txt     Target Python dependencies
package-lock.json    Reproducible frontend dependency lock
MODERNIZATION.md     Upgrade audit, verification and remaining restrictions
```

See [MODERNIZATION.md](MODERNIZATION.md) for the technology upgrade report and known restrictions. Original Streamlit implementation and documentation remain available in the preceding Git commit. This repository still has no explicit project or model license; confirm rights before redistribution.
