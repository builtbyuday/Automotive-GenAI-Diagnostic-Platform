# High-level design

![Investigation flow](design4.svg)

The browser calls the built-in loopback service or the FastAPI adapter. Both pass work requests through one authorization boundary. The service retrieves a catalog requirement using a local MCP session, validates trace data, checks visual evidence and ranks related cases. A bounded planner selects from pending actions. Only a matching history pattern adds a regression. A second specialist workflow decides whether the evidence is eligible for a simulated issue. The human gate and issue state machine remain deterministic. The local mode runs with no cloud model.

### Low-level design

| Module | Contract |
|---|---|
| server.py and api.py | JSON routes, bearer identity, body limits and local dashboard |
| app/queue.py | Project-scoped state, review transitions, user and time |
| app/service.py | Single-DID parsing, validation clauses, explicit unknowns and replay vectors |
| app/retrieval.py | Attention encoder, BM25, reciprocal rank fusion and pair model. The final rank also considers measured pattern and exact ID |
| app/bridge.py and engineering_mcp.py | Short-lived stdio sessions, tool discovery and allowlisted read-only calls |
| app/engineering.py | Typed requirement-to-vehicle graph. Traversal is over the reference catalog, including baseline faults |
| app/investigator.py | Maximum seven planner iterations, retry when history does not match, image reconciliation, exact citation gate |
| app/agents.py | Specialist handoffs, gated short-term memory, graph and manual answers and local issue draft |
| app/catalog.py | Training ODX-D and PDX parsing, ReqIF identity comparison and proposed-change check |
| app/lifecycle.py | Per-user follow-ups, simulated tickets, retest and metrics |
| app/optional.py and app/providers.py | Deployment adapters and a loopback model gateway |

### Agent and model design

The main planner can delegate to MCP, vision, retrieval and test tools. A model can choose the next allowed tool. The deterministic fallback uses an evidence-dependent order. The five handoffs cover specification, trace, dependency impact, precedent and regression. A pass skips the last two. Missing evidence stops further checks. The handoffs are bounded software specialists, not five independently hosted LLMs. The optional LangGraph state loop uses a LangChain runnable. Local execution uses ordinary Python.

Generation is constrained to evidence selection and typed outputs. The model can propose a test vector in the service desk, while code calculates the expected verdict. The Ask endpoint routes by intent, rewrites historical searches with the complaint, follows the previous topic for short references and selects source IDs. The final reply uses the records behind those IDs. Only the same user in the same project and case can load prior turns. The full history is stored, the most recent 30 turns are returned and five are supplied for follow-up resolution. An unsupported question receives an abstention. Filtering a few instruction patterns is a defense in depth, not a complete injection detector.

### Persistence and event semantics

Work items store immutable investigation payloads. Decisions append a note while atomically moving the review state. Each project and case has at most one simulated ticket. A retest must use a new session ID, identical requirement and matching request positions. All linked transactions must pass. Previously generated positive and negative vectors must produce their expected verdicts. Rework preserves earlier attempts. Closing changes the ticket, never the original finding. The row linkage check is a training convention. A production workflow should correlate stable operation identifiers and independently verify source provenance.

### API quick reference

Use Authorization Bearer with the private session token. All calls stay local in default mode.

| Method and route | Purpose |
|---|---|
| GET /work and GET /work/stats | Queue, role and recent project metrics |
| POST /work/run | Start with {"vehicle":"EV"} or include a complete case object |
| POST /work/get | Read a case by id |
| POST /work/ask | id, question and optional provider plus consent |
| POST /work/compare | id and base64 candidate file under file |
| POST /work/review | id, decision Reviewed or Returned and note |
| POST /work/ticket | Create or return the local simulated issue for id |
| POST /work/retest | id and a corrected case, or fixture true for built-in demos |
| POST /work/close | id and a review note under note |
| POST /sim/requirements and /sim/exchange | vehicle. Read a simulated work item and training requirement exchange |
| POST /sim/issue | id. Read the local issue in a Jira-style envelope |
| GET /metrics | FastAPI only. Authenticated Prometheus exposition |

The simulators approximate integration boundaries. They do not implement complete external APIs. An actual account, vendor compatibility assessment and approved data contract are necessary for live integration.
