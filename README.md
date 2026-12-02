# TenTalk – रोज़ 10 GK सवाल (tentalk.app)

Free daily GK quiz in Hindi and English for SSC, Railway, Bank and State exams. Hindi pages at `/…`, English pages at `/en/…`.

| Folder / file | What it is |
|---|---|
| `data/YYYY-MM-DD.json` | One day's quiz: exactly 10 questions |
| `data/mock/YYYY-MM-DD.json` | Sunday mock test (same 20 questions as the Daily Exam GK YouTube mock video) |
| `data/pyq/<slug>.json` | Previous-year questions, **only from an official public paper**; must include `source.url` |
| `build.py` | Rebuilds `site/` (publishes everything dated up to today, India time) |
| `site/` | The published website (Netlify serves this folder, no build step) |
| `test/` | Browser tests: `node test/e2e.js`, `node test/mock.js`, `node test/e2e_en.js`, `node test/mock_en.js` |

## Daily question format
```json
{"date": "2026-12-03", "questions": [
  {"subject": "polity|history|geography|science|static|economy", "q": "…", "options": ["…","…","…","…"], "answer": 0, "fact": "…",
   "en": {"q": "…", "options": ["…","…","…","…"], "fact": "…"}}
]}
```
Each day: 2 polity, 2 history, 2 geography, 2 science, 1 static, 1 economy. Every question needs its English `en` block (same option order). `build.py` refuses missing English and duplicate questions across days. Mock files carry the same `en` block on each question.

## PYQ format
```json
{"slug": "upsc-prelims-2025", "exam": "UPSC Prelims 2025", "source": {"title": "UPSC – Question paper", "url": "https://upsc.gov.in/…"},
 "questions": [{"subject": "…", "q": "…", "options": ["…","…","…","…"], "answer": 0, "fact": "…"}]}
```

## Publish
`python3 build.py`, run the tests, commit `data/` and `site/`, push. Netlify deploys automatically.
