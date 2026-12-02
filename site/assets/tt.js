// TenTalk quiz.
// practice mode (daily quiz, subject, PYQ): each answer is checked at once.
// mock mode: pick and change answers freely, timer runs, everything is checked on submit (SSC-style −0.5 shown too).
(function () {
  const sheet = document.querySelector("[data-quiz]");
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
  };
  const ev = (name) => { try { window.goatcounter && goatcounter.count && goatcounter.count({ path: name, event: true }); } catch (e) {} };
  const $ = (id) => document.getElementById(id);
  const EN = document.documentElement.lang === "en";
  const T = EN ? {
    played: (n) => "You have solved " + n + " quizzes so far.", right: "✓ Correct!", skipped: "— Skipped. Correct answer: ", wrong: "✗ Correct answer: ",
    m100: "Excellent! Every answer right. You're fully prepared.", m70: "Very good! Read the facts for the ones you missed once more.", m40: "A good start! Note down the facts you missed; it gets better every day.", m0: "No problem. Daily practice raises your score. Read the facts again.",
    mock: (t, total) => "Correct " + t.ok + " · Wrong " + t.bad + " · Skipped " + t.skip + ". SSC pattern (−0.5 per wrong answer): " + (t.ok - t.bad / 2) + "/" + total + ". ",
    share: (mock, daily, s) => (mock ? "I scored " + s + " in the TenTalk mock test 🎯" : daily ? "I got " + s + " in today's 10 GK questions 🎯" : "I got " + s + " in TenTalk GK practice 🎯") + "\nCan you beat me?\n",
    timeUp: "Time's up", submitted: "Submitted", correct: "correct", left: (n) => n + " questions left – submit anyway?",
    streak: (n) => n > 1 ? "🔥 " + n + "-day streak! Come back tomorrow at 7 am to keep it going." : "🔥 Day 1 of your streak. Come back tomorrow at 7 am for day 2!",
    streakTop: (n) => "🔥 " + n + "-day streak", install: "📲 Add TenTalk to your home screen",
  } : {
    played: (n) => "आप अब तक " + n + " क्विज़ हल कर चुके हैं।", right: "✓ सही जवाब!", skipped: "— छोड़ा गया। सही जवाब: ", wrong: "✗ सही जवाब: ",
    m100: "शानदार! सारे सवाल सही। आप पूरी तरह तैयार हैं।", m70: "बहुत बढ़िया! जो गलत हुए, उनके तथ्य एक बार फिर पढ़ लीजिए।", m40: "अच्छी शुरुआत! गलत सवालों के तथ्य नोट कर लीजिए, अगली बार और बेहतर होगा।", m0: "कोई बात नहीं, हर दिन की प्रैक्टिस से स्कोर बढ़ता है। तथ्य दोबारा पढ़िए।",
    mock: (t, total) => "सही " + t.ok + " · गलत " + t.bad + " · छोड़े " + t.skip + ". SSC पैटर्न (गलत पर −0.5) में अंक: " + (t.ok - t.bad / 2) + "/" + total + ". ",
    share: (mock, daily, s) => (mock ? "TenTalk मॉक टेस्ट में मेरे " : daily ? "आज के 10 GK सवालों में मेरे " : "TenTalk GK प्रैक्टिस में मेरे ") + s + " सही आए 🎯\nतुम कितने कर पाओगे?\n",
    timeUp: "समय समाप्त", submitted: "जमा हो गया", correct: "सही", left: (n) => n + " सवाल बाकी हैं – फिर भी जमा करें?",
    streak: (n) => n > 1 ? "🔥 लगातार " + n + " दिन! स्ट्रीक न टूटे, कल सुबह 7 बजे फिर आइए।" : "🔥 आपकी स्ट्रीक का पहला दिन! कल सुबह 7 बजे आकर दूसरा दिन जोड़िए।",
    streakTop: (n) => "🔥 लगातार " + n + " दिन", install: "📲 TenTalk को होम स्क्रीन पर जोड़ें",
  };

  // theme and text size (saved on this phone; applied early by a tiny script in <head>)
  const root = document.documentElement, themeBtn = $("theme-btn"), fsBtn = $("fs-btn");
  const isDark = () => root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  const paint = () => { if (themeBtn) themeBtn.textContent = isDark() ? "☀️" : "🌙"; if (fsBtn) fsBtn.textContent = root.dataset.fs === "l" ? "A−" : "A+"; };
  if (themeBtn) themeBtn.addEventListener("click", () => { root.dataset.theme = isDark() ? "light" : "dark"; try { localStorage.setItem("tt_theme", root.dataset.theme); } catch (e) {} ev("theme-" + root.dataset.theme); paint(); });
  if (fsBtn) fsBtn.addEventListener("click", () => { if (root.dataset.fs === "l") delete root.dataset.fs; else root.dataset.fs = "l"; try { root.dataset.fs ? localStorage.setItem("tt_fs", "l") : localStorage.removeItem("tt_fs"); } catch (e) {} ev("fs-" + (root.dataset.fs || "n")); paint(); });
  paint();

  // daily streak: local calendar days on which a daily quiz was finished
  const dayKey = (d) => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  function streak() {
    const days = new Set(store.get("tt_days", [])); let n = 0; const d = new Date();
    if (!days.has(dayKey(d))) d.setDate(d.getDate() - 1);
    while (days.has(dayKey(d))) { n++; d.setDate(d.getDate() - 1); }
    return n;
  }
  // "add to home screen" where the browser offers it
  let installEv = null;
  addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); installEv = e; document.querySelectorAll(".install").forEach((b) => (b.hidden = false)); });
  document.addEventListener("click", (e) => { const b = e.target.closest(".install"); if (!b || !installEv) return; installEv.prompt(); ev("install-prompt"); installEv = null; document.querySelectorAll(".install").forEach((x) => (x.hidden = true)); });

  // previous scores on archive / home lists
  const done = store.get("tt_done", {}), mdone = store.get("tt_mock_done", {});
  document.querySelectorAll("[data-score-for]").forEach((el) => { const s = done[el.dataset.scoreFor]; if (s != null) el.textContent = s + "/10"; });
  document.querySelectorAll("[data-mock-for]").forEach((el) => { const s = mdone[el.dataset.mockFor]; if (s) el.textContent = s; });
  const played = $("played");
  if (played) { const n = Object.keys(done).length, st0 = streak(); if (n) { played.textContent = (st0 ? T.streakTop(st0) + " · " : "") + T.played(n); played.hidden = false; } }
  if (!sheet) return;

  const mock = sheet.dataset.mode === "mock", daily = sheet.dataset.daily === "1";
  const key = (mock ? "tt_m_" : "tt_q_") + sheet.dataset.quiz;
  const qs = [...sheet.querySelectorAll(".q")], total = qs.length;
  const st = store.get(key, {}); if (mock) { st.p = st.p || {}; } // mock: {p:{i:pick}, t0, sub}
  const saved = mock ? st.p : st;
  const scoreEl = $("score"), barEl = $("bar"), slip = $("slip");
  let started = false, timer = null;

  function reveal(q, pick, restoring) {
    const i = qs.indexOf(q), a = +q.dataset.a, opts = [...q.querySelectorAll(".opt")], right = pick === a, skip = pick == null;
    q.classList.add("done");
    opts.forEach((o, j) => { o.setAttribute("aria-disabled", "true"); o.classList.toggle("pick", j === pick); if (j === a) o.classList.add("right"); if (j === pick && !right) o.classList.add("wrong"); });
    const v = q.querySelector(".verdict"); v.hidden = false; v.className = "verdict " + (right ? "ok" : "bad");
    const ans = "ABCD"[a] + ") " + opts[a].querySelector(".ot").textContent;
    v.textContent = right ? T.right : (skip ? T.skipped : T.wrong) + ans;
    q.querySelector(".fact").hidden = false;
    const row = document.querySelector('.grid li[data-i="' + i + '"]');
    if (row) {
      row.classList.add("ans"); row.classList.toggle("x", !right); row.classList.toggle("sk", skip);
      const bs = row.querySelectorAll(".b"); bs.forEach((b) => b.classList.remove("pick", "bad"));
      if (!skip && bs[pick]) { bs[pick].classList.add("pick"); if (!right) bs[pick].classList.add("bad"); } if (!right && bs[a]) bs[a].classList.add("cor");
      const mk = row.querySelector(".mk"); if (mk) { mk.textContent = right ? "✓" : skip ? "–" : "✗"; mk.style.color = right ? "var(--ok)" : "var(--bad)"; }
    }
    if (!mock) { saved[i] = pick; if (!restoring) store.set(key, saved); }
  }

  function tally() {
    let ok = 0, bad = 0;
    qs.forEach((q, i) => { if (saved[i] == null) return; if (+q.dataset.a === saved[i]) ok++; else bad++; });
    return { ok, bad, skip: total - ok - bad, ans: ok + bad };
  }

  function update(restoring) {
    const t = tally();
    if (scoreEl) scoreEl.textContent = mock && !st.sub ? t.ans + "/" + total : t.ok + "/" + total;
    if (barEl) barEl.style.width = (100 * t.ans / total) + "%";
    if (!slip || (mock ? !st.sub : t.ans < total)) return;
    slip.hidden = false;
    $("slip-score").textContent = t.ok + "/" + total;
    const pct = t.ok / total;
    let msg = pct === 1 ? T.m100 : pct >= 0.7 ? T.m70 : pct >= 0.4 ? T.m40 : T.m0;
    if (mock) msg = T.mock(t, total) + msg;
    $("slip-msg").textContent = msg;
    const url = location.origin + location.pathname;
    const tease = (EN ? "Question 1: " : "पहला सवाल: ") + qs[0].querySelector(".qt").textContent + "\n";
    const txt = T.share(mock, daily, t.ok + "/" + total) + tease + url + "?ref=wa";
    $("share-wa").href = "https://wa.me/?text=" + encodeURIComponent(txt);
    if (daily) {
      const d = store.get("tt_done", {}); if (d[sheet.dataset.quiz] == null) { d[sheet.dataset.quiz] = t.ok; store.set("tt_done", d); }
      const ds = store.get("tt_days", []), k = dayKey(new Date()); if (!ds.includes(k)) { ds.push(k); store.set("tt_days", ds.slice(-400)); }
      const se = $("streak"); if (se) { se.textContent = T.streak(streak()); se.hidden = false; }
      document.querySelectorAll(".install").forEach((b) => { b.textContent = T.install; if (installEv) b.hidden = false; });
    }
    if (mock) { const d = store.get("tt_mock_done", {}); if (!d[sheet.dataset.quiz]) { d[sheet.dataset.quiz] = t.ok + "/" + total; store.set("tt_mock_done", d); } }
    if (!restoring) { ev((mock ? "mock-done-" : "quiz-done-") + t.ok); setTimeout(() => slip.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "center" }), 250); }
  }

  // mock: timer and submit
  const mins = +sheet.dataset.minutes || 15, clock = $("clock"), submitBtns = document.querySelectorAll("[data-submit]");
  const fmt = (s) => String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0");
  function tick() {
    const left = Math.max(0, Math.round(mins * 60 - (Date.now() - st.t0) / 1000));
    if (clock) { clock.textContent = fmt(left); clock.classList.toggle("low", left <= 60); }
    if (left === 0) submit(false, true);
  }
  function startTimer() { if (!st.t0) { st.t0 = Date.now(); store.set(key, st); ev("mock-start"); } if (!timer) { tick(); timer = setInterval(tick, 1000); } }
  function submit(restoring, timeUp) {
    if (st.sub && !restoring) return;
    st.sub = true; if (!restoring) store.set(key, st);
    clearInterval(timer); timer = null;
    if (clock) clock.textContent = timeUp ? T.timeUp : T.submitted;
    document.querySelectorAll(".clockrow small").forEach((x) => (x.hidden = true));
    document.querySelectorAll(".omr .score small").forEach((x) => (x.textContent = T.correct));
    submitBtns.forEach((b) => (b.hidden = true));
    qs.forEach((q, i) => reveal(q, saved[i] == null ? null : saved[i], true));
    update(restoring);
  }
  submitBtns.forEach((b) => b.addEventListener("click", () => {
    const left = total - tally().ans;
    if (left && !b.dataset.sure) { b.dataset.sure = "1"; b.textContent = T.left(left); return; }
    submit(false);
  }));

  qs.forEach((q, i) => {
    q.querySelectorAll(".opt").forEach((o, j) => o.addEventListener("click", () => {
      if (q.classList.contains("done")) return;
      if (!started) { started = true; if (!mock) ev("quiz-start"); }
      if (mock) {
        startTimer();
        saved[i] = j; store.set(key, st);
        q.querySelectorAll(".opt").forEach((x, k) => x.classList.toggle("pick", k === j));
        const row = document.querySelector('.grid li[data-i="' + i + '"]');
        if (row) { row.classList.add("pk"); row.querySelectorAll(".b").forEach((b, k) => b.classList.toggle("pick", k === j)); }
        update();
        return;
      }
      reveal(q, j); update();
      const next = qs.slice(i + 1).find((x) => !x.classList.contains("done"));
      if (next && innerWidth <= 820) setTimeout(() => next.scrollIntoView({ behavior: "smooth", block: "start" }), 900);
    }));
  });

  if (mock) {
    Object.entries(saved).forEach(([i, p]) => { const q = qs[i]; if (!q) return; q.querySelectorAll(".opt").forEach((x, k) => x.classList.toggle("pick", k === p)); const row = document.querySelector('.grid li[data-i="' + i + '"]'); if (row) { row.classList.add("pk"); row.querySelectorAll(".b")[p].classList.add("pick"); } });
    if (st.sub) submit(true); else if (st.t0) startTimer(); else if (clock) clock.textContent = fmt(mins * 60);
    update(true);
  } else {
    Object.entries(saved).forEach(([i, p]) => qs[i] && reveal(qs[i], p, true));
    update(true);
  }

  const again = $("again");
  if (again) again.addEventListener("click", () => { store.set(key, {}); location.reload(); });
  const wa = $("share-wa");
  if (wa) wa.addEventListener("click", () => ev("share-wa"));
})();
