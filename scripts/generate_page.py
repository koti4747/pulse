"""Check every site in sites.txt and write a status page + JSON summary.

Output goes into the public/ folder:
  public/index.html  — the human-friendly status page
  public/status.json — the same data as machine-readable JSON
GitHub Actions publishes public/ to GitHub Pages.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

# Make sure the project root is importable no matter where this is run from.
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pulse.checker import check_site  # noqa: E402

SITES_FILE = ROOT / "sites.txt"
OUTPUT_DIR = ROOT / "public"


def read_sites(path: pathlib.Path) -> list[str]:
    """Read URLs from the sites file, skipping blank lines and # comments."""
    urls = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            urls.append(line)
    return urls


def build_html(results: list[dict], checked_at: str) -> str:
    """Turn the list of check results into one self-contained HTML page."""
    rows = []
    for r in results:
        dot = "\U0001F7E2" if r["up"] else "\U0001F534"  # green / red circle
        status = r["status"] if r["status"] is not None else "—"
        rows.append(
            f'<tr><td>{dot}</td><td>{r["url"]}</td>'
            f'<td>{status}</td><td>{r["ms"]} ms</td></tr>'
        )
    table = "\n".join(rows)
    up_count = sum(1 for r in results if r["up"])
    total = len(results)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pulse — Status</title>
<style>
  body {{ font-family: system-ui, sans-serif; background:#0f1c26; color:#e6edf3;
         margin:0; padding:48px 20px; }}
  .wrap {{ max-width:760px; margin:0 auto; }}
  h1 {{ margin:0 0 4px; font-size:34px; }}
  .sub {{ color:#8aa0b2; margin:0 0 24px; }}
  .pill {{ display:inline-block; background:#15232e; border:1px solid #22323f;
           border-radius:999px; padding:6px 16px; margin-bottom:24px; }}
  table {{ width:100%; border-collapse:collapse; font-size:16px; }}
  th, td {{ text-align:left; padding:12px 10px; border-bottom:1px solid #22323f; }}
  th {{ color:#8aa0b2; font-weight:600; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Pulse</h1>
  <p class="sub">Live uptime monitor · updated automatically by GitHub Actions</p>
  <p class="pill">{up_count}/{total} sites up</p>
  <table>
    <thead><tr><th></th><th>Site</th><th>HTTP</th><th>Response</th></tr></thead>
    <tbody>
{table}
    </tbody>
  </table>
  <p class="sub" style="margin-top:28px">Last checked: {checked_at} UTC</p>
</div>
</body>
</html>
"""


def main() -> None:
    urls = read_sites(SITES_FILE)
    results = [check_site(url) for url in urls]
    checked_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")

    OUTPUT_DIR.mkdir(exist_ok=True)
    (OUTPUT_DIR / "index.html").write_text(
        build_html(results, checked_at), encoding="utf-8"
    )
    (OUTPUT_DIR / "status.json").write_text(
        json.dumps({"checked_at": checked_at, "results": results}, indent=2),
        encoding="utf-8",
    )

    up = sum(1 for r in results if r["up"])
    print(f"Checked {len(results)} sites — {up} up, {len(results) - up} down")


if __name__ == "__main__":
    main()
