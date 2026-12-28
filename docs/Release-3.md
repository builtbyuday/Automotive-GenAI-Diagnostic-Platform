# AutoDiag AI 3.0
### A passenger-vehicle service investigation and validation workbench

Use linked records to establish where a service operation diverged, identify related incidents and prepare an evidence-backed handoff. The example deliberately separates service-tool faults from vehicle faults. Every dataset and image is synthetic. The software is read-only toward vehicles. No ECU connection, repair procedure, repair approval or automatic defect closure is included.

[Open the saved demo](../examples/AutoDiag-3-Demo.html) · [Verification report](../reports/AutoDiag-Report.html) · [System diagram](flow.svg) · [Evaluation detail](../reports/evaluation-offline.json)

## First five minutes on Windows

1. Extract the entire ZIP to a writable folder. For an immediate preview, open examples/AutoDiag-3-Demo.html in a browser. Select the EV case and click **View recorded case**. The preview holds saved synthetic outputs. It does not start a server or accept new evidence.
2. For live local runs double-click **Start.cmd** or run **python server.py** in CMD from the project root. Keep the terminal open. If needed, copy the full private URL including the fragment after # into a browser. Do not share it. Stop the process with Ctrl+C.
3. Pick Petrol or Electric. Leave inputs blank and run an investigation. **Brief** explains the measured mismatch. **Search** shows the vector and ranking detail. **Evidence graph** exposes requirement paths. **Visuals** displays the original PNG next to OCR. **Agent & MCP** shows tool selection. **Evaluation** checks attribution. **Tests** shows expected vs replay verdicts.
4. Export the case JSON and record a review note. Returned records remain in the audit log. Submit corrected evidence as a new investigation. Reviewing a case does not override the technical result. Open **Service desk** for the previous multi-file import or **Vehicle logs** for CAN plots and the manual assistant.
5. Run **Run-Report.cmd** to recreate the HTML test report. All commands use python rather than the Windows py launcher. Default service and tests use the Python standard library and bundled weights. No pip installation or second Python version is required. Linux Python 3.12.16 was exercised. Windows Python 3.15 and browser layout still need independent verification.

## Two investigations

| Case | Observed evidence | Engineering question |
|---|---|---|
| ICE / ECM | First read succeeds. Row 6 sends 22 F102 where ST-101 revision 3 expects 22 F101. Negative response 7F 22 31 follows. | Does the loaded variant table match the approved release? The wrong request blocks conclusions about support for the intended DID. |
| EV / BMS | ST-202 revision 3 scales raw A0 (160 decimal) by 0.5. The tool shows 160% instead of 80%. | Is a conversion missing in the display path? OCR can confuse A0 with AO. Trace bytes remain authoritative. |

To upload, start with examples/ICE.json or examples/EV.json and choose the matching vehicle. Update the synthetic session or tool display. Keep the original catalog requirement intact. Change the EV tool display to 80, save a copy and rerun. The case should pass and the agent skips the defect search and test generation. Clear the display to null to see the evidence gap. An incomplete case can only be returned. The graph describes the reference catalog, not an assertion that a new case contains every reference fault. See [input formats](Service-Guide.md) for constraints. Multipart upload is not required. Combined HTTP body limit is 3 MB including base64.

## Eight capabilities and videos

Each link opens an 18-second silent, rendered walkthrough of the synthetic example. The clips use local results and explanatory captions. No screen capture, live model call or OEM content is portrayed.

| Video | What runs | Where to look |
|---|---|---|
| [01 · Transformer embeddings](v3/01-Embeddings.mp4) | A compact trained attention encoder maps the complaint to a normalized 16-dimensional vector. | app/retrieval.py, train_attention.py |
| [02 · Hybrid RAG](v3/02-Hybrid.mp4) | BM25 and cosine retrieval within one ECU. Reciprocal rank fusion combines top-four lists. The matching prior resolution is supplied to the report with a case ID. | app/retrieval.py, app/investigator.py |
| [03 · Reranking](v3/03-Reranking.mp4) | A separate learned joint encoder scores complaint and incident together. Final ranking uses fusion, pair score, measured pattern and exact ID bonus. | Search table and data/intelligence/weights.json |
| [04 · Agentic investigation](v3/04-Agent.mp4) | A bounded policy requests evidence, retries weak retrieval once and adds a replay only if the pattern matches. Optional LLM chooses from pending actions. Human review is mandatory for disposition. | app/investigator.py |
| [05 · Knowledge graph](v3/05-Graph.mp4) | In-memory typed triples and breadth-first traversal connect software, ECU, requirement, DID, fault, incident and tests. Paths inform change impact. | app/engineering.py |
| [06 · Multimodal evidence](v3/06-Visual.mp4) | Local OCR reconciles image labels with tool logs. Optional vision-capable models describe visible connections. Observations cannot override protocol evidence. | app/vision.py |
| [07 · LLM evaluation](v3/07-Evaluation.mp4) | Per-source exact attribution, missing evidence coverage, unsupported claims, synthetic negative controls and retrieval evaluation. | evaluate_ai.py |
| [08 · MCP](v3/08-MCP.mp4) | A real local stdio client discovers and calls four read-only engineering tools. | engineering_mcp.py, app/bridge.py, verify_mcp.py |

### Boundaries and deployment

The small, domain-specific encoders use one single-head, position-free self-attention block with residual connections, tanh feed-forward projection and mean pooling. They learn from 50 short synthetic phrases. The pair model trains on positive and negative combinations. Unknown terms are skipped. Neither model is suitable for general language understanding. The vocabulary, evaluation questions and incidents are related. Scores are not probabilities. Training can be reproduced with **python train_attention.py** in an environment with NumPy. Only the optional rebuild uses NumPy. The local retrieval corpus has ten incidents. There is no enterprise-scale vector index. Optional ChromaDB and LangGraph settings apply only to the earlier vehicle dashboard.

**Team demonstration.** Stop the main service and launch Team-Demo.cmd. Use each private link in a separate tab. The Delta analyst submits a case, the Delta reviewer records a decision, the observer reads only and the Orbit engineer sees a different project. Legacy routes are disabled in team mode. Role tokens change on restart. Local SQLite stores case data, attached images and notes unencrypted, with no automatic retention policy for 3.0. Use only synthetic records. Keep private tokens, database files and exports out of source control. The default local owner can create and review. This is a prototype, without production SSO, tenant-grade storage, formal safety validation or remote deployment.

**Vision.** New PNGs require Tesseract on PATH for local OCR, or an explicitly enabled cloud vision model. Without Tesseract, the four exact supplied PNGs use cached OCR matched by file digest. Other images are marked unverified. OCR reads labels, not wiring topology. Synthetic connector drawings are not real schematics. Use images below 2 MB each and 8 megapixels. Only upload trusted, authorized samples. The optional rebuild make_cards.py requires Inkscape and Tesseract.

**Cloud.** Set OPENAI_API_KEY and OPENAI_MODEL or GEMINI_API_KEY and GEMINI_MODEL in the process environment. Choose a compatible model, restart the server, select its provider and check consent. The .env.example file is reference only. The selected provider may receive whole attached images, extracted evidence sentences, prior case resolution and decision context. API charges may apply. Invalid tool names or unavailable providers trigger local fallback. Live provider operations were not verified. Never treat provider output as a repair decision.

**MCP.** Start an external local MCP host with command python, arguments containing the absolute path of engineering_mcp.py. Transport stdio, revision 2025-06-18. Tools baseline, history, impact and test_plan use only the local catalog. Example arguments for impact are {"vehicle":"EV","node":"ST-202@3","depth":4}. The SDK interoperability test requires mcp 1.x. No credentials for external engineering systems are included.

## Reproduce validation

~~~cmd
python -S run_report.py
python -S evaluate_ai.py
python -S preview.py
python -S benchmark.py
~~~

The first command tests both the retained application and the new workflow. The second writes reports/evaluation-offline.json. The third rebuilds the standalone demo. The fourth times the previous service validation engine only. Measure actual investigation productivity using matched manual and assisted case pairs as described in docs/Service-Guide.md. No productivity improvements are claimed.

For a paid, opt-in model evaluation with synthetic text only, run **python evaluate_ai.py --provider openai** or **python evaluate_ai.py --provider gemini**. No images are included in these evaluation calls. Inspect the provider-specific JSON, especially live_reports and warnings. A fallback is excluded from the live count. Citation checks accept exact excerpts only. They cannot determine whether the underlying source is true or establish a general hallucination rate.

The local test run used 12 curated queries and four attribution probes. See [release verification](Verification.md) for coverage. Optional FastAPI, Docker and model instructions are in [Integrations](Integrations.md). The previous [vehicle log guide](Vehicle-Guide.md) remains available.
