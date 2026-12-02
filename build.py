"""TenTalk – daily 10-question Hindi GK quiz. Builds the static site in ./site from ./data/YYYY-MM-DD.json.
Usage: python3 build.py            (publishes every day up to today, India time)
Each data file: {"date": "YYYY-MM-DD", "questions": [{"subject": polity|history|geography|science|static|economy,
 "q": str, "options": [4 str], "answer": 0-3, "fact": str}, ...10]}"""
import json, os, shutil, glob, datetime, html
from zoneinfo import ZoneInfo

BASE = "https://tentalk.app"
YT = "https://www.youtube.com/@DailyExamGKHindi?sub_confirmation=1"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "site")
SUBJ = {"polity": "राजव्यवस्था", "history": "इतिहास", "geography": "भूगोल", "science": "विज्ञान", "static": "स्टैटिक GK", "economy": "अर्थव्यवस्था"}
SUBJ_EN = {"polity": "Polity", "history": "History", "geography": "Geography", "science": "Science", "static": "Static GK", "economy": "Economy"}
MON = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]
WD = ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"]
E = html.escape

def hdate(d): return f"{d.day} {MON[d.month - 1]} {d.year}"

def page(path, title, desc, body, canon=None, cur=""):
    canon = canon or path
    nav = [("/", "आज का क्विज़", "today"), ("/mock/", "मॉक टेस्ट", "mock"), ("/archive/", "पिछले क्विज़", "archive"), ("/vishay/", "विषय", "vishay")] + ([("/pyq/", "पिछले वर्ष के प्रश्न", "pyq")] if HAS_PYQ else []) + [("/about/", "हमारे बारे में", "about")]
    navh = "".join(f'<a href="{h}"{" aria-current=page" if k == cur else ""}>{t}</a>' for h, t, k in nav)
    doc = f"""<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{BASE}{canon}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{BASE}{canon}"><meta property="og:type" content="website"><meta property="og:image" content="{BASE}/og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#c2185b"><link rel="icon" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Mukta:wght@400;600&family=Teko:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/tt.css?v={VER}"></head><body>
<header class="top"><div class="wrap"><a class="brand" href="/"><i>10</i><span>Ten<b>Talk</b></span></a><nav class="nav">{navh}</nav></div></header>
<main>{body}</main>
<footer class="foot"><div class="wrap"><span>TenTalk – रोज़ 10 सवाल, पक्की तैयारी</span><a href="/about/">हमारे बारे में</a><a href="/privacy/">प्राइवेसी</a><a href="{YT}" rel="noopener">YouTube: Daily Exam GK</a><span>© 2026 TenTalk</span></div></footer>
<script data-goatcounter="https://tentalk.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script src="/assets/tt.js?v={VER}" defer></script></body></html>"""
    p = os.path.join(OUT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf8").write(doc)

PER = 50  # questions per subject page
SUBJ_OF = {v: k for k, v in SUBJ_EN.items()}
HAS_PYQ = False

def norm(t): return "".join(ch for ch in t if ch.isalnum())

def qcards(qs, show_tag=True):
    out = []
    for i, q in enumerate(qs):
        opts = "".join(f'<button class="opt" type="button"><span class="bub">{"ABCD"[j]}</span><span class="ot">{E(o)}</span></button>' for j, o in enumerate(q["options"]))
        tag = f'<a class="tag" href="/vishay/{q["subject"]}/">{SUBJ[q["subject"]]}</a>' if show_tag else (f'<a class="tag" href="/quiz/{q["date"]}/">{hdate(q["d"])}</a>' if "date" in q else "")
        out.append(f'<li class="q" id="q{i + 1}" data-a="{q["answer"]}"><div class="qh"><span class="qn num">{i + 1}</span>{tag}</div>'
                   f'<p class="qt">{E(q["q"])}</p><div class="opts">{opts}</div><p class="verdict" hidden></p>'
                   f'<p class="fact" hidden><b>याद रखें:</b> {E(q["fact"])}</p></li>')
    return '<ol class="qs">' + "".join(out) + "</ol>"

def answer_key(qs):
    li = "".join(f'<li>({"ABCD"[q["answer"]]}) {E(q["options"][q["answer"]])}</li>' for q in qs)
    return f'<details class="key"><summary>उत्तर कुंजी (Answer key)</summary><ol>{li}</ol></details>'

def slip(daily, nav_links):
    return f"""<div class="slip" id="slip" hidden><h2>आपका स्कोर</h2><div class="big" id="slip-score">0/10</div><p id="slip-msg"></p>
<div class="btns"><a class="btn wa" id="share-wa" href="#" rel="noopener">WhatsApp पर दोस्तों को चुनौती दें</a>{nav_links}<button class="btn alt" id="again" type="button">दोबारा हल करें</button></div>
{'<p style="margin:12px 0 0">नए 10 सवाल रोज़ सुबह 7 बजे। कल फिर आइए!</p>' if daily else ''}</div>"""

def omr(d, qs, mock=False):
    dd = f"{d.day:02d}{d.month:02d}{d.year}"
    boxes = "".join(f"<span>{c}</span>" + ("<em></em>" if k in (1, 3) else "") for k, c in enumerate(dd))
    rows = "".join(f'<li data-i="{i}"><a href="#q{i + 1}"><span class="n">{i + 1}</span>' + "".join(f'<span class="b">{"ABCD"[j]}</span>' for j in range(4)) + '<span class="mk"></span></a></li>' for i in range(len(qs)))
    clock = '<div class="clockrow"><span class="clock num" id="clock">15:00</span><small>बचा समय</small></div>' if mock else ""
    sub = '<button class="btn submit" type="button" data-submit>टेस्ट जमा करें</button>' if mock else ""
    return f"""<aside><div class="omr"><h2>उत्तर पत्रक</h2><div class="boxes" aria-label="तारीख">{boxes}</div>{clock}<ol class="grid">{rows}</ol>
<div class="score"><span class="num" id="score">0/{len(qs)}</span><small>{'हल किए' if mock else 'सही'}</small></div><div class="bar"><i id="bar"></i></div>{sub}</div></aside>"""

def yt_box():
    return f'<div class="yt"><div><b>हर सुबह एक GK सवाल, YouTube पर</b><p>Daily Exam GK चैनल पर रोज़ का सवाल और हर रविवार 20 सवालों का मॉक टेस्ट।</p></div><a class="btn" href="{YT}" rel="noopener">Subscribe करें</a></div>'

def build():
    global VER
    today = datetime.datetime.now(ZoneInfo("Asia/Kolkata")).date()
    days = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
        x = json.load(open(f, encoding="utf8")); d = datetime.date.fromisoformat(x["date"])
        assert len(x["questions"]) == 10, f
        for q in x["questions"]:
            assert q["subject"] in SUBJ and len(q["options"]) == 4 and 0 <= q["answer"] <= 3, (f, q["q"])
        if d <= today: days.append((d, x["questions"]))
    days.sort(key=lambda t: t[0])
    seen = {}
    for d, qs in days:
        for q in qs:
            k = norm(q["q"]); assert k not in seen, f"duplicate question on {d} and {seen.get(k)}: {q['q']}"; seen[k] = d
    mocks = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "mock", "*.json"))):
        d = datetime.date.fromisoformat(os.path.basename(f)[:10]); x = json.load(open(f, encoding="utf8"))
        qs = [{"subject": SUBJ_OF[q["topic"]], "q": q["q"], "options": q["options"], "answer": q["answer"], "fact": q["fact"]} for q in x["questions"]]
        for q in qs: assert len(q["options"]) == 4 and 0 <= q["answer"] <= 3, (f, q["q"])
        if d <= today: mocks.append((d, x.get("week", ""), qs))
    pyqs = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "pyq", "*.json"))):
        x = json.load(open(f, encoding="utf8"))
        assert x.get("source", {}).get("url", "").startswith("https://"), f"PYQ needs an official source link: {f}"
        for q in x["questions"]: assert q["subject"] in SUBJ and len(q["options"]) == 4 and 0 <= q["answer"] <= 3, (f, q["q"])
        if x["questions"]: pyqs.append(x)
    global HAS_PYQ
    HAS_PYQ = bool(pyqs)
    VER = days[-1][0].strftime("%Y%m%d")
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    for f in ("favicon.png", "apple-touch-icon.png", "og.png"):
        if os.path.exists(os.path.join(ROOT, "img", f)): shutil.copy(os.path.join(ROOT, "img", f), OUT)
    urls = []

    mockcard = ""
    if mocks:
        md, mw, mq = mocks[-1]
        mockcard = f'<div class="mockcard"><span class="clock num">15:00</span><div><b>इस हफ़्ते का मॉक टेस्ट</b><p>{len(mq)} सवाल, 15 मिनट, असली परीक्षा की तरह। नतीजा आख़िर में।</p></div><a class="btn" href="/mock/{md}/">टेस्ट शुरू करें</a></div>'
    # daily quiz pages (+ home = latest)
    for k, (d, qs) in enumerate(days):
        prev = f'<a class="btn alt" href="/quiz/{days[k - 1][0]}/">पिछले दिन का क्विज़</a>' if k else ""
        subjects = "، ".join(dict.fromkeys(SUBJ[q["subject"]] for q in qs)).replace("،", ",")
        desc = f"{hdate(d)} के 10 GK सवाल हिंदी में, उत्तर और व्याख्या सहित: {subjects}। SSC, Railway, Bank और राज्य परीक्षाओं की तैयारी के लिए।"
        for home in ((False, True) if k == len(days) - 1 else (False,)):
            h1 = "आज के 10 GK सवाल" if home else f"GK क्विज़: {hdate(d)}"
            body = f"""<div class="wrap head"><h1>{h1}</h1><p class="date">{hdate(d)} · {WD[d.weekday()]}</p>
<p>SSC, Railway, Bank और राज्य परीक्षाओं के लिए। हर सवाल का जवाब चुनते ही सही उत्तर और एक याद रखने लायक तथ्य दिखेगा।</p><p id="played" hidden></p></div>
<div class="wrap hall" data-quiz="{d}" data-daily="1"><div>{mockcard if home else ""}{qcards(qs)}{slip(True, prev)}{answer_key(qs)}{yt_box()}</div>{omr(d, qs)}</div>"""
            title = (f"आज का GK क्विज़ ({hdate(d)}) – 10 सवाल हिंदी में | TenTalk" if home else f"GK क्विज़ {hdate(d)} – 10 सवाल उत्तर सहित (SSC, Railway) | TenTalk")
            page("/" if home else f"/quiz/{d}/", title, desc, body, canon="/" if home else None, cur="today" if home else "")
        urls.append((f"/quiz/{d}/", d))

    # subject practice pages
    by = {s: [] for s in SUBJ}
    for d, qs in reversed(days):
        for q in qs: by[q["subject"]].append(dict(q, date=str(d), d=d))
    for s, allq in by.items():
        if not allq: continue
        chunks = [allq[i:i + PER] for i in range(0, len(allq), PER)]
        for n, qs in enumerate(chunks, 1):
            path = f"/vishay/{s}/" + (f"{n}/" if n > 1 else "")
            pg = "".join((f'<span>{k}</span>' if k == n else f'<a href="/vishay/{s}/{"" if k == 1 else f"{k}/"}">{k}</a>') for k in range(1, len(chunks) + 1)) if len(chunks) > 1 else ""
            pg = f'<nav class="pages" aria-label="पेज">{pg}</nav>' if pg else ""
            part = f" (भाग {n})" if n > 1 else ""
            body = f"""<div class="wrap head"><h1>{SUBJ[s]} ({SUBJ_EN[s]}) GK प्रश्न{part}</h1><p class="date">कुल {len(allq)} सवाल, उत्तर और तथ्य सहित{f' · इस पेज पर {len(qs)}' if len(chunks) > 1 else ''}</p>
<p>TenTalk के सभी दैनिक क्विज़ से {SUBJ[s]} के सवाल, सबसे नए पहले। जवाब चुनिए और तुरंत जाँचिए।</p></div>
<div class="wrap hall solo" data-quiz="vishay-{s}-{n}-{len(qs)}"><div>{qcards(qs, show_tag=False)}{slip(False, '<a class="btn alt" href="/">आज का क्विज़</a>')}{pg}{answer_key(qs)}</div>
<aside><div class="omr"><h2>{SUBJ[s]}</h2><div class="score"><span class="num" id="score">0/{len(qs)}</span><small>सही</small></div><div class="bar"><i id="bar"></i></div></div></aside></div>"""
            page(path, f"{SUBJ[s]} GK प्रश्न हिंदी में ({SUBJ_EN[s]}){part} – {len(allq)} सवाल उत्तर सहित | TenTalk",
                 f"{SUBJ[s]} ({SUBJ_EN[s]}) के GK प्रश्न हिंदी में, उत्तर और तथ्य सहित{part}। SSC, Railway, Bank परीक्षाओं की तैयारी के लिए मुफ़्त प्रैक्टिस।", body)
            urls.append((path, days[-1][0]))
    subj_html = '<div class="subj">' + "".join(f'<a href="/vishay/{s}/">{SUBJ[s]}<span>{len(q)} सवाल</span></a>' for s, q in by.items() if q) + "</div>"
    page("/vishay/", "विषय के अनुसार GK प्रश्न हिंदी में | TenTalk", "राजव्यवस्था, इतिहास, भूगोल, विज्ञान, स्टैटिक GK और अर्थव्यवस्था के GK प्रश्न, उत्तर सहित।",
         f'<div class="wrap head"><h1>विषय के अनुसार प्रैक्टिस</h1><p>हर विषय में अब तक के सारे सवाल, उत्तर और तथ्य सहित। हर दिन नए सवाल जुड़ते हैं।</p></div><div class="wrap sect">{subj_html}</div>', cur="vishay")
    urls.append(("/vishay/", days[-1][0]))

    # weekly mock tests
    for n, (d, week, qs) in enumerate(mocks, 1):
        body = f"""<div class="wrap head"><h1>मॉक टेस्ट #{n}: {len(qs)} GK सवाल</h1><p class="date">{E(week) + ' · ' if week else ''}{hdate(d)}</p>
<p>15 मिनट, {len(qs)} सवाल, असली परीक्षा की तरह: जवाब बदल सकते हैं, सही-गलत आख़िर में दिखेगा। टाइमर पहला जवाब चुनते ही शुरू होगा।</p></div>
<div class="wrap hall mock" data-quiz="mock-{d}" data-mode="mock" data-minutes="15"><div>{qcards(qs)}<button class="btn submit submit-end" type="button" data-submit>टेस्ट जमा करें</button>
{slip(False, '<a class="btn alt" href="/mock/">सारे मॉक टेस्ट</a>')}<details class="key"><summary>उत्तर कुंजी (टेस्ट के बाद देखें)</summary><ol>{"".join(f'<li>({"ABCD"[q["answer"]]}) {E(q["options"][q["answer"]])}</li>' for q in qs)}</ol></details>{yt_box()}</div>{omr(d, qs, mock=True)}</div>"""
        page(f"/mock/{d}/", f"GK मॉक टेस्ट #{n} ({len(qs)} सवाल, 15 मिनट) – SSC, Railway, Bank | TenTalk",
             f"मुफ़्त GK मॉक टेस्ट हिंदी में: {len(qs)} सवाल, 15 मिनट का टाइमर, आख़िर में स्कोर और हर सवाल का उत्तर व तथ्य। SSC, Railway, Bank परीक्षाओं के लिए।", body)
        urls.append((f"/mock/{d}/", d))
    if mocks:
        items = "".join(f'<li><a href="/mock/{d}/"><span>मॉक टेस्ट #{n} · {E(w) or hdate(d)}</span><span class="sc" data-mock-for="mock-{d}"></span></a></li>' for n, (d, w, _) in reversed(list(enumerate(mocks, 1))))
        page("/mock/", "मुफ़्त GK मॉक टेस्ट हिंदी में – हर हफ़्ते नया | TenTalk", "हर रविवार 20 सवालों का नया GK मॉक टेस्ट, 15 मिनट के टाइमर के साथ। SSC, Railway, Bank परीक्षाओं के लिए मुफ़्त।",
             f'<div class="wrap head"><h1>मॉक टेस्ट</h1><p>हर रविवार 20 नए सवाल, 15 मिनट। असली परीक्षा की तरह अभ्यास कीजिए, नतीजा आख़िर में।</p></div><div class="wrap sect"><ul class="days">{items}</ul></div>', cur="mock")
        urls.append(("/mock/", mocks[-1][0]))

    # previous-year questions (only from official papers, each set carries its source link)
    for x in pyqs:
        qs = x["questions"]; slug = x["slug"]
        body = f"""<div class="wrap head"><h1>{E(x["exam"])}: GK प्रश्न</h1><p class="date">{len(qs)} सवाल, उत्तर सहित</p>
<p>ये सवाल आधिकारिक प्रश्न-पत्र या उत्तर-कुंजी से लिए गए हैं। स्रोत: <a href="{E(x["source"]["url"])}" rel="noopener">{E(x["source"]["title"])}</a></p></div>
<div class="wrap hall solo" data-quiz="pyq-{slug}"><div>{qcards(qs)}{slip(False, '<a class="btn alt" href="/pyq/">सारे पिछले वर्ष के प्रश्न</a>')}{answer_key(qs)}</div>
<aside><div class="omr"><h2>PYQ</h2><div class="score"><span class="num" id="score">0/{len(qs)}</span><small>सही</small></div><div class="bar"><i id="bar"></i></div></div></aside></div>"""
        page(f"/pyq/{slug}/", f"{x['exam']} GK प्रश्न हिंदी में, उत्तर सहित | TenTalk", f"{x['exam']} के GK प्रश्न हिंदी में, आधिकारिक प्रश्न-पत्र से, उत्तर और तथ्य सहित।", body)
        urls.append((f"/pyq/{slug}/", days[-1][0]))
    if pyqs:
        items = "".join(f'<li><a href="/pyq/{x["slug"]}/"><span>{E(x["exam"])}</span><span class="sc">{len(x["questions"])}</span></a></li>' for x in pyqs)
        page("/pyq/", "पिछले वर्ष के GK प्रश्न (PYQ) हिंदी में | TenTalk", "SSC, Railway और अन्य परीक्षाओं के पिछले वर्ष के GK प्रश्न, आधिकारिक प्रश्न-पत्रों से, उत्तर सहित।",
             f'<div class="wrap head"><h1>पिछले वर्ष के प्रश्न</h1><p>सिर्फ़ आधिकारिक प्रश्न-पत्रों से। हर सेट के साथ उसका स्रोत लिखा है।</p></div><div class="wrap sect"><ul class="days">{items}</ul></div>', cur="pyq")
        urls.append(("/pyq/", days[-1][0]))

    # archive
    items = "".join(f'<li><a href="/quiz/{d}/"><span>{hdate(d)} · {WD[d.weekday()]}</span><span class="sc" data-score-for="{d}"></span></a></li>' for d, _ in reversed(days))
    page("/archive/", "पिछले सभी GK क्विज़ – तारीख के अनुसार | TenTalk", "TenTalk के सभी दैनिक GK क्विज़, तारीख के अनुसार। हर क्विज़ में 10 सवाल, उत्तर सहित।",
         f'<div class="wrap head"><h1>पिछले क्विज़</h1><p>जो दिन छूट गए, यहाँ से हल कीजिए। आपके स्कोर इसी फ़ोन पर याद रहते हैं।</p></div><div class="wrap sect"><ul class="days">{items}</ul><h2 style="margin-top:28px">विषय के अनुसार</h2>{subj_html}</div>', cur="archive")
    urls.append(("/archive/", days[-1][0]))

    # about / privacy / 404
    page("/about/", "TenTalk के बारे में | रोज़ 10 GK सवाल", "TenTalk हिंदी में रोज़ 10 GK सवालों का मुफ़्त क्विज़ है, सरकारी परीक्षाओं की तैयारी के लिए।", f"""<div class="wrap prose"><div class="head" style="padding-left:0"><h1>TenTalk के बारे में</h1></div>
<p>TenTalk पर हर दिन 10 नए सामान्य ज्ञान (GK) सवाल आते हैं, हिंदी में और बिल्कुल मुफ़्त। ये SSC, Railway, Bank, Police और राज्य स्तर की परीक्षाओं के स्तर के होते हैं।</p>
<h2>सवाल कैसे बनते हैं</h2><p>हर दिन राजव्यवस्था, इतिहास, भूगोल, विज्ञान, स्टैटिक GK और अर्थव्यवस्था से सवाल लिए जाते हैं। हम केवल स्थायी तथ्य पूछते हैं, जिनका एक ही सही उत्तर हो, और उन्हें NCERT, संविधान के पाठ और सरकारी स्रोतों से मिलाकर जाँचते हैं।</p>
<h2>कोई गलती दिखे?</h2><p>हमसे भी गलती हो सकती है। अगर किसी सवाल या उत्तर में गलती दिखे, तो हमारे YouTube चैनल <a href="{YT}" rel="noopener">Daily Exam GK</a> पर कमेंट करके बताइए। हम जाँचकर उसे ठीक करेंगे।</p>
<h2>लॉग-इन की ज़रूरत नहीं</h2><p>कोई अकाउंट नहीं, कोई फ़ीस नहीं। आपके स्कोर सिर्फ़ आपके अपने फ़ोन या ब्राउज़र में सेव रहते हैं।</p></div>""", cur="about")
    page("/privacy/", "प्राइवेसी नीति | TenTalk", "TenTalk की प्राइवेसी नीति।", """<div class="wrap prose"><div class="head" style="padding-left:0"><h1>प्राइवेसी नीति</h1></div>
<p>TenTalk पर कोई अकाउंट नहीं बनता और हम आपका नाम, फ़ोन नंबर या ईमेल नहीं माँगते।</p>
<h2>आपके स्कोर</h2><p>आपके जवाब और स्कोर सिर्फ़ आपके ब्राउज़र (localStorage) में सेव होते हैं, हमारे सर्वर पर नहीं। ब्राउज़र का डेटा साफ़ करने पर ये मिट जाते हैं।</p>
<h2>विज़िटर गिनती</h2><p>हम GoatCounter से पेज-व्यू गिनते हैं। यह कुकी नहीं लगाता और किसी व्यक्ति की पहचान नहीं करता।</p>
<h2>विज्ञापन</h2><p>भविष्य में इस साइट पर विज्ञापन (जैसे Google AdSense) दिख सकते हैं। ऐसा होने पर यह नीति अपडेट की जाएगी और विज्ञापन कंपनियाँ कुकी का उपयोग कर सकती हैं।</p>
<p>अंतिम अपडेट: दिसंबर 2026</p></div>""")
    page("/404.html", "पेज नहीं मिला | TenTalk", "यह पेज मौजूद नहीं है।", '<div class="wrap head"><h1>यह पेज नहीं मिला</h1><p>हो सकता है लिंक पुराना हो। <a href="/">आज का क्विज़ खोलें</a>।</p></div>')
    urls += [("/about/", days[-1][0]), ("/privacy/", days[-1][0])]

    sm = "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>" for u, d in [("/", days[-1][0])] + urls)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    open(os.path.join(OUT, "_redirects"), "w").write("/app/*  /  302\n/app  /  302\n/play  /  302\n")
    open(os.path.join(OUT, "_headers"), "w").write("/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n")
    print(f"built {len(days)} days (latest {days[-1][0]}), {len(mocks)} mock tests, {len(pyqs)} PYQ sets, {len(urls) + 1} urls")

if __name__ == "__main__":
    build()
