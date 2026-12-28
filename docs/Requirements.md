# Business and system requirements

### Problem and measurable outcomes

An engineer receives a vague complaint with application and ECU logs. The key question is whether the service tool sent the right request, received a compliant response and rendered the value correctly. Repeating this comparison across documents wastes time and encourages unverified diagnoses.

| Business objective | Measurement | Evidence available |
|---|---|---|
| Reduce time to a useful handoff | Paired review duration with identical start and end criteria | Benchmark tools supplied. No human productivity claim |
| Accelerate isolation | Correct first failing transaction, requirement and stage | ECM request and EV display fixtures |
| Automate validation | Linked regression verdicts and missing evidence rates | Two generated suites and HTML checks |
| Retain prior knowledge | Relevant precedents at ranks 1 and 3 | Twelve curated retrieval queries |
| Preserve accountability | Reviewer identity and independent retest record | Simulated issue history and project controls |

### Acceptance matrix

| ID | Required behavior | Verification reference |
|---|---|---|
| AD-01 | Parse bounded CAN, ASC, DBC and UDS examples and preserve original transaction rows | CAN, UDS and S2 checks |
| AD-02 | Gate comparison on vehicle, ECU, software, version and operation | T01–T06 |
| AD-03 | Rank prior incidents using learned text representations, lexical search and joint scoring | E01–E03 |
| AD-04 | Return graph paths and traceable dependencies within the vehicle scope | E04 and V4-07 |
| AD-05 | Invoke read-only MCP tools, skip unnecessary steps and recover a weak search | E05–E07 |
| AD-06 | Treat screenshot and schematic extraction as unverified auxiliary information | E08–E09 |
| AD-07 | Reject unsupported source claims and require opt-in for model use | E10–E12 and V4-09 |
| AD-08 | Separate users and projects, reject duplicate decisions and withhold completion on unknowns | E13–E15 |
| AD-09 | Reconcile requirement JSON, ReqIF IDs and selected ODX values from a PDX container | V4-01–03 and V4-18 |
| AD-10 | Coordinate specialist checks, scope multi-turn memory and block chat state changes | V4-04–06 |
| AD-11 | Cite applicable documents and support optional local inference | V4-08 and V4-10 |
| AD-12 | Require review, distinct retest evidence and reviewer closure | V4-11–13 and V4-16 |
| AD-13 | Expose scoped metrics and fail closed when identity configuration is incomplete | V4-14–15 |
| AD-14 | Simulate work item exchange and linked issues locally | V4-17 and verify_stack.py |

### Deliberate boundaries

No ECU writes, fault clearing, production customer handling, automatic component replacement, real ticket submission or normative protocol conformance claims. The project implements selected diagnostic profiles. Unknown evidence stays unknown. Performance budgets must be set by the receiving organization using representative traces, throughput and user review time.
