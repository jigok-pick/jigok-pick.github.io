#!/usr/bin/env python3
"""서산 식당·카페·술집 데이터 빌더.

data/raw-food/*.json (maps places 수집 결과) + 카카오 역지오코딩 주소를 합쳐
data/places-food.json 을 만든다. 영업시간은 구글 지도에 표시된 요일별 시간을
그대로 옮기고, 자정을 넘기는 구간은 close < open 형태로 남긴다.
"""
import json, os, re, subprocess, sys
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
CACHE_PATH = os.path.join(DATA, "geo-cache.json")

DAY_EN = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
DAY_LABEL = {"mon": "Monday", "tue": "Tuesday", "wed": "Wednesday", "thu": "Thursday",
             "fri": "Friday", "sat": "Saturday", "sun": "Sunday"}
CHECK_DATE = "2026-12-02"


# ── 원본 후보 풀 ───────────────────────────────────────────────
def load_pool():
    pool = {}
    for fn in sorted(os.listdir(os.path.join(DATA, "raw-food"))):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(DATA, "raw-food", fn), encoding="utf-8") as f:
            d = json.load(f)
        for p in d.get("data", {}).get("places", []):
            cur = pool.setdefault(p["name"], p)
            if not cur.get("hours") and p.get("hours"):
                cur["hours"] = p["hours"]
            if not cur.get("phone") and p.get("phone"):
                cur["phone"] = p["phone"]
            if not cur.get("rating") and p.get("rating"):
                cur["rating"] = p["rating"]
                cur["rating_count"] = p.get("rating_count")
            if not cur.get("website") and p.get("website"):
                cur["website"] = p["website"]
    return pool


# ── 주소: 카카오 역지오코딩 (캐시) ─────────────────────────────
def load_cache():
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def geocode(lat, lng, cache):
    key = f"{lat:.5f},{lng:.5f}"
    if key in cache:
        return cache[key]
    try:
        r = subprocess.run(["maps", "geocode", key, "--country", "KR"],
                           capture_output=True, text=True, timeout=90)
        d = json.loads(r.stdout)
        addr = d.get("data", {}).get("address") or ""
    except Exception:
        addr = ""
    cache[key] = addr
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=1)
    return addr


# ── 영업시간 파싱 ──────────────────────────────────────────────
RANGE_RE = re.compile(
    r"(\d{1,2}:\d{2})\s*(AM|PM)?\s*[–-]\s*(\d{1,2}:\d{2})\s*(AM|PM)", re.I)


def _h24(t, mer):
    hh, mm = t.split(":")
    h = int(hh) % 12
    mm = int(mm)
    if mer and mer.upper() == "PM":
        h += 12
    return h * 60 + mm


def parse_range(text):
    """'11:00 AM – 3:00 PM' / '4:00 – 10:00 PM' → (open_min, close_min). close>open 이면 당일."""
    m = RANGE_RE.search(text)
    if not m:
        return None
    o_t, o_mer, c_t, c_mer = m.groups()
    c_mer = c_mer.upper()
    c = _h24(c_t, c_mer)
    if o_mer:
        o = _h24(o_t, o_mer.upper())
    else:
        # 시작 시각에 AM/PM 표기가 없으면 마감 표기를 빌려 추정
        h, mm = o_t.split(":")
        o = (int(h) % 12) * 60 + int(mm)
        if c_mer == "PM":
            cand = o + 12 * 60
            if cand <= c:
                o = cand
        elif o >= c and o - 12 * 60 >= 0:
            o = o - 12 * 60
    if c == 0 and o >= 12 * 60:      # 24:00 (자정) 표기
        c = 24 * 60
    if c < o and c == 0:
        c = 24 * 60
    if c <= o and c < 12 * 60 and o >= 12 * 60:
        c += 24 * 60
    return o, c


def fmt(m):
    h, mm = divmod(m % (24 * 60) if m >= 24 * 60 else m, 60)
    if m == 24 * 60:
        return "24:00"
    if m > 24 * 60:
        return f"{m // 60 - 24:02d}:{mm:02d}"
    return f"{h:02d}:{mm:02d}"


def parse_day(text):
    text = text.split(":", 1)[1].strip() if ":" in text else text
    if re.search(r"closed", text, re.I):
        return []
    if re.search(r"open 24 hours", text, re.I):
        return ["00:00", "24:00"]
    parts = [p for p in re.split(r",\s*(?=\d)", text) if p.strip()]
    rngs = [parse_range(p) for p in parts]
    rngs = [r for r in rngs if r]
    if not rngs:
        return None
    if len(rngs) == 1:
        o, c = rngs[0]
        return [fmt(o), fmt(c)]
    o1, c1 = rngs[0]
    o2, c2 = rngs[1]
    return [fmt(o1), fmt(c2), fmt(c1), fmt(o2)]


def parse_hours(raw):
    if not raw:
        return None
    out = {}
    for d in DAY_EN:
        line = next((x for x in raw if x.startswith(DAY_LABEL[d])), None)
        if line is None:
            return None
        v = parse_day(line)
        if v is None:
            return None
        out[d] = v
    return out


def is_always(hours):
    return bool(hours) and all(v == ["00:00", "24:00"] for v in hours.values())


# ── 전화번호 정규화 ────────────────────────────────────────────
def norm_phone(p):
    if not p:
        return ""
    s = p.replace("+82", "0", 1).replace(" ", "").replace("(", "").replace(")", "")
    s = re.sub(r"[^0-9-]", "", s)
    if s.startswith("00"):
        s = "0" + s[2:]
    return s


# ── 지역 판정 ──────────────────────────────────────────────────
OUTER_MYEON = ("해미면", "대산읍", "인지면", "부석면", "음암면", "팔봉면", "고북면",
               "운산면", "지곡면", "성연면")


def region_of(addr):
    if "성연면" in addr:
        return "seongyeon"
    for m in OUTER_MYEON:
        if m in addr:
            return "outer" if m != "성연면" else "seongyeon"
    return "city"


def area_of(addr, name):
    for m, label in (("해미면", "해미"), ("대산읍", "대산"), ("성연면", "성연·테크노"),
                     ("인지면", "인지"), ("부석면", "부석"), ("음암면", "음암"),
                     ("팔봉면", "팔봉"), ("고북면", "고북"), ("운산면", "운산"),
                     ("수석동", "수석동"), ("석남동", "석남동"), ("예천동", "예천동"),
                     ("동문", "동문동"), ("읍내동", "읍내동"), ("잠홍동", "잠홍동"),
                     ("성남동", "성남동"), ("성림동", "성림동"), ("부춘동", "부춘동"),
                     ("부성동", "부성동")):
        if m in addr:
            return label
    if "호수공원" in addr:
        return "호수공원"
    return "서산 시내"


# ── 선택 목록 ─────────────────────────────────────────────────
# name: (cat, sub, desc, tags, pick, hoursNote)
SEL = {
    # ── 호수공원 상권 ──
    "소담촌 서산호수공원점": ("food", "한식당", "호수공원 5로 큰길가에 있는 한식당. 매일 11:00~22:00, 주차하기 좋은 자리에 있다.", ["호수공원", "가족모임", "주차"], True, ""),
    "온센 서산점": ("food", "일식당", "호수공원 4로, 점심 11:00~15:00·저녁 17:00~21:00 두 타임으로 연다.", ["호수공원", "점심"], False, ""),
    "스시다이와 서산점": ("food", "초밥", "호수공원 9로 초밥집. 11:30~22:30으로 늦게까지 한다.", ["호수공원", "초밥", "저녁"], False, ""),
    "박성진스시": ("food", "초밥", "호수공원 4로 작은 초밥집. 점심 11:30~13:30, 저녁 17:00~20:30, 일요일 휴무.", ["호수공원", "초밥", "점심"], False, ""),
    "뜨라또리아정": ("food", "이탈리안·파스타", "한마음16로 파스타집. 매일 11:00~23:00(일요일은 21:00까지), 목요일 휴무.", ["파스타", "데이트"], False, "목요일 휴무·재료 소진 시 일찍 닫을 수 있어요."),
    "가보": ("food", "식당", "호수공원 9로, 24시간 문을 여는 식당. 새벽에도 전화로 자리 확인이 된다.", ["호수공원", "24시간", "새벽"], True, ""),
    "제주고기네 서산예천점": ("food", "고깃집", "예천동 제주고기네. 11:00부터 22:30까지, 주말은 11:30에 연다.", ["고기", "가족모임"], False, ""),
    "카페노이": ("cafe", "카페", "호수공원 4로 카페. 매일 11:00~22:30.", ["호수공원", "카페", "데이트"], False, ""),
    "커피마마 서산호수공원점": ("cafe", "카페", "호수공원 9로 카페. 아침 9시부터 자정까지 열어 밤 산책 뒤에도 들를 수 있다.", ["호수공원", "카페", "심야영업"], False, ""),
    "이디야커피 서산호수공원점": ("cafe", "커피", "호수공원 9로 이디야. 10:00~22:30.", ["호수공원", "카페", "포장"], False, ""),
    "A Twosome Place": ("cafe", "커피·디저트", "호수공원 4로 투썸플레이스. 매일 10:00~22:00.", ["호수공원", "카페", "디저트"], False, ""),
    "512saloon 펍&바": ("bar", "펍·바", "예천 8로 펍. 저녁 7시에 열어 새벽 4시까지 한다. 서산에서 새벽 술자리를 찾을 때 먼저 볼 곳.", ["새벽", "심야영업", "펍"], True, "자리·영업 여부는 전화로 확인하는 게 확실해요."),
    "Saeng Macha": ("bar", "호프·주점", "호수공원 3로 호프집. 18:00~새벽 03:00.", ["호수공원", "새벽", "호프"], False, "", "생마차"),
    "우스비어": ("bar", "맥주·펍", "호수공원 12로 수제맥주집. 18:00~새벽 02:00.", ["호수공원", "심야영업", "맥주"], False, ""),
    "라스트춘선 서산호수공원점": ("bar", "이자카야", "호수공원 5로 이자카야. 매일 17:00~새벽 02:00.", ["호수공원", "이자카야", "심야영업"], True, ""),
    "느루집 서산 호수공원점": ("bar", "주점·안주", "호수공원 3로 주점. 화~금 16:00~24:00, 토·일 12:00~24:00, 월요일 휴무.", ["호수공원", "술자리", "심야영업"], False, "월요일 휴무. 재료 소진 시 일찍 닫아요."),
    "부원양꼬치": ("food", "양꼬치", "성연면 일람리 양꼬치집. 14:00~23:30.", ["성연·테크노", "양꼬치", "술자리"], False, ""),

    # ── 동문 먹자골목 ──
    "병천순대": ("food", "순대국·국밥", "동문동 순대국집. 아침 7:30부터 밤 9시까지. 해장으로도 든든하다.", ["동문 먹자골목", "국밥", "해장", "혼밥"], True, "재료 소진 시 일찍 닫을 수 있어요."),
    "시골순대": ("food", "순대·국밥", "율지11로 순대집. 08:00~21:00, 월요일 휴무.", ["동문 먹자골목", "국밥", "해장"], False, ""),
    "궁중칼국수": ("food", "칼국수", "동문동 칼국수 노포. 매일 09:30~17:00, 일찍 닫으니 점심에 가야 한다.", ["동문 먹자골목", "칼국수", "점심", "노포"], False, ""),
    "서산냉면": ("food", "냉면", "동문동 냉면집. 11:00~21:00.", ["동문 먹자골목", "냉면", "점심"], False, ""),
    "섬마을초밥동문점": ("food", "초밥", "동문동 초밥집. 매일 11:30~21:30.", ["동문 먹자골목", "초밥"], False, ""),
    "미카도스시 충남서산점": ("food", "초밥", "성림6로 초밥집. 점심 11:30~15:00, 저녁 16:00~21:20.", ["초밥", "점심", "저녁"], False, ""),
    "분식당 서하": ("food", "분식", "율지18로 분식집. 10:00~21:00, 화요일 휴무.", ["동문 먹자골목", "분식", "포장"], False, ""),
    "랜드홀분식": ("bar", "야식·분식", "읍내동 분식집. 저녁 5시에 열어 자정까지. 술 마신 뒤 라면·떡볶이 생각날 때.", ["야식", "분식", "심야영업"], False, "일요일은 낮에도 문을 열어요."),
    "닭장수후라이드": ("bar", "치킨", "읍내동 후라이드 치킨집. 11:00~21:30, 포장 주문이 빠르다.", ["야식", "치킨", "포장"], False, ""),
    "역전할머니맥주": ("bar", "호프·맥주", "동문동 생맥주집. 16:30~새벽 01:00. 안주와 함께 가볍게 한잔하기 좋다.", ["동문 먹자골목", "호프", "심야영업"], False, ""),
    "서산 빨간막창 곱창전문점": ("food", "곱창·막창", "율지7로 곱창집. 16:00~22:00, 일요일은 21:30까지.", ["동문 먹자골목", "곱창", "술자리"], False, ""),
    "저팔계": ("food", "고깃집", "학동9로 고깃집. 16:00~22:00, 일요일 휴무.", ["동문 먹자골목", "고기", "술자리"], False, ""),
    "두꺼비": ("food", "등갈비", "율지6로 등갈비집. 10:00~22:00, 월요일 휴무.", ["동문 먹자골목", "등갈비", "가족모임"], False, ""),
    "맛있게먹는날": ("food", "한식당", "동문동 한식당. 10:00~21:00, 월요일 휴무. 점심 손님이 많다.", ["동문 먹자골목", "한식", "점심"], False, ""),
    "칼국수집": ("food", "칼국수", "동문동 칼국수집. 11:00~21:30.", ["동문 먹자골목", "칼국수", "점심"], False, ""),
    "원할머니보쌈족발서산점": ("food", "보쌈·족발", "율지16로 보쌈족발. 10:50~22:00, 화요일 휴무.", ["보쌈", "족발", "포장"], False, ""),
    "서산보쌈족발": ("food", "보쌈·족발", "율지6로 보쌈·족발집. 11:00~22:00.", ["보쌈", "족발", "야식"], False, ""),
    "대왕족발": ("food", "족발", "읍내동 족발집. 12:00~22:00(금요일 23:00).", ["족발", "야식", "포장"], False, ""),

    # ── 시청 앞·석남동·읍내·터미널 ──
    "곤지암할매소머리국밥 서산시청점": ("food", "국밥", "양유정1로 소머리국밥. 평일 09:00~21:00, 주말은 14:00까지.", ["시청 앞", "국밥", "해장"], False, ""),
    "촌식당": ("food", "한식당", "잠동4길 한식당. 11:00~20:00, 일요일 휴무.", ["시청 앞", "한식", "점심"], False, ""),
    "들마루집": ("food", "한식당", "공림3길 한식당. 11:00~20:00, 일요일 휴무.", ["석남동", "한식", "가족모임"], False, ""),
    "건강한밥상 담음": ("food", "한식당", "부춘공원2로 한식당. 12:00~20:30.", ["부춘동", "한식", "가족모임"], False, ""),
    "뚱이네식당": ("food", "한식당", "읍내동 한식당. 11:00~21:30.", ["읍내동", "한식", "점심"], False, ""),
    "국수명가": ("food", "국수", "서산 시내 국수집. 10:00~20:00, 일요일 휴무.", ["국수", "점심"], False, ""),
    "서산불고기 백반의신": ("food", "불고기백반", "율지19길 불고기백반. 점심 11:30~15:30, 저녁 16:00~21:00.", ["한식", "점심", "저녁"], False, ""),
    "수담 퓨전한정식": ("food", "한정식", "예천동 퓨전한정식. 11:00~21:00, 상차림 손님 많은 곳.", ["한정식", "가족모임", "회식"], False, "상차림 준비 시간이 있어 전화 예약을 권해요."),
    "쪽갈비석쇠구이": ("food", "돼지갈비", "서산 시내 쪽갈비 숯불구이. 11:00~21:00.", ["고기", "술자리"], False, ""),
    "금호연탄갈비": ("food", "연탄갈비", "시내 연탄갈비집. 11:00~21:30.", ["고기", "가족모임"], False, ""),
    "닭이봉춘천닭갈비막국수읍내점": ("food", "닭갈비·막국수", "읍내동 닭갈비·막국수. 11:00~22:00.", ["닭갈비", "점심", "저녁"], False, ""),
    "삼형제감자탕": ("food", "감자탕", "읍내동 감자탕집. 11:00~21:30.", ["감자탕", "해장", "가족모임"], False, ""),
    "정다감 서산점": ("food", "한식당", "잠홍동 한식당. 07:00~23:50, 화요일 휴무. 아침 일찍부터 밤늦게까지.", ["심야영업", "한식", "해장"], False, ""),
    "터레스토랑": ("food", "양식", "수석동 양식당. 08:00~21:00.", ["수석동", "양식", "데이트"], False, ""),
    "준테이블": ("food", "양식·파스타", "공림1길 양식당. 10:00~21:00.", ["양식", "데이트"], False, ""),
    "카페클라체": ("cafe", "카페", "동문1동 카페. 09:00~22:00, 브런치 메뉴가 있다.", ["카페", "브런치", "데이트"], False, ""),
    "국수나무": ("food", "국수", "예천동 국수 프랜차이즈. 11:30~15:00, 17:00~20:30, 일요일 휴무.", ["국수", "점심"], False, ""),
    "수석골참숯오리구이": ("food", "오리구이", "수석동 참숯 오리구이. 10:00~22:00.", ["수석동", "오리", "가족모임"], False, ""),
    "오리사냥": ("food", "오리구이", "수석동 오리구이집. 평일 17:00~21:30, 주말은 낮부터.", ["수석동", "오리", "저녁"], False, ""),

    # ── 성연 테크노밸리 ──
    "가장맛있는족발 서산테크노벨리점": ("food", "족발", "성연3로 족발집. 11:00~21:00.", ["성연·테크노", "족발", "회식"], False, ""),
    "고반식당 서산테크노밸리점": ("food", "고깃집", "성연4로 고깃집. 16:00~23:00.", ["성연·테크노", "고기", "회식"], False, ""),
    "시골밥상 & 구구돈": ("food", "한식·고기", "성연면 평리 한식·고기집. 점심 10:30~14:00, 저녁 16:00~21:00.", ["성연·테크노", "한식", "회식"], False, ""),
    "제주 고기네": ("food", "고깃집", "성연면 제주고기네. 11:00~21:00.", ["성연·테크노", "고기", "회식"], False, ""),
    "양평해장국": ("food", "해장국", "성연면 성연2로, 24시간 해장국집. 새벽에 국물 한 그릇이 필요할 때.", ["성연·테크노", "24시간", "새벽", "해장"], True, "24시간으로 표시되지만 밥이 떨어지면 잠시 쉬기도 해요."),
    "꼬치의품격 서산성연점": ("bar", "꼬치·이자카야", "성연면 오사리 꼬치구이집. 16:00~새벽 01:00.", ["성연·테크노", "꼬치", "심야영업", "회식"], False, ""),

    # ── 해미·대산·기타 ──
    "김추일수제돈까스 해미읍성점": ("food", "돈까스", "해미읍성 앞 수제돈까스. 11:00~19:00.", ["해미", "돈까스", "가족모임"], False, "재료 소진 시 일찍 닫아요."),
    "양평해장국서산해미점": ("food", "해장국", "해미면 해장국집. 11:00~20:00.", ["해미", "해장"], False, ""),
    "브라질떡볶이얄개분식": ("food", "분식", "해미읍성 근처 분식집. 11:00~18:00.", ["해미", "분식", "포장"], False, ""),
    "BHC서산해미점": ("bar", "치킨", "해미면 치킨집. 수·목·금·토·일 14:00~22:30, 월·화는 09:00~17:00.", ["해미", "치킨", "야식"], False, "요일별 영업시간이 달라요."),
    "돼지우리": ("food", "고깃집", "대산읍 고깃집. 16:00~23:00.", ["대산", "고기", "술자리"], False, ""),
    "리즈덕오리마을": ("food", "오리", "대산읍 오리마을. 16:00~22:00, 토·일 휴무.", ["대산", "오리", "가족모임"], False, ""),
    "명지해물찜칼국수": ("food", "해물찜·칼국수", "대산읍 해물찜칼국수. 11:00~22:00, 월요일 휴무.", ["대산", "칼국수", "가족모임"], False, ""),
    "집으로식당": ("food", "한식당", "대산읍 한식당. 10:00~21:00.", ["대산", "한식", "점심"], False, ""),
    "미래수산식당": ("food", "해산물", "대산읍 수산식당. 평일 10:30~16:00. 일찍 닫으니 점심 전에.", ["대산", "해산물", "점심"], False, "재료 소진 시 일찍 닫아요."),
    "더참맛수육국밥대산점": ("food", "수육국밥", "대산읍 수육국밥. 09:30~15:00, 17:00~21:00, 토요일 휴무.", ["대산", "국밥", "해장"], False, ""),
    "카페 서산수": ("cafe", "카페", "대산읍 화곡리 카페. 평일 11:00~20:00, 주말은 22:00까지.", ["대산", "카페"], False, ""),
    "장수촌": ("food", "오리·한식", "음암면 장수촌. 11:00~21:00.", ["음암", "오리", "가족모임"], False, ""),
    "서산횟집": ("food", "횟집", "부석면 간월도 근처 횟집. 11:00~22:00.", ["부석", "횟집", "가족모임"], False, "계절·재료에 따라 영업시간이 달라질 수 있어요."),
    "큰마을영양굴밥": ("food", "굴밥·한식", "부석면 영양굴밥집. 09:00~19:30.", ["부석", "굴밥", "가족모임"], False, "굴철이 아니면 메뉴가 달라요."),
    "소박한밥상": ("food", "한식당", "인지면 한식당. 12:00~15:00, 월요일 휴무. 점심만 하는 집.", ["인지", "한식", "점심"], False, "점심 시간대만 열어요. 전화 확인 권장."),
    "브런치앤카페 린": ("cafe", "브런치카페", "고북면 브런치카페. 10:00~16:00.", ["고북", "브런치", "카페"], False, ""),
    "Onseok Coffee": ("cafe", "카페", "온석2길 카페. 매일 10:00~21:00, 주차 공간이 있는 한적한 자리.", ["카페", "데이트", "주차"], False, "", "온석커피"),
    "카페 그린": ("cafe", "카페", "동서1로 카페. 아침 8시부터 21:30까지.", ["카페", "아침", "포장"], False, ""),
    "Gingerbread Coffee 진저브레드 커피": ("cafe", "카페", "고운로 카페. 08:00~22:00.", ["카페", "디저트"], False, ""),

    # ── 24시간·심야 해장 ──
    "전주콩나물국밥": ("food", "콩나물국밥", "성남동 콩나물국밥집. 24시간 문을 열어 새벽 해장으로 찾기 좋다.", ["24시간", "새벽", "해장", "국밥"], True, "24시간 표기지만 재료가 떨어지면 잠시 닫을 수 있어요."),
    "엄가네본가시골집": ("food", "한식당", "동문동 시골집. 월요일만 쉬고 화~일은 24시간 문을 연다.", ["24시간", "새벽", "한식", "해장"], False, "월요일 휴무예요."),
    "전주현대옥 콩나물국밥": ("food", "콩나물국밥", "호수공원 10로 콩나물국밥. 06:00~21:00.", ["호수공원", "국밥", "해장", "아침"], False, ""),
}

# 구글 표기 오류·예외 보정 (name → {요일: [오픈, 마감]})
OVERRIDES = {
    "돼지우리": {"sat": ["16:00", "23:00"]},
    "오리사냥": {"sat": ["12:00", "21:30"], "sun": ["12:00", "21:30"]},
    "미래수산식당": {"mon": ["10:30", "14:00"]},
}

EXTRA_TAGS_BY_CAT = {"food": [], "cafe": [], "bar": []}


def build():
    pool = load_pool()
    cache = load_cache()
    out, missing, skipped = [], [], []

    for i, (name, meta) in enumerate(SEL.items(), start=1):
        cat, sub, desc, tags, pick, note = meta[:6]
        display = meta[6] if len(meta) > 6 else name
        cand = pool.get(name)
        if not cand:
            missing.append(name)
            continue
        hours = parse_hours(cand.get("hours"))
        if hours and name in OVERRIDES:
            for d, v in OVERRIDES[name].items():
                hours[d] = v
        phone = norm_phone(cand.get("phone"))
        if not phone:
            skipped.append((name, "전화번호 없음"))
            continue
        if hours is None and not cand.get("hours"):
            skipped.append((name, "영업시간 없음"))
            continue
        addr = geocode(cand["latitude"], cand["longitude"], cache)
        if not addr.startswith("충청남도 서산시") and "서산" not in addr:
            skipped.append((name, f"서산 아님({addr})"))
            continue
        always = is_always(hours)
        close_min = None
        if always:
            hours = {d: ["00:00", "24:00"] for d in DAY_EN}
        else:
            # 가장 늦은 마감 시각(자정 넘김 포함) 계산
            vals = []
            for d, v in hours.items():
                if not v:
                    continue
                o, c = v[0], v[1]
                om, cm = int(o[:2]) * 60 + int(o[3:]), int(c[:2]) * 60 + int(c[3:])
                if cm <= om:
                    cm += 24 * 60
                vals.append(cm)
            close_min = max(vals) if vals else None
        tags = list(dict.fromkeys(tags))
        if always and "24시간" not in tags:
            tags.insert(0, "24시간")
        if close_min and close_min >= 25 * 60 and "새벽" not in tags:
            tags.append("새벽")
        if close_min and 23 * 60 + 30 <= close_min < 25 * 60 and "심야영업" not in tags and "야식" not in tags:
            tags.append("심야영업")
        area = area_of(addr, display)
        if area not in tags and area not in ("서산 시내", "성연·테크노"):
            tags.append(area)

        out.append({
            "id": f"{cat}-{i:02d}",
            "name": display,
            "cat": cat,
            "sub": sub,
            "region": region_of(addr),
            "addr": addr,
            "phone": phone,
            "lat": round(cand["latitude"], 6),
            "lng": round(cand["longitude"], 6),
            "map": "https://map.kakao.com/?q=" + display.replace(" ", "+"),
            "hours": hours,
            "always": always,
            "hoursNote": note or "전화로 확인하고 가면 헛걸음이 없어요.",
            "tags": tags,
            "desc": desc,
            "rating": cand.get("rating"),
            "ratingCount": cand.get("rating_count"),
            "source": "Google 지도",
            "checked": CHECK_DATE,
            "pick": pick,
        })

    payload = {"updated": CHECK_DATE,
               "note": "구글 지도에 표시된 가게 정보·요일별 영업시간을 2026-12-02에 확인해 옮겼습니다. 전화번호는 가게 대표번호입니다.",
               "items": out}
    if "--dry" in sys.argv:
        print("built", len(out), "skipped", skipped, "missing", missing)
        print(Counter(p["cat"] for p in out), Counter(p["region"] for p in out))
        print(Counter(p["cat"] for p in out))
        print(Counter(p["region"] for p in out))
        for p in out[:3]:
            print(json.dumps(p, ensure_ascii=False, indent=1))
        return
    with open(os.path.join(DATA, "places-food.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("wrote", len(out), "places")
    print(Counter(p["cat"] for p in out), Counter(p["region"] for p in out))
    if missing:
        print("없는 후보:", missing)
    if skipped:
        print("건너뜀:", skipped)


if __name__ == "__main__":
    build()
