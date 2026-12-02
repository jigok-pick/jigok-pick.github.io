#!/usr/bin/env python3
"""정적 검사: 데이터 형식, 중복 id, 링크 도메인, 필수 파일."""
import json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors, warnings = [], []


def load(name):
    with open(os.path.join(BASE, "data", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


places = load("places")["items"]
deals = load("deals")
news = load("news")
meta = load("meta")

ids = set()
for p in places:
    for k in ("id", "name", "cat", "region", "addr", "lat", "lng"):
        if not p.get(k):
            errors.append(f"{p.get('name', '?')}: {k} 없음")
    if p["id"] in ids:
        errors.append(f"중복 id: {p['id']}")
    ids.add(p["id"])
    if p["cat"] not in ("food", "cafe", "bar", "medical", "pharmacy", "mart", "kids", "nature", "life"):
        errors.append(f"{p['name']}: 알 수 없는 cat {p['cat']}")
    if p["cat"] in ("food", "cafe", "bar") and not p.get("phone"):
        errors.append(f"{p['name']}: 식당·카페·술집은 전화번호 필요")
    if p.get("hours"):
        for d in ("mon", "tue", "wed", "thu", "fri", "sat", "sun"):
            v = (p.get("hours") or {}).get(d)
            if v and len(v) >= 2 and v[0] == v[1]:
                warnings.append(f"{p['name']}: {d} 오픈과 마감이 같음")
    if p["region"] not in ("city", "seongyeon", "outer"):
        errors.append(f"{p['name']}: 알 수 없는 region {p['region']}")
    h = p.get("hours")
    if h:
        for d in ("mon", "tue", "wed", "thu", "fri", "sat", "sun"):
            v = h.get(d)
            if v is None:
                errors.append(f"{p['name']}: {d} 시간 없음")
                continue
            if v and (len(v) not in (2, 4) or not re.fullmatch(r"\d{2}:\d{2}", v[0]) or not re.fullmatch(r"\d{2}:\d{2}", v[1])):
                errors.append(f"{p['name']}: {d} 형식 오류 {v}")
    if p.get("map") and not p["map"].startswith("http"):
        warnings.append(f"{p['name']}: 지도 링크가 http로 시작하지 않음")

for key in ("disclosure", "priceNote", "updated", "items"):
    if not deals.get(key):
        errors.append(f"deals.{key} 없음")
for it in deals["items"]:
    if not re.match(r"^https://link\.coupang\.com/a/", it["link"]):
        errors.append(f"{it['name']}: 쿠팡 파트너스 링크 아님 {it['link']}")
    if it["price"] >= it["original"]:
        errors.append(f"{it['name']}: 할인가가 정가보다 큼")
    pct = round((1 - it["price"] / it["original"]) * 100)
    if abs(pct - it["discount"]) > 2:
        warnings.append(f"{it['name']}: 표기 할인율 {it['discount']}% vs 계산 {pct}%")

for n in news["items"]:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", n.get("date", "")):
        errors.append(f"소식 날짜 형식: {n.get('title')}")
    for k in ("link", "link2"):
        if n.get(k) and not n[k].startswith("http"):
            errors.append(f"{n['title']}: {k} 형식 오류")

for f in ("index.html", "css/style.css", "js/app.js", "manifest.json", "assets/hero.jpg",
          "assets/og.jpg", "assets/icon-192.png", "assets/icon-512.png", "assets/icon-180.png"):
    if not os.path.exists(os.path.join(BASE, f)):
        errors.append(f"필수 파일 없음: {f}")

# index.html 이 참조하는 로컬 파일 확인
html = open(os.path.join(BASE, "index.html"), encoding="utf-8").read()
for ref in re.findall(r'(?:href|src)="([^"#:]+)"', html):
    if ref.startswith("http"):
        continue
    ref = ref.split("?")[0]
    if not os.path.exists(os.path.join(BASE, ref)):
        errors.append(f"index.html 참조 파일 없음: {ref}")

print(f"장소 {len(places)}곳 · 특가 {len(deals['items'])}건 · 소식 {len(news['items'])}건")
for w in warnings:
    print("WARN", w)
for e in errors:
    print("ERROR", e)
print("OK" if not errors else f"{len(errors)}개 오류")
sys.exit(1 if errors else 0)
