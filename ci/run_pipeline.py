"""Pipeline-ді локалды іске қосу (GitHub Actions-тағы ci.yml кезеңдерінің көшірмесі).

Іске қосу:  python ci/run_pipeline.py
Нәтиже:    pipeline_runs/run_<N>/ (есептер + log.txt), pipeline_runs/history.json
"""
import json
import os
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "pipeline_runs"
RUNS.mkdir(exist_ok=True)
hist_file = RUNS / "history.json"
history = json.loads(hist_file.read_text(encoding="utf-8")) if hist_file.exists() else []
n = len(history) + 1
out = RUNS / f"run_{n}"
rep = out / "reports"
if out.exists():
    shutil.rmtree(out)
rep.mkdir(parents=True)
PY = sys.executable
log_lines = []


def log(s=""):
    print(s)
    log_lines.append(s)


def sh(cmd):
    env = {**os.environ, "PIP_ROOT_USER_ACTION": "ignore", "PIP_DISABLE_PIP_VERSION_CHECK": "1"}
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, shell=isinstance(cmd, str), env=env)
    return r.returncode, (r.stdout + r.stderr).strip()


def git(*a):
    try:
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        return "-"


commit, msg = git("rev-parse", "--short", "HEAD") or "-", git("log", "-1", "--pretty=%s") or "-"
log(f"Pipeline #{n}   commit {commit}: {msg}")
log("=" * 70)

STAGES = {}


def stage(name, steps, needs=()):
    if any(STAGES.get(x) != "success" for x in needs):
        STAGES[name] = "skipped"
        log(f"\n[{name}]  SKIPPED (алдыңғы кезең сәтсіз)")
        return
    log(f"\n[{name}]")
    t = time.time()
    ok = True
    for title, cmd in steps:
        code, text = sh(cmd)
        tail = "\n".join(text.splitlines()[-12:])
        log(f"  $ {title}")
        if tail:
            log("    " + tail.replace("\n", "\n    "))
        if code != 0:
            ok = False
            log(f"  ✗ exit code {code}")
            break
    STAGES[name] = "success" if ok else "failure"
    log(f"  => {'SUCCESS' if ok else 'FAILURE'}  ({time.time() - t:.1f} с)")


r = f"pipeline_runs/run_{n}/reports"
stage("1. Build", [
    ("pip install -r requirements.txt", f'"{PY}" -m pip install -q -r requirements.txt'),
    ("python -m compileall library", f'"{PY}" -m compileall -q library'),
    ("import library.api",
     f'"{PY}" -c "import library.api, library; print(\'Build OK, version\', library.__version__)"'),
])
stage("2. Test", [
    ("pytest + coverage", f'"{PY}" -m pytest -q --junitxml={r}/junit.xml --cov=library '
                         f'--cov-report=xml:{r}/coverage.xml --cov-report=html:{r}/htmlcov --cov-report=term'),
], needs=["1. Build"])
stage("3. Static Analysis", [
    ("ruff check .", f'"{PY}" -m ruff check . --output-format=concise'),
    ("bandit -r library", f'"{PY}" -m bandit -q -r library -f json -o {r}/bandit.json'),
], needs=["1. Build"])
sh(f'"{PY}" -m ruff check . --output-format=json -o {r}/ruff.json')
stage("4. Quality Gate", [
    ("quality_gate.py --min-coverage 80", f'"{PY}" ci/quality_gate.py --min-coverage 80 --reports {r}'),
], needs=["2. Test", "3. Static Analysis"])
stage("5. Deploy (staging)", [
    ("python -m build --wheel", f'"{PY}" -m build --wheel --outdir pipeline_runs/run_{n}/dist'),
], needs=["4. Quality Gate"])

status = "failure" if "failure" in STAGES.values() else "success"
log("\n" + "=" * 70)
log("Кезеңдер: " + " → ".join(f"{k.split('. ')[1]}:{v}" for k, v in STAGES.items()))
log(f"PIPELINE #{n}: {'SUCCESS ✅' if status == 'success' else 'FAILED ❌'}")

# Notification (локалды): NOTIFICATION.txt файлы
if status == "failure":
    (out / "NOTIFICATION.txt").write_text(
        f"⚠ Pipeline #{n} сәтсіз аяқталды!\nCommit: {commit} — {msg}\n" +
        "\n".join(f"{k}: {v}" for k, v in STAGES.items()), encoding="utf-8")

info = {"run": n, "commit": commit, "message": msg, "status": status, "stages": STAGES}
try:
    s = ET.parse(rep / "junit.xml").getroot()
    s = s if s.tag == "testsuite" else s.find("testsuite")
    info["tests"] = int(s.get("tests"))
    info["failed"] = int(s.get("failures")) + int(s.get("errors"))
    info["coverage"] = round(float(ET.parse(rep / "coverage.xml").getroot().get("line-rate")) * 100, 1)
except (FileNotFoundError, ET.ParseError):
    pass
try:
    info["ruff_errors"] = len(json.loads((rep / "ruff.json").read_text(encoding="utf-8") or "[]"))
except FileNotFoundError:
    pass
history.append(info)
hist_file.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
(out / "log.txt").write_text("\n".join(log_lines), encoding="utf-8")
sys.exit(0 if status == "success" else 1)
