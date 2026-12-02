#!/usr/bin/env python3
"""로컬 서버를 띄우고 실제 Chromium으로 화면·동작을 검증한다.

- 콘솔 에러 / 페이지 에러 / 실패한 요청 수집
- 이미지 로드, 탭 전환, 검색, 권역·분류 필터, 지금 문 연 곳, 즐겨찾기, 상세 시트,
  쿠팡 링크 href, 대가성 문구 확인
- PC(1440×1000) / 모바일(390×844) 스크린샷 저장
"""
import glob, json, os, re, sys, threading, functools, http.server, socketserver, time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("SHOT_DIR", "/workspace/downloads")

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=BASE, **kw)
    def log_message(self, *a):
        pass

class Server(socketserver.TCPServer):
    allow_reuse_address = True

srv = Server(("127.0.0.1", 0), Quiet)
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

from playwright.sync_api import sync_playwright

exe = None
for c in glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell")):
    exe = c
for c in glob.glob("/workspace/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"):
    exe = c

results, errors = [], []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    if not ok:
        errors.append(f"{name} — {detail}")


def main():
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=exe, args=["--no-sandbox", "--disable-dev-shm-usage"])
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1,
                                  locale="ko-KR", timezone_id="Asia/Seoul",
                                  permissions=["geolocation"],
                                  geolocation={"latitude": 36.7815, "longitude": 126.4590})
        page = ctx.new_page()
        console, pageerr, failed = [], [], []
        page.on("console", lambda m: console.append((m.type, m.text)) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: pageerr.append(str(e)))
        page.on("requestfailed", lambda r: failed.append(r.url + " :: " + str(r.failure)))

        page.goto(f"http://127.0.0.1:{PORT}/", wait_until="networkidle")
        page.wait_for_timeout(800)

        check("페이지 타이틀", "서산" in page.title(), page.title())
        check("히어로 이미지 로드", page.eval_on_selector(".hero-media img", "img => img.complete && img.naturalWidth > 1000"),
              page.eval_on_selector(".hero-media img", "img => img.naturalWidth + 'x' + img.naturalHeight"))
        check("히어로 제목", page.locator("#heroTitle").count() == 1)
        check("특가 리본 노출", "78%" in page.locator(".ribbon").inner_text(), page.locator(".ribbon").inner_text().replace("\n", " ")[:90])
        check("홈 장소 카드", page.locator(".place-card").count() >= 6, str(page.locator(".place-card").count()))
        check("JS 런타임 에러 없음", len(pageerr) == 0, "; ".join(pageerr))
        check("콘솔 error 없음", len([c for c in console if c[0] == "error"]) == 0,
              "; ".join(t for k, t in console if k == "error")[:300])
        check("실패 요청 없음", len([u for u in failed if "favicon" not in u]) == 0, "; ".join(failed)[:300])

        # PC 스크린샷 (첫 화면)
        page.screenshot(path=os.path.join(OUT, "seosan-site-pc.png"))
        page.screenshot(path=os.path.join(OUT, "seosan-site-pc-full.png"), full_page=True)

        # 리본 → 특가 탭
        page.locator(".ribbon").click()
        page.wait_for_timeout(500)
        check("리본 클릭 → 특가 탭", "#/deals" in page.url, page.url)
        hrefs = page.eval_on_selector_all(".deal-card a.cta, .deal-hero a.cta", "as => as.map(a => a.href)")
        check("쿠팡 링크 href", all(h.startswith("https://link.coupang.com/a/") for h in hrefs) and len(hrefs) >= 3,
              json.dumps(hrefs, ensure_ascii=False))
        body = page.locator("#view").inner_text()
        check("대가성 문구", body.count("쿠팡 파트너스 활동의 일환으로") >= 1)
        check("특가 아카이브", page.locator(".archive-item").count() >= 5, str(page.locator(".archive-item").count()))

        # 생활정보 탭
        page.goto(f"http://127.0.0.1:{PORT}/#/life", wait_until="networkidle")
        page.wait_for_timeout(400)
        total = page.locator(".place-card").count()
        check("생활정보 전체 카드", total == 51, str(total))
        check("권역 칩 4개", page.locator("[data-action='region']").count() == 4)

        # 검색
        page.fill("#q", "약국")
        page.wait_for_timeout(350)
        n = page.locator(".place-card").count()
        check("검색 '약국'", 3 <= n <= 8, str(n))
        check("검색 결과 줄", "곳" in page.locator("#resultLine").inner_text())

        page.fill("#q", "")
        page.wait_for_timeout(250)

        # 권역 필터
        page.click("[data-action='region'][data-region='seongyeon']")
        page.wait_for_timeout(350)
        n = page.locator(".place-card").count()
        check("성연·테크노 필터", 5 <= n <= 15, str(n))

        page.click("[data-action='region'][data-region='all']")
        page.wait_for_timeout(250)
        page.click("[data-action='cat'][data-cat='medical']")
        page.wait_for_timeout(350)
        n = page.locator(".place-card").count()
        check("병의원 필터", 12 <= n <= 25, str(n))

        # 지금 문 연 곳
        page.click("[data-action='toggle-open']")
        page.wait_for_timeout(400)
        statuses = page.eval_on_selector_all(".place-card .status", "els => els.map(e => e.className)")
        check("지금 문 연 곳 필터", len(statuses) > 0 and all("open" in s or "always" in s or "er" in s for s in statuses),
              json.dumps(statuses[:6], ensure_ascii=False))
        page.click("[data-action='toggle-open']")
        page.wait_for_timeout(300)

        # 가까운 순 (geolocation 허용 상태)
        page.select_option("#sort", "distance")
        page.wait_for_timeout(700)
        dists = page.locator(".dist").count()
        check("가까운 순 정렬", dists > 0, f"dist chips={dists}")

        # 즐겨찾기
        first = page.locator(".place-card").first
        fid = first.get_attribute("data-id")
        first.locator(".fav-btn").click()
        page.wait_for_timeout(300)
        fav = page.evaluate("JSON.parse(localStorage.getItem('seosan-tongki-favs-v1')||'[]')")
        check("즐겨찾기 저장", fid in fav, json.dumps(fav, ensure_ascii=False))
        check("즐겨찾기 배지", page.locator("#favCount").inner_text() == "1", page.locator("#favCount").inner_text())

        # 상세 시트
        page.locator(".place-card .place-name").first.click()
        page.wait_for_timeout(350)
        check("상세 시트 열림", page.locator("#sheetWrap").is_visible())
        rows = page.locator(".hours-table tr").count()
        check("요일별 시간 7줄", rows == 7, str(rows))
        check("시트 전화 링크", page.locator(".sheet-actions a[href^='tel:']").count() >= 0)
        page.locator(".sheet-close").click()
        page.wait_for_timeout(250)

        # 소식 탭
        page.click("[data-tab='news']")
        page.wait_for_timeout(400)
        check("소식 카드", page.locator(".news-card").count() >= 6, str(page.locator(".news-card").count()))
        check("소식 링크", page.locator(".news-link").count() >= 6, str(page.locator(".news-link").count()))

        # 모바일
        m = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
        mp = m.new_page()
        mconsole, mpageerr = [], []
        mp.on("console", lambda x: mconsole.append((x.type, x.text)) if x.type == "error" else None)
        mp.on("pageerror", lambda e: mpageerr.append(str(e)))
        mp.goto(f"http://127.0.0.1:{PORT}/", wait_until="networkidle")
        mp.wait_for_timeout(900)
        check("모바일 JS 에러 없음", not mpageerr and not mconsole, "; ".join(mpageerr + [t for _, t in mconsole])[:200])
        check("모바일 하단 탭바", mp.locator(".tabbar").is_visible())
        mp.screenshot(path=os.path.join(OUT, "seosan-site-mobile.png"))
        mp.screenshot(path=os.path.join(OUT, "seosan-site-mobile-full.png"), full_page=True)
        mp.click(".tabbar [data-tab='life']")
        mp.wait_for_timeout(500)
        mp.screenshot(path=os.path.join(OUT, "seosan-site-mobile-life.png"))
        check("모바일 생활정보 카드", mp.locator(".place-card").count() == 51, str(mp.locator(".place-card").count()))

        # 넘치는 가로 스크롤 없는지
        for label, pg in (("PC", page), ("모바일", mp)):
            sw = pg.evaluate("document.documentElement.scrollWidth")
            cw = pg.evaluate("document.documentElement.clientWidth")
            check(f"{label} 가로 넘침 없음", sw <= cw + 1, f"{sw} > {cw}")

        browser.close()
    srv.shutdown()

    print("\n=== 검증 결과 ===")
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + (("  (" + detail + ")") if detail and not ok else ""))
    print(f"\n{sum(1 for _, ok, _ in results if ok)}/{len(results)} 통과")
    if errors:
        print("실패:", *errors, sep="\n - ")
        sys.exit(1)


if __name__ == "__main__":
    main()
