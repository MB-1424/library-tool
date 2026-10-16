/* ============================================================
   Library Cataloging Tool — Hi-Fi interactions (Huna Aseer)
   ============================================================ */
(function () {
  "use strict";

  var CAM = '<svg viewBox="0 0 24 24"><path d="M9 3L7.17 5H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2h-3.17L15 3H9zm3 15c-2.76 0-5-2.24-5-5s2.24-5 5-5 5 2.24 5 5-2.24 5-5 5zm0-8a3 3 0 100 6 3 3 0 000-6z"/></svg>';
  var CHECK = '<svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>';
  var COPY = '<svg viewBox="0 0 24 24"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>';

  var SLOTS = [
    { label: "صورة الغلاف",            hint: "الوجه الأمامي للكتاب" },
    { label: "الصفحة الداخلية الأولى", hint: "صفحة العنوان" },
    { label: "صفحة الملخّص",           hint: "ملخّص الرسالة" }
  ];

  var FIELDS = [
    { n: 1, key: "title",      label: "العنوان الكامل",      type: "area",
      value: "أثر استخدام التعلّم الإلكتروني في تنمية مهارات البحث العلمي لدى طلاب الدراسات العليا" },
    { n: 2, key: "author",     label: "اسم الطالب / المؤلف", type: "text",
      value: "نورة بنت عبدالله القحطاني" },
    { n: 3, key: "supervisor", label: "اسم المشرف",          type: "text",
      value: "د. خالد بن سعد العتيبي" },
    { n: 4, key: "year",       label: "السنة (هجري)",        type: "text", value: "١٤٤٥هـ" },
    { n: 5, key: "college",    label: "الكلية",              type: "text", value: "كلية التربية" },
    { n: 6, key: "dept",       label: "القسم",               type: "text", value: "قسم المناهج وطرق التدريس" },
    { n: 7, key: "abstract",   label: "الملخّص",             type: "area-tall",
      value: "تناولت هذه الدراسة أثر توظيف بيئات التعلّم الإلكتروني في تنمية مهارات البحث العلمي لدى طلاب الدراسات العليا، واعتمدت المنهج شبه التجريبي على عيّنة قوامها (٦٠) طالبًا. وأظهرت النتائج وجود فروق دالة إحصائيًا لصالح المجموعة التجريبية، وأوصت الدراسة بتعميم استخدام هذه البيئات في برامج الدراسات العليا." }
  ];

  var STATUS = [
    "جارٍ قراءة صورة الغلاف…",
    "تحليل الصفحة الداخلية الأولى…",
    "استخراج اسم المؤلف والمشرف…",
    "قراءة صفحة الملخّص…",
    "التحقق من البيانات الببليوغرافية…",
    "اللمسات الأخيرة…"
  ];

  var card = document.querySelector(".card");

  /* ---- theme toggle (persisted) ---- */
  (function () {
    var root = document.documentElement;
    var btn = document.querySelector("[data-theme-toggle]");
    if (!btn) return;
    function apply(t) {
      if (t === "dark") root.setAttribute("data-theme", "dark");
      else root.removeAttribute("data-theme");
      btn.setAttribute("aria-label", t === "dark" ? "تفعيل الوضع النهاري" : "تفعيل الوضع الليلي");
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

  /* ---- build slots ---- */
  var slotHost = card.querySelector("[data-slots]");
  SLOTS.forEach(function (s) {
    var el = document.createElement("div");
    el.className = "slot";
    el.innerHTML =
      '<div class="cam">' + CAM + '</div>' +
      '<div class="s-thumb"></div>' +
      '<div class="s-label">' + s.label + '</div>' +
      '<div class="s-hint">' + s.hint + '</div>' +
      '<div class="check">' + CHECK + '</div>';
    el.addEventListener("click", function () { el.classList.toggle("filled"); });
    slotHost.appendChild(el);
  });

  /* ---- build form ---- */
  var formHost = card.querySelector("[data-form]");
  var grid = document.createElement("div");
  grid.className = "form-grid";
  FIELDS.forEach(function (f) {
    var field = document.createElement("div");
    field.className = "field" + (f.type === "text" ? "" : " full");
    var lab = document.createElement("label");
    lab.innerHTML = '<span class="num">' + f.n + '</span>' + f.label;
    field.appendChild(lab);

    var wrap = document.createElement("div");
    wrap.className = "f-wrap";
    var input;
    if (f.type === "text") {
      input = document.createElement("input");
      input.type = "text"; input.value = f.value;
    } else {
      input = document.createElement("textarea");
      input.value = f.value;
      if (f.type === "area-tall") input.className = "tall";
      else input.rows = 2;
    }
    wrap.appendChild(input);

    var cp = document.createElement("button");
    cp.type = "button"; cp.className = "copy-btn"; cp.title = "نسخ";
    cp.innerHTML = COPY + '<span class="toast">تم النسخ ✓</span>';
    cp.addEventListener("click", function () {
      if (navigator.clipboard) navigator.clipboard.writeText(input.value).catch(function(){});
      cp.classList.add("copied");
      clearTimeout(cp._t);
      cp._t = setTimeout(function () { cp.classList.remove("copied"); }, 1300);
    });
    wrap.appendChild(cp);
    field.appendChild(wrap);
    grid.appendChild(field);
  });
  formHost.appendChild(grid);

  /* ---- step tab sync ---- */
  function syncTabs(state) {
    var t1 = card.querySelector('.step-tab[data-stp="1"]');
    var t2 = card.querySelector('.step-tab[data-stp="2"]');
    t1.classList.remove("active", "done");
    t2.classList.remove("active", "done");
    if (state === "upload" || state === "extracting" || state === "error") {
      t1.classList.add("active");
    } else {
      t1.classList.add("done");
      t2.classList.add("active");
    }
  }

  /* ---- status rotation ---- */
  var timer = null;
  function startStatus() {
    var el = card.querySelector("[data-status]");
    var i = 0; el.textContent = STATUS[0];
    stopStatus();
    timer = setInterval(function () {
      i = (i + 1) % STATUS.length;
      el.textContent = STATUS[i];
    }, 900);
  }
  function stopStatus() { if (timer) { clearInterval(timer); timer = null; } }

  /* ---- set state ---- */
  function setState(state) {
    card.setAttribute("data-state", state);
    syncTabs(state);
    if (state === "extracting") startStatus(); else stopStatus();
    if (state === "review" || state === "done") {
      card.querySelectorAll(".slot").forEach(function (s) { s.classList.add("filled"); });
    }
    try { window.scrollTo({ top: 0, behavior: "smooth" }); } catch (e) {}
  }

  /* ---- wire actions ---- */
  card.querySelector("[data-extract]").addEventListener("click", function () {
    setState("extracting");
    clearTimeout(card._ext);
    var allFilled = card.querySelectorAll(".slot.filled").length === 3;
    card._ext = setTimeout(function () {
      setState(allFilled ? "review" : "error");
    }, 3400);
  });
  var retryBtn = card.querySelector("[data-retry]");
  if (retryBtn) retryBtn.addEventListener("click", function () { setState("upload"); });
  var manualBtn = card.querySelector("[data-manual]");
  if (manualBtn) manualBtn.addEventListener("click", function () { setState("review"); });
  card.querySelector("[data-submit]").addEventListener("click", function () { setState("done"); });
  card.querySelector("[data-reset]").addEventListener("click", function () {
    card.querySelectorAll(".slot").forEach(function (s) { s.classList.remove("filled"); });
    setState("upload");
  });
  card.querySelectorAll(".step-tab").forEach(function (t) {
    t.addEventListener("click", function () {
      var stp = t.getAttribute("data-stp");
      if (stp === "1") setState("upload");
      else setState("review");
    });
  });
})();

/* ============================================================
   Navigation + Records / history view
   ============================================================ */
(function () {
  "use strict";
  var root = document.documentElement;
  function toAr(n) { return String(n).replace(/[0-9]/g, function (d) { return "٠١٢٣٤٥٦٧٨٩"[d]; }); }

  /* ---- view switching ---- */
  var navBtns = document.querySelectorAll("[data-view-btn]");
  function setView(v) {
    root.setAttribute("data-view", v);
    navBtns.forEach(function (b) { b.classList.toggle("active", b.getAttribute("data-view-btn") === v); });
    try { localStorage.setItem("libtool-view", v); } catch (e) {}
    try { window.scrollTo({ top: 0, behavior: "smooth" }); } catch (e) {}
  }
  navBtns.forEach(function (b) {
    b.addEventListener("click", function () { setView(b.getAttribute("data-view-btn")); });
    b.classList.toggle("active", b.getAttribute("data-view-btn") === (root.getAttribute("data-view") || "catalog"));
  });

  var records = document.querySelector("[data-records]");
  if (!records) return;
  var tableHost = records.querySelector("[data-table]");
  var summaryHost = records.querySelector("[data-summary]");
  var searchInput = records.querySelector("[data-search]");
  var emptyTitle = records.querySelector("[data-empty-title]");
  var emptySub = records.querySelector("[data-empty-sub]");
  var navCount = document.querySelector("[data-nav-count]");

  var LABEL = { extracted: "مُستخرَج", submitted: "مُرسَل", failed: "فشل" };
  var TITLE = { extracted: "استُخرج، لم يُرسل بعد", submitted: "أُرسل إلى مداد بنجاح", failed: "فشل الإرسال" };

  var DATA = [
    { id: 1, dm: "اليوم", ds: "١٠:٢٤ ص", today: true, created_at: "2026-07-21T10:24",
      title: "أثر استخدام التعلّم الإلكتروني في تنمية مهارات البحث العلمي لدى طلاب الدراسات العليا",
      author: "نورة بنت عبدالله القحطاني", midad: "MIDAD-2026-04417", status: "submitted", error: null },
    { id: 2, dm: "اليوم", ds: "٠٩:٥٨ ص", today: true, created_at: "2026-07-21T09:58",
      title: "واقع تطبيق معايير الجودة الشاملة في إدارة المكتبات الجامعية بمنطقة عسير",
      author: "سلطان بن محمد الشهري", midad: null, status: "extracted", error: null },
    { id: 3, dm: "اليوم", ds: "٠٩:٤١ ص", today: true, created_at: "2026-07-21T09:41",
      title: "تحليل مضمون الصحافة الرقمية السعودية خلال العقد الأخير",
      author: "ريم بنت فهد الغامدي", midad: null, status: "failed",
      error: "تعذّر قراءة صفحة العنوان — الصورة غير واضحة" },
    { id: 4, dm: "اليوم", ds: "٠٩:١٥ ص", today: true, created_at: "2026-07-21T09:15",
      title: "دور المكتبات الرقمية في دعم البحث العلمي بجامعة الملك خالد",
      author: "عبدالعزيز بن علي عسيري", midad: "MIDAD-2026-04416", status: "submitted", error: null },
    { id: 5, dm: "اليوم", ds: "٠٨:٥٠ ص", today: true, created_at: "2026-07-21T08:50",
      title: "استخدام الذكاء الاصطناعي في نظم استرجاع المعلومات بالمكتبات الأكاديمية",
      author: "فيصل بن حسن القرني", midad: null, status: "extracted", error: null },
    { id: 6, dm: "اليوم", ds: "٠٨:٣٢ ص", today: true, created_at: "2026-07-21T08:32",
      title: "الفهرسة الموضوعية للدوريات العلمية العربية: دراسة تحليلية",
      author: "منى بنت سعيد آل مفرح", midad: null, status: "extracted", error: null },
    { id: 7, dm: "أمس", ds: "٠٤:١٠ م", today: false, created_at: "2026-07-20T16:10",
      title: "تقييم الخدمات المرجعية الرقمية في المكتبات الأكاديمية بالمملكة",
      author: "هند بنت ناصر الأسمري", midad: "MIDAD-2026-04398", status: "submitted", error: null },
    { id: 8, dm: "أمس", ds: "١١:٢٧ ص", today: false, created_at: "2026-07-20T11:27",
      title: "الفهرسة الوصفية للمخطوطات العربية النادرة: دراسة تطبيقية",
      author: "عبدالله بن يحيى آل عائض", midad: "MIDAD-2026-04390", status: "submitted", error: null },
    { id: 9, dm: "١٩ يوليو", ds: "٢٠٢٦", today: false, created_at: "2026-07-19T13:05",
      title: "نظم إدارة المحتوى الرقمي وأثرها على استرجاع المعلومات في البيئات الأكاديمية",
      author: "خالد بن عمر الزهراني", midad: "MIDAD-2026-04375", status: "submitted", error: null }
  ];

  /* full field content per operation (as extracted / edited) */
  var CONTENT = {
    1: { sup: "د. خالد بن سعد العتيبي", year: "١٤٤٥هـ", college: "كلية التربية", dept: "قسم المناهج وطرق التدريس", abstract: "تناولت الدراسة أثر التعلّم الإلكتروني في تنمية مهارات البحث العلمي لدى طلاب الدراسات العليا، باستخدام المنهج شبه التجريبي على عيّنة من (٦٠) طالبًا، وأظهرت فروقًا دالة إحصائيًا لصالح المجموعة التجريبية." },
    2: { sup: "د. عبدالرحمن بن سعيد آل فايع", year: "١٤٤٦هـ", college: "كلية إدارة الأعمال", dept: "قسم إدارة المعلومات", abstract: "قاست الدراسة مدى تطبيق معايير الجودة الشاملة في إدارة المكتبات الجامعية بمنطقة عسير، وخلصت إلى تفاوت مستوى التطبيق بين المكتبات محل الدراسة." },
    3: { sup: "د. منال بنت عبدالله الحارثي", year: "١٤٤٦هـ", college: "كلية الإعلام والاتصال", dept: "قسم الصحافة الرقمية", abstract: "حلّلت الدراسة مضمون الصحافة الرقمية السعودية خلال العقد الأخير، ورصدت تحوّلات الشكل والمضمون في المنصّات الإخبارية." },
    4: { sup: "د. سعد بن مفرح القحطاني", year: "١٤٤٥هـ", college: "كلية علوم الحاسب", dept: "قسم نظم المعلومات", abstract: "بحثت الدراسة دور المكتبات الرقمية في دعم البحث العلمي بجامعة الملك خالد، وأوصت بتوسيع مصادر الوصول المفتوح." },
    5: { sup: "د. أمل بنت حسن عسيري", year: "١٤٤٦هـ", college: "كلية علوم الحاسب", dept: "قسم الذكاء الاصطناعي", abstract: "تناولت الدراسة توظيف الذكاء الاصطناعي في نظم استرجاع المعلومات بالمكتبات الأكاديمية، وقدّمت نموذجًا مقترحًا لتحسين دقّة الاسترجاع." },
    6: { sup: "د. فهد بن علي الشهراني", year: "١٤٤٥هـ", college: "كلية الآداب", dept: "قسم المكتبات والمعلومات", abstract: "قدّمت الدراسة تحليلًا للفهرسة الموضوعية للدوريات العلمية العربية، واقترحت إطارًا موحّدًا لرؤوس الموضوعات." },
    7: { sup: "د. نوال بنت سعد الأسمري", year: "١٤٤٤هـ", college: "كلية الآداب", dept: "قسم المكتبات والمعلومات", abstract: "قيّمت الدراسة الخدمات المرجعية الرقمية في المكتبات الأكاديمية بالمملكة، وبيّنت أثرها في رضا المستفيدين." },
    8: { sup: "د. يحيى بن محمد آل عائض", year: "١٤٤٤هـ", college: "كلية الآداب", dept: "قسم المخطوطات", abstract: "عالجت الدراسة الفهرسة الوصفية للمخطوطات العربية النادرة عبر دراسة تطبيقية على مجموعة مختارة من المخطوطات." },
    9: { sup: "د. عمر بن صالح الزهراني", year: "١٤٤٣هـ", college: "كلية علوم الحاسب", dept: "قسم نظم المعلومات", abstract: "درست العلاقة بين نظم إدارة المحتوى الرقمي وكفاءة استرجاع المعلومات في البيئات الأكاديمية." }
  };
  var COPY_SVG = '<svg viewBox="0 0 24 24"><path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/></svg>';
  var CHEV_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>';
  var contentMap = {};

  var filter = "all", query = "";
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function matches(r) {
    if (filter === "today" && !r.today) return false;
    if (filter !== "all" && filter !== "today" && r.status !== filter) return false;
    if (query) { var q = query.trim(); if (r.title.indexOf(q) === -1 && r.author.indexOf(q) === -1) return false; }
    return true;
  }
  function stat(label, n, cls) { return '<span class="stat ' + cls + '">' + label + ' <b>' + toAr(n) + '</b></span>'; }

  function render() {
    var count = function (f) { return DATA.filter(f).length; };
    summaryHost.innerHTML =
      stat("اليوم", count(function (r) { return r.today; }), "") +
      stat("بانتظار الإرسال", count(function (r) { return r.status === "extracted"; }), "stat--gold") +
      stat("فشل", count(function (r) { return r.status === "failed"; }), "stat--red") +
      stat("مُرسَل", count(function (r) { return r.status === "submitted"; }), "stat--green");
    if (navCount) navCount.textContent = toAr(DATA.length);

    var rows = DATA.filter(matches);
    if (!rows.length) {
      records.classList.add("is-empty");
      if (!DATA.length) {
        records.classList.remove("is-empty-filter");
        emptyTitle.textContent = "لا توجد عناصر مُفهرَسة بعد";
        emptySub.textContent = "ابدأ بفهرسة أول مرجع من صفحة «فهرسة جديدة»، وستظهر جميع العناصر هنا.";
      } else {
        records.classList.add("is-empty-filter");
        emptyTitle.textContent = "لا توجد عناصر مطابقة";
        emptySub.textContent = "جرّب تعديل كلمة البحث أو اختيار مرشّح آخر.";
      }
      tableHost.innerHTML = "";
      return;
    }
    records.classList.remove("is-empty");

    var html = '<table class="rec-table"><thead><tr>' +
      '<th class="c-date">التاريخ</th><th class="c-title">العنوان</th>' +
      '<th class="c-author">المؤلف</th><th class="c-mid">رقم مداد</th>' +
      '<th class="c-status">الحالة</th><th class="c-act"></th></tr></thead><tbody>';
    rows.forEach(function (r) {
      var mid = r.midad
        ? '<span class="mid">' + esc(r.midad) + '</span>'
        : '<span class="mid mid--none" title="لم يُرسل بعد">—</span>';
      var err = (r.status === "failed" && r.error)
        ? '<span class="err-line" title="' + esc(r.error) + '">' + esc(r.error) + '</span>' : '';
      var act = (r.status === "failed")
        ? '<button class="retry-btn" data-retry-id="' + r.id + '" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-2.64-6.36"/><path d="M21 3v5h-5"/></svg>إعادة المحاولة</button>' : '';
      html += '<tr data-id="' + r.id + '" class="' + (r.status === "failed" ? "is-failed" : "") + '">' +
        '<td class="c-date"><span class="date-main">' + esc(r.dm) + '</span><span class="date-sub">' + esc(r.ds) + '</span></td>' +
        '<td class="c-title"><span class="ttl" title="' + esc(r.title) + '">' + esc(r.title) + '</span>' + err + '</td>' +
        '<td class="c-author">' + esc(r.author) + '</td>' +
        '<td class="c-mid">' + mid + '</td>' +
        '<td class="c-status"><span class="badge badge--' + r.status + '" title="' + TITLE[r.status] + '">' + LABEL[r.status] + '</span></td>' +
        '<td class="c-act">' + act + '</td></tr>';
    });
    tableHost.innerHTML = html + '</tbody></table>';
  }

  records.querySelectorAll("[data-filter]").forEach(function (b) {
    b.addEventListener("click", function () {
      filter = b.getAttribute("data-filter");
      records.querySelectorAll("[data-filter]").forEach(function (x) { x.classList.toggle("active", x === b); });
      render();
    });
  });
  searchInput.addEventListener("input", function () { query = searchInput.value; render(); });

  function get(id) { return DATA.filter(function (r) { return r.id === id; })[0]; }

  tableHost.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-retry-id]");
    if (btn) {
      e.stopPropagation();
      var rec = get(+btn.getAttribute("data-retry-id"));
      if (rec) { rec.status = "extracted"; rec.error = null; render(); }
      return;
    }
    var tr = e.target.closest("tbody tr[data-id]");
    if (tr) openDetail(+tr.getAttribute("data-id"));
  });

  /* ---- record detail modal ---- */
  var modal = document.querySelector("[data-modal]");
  var rmStatus = modal.querySelector("[data-rm-status]");
  var rmBody = modal.querySelector("[data-rm-body]");
  var rmFoot = modal.querySelector("[data-rm-foot]");
  var openId = null;
  function rowKV(k, v, raw) { return '<div class="rm-row"><span class="k">' + k + '</span>' + (raw ? v : '<span class="v">' + v + '</span>') + '</div>'; }
  function closeModal() { modal.hidden = true; openId = null; document.body.style.overflow = ""; }
  function openDetail(id) {
    var r = get(id); if (!r) return;
    openId = id;
    rmStatus.className = "rm-status badge badge--" + r.status;
    rmStatus.textContent = LABEL[r.status]; rmStatus.title = TITLE[r.status];
    var b = "";
    b += rowKV("العنوان", esc(r.title));
    b += rowKV("التاريخ", esc(r.dm + (r.ds ? " · " + r.ds : "")));
    b += rowKV("رقم مداد", r.midad ? '<span class="v mid">' + esc(r.midad) + '</span>' : '<span class="v v--muted">لم يُرسل بعد</span>', true);
    if (r.status === "failed" && r.error) b += rowKV("سبب الفشل", '<span class="v err">' + esc(r.error) + '</span>', true);
    var c = CONTENT[id] || {};
    var fields = [
      ["title", "العنوان الكامل", r.title],
      ["author", "اسم المؤلف", r.author],
      ["supervisor", "اسم المشرف", c.sup || "—"],
      ["year", "السنة", c.year || "—"],
      ["college", "الكلية", c.college || "—"],
      ["dept", "القسم", c.dept || "—"],
      ["abstract", "الملخّص", c.abstract || "—"]
    ];
    contentMap = {};
    var cont = "";
    fields.forEach(function (fd) {
      contentMap[fd[0]] = fd[2];
      cont += '<div class="rm-field"><span class="k">' + fd[1] + '</span><span class="v">' + esc(fd[2]) + '</span><button class="rm-copy" data-fkey="' + fd[0] + '" title="نسخ" type="button">' + COPY_SVG + '</button></div>';
    });
    b += '<button class="rm-more" data-rm-more type="button">' + CHEV_SVG + ' عرض المحتوى الكامل للحقول (٧)</button>';
    b += '<div class="rm-content" data-rm-content hidden>' + cont + '</div>';
    rmBody.innerHTML = b;
    var f = "";
    if (r.status === "failed") f += '<button class="btn btn--primary btn--sm" data-rm-retry type="button"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-2.64-6.36"/><path d="M21 3v5h-5"/></svg>إعادة المحاولة</button>';
    if (r.status === "extracted") f += '<button class="btn btn--primary btn--sm" data-rm-submit type="button"><svg viewBox="0 0 24 24"><path d="M2 21l21-9L2 3v7l15 2-15 2v7z"/></svg>إرسال إلى Midad</button>';
    if (r.status === "submitted" && r.midad) f += '<button class="btn btn--ghost btn--sm" data-rm-copy type="button">نسخ رقم مداد</button>';
    f += '<span class="rec-spacer"></span><button class="btn btn--ghost btn--sm" data-modal-close type="button">إغلاق</button>';
    rmFoot.innerHTML = f;
    modal.hidden = false; document.body.style.overflow = "hidden";
  }
  modal.addEventListener("click", function (e) {
    if (e.target.closest("[data-modal-close]") || e.target.classList.contains("rec-modal__overlay")) { closeModal(); return; }
    var more = e.target.closest("[data-rm-more]");
    if (more) { var cont = modal.querySelector("[data-rm-content]"); cont.hidden = !cont.hidden; more.classList.toggle("open", !cont.hidden); return; }
    var fcp = e.target.closest("[data-fkey]");
    if (fcp) {
      var val = contentMap[fcp.getAttribute("data-fkey")];
      if (val && navigator.clipboard) navigator.clipboard.writeText(val).catch(function () {});
      fcp.classList.add("copied"); setTimeout(function () { fcp.classList.remove("copied"); }, 1200);
      return;
    }
    var r = get(openId); if (!r) return;
    if (e.target.closest("[data-rm-retry]")) { r.status = "extracted"; r.error = null; render(); openDetail(openId); }
    else if (e.target.closest("[data-rm-submit]")) { r.status = "submitted"; r.midad = "MIDAD-2026-0" + (4420 + r.id); render(); openDetail(openId); }
    else if (e.target.closest("[data-rm-copy]")) {
      var cb = e.target.closest("[data-rm-copy]");
      if (r.midad && navigator.clipboard) navigator.clipboard.writeText(r.midad).catch(function () {});
      cb.textContent = "تم النسخ ✓"; setTimeout(function () { cb.textContent = "نسخ رقم مداد"; }, 1300);
    }
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !modal.hidden) closeModal(); });

  function csvCell(v) { v = String(v == null ? "" : v); if (/[",\n\r]/.test(v)) v = '"' + v.replace(/"/g, '""') + '"'; return v; }
  records.querySelector("[data-export]").addEventListener("click", function () {
    var head = ["created_at", "title", "author", "midad_record_id", "status", "error"];
    var lines = [head.join(",")];
    DATA.forEach(function (r) { lines.push([r.created_at, r.title, r.author, r.midad || "", r.status, r.error || ""].map(csvCell).join(",")); });
    var blob = new Blob(["\uFEFF" + lines.join("\r\n")], { type: "text/csv;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url; a.download = "library-records.csv";
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  });

  var goCat = records.querySelector("[data-goto-catalog]");
  if (goCat) goCat.addEventListener("click", function () { setView("catalog"); });

  var dupBtn = document.querySelector("[data-view-dup]");
  if (dupBtn) dupBtn.addEventListener("click", function () {
    setView("records");
    filter = "all"; query = "القحطاني"; searchInput.value = query;
    records.querySelectorAll("[data-filter]").forEach(function (x) { x.classList.toggle("active", x.getAttribute("data-filter") === "all"); });
    render();
  });

  render();
})();
