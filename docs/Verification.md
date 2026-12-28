# Verification notes

The release was checked against synthetic samples on Linux with Python 3.12.16.

| Verification | Result |
|---|---|
| Standard library regression suite | 52 of 52 passed, including the prior 37 checks |
| Retrieval on 12 labeled prompts without measured-pattern bonus | 12 first matches, recall at 3 of 1.0, mean reciprocal rank 1.0 |
| Claim validation controls | 4 of 4 expected outcomes for supported, fabricated, wrongly attributed and mixed evidence |
| MCP client interoperability | Python SDK 1.29.0 negotiated 2025-06-18 and called all four tools |
| OCR | Tesseract processed four original fixtures. The EV display yielded AO for A0. An explicit warning protects the log-based finding. |
| User interface | Seven views exercised with simulated DOM controls, recorded HTML and real local HTTP calls, including review transitions |
| Eight MP4s | Decoded and sampled locally. Each runs 18 seconds. |

The tests are regression checks on a small, related synthetic dataset. Retrieval performance is not a generalization estimate. Offline attribution measures a constrained extractor. There were no live provider results. No real vehicle, production engineering system, Windows launch, actual browser rendering, container build, external CI, Streamlit, ChromaDB or LangGraph run was verified for this release.

For a meaningful pilot, define separate training and evaluation vehicle programs. Include unresolved, contradictory, no-match and cross-variant examples. Have engineers label the source documents and grade the final investigation blind to method. Compare correctness, support rate, rejection rate, latency and time to verified disposition. Report misses as well as averages.
