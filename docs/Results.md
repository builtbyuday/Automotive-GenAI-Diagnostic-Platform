Current 4.2 evidence is in [Release-4.2](Release-4.2.md). The following descriptions refer to earlier iterations.

For 4.1 see [the current verification record](Quality.md). The results below describe the 4.0 baseline.

# Validation and performance

The release was tested on Linux Python 3.12.16 with original synthetic fixtures. These results describe the tested environment only.

| Check | Result | Meaning |
|---|---|---|
| Automated requirements | 70 passed, 0 failed | 52 retained and 18 additional release checks |
| Regression replays | 9 matched per demo case | Includes expected rejection cases |
| Retrieval | 12 of 12 expected first matches | Curated prompts, no measured-pattern bonus. Not a generalization estimate |
| Attribution controls | 4 of 4 | Supported, invented, wrong citation and mixed claim probes |
| Provider reports | 0 live | No paid API or local LLM calls during validation |
| MCP | 4 tools | Independent SDK exercised the training server |
| FastAPI | Both workflows | Includes PDF ingestion, queue, chat, review, ticket, retest, closure and metrics |
| Local HTTP | 20 distinct case results, four workers | 1.006 s median, 1.565 s p95, 5.559 s elapsed for the recorded batch |
| Desktop interface | Simulated browser controls | JavaScript and HTTP interactions checked. Actual browser rendering and Windows execution unverified |

[HTML report](../reports/AutoDiag-Report.html) · [Raw retrieval evaluation](../reports/evaluation-offline.json) · [Loopback timings](../reports/load.json)

### Reproduce

~~~cmd
python -S run_report.py
python -S service_cli.py replay examples/ICE-suite.json
python -S service_cli.py replay examples/EV-suite.json
python -S evaluate_ai.py
python -S load_test.py --count 20 --workers 4
python -S adaptation.py
python -S preview.py
~~~

The load harness launches an ephemeral loopback HTTP server with temporary SQLite storage. It excludes user review, browser rendering and external providers. A new run overwrites its JSON output and will produce different timings. The adaptation exercise learns a softmax classification head on frozen vectors. It does not fine-tune a foundation model. The underlying encoder already saw the small synthetic corpus. Do not cite the head-only exercise as independent validation.

The actual optional LangChain, LangGraph, Chroma, external model, PostgreSQL, Neo4j, JWT issuer, Docker, hosted workflow, Prometheus and Grafana deployments were not verified. An ODX-D training subset is used for a single identifier and linear conversion inside a tiny PDX container. ReqIF identity matching does not imply general interchange compatibility. No live defect tracker, OEM diagnostic service or authorized field dataset was available.

Use the earlier paired benchmark instructions in [Service guide](Service-Guide.md) to assess time savings. Establish a baseline before making productivity claims.
