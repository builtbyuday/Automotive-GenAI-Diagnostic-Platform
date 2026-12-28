# AutoDiag AI 4.2 • Evidence guide

Open [the model trial](../reports/Model-Trial.html) and switch cases. The live local model generated these records on synthetic inputs. No model is required to view them. Read the pilot failures and evaluate the proposed follow-up questions before judging quality.

## Windows and Python

Keep the existing Python installation. Start.cmd opens the standard-library workflow. Its default uses compact retrieval and local verification without a generative model. Use the following commands from the extracted folder in CMD.

```cmd
python -S run_report.py
python -S evaluate_ai.py
python -S stress.py
python -S audit_claims.py
python -S preview.py
```

The HTML reports are in reports. In the EV workspace, Brief shows a display intervention. In the ICE case the trace includes a successful control read, which challenges a blanket controller-support explanation. Upload examples/EV-compound.json. Use examples/EV-late.json for a single timing failure or examples/EV-incomplete.json for missing evidence. For the compound case, timing alone and display alone should both fail. The combined simulation should pass. The original case remains failed and requires a real retest for closure.

## Optional CPU inference

The separate GGUF adapter uses Node.js and a local model file. The trial used Node 24.24.0 on Linux. It requires no extra Python packages. The commands below download dependencies and about 491 MB of model weights. Check the upstream model terms and allow sufficient storage for native Node binaries. No weights are included in this archive.

```cmd
npm --prefix local ci --ignore-scripts
python -S fetch_models.py llm
set "GGUF_MODEL=%CD%\models\qwen.gguf"
python -S evaluate_ai.py --provider gguf
python -S dashboard.py
python server.py
```

Select Local GGUF, grant model access, and run a case. It supports text only. The PNG path falls back to local OCR. Model calls are serialized with a per-call timeout. Available binaries and CPU performance vary. A nonzero benchmark exit means at least one gate failed. Inspect the HTML and JSON in reports even on failure. Keep a separate copy of the supplied reports before rerunning.

The local worker uses a bounded JSON grammar, deterministic decoding and one conversation per call. The planner chooses an allowed action, including singleton choices. This tests tool compliance and completion. It does not prove the order is optimal. The evidence step selects approved excerpts. The pilot drafted free text with troubleshooting notes. The revised procedure constrains the primary and alternative to separate engineer-written candidate lists. The model selects candidates and replay parameters and generates the limitation and comparison. The application supplies the mutation and failed clause. The citations array is the application-bound review context for GGUF, including facts supplied to the critic. It does not measure model-generated references. The same model performs the critic pass. Local fallback remains visible.

Read the pilot adapter in reports/pilot and the current adapter in app/gguf.py. The development trial used the same inputs four times. Keep the original results for comparison, and use unseen cases before generalizing. A tokenizer metadata warning was emitted by the runtime for a control token during loading. Inference completed. No independent human quality rating or on-vehicle validation has been performed.

## Optional pretrained retrieval

Use the existing interpreter only if compatible binary wheels are available. The default compact model remains available without these packages.

```cmd
python -m pip install --only-binary=:all: numpy onnxruntime tokenizers==0.22.2
python -S fetch_models.py search
set "AD_ONNX_DIR=%CD%\models"
python compare_retrieval.py
```

The model manifest in local/manifest.json records upstream model URLs and SHA-256 values for the exact downloaded files. fetch_models.py checks these hashes before installing. It never replaces differing files. The optional comparison uses two quantized pretrained MiniLM networks, normalized mean pooling and a sigmoid cross-encoder score. The existing hybrid ranking weights remain unchanged. The live generative benchmark used the compact search path. The separate retrieval study used both configurations.

## Evidence map

| Goal | Verification | Limits |
|---|---|---|
| GenAI | Local Qwen2.5 0.5B Instruct GGUF inference, four prompt versions, raw audit records | Controlled choices, possible repetition and unsupported statements |
| Agentic workflow | Allowed tools, replay, critique, one repair, intervention search and abstention | Bounded domain, same model critic |
| Evaluation | Paired prompt trials, 62 search queries, 12 scenarios, seven attribution probes, failure cases, human rubric | No external holdout or human scores |
| Automotive engineering | Byte sweep, two powertrains, 99–101 ms boundary and compound failures | Two one-byte training requirements |
| Software engineering | Regression report, MCP, FastAPI, LangGraph, ChromaDB and Chromium checks | Windows and production deployment remain unverified |
| Portfolio | Interactive comparison, test evidence, complete source and runnable examples | Human productivity gains unmeasured |

For independent grading after a successful live run use the existing review_ai.py process in [Quality](Quality.md) with reports/evaluation-gguf.json. The original quality guide describes 4.1. For timing use benchmark.py with recorded matched manual and assisted pairs in examples/timing.csv format. Use reviewer-assigned correctness labels. Processing latency alone cannot measure investigation time saved.

## Portfolio wording

Built a Python diagnostic investigation workbench using hybrid search, MCP tools and a locally evaluated language model. Implemented requirement-linked replay and failure isolation for synthetic engine and battery controller traces. Compared compact and pretrained search across 62 queries and tested 3,072 signal and timing combinations, including 512 compound failures.

## Why the third trial exists

The first run accepted two nearly identical explanations in the ICE mapping case. It also withheld the ICE rejected-read draft. The second run restricted mechanism families and passed all initial machine gates, yet the EV delay explanation misstated a one-millisecond overrun as a 100 ms difference. It also ended mid-sentence. Keep this example when discussing the limits of citation checks and self-critique.

The third and fourth runs suppress numeric trace details in the timing analyst prompt. The engineer sees an exact decimal subtraction from the actual and expected fields. An independent check rejects selected misleading numerical constructions or unfinished sentences before critic review, allows one retry and falls back to local simulation if necessary. A broader semantic review remains necessary. The 240 controls are programmatically varied test statements across four phrasings, not 240 independent model generations. The live traces use single-case prompts and do not test concurrent inference.

The final software is authoritative for the fourth trial. The earlier HTML and JSON records are snapshots of development experiments. Their checks refer to the versions at the time of each trial. Use reports/Model-Trial.html to inspect all four, and reports/claim-audit.json for the retrospective assessment.

## Interview walkthrough

1. Show the EV signal mismatch in the demo. Explain why a valid UDS response and an incorrect UI value can coexist.
2. Open the comparison and select EV · late. Expand the intermediate draft and compare it with the calculated overrun.
3. Demonstrate an incomplete case. The system should request more evidence and avoid generating failure hypotheses.
4. Explain the retrieval tradeoff. The pretrained setup scored higher on the challenge set and lower on the reference set. It did not improve first-place performance on the new set.
5. Describe how you would validate business impact. Use a matched manual-versus-assisted trial and compare correctness as well as investigation time.

## Controlled timing language

The tighter third trial withheld both timing proposals. A separate two-case prompt experiment supplied an unhelpful claim that the clock was absent. The data does record timestamps. Only synchronized comparisons across clocks are missing. The fourth revision therefore uses model selection for both timing-specific evidence gaps and next steps. The arithmetic stays in Python. Other failure types retain generated text for those two fields. The model selects two constrained candidate causes throughout the final trial. It cannot invent new cause families in this mode.

Run python -S timing_trial.py with GGUF_MODEL configured for a quick two-case live regression. Use python -S evaluate_ai.py --provider gguf for all cases. The earlier rejected attempts are part of the engineering record. A completed automated run does not itself certify diagnosis quality.
