"""TenTalk – daily 10-question GK quiz in Hindi and English. Builds the static site in ./site from ./data.
Usage: python3 build.py            (publishes everything dated up to today, India time)
Hindi pages live at /…, English pages at /en/…. Every question needs Hindi text plus an "en" block:
 {"subject": polity|history|geography|science|static|economy, "q": str, "options": [4], "answer": 0-3, "fact": str,
  "en": {"q": str, "options": [4, same order], "fact": str}}"""
import json, os, shutil, glob, datetime, html
from zoneinfo import ZoneInfo

BASE = "https://tentalk.in"
YT = "https://www.youtube.com/@DailyExamGKHindi?sub_confirmation=1"
WA = "https://whatsapp.com/channel/0029VbEVcrx7z4kjiL2bJQ0K"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "site")
SUBJ_EN = {"polity": "Polity", "history": "History", "geography": "Geography", "science": "Science", "static": "Static GK", "economy": "Economy"}
SUBJ = {"hi": {"polity": "राजव्यवस्था", "history": "इतिहास", "geography": "भूगोल", "science": "विज्ञान", "static": "स्टैटिक GK", "economy": "अर्थव्यवस्था"}, "en": SUBJ_EN}
SUBJ_OF = {v: k for k, v in SUBJ_EN.items()}
MON = {"hi": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
       "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}
WD = {"hi": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"], "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
PER = 50  # questions per subject page
E = html.escape
HAS_PYQ = False
# Google AdSense: put the publisher id ("ca-pub-…") in ads.json → {"client": "ca-pub-…"}. Empty = no ad code.
try: ADS = json.load(open(os.path.join(ROOT, "ads.json"))).get("client", "").strip()
except FileNotFoundError: ADS = ""

S = {
 "hi": dict(
  tagline="TenTalk – रोज़ 10 सवाल, पक्की तैयारी", today="आज का क्विज़", mock="मॉक टेस्ट", archive="पिछले क्विज़", subjects="विषय", pyq="पिछले वर्ष के प्रश्न", about="हमारे बारे में", privacy="प्राइवेसी",
  wa_follow="WhatsApp पर फ़ॉलो करें", wa_t="रोज़ के 10 सवाल सीधे WhatsApp पर", wa_p="हर सुबह नया क्विज़ आते ही आपको पता चल जाएगा। फ़ॉलो करें, बिल्कुल मुफ़्त।",
  switch="English", fs_lbl="अक्षर बड़े/छोटे करें", theme_lbl="डार्क/लाइट मोड", remember="याद रखें:", key="उत्तर कुंजी (Answer key)", key_mock="उत्तर कुंजी (टेस्ट के बाद देखें)", your_score="आपका स्कोर",
  wa="WhatsApp पर दोस्तों को चुनौती दें", again="दोबारा हल करें", come_back="नए 10 सवाल रोज़ सुबह 7 बजे। कल फिर आइए!", prev_day="पिछले दिन का क्विज़",
  sheet="उत्तर पत्रक", date_lbl="तारीख", correct="सही", done_lbl="हल किए", time_left="बचा समय", submit="टेस्ट जमा करें", pages="पेज",
  yt_t="हर सुबह एक GK सवाल, YouTube पर", yt_p="Daily Exam GK चैनल पर रोज़ का सवाल और हर रविवार 20 सवालों का मॉक टेस्ट।", yt_b="Subscribe करें",
  mockcard_t="इस हफ़्ते का मॉक टेस्ट", mockcard_p="{n} सवाल, 15 मिनट, असली परीक्षा की तरह। नतीजा आख़िर में।", mockcard_b="टेस्ट शुरू करें",
  h1_home="आज के 10 GK सवाल", h1_day="GK क्विज़: {d}", lead_day="SSC, Railway, Bank और राज्य परीक्षाओं के लिए। हर सवाल का जवाब चुनते ही सही उत्तर और एक याद रखने लायक तथ्य दिखेगा।",
  t_home="आज का GK क्विज़ ({d}) – 10 सवाल हिंदी में | TenTalk", t_day="GK क्विज़ {d} – 10 सवाल उत्तर सहित (SSC, Railway) | TenTalk",
  d_day="{d} के 10 GK सवाल हिंदी में, उत्तर और व्याख्या सहित: {s}। SSC, Railway, Bank और राज्य परीक्षाओं की तैयारी के लिए।",
  h1_subj="{s} ({e}) GK प्रश्न{p}", part=" (भाग {n})", subj_count="कुल {n} सवाल, उत्तर और तथ्य सहित", subj_here=" · इस पेज पर {n}",
  lead_subj="TenTalk के सभी दैनिक क्विज़ से {s} के सवाल, सबसे नए पहले। जवाब चुनिए और तुरंत जाँचिए।",
  t_subj="{s} GK प्रश्न हिंदी में ({e}){p} – {n} सवाल उत्तर सहित | TenTalk", d_subj="{s} ({e}) के GK प्रश्न हिंदी में, उत्तर और तथ्य सहित{p}। SSC, Railway, Bank परीक्षाओं की तैयारी के लिए मुफ़्त प्रैक्टिस।",
  n_q="{n} सवाल", t_subjs="विषय के अनुसार GK प्रश्न हिंदी में | TenTalk", d_subjs="राजव्यवस्था, इतिहास, भूगोल, विज्ञान, स्टैटिक GK और अर्थव्यवस्था के GK प्रश्न, उत्तर सहित।",
  h1_subjs="विषय के अनुसार प्रैक्टिस", lead_subjs="हर विषय में अब तक के सारे सवाल, उत्तर और तथ्य सहित। हर दिन नए सवाल जुड़ते हैं।",
  h1_mock="मॉक टेस्ट #{n}: {q} GK सवाल", lead_mock="15 मिनट, {q} सवाल, असली परीक्षा की तरह: जवाब बदल सकते हैं, सही-गलत आख़िर में दिखेगा। टाइमर पहला जवाब चुनते ही शुरू होगा।",
  t_mock="GK मॉक टेस्ट #{n} ({q} सवाल, 15 मिनट) – SSC, Railway, Bank | TenTalk", d_mock="मुफ़्त GK मॉक टेस्ट हिंदी में: {q} सवाल, 15 मिनट का टाइमर, आख़िर में स्कोर और हर सवाल का उत्तर व तथ्य। SSC, Railway, Bank परीक्षाओं के लिए।",
  all_mocks="सारे मॉक टेस्ट", mock_item="मॉक टेस्ट #{n}", t_mocks="मुफ़्त GK मॉक टेस्ट हिंदी में – हर हफ़्ते नया | TenTalk", d_mocks="हर रविवार 20 सवालों का नया GK मॉक टेस्ट, 15 मिनट के टाइमर के साथ। SSC, Railway, Bank परीक्षाओं के लिए मुफ़्त।",
  h1_mocks="मॉक टेस्ट", lead_mocks="हर रविवार 20 नए सवाल, 15 मिनट। असली परीक्षा की तरह अभ्यास कीजिए, नतीजा आख़िर में।",
  t_arch="पिछले सभी GK क्विज़ – तारीख के अनुसार | TenTalk", d_arch="TenTalk के सभी दैनिक GK क्विज़, तारीख के अनुसार। हर क्विज़ में 10 सवाल, उत्तर सहित।",
  h1_arch="पिछले क्विज़", lead_arch="जो दिन छूट गए, यहाँ से हल कीजिए। आपके स्कोर इसी फ़ोन पर याद रहते हैं।", by_subj="विषय के अनुसार",
  h1_pyq="{x}: GK प्रश्न", pyq_count="{n} सवाल, उत्तर सहित", pyq_lead="ये सवाल आधिकारिक प्रश्न-पत्र या उत्तर-कुंजी से लिए गए हैं। स्रोत:", all_pyq="सारे पिछले वर्ष के प्रश्न",
  t_pyq="{x} GK प्रश्न हिंदी में, उत्तर सहित | TenTalk", d_pyq="{x} के GK प्रश्न हिंदी में, आधिकारिक प्रश्न-पत्र से, उत्तर और तथ्य सहित।",
  t_pyqs="पिछले वर्ष के GK प्रश्न (PYQ) हिंदी में | TenTalk", d_pyqs="SSC, Railway और अन्य परीक्षाओं के पिछले वर्ष के GK प्रश्न, आधिकारिक प्रश्न-पत्रों से, उत्तर सहित।",
  h1_pyqs="पिछले वर्ष के प्रश्न", lead_pyqs="सिर्फ़ आधिकारिक प्रश्न-पत्रों से। हर सेट के साथ उसका स्रोत लिखा है।",
  t_404="पेज नहीं मिला | TenTalk", h1_404="यह पेज नहीं मिला", p_404='हो सकता है लिंक पुराना हो। <a href="/">आज का क्विज़ खोलें</a>।',
  t_about="TenTalk के बारे में | रोज़ 10 GK सवाल", d_about="TenTalk हिंदी और अंग्रेज़ी में रोज़ 10 GK सवालों का मुफ़्त क्विज़ है, सरकारी परीक्षाओं की तैयारी के लिए।",
  about_body="""<h1>TenTalk के बारे में</h1></div>
<p>TenTalk पर हर दिन 10 नए सामान्य ज्ञान (GK) सवाल आते हैं, हिंदी और अंग्रेज़ी में, बिल्कुल मुफ़्त। ये SSC, Railway, Bank, Police और राज्य स्तर की परीक्षाओं के स्तर के होते हैं। हर रविवार 20 सवालों का एक टाइमर वाला मॉक टेस्ट भी आता है।</p>
<h2>सवाल कैसे बनते हैं</h2><p>हर दिन राजव्यवस्था, इतिहास, भूगोल, विज्ञान, स्टैटिक GK और अर्थव्यवस्था से सवाल लिए जाते हैं। हम केवल स्थायी तथ्य पूछते हैं, जिनका एक ही सही उत्तर हो, और उन्हें NCERT, संविधान के पाठ और सरकारी स्रोतों से मिलाकर जाँचते हैं।</p>
<h2>कोई गलती दिखे?</h2><p>हमसे भी गलती हो सकती है। अगर किसी सवाल या उत्तर में गलती दिखे, तो हमारे YouTube चैनल <a href="{yt}" target="_blank" rel="noopener">Daily Exam GK</a> पर कमेंट करके बताइए। हम जाँचकर उसे ठीक करेंगे।</p>
<h2>लॉग-इन की ज़रूरत नहीं</h2><p>कोई अकाउंट नहीं, कोई फ़ीस नहीं। आपके स्कोर सिर्फ़ आपके अपने फ़ोन या ब्राउज़र में सेव रहते हैं।</p>""",
  t_priv="प्राइवेसी नीति | TenTalk", d_priv="TenTalk की प्राइवेसी नीति।",
  priv_body="""<h1>प्राइवेसी नीति</h1></div>
<p>TenTalk पर कोई अकाउंट नहीं बनता और हम आपका नाम, फ़ोन नंबर या ईमेल नहीं माँगते।</p>
<h2>आपके स्कोर</h2><p>आपके जवाब और स्कोर सिर्फ़ आपके ब्राउज़र (localStorage) में सेव होते हैं, हमारे सर्वर पर नहीं। ब्राउज़र का डेटा साफ़ करने पर ये मिट जाते हैं।</p>
<h2>विज़िटर गिनती</h2><p>हम GoatCounter से पेज-व्यू गिनते हैं। यह कुकी नहीं लगाता और किसी व्यक्ति की पहचान नहीं करता।</p>
<h2>विज्ञापन</h2><p>इस साइट पर Google AdSense के विज्ञापन दिखते हैं, जिनसे TenTalk मुफ़्त रहता है। Google और उसके पार्टनर कुकी का उपयोग करके आपके इस साइट और दूसरी साइटों पर पहले के विज़िट के आधार पर विज्ञापन दिखा सकते हैं। आप <a href="https://adssettings.google.com" target="_blank" rel="noopener">Google विज्ञापन सेटिंग</a> में पर्सनलाइज़्ड विज्ञापन बंद कर सकते हैं। ज़्यादा जानकारी: <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">Google पार्टनर साइटों पर डेटा का उपयोग</a>।</p>
<p>अंतिम अपडेट: दिसंबर 2026</p>"""),
 "en": dict(
  tagline="TenTalk – 10 questions a day, real preparation", today="Today's quiz", mock="Mock tests", archive="Past quizzes", subjects="Subjects", pyq="Previous-year questions", about="About", privacy="Privacy",
  wa_follow="Follow on WhatsApp", wa_t="Get the daily 10 questions on WhatsApp", wa_p="Know the moment each morning's new quiz is up. Follow the channel, it's free.",
  switch="हिंदी", fs_lbl="Bigger/smaller text", theme_lbl="Dark/light mode", remember="Remember:", key="Answer key", key_mock="Answer key (check after the test)", your_score="Your score",
  wa="Challenge friends on WhatsApp", again="Try again", come_back="10 new questions every morning at 7. See you tomorrow!", prev_day="Previous day's quiz",
  sheet="Answer sheet", date_lbl="Date", correct="correct", done_lbl="answered", time_left="time left", submit="Submit test", pages="Pages",
  yt_t="One GK question every morning on YouTube", yt_p="The Daily Exam GK channel (Hindi) posts a daily question and a 20-question mock test every Sunday.", yt_b="Subscribe",
  mockcard_t="This week's mock test", mockcard_p="{n} questions, 15 minutes, like the real exam. Results at the end.", mockcard_b="Start the test",
  h1_home="Today's 10 GK questions", h1_day="GK quiz: {d}", lead_day="For SSC, Railway, Bank and State exams. Pick an answer to see if it's right, plus one fact worth remembering.",
  t_home="Today's GK Quiz ({d}) – 10 Questions with Answers | TenTalk", t_day="GK Quiz {d} – 10 Questions with Answers (SSC, Railway) | TenTalk",
  d_day="10 GK questions for {d} with answers and explanations: {s}. For SSC, Railway, Bank and State exam preparation.",
  h1_subj="{e} GK questions{p}", part=" (part {n})", subj_count="{n} questions in all, with answers and facts", subj_here=" · {n} on this page",
  lead_subj="Every {s} question from TenTalk's daily quizzes, newest first. Pick an answer and check it at once.",
  t_subj="{e} GK Questions{p} – {n} Questions with Answers | TenTalk", d_subj="{e} GK questions with answers and facts{p}. Free practice for SSC, Railway and Bank exams.",
  n_q="{n} questions", t_subjs="GK Questions by Subject | TenTalk", d_subjs="GK questions on Polity, History, Geography, Science, Static GK and Economy, with answers.",
  h1_subjs="Practice by subject", lead_subjs="Every question so far in each subject, with answers and facts. New questions are added every day.",
  h1_mock="Mock test #{n}: {q} GK questions", lead_mock="15 minutes, {q} questions, like the real exam: you can change answers, and results appear at the end. The timer starts when you pick your first answer.",
  t_mock="GK Mock Test #{n} ({q} Questions, 15 Minutes) – SSC, Railway, Bank | TenTalk", d_mock="Free GK mock test: {q} questions with a 15-minute timer, then your score and every answer with a fact. For SSC, Railway and Bank exams.",
  all_mocks="All mock tests", mock_item="Mock test #{n}", t_mocks="Free GK Mock Tests – New Every Week | TenTalk", d_mocks="A new 20-question GK mock test every Sunday, with a 15-minute timer. Free, for SSC, Railway and Bank exams.",
  h1_mocks="Mock tests", lead_mocks="20 new questions every Sunday, 15 minutes. Practise like the real exam; results at the end.",
  t_arch="All Past GK Quizzes by Date | TenTalk", d_arch="Every TenTalk daily GK quiz, by date. 10 questions each, with answers.",
  h1_arch="Past quizzes", lead_arch="Catch up on the days you missed. Your scores are remembered on this phone.", by_subj="By subject",
  h1_pyq="{x}: GK questions", pyq_count="{n} questions with answers", pyq_lead="These questions are taken from the official question paper or answer key. Source:", all_pyq="All previous-year questions",
  t_pyq="{x} GK Questions with Answers | TenTalk", d_pyq="{x} GK questions from the official paper, with answers and facts.",
  t_pyqs="Previous-Year GK Questions (PYQ) | TenTalk", d_pyqs="Previous-year GK questions from SSC, Railway and other exams, from official papers, with answers.",
  h1_pyqs="Previous-year questions", lead_pyqs="Only from official question papers. Each set shows its source.",
  t_404="Page not found | TenTalk", h1_404="Page not found", p_404='The link may be old. <a href="/en/">Open today\'s quiz</a>.',
  t_about="About TenTalk | 10 GK Questions a Day", d_about="TenTalk is a free daily quiz of 10 GK questions in Hindi and English, for government exam preparation.",
  about_body="""<h1>About TenTalk</h1></div>
<p>TenTalk posts 10 new general knowledge (GK) questions every day, in Hindi and English, completely free. They are at the level of SSC, Railway, Bank, Police and State exams. Every Sunday there is also a 20-question timed mock test.</p>
<h2>How the questions are made</h2><p>Each day's questions come from Polity, History, Geography, Science, Static GK and Economy. We only ask settled facts with one correct answer, and check them against NCERT, the text of the Constitution and government sources.</p>
<h2>Spotted a mistake?</h2><p>We can get things wrong too. If a question or answer looks wrong, tell us in a comment on our YouTube channel <a href="{yt}" target="_blank" rel="noopener">Daily Exam GK</a>, and we'll check and fix it.</p>
<h2>No login needed</h2><p>No account and no fees. Your scores are saved only on your own phone or browser.</p>""",
  t_priv="Privacy Policy | TenTalk", d_priv="TenTalk's privacy policy.",
  priv_body="""<h1>Privacy policy</h1></div>
<p>TenTalk has no accounts, and we never ask for your name, phone number or email.</p>
<h2>Your scores</h2><p>Your answers and scores are saved only in your browser (localStorage), not on our servers. Clearing your browser data deletes them.</p>
<h2>Visitor counts</h2><p>We count page views with GoatCounter. It sets no cookies and does not identify anyone.</p>
<h2>Ads</h2><p>This site shows ads from Google AdSense, which keep TenTalk free. Google and its partners use cookies to show ads based on your earlier visits to this site and other sites. You can turn off personalised ads in <a href="https://adssettings.google.com" target="_blank" rel="noopener">Google Ads Settings</a>. More: <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">how Google uses data on partner sites</a>.</p>
<p>Last updated: December 2026</p>"""),
}

S["hi"].update(groups="स्टडी ग्रुप", t_groups="SSC, Railway, Bank स्टडी ग्रुप (Telegram) | TenTalk", d_groups="अपनी परीक्षा के TenTalk स्टडी ग्रुप से जुड़ें: रोज़ का क्विज़, मॉक स्कोर और डाउट, Telegram पर।",
  h1_groups="स्टडी ग्रुप", lead_groups="अपनी परीक्षा का ग्रुप चुनें और साथ पढ़ने वालों से जुड़ें: रोज़ का क्विज़, मॉक टेस्ट स्कोर और डाउट। ग्रुप Telegram पर हैं, जहाँ आपका फ़ोन नंबर दूसरों को नहीं दिखता।",
  join="Telegram पर जुड़ें", g_box_t="साथ पढ़ने वालों से जुड़ें", g_box_p="SSC, Railway, Bank और राज्य परीक्षाओं के Telegram स्टडी ग्रुप।", g_box_b="ग्रुप देखें",
  g_rules="""<h2>ग्रुप के नियम</h2><ul><li>सिर्फ़ पढ़ाई की बातें: क्विज़, स्कोर, डाउट, नोट्स।</li><li>किसी को निजी मैसेज (DM) न करें, और अपना नंबर, पता या फ़ोटो कभी शेयर न करें।</li><li>कोई परेशान करे या पैसे/लिंक माँगे तो तुरंत admin को रिपोर्ट करें। ऐसे सदस्य हटा दिए जाते हैं।</li><li>कोई विज्ञापन, पेड कोर्स का प्रचार या पेपर-लीक जैसी बात नहीं।</li><li>ग्रुप 18 वर्ष या उससे अधिक उम्र के विद्यार्थियों के लिए है।</li></ul><h2>Telegram में नंबर छिपाएँ</h2><p>Settings → Privacy and Security → Phone Number → <b>Nobody</b> चुनें।</p>""")
S["en"].update(groups="Study groups", t_groups="SSC, Railway, Bank study groups (Telegram) | TenTalk", d_groups="Join the TenTalk study group for your exam: daily quiz, mock scores and doubts, on Telegram.",
  h1_groups="Study groups", lead_groups="Pick your exam's group and study with others: the daily quiz, mock test scores and doubts. Groups are on Telegram, where your phone number is not shown to others.",
  join="Join on Telegram", g_box_t="Study with others", g_box_p="Telegram study groups for SSC, Railway, Bank and state exams.", g_box_b="See groups",
  g_rules="""<h2>Group rules</h2><ul><li>Study talk only: quizzes, scores, doubts, notes.</li><li>Don't send private messages (DMs), and never share your number, address or photos.</li><li>If anyone bothers you or asks for money or links, report them to an admin at once. They will be removed.</li><li>No ads, paid-course promotion or paper-leak talk.</li><li>The groups are for students aged 18 or over.</li></ul><h2>Hide your number on Telegram</h2><p>Settings → Privacy and Security → Phone Number → choose <b>Nobody</b>.</p>""")
try: GROUPS = [g for g in json.load(open(os.path.join(ROOT, "groups.json"), encoding="utf8"))["groups"] if g.get("url", "").strip()]
except (OSError, ValueError, KeyError): GROUPS = []
for g in GROUPS: assert g["url"].startswith("https://t.me/"), f"group url must be a Telegram link: {g['slug']}"

def hdate(d, L): return f"{d.day} {MON[L][d.month - 1]} {d.year}"
def P(L, path): return path if L == "hi" else "/en" + path   # language-prefixed path
def other(L): return "en" if L == "hi" else "hi"

def page(L, path, title, desc, body, canon=None, cur="", alt=True):
    """path is the language-neutral path; the page is written at P(L, path)."""
    t = S[L]; me = P(L, path); canon = P(L, canon) if canon else me
    nav = [("/", t["today"], "today"), ("/mock/", t["mock"], "mock"), ("/archive/", t["archive"], "archive"), ("/vishay/", t["subjects"], "vishay")] + ([("/pyq/", t["pyq"], "pyq")] if HAS_PYQ else []) + ([("/groups/", t["groups"], "groups")] if GROUPS else []) + [("/about/", t["about"], "about")]
    navh = "".join(f'<a href="{P(L, h)}"{" aria-current=page" if k == cur else ""}>{x}</a>' for h, x, k in nav)
    alts = (f'<link rel="alternate" hreflang="hi" href="{BASE}{P("hi", path)}"><link rel="alternate" hreflang="en" href="{BASE}{P("en", path)}"><link rel="alternate" hreflang="x-default" href="{BASE}{P("hi", path)}">') if alt else ""
    sw = f'<a class="lang" href="{P(other(L), path)}" lang="{other(L)}" hreflang="{other(L)}">{t["switch"]}</a>'
    doc = f"""<!doctype html><html lang="{L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{BASE}{canon}">{alts}
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{BASE}{canon}"><meta property="og:type" content="website"><meta property="og:image" content="{BASE}/og{'' if L == 'hi' else '-en'}.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#c2185b"><link rel="manifest" href="/manifest{'' if L == 'hi' else '-en'}.webmanifest"><link rel="icon" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Mukta:wght@400;600&family=Poppins:wght@800&family=Teko:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/tt.css?v={VER}">
{f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS}" crossorigin="anonymous"></script>' if ADS else ''}
<script>try{{var r=document.documentElement,t=localStorage.getItem("tt_theme"),f=localStorage.getItem("tt_fs");if(t)r.dataset.theme=t;if(f)r.dataset.fs=f}}catch(e){{}}</script></head><body>
<header class="top"><div class="wrap"><a class="brand" href="{P(L, '/')}"><img src="/logo-96.png" width="34" height="34" alt=""><span>Ten<b>Talk</b></span></a><nav class="nav">{navh}{sw}<span class="tools"><button class="tool" type="button" id="fs-btn" aria-label="{t["fs_lbl"]}" title="{t["fs_lbl"]}">A+</button><button class="tool" type="button" id="theme-btn" aria-label="{t["theme_lbl"]}" title="{t["theme_lbl"]}">🌙</button></span></nav></div></header>
<main>{body}</main>
<footer class="foot"><div class="wrap"><span>{t["tagline"]}</span><a href="{P(L, '/about/')}">{t["about"]}</a><a href="{P(L, '/privacy/')}">{t["privacy"]}</a><a href="{WA}" target="_blank" rel="noopener" data-goatcounter-click="follow-wa-foot">WhatsApp</a><a href="{YT}" target="_blank" rel="noopener">YouTube: Daily Exam GK</a>{sw}<span>© 2026 TenTalk</span></div></footer>
<script data-goatcounter="https://tentalk.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script src="/assets/tt.js?v={VER}" defer></script></body></html>"""
    p = os.path.join(OUT, me.strip("/"), "index.html") if me.endswith("/") else os.path.join(OUT, me.strip("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf8").write(doc)

def tx(q, L):  # question text in language L
    return (q["q"], q["options"], q["fact"]) if L == "hi" else (q["en"]["q"], q["en"]["options"], q["en"]["fact"])

def qcards(qs, L, show_tag=True):
    out = []
    for i, q in enumerate(qs):
        qt, opts, fact = tx(q, L)
        oh = "".join(f'<button class="opt" type="button"><span class="bub">{"ABCD"[j]}</span><span class="ot">{E(o)}</span></button>' for j, o in enumerate(opts))
        tag = f'<a class="tag" href="{P(L, "/vishay/" + q["subject"] + "/")}">{SUBJ[L][q["subject"]]}</a>' if show_tag else (f'<a class="tag" href="{P(L, "/quiz/" + q["date"] + "/")}">{hdate(q["d"], L)}</a>' if "date" in q else "")
        if "no" in q: tag += f'<span class="tag">· {"मूल प्रश्न" if L == "hi" else "Original Q"} {q["no"]}</span>'
        out.append(f'<li class="q" id="q{i + 1}" data-a="{q["answer"]}"><div class="qh"><span class="qn num">{i + 1}</span>{tag}</div>'
                   f'<p class="qt">{E(qt)}</p><div class="opts">{oh}</div><p class="verdict" hidden></p>'
                   f'<p class="fact" hidden><b>{S[L]["remember"]}</b> {E(fact)}</p></li>')
    return '<ol class="qs">' + "".join(out) + "</ol>"

def answer_key(qs, L, label="key"):
    li = "".join(f'<li>({"ABCD"[q["answer"]]}) {E(tx(q, L)[1][q["answer"]])}</li>' for q in qs)
    return f'<details class="key"><summary>{S[L][label]}</summary><ol>{li}</ol></details>'

def slip(L, daily, nav_links):
    t = S[L]
    return f"""<div class="slip" id="slip" hidden><h2>{t["your_score"]}</h2><div class="big" id="slip-score">0/10</div><p id="slip-msg"></p>
<div class="btns"><a class="btn wa" id="share-wa" href="#" target="_blank" rel="noopener">{t["wa"]}</a><a class="btn alt" href="{WA}" target="_blank" rel="noopener" data-goatcounter-click="follow-wa-slip">📲 {t["wa_follow"]}</a>{nav_links}<button class="btn alt" id="again" type="button">{t["again"]}</button></div>
{f'<p class="streak" id="streak" hidden></p><p style="margin:8px 0 0">{t["come_back"]}</p><button class="btn alt install" type="button" hidden></button>' if daily else ''}</div>"""

def omr(L, d, qs, mock=False):
    t = S[L]; dd = f"{d.day:02d}{d.month:02d}{d.year}"
    boxes = "".join(f"<span>{c}</span>" + ("<em></em>" if k in (1, 3) else "") for k, c in enumerate(dd))
    rows = "".join(f'<li data-i="{i}"><a href="#q{i + 1}"><span class="n">{i + 1}</span>' + "".join(f'<span class="b">{"ABCD"[j]}</span>' for j in range(4)) + '<span class="mk"></span></a></li>' for i in range(len(qs)))
    clock = f'<div class="clockrow"><span class="clock num" id="clock">15:00</span><small>{t["time_left"]}</small></div>' if mock else ""
    sub = f'<button class="btn submit" type="button" data-submit>{t["submit"]}</button>' if mock else ""
    return f"""<aside><div class="omr"><h2>{t["sheet"]}</h2><div class="boxes" aria-label="{t["date_lbl"]}">{boxes}</div>{clock}<ol class="grid">{rows}</ol>
<div class="score"><span class="num" id="score">0/{len(qs)}</span><small>{t["done_lbl"] if mock else t["correct"]}</small></div><div class="bar"><i id="bar"></i></div>{sub}</div></aside>"""

def side(L, title, n):
    return f'<aside><div class="omr"><h2>{title}</h2><div class="score"><span class="num" id="score">0/{n}</span><small>{S[L]["correct"]}</small></div><div class="bar"><i id="bar"></i></div></div></aside>'

def yt_box(L):
    t = S[L]
    return f'<div class="yt wa-box"><div><b>{t["wa_t"]}</b><p>{t["wa_p"]}</p></div><a class="btn wa" href="{WA}" target="_blank" rel="noopener" data-goatcounter-click="follow-wa-box">{t["wa_follow"]}</a></div><div class="yt"><div><b>{t["yt_t"]}</b><p>{t["yt_p"]}</p></div><a class="btn" href="{YT}" target="_blank" rel="noopener">{t["yt_b"]}</a></div>' + (f'<div class="yt"><div><b>{t["g_box_t"]}</b><p>{t["g_box_p"]}</p></div><a class="btn" href="{P(L, "/groups/")}">{t["g_box_b"]}</a></div>' if GROUPS else '')

def head(h1, lead, date=""):
    return f'<div class="wrap head"><h1>{h1}</h1>{f"<p class=date>{date}</p>" if date else ""}<p>{lead}</p></div>'

def check_q(q, where):
    assert q["subject"] in SUBJ_EN and len(q["options"]) == 4 and 0 <= q["answer"] <= 3, (where, q["q"])
    assert "en" in q and q["en"]["q"] and len(q["en"]["options"]) == 4 and q["en"]["fact"], f"missing English for: {q['q']} ({where})"

def build():
    global VER, HAS_PYQ
    today = datetime.datetime.now(ZoneInfo("Asia/Kolkata")).date()
    days = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "*.json"))):
        x = json.load(open(f, encoding="utf8")); d = datetime.date.fromisoformat(x["date"])
        assert len(x["questions"]) == 10, f
        for q in x["questions"]: check_q(q, f)
        if d <= today: days.append((d, x["questions"]))
    days.sort(key=lambda t: t[0])
    seen = {}
    norm = lambda t: "".join(ch for ch in t if ch.isalnum())
    for d, qs in days:
        for q in qs:
            k = norm(q["q"]); assert k not in seen, f"duplicate question on {d} and {seen.get(k)}: {q['q']}"; seen[k] = d
    mocks = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "mock", "*.json"))):
        d = datetime.date.fromisoformat(os.path.basename(f)[:10]); x = json.load(open(f, encoding="utf8"))
        qs = [{"subject": SUBJ_OF[q["topic"]], "q": q["q"], "options": q["options"], "answer": q["answer"], "fact": q["fact"], "en": q.get("en")} for q in x["questions"]]
        for q in qs: check_q(q, f)
        if d <= today: mocks.append((d, x.get("week", ""), qs))
    pyqs = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "pyq", "*.json"))):
        x = json.load(open(f, encoding="utf8"))
        assert x.get("source", {}).get("url", "").startswith("https://"), f"PYQ needs an official source link: {f}"
        for q in x["questions"]: check_q(q, f)
        if x["questions"]: pyqs.append(x)
    HAS_PYQ = bool(pyqs)
    VER = days[-1][0].strftime("%Y%m%d")
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    for f in ("favicon.png", "apple-touch-icon.png", "og.png", "og-en.png", "icon-192.png", "icon-512.png", "logo-96.png"):
        if os.path.exists(os.path.join(ROOT, "img", f)): shutil.copy(os.path.join(ROOT, "img", f), OUT)
    urls = []
    last = days[-1][0]

    for L in ("hi", "en"):
        t = S[L]; SU = SUBJ[L]
        def U(path, d): urls.append((P(L, path), d))
        mockcard = ""
        if mocks:
            md, mw, mq = mocks[-1]
            mockcard = f'<div class="mockcard"><span class="clock num">15:00</span><div><b>{t["mockcard_t"]}</b><p>{t["mockcard_p"].format(n=len(mq))}</p></div><a class="btn" href="{P(L, f"/mock/{md}/")}">{t["mockcard_b"]}</a></div>'

        # daily quiz pages (+ home = latest)
        for k, (d, qs) in enumerate(days):
            prev = f'<a class="btn alt" href="{P(L, f"/quiz/{days[k - 1][0]}/")}">{t["prev_day"]}</a>' if k else ""
            subjects = ", ".join(dict.fromkeys(SU[q["subject"]] for q in qs))
            desc = t["d_day"].format(d=hdate(d, L), s=subjects)
            for home in ((False, True) if k == len(days) - 1 else (False,)):
                h1 = t["h1_home"] if home else t["h1_day"].format(d=hdate(d, L))
                body = f"""<div class="wrap head"><h1>{h1}</h1><p class="date">{hdate(d, L)} · {WD[L][d.weekday()]}</p><p>{t["lead_day"]}</p><p id="played" hidden></p></div>
<div class="wrap hall" data-quiz="{d}" data-daily="1"><div>{qcards(qs, L)}{slip(L, True, prev)}{mockcard if home else ""}{answer_key(qs, L)}{yt_box(L)}</div>{omr(L, d, qs)}</div>"""
                page(L, "/" if home else f"/quiz/{d}/", (t["t_home"] if home else t["t_day"]).format(d=hdate(d, L)), desc, body, cur="today" if home else "")
            U(f"/quiz/{d}/", d)

        # subject practice pages
        by = {s: [] for s in SUBJ_EN}
        for d, qs in reversed(days):
            for q in qs: by[q["subject"]].append(dict(q, date=str(d), d=d))
        for s, allq in by.items():
            if not allq: continue
            chunks = [allq[i:i + PER] for i in range(0, len(allq), PER)]
            for n, qs in enumerate(chunks, 1):
                path = f"/vishay/{s}/" + (f"{n}/" if n > 1 else "")
                pg = "".join((f'<span>{j}</span>' if j == n else f'<a href="{P(L, f"/vishay/{s}/" + ("" if j == 1 else f"{j}/"))}">{j}</a>') for j in range(1, len(chunks) + 1)) if len(chunks) > 1 else ""
                pg = f'<nav class="pages" aria-label="{t["pages"]}">{pg}</nav>' if pg else ""
                part = t["part"].format(n=n) if n > 1 else ""
                here = t["subj_here"].format(n=len(qs)) if len(chunks) > 1 else ""
                body = head(t["h1_subj"].format(s=SU[s], e=SUBJ_EN[s], p=part), t["lead_subj"].format(s=SU[s]), t["subj_count"].format(n=len(allq)) + here) + \
                    f'<div class="wrap hall solo" data-quiz="vishay-{s}-{n}-{len(qs)}"><div>{qcards(qs, L, show_tag=False)}{slip(L, False, f"<a class=\"btn alt\" href=\"{P(L, "/")}\">{t["today"]}</a>")}{pg}{answer_key(qs, L)}</div>{side(L, SU[s], len(qs))}</div>'
                page(L, path, t["t_subj"].format(s=SU[s], e=SUBJ_EN[s], p=part, n=len(allq)), t["d_subj"].format(s=SU[s], e=SUBJ_EN[s], p=part), body)
                U(path, last)
        subj_html = '<div class="subj">' + "".join(f'<a href="{P(L, f"/vishay/{s}/")}">{SU[s]}<span>{t["n_q"].format(n=len(q))}</span></a>' for s, q in by.items() if q) + "</div>"
        page(L, "/vishay/", t["t_subjs"], t["d_subjs"], head(t["h1_subjs"], t["lead_subjs"]) + f'<div class="wrap sect">{subj_html}</div>', cur="vishay")
        U("/vishay/", last)

        # weekly mock tests
        for n, (d, week, qs) in enumerate(mocks, 1):
            body = head(t["h1_mock"].format(n=n, q=len(qs)), t["lead_mock"].format(q=len(qs)), (E(week) + " · " if week else "") + hdate(d, L)) + \
                f"""<div class="wrap hall mock" data-quiz="mock-{d}" data-mode="mock" data-minutes="15"><div>{qcards(qs, L)}<button class="btn submit submit-end" type="button" data-submit>{t["submit"]}</button>
{slip(L, False, f'<a class="btn alt" href="{P(L, "/mock/")}">{t["all_mocks"]}</a>')}{answer_key(qs, L, "key_mock")}{yt_box(L)}</div>{omr(L, d, qs, mock=True)}</div>"""
            page(L, f"/mock/{d}/", t["t_mock"].format(n=n, q=len(qs)), t["d_mock"].format(q=len(qs)), body)
            U(f"/mock/{d}/", d)
        if mocks:
            items = "".join(f'<li><a href="{P(L, f"/mock/{d}/")}"><span>{t["mock_item"].format(n=n)} · {E(w) or hdate(d, L)}</span><span class="sc" data-mock-for="mock-{d}"></span></a></li>' for n, (d, w, _) in reversed(list(enumerate(mocks, 1))))
            page(L, "/mock/", t["t_mocks"], t["d_mocks"], head(t["h1_mocks"], t["lead_mocks"]) + f'<div class="wrap sect"><ul class="days">{items}</ul></div>', cur="mock")
            U("/mock/", mocks[-1][0])

        # previous-year questions (only from official papers, each set carries its source link)
        for x in pyqs:
            qs = x["questions"]; slug = x["slug"]
            body = head(t["h1_pyq"].format(x=E(x["exam"])), f'{t["pyq_lead"]} <a href="{E(x["source"]["url"])}" target="_blank" rel="noopener">{E(x["source"]["title"])}</a>', t["pyq_count"].format(n=len(qs))) + \
                f'<div class="wrap hall solo" data-quiz="pyq-{slug}"><div>{qcards(qs, L)}{slip(L, False, f"<a class=\"btn alt\" href=\"{P(L, "/pyq/")}\">{t["all_pyq"]}</a>")}{answer_key(qs, L)}</div>{side(L, "PYQ", len(qs))}</div>'
            page(L, f"/pyq/{slug}/", t["t_pyq"].format(x=x["exam"]), t["d_pyq"].format(x=x["exam"]), body)
            U(f"/pyq/{slug}/", last)
        if pyqs:
            items = "".join(f'<li><a href="{P(L, "/pyq/" + x["slug"] + "/")}"><span>{E(x["exam"])}</span><span class="sc">{len(x["questions"])}</span></a></li>' for x in pyqs)
            page(L, "/pyq/", t["t_pyqs"], t["d_pyqs"], head(t["h1_pyqs"], t["lead_pyqs"]) + f'<div class="wrap sect"><ul class="days">{items}</ul></div>', cur="pyq")
            U("/pyq/", last)

        # archive
        items = "".join(f'<li><a href="{P(L, f"/quiz/{d}/")}"><span>{hdate(d, L)} · {WD[L][d.weekday()]}</span><span class="sc" data-score-for="{d}"></span></a></li>' for d, _ in reversed(days))
        page(L, "/archive/", t["t_arch"], t["d_arch"], head(t["h1_arch"], t["lead_arch"]) + f'<div class="wrap sect"><ul class="days">{items}</ul><h2 style="margin-top:28px">{t["by_subj"]}</h2>{subj_html}</div>', cur="archive")
        U("/archive/", last)

        # study groups (only when at least one Telegram link is set)
        if GROUPS:
            cards = "".join(f'<div class="yt"><div><b>{E(g[L]["name"])}</b><p>{E(g[L]["desc"])}</p></div><a class="btn" href="{E(g["url"])}" target="_blank" rel="noopener" data-goatcounter-click="group-{g["slug"]}">{t["join"]}</a></div>' for g in GROUPS)
            page(L, "/groups/", t["t_groups"], t["d_groups"], head(t["h1_groups"], t["lead_groups"]) + f'<div class="wrap sect">{cards}<div class="prose" style="padding-left:0">{t["g_rules"]}</div></div>', cur="groups")
            U("/groups/", last)

        # about / privacy / 404
        page(L, "/about/", t["t_about"], t["d_about"], f'<div class="wrap prose"><div class="head" style="padding-left:0">{t["about_body"].format(yt=YT)}</div>', cur="about")
        page(L, "/privacy/", t["t_priv"], t["d_priv"], f'<div class="wrap prose"><div class="head" style="padding-left:0">{t["priv_body"]}</div>')
        U("/about/", last); U("/privacy/", last)
        U("/", last)
    page("hi", "/404.html", S["hi"]["t_404"], S["hi"]["h1_404"], head(S["hi"]["h1_404"], S["hi"]["p_404"]), alt=False)

    sm = "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    for L, nm, st in (("hi", "TenTalk – रोज़ 10 GK सवाल", "/?src=app"), ("en", "TenTalk – 10 GK questions a day", "/en/?src=app")):
        json.dump({"name": nm, "short_name": "TenTalk", "lang": L, "start_url": st, "scope": "/", "display": "standalone", "background_color": "#ffffff", "theme_color": "#f07a45",
                   "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]},
                  open(os.path.join(OUT, f"manifest{'' if L == 'hi' else '-en'}.webmanifest"), "w", encoding="utf8"), ensure_ascii=False)
    if ADS: open(os.path.join(OUT, "ads.txt"), "w").write(f"google.com, {ADS.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    open(os.path.join(OUT, "_redirects"), "w").write("/app/*  /  302\n/app  /  302\n/play  /  302\n")
    open(os.path.join(OUT, "_headers"), "w").write("/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n")
    print(f"built {len(days)} days (latest {days[-1][0]}), {len(mocks)} mock tests, {len(pyqs)} PYQ sets, 2 languages, {len(urls)} urls")

if __name__ == "__main__":
    build()
