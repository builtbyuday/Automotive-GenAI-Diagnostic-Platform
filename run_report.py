"""Run Service tool and vehicle checks and write a self-contained requirements report."""
import os
import platform
import unittest
from datetime import datetime
from html import escape
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent
# One acceptance criterion per local requirement ID.
CHECKS = {
    "vehicle_samples_include_ice_and_ev": ("VEH-01", "Vehicle coverage", "The master file contains both ICE and EV powertrains."),
    "rejects_invalid_ev_fuel_type": ("VEH-02", "Fuel validation", "Creating a petrol EV raises ValueError."),
    "ecu_configuration": ("ECU-01", "ECU assignments", "The ECU list matches the master. ICE includes ECM and EV includes BMS."),
    "dtc_catalog_filters_by_powertrain": ("DTC-01", "Fault code applicability", "P0301 returns one ICE match and no EV match. P0562 returns one EV match."),
    "can_parser_decodes_supported_obd_pids": ("CAN-01", "ICE signal decoding", "The first three values are 1,726 rpm, 40 km/h and 83 °C, in order."),
    "can_payload_dlc_validation": ("CAN-02", "Payload length", "Reject a one-byte payload with a declared length of two bytes."),
    "ev_can": ("CAN-03", "EV frame integrity", "Read frames 0x701 and 0x702 in order, each with eight valid bytes."),
    "uds_request_response_pairs": ("UDS-01", "Session pairing", "Return two pairs. The first links service 0x19 to response 0x59."),
}


class Result(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.append(test)


def report(result, timestamp, elapsed):
    rows = {}
    for test in result.passed:
        rows[test.id()] = ("Passed", "")
    for status, items in [("Skipped", result.skipped), ("Failed", result.failures),
                          ("Error", result.errors), ("Expected failure", result.expectedFailures)]:
        for test, detail in items:
            rows[test.id()] = (status, detail)
    for test in result.unexpectedSuccesses:
        rows[test.id()] = ("Unexpected success", "")
    output = []
    passed = 0

    def row(code, name, criterion, key, status, detail):
        style = "good" if status == "Passed" else "bad"
        trace = f"<details open><summary>Details</summary><pre>{escape(detail)}</pre></details>" if detail else ""
        return f"""<tr><td><b>{code}</b></td><td><strong>{name}</strong><br>{criterion}
        <br><code>{escape(key)}</code>{trace}</td><td><span class="{style}">{status}</span></td></tr>"""

    for method, (code, name, criterion) in CHECKS.items():
        key = "test_sprint1.Sprint1Tests.test_" + method
        status, detail = rows.pop(key, ("Not run", "Mapped test was not recorded. Check discovery and method names."))
        passed += status == "Passed"
        output.append(row(code, name, criterion, key.split(".")[-1], status, detail))
    from test_release import Release
    extra_count = 0
    from test_service import ServiceTests
    from test_enterprise import Enterprise
    from test_portfolio import Portfolio
    from test_depth import Depth
    from test_evidence import Evidence
    for case in (Release, ServiceTests, Enterprise, Portfolio, Depth, Evidence):
        for method in unittest.defaultTestLoader.getTestCaseNames(case):
            code, name, criterion = getattr(case, method).__doc__.split("|")
            status, detail = rows.pop(case(method).id(), ("Not run","Check discovery"))
            output.append(row(code,name,criterion,method,status,detail))
            passed += status == "Passed"
            extra_count += 1
    for key, (status, detail) in rows.items():
        output.append(row("—", "Unmapped test or setup", "", key, status, detail))
    total = len(CHECKS) + extra_count
    ok = passed == total and result.wasSuccessful() and not rows
    label = "All checks passed" if ok else "Review required"
    env = escape(f"Python {platform.python_version()} · {platform.system()}")
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AutoDiag AI | Service tool and vehicle test report</title>
<style>
*{{box-sizing:border-box}}body{{background:#f2f6fa;color:#172d43;margin:0;font:15px/1.5 system-ui}}
main{{max-width:980px;margin:auto;padding:4vw 3vw}}header{{background:#102c44;color:white;padding:26px;border-radius:14px}}
small,b{{font-weight:700;letter-spacing:.06em}}small{{color:#88e4da}}h1{{font-size:clamp(23px,4vw,34px);margin:8px 0}}
section{{display:flex;gap:20px;flex-wrap:wrap;align-items:center;margin:18px 0}}
span{{display:inline-block;font-weight:700;border-radius:6px;padding:4px 9px}}
.good{{color:#075f48;background:#ccf5e5}}.bad{{color:#942821;background:#ffe5da}}
table{{border-collapse:collapse;width:100%;background:white}}td,th{{padding:14px;text-align:left;vertical-align:top;border-bottom:1px solid #dae3eb}}
th{{background:#dfeaf2}}b,code{{color:#345979}}code,pre{{font-size:12px;overflow-wrap:anywhere;white-space:pre-wrap}}
pre{{color:#8e2424}}p{{color:#486075}}tr{{break-inside:avoid}}
@media(max-width:600px){{td,th{{padding:6px;font-size:13px}}td:nth-child(2){{overflow-wrap:anywhere}}}}
@media print{{main{{padding:0}}header,small{{color:black}}body{{font-size:12px;background:white}}}}
</style><main><header><small>AUTODIAG AI &nbsp; / &nbsp; 4.2 • ENGINEERING REVIEW</small>
<h1>Requirements test report</h1>{timestamp} · {env}</header>
<section><span class="{'good' if ok else 'bad'}">{label}</span>
<strong>{passed} of {total} criteria passed</strong> {result.testsRun} tests run · {len(result.failures)} failed · {len(result.errors)} errors · {len(result.skipped)} skipped · {elapsed*1000:.2f} ms</section>
<table><thead><tr><th>ID</th><th>Acceptance criterion and test</th><th>Result</th></tr></thead>
<tbody>{''.join(output)}</tbody></table>
<p>Scope covers synthetic Service tool and vehicle data only. IDs are local to this test suite.
Provider tests use simulated responses. This suite excludes live cloud calls, optional packages, Windows UI and container execution. Passing these checks does not establish diagnostic accuracy.</p></main></html>"""
    folder = ROOT / "reports"
    folder.mkdir(exist_ok=True)
    path = folder / "AutoDiag-Report.html"
    path.write_text(page, encoding="utf-8")
    print("Report written to", path)
    return ok


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so test assertions are enabled.")
    os.chdir(ROOT)
    suite = unittest.defaultTestLoader.discover("tests")
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    start = perf_counter()
    result = unittest.TextTestRunner(resultclass=Result, verbosity=2).run(suite)
    raise SystemExit(0 if report(result, timestamp, perf_counter() - start) else 1)
