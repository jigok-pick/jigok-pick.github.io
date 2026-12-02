#!/usr/bin/env python3
"""2차 수집: 심야·포차·카페·기타 상권 보강."""
import json, os, subprocess, time, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "data", "raw-food")

QUERIES = [
    "서산 심야 식당",
    "서산 늦게까지 하는 술집",
    "서산 야식",
    "서산 포장마차",
    "서산 동문동 술집",
    "서산 성연 술집",
    "서산 호프집",
    "서산 이자카야",
    "해미 맛집",
    "대산 맛집",
    "서산 칼국수",
    "서산 돈까스",
    "서산 베이커리카페",
    "서산 브런치",
    "서산 국수",
    "서산 닭갈비",
    "서산 24시간 식당",
    "서산 해장국",
    "서산 등갈비",
    "서산 오리",
    "서산 보쌈",
    "서산 케이크",
]


def slug(q):
    return "b2_" + re.sub(r"[^0-9A-Za-z가-힣]+", "_", q)


def main():
    for q in QUERIES:
        path = os.path.join(OUT, slug(q) + ".json")
        if os.path.exists(path) and os.path.getsize(path) > 100:
            print("skip", q); continue
        try:
            r = subprocess.run(["maps", "places", q, "--country", "KR", "--limit", "5"],
                               capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            print("timeout", q); continue
        if r.returncode != 0:
            print("fail", q, r.stderr[:150]); continue
        try:
            d = json.loads(r.stdout)
        except Exception as e:
            print("badjson", q, e); continue
        d["_query"] = q
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        print("ok", q, len(d.get("data", {}).get("places", [])))
        time.sleep(0.7)

    # 이름 지정 조회: 영업시간이 비어 있는 주요 심야 후보 보강
    NAMED = [
        "대동집 서산 호수공원", "야오야 이자카야", "보물섬실내포차", "친구실내포차",
        "길손호프 서산", "대경호프 서산", "호프치킨소담", "술집호프 서산",
        "삽교할머니곱창", "삽교신창집 서산", "공룡닭발", "닭발천국 서산",
        "0촌불닭발", "엄청난닭발", "읍성분식", "서산치킨", "BHC치킨 서산",
        "페리카나 서산부영", "부여통닭 서산", "24시양평해장국", "양평해장국 서산",
        "홍능감자탕", "서산잠실감자탕", "서산수육국밥", "춘천막국수 서산 성연",
        "포아이니 서산", "가장맛있는족발 서산예천", "놀란곱창", "삼정곱창",
    ]
    for q in NAMED:
        path = os.path.join(OUT, slug(q) + ".json")
        if os.path.exists(path) and os.path.getsize(path) > 100:
            print("skip", q); continue
        try:
            r = subprocess.run(["maps", "places", q, "--country", "KR", "--limit", "2"],
                               capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            print("timeout", q); continue
        if r.returncode != 0:
            print("fail", q, r.stderr[:150]); continue
        try:
            d = json.loads(r.stdout)
        except Exception as e:
            print("badjson", q, e); continue
        d["_query"] = q
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        n = len(d.get("data", {}).get("places", []))
        h = sum(1 for p in d["data"]["places"] if p.get("hours"))
        print("named", q, n, "hours:", h)
        time.sleep(0.7)


if __name__ == "__main__":
    main()
