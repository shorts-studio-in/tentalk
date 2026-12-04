"""Catches 'Remember' lines that could mislead: run before every push.
1) If the question names a number (article, year, amendment...), the fact must repeat that number
   or name the correct option's text; a fact about only a different number fails.
2) Hindi and English blocks must have 4 options each and the same answer index.
Usage: python3 test/facts_lint.py [data/YYYY-MM-DD.json ...]  (default: all daily and mock files)"""
import json, glob, re, sys
DEV = str.maketrans("०१२३४५६७८९", "0123456789")
nums = lambda t: set(re.findall(r"\d+", (t or "").translate(DEV)))
files = sys.argv[1:] or sorted(glob.glob("data/*.json") + glob.glob("data/mock/*.json"))
bad = []
for f in files:
    d = json.load(open(f, encoding="utf8"))
    for i, q in enumerate(d["questions"], 1):
        en = q.get("en") or {}
        for lang, qq, opts, fact in (("hi", q["q"], q["options"], q.get("fact", "")), ("en", en.get("q", ""), en.get("options", []), en.get("fact", ""))):
            if len(opts) != 4: bad.append(f"{f} Q{i} {lang}: needs 4 options"); continue
            right = opts[q["answer"]]
            qn = nums(qq) - {"2027", "2026"}
            fn = nums(fact)
            words = [w.strip(".,()") for w in right.lower().split() if len(w.strip(".,()")) > 3 and w not in ("lord", "लॉर्ड")]
            if qn and fn and not (qn & fn) and not any(w in fact.lower() for w in words) and not (nums(right) and nums(right) <= fn):
                bad.append(f"{f} Q{i} {lang}: question mentions {sorted(qn)} but the fact only mentions {sorted(fn)} – say the answer first")
print("\n".join(bad) if bad else "ALL OK"); sys.exit(1 if bad else 0)
