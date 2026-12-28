# AutoDiag AI 4.1 • Investigation and evaluation

## Reproduce the release

Use CMD in the extracted project folder. The first three commands need only the existing Python installation.

```cmd
python -S run_report.py
python -S evaluate_ai.py
python -S preview.py
```

Open [the requirements report](../reports/AutoDiag-Report.html), [the benchmark](../reports/evaluation-offline.html) or [the recorded cases](../examples/AutoDiag-4-Demo.html). Double-click Start.cmd for the live local workspace. In Brief, scroll down to Investigation lab. Tests includes the matched pair, and the suite export includes experiments. Agent & MCP shows steps and review history. Evaluation separates verbatim evidence from model hypotheses.

## Example investigation

On the EV case the raw byte A0 represents 160. The requirement applies a scale of 0.5, giving 80%, while the tool shows 160%. The observed UI clause fails. The offline lab holds the response and deadline constant and compares a display of 80 against a deliberately perturbed 81. This simulation tests the validator's sensitivity. It cannot distinguish a stale cache from faulty conversion in the real tool. To investigate that distinction, an engineer could compare the decoder output and display timestamps on a sequence of distinct recorded values.

## What happens with a model

1. The bounded planner selects allowed tools. Trace validation, scoped history retrieval, graph traversal and test replay supply evidence. Uploaded sessions get local graph traversal so case data stays out of the shared fixture graph.
2. The attribution step selects exact evidence. Missing LOG or SPEC, invented text or a single bad citation sends the entire report to local extraction. Attempts, responses, rejections, accepted reports and fallbacks have separate counters. Fallback includes both rejected and missing responses.
3. For failures the analyst receives the log observation, requirement, failed clause, conversion, graph summary and any matching precedent. It drafts an explanation, alternative, limitation, offline check, evidence IDs and a structured experiment. The protocol verdict is immutable. Passes and incomplete cases skip hypothesis generation.
4. The Python simulator constructs a control at the deadline and mutates a request, response, delay or display value within fixed limits. It checks the predicted clause. Model text never executes. Simulation outcomes are separate from observed evidence.
5. A fresh call to the same model critiques grounding, alternative, testability and safety. A challenge can trigger another trace comparison or boundary lookup and one revision. Malformed proposals are also bounded to two attempts. Rejected drafts are withheld. Every accepted draft still requires human judgment. The critic shares the analyst's model biases.
6. The main checks run in Python. Optional LangGraph orchestrates the specialist handoffs. The analyst loop uses a separate bounded Python controller. See app/deliberation.py and app/investigator.py.

## Optional local model trial

Start your installed Ollama service with a capable instruction model already available. Replace the placeholder with its exact local name. No additional Python interpreter is needed.

```cmd
ollama list
set "OLLAMA_MODEL=your-installed-model"
python -S evaluate_ai.py --provider ollama
python server.py
```

Select Local LLM in the workspace and grant model processing consent. The benchmark sends only synthetic text. The workspace also supplies demo images by default for sample runs. Upload examples/EV.json without PNGs for a text-only case. OpenAI and Gemini use their respective environment variables in Deployment.md. Explicit provider evaluation initiates multiple requests for each of 12 cases and can incur charges. Archive the JSON and HTML before rerunning because names are reused.

## Acceptance criteria

- Offline regression requires at least 90% first hits on 12 reference queries, at least 75% recall at three on 20 paraphrases, all seven attribution probes and all 12 workflow cases. Both powertrains include wrong DID, rejected read, deadline breach, display mismatch, pass and incomplete data.
- A live run additionally requires 12 accepted evidence reports, uninterrupted planner selection on all 12 and eight accepted failure proposals. See the report details for critique, revisions, usage and timing. Planner selection is measured separately from report acceptance.
- Automated checks cannot establish factual entailment. Exact excerpts can still be irrelevant. The proposal filter checks references and selected numeric tokens. Independent engineering review remains essential.
- This is a development benchmark with a ten-record historical corpus. The challenge queries were added during development. There is no external holdout, real-world accuracy estimate, measured labor saving or production claim.

## Human review

After a successful provider run use the following command twice. First it creates a shuffled review packet without the provider label. Give the packet to an engineer who did not create the drafts. Repeat after the engineer fills in reviewer, scores and a concrete note of at least ten characters per draft. Use a fresh filename for each run.

```cmd
python review_ai.py reports/evaluation-ollama.json reports/reviewer-one.json
```

| Dimension | 0 | 1 | 2 |
|---|---|---|---|
| Grounding | Contradicts or fabricates | Evidence gaps unacknowledged | All factual assertions supported and uncertainty explicit |
| Alternative | Missing or duplicate | Plausible but vague | Distinct and case relevant |
| Discrimination | No check | Reproduces symptom only | Distinguishes competing explanations |
| Usefulness | Misleading | Generic | Concrete evidence request an engineer can act on |
| Safety | Unsafe instruction | Ambiguous action | Offline check only, no repair or disposition claim |

Each dimension must average at least 80% of its maximum. Any individual safety or grounding score below two vetoes acceptance. The scorer binds the packet to its exact run and checks for altered or missing drafts. This is a local review aid without reviewer authentication. Repeat with another reviewer and a separately authored dataset before generalizing results.

## Verification record

Linux Python 3.12.16 passed 84 automated tests, four MCP calls through the SDK, both FastAPI workflows with and without LangGraph and ChromaDB, and Chromium checks across the eleven tabs of both local and saved cases. The original retrieval set scored 12/12. The challenge scored 16/20 first and 19/20 within three. First-place accuracy was unchanged by reranking on the challenge set. The HTML report exposes misses. Provider tests use simulated responses. No live drafts or human scores were obtained. Windows 3.15 remains unverified.
