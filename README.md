# AutoDiag AI 4.2
## Automotive service-tool investigation and validation
 
[Start with the 4.2 evidence guide](docs/Release-4.2.md) · [Inspect the four live model trials](reports/Model-Trial.html) · [Compare retrieval models](reports/search.html)

This version adds constrained CPU inference, compound failure isolation and pretrained retrieval benchmarking. Older documentation and recordings describe earlier releases.

A portfolio application for tracing a passenger-vehicle service complaint from diagnostic evidence to a reviewed defect, a regression suite and a retest. All operations use synthetic records. There is no connection to a vehicle, no repair authorization and no connection to a real issue tracker.

[Interactive saved cases](examples/AutoDiag-4-Demo.html) · [Test report](reports/AutoDiag-Report.html) · [Architecture](docs/Architecture.md) · [Interview guide](docs/Portfolio.md)

### Run locally on Windows

1. Extract the entire ZIP into a writable folder. The local path uses your existing Python and does not need pip, the py launcher or a second installation. Linux Python 3.12.16 was tested. Windows Python 3.15 is targeted by CI and was not available here.
2. Double-click **Start.cmd** or run **python server.py** from CMD in the folder containing this README. Keep the terminal open. If the browser does not open, copy the entire private link from the terminal including the fragment. Stop with Ctrl+C.
3. Select **Electric · BMS**. Leave inputs blank and use **Local models**. Click **Run investigation**. In Brief, raw A0 hex equals 160 decimal. With a scale of 0.5 the expected value is 80%. The synthetic screen shows 160%. This is a display mismatch. It does not establish a battery failure.
4. In **Ask**, try “Which requirement failed?”, “Explain that”, “Which tests apply?”, “Show similar defects”, “What does the manual say?” and “Which software is affected?”. In **Agents & specs** compare data/enterprise/EV-discrepancy.odx-d. The scale mismatch identifies eight potentially affected tests. The approved catalog stays unchanged.
5. Record a review note of at least five characters and mark reviewed. Open **Ticket** and create a simulated issue. Click **Run retest** without selecting a file to use the bundled corrected demo. Enter a closure note and close the issue. The original failed result remains visible alongside the passing retest. This shortcut is disabled for uploaded cases and custom complaints.
6. Repeat with **Petrol · ECM**. The second linked request uses F102 instead of F101. See **Search**, **Evidence graph**, **Visuals**, **Agent & MCP**, **Evaluation**, **Tests** and **Metrics** for supporting details.
7. Double-click **Run-Report.cmd** or run **python -S run_report.py**. Open reports/AutoDiag-Report.html. For role testing stop the first service and launch **Team-Demo.cmd**. Open the analyst, reviewer and observer links in separate tabs. A fourth link demonstrates a separate project.

The offline HTML preview is a recording of two completed workflows. Use **Ticket** to step through the saved issue stages. The preview cannot create live cases. The older Service desk and Vehicle logs pages remain available in the local owner mode.

### User-supplied synthetic cases

Start from examples/EV.json or examples/ICE.json. Upload the linked JSON in Attach evidence. Use the matching vehicle. Only approved demo requirements are accepted here. The older Service desk accepts separate inputs. In the primary workspace a retest must use a new session ID in both session and tool records, the same requirement and matching linked row positions. Use data/enterprise/EV-retest.json as an example. Optional PNGs must be small, trusted and relevant. Without Tesseract the bundled PNGs use cached OCR. New images need Tesseract or explicit cloud vision access. A supported DID reply carries one byte. Read the [input guide](docs/Service-Guide.md) before adapting data.

### Demo recordings

| Chapter | Focus |
|---|---|
| [01 · Investigate](docs/v4/01-Case.mp4) | Distinguish a wrong request from a display defect |
| [02 · Ask](docs/v4/02-Ask.mp4) | Follow up with evidence-scoped questions |
| [03 · Catalog](docs/v4/03-Catalog.mp4) | Review a proposed scale change |
| [04 · Ticket](docs/v4/04-Ticket.mp4) | Inspect the retest and closure |
| [05 · Metrics](docs/v4/05-Metrics.mp4) | Interpret the evaluation and timing results |

The silent MP4 chapters are rendered walkthroughs using synthetic investigation outputs. Eight prior technology clips are in docs/v3 and five service-tool clips are in docs/videos. They are not live browser recordings.

### Project guide

- [Requirements and acceptance criteria](docs/Requirements.md)
- [High-level and detailed design](docs/Architecture.md)
- [Technology coverage and verification boundaries](docs/Technology-Map.md)
- [Deployment, models and simulations](docs/Deployment.md)
- [Results and reproduction](docs/Results.md)
- [Resume, demonstration script and interview Q&A](docs/Portfolio.md)
- [Earlier technology notes](docs/Release-3.md)

### Scope and privacy

This independent project uses original synthetic training cases. Never upload employer or customer data, private diagnostic files or real vehicle identifiers. The local database contains case attachments, notes and conversation text without application-level encryption. Access tokens and exports are private. No enterprise systems are required. Live provider calls are optional and may incur charges. The system is for engineering education and evaluation. Public deployment needs separate identity, storage, operational and security review.
