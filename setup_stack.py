"""Generate local demo secrets once. No provider keys needed."""
import secrets
from pathlib import Path

env=Path(".env.portfolio")
token=Path("deploy/token.txt")
if env.exists() or token.exists():
    raise SystemExit("Existing configuration preserved. See docs/Deployment.md.")
values={k:secrets.token_hex(24) for k in ("AUTODIAG_TOKEN","PG_SECRET","GRAPH_SECRET","BOARD_SECRET")}
env.write_text("".join(f"{k}={v}\n" for k,v in values.items()))
env.chmod(0o600)
token.write_text(values["AUTODIAG_TOKEN"])
print("Private demo credentials saved in .env.portfolio. Keep this project folder private.")
