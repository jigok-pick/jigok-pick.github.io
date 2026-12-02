"""Preview keep-all typography fix on the live page before deploying."""
import json
from playwright.sync_api import sync_playwright

URL = "https://seosan-pick.github.io/"
out = {}

RULE = "body{word-break:keep-all;overflow-wrap:break-word}"

with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w, h, name in ((390, 844, "preview-mobile-390"), (320, 700, "preview-mobile-320")):
        ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, is_mobile=True,
                            has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
        p = ctx.new_page()
        p.goto(URL, wait_until="networkidle")
        p.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        p.wait_for_timeout(500)
        before = p.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        p.add_style_tag(content=RULE)
        p.wait_for_timeout(400)
        after = p.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        p.screenshot(path=f"/workspace/downloads/{name}.png")
        out[name] = {"hscroll_before": before, "hscroll_after": after}
        ctx.close()
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=2))
