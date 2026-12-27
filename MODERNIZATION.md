# Smart Heal technology upgrade report

Date: 2026-12-27. Original manifests did not pin versions; the original column below uses the version observed in the local environment where available, otherwise records the absence of a version. The registry could not be reached from this environment (`ENOTFOUND registry.npmjs.org`); frontend releases were selected from locally available compatible stable packages. The Python deployment manifest targets stable upstream releases identified through official documentation and package metadata, but the new Python set could not be installed or locked transitively here. No claim of a clean deployment is made.

| Technology | Original version | Updated version | Reason | Migration / breaking changes resolved | Verification | Remaining restrictions |
|---|---|---|---|---|---|---|
| Streamlit | Unpinned (1.51.0 installed) | Removed; React 19.3.1 | Modern component UI, independent backend | Replaced widget reruns/session state with controlled forms, component state and async fetch | Typecheck and production build passed | Browser visual test blocked by localhost connectivity |
| Legacy HTML/JS/CSS | Standalone HTML page | React 19.3.1, TypeScript 5.9.3 | Typed reusable UI | Replaced direct DOM manipulation and unsafe HTML with React text rendering | Build and typecheck passed | TypeScript 7.1.2 was listed upstream but unavailable offline |
| Vite | None | 8.3.7 | Fast static build | Vite frontend files, React plugin 6.2.1, API proxy and production output | Build passed; Linux native optional packages in lock | Upstream Vite 8.4.6 unavailable offline |
| Tailwind CSS | None | 4.3.4 | Responsive design tokens | Tailwind v4 Vite plugin and CSS import | CSS compiled | 4.3.5 listed upstream; tested local 4.3.4 chosen |
| Lucide React | None | 0.511.0 | Consistent accessible icons | Replaced emoji buttons with labeled component icons | Bundle compiled | Latest registry version unavailable |
| Node.js | No declared runtime | 24.x LTS (24.19.0 tested) | Supported runtime | package engines and npm lock | Vite production build passed | Vercel also supports newer 26.x; 24.x is the verified local LTS |
| Python | 3.11 devcontainer; 3.10.11 local | 3.14 target | Modern supported Vercel runtime | Declared in `.python-version` and devcontainer | Local tests pass on 3.10.11 | Target 3.14 not available locally; requires fresh environment verification |
| FastAPI | None | 0.168.5 target | Modular stateless API | Typed routes, Pydantic models, sanitized errors, legacy endpoint | API tests passed on installed 0.139.0 | Target installation not verified offline |
| Pydantic | None | 2.14.4 target | Modern validation | v2 `model_validator`, `StringConstraints`, `model_dump` | API tested on 2.11.10 | Actual target dependency graph not resolved offline |
| NumPy | Unpinned (1.25.2 installed) | 2.5.5 target | Compact inference and safe array format | Removed pickle compatibility monkeypatch; use plain float32 arrays | Parity on 1.25.2 passed | Repeat parity with 2.5.5 on target Python |
| PyTorch | Unpinned (2.9.1 installed) | 2.9.1 offline only; removed production runtime | Avoid Vercel bundle limits | Lossless full-weight export; singleton computation with NumPy | All 36 top-three ranks matched | Original training data missing; retain reference version for reproducibility |
| scikit-learn | 1.6.1 artifact / 1.3.2 installed | Removed | Avoid cross-version pickle dependency | Export label map as JSON; no runtime deserialization | 1,870 original labels retained | Artifact kept for provenance |
| NLTK | Unpinned (3.9.4 installed) | 3.9.4 pinned | Preserve original preprocessing semantics | Bundle corpora, lazy initialization, no downloads | Same preprocessing code/corpora; parity passed | Upgrade to 3.10.4 needs tokenizer/preprocessing comparison; unordered synonyms remain nondeterministic; 3.14 install requires verification |
| Groq SDK | Unpinned (1.5.0 installed) | Removed; HTTPX 0.29.0 target | Lean async REST integration | Server-side key, capped context, timeout, safe error handling | Mock transport/route behavior on HTTPX 0.27.2 | Live provider calls not tested; key required |
| Groq LLM | llama-3.1-8b-instant | openai/gpt-oss-20b (configurable) | Provider-announced deprecation and recommended successor | Replaced model default; chat history and safety instruction | Mock chat route passed | Not a clinically validated model; live response behavior unverified |
| Uvicorn | None | 0.58.0 target | Local ASGI development server | Replaces Streamlit server | Local startup on 0.54.0 | Network integration blocked by sandbox; target version not installed |
| pandas, torchvision, torchaudio | Unpinned | Removed | Unused by trained text inference | Removed unused dependencies | Model/API tests passed | None for existing inference |
| python-dotenv | Unpinned (1.0.0 installed) | 1.2.4 target | Preserve local `.env` support securely | Explicit project-local path; process variables take precedence; disabled on Vercel | Missing-key path tested on installed 1.0.0 | Target clean installation pending |
| TensorFlow, Transformers, OpenCV | Not used | Not added | No image or alternate model workflow | No unnecessary runtime dependencies | Existing functionality preserved | Not applicable |
| shadcn/ui, Motion, TanStack Query, Router, charts | Not used | Reusable accessible components, React hooks, CSS transitions and semantic meters instead | No complex routing/server-cache/animation requirement; minimize dependencies | Native semantic controls, reduced motion, local state, score meters | Typecheck and build passed | Accessibility/browser review outstanding |
| Deployment configuration | Streamlit devcontainer, port 8501 | Vercel Vite + Python Functions, updated devcontainer | Stateless hosting | Server-only env, static output, API entrypoints and included assets | Local build and API test client passed | Actual Vercel CLI build/deploy and account-level rate limit not verified |

## Verification

- Original model artifact SHA-256 digests preserved in `backend/assets/manifest.json`.
- All 665,678 parameters exported to NPZ; vocabulary 7,426, classes 1,870. Asset bundle approximately 12.85 MiB before installed Python libraries.
- `npm install --package-lock-only --offline --ignore-scripts --no-audit --no-fund` succeeded using locally available locked packages. `npm run build` succeeded with TypeScript and Vite; generated JS 238.56 kB (75.16 kB gzipped) and CSS 18.22 kB (5.08 kB gzipped) in the last check. No clean network `npm ci` or vulnerability audit could run.
- Original PyTorch comparison: 36 single-input sequences (six preprocessed examples, 30 random token sequences); all top-three label orders matched, maximum absolute logit delta 0.000011444092, probability delta 0.0000013113022. These are numerical equivalence measurements, not clinical accuracy metrics.
- API tests: health, legacy compatibility, prediction, limited input, request validation, chat history, role enforcement, absent-key isolation, request-size limit and mocked provider request/error handling. The full suite passed 11 tests including original-model parity and the separately generated golden reference fixture. Chat provider mocked; no actual health data sent.
- Uvicorn and Vite preview started locally, but both shell loopback HTTP and in-app browser could not connect to the preview in this sandbox. UI visual checks and actual network integration are unresolved.
- Target Python package versions are pinned at direct-dependency level; no resolved transitive lock or clean-install test is claimed. Run a connected clean environment resolution and parity/API verification before deployment.
- GitHub Actions verification workflow added for clean Linux/Node 24/Python 3.14 installation, audit, build, API and golden-logit parity, and HTTP smoke testing. It has not yet been executed remotely.

## Release gates and retained limitations

1. Install pinned frontend dependencies from npm in a clean environment and run an audit; evaluate updating the offline-selected stable frontend versions to newer compatible releases and regenerate the lock.
2. Install `requirements.txt` in Python 3.14, resolve/lock transitive dependencies and run API and model parity verification. The existing Torch reference version may require its own compatible Python environment.
3. Test Vite production preview in desktop and mobile browsers against the actual FastAPI HTTP service. Validate Vercel preview routing, bundle size, function logs and live Groq response using a server-side key.
4. Before publicly exposing paid chat, configure Vercel Firewall rate limits or authenticated access. Enforce provider spending controls. No persistent shared rate limiter or auth was requested/configured.
5. Correct model defects only after recovering training data and evaluating the impact. The original model's single-input shape, padding, negation loss and synonym behavior remain intact by design. Dataset provenance, class accuracy, fairness, calibration, medical safety and licensing remain unestablished.
6. Revoke any historically committed Groq credential; the current implementation does not expose a key and ignores `.env` files. Review third-party and dataset redistribution rights before publishing.

## Official references consulted

- [Vercel Python runtime and bundle limits](https://vercel.com/docs/functions/runtimes/python)
- [Vercel Vite framework](https://vercel.com/docs/frameworks/frontend/vite)
- [Vercel Node.js supported versions](https://vercel.com/docs/functions/runtimes/node-js/node-js-versions)
- [Vercel Functions bundling](https://vercel.com/docs/functions/configuring-functions/advanced-configuration)
- [React versions](https://react.dev/versions)
- [Vite release policy](https://vite.dev/releases) and [Vite getting started](https://vite.dev/guide/)
- [Tailwind CSS Vite installation](https://tailwindcss.com/docs/installation/using-vite)
- [FastAPI releases](https://pypi.org/project/fastapi/), [Pydantic releases](https://pypi.org/project/pydantic/), [NumPy releases](https://github.com/numpy/numpy/releases), [NLTK releases](https://pypi.org/project/nltk/), [HTTPX releases](https://github.com/encode/httpx/releases), [Uvicorn releases](https://pypi.org/project/uvicorn/)
- [Groq model deprecations](https://console.groq.com/docs/deprecations) and [OpenAI-compatible API](https://console.groq.com/docs/openai)
