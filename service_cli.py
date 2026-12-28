"""Generate an offline example, analyze linked records or replay generated cases."""
import argparse
import json
from pathlib import Path
from app.service import desk, sample, investigate, replay, validate_spec


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def save(path,value):
    Path(path).write_text(json.dumps(value,indent=2,ensure_ascii=False),encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["demo","triage","replay"])
    parser.add_argument("file",nargs="?")
    args=parser.parse_args()
    if args.action=="demo":
        Path("examples").mkdir(exist_ok=True)
        Path("examples/Service-Desk.html").write_text(desk(True),encoding="utf-8")
        for vehicle in ["ICE","EV"]:
            case=sample(vehicle)
            save("examples/"+vehicle+".json",case)
            result=investigate(case)
            save("examples/"+vehicle+"-result.json",result)
            save("examples/"+vehicle+"-suite.json",dict(requirement=case["requirement"],tests=result["tests"]))
            print(result["summary"])
    elif args.action=="triage":
        result=investigate(load(args.file))
        print(result["summary"])
        save("investigation.json",result)
    else:
        data=load(args.file)
        validate_spec(data["requirement"])
        if not data["tests"]:
            raise ValueError("No tests")
        mismatches=0
        for test in data["tests"]:
            if (test["requirement"],test["revision"])!=(data["requirement"]["id"],data["requirement"]["revision"]):
                raise ValueError("Mismatched test baseline")
            result=replay(data["requirement"],test)
            mismatches+=not result["matched"]
            print(result["id"],result["kind"],result["expected"],result["actual"],"OK" if result["matched"] else "MISMATCH")
        raise SystemExit(int(mismatches>0))
