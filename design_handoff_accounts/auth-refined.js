/* ============================================================
   Library Cataloging Tool — Accounts layer (Huna Aseer)
   First-run creation · Login · Settings
   Design/UX demo only — no real storage or hashing here.
   ============================================================ */
(function () {
  "use strict";

  var root = document.documentElement;
  var gate = document.querySelector("[data-auth-gate]");
  if (!gate) return;

  var KEY = "libtool-account-demo";

  /* ---- device-level theme toggle on the gate ---- */
  (function () {
    var btn = document.querySelector("[data-theme-toggle-auth]");
    if (!btn) return;
    function apply(t) {
      if (t === "dark") root.setAttribute("data-theme", "dark");
      else root.removeAttribute("data-theme");
    }
    var saved = "light";
    try { saved = localStorage.getItem("libtool-theme") || "light"; } catch (e) {}
    apply(saved);
    btn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      apply(next);
      try { localStorage.setItem("libtool-theme", next); } catch (e) {}
    });
  })();

  /* ---- account "store" (demo) ---- */
  function loadAccount() {
    try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; }
  }
  function saveAccount(a) { try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {} }

  var account = loadAccount();

  /* ---- topbar chip ---- */
  var chip = document.querySelector("[data-user-chip]");
  var chipName = chip ? chip.querySelector("[data-chip-name]") : null;
  var chipUser = chip ? chip.querySelector("[data-chip-user]") : null;
  var chipAv = chip ? chip.querySelector("[data-chip-av]") : null;

  function paintChip() {
    if (!chip) return;
    if (account) {
      chipName.textContent = account.name;
      chipUser.textContent = account.username;
      chipAv.textContent = (account.name || "?").trim().charAt(0);
    } else {
      chipName.textContent = "مستخدم غير مسجّل";
      chipUser.textContent = "—";
      chipAv.textContent = "؟";
    }
  }

  /* ---- gate mode ---- */
  function setMode(m) { gate.setAttribute("data-mode", m); }

  function openGate() {
    setMode(account ? "login" : "create");
    gate.hidden = false;
    document.body.style.overflow = "hidden";
    clearAll();
  }
  function enterApp() {
    gate.hidden = true;
    document.body.style.overflow = "";
    paintChip();
  }

  /* ---- password reveal toggles ---- */
  document.querySelectorAll("[data-pw-reveal]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = btn.parentNode.querySelector("input");
      var showing = input.type === "text";
      input.type = showing ? "password" : "text";
      btn.classList.toggle("on", !showing);
      btn.setAttribute("aria-label", showing ? "إظهار كلمة المرور" : "إخفاء كلمة المرور");
    });
  });

  /* ---- validation helpers ---- */
  function field(input) { return input.closest(".auth-field"); }
  function setErr(input, msg) {
    var f = field(input); if (!f) return;
    f.classList.add("invalid");
    var m = f.querySelector(".af-msg");
    if (m) { m.classList.add("err"); if (msg) m.dataset._orig = m.dataset._orig || m.textContent, m.textContent = msg; }
  }
  function clearErr(input) {
    var f = field(input); if (!f) return;
    f.classList.remove("invalid");
    var m = f.querySelector(".af-msg");
    if (m && m.classList.contains("err")) {
      m.classList.remove("err");
      if (m.dataset._orig != null) m.textContent = m.dataset._orig;
    }
  }
  function clearAll() {
    gate.querySelectorAll(".auth-field").forEach(function (f) { f.classList.remove("invalid"); });
    gate.querySelectorAll(".af-msg.err").forEach(function (m) {
      m.classList.remove("err"); if (m.dataset._orig != null) m.textContent = m.dataset._orig;
    });
    var al = gate.querySelector("[data-login-alert]"); if (al) al.classList.remove("show");
  }

  /* ============================================================
     CREATE ACCOUNT (first run)
     ============================================================ */
  var cName = gate.querySelector("[data-c-name]");
  var cUser = gate.querySelector("[data-c-user]");
  var cPass = gate.querySelector("[data-c-pass]");
  var cPass2 = gate.querySelector("[data-c-pass2]");

  [cName, cUser, cPass, cPass2].forEach(function (i) {
    if (i) i.addEventListener("input", function () { clearErr(i); });
  });

  gate.querySelector("[data-c-submit]").addEventListener("click", function () {
    var ok = true;
    if (!cName.value.trim()) { setErr(cName, "أدخل الاسم الظاهر."); ok = false; }
    if (!cUser.value.trim()) { setErr(cUser, "اختر اسم مستخدم."); ok = false; }
    else if (!/^[a-zA-Z0-9._-]{3,}$/.test(cUser.value.trim())) {
      setErr(cUser, "٣ أحرف فأكثر — إنجليزية وأرقام و . _ - فقط."); ok = false;
    }
    if (cPass.value.length < 6) { setErr(cPass, "كلمة المرور ٦ أحرف على الأقل."); ok = false; }
    if (cPass2.value !== cPass.value || !cPass2.value) { setErr(cPass2, "كلمتا المرور غير متطابقتين."); ok = false; }
    if (!ok) return;

    account = { name: cName.value.trim(), username: cUser.value.trim() };
    saveAccount(account);
    /* first run: straight into the app, no separate login step */
    enterApp();
  });

  /* ============================================================
     LOGIN (subsequent launches)
     ============================================================ */
  var lUser = gate.querySelector("[data-l-user]");
  var lPass = gate.querySelector("[data-l-pass]");
  var lAlert = gate.querySelector("[data-login-alert]");

  [lUser, lPass].forEach(function (i) {
    if (i) i.addEventListener("input", function () {
      clearErr(i); if (lAlert) lAlert.classList.remove("show");
    });
  });

  gate.querySelector("[data-l-submit]").addEventListener("click", function () {
    var ok = true;
    if (!lUser.value.trim()) { setErr(lUser); ok = false; }
    if (!lPass.value) { setErr(lPass); ok = false; }
    if (!ok) { showLoginError(); return; }

    /* DEMO auth: username must match the created account; any non-empty
       password "succeeds" EXCEPT the sentinel "wrong" which demos the
       error state. Real credential check happens server/local-side. */
    var match = account && lUser.value.trim() === account.username && lPass.value !== "wrong";
    if (!match) { showLoginError(); return; }
    clearAll();
    enterApp();
  });

  function showLoginError() {
    if (lAlert) lAlert.classList.add("show");
    field(lUser).classList.add("invalid");
    field(lPass).classList.add("invalid");
    lPass.value = "";
  }

  /* ============================================================
     SETTINGS modal
     ============================================================ */
  var setModal = document.querySelector("[data-set-modal]");
  var sName = setModal.querySelector("[data-s-name]");
  var sUser = setModal.querySelector("[data-s-user]");
  var sNameOk = setModal.querySelector("[data-s-name-ok]");
  var pwForm = setModal.querySelector("[data-s-pw-form]");
  var pwToggle = setModal.querySelector("[data-s-pw-toggle]");
  var pCur = setModal.querySelector("[data-s-pcur]");
  var pNew = setModal.querySelector("[data-s-pnew]");
  var pNew2 = setModal.querySelector("[data-s-pnew2]");
  var pwOk = setModal.querySelector("[data-s-pw-ok]");

  function openSettings() {
    if (!account) return;
    sName.value = account.name;
    sUser.textContent = account.username;
    sNameOk.classList.remove("show");
    resetPwForm();
    setModal.hidden = false;
    document.body.style.overflow = "hidden";
  }
  function closeSettings() { setModal.hidden = true; document.body.style.overflow = ""; }
  function resetPwForm() {
    pwForm.hidden = true; pwToggle.style.display = "";
    [pCur, pNew, pNew2].forEach(function (i) { i.value = ""; clearErr(i); });
    pwOk.classList.remove("show");
  }

  if (chip) chip.addEventListener("click", openSettings);

  setModal.querySelector("[data-s-name-save]").addEventListener("click", function () {
    var v = sName.value.trim();
    if (!v) { setErr(sName, "لا يمكن ترك الاسم فارغًا."); return; }
    clearErr(sName);
    account.name = v; saveAccount(account); paintChip();
    sNameOk.classList.add("show");
    setTimeout(function () { sNameOk.classList.remove("show"); }, 2200);
  });
  sName.addEventListener("input", function () { clearErr(sName); });

  pwToggle.addEventListener("click", function () {
    pwForm.hidden = false; pwToggle.style.display = "none"; pCur.focus();
  });
  [pCur, pNew, pNew2].forEach(function (i) { i.addEventListener("input", function () { clearErr(i); }); });

  setModal.querySelector("[data-s-pw-cancel]").addEventListener("click", resetPwForm);
  setModal.querySelector("[data-s-pw-save]").addEventListener("click", function () {
    var ok = true;
    if (!pCur.value) { setErr(pCur, "أدخل كلمة المرور الحالية."); ok = false; }
    if (pNew.value.length < 6) { setErr(pNew, "كلمة المرور الجديدة ٦ أحرف على الأقل."); ok = false; }
    if (pNew2.value !== pNew.value || !pNew2.value) { setErr(pNew2, "التأكيد غير مطابق."); ok = false; }
    if (ok && pCur.value === pNew.value) { setErr(pNew, "اختر كلمة مرور مختلفة عن الحالية."); ok = false; }
    if (!ok) return;
    /* real update happens local-side; here we just confirm */
    pwForm.hidden = true; pwToggle.style.display = "";
    [pCur, pNew, pNew2].forEach(function (i) { i.value = ""; });
    pwOk.classList.add("show");
    setTimeout(function () { pwOk.classList.remove("show"); }, 2600);
  });

  setModal.addEventListener("click", function (e) {
    if (e.target.closest("[data-set-close]") || e.target.classList.contains("rec-modal__overlay")) closeSettings();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !setModal.hidden) closeSettings();
  });

  /* ---- sign out (from settings) → back to login gate ---- */
  var signOut = setModal.querySelector("[data-sign-out]");
  if (signOut) signOut.addEventListener("click", function () { closeSettings(); openGate(); });

  /* ============================================================
     Demo state switcher (review aid)
     ============================================================ */
  var demo = document.querySelector("[data-demo]");
  if (demo) {
    function mark(id) { demo.querySelectorAll("button").forEach(function (b) { b.classList.toggle("active", b.getAttribute("data-demo-go") === id); }); }
    demo.addEventListener("click", function (e) {
      var b = e.target.closest("[data-demo-go]"); if (!b) return;
      var go = b.getAttribute("data-demo-go");
      mark(go);
      if (go === "create") { account = null; closeSettings(); openGate(); }
      else if (go === "login") { if (!account) account = { name: "أمل القحطاني", username: "amal.q" }; closeSettings(); openGate(); }
      else if (go === "login-err") {
        if (!account) account = { name: "أمل القحطاني", username: "amal.q" };
        closeSettings(); openGate();
        lUser.value = account.username; lPass.value = "wrong"; showLoginError();
      }
      else if (go === "app") {
        if (!account) account = { name: "أمل القحطاني", username: "amal.q" };
        saveAccount(account); enterApp();
      }
      else if (go === "settings") {
        if (!account) account = { name: "أمل القحطاني", username: "amal.q" };
        saveAccount(account); enterApp(); openSettings();
      }
    });
  }

  /* ---- boot ---- */
  paintChip();
  openGate();
})();
