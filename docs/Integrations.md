# Optional integrations

The local dashboard is the default. Run all commands from the extracted project root.
Environment settings must be made in the same CMD window before starting the server.
The .env.example file is a reference. Nothing reads a .env file automatically.

## Models and retrieval

Use the provider's own API credentials and a model identifier enabled for your account.
Set OPENAI_API_KEY and OPENAI_MODEL for OpenAI, or GEMINI_API_KEY and GEMINI_MODEL for Gemini,
using your Windows environment settings. Restart the terminal after a persistent change.
The built-in HTTP adapters need no SDK. Select the provider in the dashboard.
Only the question and applicable built-in training text go to the provider. API use may cost money.
Keep all inputs synthetic. If you see a fallback warning, the displayed answer is local.
Usage metadata is in the JSON under usage when returned by the selected API.

The manual index is a pre-extracted copy of the bundled PDF pages. Maintain both files together.
Questions are normalized with a small synonym map. The local ranker uses normalized word overlap and
title bonuses after vehicle and code filtering. Optional Chroma adds a vector rank using deterministic
512-dimensional hashed token features, not neural embeddings. The collection is private to a request
and deleted after the query. Uploaded PDF pages are split into 800-character windows at stride 650.
Uploaded text can appear as a cited excerpt only. The LLM selects one to three exact sentences from
the highest-ranked trusted entry. Unsupported output falls back to the local excerpt. This is
extractive RAG with a fixed workflow. The app does not generate free-form repair instructions.

## Python extras

For PDF upload alone use `python -m pip install pypdf`. For optional packages try this with your existing
interpreter. The environment isolates packages while reusing your installed Python version.

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --only-binary=:all: -r requirements-full.txt
set VECTOR_DB=chroma
set WORKFLOW=langgraph
set ANONYMIZED_TELEMETRY=False
python verify_full.py
python server.py --fastapi
```

If binary packages are unavailable, keep using the local mode in a new CMD window.
The optional dependencies have version ranges, no verified Windows lockfile.
FastAPI serves the dashboard at the printed private link and endpoint documentation at /docs.
For an alternative UI, start a second activated terminal and run
`python -m streamlit run streamlit_app.py --server.address 127.0.0.1`.
Paste only the private token from the service terminal into the sidebar on your own machine.

## API

Send Authorization with the value Bearer followed by a space and the terminal token.
GET /history returns recent results. POST /analyze accepts JSON, for example

```json
{"vehicle":"ICE","demo":true,"provider":"offline","question":"Explain P0301","approve":false}
```

For uploads omit demo and supply can, dbc and uds as strings and pdf as base64. Set aligned to true
only when the CAN and UDS clocks match. Vehicle is ICE or EV. Provider is offline, openai or gemini.
For the default server use 127.0.0.1:8765. Do not use a remote machine.

## Optional isolated container

Docker uses a separate container runtime. It does not install another system Python. Build from the root.
Set AUTODIAG_TOKEN to a long random URL-safe secret in your local environment first. Keep the port bound
to loopback. The image uses Python 3.12 for the optional stack.

```cmd
docker build -t autodiag-ai .
docker run --rm -p 127.0.0.1:8765:8765 -e AUTODIAG_TOKEN -v autodiag-cases:/cases autodiag-ai
```

Open http://127.0.0.1:8765/# followed by your token. Provider variables must be explicitly passed
with -e if wanted. The default container enables ChromaDB and LangGraph. It serves the FastAPI dashboard.
The release contains a GitHub Actions workflow under .github/workflows. A repository and public
visibility have not been selected. Review the data before publishing.

## Learning exercises

1. Change a copy of the ASC file to declare three bytes with four payload bytes. Confirm rejection.
2. Change the synthetic UDS DTC bytes to an unmapped value. Confirm that the raw code survives.
3. Add a vehicle-specific manual page and a labeled query in tests/test_release.py. New release checks
   use a docstring with ID, title and expectation separated by vertical bars.
4. Compare one offline result with a provider response. Inspect provider, usage, elapsed_ms and sources
   in the downloaded JSON. Check the warnings before drawing conclusions.
