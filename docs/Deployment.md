# Run modes

### Standard-library desktop

Open the extracted project root with CMD. Run **python server.py** or double-click Start.cmd. This engine uses SQLite and a browser. Local models means bundled attention weights and deterministic orchestration, without a running generative language model. Standalone previews are read-only. The server writes cases.sqlite in the working copy. Keep the folder private. Do not run in a shared folder.

**Team-Demo.cmd** creates separate analyst, reviewer, viewer and second-project analyst URLs. Stop the other server first. Use different tabs and keep links secret. Only use generated demo identities with synthetic records. The team mode disables older single-owner pages. Each invocation regenerates role tokens. The database survives restart.

### Opt-in language models

Environment settings must exist before starting the server. The application never reads a .env file automatically. Configure secrets through a local secret store. Never commit them. Cloud requests can include whole image attachments, excerpts, questions, planner context and synthetic records. Charges may apply. The main workspace requires explicit consent. Older pages use the provider selection itself as authorization.

| Provider | Configuration |
|---|---|
| OpenAI | OPENAI_API_KEY and OPENAI_MODEL for an enabled Responses API model |
| Gemini | GEMINI_API_KEY and GEMINI_MODEL for an enabled generateContent model |
| Local LLM | Install Ollama separately if desired. Set OLLAMA_MODEL to an already available compatible model. Calls use the loopback chat endpoint on port 11434. Pick a model with image support for visual input |

Use **python evaluate_ai.py --provider ollama**, **--provider openai** or **--provider gemini** for opt-in synthetic text evaluation. Local fallback is recorded separately. Confirm actual model participation in the JSON file and the Evaluation panel. A missing provider does not block the local investigation.

The optional encoder and reranker use operator-provided local model directories and require requirements-models.txt. Configure AD_ENCODER_DIR and AD_RERANK_DIR together as absolute paths. Use compatible sentence and single-logit classification models respectively. No model downloads are initiated by these adapters. The per-tool subprocess design reloads models and is best suited to compact examples. For larger deployments use a managed inference process and measure startup overhead. The adapter has not been run against external weights here.

### Optional Python stack

Use a virtual environment created from your existing Python if compatible wheels are available. Do not change the system interpreter for the local demo.

~~~cmd
python -m venv .venv
.venv\\Scripts\\activate.bat
python -m pip install --only-binary=:all: -r requirements-full.txt
python verify_full.py
python verify_mcp.py
python verify_stack.py
python -m pytest -q
python server.py --fastapi
~~~

If optional packages do not support your interpreter, keep the default mode. The full stack can also run inside the supplied Docker configuration. AGENT_RUNTIME=langgraph enables the LangChain/LangGraph specialist loop. HISTORY_DB=chroma switches the history similarity computation to an ephemeral Chroma collection per request. VECTOR_DB=chroma and WORKFLOW=langgraph enable the prior manual and log dashboard integrations. The in-memory defaults need none of these dependencies.

### Optional container lab

Requires Docker Compose, network access for packages and images, and sufficient RAM. Stop any local service on port 8765 first.

~~~cmd
python setup_stack.py
docker compose --env-file .env.portfolio up --build
~~~

The first command creates local demo credentials once. Keep .env.portfolio and deploy/token.txt private. The latter is mounted read-only by Prometheus. Open http://127.0.0.1:8765/# followed by the AUTODIAG_TOKEN value from the generated file. Open http://127.0.0.1:3010 and use the Grafana admin identity with BOARD_SECRET. The provisioned board tracks the latest project cases. Stop with **docker compose --env-file .env.portfolio down**. Named volumes persist. Protect or retire them according to your local policy.

The optional stack uses PostgreSQL for work records, Neo4j for synthetic graph persistence, Chroma for in-process vector ranking, FastAPI, Prometheus and Grafana. The older dashboard retains SQLite. The graph stores only shared synthetic catalog triples. Keep it separate from real company graphs. Schema creation is demo-level initialization and does not migrate existing SQLite records. Container execution and hosted CI were not verified.

### Enterprise identity boundary

The optional bearer-token verifier accepts RS256 tokens from a preconfigured trusted HTTPS JWKS endpoint. It requires OIDC_ISSUER, OIDC_JWKS and OIDC_AUDIENCE. Supply a verified access token as an Authorization header via an authorized API client. A compatible identity provider such as Keycloak must issue sub, exp, iat, aud, iss, autodiag_project and realm_access.roles. Supply just one of autodiag-reviewer, autodiag-engineer or autodiag-viewer per demonstration user. This adapter does not implement an interactive SSO login flow or provision an identity tenant. No external identity provider has been tested. The optional identity mode disables legacy routes. Deploy separately from the single-owner monitoring demonstration.

### Before any real pilot

Restrict access to trusted, authorized data. Add managed secrets, TLS, tenant-safe storage and retention controls, session expiry, data redaction, dependency pinning, an identity review, internal security testing and a rollback plan. Obtain approval before connecting engineering systems. The application does not write to an ECU or create external issues.
