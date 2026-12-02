"""Second pass: geolocation sort, favourite persistence, hero banner click, tab detail counts."""
import json
from playwright.sync_api import sync_playwright

URL = "https://seosan-pick.github.io/"
out = {}

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(
        viewport={"width": 1440, "height": 900},
        locale="ko-KR",
        timezone_id="Asia/Seoul",
        geolocation={"latitude": 36.7816, "longitude": 126.4503},  # 서산시청 인근
        permissions=["geolocation"],
    )
    p = ctx.new_page()
    errs = []
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.on("console", lambda m: errs.append(f"{m.type}: {m.text}") if m.type == "error" else None)

    p.goto(URL, wait_until="networkidle")
    p.wait_for_timeout(800)

    # hero banner -> deals tab
    p.click('button[aria-label="오늘의 쿠팡 특가 보기"], a[aria-label*="오늘의 쿠팡 특가 보기"]')
    p.wait_for_timeout(700)
    out["banner_click_hash"] = p.evaluate("location.hash")

    # deals tab content
    out["deals_headings"] = p.eval_on_selector_all("h3", "els => els.map(e => e.textContent.trim())")
    out["archive_links"] = p.eval_on_selector_all(
        'a[href*="coupang.com"]', "els => els.map(e => e.getAttribute('href'))"
    )

    # news tab
    p.click('nav[aria-label="주요 메뉴"] a:has-text("소식")')
    p.wait_for_timeout(600)
    out["news_headings"] = p.eval_on_selector_all("h3", "els => els.map(e => e.textContent.trim())")
    out["news_links"] = p.eval_on_selector_all(
        "main a[target=_blank]", "els => els.map(e => e.href)"
    )

    # life tab: geolocation sort
    p.click('nav[aria-label="주요 메뉴"] a:has-text("생활정보")')
    p.wait_for_timeout(600)
    first_before = p.eval_on_selector_all("article h3", "els => els.map(e => e.textContent.trim()).slice(0,4)")
    p.select_option('select[aria-label="정렬 방식"]', label="📍 가까운 순")
    p.wait_for_timeout(2500)
    first_after = p.eval_on_selector_all("article h3", "els => els.map(e => e.textContent.trim()).slice(0,4)")
    out["sort_default_top4"] = first_before
    out["sort_near_top4"] = first_after
    out["sort_changed"] = first_before != first_after
    out["distances_shown"] = p.eval_on_selector_all(
        "article", "els => els.map(e => e.textContent.match(/\\d+(\\.\\d+)?km/)?.[0]).filter(Boolean).slice(0,6)"
    )

    # favourite persistence across reload
    p.select_option('select[aria-label="정렬 방식"]', label="추천순")
    p.wait_for_timeout(400)
    p.click('article button[aria-label$="즐겨찾기"]')
    p.wait_for_timeout(500)
    before = p.locator('button:has-text("★ 즐겨찾기")').first.inner_text().replace("\n", " ")
    p.reload(wait_until="networkidle")
    p.wait_for_timeout(800)
    p.click('nav[aria-label="주요 메뉴"] a:has-text("생활정보")')
    p.wait_for_timeout(700)
    after = p.locator('button:has-text("★ 즐겨찾기")').first.inner_text().replace("\n", " ")
    out["fav_badge_before_reload"] = before
    out["fav_badge_after_reload"] = after
    p.click('button:has-text("★ 즐겨찾기")')
    p.wait_for_timeout(500)
    out["fav_filter_cards"] = p.locator("article").count()

    out["console_or_page_errors"] = errs
    ctx.close()
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=2))
