"""Live verification of https://seosan-pick.github.io/ with real Chromium.

Checks console errors, page errors, failed requests, broken images,
Coupang link hrefs, open-now filter count and tab navigation.
Saves PC (1440x900) and mobile (390x844) screenshots into downloads/.
"""
import json
import sys
from playwright.sync_api import sync_playwright

URL = "https://seosan-pick.github.io/"
OUT = "/workspace/downloads"
report = {}


def attach(page, errors, pageerrors, failed):
    page.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: pageerrors.append(str(e)))
    page.on("requestfailed", lambda r: failed.append(f"{r.url} :: {r.failure}"))
    page.on("response", lambda r: failed.append(f"HTTP {r.status} {r.url}") if r.status >= 400 else None)


def run(pw):
    browser = pw.chromium.launch()

    # ---------- PC ----------
    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul")
    page = ctx.new_page()
    errors, pageerrors, failed = [], [], []
    attach(page, errors, pageerrors, failed)
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(1200)

    pc = {}
    pc["title"] = page.title()
    pc["h1"] = page.locator("h1").first.inner_text().replace("\n", " ")
    pc["deal_links"] = page.eval_on_selector_all(
        'a[href*="coupang.com"]', "els => els.map(e => ({href: e.href, text: e.textContent.trim()}))"
    )
    pc["images"] = page.eval_on_selector_all(
        "img", "els => els.map(e => ({src: e.currentSrc.split('/').pop(), w: e.naturalWidth, h: e.naturalHeight}))"
    )
    pc["partner_note"] = page.locator("text=쿠팡 파트너스 활동의 일환으로").count()
    pc["open_now_badge"] = page.locator('button:has-text("지금 영업")').first.inner_text().replace("\n", " ")
    # tab navigation
    for label, sel in (("특가", "#/deals"), ("소식", "#/news"), ("생활정보", "#/life")):
        page.click(f'nav[aria-label="주요 메뉴"] a:has-text("{label}")')
        page.wait_for_timeout(500)
        pc[f"tab_{label}"] = {"hash": page.evaluate("location.hash"), "cards": page.locator("article").count()}
    page.click('nav[aria-label="주요 메뉴"] a:has-text("홈")')
    page.wait_for_timeout(800)
    page.screenshot(path=f"{OUT}/seosan-site-pc.png")
    pc["screenshot"] = f"{OUT}/seosan-site-pc.png"

    # search check
    page.click('nav[aria-label="주요 메뉴"] a:has-text("생활정보")')
    page.wait_for_timeout(400)
    page.fill('input[type="search"], input[aria-label*="검색"]', "소아")
    page.wait_for_timeout(500)
    pc["search_소아_cards"] = page.locator("article").count()
    page.fill('input[type="search"], input[aria-label*="검색"]', "")
    page.wait_for_timeout(400)
    page.click('button:has-text("지금 문 연 곳")')
    page.wait_for_timeout(500)
    pc["open_now_cards"] = page.locator("article").count()
    pc["console_errors"] = errors
    pc["page_errors"] = pageerrors
    pc["failed_requests"] = failed
    ctx.close()

    # ---------- Mobile ----------
    mctx = browser.new_context(
        viewport={"width": 390, "height": 844},
        device_scale_factor=2,
        is_mobile=True,
        has_touch=True,
        locale="ko-KR",
        timezone_id="Asia/Seoul",
        user_agent=(
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
            "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
        ),
    )
    mp = mctx.new_page()
    merrors, mpageerrors, mfailed = [], [], []
    attach(mp, merrors, mpageerrors, mfailed)
    mp.goto(URL, wait_until="networkidle")
    mp.wait_for_timeout(1200)
    mob = {}
    mob["hscroll"] = mp.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    mob["dock"] = mp.evaluate(
        """() => { const n = document.querySelector('nav[aria-label="주요 메뉴"]');
                   const r = n.getBoundingClientRect();
                   return {top: Math.round(r.top), left: Math.round(r.left), w: Math.round(r.width), h: Math.round(r.height)}; }"""
    )
    mob["hero_h"] = mp.evaluate("Math.round(document.querySelector('.hero').getBoundingClientRect().height)")
    mob["cards_visible"] = mp.locator("article").count()
    mp.screenshot(path=f"{OUT}/seosan-site-mobile.png")
    mob["screenshot"] = f"{OUT}/seosan-site-mobile.png"
    # scroll to bottom to confirm nothing hidden behind the dock
    mp.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    mp.wait_for_timeout(800)
    mp.screenshot(path=f"{OUT}/seosan-site-mobile-bottom.png")
    mob["footer_bottom_gap"] = mp.evaluate(
        """() => { const n = document.querySelector('nav[aria-label="주요 메뉴"]');
                   const f = document.querySelector('footer');
                   const nr = n.getBoundingClientRect(), fr = f.getBoundingClientRect();
                   return Math.round(nr.top - fr.bottom); }"""
    )
    mob["console_errors"] = merrors
    mob["page_errors"] = mpageerrors
    mob["failed_requests"] = mfailed
    mctx.close()
    browser.close()

    report["pc"] = pc
    report["mobile"] = mob


with sync_playwright() as pw:
    run(pw)

print(json.dumps(report, ensure_ascii=False, indent=2))
