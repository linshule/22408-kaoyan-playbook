#!/usr/bin/env python3
"""Comprehensive static + Playwright browser test suite for the 408 website."""

from __future__ import annotations

import datetime
import functools
import http.server
import pathlib
import re
import socketserver
import threading
import urllib.parse

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
WEB_DIR = ROOT_DIR / "web"
SCRATCH_DIR = ROOT_DIR / "scratch"


def run_static_audit() -> list[str]:
    errors: list[str] = []
    html_files = sorted(WEB_DIR.glob("*.html"))
    print(f"[Static Audit] Checking {len(html_files)} HTML pages...")

    # Pre-collect all element IDs per page for cross-page fragment validation
    page_ids: dict[str, set[str]] = {}
    soups: dict[str, BeautifulSoup] = {}
    for p in html_files:
        txt = p.read_text(encoding="utf-8")
        soup = BeautifulSoup(txt, "html.parser")
        soups[p.name] = soup
        page_ids[p.name] = {el["id"] for el in soup.find_all(id=True)}

    for name, soup in soups.items():
        # 1. Check leftover placeholders / KaTeX errors / raw alert tags
        raw_txt = soup.get_text()
        if "@@MATH_" in raw_txt:
            errors.append(f"[{name}] Leftover @@MATH_ placeholder in text")
        if soup.select(".mermaid-placeholder"):
            errors.append(f"[{name}] Leftover .mermaid-placeholder")
        if soup.select(".katex-error"):
            errors.append(f"[{name}] Found .katex-error element")
        for m_alert in re.findall(r"\[!(?:CAUTION|WARNING|IMPORTANT|TIP|NOTE)\]", raw_txt):
            errors.append(f"[{name}] Unconverted alert marker: {m_alert}")

        # 2. Check raw $...$ outside code/pre/katex/script/style
        clone = BeautifulSoup(str(soup), "html.parser")
        for tag in clone.select("pre, code, script, style, .katex, .mermaid-src-wrap"):
            tag.decompose()
        visible_no_math = clone.get_text()
        if "$$" in visible_no_math:
            errors.append(f"[{name}] Leftover $$ in visible prose")
        # Check stray single $ (excluding literal \$ or C$ or rare prose if any)
        stray_dollars = [m.group(0) for m in re.finditer(r"[^\n]{0,20}\$[^\n]{0,20}", visible_no_math)]
        if stray_dollars:
            errors.append(f"[{name}] Stray $ in visible prose: {stray_dollars[:3]}")

        # 3. Check raw markdown table separators or unrendered **bold** in prose
        if re.search(r"\|\s*:?-{3,}:?\s*\|", visible_no_math):
            errors.append(f"[{name}] Unparsed markdown table pipe separator in prose")
        raw_bolds = list(re.finditer(r"\*\*[^*\n]{1,60}\*\*", visible_no_math))
        if raw_bolds:
            errors.append(f"[{name}] Unrendered **bold** syntax: {[m.group(0) for m in raw_bolds[:3]]}")

        # 4. Check internal links & fragments & images
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            if href.startswith("file:///"):
                # Only external reference book links in 00-master are allowed as file:///
                if "408大纲系统贯通" in urllib.parse.unquote(href):
                    errors.append(f"[{name}] Unconverted internal file:/// link: {href}")
                continue
            if href.startswith("#"):
                frag = urllib.parse.unquote(href[1:])
                if frag and frag not in page_ids[name]:
                    errors.append(f"[{name}] Broken same-page anchor #{frag}")
                continue
            parts = href.split("#", 1)
            target_file = parts[0]
            frag = urllib.parse.unquote(parts[1]) if len(parts) > 1 else ""
            if target_file in page_ids:
                if frag and frag not in page_ids[target_file]:
                    errors.append(f"[{name}] Broken cross-page anchor: {href}")
            elif not (WEB_DIR / urllib.parse.unquote(target_file)).resolve().exists():
                errors.append(f"[{name}] Broken link target file: {href}")

        for img in soup.find_all("img", src=True):
            src = img["src"]
            if not (WEB_DIR / src).exists():
                errors.append(f"[{name}] Missing image asset: {src}")

        # 5. Mistake section structure audit on L01-P1..L15 pages
        if re.match(r"^L(?:0[1-9]|1[0-5])", name):
            if "sec-mistakes" not in page_ids[name]:
                errors.append(f"[{name}] Missing #sec-mistakes appendix")
            for qcard in soup.select("article.q-card"):
                mid = qcard.get("data-mistake-id", "?")
                stmt = qcard.select_one(".q-statement")
                if not stmt or not stmt.get_text(strip=True):
                    errors.append(f"[{name}] Empty .q-statement in {mid}")
                fold = qcard.select_one("details.fold-panel")
                if not fold:
                    errors.append(f"[{name}] Missing details.fold-panel in {mid}")
                elif fold.has_attr("open"):
                    errors.append(f"[{name}] fold-panel defaulted to open in {mid}")
                off = qcard.select_one(".ans-block.official")
                if not off or not off.get_text(strip=True):
                    errors.append(f"[{name}] Empty official answer block in {mid}")

    # Verify total rendered mistake cards match mistakes_408.json
    import json
    mjson = WEB_DIR.parent / "data" / "mistakes_408.json"
    if mjson.exists():
        expected_cnt = len(json.loads(mjson.read_text(encoding="utf-8")).get("cards", []))
        actual_cnt = sum(len(s.select("article.q-card")) for fn, s in soups.items() if re.match(r"^L(?:0[1-9]|1[0-5])", fn))
        if actual_cnt != expected_cnt:
            errors.append(f"[Mistakes Count] Rendered {actual_cnt} cards across L*.html, expected {expected_cnt}")

    return errors


def start_static_server():
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(WEB_DIR), **kwargs)
        def log_message(self, format, *args):
            pass

    class FastThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True
        allow_reuse_address = True
        request_queue_size = 128

    httpd = FastThreadingServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def run_browser_tests() -> list[str]:
    errors: list[str] = []
    httpd, port = start_static_server()
    base_url = f"http://127.0.0.1:{port}"
    html_files = sorted(WEB_DIR.glob("*.html"))

    SCRATCH_DIR.mkdir(exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        console_errs: list[str] = []
        page_errs: list[str] = []
        failed_reqs: list[str] = []

        page.on("console", lambda msg: console_errs.append(f"{page.url}: {msg.text}") if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errs.append(f"{page.url}: {err}"))
        page.on("requestfailed", lambda req: failed_reqs.append(f"{page.url}: {req.url} ({req.failure})"))

        # 1. Crawl ALL 30 pages on desktop (1440x900)
        print(f"[Browser Audit] Crawling all {len(html_files)} pages at 1440x900...")
        for f in html_files:
            page.goto(f"{base_url}/{f.name}", wait_until="load")
            diag = page.evaluate("""() => {
                const overflow = document.documentElement.scrollWidth > window.innerWidth + 2;
                const brokenImgs = Array.from(document.querySelectorAll('img')).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src);
                const katexErrs = document.querySelectorAll('.katex-error').length;
                const emptyMmd = Array.from(document.querySelectorAll('.mmd-svg-light svg')).filter(s => {
                    const r = s.getBoundingClientRect();
                    return r.width < 20 || r.height < 20;
                }).length;
                return { overflow, brokenImgs, katexErrs, emptyMmd };
            }""")
            if diag["overflow"]:
                errors.append(f"[Desktop Overflow] {f.name}: scrollWidth > innerWidth")
            if diag["brokenImgs"]:
                errors.append(f"[Broken Image] {f.name}: {diag['brokenImgs']}")
            if diag["katexErrs"]:
                errors.append(f"[KaTeX Error] {f.name}: {diag['katexErrs']}")
            if diag["emptyMmd"]:
                errors.append(f"[Empty Mermaid] {f.name}: {diag['emptyMmd']}")

        # 2. Test mobile viewport (390x844) on key dense pages (including expanded mistake cards)
        print("[Browser Audit] Testing mobile viewport (390x844)...")
        page.set_viewport_size({"width": 390, "height": 844})
        for fname in ["index.html", "00-master.html", "01-blindspots.html", "03-cheatsheet.html", "L01-P1.html", "L01-P3.html", "L03-P1.html", "L03-P4.html", "L06.html", "L07.html", "L09.html", "L11.html", "L12.html", "L13.html", "L14.html", "L15.html"]:
            page.goto(f"{base_url}/{fname}", wait_until="load")
            if page.locator("#btn-unfold-all-mistakes").count():
                page.click("#btn-unfold-all-mistakes")
            ov = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 2")
            if ov:
                sw = page.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]")
                errors.append(f"[Mobile Overflow] {fname}: {sw}")
        page.goto(f"{base_url}/L06.html", wait_until="load")
        page.locator("#sec-mistakes-wrap").scroll_into_view_if_needed()
        page.screenshot(path=str(SCRATCH_DIR / "test_mistakes_mobile.png"), full_page=False)
        # Verify horizontal table scroll & sticky topbar still work on mobile
        page.goto(f"{base_url}/L07.html", wait_until="load")
        tbl_scroll = page.evaluate("() => { const w=document.querySelector('.table-wrap'); return w ? w.scrollWidth > w.clientWidth : false; }")
        if not tbl_scroll:
            errors.append("[Mobile Table] Expected wide table in L07 to remain scrollable inside .table-wrap")

        # Test mobile drawer open & close (both overlay & Escape key)
        page.goto(f"{base_url}/L07.html", wait_until="load")
        page.click("#btn-sidebar-toggle")
        if not page.evaluate("() => document.body.classList.contains('mobile-nav-open')"):
            errors.append("[Mobile Drawer] Sidebar toggle did not open mobile drawer")
        page.keyboard.press("Escape")
        if page.evaluate("() => document.body.classList.contains('mobile-nav-open')"):
            errors.append("[Mobile Drawer] Escape key did not close mobile drawer")
        page.click("#btn-sidebar-toggle")
        page.click("#sidebar-overlay")
        if page.evaluate("() => document.body.classList.contains('mobile-nav-open')"):
            errors.append("[Mobile Drawer] Overlay click did not close mobile drawer")

        # 3. Back to desktop: test all interactive features
        print("[Browser Audit] Testing interactive features (Cockpit, Search, Recall, Filter, Themes, Lightbox, Persistence)...")
        page.set_viewport_size({"width": 1440, "height": 900})

        # 3a. Cockpit tests
        page.goto(f"{base_url}/index.html", wait_until="load")
        cd = page.text_content(".js-countdown-num")
        expected_cd = str(max(0, (datetime.date(2026, 12, 19) - datetime.date.today()).days))
        if cd != expected_cd:
            errors.append(f"[Cockpit Countdown] Expected {expected_cd!r}, got {cd!r}")

        # Stack explorer click
        page.click('.stack-layer-btn[data-layer="3"]')
        if "交换机" not in (page.text_content("#stack-detail") or ""):
            errors.append("[Cockpit Stack] Clicking layer 3 did not update detail")

        # Motif explorer click
        page.click('#motif-pills button[data-motif="4"]')
        if "M5" not in (page.text_content("#motif-detail") or ""):
            errors.append("[Cockpit Motif] Clicking M5 did not update detail")

        # Mistake radar filter & KaTeX cleanliness check
        all_m = page.locator("#mistake-radar-list .mistake-card").count()
        page.click('[data-mistake-subj="CO"]')
        co_m = page.locator("#mistake-radar-list .mistake-card").count()
        if not (0 < co_m < all_m):
            errors.append(f"[Mistake Radar] Filter anomaly: all={all_m}, co={co_m}")
        radar_check = page.evaluate("""() => {
            const items = window.__MISTAKES_INDEX__ || [];
            const badHref = items.filter(x => x.url.endsWith('#top')).length;
            const badTex = items.filter(x => /\\\\(?:text|frac|times|le|ge)\\{/.test(x.summary) || /p p p/.test(x.summary)).length;
            return {badHref, badTex};
        }""")
        if radar_check["badHref"] or radar_check["badTex"]:
            errors.append(f"[Mistake Radar Quality] {radar_check}")

        # Mastery checkbox persistence
        page.click('.doc-tile[data-slug="L07"] input[type="checkbox"]')
        if "1 / 29" not in (page.text_content(".js-mastery-count") or ""):
            errors.append("[Mastery] Checkbox did not increment mastery count to 1 / 29")

        # Screenshot cockpit (Light - top hero)
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=str(SCRATCH_DIR / "test_cockpit_light.png"), full_page=False)

        # 3b. Global Search Ctrl+K + Enter navigation
        page.keyboard.press("Control+k")
        if not page.evaluate("() => document.getElementById('search-backdrop').classList.contains('open')"):
            errors.append("[Search] Ctrl+K did not open search modal")
        page.fill("#search-input", "2020 Q46")
        page.wait_for_timeout(80)
        res_count = page.locator("#search-results .search-item").count()
        if res_count == 0:
            errors.append("[Search] Searching '2020 Q46' returned 0 results")
        page.keyboard.press("Enter")
        page.wait_for_url("**/L08.html**", timeout=5000)
        page.wait_for_load_state("load")
        if "L08.html" not in page.url:
            errors.append(f"[Search Enter] Expected navigation to L08.html, got {page.url}")

        # 3c. Active Recall & Blindspot Filter on L07
        page.goto(f"{base_url}/L07.html", wait_until="load")
        page.screenshot(path=str(SCRATCH_DIR / "test_L07_light.png"), full_page=False)
        # Check persisted mastery on L07
        if "✓" not in (page.text_content("#btn-toggle-mastery") or ""):
            errors.append("[Mastery Persist] L07 mastery did not persist across navigation")

        # Click q-pill triggers search
        page.locator(".q-pill").first.click()
        if not page.evaluate("() => document.getElementById('search-backdrop').classList.contains('open')"):
            errors.append("[Q-Pill] Clicking .q-pill did not open search modal")
        page.keyboard.press("Escape")

        # Font & width settings check
        page.click("#btn-settings")
        page.click('[data-set-font="17.5px"]')
        page.click('[data-set-width="1140px"]')
        if page.evaluate("() => document.documentElement.style.getPropertyValue('--reader-font-size')") != "17.5px":
            errors.append("[Settings] Font size setting did not apply")
        page.click('[data-set-font="16px"]')
        page.click('[data-set-width="880px"]')
        page.keyboard.press("Escape")

        # Toggle Recall Mode
        page.click("#btn-toggle-recall")
        if not page.evaluate("() => document.body.classList.contains('recall-mode')"):
            errors.append("[Recall] Recall mode toggle failed")
        cloaks = page.locator(".recall-cloak").count()
        if cloaks < 10:
            errors.append(f"[Recall] Expected >=10 recall cloaks on L07, got {cloaks}")
        # Reveal one cloak
        page.locator(".recall-cloak").first.click()
        if not page.evaluate("() => document.querySelector('.recall-cloak').classList.contains('revealed')"):
            errors.append("[Recall] Clicking cloak did not reveal answer")
        # Reveal all & hide all
        page.click("#btn-recall-reveal-all")
        if page.locator(".recall-cloak:not(.revealed)").count() != 0:
            errors.append("[Recall] Reveal-all missed some cloaks")
        page.click("#btn-recall-hide-all")
        if page.locator(".recall-cloak.revealed").count() != 0:
            errors.append("[Recall] Hide-all failed")
        page.click("#btn-toggle-recall")  # turn off

        # Toggle Blindspot Filter
        page.click("#btn-toggle-blindspots")
        if not page.evaluate("() => document.body.classList.contains('filter-blindspots')"):
            errors.append("[Filter] Blindspot filter toggle failed")
        dimmed = page.locator(".filter-dimmed").count()
        if dimmed == 0:
            errors.append("[Filter] Expected non-blindspot blocks to be dimmed/hidden")
        page.click("#btn-reset-filter")
        if page.evaluate("() => document.body.classList.contains('filter-blindspots')"):
            errors.append("[Filter] Reset button did not clear filter")

        # 3d. Themes (Dark & Sepia) + Screenshots
        page.click('[data-set-theme="dark"]')
        if page.evaluate("() => document.documentElement.getAttribute('data-theme')") != "dark":
            errors.append("[Theme] Dark theme failed to apply")
        page.goto(f"{base_url}/L14.html", wait_until="load")
        # Verify dark theme persisted & dark mermaid svg is displayed
        mmd_dark_visible = page.evaluate("""() => {
            const el = document.querySelector('.mmd-svg-dark');
            return el && getComputedStyle(el).display !== 'none';
        }""")
        if not mmd_dark_visible:
            errors.append("[Mermaid Dark] Dark Mermaid SVG is hidden in dark theme")
        page.screenshot(path=str(SCRATCH_DIR / "test_L14_dark.png"), full_page=False)

        # Test Mermaid Source Toggle, Mermaid Lightbox Zoom (must have >100px rendered SVG!) & SVG Lightbox Zoom
        page.click(".mermaid-card .js-toggle-mmd-src")
        if not page.evaluate("() => document.querySelector('.mermaid-card').classList.contains('show-src')"):
            errors.append("[Mermaid Src] Source toggle failed")
        page.click(".mermaid-card .js-toggle-mmd-src")
        page.click(".mermaid-card .js-zoom-mmd")
        mmd_lb_rect = page.evaluate("""() => {
            const svg = document.querySelector('#lightbox-inner svg');
            if (!svg) return null;
            const r = svg.getBoundingClientRect();
            return {w: r.width, h: r.height};
        }""")
        if not mmd_lb_rect or mmd_lb_rect["w"] < 100 or mmd_lb_rect["h"] < 100:
            errors.append(f"[Mermaid Lightbox] Mermaid SVG collapsed or empty in lightbox: {mmd_lb_rect}")
        page.keyboard.press("Escape")
        page.click(".diagram-figure .js-zoom-fig")
        if not page.evaluate("() => document.getElementById('lightbox').classList.contains('open')"):
            errors.append("[Lightbox] Lightbox did not open")
        page.click("#lb-zoom-in")
        if page.text_content("#lightbox-zoom-label") == "100%":
            errors.append("[Lightbox] Zoom in did not update scale")
        page.keyboard.press("Escape")
        if page.evaluate("() => document.getElementById('lightbox').classList.contains('open')"):
            errors.append("[Lightbox] Esc did not close lightbox")

        # Sepia theme check + screenshot
        page.click('[data-set-theme="sepia"]')
        page.goto(f"{base_url}/L01-P1.html", wait_until="load")
        code_bg = page.evaluate("""() => {
            const c = document.querySelector('.code-card pre code');
            return c ? getComputedStyle(c).backgroundColor : 'none';
        }""")
        if code_bg not in ("rgba(0, 0, 0, 0)", "transparent"):
            errors.append(f"[Code Card CSS] Expected transparent pre code bg, got {code_bg}")
        page.screenshot(path=str(SCRATCH_DIR / "test_L01P1_sepia.png"), full_page=False)

        # Bookmarks & Code Copy check on L01-P1
        page.locator(".bm-btn").first.click()
        if page.text_content(".js-bm-count") != "1":
            errors.append("[Bookmark] Bookmark count did not update to 1")

        # 3e. Math-Review Mistake Cards Interactive Suite (L06 Lightbox/Unfold/Filter/Check + L13 Dark)
        page.click('[data-set-theme="light"]')
        page.goto(f"{base_url}/L06.html#sec-mistakes", wait_until="load")
        page.wait_for_timeout(120)
        q_cnt = page.locator("#mistake-cards-list .q-card").count()
        if q_cnt < 5:
            errors.append(f"[Mistake Cards] Expected >=5 cards on L06, got {q_cnt}")
        if page.locator("#mistake-cards-list details.fold-panel[open]").count() != 0:
            errors.append("[Mistake Cards] Some fold-panel defaulted to open before blind solve")
        page.locator("#sec-mistakes-wrap").scroll_into_view_if_needed()
        page.screenshot(path=str(SCRATCH_DIR / "test_mistakes_L06_collapsed.png"), full_page=False)

        # Unfold all & screenshot expanded
        page.click("#btn-unfold-all-mistakes")
        if page.locator("#mistake-cards-list details.fold-panel[open]").count() != q_cnt:
            errors.append("[Mistake Cards] Unfold-all did not open every card")
        page.locator("#mistake-cards-list .q-card").first.locator("details.fold-panel").scroll_into_view_if_needed()
        page.screenshot(path=str(SCRATCH_DIR / "test_mistakes_L06_expanded.png"), full_page=False)

        # Fold all back
        page.click("#btn-fold-all-mistakes")
        if page.locator("#mistake-cards-list details.fold-panel[open]").count() != 0:
            errors.append("[Mistake Cards] Fold-all did not close every card")

        # Mark first card done, verify counter & undone filter & persistence across reload & cockpit
        first_cb = page.locator("#mistake-cards-list .q-card input.q-check").first
        first_cb.check()
        if page.text_content(".js-lec-mistake-done") != "1":
            errors.append("[Mistake Check] Lecture done counter did not increment to 1")
        page.click('[data-mfilter="undone"]')
        vis_undone = page.locator("#mistake-cards-list .q-card:not(.hidden-by-filter)").count()
        if vis_undone != q_cnt - 1:
            errors.append(f"[Mistake Filter] Undone filter expected {q_cnt - 1}, got {vis_undone}")
        page.click('[data-mfilter="all"]')

        page.reload(wait_until="load")
        if page.text_content(".js-lec-mistake-done") != "1":
            errors.append("[Mistake Persist] Checked mistake state did not persist across reload")

        # Test Lightbox on an extracted exam diagram inside mistake card
        if page.locator(".mistake-fig .js-zoom-fig").count() > 0:
            page.locator(".mistake-fig .js-zoom-fig").first.click()
            if not page.evaluate("() => document.getElementById('lightbox').classList.contains('open')"):
                errors.append("[Mistake Lightbox] Clicking .mistake-fig zoom did not open lightbox")
            page.keyboard.press("Escape")

        # Check Dark Theme on L13 mistakes (incl daily #001 & 2024 Q47 diagram)
        page.click('[data-set-theme="dark"]')
        page.goto(f"{base_url}/L13.html#sec-mistakes", wait_until="load")
        page.locator("#mistake-408-DAILY-001").scroll_into_view_if_needed()
        page.screenshot(path=str(SCRATCH_DIR / "test_mistakes_L13_dark.png"), full_page=False)
        page.click('[data-set-theme="light"]')

        # Verify global mistake done counter on index.html
        page.goto(f"{base_url}/index.html", wait_until="load")
        if not (page.text_content(".js-mistake-total-done") or "").startswith("1 / "):
            errors.append(f"[Mistake Cockpit] Expected '1 / ...', got {page.text_content('.js-mistake-total-done')!r}")

        # 4. Also test file:// opening directly (offline double-click scenario!)
        print("[Browser Audit] Testing direct file:/// opening...")
        file_url = (WEB_DIR / "index.html").as_uri()
        page.goto(file_url, wait_until="load")
        if page.locator(".doc-tile").count() != 29:
            errors.append("[file://] Direct file:// open did not render 29 doc tiles")
        page.keyboard.press("Control+k")
        page.fill("#search-input", "VIPT")
        page.wait_for_timeout(80)
        if page.locator("#search-results .search-item").count() == 0:
            errors.append("[file:// Search] Search failed under file:// protocol")

        if console_errs:
            errors.extend([f"[Console Error] {e}" for e in console_errs])
        if page_errs:
            errors.extend([f"[Page Error] {e}" for e in page_errs])
        if failed_reqs:
            errors.extend([f"[Failed Request] {e}" for e in failed_reqs])

        browser.close()

    httpd.shutdown()
    return errors


def main() -> None:
    static_errs = run_static_audit()
    print(f"[Static Audit] Found {len(static_errs)} static errors.")
    for e in static_errs[:20]:
        print("  STATIC ERR:", e)
    browser_errs = run_browser_tests()
    all_errs = static_errs + browser_errs

    print("\n================ TEST SUMMARY ================")
    print(f"Static errors : {len(static_errs)}")
    print(f"Browser errors: {len(browser_errs)}")
    for e in all_errs[:50]:
        print("  ERROR:", e)
    if len(all_errs) > 50:
        print(f"  ... and {len(all_errs) - 50} more errors")
    if all_errs:
        raise SystemExit(1)
    print("ALL TESTS PASSED WITH ZERO ERRORS!")


if __name__ == "__main__":
    main()
