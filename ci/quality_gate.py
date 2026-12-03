"""Quality Gate: pipeline тек барлық сапа шарттары орындалса ғана өтеді.

Шарттар:
  1. Failed тест = 0
  2. Coverage >= --min-coverage (%)
  3. Ruff қателері = 0
  4. Bandit: High severity осалдық = 0
"""
import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--min-coverage", type=float, default=80)
ap.add_argument("--reports", default="reports")
args = ap.parse_args()
R = Path(args.reports)

root = ET.parse(R / "junit.xml").getroot()
suite = root if root.tag == "testsuite" else root.find("testsuite")
tests = int(suite.get("tests"))
failed = int(suite.get("failures")) + int(suite.get("errors"))
coverage = float(ET.parse(R / "coverage.xml").getroot().get("line-rate")) * 100
ruff_errors = len(json.loads((R / "ruff.json").read_text(encoding="utf-8") or "[]"))
bandit_high = sum(1 for i in json.loads((R / "bandit.json").read_text(encoding="utf-8"))["results"]
                  if i["issue_severity"] == "HIGH")

checks = [
    ("Failed тесттер", f"{failed} / {tests}", "= 0", failed == 0),
    ("Coverage", f"{coverage:.1f} %", f">= {args.min_coverage:.0f} %", coverage >= args.min_coverage),
    ("Ruff қателері", str(ruff_errors), "= 0", ruff_errors == 0),
    ("Bandit High", str(bandit_high), "= 0", bandit_high == 0),
]
print(f"{'Шарт':<16}{'Мәні':<14}{'Талап':<10}Нәтиже")
for name, val, need, ok in checks:
    print(f"{name:<16}{val:<14}{need:<10}{'PASSED' if ok else 'FAILED'}")
passed = all(c[3] for c in checks)
print("\nQUALITY GATE:", "PASSED ✅" if passed else "FAILED ❌")
sys.exit(0 if passed else 1)
