(function () {
  "use strict";

  const PREFS_KEY = "kaoyan408_prefs_v1";
  const STATE_KEY = "kaoyan408_state_v1";
  const EXAM_DATE = "2026-12-19";

  const DEFAULT_PREFS = {
    theme: "light",
    fontSize: "16px",
    maxWidth: "880px",
    sidebarCollapsed: false
  };

  const DEFAULT_STATE = {
    mastered: {},
    mistakeDone: {},
    bookmarks: [],
    lastVisited: null
  };

  function safeParse(raw, fallback) {
    try {
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  }

  let prefs = Object.assign({}, DEFAULT_PREFS, safeParse(localStorage.getItem(PREFS_KEY), {}));
  let state = Object.assign({}, DEFAULT_STATE, safeParse(localStorage.getItem(STATE_KEY), {}));
  if (!state.mastered || typeof state.mastered !== "object") state.mastered = {};
  if (!state.mistakeDone || typeof state.mistakeDone !== "object") state.mistakeDone = {};
  if (!Array.isArray(state.bookmarks)) state.bookmarks = [];

  function savePrefs() {
    try { localStorage.setItem(PREFS_KEY, JSON.stringify(prefs)); } catch {}
  }
  function saveState() {
    try { localStorage.setItem(STATE_KEY, JSON.stringify(state)); } catch {}
  }

  function applyPrefs() {
    document.documentElement.setAttribute("data-theme", prefs.theme);
    document.documentElement.style.setProperty("--reader-font-size", prefs.fontSize);
    document.documentElement.style.setProperty("--reader-max-width", prefs.maxWidth);
    document.body.classList.toggle("sidebar-collapsed", !!prefs.sidebarCollapsed);

    document.querySelectorAll("[data-set-theme]").forEach(btn => {
      btn.classList.toggle("active", btn.dataset.setTheme === prefs.theme);
    });
    document.querySelectorAll("[data-set-font]").forEach(btn => {
      btn.classList.toggle("active", btn.dataset.setFont === prefs.fontSize);
    });
    document.querySelectorAll("[data-set-width]").forEach(btn => {
      btn.classList.toggle("active", btn.dataset.setWidth === prefs.maxWidth);
    });
  }

  /* ==================== Dynamic Countdown ==================== */
  function updateCountdown() {
    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const [y, m, d] = EXAM_DATE.split("-").map(Number);
    const exam = new Date(y, m - 1, d);
    const diffDays = Math.ceil((exam - today) / 86400000);
    const text = diffDays > 0 ? `距初试 ${diffDays} 天` : diffDays === 0 ? "今日初试 · 必胜" : "初试已过";
    document.querySelectorAll(".js-countdown").forEach(el => {
      el.textContent = text;
    });
    document.querySelectorAll(".js-countdown-num").forEach(el => {
      el.textContent = diffDays >= 0 ? String(diffDays) : "0";
    });
    const phaseEl = document.getElementById("sprint-phase-text");
    if (phaseEl) {
      if (diffDays > 8) {
        phaseEl.textContent = "第 1 轮 · 系统通读扫盲期（精读 L01~L15 高危警报 + 个人踩坑）";
      } else if (diffDays > 2) {
        phaseEl.textContent = "第 2 轮 · 防爆专攻期（通吃 01 零考红宝书 + 02 官方口径避坑录）";
      } else {
        phaseEl.textContent = "第 3 轮 · 考前 48h 封箱保温期（只扫 03 速查口袋书 + 24 张架构图）";
      }
    }
  }

  /* ==================== Mastery & Bookmarks ==================== */
  function getDocsList() {
    return Array.isArray(window.__DOCS__) ? window.__DOCS__ : [];
  }

  function refreshMasteryUI() {
    const docs = getDocsList();
    const total = docs.length || 29;
    const doneCount = docs.filter(doc => state.mastered[doc.slug]).length;
    const pct = Math.round((doneCount / total) * 100);

    document.querySelectorAll(".js-mastery-count").forEach(el => {
      el.textContent = `${doneCount} / ${total}`;
    });
    document.querySelectorAll(".mastery-bar-fill").forEach(el => {
      el.style.width = `${pct}%`;
    });

    document.querySelectorAll(".nav-item[data-slug]").forEach(item => {
      item.classList.toggle("mastered", !!state.mastered[item.dataset.slug]);
    });
    document.querySelectorAll(".doc-tile[data-slug]").forEach(tile => {
      const done = !!state.mastered[tile.dataset.slug];
      tile.classList.toggle("mastered", done);
      const cb = tile.querySelector("input[type='checkbox']");
      if (cb) cb.checked = done;
    });

    const pageSlug = document.body.dataset.slug;
    const toggleBtn = document.getElementById("btn-toggle-mastery");
    if (toggleBtn && pageSlug) {
      const done = !!state.mastered[pageSlug];
      toggleBtn.classList.toggle("mastered-active", done);
      toggleBtn.textContent = done ? "✓ 本讲已掌握" : "○ 标记已掌握";
    }
  }

  function toggleMastery(slug) {
    if (!slug) return;
    if (state.mastered[slug]) delete state.mastered[slug];
    else state.mastered[slug] = true;
    saveState();
    refreshMasteryUI();
  }

  function refreshBookmarksUI() {
    const bmMap = new Set(state.bookmarks.map(b => b.url));
    document.querySelectorAll(".bm-btn[data-bm-url]").forEach(btn => {
      const starred = bmMap.has(btn.dataset.bmUrl);
      btn.classList.toggle("active", starred);
      btn.textContent = starred ? "★ 已收藏" : "☆ 收藏";
      const tools = btn.closest(".heading-tools");
      if (tools) tools.classList.toggle("starred", starred);
    });

    document.querySelectorAll(".js-bm-count").forEach(el => {
      el.textContent = String(state.bookmarks.length);
    });

    const listEl = document.getElementById("bookmarks-list");
    if (listEl) {
      if (!state.bookmarks.length) {
        listEl.innerHTML = '<div class="search-empty">暂无收藏书签。在任意讲义的标题旁点击「☆ 收藏」即可加入考前重点清单。</div>';
      } else {
        listEl.innerHTML = state.bookmarks.map((b, idx) => `
          <div class="search-item" style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
            <a href="${escapeHtml(b.url)}" style="flex:1;min-width:0;">
              <div class="search-item-title">${escapeHtml(b.title)}</div>
              <div class="search-item-snippet">${escapeHtml(b.docTitle)}</div>
            </a>
            <button type="button" class="bm-btn" data-remove-bm="${idx}" title="移除收藏">✕</button>
          </div>
        `).join("");
        listEl.querySelectorAll("[data-remove-bm]").forEach(btn => {
          btn.addEventListener("click", (e) => {
            e.preventDefault();
            e.stopPropagation();
            const idx = Number(btn.dataset.removeBm);
            state.bookmarks.splice(idx, 1);
            saveState();
            refreshBookmarksUI();
          });
        });
      }
    }
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  /* ==================== Search Modal ==================== */
  let searchFilter = "all";
  let searchSelectedIdx = 0;

  function normalizeQuery(q) {
    return String(q || "").trim().toLowerCase().replace(/[·.\-_]/g, " ").replace(/\s+/g, " ");
  }

  function openSearch(presetQuery) {
    const backdrop = document.getElementById("search-backdrop");
    const input = document.getElementById("search-input");
    if (!backdrop || !input) return;
    backdrop.classList.add("open");
    if (typeof presetQuery === "string") input.value = presetQuery;
    setTimeout(() => {
      input.focus();
      input.select();
      renderSearchResults();
    }, 20);
  }

  function closeSearch() {
    const backdrop = document.getElementById("search-backdrop");
    if (backdrop) backdrop.classList.remove("open");
  }

  function highlightMatch(text, tokens) {
    let out = escapeHtml(text);
    for (const tk of tokens) {
      if (!tk || tk.length < 1) continue;
      const safe = tk.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      try {
        out = out.replace(new RegExp(`(${safe})`, "ig"), "<mark>$1</mark>");
      } catch {}
    }
    return out;
  }

  function renderSearchResults() {
    const input = document.getElementById("search-input");
    const container = document.getElementById("search-results");
    if (!input || !container) return;

    const index = Array.isArray(window.__SEARCH_INDEX__) ? window.__SEARCH_INDEX__ : [];
    const rawQ = input.value.trim();
    const normQ = normalizeQuery(rawQ);
    const tokens = normQ ? normQ.split(" ") : [];

    let pool = index;
    if (searchFilter === "question") pool = index.filter(x => x.type === "question");
    else if (searchFilter === "mistake") pool = index.filter(x => x.type === "mistake");
    else if (searchFilter === "heading") pool = index.filter(x => x.type === "doc" || x.type === "heading");

    let matches = [];
    if (!tokens.length) {
      matches = pool.slice(0, 30);
    } else {
      for (const item of pool) {
        const hay = normalizeQuery(`${item.badge} ${item.title} ${item.docTitle} ${item.qid || ""} ${item.snippet}`);
        let ok = true;
        let score = 0;
        for (const tk of tokens) {
          const pos = hay.indexOf(tk);
          if (pos === -1) { ok = false; break; }
          score += pos < 20 ? 15 : 5;
        }
        if (!ok) continue;
        if (item.qid && normalizeQuery(item.qid).includes(normQ)) score += 60;
        if (item.type === "doc") score += 25;
        if (item.type === "heading") score += 15;
        matches.push({ item, score });
      }
      matches.sort((a, b) => b.score - a.score);
      matches = matches.slice(0, 45).map(m => m.item);
    }

    searchSelectedIdx = 0;
    if (!matches.length) {
      container.innerHTML = `<div class="search-empty">未找到与「${escapeHtml(rawQ)}」匹配的内容。试试搜索真题号（如 <code>2020 Q46</code>）、考点（如 <code>VIPT</code> / <code>红黑树</code> / <code>CLOCK</code>）。</div>`;
      return;
    }

    const typeMap = {
      doc: "讲义",
      heading: "小节",
      question: "真题",
      mistake: "个人踩坑"
    };

    container.innerHTML = matches.map((it, idx) => `
      <a class="search-item ${idx === 0 ? "selected" : ""}" href="${escapeHtml(it.url)}" data-search-idx="${idx}">
        <div class="search-item-top">
          <span class="nav-code">${escapeHtml(it.badge)}</span>
          <span class="doc-badge">${typeMap[it.type] || "条目"}</span>
          <span class="search-item-title">${highlightMatch(it.title, tokens)}</span>
        </div>
        <div class="search-item-snippet">${highlightMatch(it.snippet, tokens)}</div>
      </a>
    `).join("");

    container.querySelectorAll(".search-item").forEach(el => {
      el.addEventListener("click", () => closeSearch());
    });
  }

  /* ==================== Active Recall & Blindspot Filter ==================== */
  function setupRecallAndFilter() {
    const recallBtn = document.getElementById("btn-toggle-recall");
    const filterBtn = document.getElementById("btn-toggle-blindspots");

    if (recallBtn) {
      recallBtn.addEventListener("click", () => {
        const active = document.body.classList.toggle("recall-mode");
        recallBtn.classList.toggle("recall-active", active);
        recallBtn.textContent = active ? "🧠 自测遮罩中" : "🧠 自测遮罩";
      });
    }

    document.addEventListener("click", (e) => {
      if (!document.body.classList.contains("recall-mode")) return;
      const cloak = e.target.closest(".recall-cloak");
      if (cloak) {
        e.preventDefault();
        cloak.classList.toggle("revealed");
      }
    });

    const revealAllBtn = document.getElementById("btn-recall-reveal-all");
    const hideAllBtn = document.getElementById("btn-recall-hide-all");
    if (revealAllBtn) {
      revealAllBtn.addEventListener("click", () => {
        document.querySelectorAll(".recall-cloak").forEach(c => c.classList.add("revealed"));
      });
    }
    if (hideAllBtn) {
      hideAllBtn.addEventListener("click", () => {
        document.querySelectorAll(".recall-cloak").forEach(c => c.classList.remove("revealed"));
      });
    }

    if (filterBtn) {
      filterBtn.addEventListener("click", () => {
        const active = document.body.classList.toggle("filter-blindspots");
        filterBtn.classList.toggle("danger-active", active);
        filterBtn.textContent = active ? "🚨 盲区/踩坑视图" : "🚨 只看盲区/踩坑";
        if (active) applyBlindspotFilter();
        else clearBlindspotFilter();
      });
    }

    const resetFilterBtn = document.getElementById("btn-reset-filter");
    if (resetFilterBtn) {
      resetFilterBtn.addEventListener("click", () => {
        document.body.classList.remove("filter-blindspots");
        if (filterBtn) {
          filterBtn.classList.remove("danger-active");
          filterBtn.textContent = "🚨 只看盲区/踩坑";
        }
        clearBlindspotFilter();
      });
    }
  }

  function isMatchElement(el) {
    if (!el) return false;
    if (el.classList.contains("callout-caution") || el.classList.contains("callout-warning")) return true;
    const tag = el.dataset.studyTag;
    if (tag === "blindspot" || tag === "mistake") return true;
    const txt = el.textContent || "";
    return /🚨|个人实考踩坑|零考|极少考/.test(txt);
  }

  function applyBlindspotFilter() {
    const mdBody = document.getElementById("doc-md-body");
    if (!mdBody) return;
    const children = Array.from(mdBody.children);
    let totalMatched = 0;

    // Reset first
    clearBlindspotFilter();

    // Group by H2 sections
    let currentH2 = null;
    let currentH3 = null;
    let h2HasMatch = false;
    let h3HasMatch = false;

    const finalizeH3 = () => {
      if (currentH3 && !h3HasMatch) currentH3.classList.add("filter-dimmed");
    };
    const finalizeH2 = () => {
      finalizeH3();
      if (currentH2 && !h2HasMatch) currentH2.classList.add("filter-dimmed");
    };

    for (const el of children) {
      if (el.classList.contains("doc-hero") || el.classList.contains("mode-banner") || el.classList.contains("filter-empty-note")) {
        continue;
      }
      if (el.id === "sec-mistakes-wrap") {
        finalizeH2();
        currentH2 = null;
        currentH3 = null;
        if (!el.classList.contains("mistakes-empty")) totalMatched++;
        continue;
      }
      const tagName = el.tagName;
      if (tagName === "H1") continue;
      if (tagName === "H2") {
        finalizeH2();
        currentH2 = el;
        currentH3 = null;
        h2HasMatch = /🚨|⚠️|零考|踩坑|盲区/.test(el.textContent || "");
        if (h2HasMatch) totalMatched++;
        h3HasMatch = false;
        continue;
      }
      if (tagName === "H3") {
        finalizeH3();
        currentH3 = el;
        h3HasMatch = /🚨|⚠️|零考|踩坑|盲区/.test(el.textContent || "");
        if (h3HasMatch) {
          h2HasMatch = true;
          totalMatched++;
        }
        continue;
      }
      if (tagName === "HR") {
        el.classList.add("filter-dimmed");
        continue;
      }
      if (el.classList.contains("table-wrap")) {
        const rows = Array.from(el.querySelectorAll("tbody tr"));
        let rowMatches = 0;
        for (const tr of rows) {
          const rTxt = tr.textContent || "";
          const rowOk = tr.dataset.hasMistake === "true" || /🚨|⚠️|零考|极少考|个人实考踩坑/.test(rTxt);
          if (rowOk) {
            rowMatches++;
          } else {
            tr.classList.add("row-hidden");
          }
        }
        if (rowMatches > 0) {
          h2HasMatch = true;
          h3HasMatch = true;
          totalMatched += rowMatches;
        } else {
          el.classList.add("filter-dimmed");
        }
        continue;
      }

      if (isMatchElement(el)) {
        h2HasMatch = true;
        h3HasMatch = true;
        totalMatched++;
      } else {
        el.classList.add("filter-dimmed");
      }
    }
    finalizeH2();

    const emptyNote = document.getElementById("filter-empty-note");
    if (emptyNote) emptyNote.classList.toggle("visible", totalMatched === 0);
  }

  function clearBlindspotFilter() {
    const mdBody = document.getElementById("doc-md-body");
    if (!mdBody) return;
    mdBody.querySelectorAll(".filter-dimmed").forEach(el => el.classList.remove("filter-dimmed"));
    mdBody.querySelectorAll(".row-hidden").forEach(el => el.classList.remove("row-hidden"));
    const emptyNote = document.getElementById("filter-empty-note");
    if (emptyNote) emptyNote.classList.remove("visible");
  }

  /* ==================== Lightbox (Pan & Zoom) ==================== */
  let lbScale = 1;
  let lbX = 0;
  let lbY = 0;
  let lbDragging = false;
  let lbLastX = 0;
  let lbLastY = 0;

  function updateLightboxTransform() {
    const inner = document.getElementById("lightbox-inner");
    const lbl = document.getElementById("lightbox-zoom-label");
    if (inner) inner.style.transform = `translate(${lbX}px, ${lbY}px) scale(${lbScale})`;
    if (lbl) lbl.textContent = `${Math.round(lbScale * 100)}%`;
  }

  function openLightbox(title, contentNode, isDark) {
    const lb = document.getElementById("lightbox");
    const inner = document.getElementById("lightbox-inner");
    const titleEl = document.getElementById("lightbox-title");
    if (!lb || !inner) return;
    inner.innerHTML = "";
    inner.classList.toggle("is-dark-svg", !!isDark);
    inner.appendChild(contentNode);
    if (titleEl) titleEl.textContent = title || "架构图放大查看";
    lbScale = 1;
    lbX = 0;
    lbY = 0;
    updateLightboxTransform();
    lb.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeLightbox() {
    const lb = document.getElementById("lightbox");
    if (!lb || !lb.classList.contains("open")) return;
    lb.classList.remove("open");
    document.body.style.overflow = "";
    const inner = document.getElementById("lightbox-inner");
    if (inner) inner.innerHTML = "";
  }

  function setupLightbox() {
    const lb = document.getElementById("lightbox");
    const stage = document.getElementById("lightbox-stage");
    if (!lb || !stage) return;

    document.getElementById("lb-zoom-in")?.addEventListener("click", () => {
      lbScale = Math.min(5, lbScale * 1.22);
      updateLightboxTransform();
    });
    document.getElementById("lb-zoom-out")?.addEventListener("click", () => {
      lbScale = Math.max(0.3, lbScale / 1.22);
      updateLightboxTransform();
    });
    document.getElementById("lb-zoom-reset")?.addEventListener("click", () => {
      lbScale = 1; lbX = 0; lbY = 0;
      updateLightboxTransform();
    });
    document.getElementById("lb-close")?.addEventListener("click", closeLightbox);

    stage.addEventListener("wheel", (e) => {
      e.preventDefault();
      const factor = e.deltaY < 0 ? 1.12 : 1 / 1.12;
      lbScale = Math.min(5, Math.max(0.3, lbScale * factor));
      updateLightboxTransform();
    }, { passive: false });

    stage.addEventListener("pointerdown", (e) => {
      if (e.button !== 0) return;
      lbDragging = true;
      lbLastX = e.clientX;
      lbLastY = e.clientY;
      stage.classList.add("dragging");
      stage.setPointerCapture?.(e.pointerId);
    });
    stage.addEventListener("pointermove", (e) => {
      if (!lbDragging) return;
      lbX += e.clientX - lbLastX;
      lbY += e.clientY - lbLastY;
      lbLastX = e.clientX;
      lbLastY = e.clientY;
      updateLightboxTransform();
    });
    const endDrag = () => {
      lbDragging = false;
      stage.classList.remove("dragging");
    };
    stage.addEventListener("pointerup", endDrag);
    stage.addEventListener("pointercancel", endDrag);

    lb.addEventListener("click", (e) => {
      if (e.target === stage && Math.abs(lbX) < 3 && Math.abs(lbY) < 3) {
        // allow drag without accidental close; close only via Esc or button
      }
    });

    // Attach click triggers to SVG diagrams and Mermaid diagrams
    document.querySelectorAll(".diagram-figure").forEach(fig => {
      const stageEl = fig.querySelector(".diagram-stage");
      const zoomBtn = fig.querySelector(".js-zoom-fig");
      const img = fig.querySelector("img");
      const title = fig.querySelector(".diagram-bar-title")?.textContent || "架构图";
      const isDark = stageEl?.classList.contains("svg-dark-bg");
      const open = () => {
        if (!img) return;
        const clone = img.cloneNode(true);
        openLightbox(title, clone, isDark);
      };
      stageEl?.addEventListener("click", open);
      zoomBtn?.addEventListener("click", open);
    });

    document.querySelectorAll(".mermaid-card").forEach(card => {
      const renderEl = card.querySelector(".mermaid-render");
      const zoomBtn = card.querySelector(".js-zoom-mmd");
      const srcBtn = card.querySelector(".js-toggle-mmd-src");
      const open = () => {
        const isDarkTheme = document.documentElement.getAttribute("data-theme") === "dark";
        const targetSvg = card.querySelector(isDarkTheme ? ".mmd-svg-dark svg" : ".mmd-svg-light svg") || card.querySelector("svg");
        if (!targetSvg) return;
        const clone = targetSvg.cloneNode(true);
        clone.removeAttribute("style");
        clone.removeAttribute("width");
        clone.removeAttribute("height");
        // Compute natural pixel box from viewBox or rendered rect so grid/flex lightbox never collapses SVG to 0x0
        const vb = targetSvg.viewBox && targetSvg.viewBox.baseVal;
        const rect = targetSvg.getBoundingClientRect();
        const natW = (vb && vb.width > 0) ? vb.width : (rect.width || 820);
        const natH = (vb && vb.height > 0) ? vb.height : (rect.height || 520);
        const fitScale = Math.min((window.innerWidth * 0.88) / natW, (window.innerHeight * 0.80) / natH, 1.35);
        clone.style.width = `${Math.max(240, Math.round(natW * fitScale))}px`;
        clone.style.height = `${Math.max(180, Math.round(natH * fitScale))}px`;
        openLightbox("Mermaid 流程图 · 全屏缩放", clone, isDarkTheme);
      };
      renderEl?.addEventListener("click", open);
      zoomBtn?.addEventListener("click", open);
      srcBtn?.addEventListener("click", () => {
        const show = card.classList.toggle("show-src");
        srcBtn.textContent = show ? "📊 图形视图" : "</> 源码";
      });
    });
  }

  /* ==================== Code Copy ==================== */
  function copyText(text, btn) {
    const done = () => {
      const orig = btn.textContent;
      btn.textContent = "✓ 已复制";
      setTimeout(() => { btn.textContent = orig; }, 1400);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
    } else {
      fallbackCopy(text, done);
    }
  }
  function fallbackCopy(text, cb) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); cb(); } catch {}
    ta.remove();
  }

  /* ==================== TOC Scroll Spy & Hash Highlight ==================== */
  function setupScrollSpy() {
    const progressEl = document.getElementById("read-progress");
    const tocLinks = Array.from(document.querySelectorAll(".toc-link"));
    const headings = tocLinks
      .map(a => document.getElementById((a.getAttribute("href") || "").slice(1)))
      .filter(Boolean);

    function onScroll() {
      const docH = document.documentElement.scrollHeight - window.innerHeight;
      if (progressEl) {
        const pct = docH > 0 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
        progressEl.style.width = `${pct.toFixed(1)}%`;
      }
      if (!headings.length) return;
      let currentId = headings[0].id;
      for (const h of headings) {
        if (h.getBoundingClientRect().top <= 110) currentId = h.id;
        else break;
      }
      tocLinks.forEach(a => {
        a.classList.toggle("active", a.getAttribute("href") === `#${currentId}`);
      });
    }

    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  function highlightHashTarget() {
    if (!location.hash) return;
    const id = decodeURIComponent(location.hash.slice(1));
    const el = document.getElementById(id);
    if (!el) return;
    setTimeout(() => {
      el.scrollIntoView({ behavior: "smooth", block: "center" });
      if (el.tagName === "TR" || el.classList.contains("q-card")) {
        el.classList.remove("target-highlight");
        void el.offsetWidth;
        el.classList.add("target-highlight");
      }
    }, 80);
  }

  /* ==================== Mistake Cards (Math Review Mode) ==================== */
  let currentMistakeFilter = "all";

  function refreshMistakesUI() {
    const cards = Array.from(document.querySelectorAll(".q-card[data-mistake-id]"));
    let lecDone = 0;
    let visibleCount = 0;

    cards.forEach(card => {
      const mid = card.dataset.mistakeId;
      const done = !!state.mistakeDone[mid];
      if (done) lecDone++;
      card.classList.toggle("done", done);
      const cb = card.querySelector("input.q-check");
      if (cb) cb.checked = done;

      const qtype = card.dataset.qtype;
      let visible = true;
      if (currentMistakeFilter === "undone") visible = !done;
      else if (currentMistakeFilter !== "all") visible = qtype === currentMistakeFilter;
      card.classList.toggle("hidden-by-filter", !visible);
      if (visible) visibleCount++;
    });

    document.querySelectorAll(".js-lec-mistake-done").forEach(el => {
      el.textContent = String(lecDone);
    });

    const emptyFilter = document.getElementById("mistake-empty-filter");
    if (emptyFilter) emptyFilter.hidden = visibleCount > 0 || cards.length === 0;

    const totalAll = Number(window.__MISTAKE_CARDS_TOTAL__) || 0;
    const doneAll = Object.keys(state.mistakeDone).filter(k => state.mistakeDone[k]).length;
    document.querySelectorAll(".js-mistake-total-done").forEach(el => {
      el.textContent = totalAll > 0 ? `${doneAll} / ${totalAll}` : String(doneAll);
    });
  }

  function setupMistakeCards() {
    document.querySelectorAll("input.q-check[data-mistake-id]").forEach(cb => {
      cb.addEventListener("change", () => {
        const mid = cb.dataset.mistakeId;
        if (!mid) return;
        if (cb.checked) state.mistakeDone[mid] = true;
        else delete state.mistakeDone[mid];
        saveState();
        refreshMistakesUI();
      });
    });

    document.querySelectorAll("[data-mfilter]").forEach(btn => {
      btn.addEventListener("click", () => {
        currentMistakeFilter = btn.dataset.mfilter || "all";
        document.querySelectorAll("[data-mfilter]").forEach(b => b.classList.toggle("active", b === btn));
        refreshMistakesUI();
      });
    });

    document.getElementById("btn-fold-all-mistakes")?.addEventListener("click", () => {
      document.querySelectorAll("#mistake-cards-list details.fold-panel").forEach(d => {
        d.open = false;
      });
    });
    document.getElementById("btn-unfold-all-mistakes")?.addEventListener("click", () => {
      document.querySelectorAll("#mistake-cards-list .q-card:not(.hidden-by-filter) details.fold-panel").forEach(d => {
        d.open = true;
      });
    });

    refreshMistakesUI();
  }

  /* ==================== Cockpit (index.html) Explorers ==================== */
  function setupCockpit() {
    const stackWrap = document.getElementById("stack-explorer");
    if (stackWrap && Array.isArray(window.__STACK_LAYERS__)) {
      const layers = window.__STACK_LAYERS__;
      const listEl = document.getElementById("stack-list");
      const detailEl = document.getElementById("stack-detail");
      const selectLayer = (idx) => {
        const layer = layers[idx];
        if (!layer) return;
        listEl.querySelectorAll(".stack-layer-btn").forEach((b, i) => b.classList.toggle("active", i === idx));
        detailEl.innerHTML = `
          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;">
            <strong style="font-size:16px;color:var(--text-strong);">${escapeHtml(layer.name)}</strong>
            <span class="doc-badge primary">${escapeHtml(layer.subject)}</span>
          </div>
          <p style="margin:0 0 10px;font-size:13.5px;color:var(--text-muted);">${escapeHtml(layer.desc)}</p>
          <div style="margin-bottom:10px;font-size:13px;"><strong>⚡ 高频出题接缝：</strong>${escapeHtml(layer.seam)}</div>
          <div style="display:flex;flex-wrap:wrap;gap:7px;">
            ${layer.links.map(l => `<a class="pill-btn" href="${escapeHtml(l.url)}">${escapeHtml(l.label)} →</a>`).join("")}
          </div>
        `;
      };
      listEl.innerHTML = layers.map((l, i) => `
        <button type="button" class="stack-layer-btn ${i === 0 ? "active" : ""}" data-layer="${i}">
          <span>${escapeHtml(l.name)}</span>
          <span class="nav-code">${escapeHtml(l.tag)}</span>
        </button>
      `).join("");
      listEl.querySelectorAll(".stack-layer-btn").forEach(btn => {
        btn.addEventListener("click", () => selectLayer(Number(btn.dataset.layer)));
      });
      selectLayer(0);
    }

    const motifPills = document.getElementById("motif-pills");
    const motifDetail = document.getElementById("motif-detail");
    if (motifPills && motifDetail && Array.isArray(window.__MOTIFS__)) {
      const motifs = window.__MOTIFS__;
      const selectMotif = (idx) => {
        const m = motifs[idx];
        if (!m) return;
        motifPills.querySelectorAll(".pill-btn").forEach((b, i) => b.classList.toggle("active", i === idx));
        motifDetail.innerHTML = `
          <div style="font-weight:800;font-size:15px;color:var(--text-strong);margin-bottom:6px;">${escapeHtml(m.id)} · ${escapeHtml(m.title)}</div>
          <div style="margin-bottom:10px;color:var(--accent-text);font-weight:600;">核心内核：${escapeHtml(m.core)}</div>
          <ul style="margin:0 0 10px;padding-left:18px;font-size:13px;">
            <li><strong>DS：</strong>${escapeHtml(m.ds)}</li>
            <li><strong>CO：</strong>${escapeHtml(m.co)}</li>
            <li><strong>OS：</strong>${escapeHtml(m.os)}</li>
            <li><strong>CN：</strong>${escapeHtml(m.cn)}</li>
          </ul>
          <a class="pill-btn" href="L00.html#${escapeHtml(m.anchor)}">在 L00 序章查看完整对比 →</a>
        `;
      };
      motifPills.innerHTML = motifs.map((m, i) => `
        <button type="button" class="pill-btn ${i === 0 ? "active" : ""}" data-motif="${i}">${escapeHtml(m.id)} ${escapeHtml(m.title)}</button>
      `).join("");
      motifPills.querySelectorAll(".pill-btn").forEach(btn => {
        btn.addEventListener("click", () => selectMotif(Number(btn.dataset.motif)));
      });
      selectMotif(0);
    }

    // Mistake Radar
    const mistakeList = document.getElementById("mistake-radar-list");
    if (mistakeList && Array.isArray(window.__MISTAKES_INDEX__)) {
      let subj = "ALL";
      const renderMistakes = () => {
        const items = window.__MISTAKES_INDEX__.filter(x => subj === "ALL" || x.subject === subj);
        document.getElementById("mistake-radar-count").textContent = `${items.length} 条实考踩坑`;
        mistakeList.innerHTML = items.map(it => `
          <a class="mistake-card" href="${escapeHtml(it.url)}">
            <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px;">
              <span class="q-pill">${escapeHtml(it.qid || it.badge)}</span>
              <span class="doc-badge">${escapeHtml(it.subject)} · ${escapeHtml(it.badge)}</span>
            </div>
            <div style="line-height:1.5;color:var(--text);">${escapeHtml(it.summary)}</div>
          </a>
        `).join("");
      };
      document.querySelectorAll("[data-mistake-subj]").forEach(btn => {
        btn.addEventListener("click", () => {
          subj = btn.dataset.mistakeSubj;
          document.querySelectorAll("[data-mistake-subj]").forEach(b => b.classList.toggle("active", b === btn));
          renderMistakes();
        });
      });
      renderMistakes();
    }

    // Resume last visited
    const resumeBtn = document.getElementById("btn-resume-reading");
    if (resumeBtn) {
      if (state.lastVisited && state.lastVisited.url) {
        resumeBtn.href = state.lastVisited.url;
        resumeBtn.textContent = `继续上次：${state.lastVisited.badge || state.lastVisited.title}`;
      } else {
        resumeBtn.href = "01-blindspots.html";
        resumeBtn.textContent = "开始刷：01 零考红宝书";
      }
    }

    // Tile mastery checkboxes
    document.querySelectorAll(".doc-tile[data-slug] input[type='checkbox']").forEach(cb => {
      cb.addEventListener("change", () => {
        const slug = cb.closest(".doc-tile")?.dataset.slug;
        toggleMastery(slug);
      });
    });
  }

  /* ==================== Initialize ==================== */
  document.addEventListener("DOMContentLoaded", () => {
    applyPrefs();
    updateCountdown();
    refreshMasteryUI();
    refreshBookmarksUI();
    setupRecallAndFilter();
    setupLightbox();
    setupScrollSpy();
    setupMistakeCards();
    setupCockpit();
    highlightHashTarget();

    // Save last visited lecture
    const slug = document.body.dataset.slug;
    if (slug && slug !== "index") {
      state.lastVisited = {
        slug,
        badge: document.body.dataset.badge || slug,
        title: document.title,
        url: `${slug}.html`
      };
      saveState();
    }

    // Theme, Font, Width controls
    document.querySelectorAll("[data-set-theme]").forEach(btn => {
      btn.addEventListener("click", () => {
        prefs.theme = btn.dataset.setTheme;
        savePrefs();
        applyPrefs();
      });
    });
    document.querySelectorAll("[data-set-font]").forEach(btn => {
      btn.addEventListener("click", () => {
        prefs.fontSize = btn.dataset.setFont;
        savePrefs();
        applyPrefs();
      });
    });
    document.querySelectorAll("[data-set-width]").forEach(btn => {
      btn.addEventListener("click", () => {
        prefs.maxWidth = btn.dataset.setWidth;
        savePrefs();
        applyPrefs();
      });
    });

    // Sidebar collapse & mobile drawer
    document.getElementById("btn-sidebar-toggle")?.addEventListener("click", () => {
      if (window.innerWidth <= 960) {
        document.body.classList.toggle("mobile-nav-open");
      } else {
        prefs.sidebarCollapsed = !prefs.sidebarCollapsed;
        savePrefs();
        applyPrefs();
      }
    });
    document.getElementById("sidebar-overlay")?.addEventListener("click", () => {
      document.body.classList.remove("mobile-nav-open");
    });
    document.querySelectorAll(".sidebar .nav-item, .sidebar .nav-home-link").forEach(a => {
      a.addEventListener("click", () => {
        document.body.classList.remove("mobile-nav-open");
      });
    });

    // Mastery button
    document.getElementById("btn-toggle-mastery")?.addEventListener("click", () => {
      toggleMastery(document.body.dataset.slug);
    });

    // Heading bookmark buttons
    document.querySelectorAll(".bm-btn[data-bm-url]").forEach(btn => {
      btn.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        const url = btn.dataset.bmUrl;
        const idx = state.bookmarks.findIndex(b => b.url === url);
        if (idx >= 0) state.bookmarks.splice(idx, 1);
        else {
          state.bookmarks.unshift({
            url,
            title: btn.dataset.bmTitle || url,
            docTitle: btn.dataset.bmDoc || "",
            createdAt: Date.now()
          });
        }
        saveState();
        refreshBookmarksUI();
      });
    });

    // Popovers (Settings & Bookmarks)
    const popSettings = document.getElementById("popover-settings");
    const popBookmarks = document.getElementById("popover-bookmarks");
    document.getElementById("btn-settings")?.addEventListener("click", (e) => {
      e.stopPropagation();
      popBookmarks?.classList.remove("open");
      popSettings?.classList.toggle("open");
    });
    document.getElementById("btn-bookmarks")?.addEventListener("click", (e) => {
      e.stopPropagation();
      popSettings?.classList.remove("open");
      popBookmarks?.classList.toggle("open");
    });
    document.addEventListener("click", (e) => {
      if (!e.target.closest(".popover-wrap")) {
        popSettings?.classList.remove("open");
        popBookmarks?.classList.remove("open");
      }
    });

    // Export / Import state
    document.getElementById("btn-export-progress")?.addEventListener("click", () => {
      const blob = new Blob([JSON.stringify({ prefs, state }, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `408_review_progress_${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    });
    document.getElementById("btn-import-progress")?.addEventListener("click", () => {
      document.getElementById("input-import-progress")?.click();
    });
    document.getElementById("input-import-progress")?.addEventListener("change", (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        const parsed = safeParse(String(reader.result || ""), null);
        if (parsed && parsed.state) {
          state = Object.assign({}, DEFAULT_STATE, parsed.state);
          if (parsed.prefs) prefs = Object.assign({}, DEFAULT_PREFS, parsed.prefs);
          if (!state.mistakeDone || typeof state.mistakeDone !== "object") state.mistakeDone = {};
          saveState();
          savePrefs();
          applyPrefs();
          refreshMasteryUI();
          refreshMistakesUI();
          refreshBookmarksUI();
          alert("复习进度与书签已成功恢复！");
        } else {
          alert("进度文件格式无效。");
        }
      };
      reader.readAsText(file);
    });

    // Search Modal Events
    document.getElementById("btn-open-search")?.addEventListener("click", () => openSearch());
    document.getElementById("btn-cockpit-search")?.addEventListener("click", () => openSearch());
    document.getElementById("search-backdrop")?.addEventListener("click", (e) => {
      if (e.target.id === "search-backdrop") closeSearch();
    });
    document.getElementById("search-input")?.addEventListener("input", renderSearchResults);
    document.querySelectorAll("[data-search-tab]").forEach(btn => {
      btn.addEventListener("click", () => {
        searchFilter = btn.dataset.searchTab;
        document.querySelectorAll("[data-search-tab]").forEach(b => b.classList.toggle("active", b === btn));
        renderSearchResults();
      });
    });

    // Clicking any Truth-Question Pill opens quick search for that question ID
    document.addEventListener("click", (e) => {
      const pill = e.target.closest(".q-pill[data-qid]");
      if (pill && !pill.closest(".mistake-card") && !pill.closest("a")) {
        openSearch(pill.dataset.qid.replace("-", " "));
      }
    });

    // Copy buttons in code cards
    document.querySelectorAll(".copy-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const codeEl = btn.closest(".code-card")?.querySelector("pre");
        if (codeEl) copyText(codeEl.innerText, btn);
      });
    });

    // Global Keyboard Shortcuts
    document.addEventListener("keydown", (e) => {
      const tag = (document.activeElement?.tagName || "").toUpperCase();
      const inInput = tag === "INPUT" || tag === "TEXTAREA";

      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        openSearch();
        return;
      }
      if (!inInput && e.key === "/") {
        e.preventDefault();
        openSearch();
        return;
      }
      if (e.key === "Escape") {
        closeLightbox();
        closeSearch();
        document.body.classList.remove("mobile-nav-open");
        popSettings?.classList.remove("open");
        popBookmarks?.classList.remove("open");
        return;
      }

      // Search modal keyboard navigation
      const backdrop = document.getElementById("search-backdrop");
      if (backdrop && backdrop.classList.contains("open")) {
        const items = Array.from(document.querySelectorAll("#search-results .search-item"));
        if (!items.length) return;
        if (e.key === "ArrowDown") {
          e.preventDefault();
          searchSelectedIdx = (searchSelectedIdx + 1) % items.length;
          items.forEach((it, i) => it.classList.toggle("selected", i === searchSelectedIdx));
          items[searchSelectedIdx]?.scrollIntoView({ block: "nearest" });
        } else if (e.key === "ArrowUp") {
          e.preventDefault();
          searchSelectedIdx = (searchSelectedIdx - 1 + items.length) % items.length;
          items.forEach((it, i) => it.classList.toggle("selected", i === searchSelectedIdx));
          items[searchSelectedIdx]?.scrollIntoView({ block: "nearest" });
        } else if (e.key === "Enter") {
          const sel = items[searchSelectedIdx];
          if (sel) {
            e.preventDefault();
            closeSearch();
            location.href = sel.getAttribute("href");
          }
        }
      }
    });

    window.addEventListener("hashchange", highlightHashTarget);
  });
})();
