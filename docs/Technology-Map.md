Current 4.2 evidence is in [Release-4.2](Release-4.2.md). The following descriptions refer to earlier iterations.

# What to demonstrate and what to disclose

| Capability | Working example and implementation | Verification boundary |
|---|---|---|
| Structured GenAI and prompts | app/investigator.py, app/copilot.py and app/providers.py. See also app/deliberation.py for paired replay and critique. Choose a provider to select evidence, propose actions and generate typed outputs. | Local default is constrained evidence assembly. Provider contracts tested with mocks. No live LLM result claimed. |
| Local model and cloud adapters | Local Ollama, OpenAI and Gemini selectable. Use environment settings and consent. | An Ollama model must already be installed and served. |
| Advanced RAG | app/retrieval.py fuses BM25 and transformer candidates and reranks pairs. app/agents.py combines follow-up and complaint, with ECU filtering and cited answers. | Compact, related training and evaluation examples. No enterprise benchmark. |
| Transformer and fine-tuning exercise | train_attention.py trains two original models. adaptation.py trains a new supervised head over frozen vectors. | Optional local model directories can replace both compact encoders. No foundation-model training. |
| Agentic investigation | app/investigator.py chooses bounded actions. app/agents.py coordinates specialist checks and conditional stopping. | Local policy and deterministic specialist functions tested. The LangChain runnable and LangGraph runtime are optional. |
| MCP | engineering_mcp.py, app/bridge.py and verify_mcp.py. Four stdio tools. | Independent client verified. Local catalog rather than real engineering tenants. |
| Knowledge graph and GraphRAG | app/engineering.py and app/agents.py. Ask which release or fault connects to the requirement. | Local typed traversal tested. Neo4j persistence adapter optional. |
| Multimodal | app/vision.py. Compare OCR against log bytes, including a misleading character. | Tesseract and fixture cache tested. Cloud vision unverified. |
| Evaluation and guardrails | evaluate_ai.py, app/investigator.py and tests/test_portfolio.py. Check evidence, unsupported claims and attribution. | Seven negative and positive probes, limited intent filters and test cases. No universal safety guarantee. |
| Role-based review | Team-Demo.cmd, app/queue.py and app/lifecycle.py. Exercise review, rework, passing retest and closure. | Local separation tested. OIDC verifier needs a tenant. |
| Memory and LLMOps | Ask and Metrics panels. Read tool trace, attribution results, per-user history and usage metadata where supplied. | Local SQLite and FastAPI metrics checked. PostgreSQL, Prometheus and Grafana setup unverified. |
| Automotive interchange | app/catalog.py, data/enterprise and /sim routes. Compare EV catalog discrepancy and view affected tests. | Limited training profile only. No general ODX, PDX or ReqIF compliance. |
| Delivery | Dockerfile, compose.yaml and .github/workflows/tests.yml | Configuration provided. Full container and hosted pipeline not executed. |

The earlier 3.0 clips and guides describe the base retrieval engine and technical design. For the current run commands and scope use the 4.0 README.
