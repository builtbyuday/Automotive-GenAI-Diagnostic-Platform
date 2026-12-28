Current 4.2 evidence is in [Release-4.2](Release-4.2.md). The following descriptions refer to earlier iterations.

# AutoDiag AI 4.0 · Portfolio and interview guide

### Resume entry

**AutoDiag AI 4.0 | Independent automotive GenAI engineering project**

- Built a Python diagnostic investigation workbench that correlates passenger vehicle UDS transactions, service tool output and versioned training requirements.
- Combined compact transformer embeddings, BM25, rank fusion, a learned pair scorer and dependency graph traversal to retrieve prior incidents and trace affected tests.
- Integrated a read-only MCP server, evidence-scoped follow-up questions, optional language model adapters, role-based review and a simulated issue lifecycle.
- Verified 70 automated checks and replayed two nine-case synthetic regression suites. Benchmarked 20 local investigation requests at four concurrent workers.

Use these claims only for work you can explain and demonstrate. Identify AI-assisted implementation where relevant. No employer data, deployment or actual business savings are implied.

### Three-minute demonstration

**0:00–0:40 · A technician sees 160% charge.** Start the EV investigation. Decode hexadecimal A0 to decimal 160. Multiply by the approved 0.5 scale. Explain why the observed display conflicts with the value 80 even though the ECU reply met the deadline.

**0:40–1:20 · Check the evidence.** Show the screen capture, the OCR ambiguity and the trace bytes. Open Search to compare lexical scores with semantic matching. Ask which similar defect was resolved. Explain why a precedent cannot confirm the present cause.

**1:20–2:00 · Challenge the requirement.** Show the reference software revision and the EV candidate file. Compare the changed factor and trace the eight baseline tests. Show how a valid negative test can expect a failed verdict.

**2:00–2:40 · Demonstrate controlled closure.** Record a review note. Open a local issue, run a different synthetic session and close with a second note. Show that the original result is still FAIL. For a fast interview, use the saved Ticket view to step through recorded stages.

**2:40–3:00 · Explain the boundary.** Show the HTML report. Distinguish offline evidence selection, mocked provider tests, optional services and unverified real deployments.

### Interview questions and answers

**Why use GenAI if protocol checks are deterministic?** Protocol bytes and engineering limits require reproducible decisions. Retrieval and language models help find applicable records, interpret questions and organize evidence. The validator owns the verdict.

**How does hybrid retrieval handle F101 and paraphrased symptoms?** Exact identifiers receive lexical weight. The transformer captures related phrasing. Reciprocal rank fusion combines positions across retrieval channels. A pair encoder and pattern agreement refine the order.

**What is the difference between bi-encoding and reranking?** Independent vectors support efficient candidate search. The pair model processes the query and a candidate together, which is more expensive but captures interactions.

**What makes the model small?** It has one self-attention block, 16 features and a small training corpus. This enables a standard-library demo. Its vocabulary and generalization are limited.

**What is GraphRAG here?** A graph query retrieves typed paths from a baseline to software, faults and tests. The answer cites these paths. The graph represents catalog relationships, not inferred causality.

**How does the agent decide what to do?** A bounded planner can choose only currently permitted actions. A failed case triggers retrieval and tests. A missing match allows one expansion. Review and closure remain server-controlled.

**What is MCP doing?** A separate process serves four tools through stdio. An independently installed SDK verified initialization, discovery and calls. External systems can later replace fixture-backed tools behind controlled interfaces.

**How do you prevent hallucinations?** For a supported attribution the claim and source ID must match. A failed primary claim activates fallback. The check cannot validate facts missing from an incorrect source.

**How is follow-up context isolated?** Turns are keyed by project, case and user. Short references resolve to the preceding topic. Different users cannot read each other's conversation via the supplied role routes.

**What happens if no image model is available?** OCR reads labels where available. Bundled images have digest-matched cached output. Uploaded diagrams without OCR or a supported model remain unverified.

**How would you prove productivity improvement?** Counterbalance unseen matched pairs of manual and assisted tasks, independently grade outcomes, and compare completion times with correctness. Server latency alone is insufficient.

**What would you change for production?** Introduce an actual identity flow, robust vendor data adapters, full diagnostic format support, encrypted storage, controlled deployment, larger representative evaluation sets and continuous regression monitoring.
