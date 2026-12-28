# AutoDiag AI

A single-engineer, read-only diagnostic workbench for synthetic passenger vehicles.
Trace a fault from an exported log to a cited training manual page. No vehicle commands,
physical tests or repair decisions. All examples and mappings are fictional training data.

## Windows quick start

Extract the full ZIP to a writable folder. Open the folder containing Start.cmd.
Double-click **Start.cmd** or run `python server.py` in CMD. Keep that window open.
The private dashboard link opens in your browser. If it does not open, copy the entire
terminal link including the part after # into your browser. Stop with Ctrl+C.
Use a regular Python installation with sqlite3. No py launcher, pip or second Python
installation is required for the local mode. Tested on Linux Python 3.12, targeted at Windows 3.15.

1. Open Vehicle diagnostics from the service desk. Leave **Petrol · ECM** and the demo option selected. Leave code and question empty. Click **Analyze session**.
   Expect 90 frames, three plots, P0301, a pending UDS response followed by fault data, and ICE.pdf page 1.
   The evidence request is withheld until approval.
2. Select **Electric · BMS**, approve displaying the evidence request and analyze.
   Expect 30 frames, P0A80, EV.pdf page 1 and a request for more cell data. The fault name is a catalog
   label only. The demo does not infer battery replacement.
3. Try **P0301** while EV remains selected. The recorded EV fault is still shown. The unrelated code gets no source.
4. Clear the code, disable demo logs and ask **What does cell spread indicate?** to search the EV manual.
   Leave a question blank for automatic selection of a single mapped fault.
5. Download the result JSON or use Print / Save PDF. Use the history dropdown to view prior results.
   History changes the displayed case only. The input form remains independent.

Double-click **Run-Report.cmd** for the HTML traceability report. Or run
`python run_report.py` and open [the report](../reports/AutoDiag-Report.html).
Each run replaces the report. A failed or missing mapped check gives a nonzero exit status.
The tests use bundled fixtures and simulated model calls. Run without -O.

[Explore saved sessions](AutoDiag-Demo.html) · [Architecture](architecture.svg) · [28-second walkthrough](AutoDiag-Walkthrough.mp4) · [Integration guide](Integrations.md)

## Sprint map

| Sprint | Code and output |
|---|---|
| 1 | Vehicle, ECU and DTC models, sample generation and 8 regression checks |
| 2 | app/trace.py decodes classic CAN, ASC, DBC and UDS. data/demo holds the paired logs |
| 3 | app/copilot.py retrieves page excerpts. data/manuals contains a page index and two matching training PDFs |
| 4 | Exact vehicle and DTC filtering, status bytes, time correlation, evidence and gaps |
| 5 | Inspect, correlate, search and answer steps with optional LangGraph, reviewed evidence requests and constrained cloud answers |
| 6 | server.py, index.html, api.py and streamlit_app.py provide local and optional interfaces |
| 7 | Bearer token, request limits, SQLite audit, provider contracts, retrieval tests and traceability report |
| 8 | Dockerfile, CI, architecture, demonstration and setup guide. No remote publication performed |

## Import contract

Turn the demo checkbox off to use your own synthetic files. First try the matching files from data/demo.
The app assumes one synthetic ECU per investigation. Do not mix traces between vehicles.

- ICE.csv uses timestamp in seconds, can_id in decimal or 0x hex, dlc and space-separated hex data.
  Only single-frame 0x7E8 Mode 01 responses for 0C, 0D and 05 are interpreted automatically.
- EV.asc uses channel 1 and classic standard-ID hex data lines in absolute seconds. EV.dbc uses a
  small subset of DBC with decimal standard IDs, Intel signed or unsigned signals, factors and offsets.
  Preserve the syntax and spacing of the examples. No multiplexing, Motorola, BLF or CAN FD.
  Limits include 5,000 ordered frames and 16 signals per message. Unknown frames remain counted.
- ICE.json and EV.json contain ordered, reassembled UDS payloads for SYNTH_ICE_001/ECM or SYNTH_EV_001/BMS.
  Only 19 02 and single-DID 22 exchanges are supported. A pending response leaves the request open.
  Map 030100, 0A8000 and 056200 only within these examples. Other values stay raw.
  No ISO-TP reassembly or automatic OEM conversion. A DID is shown as bytes.
- Check the shared-clock option only for synchronized traces. Correlation shows nearest samples within
  100 ms of the response time, never a reconstruction of the original fault event.
- Files must be small and trusted. Maximum 2 MB per UI file, 3 MB encoded request. PDF import requires pypdf.
  Uploaded excerpts are unverified and excluded from cloud prompts. No OCR or diagram interpretation.
- Single-code questions only. A matching entry is reference information, even when a requested code was
  not recorded. Review the cited text. The local retriever can misrank partial keyword matches.

## Validation and limits

The bundled report covers local requirements, not all deployment combinations. In the build workspace
25 local checks passed on Linux Python 3.12.16, including top-1 page matches on six hand-written queries.
FastAPI and PDF integration checks passed separately. Dashboard JavaScript called the real local HTTP
service with simulated DOM controls. Browser layout and Windows 3.15 were not verified. Neither were
live providers, ChromaDB, LangGraph, Streamlit, Docker or hosted CI. The walkthrough uses recorded
outputs rendered as explanatory slides. All metrics describe synthetic fixtures, not field accuracy.

Local cases.sqlite contains the latest 20 results including excerpts, and an audit table of events.
It is unencrypted. Use only synthetic data. The local access token is generated at launch unless configured.
Keep the terminal URL private. No multi-user isolation, RBAC or public exposure is intended. Stop the server
before moving or deleting your own database. The .gitignore excludes cases and secrets. Never commit logs,
private manuals, credentials or personal data.
