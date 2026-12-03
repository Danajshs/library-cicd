"""Сабақта көрсету үшін: айыппұл функциясына әдейі қате енгізу / алып тастау.

  python ci/demo_break.py on    -> қате енгізіледі (pipeline FAILED болады)
  python ci/demo_break.py off   -> қате түзетіледі (pipeline SUCCESS)
"""
import sys
from pathlib import Path

f = Path(__file__).resolve().parent.parent / "library" / "core.py"
good = "    return max(0, (today - due).days) * FINE_PER_DAY"
bad = "    return (today - due).days * FINE_PER_DAY  # ӘДЕЙІ ҚАТЕ"
s = f.read_text(encoding="utf-8")
if len(sys.argv) > 1 and sys.argv[1] == "on":
    f.write_text(s.replace(good, bad), encoding="utf-8")
    print("Қате енгізілді: айыппұл енді теріс болуы мүмкін")
else:
    f.write_text(s.replace(bad, good), encoding="utf-8")
    print("Қате түзетілді")
