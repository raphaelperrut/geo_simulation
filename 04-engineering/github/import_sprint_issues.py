\
#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "08-delivery" / "issue-register.csv"
ISSUES = ROOT / "08-delivery" / "issues"


def run(cmd: list[str], apply: bool) -> None:
    printable = " ".join(json.dumps(x) if " " in x else x for x in cmd)
    if not apply:
        print("DRY-RUN>", printable)
        return
    subprocess.run(cmd, check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Importa issues de um sprint para GitHub usando gh CLI.")
    ap.add_argument("--repo", required=True, help="OWNER/REPOSITORY")
    ap.add_argument("--sprint", required=True, help="Ex.: A0.1")
    ap.add_argument("--apply", action="store_true", help="Cria as issues; sem esta flag apenas mostra comandos.")
    args = ap.parse_args()

    with REGISTER.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    selected = [r for r in rows if args.sprint in {x.strip() for x in r["sprints"].split(";")}]
    if not selected:
        raise SystemExit(f"Nenhuma issue encontrada para {args.sprint}")

    for row in selected:
        issue_id = row["issue_id"]
        body_path = ROOT / "08-delivery" / row["path"]
        body = body_path.read_text(encoding="utf-8")
        title = f"[{issue_id}] {row['title']}"
        labels = ["needs-evidence"]
        labels.append("type:foundation" if issue_id.startswith("FOUND-") else "type:feature")
        cmd = [
            "gh", "issue", "create", "--repo", args.repo,
            "--title", title,
            "--body", body,
            "--milestone", args.sprint,
        ]
        for label in labels:
            cmd += ["--label", label]
        run(cmd, args.apply)

    print(f"{len(selected)} issues processadas para o sprint {args.sprint}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
