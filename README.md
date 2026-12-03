# Кітапхана жүйесі — CI/CD және Continuous Testing (ПЗ №14)

Pipeline: **Git → Build → Test → Static Analysis → Quality Gate → Deploy** (+ Notification, Artifacts)

## Локалды іске қосу (Windows / PowerShell)
```
pip install -r requirements.txt
python ci/run_pipeline.py          # барлық кезеңдер, нәтиже: pipeline_runs/run_N/
python ci/demo_break.py on         # әдейі қате
python ci/run_pipeline.py          # -> FAILED
python ci/demo_break.py off        # түзету
python ci/run_pipeline.py          # -> SUCCESS
```

## GitHub Actions-та іске қосу
1. github.com → New repository → `library-cicd` (Public)
2. Осы папкада:
```
git init -b main
git add .
git commit -m "Кітапхана жүйесі CI/CD"
git remote add origin https://github.com/<логин>/library-cicd.git
git push -u origin main
```
3. GitHub → **Actions** қойындысы → pipeline өзі іске қосылады (`.github/workflows/ci.yml`).
4. Аяқталғанда: **Summary** → Artifacts (`test-reports`, `analysis-reports`, `library-release`).

Quality Gate: 0 failed тест, coverage ≥ 80 %, ruff = 0, bandit High = 0.
Notification: GitHub сәтсіз pipeline туралы email жібереді; Telegram үшін `TELEGRAM_TOKEN`, `TELEGRAM_CHAT_ID` secrets.
