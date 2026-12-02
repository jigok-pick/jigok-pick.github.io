#!/usr/bin/env python3
"""식당·카페·술집 후보를 maps places 로 모아 data/raw-food/*.json 에 저장한다."""
import json, os, subprocess, sys, time, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "data", "raw-food")
os.makedirs(OUT, exist_ok=True)

QUERIES = [
    "서산 호수공원 맛집",
    "서산 호수공원 카페",
    "서산 호수공원 술집",
    "서산 호수공원 이자카야",
    "서산 호수공원 고기집",
    "서산 동문동 맛집",
    "서산 동문동 곱창",
    "서산 동문동 닭발",
    "서산 실내포차",
    "서산 통닭",
    "서산 성연면 맛집",
    "서산 테크노밸리 식당",
    "서산 성연 삼겹살",
    "서산 시청 맛집",
    "서산 터미널 맛집",
    "서산 석남동 맛집",
    "서산 읍내동 맛집",
    "서산 24시 해장국",
    "서산 국밥",
    "서산 콩나물국밥",
    "서산 심야 술집",
    "서산 새벽 식당",
    "서산 카페",
    "서산 베이커리",
    "서산 횟집",
    "서산 분식",
    "서산 냉면",
    "서산 쌀국수",
    "서산 파스타",
    "서산 초밥",
    "서산 치킨",
    "서산 족발",
    "서산 감자탕",
    "서산 한정식",
    "서산 호프",
]

LIMIT = "5"


def slug(q):
    return re.sub(r"[^0-9A-Za-z가-힣]+", "_", q)


def main():
    seen_paths = []
    for q in QUERIES:
        path = os.path.join(OUT, slug(q) + ".json")
        seen_paths.append(path)
        if os.path.exists(path) and os.path.getsize(path) > 100:
            print("skip", q)
            continue
        try:
            r = subprocess.run(["maps", "places", q, "--country", "KR", "--limit", LIMIT],
                               capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            print("timeout", q)
            continue
        if r.returncode != 0:
            print("fail", q, r.stderr[:200])
            continue
        try:
            d = json.loads(r.stdout)
        except Exception as e:
            print("badjson", q, e)
            continue
        d["_query"] = q
        with open(path, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        n = len(d.get("data", {}).get("places", []))
        print("ok", q, n)
        time.sleep(0.7)
    print("done")


if __name__ == "__main__":
    main()
