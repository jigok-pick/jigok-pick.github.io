#!/usr/bin/env python3
"""서산 톡톡 데이터 빌더.

data/source_places.py 같은 별도 원본 없이, 이 파일 안의 표를 고쳐 다시 실행하면
data/places.json / data/deals.json / data/news.json 이 새로 만들어진다.
(매일 자동 갱신 시에는 deals.json 의 items 만 교체해도 된다.)
"""
import json, os, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")

D = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
D_KR = {"mon": "월", "tue": "화", "wed": "수", "thu": "목", "fri": "금", "sat": "토", "sun": "일"}


def h(open_, close, bs=None, be=None):
    return [open_, close, bs, be] if bs else [open_, close]


def week(open_, close, bs=None, be=None, sat=None, sun=None, sat_bs=None, sat_be=None):
    """월~금 동일, 토/일 별도. sat=None 이면 토요일 휴무, sun=None 이면 일요일 휴무."""
    out = {}
    for d in D[:5]:
        out[d] = h(open_, close, bs, be)
    out["sat"] = h(sat[0], sat[1], sat_bs, sat_be) if sat else []
    out["sun"] = h(sun[0], sun[1]) if sun else []
    return out


def daily(open_, close, bs=None, be=None):
    return {d: h(open_, close, bs, be) for d in D}


places = []


def P(**kw):
    p = {
        "id": kw["id"], "name": kw["name"], "cat": kw["cat"], "sub": kw.get("sub", ""),
        "region": kw["region"], "addr": kw["addr"], "phone": kw.get("phone", ""),
        "lat": kw["lat"], "lng": kw["lng"], "map": kw.get("map", ""),
        "hours": kw.get("hours"), "always": kw.get("always", False),
        "hoursNote": kw.get("hoursNote", ""), "tags": kw.get("tags", []),
        "desc": kw.get("desc", ""), "emergency": kw.get("emergency", False),
        "free": kw.get("free", False), "pick": kw.get("pick", False),
    }
    places.append(p)


# ─────────────────────────── 병의원 · 약국 ───────────────────────────
P(id="seosan-medical-center", name="충청남도 서산의료원", cat="medical", sub="종합병원 · 지역응급의료센터",
  region="city", addr="충남 서산시 중앙로 149", phone="041-689-7000",
  lat=36.775735, lng=126.465038, map="http://place.map.kakao.com/27287586",
  hours=week("08:30", "17:30", "12:30", "13:30"),
  hoursNote="응급실은 연중 24시간 (041-689-7119)",
  tags=["응급실", "종합병원", "야간", "주차", "재활", "분만"],
  desc="서산 유일의 공공 종합병원. 외래는 평일 08:30~17:30, 토·일 휴진이지만 응급실은 24시간 문을 연다.",
  emergency=True, pick=True)

P(id="seosan-jungang-hospital", name="서산중앙병원", cat="medical", sub="종합병원 · 지역응급의료센터",
  region="city", addr="충남 서산시 수석산업로 5", phone="041-661-1000",
  lat=36.781137, lng=126.503436, map="http://place.map.kakao.com/7947611",
  hours=week("08:30", "17:30", "12:30", "13:30", sat=("08:30", "12:30")),
  hoursNote="응급실은 연중 24시간 (041-661-1195)",
  tags=["응급실", "종합병원", "야간", "토요일진료", "주차", "정형외과", "소아청소년과"],
  desc="수석동 대형 종합병원. 평일 08:30~17:30, 토요일은 12:30까지 외래를 보고 응급실은 24시간 운영한다.",
  emergency=True, pick=True)

P(id="seosan-health-center", name="서산시 보건소", cat="medical", sub="공공보건 · 예방접종",
  region="city", addr="충남 서산시 호수공원6로 6", phone="041-661-8100",
  lat=36.774492, lng=126.444509, map="http://place.map.kakao.com/7939089",
  hours=week("09:00", "18:00"),
  hoursNote="점심시간 12:00~13:00 운영 여부는 전화 확인",
  tags=["예방접종", "건강검진", "치매안심센터", "공공", "주차"],
  desc="영유아 예방접종과 건강검진, 치매안심센터가 한 건물에 있다. 평일 09:00~18:00, 주말 휴무.")

P(id="uni-pediatrics", name="유니연합소아청소년과의원", cat="medical", sub="소아청소년과",
  region="city", addr="충남 서산시 안견로 191", phone="041-1661-0150",
  lat=36.781315, lng=126.459639, map="http://place.map.kakao.com/10684425",
  hours={"mon": h("08:30", "18:30", "12:30", "14:00"), "tue": h("08:30", "18:30", "12:30", "14:00"),
         "wed": h("08:30", "18:30", "12:30", "14:00"), "thu": h("08:30", "18:30", "12:30", "14:00"),
         "fri": h("08:30", "18:30", "12:30", "14:00"), "sat": h("08:30", "18:00", "13:00", "14:00"),
         "sun": h("09:00", "18:00", "13:00", "14:00")},
  tags=["소아청소년과", "주말진료", "일요일진료", "응급", "주차"],
  desc="주말과 일요일에도 문을 여는 소아과. 평일 18:30, 토·일은 18:00까지 진료한다.",
  pick=True)

P(id="seosan-star-pediatrics", name="서산별소아청소년과의원", cat="medical", sub="소아청소년과",
  region="city", addr="충남 서산시 충의로 27", phone="041-663-8375",
  lat=36.773405, lng=126.438967, map="http://place.map.kakao.com/170720427",
  hours=None, hoursNote="진료시간은 전화로 확인",
  tags=["소아청소년과", "롯데마트 인근"],
  desc="롯데마트 서산점 인근의 소아청소년과. 방문 전 전화로 진료시간을 확인하자.")

P(id="on-pediatrics", name="온소아청소년과의원", cat="medical", sub="소아청소년과",
  region="seongyeon", addr="충남 서산시 성연면 성연3로 53, 4층", phone="041-429-0025",
  lat=36.823834, lng=126.450012, map="http://place.map.kakao.com/210347349",
  hours={"mon": h("08:30", "18:30", "13:00", "14:00"), "tue": h("08:30", "18:30", "13:00", "14:00"),
         "wed": h("08:30", "18:30", "13:00", "14:00"), "thu": h("08:30", "18:30", "13:00", "14:00"),
         "fri": h("08:30", "18:30", "13:00", "14:00"), "sat": h("08:30", "13:30"), "sun": []},
  tags=["소아청소년과", "성연", "토요일진료", "예약", "주차"],
  desc="성연 스타빌딩 4층. 평일 18:30, 토요일은 13:30까지 진료하고 일요일은 쉰다.",
  pick=True)

P(id="su-ent", name="수이비인후과", cat="medical", sub="이비인후과",
  region="seongyeon", addr="충남 서산시 성연면 성연3로 37", phone="0507-1352-8291",
  lat=36.822778, lng=126.451068, map="https://map.naver.com/p/search/%EC%88%98%EC%9D%B4%EB%B9%84%EC%9D%B8%ED%9B%84%EA%B3%BC%20%EC%84%9C%EC%82%B0",
  hours={"mon": h("08:30", "19:00", "13:00", "14:00"), "tue": h("08:30", "19:00", "13:00", "14:00"),
         "wed": h("08:30", "19:00", "13:00", "14:00"), "thu": h("08:30", "19:00", "13:00", "14:00"),
         "fri": h("08:30", "19:00", "13:00", "14:00"), "sat": h("08:30", "13:00"), "sun": []},
  tags=["이비인후과", "성연", "토요일진료", "주차"],
  desc="성연3로의 이비인후과. 평일 19:00까지, 토요일은 13:00까지 진료한다.")

P(id="cham-ent", name="참이비인후과의원", cat="medical", sub="이비인후과",
  region="city", addr="충남 서산시 호수공원6로 53", phone="041-669-8275",
  lat=36.773348, lng=126.449511, map="http://place.map.kakao.com/24484011",
  hours={"mon": h("09:00", "21:00"), "tue": h("09:00", "19:00"), "wed": h("09:00", "21:00"),
         "thu": h("09:00", "19:00"), "fri": h("09:00", "19:00"), "sat": h("09:00", "14:00"), "sun": []},
  tags=["이비인후과", "야간진료", "토요일진료", "호수공원"],
  desc="월·수요일은 21:00까지 보는 야간진료 이비인후과. 화·목·금은 19:00, 토요일은 14:00까지.",
  pick=True)

P(id="jungang-ent", name="중앙이비인후과의원", cat="medical", sub="이비인후과",
  region="city", addr="충남 서산시 안견로 190, 터미널 신축건물 3층", phone="041-664-7723",
  lat=36.781811, lng=126.458628, map="http://place.map.kakao.com/10785752",
  hours=week("08:00", "16:00"),
  tags=["이비인후과", "터미널", "주차"],
  desc="서산공용버스터미널 건물 3층. 평일 08:00~16:00로 일찍 열고 일찍 닫는다.")

P(id="pyo-derma", name="표피부과의원", cat="medical", sub="피부과",
  region="city", addr="충남 서산시 안견로 190", phone="041-667-1526",
  lat=36.781750, lng=126.459180, map="http://place.map.kakao.com/18163160",
  hours={"mon": h("09:00", "18:00", "13:00", "14:00"), "tue": h("09:00", "18:00", "13:00", "14:00"),
         "wed": h("09:00", "13:00"), "thu": h("09:00", "18:00", "13:00", "14:00"),
         "fri": h("09:00", "18:00", "13:00", "14:00"), "sat": h("09:00", "13:00"), "sun": []},
  tags=["피부과", "토요일진료", "터미널"],
  desc="수요일과 토요일은 13:00까지, 나머지 평일은 18:00까지 진료한다.")

P(id="kim-ortho", name="김기현정형외과의원", cat="medical", sub="정형외과",
  region="city", addr="충남 서산시 안견로 174", phone="041-668-0094",
  lat=36.782780, lng=126.459092, map="http://place.map.kakao.com/11020655",
  hours=week("08:00", "19:00", sat=("08:00", "13:00")),
  tags=["정형외과", "야간진료", "토요일진료", "도수치료"],
  desc="평일 19:00까지 여는 정형외과. 토요일은 13:00까지 진료한다.")

P(id="yoo-ortho", name="유현진정형외과의원", cat="medical", sub="정형외과",
  region="city", addr="충남 서산시 안견로 197", phone="041-681-8275",
  lat=36.780723, lng=126.459545, map="http://place.map.kakao.com/1904402505",
  hours=None, hoursNote="진료시간은 전화로 확인",
  tags=["정형외과", "안견로"],
  desc="안견로변 정형외과. 진료시간은 방문 전 전화로 확인하자.")

P(id="wooribon-hospital", name="우리본병원", cat="medical", sub="관절·척추 전문병원",
  region="city", addr="충남 서산시 호수공원1로 34", phone="1599-5666",
  lat=36.772872, lng=126.452286, map="http://place.map.kakao.com/582903187",
  hours=week("09:00", "18:00", sat=("09:00", "13:00")),
  tags=["정형외과", "척추", "관절", "토요일진료", "주차"],
  desc="호수공원 옆 관절·척추 병원. 평일 09:00~18:00, 토요일은 13:00까지.")

P(id="oskar-dental", name="오스카55플란트치과의원", cat="medical", sub="치과 · 임플란트",
  region="city", addr="충남 서산시 안견로 213", phone="041-666-2840",
  lat=36.779170, lng=126.459439, map="http://place.map.kakao.com/2048118339",
  hours=week("10:00", "19:00"),
  tags=["치과", "임플란트", "야간진료", "주차"],
  desc="평일 10:00~19:00. 주말은 휴진이니 평일 저녁에 들르기 좋다.")

P(id="seongyeon-su-dental", name="성연수치과의원", cat="medical", sub="치과",
  region="seongyeon", addr="충남 서산시 성연면 성연3로 53", phone="041-429-0429",
  lat=36.823805, lng=126.450005, map="http://place.map.kakao.com/564543079",
  hours={"mon": h("10:00", "18:30", "13:00", "14:00"), "tue": h("09:00", "18:30", "13:00", "14:00"),
         "wed": h("09:00", "20:30", "13:00", "14:00"), "thu": h("09:00", "18:30", "13:00", "14:00"),
         "fri": h("09:00", "18:30", "13:00", "14:00"), "sat": h("09:00", "13:00"), "sun": []},
  tags=["치과", "성연", "야간진료", "토요일진료", "수요일 야간"],
  desc="수요일은 20:30까지 여는 성연의 치과. 토요일은 13:00까지 진료한다.")

P(id="woori-dental", name="우리연합치과의원", cat="medical", sub="치과",
  region="seongyeon", addr="충남 서산시 성연면 성연3로 51", phone="041-662-2875",
  lat=36.823594, lng=126.450259, map="http://place.map.kakao.com/772630968",
  hours={"mon": h("09:00", "18:00", "12:00", "13:00"), "tue": h("09:00", "20:00", "12:00", "13:00"),
         "wed": h("09:00", "18:00", "12:00", "13:00"), "thu": h("09:00", "18:00", "12:00", "13:00"),
         "fri": h("09:00", "18:00", "12:00", "13:00"), "sat": h("09:00", "12:00"), "sun": []},
  tags=["치과", "성연", "야간진료", "화요일 야간", "토요일진료"],
  desc="화요일은 20:00까지. 토요일은 12:00까지 진료한다.")

P(id="boryong-pharmacy", name="보룡약국", cat="pharmacy", sub="약국",
  region="seongyeon", addr="충남 서산시 성연면 성연3로 45", phone="041-666-0995",
  lat=36.823359, lng=126.450524, map="http://place.map.kakao.com/1991656714",
  hours={"mon": h("08:30", "19:30", "13:00", "14:00"), "tue": h("08:30", "19:30", "13:00", "14:00"),
         "wed": h("08:30", "19:30", "13:00", "14:00"), "thu": h("08:30", "19:30", "13:00", "14:00"),
         "fri": h("08:30", "19:30", "13:00", "14:00"), "sat": h("08:30", "14:00"), "sun": []},
  tags=["약국", "성연", "토요일", "처방조제"],
  desc="성연3로 약국. 평일 19:30, 토요일 14:00까지. 점심시간 13:00~14:00에는 문을 닫는다.")

P(id="solnaeum-pharmacy", name="솔내음약국", cat="pharmacy", sub="약국",
  region="seongyeon", addr="충남 서산시 성연면 성연3로 53", phone="041-663-0615",
  lat=36.823857, lng=126.450001, map="http://place.map.kakao.com/1373296282",
  hours={"mon": h("08:30", "19:30", "13:05", "14:05"), "tue": h("08:30", "19:30", "13:05", "14:05"),
         "wed": h("08:30", "19:30", "13:05", "14:05"), "thu": h("08:30", "19:30", "13:05", "14:05"),
         "fri": h("08:30", "19:30", "13:05", "14:05"), "sat": h("08:30", "13:00"), "sun": []},
  tags=["약국", "성연", "소아 처방", "토요일"],
  desc="온소아청소년과·성연수치과와 같은 건물. 평일 19:30까지, 토요일 13:00까지 운영한다.")

P(id="hosu-pharmacy", name="호수약국", cat="pharmacy", sub="약국",
  region="city", addr="충남 서산시 호수공원14로 36", phone="041-669-2114",
  lat=36.774366, lng=126.445687, map="http://place.map.kakao.com/19667069",
  hours=week("08:30", "20:00", sat=("08:30", "17:00")),
  tags=["약국", "호수공원", "야간", "토요일"],
  desc="호수공원 인근 약국. 평일 20:00, 토요일 17:00까지 문을 연다.")

P(id="daesan-pharmacy", name="대산약국", cat="pharmacy", sub="약국",
  region="outer", addr="충남 서산시 대산읍 구진천로 7", phone="041-681-8700",
  lat=36.938726, lng=126.433677, map="http://place.map.kakao.com/18511618",
  hours=None, hoursNote="영업시간은 전화로 확인",
  tags=["약국", "대산"], desc="대산읍 구진천로 약국. 영업시간은 방문 전 전화로 확인하자.")

P(id="haemi-pharmacy", name="해미약국", cat="pharmacy", sub="약국",
  region="outer", addr="충남 서산시 해미면 남문5로 13", phone="041-688-5658",
  lat=36.712321, lng=126.544388, map="http://place.map.kakao.com/8151962",
  hours=None, hoursNote="영업시간은 전화로 확인",
  tags=["약국", "해미읍성"], desc="해미읍성 남문 근처 약국. 읍성 나들이 전후로 들르기 좋다.")

# ─────────────────────────── 마트 · 시장 ───────────────────────────
P(id="emart-seosan", name="이마트 서산점", cat="mart", sub="대형마트",
  region="city", addr="충남 서산시 서해로 3685", phone="041-670-1234",
  lat=36.788380, lng=126.478780, map="http://place.map.kakao.com/17083030",
  hours=daily("10:00", "22:00"), tags=["대형마트", "주차", "문화센터"],
  desc="서해로변 대형마트. 매일 10:00~22:00, 넓은 주차장이 있다.", pick=True)

P(id="lottemart-seosan", name="롯데마트 서산점", cat="mart", sub="대형마트",
  region="city", addr="충남 서산시 충의로 27", phone="041-665-2500",
  lat=36.773420, lng=126.439210, map="http://place.map.kakao.com/7858984",
  hours=daily("10:00", "23:00"), tags=["대형마트", "주차", "키즈카페", "영화관"],
  desc="매일 23:00까지 여는 대형마트. 안에 플레이타임 키즈카페가 있다.")

P(id="dongbu-market", name="서산동부전통시장", cat="mart", sub="전통시장",
  region="city", addr="충남 서산시 시장1로 10", phone="041-665-5478",
  lat=36.782400, lng=126.455760, map="http://place.map.kakao.com/25775375",
  hours=daily("08:00", "18:00"), hoursNote="점포마다 영업시간이 다름",
  tags=["전통시장", "서산사랑상품권", "주차", "먹거리"],
  desc="서산 시내 대표 전통시장. 점포별로 시간이 달라 오전~저녁 사이에 가는 게 좋다.", pick=True)

P(id="haemi-market", name="해미시장", cat="mart", sub="전통시장",
  region="outer", addr="충남 서산시 해미면 읍성마을2길 16",
  lat=36.710910, lng=126.545460, map="http://place.map.kakao.com/18524944",
  hours=daily("09:00", "19:30"), hoursNote="점포마다 영업시간이 다름",
  tags=["전통시장", "해미읍성", "먹거리"],
  desc="해미읍성 바로 옆 전통시장. 읍성 구경과 함께 들르기 좋다.")

P(id="daesan-market", name="대산종합시장", cat="mart", sub="전통시장",
  region="outer", addr="충남 서산시 대산읍 충의로 1942", phone="041-681-3001",
  lat=36.938000, lng=126.433940, map="http://place.map.kakao.com/18525928",
  hours=daily("09:00", "22:00"), hoursNote="점포마다 영업시간이 다름",
  tags=["전통시장", "대산", "먹거리"],
  desc="대산읍 중심의 종합시장. 저녁 늦게까지 문을 여는 점포가 많다.")

P(id="hanaro-main", name="서산농협하나로마트 본점", cat="mart", sub="하나로마트",
  region="city", addr="충남 서산시 동서1로 157", phone="041-660-4850",
  lat=36.766400, lng=126.453060, map="http://place.map.kakao.com/8226387",
  hours=daily("08:30", "21:30"), tags=["하나로마트", "농산물", "주차"],
  desc="매일 08:30~21:30. 신선식품과 지역 농산물을 보기 좋다.")

P(id="hanaro-seobu", name="서산농협하나로마트 서부점", cat="mart", sub="하나로마트",
  region="city", addr="충남 서산시 고운로 106", phone="041-660-9850",
  lat=36.779870, lng=126.449700, map="http://place.map.kakao.com/21446763",
  hours=daily("08:30", "21:30"), tags=["하나로마트", "농산물", "주차"],
  desc="시내 서쪽 고운로의 하나로마트. 매일 21:30까지.")

P(id="hanaro-daesan", name="대산농협하나로마트", cat="mart", sub="하나로마트",
  region="outer", addr="충남 서산시 대산읍 충의로 2001", phone="041-660-9930",
  lat=36.942030, lng=126.428660, map="http://place.map.kakao.com/12273550",
  hours=daily("08:30", "21:00"), tags=["하나로마트", "대산", "주차"],
  desc="대산읍 하나로마트. 매일 08:30~21:00.")

# ─────────────────────────── 키즈 · 놀이터 ───────────────────────────
P(id="birdland", name="서산버드랜드", cat="kids", sub="철새박물관 · 생태체험",
  region="outer", addr="충남 서산시 부석면 천수만로 655-73", phone="041-661-8054",
  lat=36.631100, lng=126.378400, map="http://place.map.kakao.com/15104619",
  hours={"mon": [], "tue": h("09:00", "17:00"), "wed": h("09:00", "17:00"), "thu": h("09:00", "17:00"),
         "fri": h("09:00", "17:00"), "sat": h("09:00", "17:00"), "sun": h("09:00", "17:00")},
  hoursNote="월요일 휴무 · 입장료는 현장 확인", tags=["아이와", "천수만", "실내", "주차", "주말"],
  desc="천수만 철새를 보는 생태공원과 철새박물관. 화~일 09:00~17:00, 월요일은 쉰다.",
  pick=True)

P(id="childcare-center", name="서산시 육아종합지원센터", cat="kids", sub="실내놀이 · 육아상담",
  region="city", addr="충남 서산시 석림1로 81", phone="1577-0756",
  lat=36.770300, lng=126.461040, map="http://place.map.kakao.com/490662142",
  hours=None, hoursNote="프로그램·놀이실 이용시간은 홈페이지/전화 확인",
  tags=["아이와", "실내", "무료", "육아상담", "장난감도서관"],
  desc="영유아 놀이실과 장난감도서관, 육아 상담을 함께 이용하는 시설. 프로그램마다 시간이 다르다.")

P(id="central-lake-park", name="서산중앙호수공원", cat="kids", sub="호수공원 · 산책로",
  region="city", addr="충남 서산시 읍내동 40", 
  lat=36.776810, lng=126.450600, map="http://place.map.kakao.com/8080745",
  always=True, tags=["아이와", "산책", "무료", "주차", "놀이터"],
  desc="호수를 한 바퀴 도는 산책로와 넓은 잔디, 놀이터가 있는 시내 공원. 언제나 열려 있다.", pick=True)

P(id="buchunsan-park", name="부춘산체육공원", cat="kids", sub="체육공원 · 놀이터",
  region="city", addr="충남 서산시 읍내동 524-3",
  lat=36.787360, lng=126.450270, map="http://place.map.kakao.com/17385354",
  always=True, tags=["아이와", "운동장", "놀이터", "무료", "산책"],
  desc="운동장·놀이터·테니스장이 모여 있는 체육공원. 부춘산 산책로와 이어진다.")

P(id="city-library", name="서산시립도서관", cat="kids", sub="도서관 · 어린이자료실",
  region="city", addr="충남 서산시 부춘공원2로 26", phone="041-660-2588",
  lat=36.788320, lng=126.449230, map="http://place.map.kakao.com/10498492",
  hours={"mon": [], "tue": h("09:00", "22:00"), "wed": h("09:00", "22:00"), "thu": h("09:00", "22:00"),
         "fri": h("09:00", "22:00"), "sat": h("09:00", "22:00"), "sun": h("09:00", "22:00")},
  hoursNote="월요일 휴관", tags=["아이와", "도서관", "무료", "실내", "주차"],
  desc="화~일 09:00~22:00. 어린이자료실과 열람실이 있어 비 오는 날 아이와 가기 좋다.")

P(id="daesan-library", name="서산시립대산도서관", cat="kids", sub="도서관",
  region="outer", addr="충남 서산시 대산읍 대산1로 78-22", phone="041-661-8087",
  lat=36.940150, lng=126.439620, map="http://place.map.kakao.com/11140882",
  hours={"mon": [], "tue": h("09:00", "21:00"), "wed": h("09:00", "21:00"), "thu": h("09:00", "21:00"),
         "fri": h("09:00", "21:00"), "sat": h("09:00", "21:00"), "sun": h("09:00", "21:00")},
  hoursNote="월요일 휴관", tags=["아이와", "도서관", "무료", "대산"],
  desc="대산읍 도서관. 화~일 09:00~21:00, 월요일 휴관.")

P(id="woorigiri-kids", name="우리끼리키즈카페 캠핑마을 서산석남점", cat="kids", sub="키즈카페",
  region="city", addr="충남 서산시 석지1길 21-12", phone="1899-3635",
  lat=36.765300, lng=126.456410, map="http://place.map.kakao.com/1244762275",
  hours=None, hoursNote="이용시간·입장료는 매장으로 확인",
  tags=["아이와", "실내", "키즈카페", "주차"],
  desc="실내 캠핑 콘셉트 키즈카페. 주말에는 대기할 수 있어 전화로 확인하고 가자.")

P(id="divridge-kids", name="디브릿지 키즈파크", cat="kids", sub="키즈카페 · 실내놀이",
  region="city", addr="충남 서산시 안견로 242", phone="041-665-4600",
  lat=36.778550, lng=126.456480, map="http://place.map.kakao.com/1930301254",
  hours=None, hoursNote="이용시간·입장료는 매장으로 확인",
  tags=["아이와", "실내", "키즈카페", "주차"],
  desc="시내 대형 실내놀이 시설. 아이와 하루를 보내기 좋다.")

# ─────────────────────────── 나들이 · 명소 ───────────────────────────
P(id="haemi-fortress", name="해미읍성", cat="nature", sub="사적 · 성곽",
  region="outer", addr="충남 서산시 해미면 남문2로 143", phone="041-661-8005",
  lat=36.712660, lng=126.548220, map="http://place.map.kakao.com/8151963",
  hours=daily("06:00", "19:00"), tags=["나들이", "가족", "무료", "주차", "성곽", "사진"],
  desc="조선시대 읍성과 회화나무가 남은 서산 대표 명소. 매일 06:00~19:00, 입장 무료.", pick=True)

P(id="ganwolam", name="간월암", cat="nature", sub="사찰 · 간조에 걸어가는 암자",
  region="outer", addr="충남 서산시 부석면 간월도1길 119-29", phone="041-668-6624",
  lat=36.603740, lng=126.411140, map="http://place.map.kakao.com/12467227",
  hours=None, hoursNote="물때에 따라 들어가는 길이 열림 · 방문 전 확인",
  tags=["나들이", "바다", "사찰", "물때", "주차"],
  desc="썰물 때만 길이 열리는 바다 위 암자. 물때를 확인하고 가야 한다.")

P(id="gaesimsa", name="개심사", cat="nature", sub="사찰 · 산사",
  region="outer", addr="충남 서산시 운산면 개심사로 321-86", phone="041-688-2256",
  lat=36.746670, lng=126.590370, map="http://place.map.kakao.com/8175247",
  hours=None, hoursNote="사찰 방문 시간은 전화로 확인",
  tags=["나들이", "사찰", "숲", "주차", "산책"],
  desc="상왕산 자락의 고찰. 대웅보전과 왕벚나무 길로 알려진 조용한 산사다.")

P(id="hanwoo-trail", name="서산한우목장 웰빙산책로", cat="nature", sub="목장 · 산책로",
  region="outer", addr="충남 서산시 운산면 용현리 산 8-60", phone="041-661-4600",
  lat=36.760710, lng=126.565990, map="http://place.map.kakao.com/1236205936",
  always=True, tags=["나들이", "산책", "아이와", "무료", "주차", "소"],
  desc="소들이 노는 초지 옆으로 난 산책로. 아이와 걷기 좋고 언제나 열려 있다.")

P(id="palbongsan", name="팔봉산", cat="nature", sub="산 · 등산",
  region="outer", addr="충남 서산시 팔봉면 양길리 산 126", phone="041-662-2004",
  lat=36.809810, lng=126.371590, map="http://place.map.kakao.com/25387018",
  always=True, tags=["나들이", "등산", "무료", "주차", "바다"],
  desc="서해를 바라보는 봉우리 여덟 개의 산. 등산로 입구에 관광안내소와 주차장이 있다.")

P(id="yongbi-ji", name="용비지", cat="nature", sub="저수지 · 드라이브",
  region="outer", addr="충남 서산시 운산면 용현리 292", 
  lat=36.763160, lng=126.574240, map="http://place.map.kakao.com/1760349909",
  always=True, tags=["나들이", "저수지", "드라이브", "사진", "무료"],
  desc="산자락을 비추는 조용한 저수지. 주차장에서 둑길을 따라 걸을 수 있다.")

P(id="samgilpo", name="삼길포항", cat="nature", sub="항구 · 해산물",
  region="outer", addr="충남 서산시 대산읍 화곡리 1891", phone="041-660-3451",
  lat=37.003540, lng=126.452790, map="http://place.map.kakao.com/26974768",
  always=True, tags=["나들이", "바다", "해산물", "일몰", "주차", "축제"],
  desc="서산 북쪽 끝 항구. 우럭축제가 열리고, 방파제 너머로 서해 일몰이 보인다.")

P(id="maae-buddha", name="서산 마애여래삼존상", cat="nature", sub="국보 · 문화유적",
  region="outer", addr="충남 서산시 운산면 마애삼존불길 65-13", phone="041-660-2538",
  lat=36.773870, lng=126.605170, map="http://place.map.kakao.com/7938740",
  hours=None, hoursNote="관람 시간은 현장 안내 확인",
  tags=["나들이", "국보", "문화유적", "주차"],
  desc="백제 시대 미소를 새긴 국보 마애불. 가까운 개심사와 함께 둘러보기 좋다.")

# ─────────────────────────── 생활 · 행정 ───────────────────────────
P(id="bus-terminal", name="서산공용버스터미널", cat="life", sub="시외·고속버스",
  region="city", addr="충남 서산시 안견로 190", phone="1688-4813",
  lat=36.781850, lng=126.458550, map="http://place.map.kakao.com/10507369",
  hours=None, hoursNote="노선별 첫차·막차가 달라 터미널 홈페이지에서 확인",
  tags=["교통", "버스", "시외버스", "주차", "터미널"],
  desc="서울·수도권과 충청, 전라권을 잇는 시외·고속버스 터미널. 시내버스도 여기서 출발한다.")

P(id="seosan-cityhall", name="서산시청", cat="life", sub="시청 · 민원",
  region="city", addr="충남 서산시 관아문길 1", phone="1422-45",
  lat=36.784880, lng=126.450330, map="http://place.map.kakao.com/7939091",
  hours=week("09:00", "18:00"), tags=["행정", "민원", "주차", "상품권"],
  desc="민원실과 부서가 모인 본청. 평일 09:00~18:00. 서산사랑상품권 문의는 일자리경제과(041-660-2351).")

P(id="culture-center", name="서산시문화회관", cat="life", sub="공연장 · 대공연장",
  region="city", addr="충남 서산시 문화로 52", phone="041-661-8027",
  lat=36.786250, lng=126.448630, map="http://place.map.kakao.com/7939621",
  hours=None, hoursNote="공연 일정에 따라 운영 · 예매 041-661-8031",
  tags=["공연", "문화", "주차", "아이와", "예매"],
  desc="기획공연과 가족공연이 열리는 시립 공연장. 티켓은 문화회관 홈페이지에서 예매한다.", pick=True)

P(id="seongyeon-office", name="성연면 행정복지센터", cat="life", sub="행정복지센터",
  region="seongyeon", addr="충남 서산시 성연면 마루들길 15", phone="041-660-2606",
  lat=36.839100, lng=126.461000, map="http://place.map.kakao.com/26370516",
  hours=week("09:00", "18:00"), tags=["행정", "민원", "성연"],
  desc="성연면 민원과 복지 업무를 보는 곳. 평일 09:00~18:00.")

P(id="daesan-office", name="대산읍 행정복지센터", cat="life", sub="행정복지센터",
  region="outer", addr="충남 서산시 대산읍 구진로 42-4", phone="041-660-2601",
  lat=36.939610, lng=126.434320, map="http://place.map.kakao.com/7825311",
  hours=week("09:00", "18:00"), tags=["행정", "민원", "대산"],
  desc="대산읍 민원·복지 창구. 평일 09:00~18:00.")

P(id="haemi-office", name="해미면 행정복지센터", cat="life", sub="행정복지센터",
  region="outer", addr="충남 서산시 해미면 남문2로 109", phone="041-660-3550",
  lat=36.713790, lng=126.544940, map="http://place.map.kakao.com/17932025",
  hours=week("09:00", "18:00"), tags=["행정", "민원", "해미"],
  desc="해미면 민원·복지 창구. 평일 09:00~18:00.")

# ─────────────────────────── 특가 ───────────────────────────
deals = {
    "updated": "2026-12-02",
    "disclosure": "이 페이지의 쿠팡 링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.",
    "priceNote": "가격은 2026년 12월 2일 오전 쿠팡 화면에서 확인한 값입니다. 실시간 가격·재고는 달라질 수 있으니 결제 화면에서 최종 금액을 확인하세요.",
    "items": [
        {"id": "d-1202-3", "date": "2026-12-02", "name": "테이크얼라이브 망고 멸균 200ml × 24개",
         "price": 7900, "original": 36000, "discount": 78, "badge": "", "emoji": "🥭",
         "features": ["100ml당 165원", "상품평 37,107 · 3만 명 이상 만족", "소비기한 2027-01-05 이후", "내일(12/3) 새벽 도착"],
         "link": "https://link.coupang.com/a/i8S4nzIRwG", "hot": True},
        {"id": "d-1202-1", "date": "2026-12-02", "name": "스피디 양면발열 손난로 겸용 보조배터리 5,200mAh",
         "price": 8400, "original": 29660, "discount": 71, "badge": "", "emoji": "🔋",
         "features": ["손난로 + 보조배터리 2in1", "상품평 3,503 · 휴대성 83%", "한 달간 900명 이상 구매", "내일(12/3) 도착"],
         "link": "https://link.coupang.com/a/i8SH6ZlLNI"},
        {"id": "d-1202-2", "date": "2026-12-02", "name": "키친플라워 초고속 전기주전자 1.8L",
         "price": 7900, "original": 19800, "discount": 60, "badge": "와우할인", "emoji": "☕",
         "features": ["스테인리스 304", "상품평 18,545 · 가성비 63%", "한 달간 3,000명 이상 구매", "내일(12/3) 도착"],
         "link": "https://link.coupang.com/a/i8STMOgtO0"},
        {"id": "d-1201-1", "date": "2026-12-01", "name": "자연퐁 솔잎 파워워시 주방세제 980ml × 2개",
         "price": 9100, "original": 17000, "discount": 46, "badge": "", "emoji": "🧼",
         "features": ["용기형 2개 구성", "상품평 6,245", "한 달간 3,000명 이상 구매"],
         "link": "https://link.coupang.com/a/i7dEXWpuvY"},
        {"id": "d-1201-2", "date": "2026-12-01", "name": "캐럿 이지 넥워머 (블랙/차콜)",
         "price": 4850, "original": 10900, "discount": 55, "badge": "와우할인", "emoji": "🧣",
         "features": ["프리사이즈", "상품평 5,264 · 4,000명 이상 만족", "한 달간 700명 이상 구매"],
         "link": "https://link.coupang.com/a/i7dH218eoC"},
        {"id": "d-1201-3", "date": "2026-12-01", "name": "칼자이스 렌즈 와이프 클리너 250개",
         "price": 16430, "original": 35000, "discount": 53, "badge": "와우할인", "emoji": "👓",
         "features": ["1개당 66원", "상품평 26,160", "안경·렌즈·모니터용"],
         "link": "https://link.coupang.com/a/i7dM2ew9zU"},
        {"id": "d-1130-1", "date": "2026-11-30", "name": "퍼실 디스크 라벤더 맥스 캡슐세제 52입",
         "price": 24320, "original": 65800, "discount": 63, "badge": "와우할인", "emoji": "🧺",
         "features": ["26개입 × 2통", "1입당 468원", "상품평 738"],
         "link": "https://link.coupang.com/a/i5zZpN8Jky"},
        {"id": "d-1130-2", "date": "2026-11-30", "name": "동원 순백 보리차 500ml × 20개",
         "price": 11800, "original": 48000, "discount": 75, "badge": "", "emoji": "🍵",
         "features": ["한 병 590원", "상품평 45,837 · 한 달 8,000명 이상 구매"],
         "link": "https://link.coupang.com/a/i5z355f1k4"},
        {"id": "d-1129-1", "date": "2026-11-29", "name": "테팔 인덕션 티타늄 멜로디 냄비세트 2개",
         "price": 49900, "original": 217500, "discount": 77, "badge": "", "emoji": "🍲",
         "features": ["인덕션 겸용", "정가 217,500원 → 49,900원"],
         "link": "https://link.coupang.com/a/i3TSmUcpXw"},
    ],
}

# ─────────────────────────── 소식 · 혜택 ───────────────────────────
news = {
    "updated": "2026-12-02",
    "items": [
        {"id": "n-samyang", "date": "2026-12-05", "cat": "공연", "hot": True,
         "title": "가족뮤지컬 '삼양동화' 전석 무료",
         "summary": "12월 5일(토) 오전 11시·오후 2시, 서산시문화회관 대공연장. 전래동화를 새로 풀어낸 옴니버스 가족뮤지컬로 전석 무료입니다. 네이버 예약으로 사전 예매 중이며 좌석이 조기 마감될 수 있습니다.",
         "meta": "서산문화재단 · 문의 041-681-3563",
         "link": "https://www.seosan.go.kr/culture/index.do", "linkLabel": "문화회관 공지 보기",
         "tags": ["아이와", "무료", "주말", "공연"]},
        {"id": "n-nangman", "date": "2026-12-11", "cat": "공연",
         "title": "힙합콘서트 '낭만비행' — 원슈타인 & 자이언티",
         "summary": "12월 11일(금) 19:30, 문화회관 대공연장. 90분 공연, 7세 이상 관람 가능. S석 40,000원·A석 30,000원이고 12월 1일 10시부터 온라인 예매가 열렸습니다.",
         "meta": "예매·문의 041-661-8031",
         "link": "https://www.seosan.go.kr/culture/index.do", "linkLabel": "예매·공연 안내",
         "tags": ["공연", "예매", "문화회관"]},
        {"id": "n-bird-expo", "date": "2026-12-02", "cat": "소식", "hot": True,
         "title": "서산, 2029년 세계조류박람회 유치 확정",
         "summary": "천수만과 서산버드랜드를 무대로 2029년 세계조류박람회를 서산에서 엽니다. 철새 도시로서 서산의 이름을 알릴 큰 행사입니다.",
         "meta": "서산시 · 천수만·서산버드랜드",
         "link": "https://birdland.seosan.go.kr/", "linkLabel": "서산버드랜드",
         "tags": ["소식", "천수만", "버드랜드"]},
        {"id": "n-parking", "date": "2026-12-01", "cat": "생활",
         "title": "예천지구 공영주차장 430면, 12월 중 임시 개방",
         "summary": "중앙호수공원 옆 예천동 1255-1에 지하 1층·지상 1층 430면 주차장이 12월 중 먼저 열립니다. 옥상 '초록광장'은 잔디가 자리 잡은 뒤 2027년 4월 전면 개방 예정입니다.",
         "meta": "서산시 · 2026-11-25 보도",
         "link": "https://www.seosan.go.kr", "linkLabel": "서산시 누리집",
         "tags": ["생활", "주차", "호수공원"]},
        {"id": "n-bus", "date": "2026-12-03", "cat": "교통",
         "title": "시내버스 노선 개편 주민설명회 — 12월 11일까지",
         "summary": "읍면동을 도는 설명회가 이어집니다. 12/3 성연면·석남동, 12/4 동문1동, 12/7 동문2동·수석동, 12/8 해미면, 12/11 고북면·음암면. 각 행정복지센터에서 열리며 누구나 참석할 수 있습니다.",
         "meta": "서산시 교통과 041-660-2366",
         "link": "https://www.seosan.go.kr", "linkLabel": "서산시 누리집",
         "tags": ["교통", "버스", "설명회"]},
        {"id": "n-voucher", "date": "2026-12-02", "cat": "혜택",
         "title": "서산사랑상품권 — 지류·모바일, 가맹점에서 현금처럼",
         "summary": "5천원·1만원 지류권과 충남상품권 chak 모바일권이 있습니다. 구매 할인율과 개인 한도는 시 공고·앱 안내를 확인하세요(시 누리집 안내 7%, 최근 보도 10%로 안내가 갈립니다). 이마트·롯데마트 같은 대규모점포는 가맹 제외입니다.",
         "meta": "서산시 일자리경제과 041-660-2351",
         "link": "https://www.seosan.go.kr/www/contents.do?key=5010", "linkLabel": "상품권 안내",
         "tags": ["혜택", "상품권", "지역화폐", "할인"]},
        {"id": "n-holiday", "date": "2026-12-02", "cat": "생활",
         "title": "휴일·야간 진료가 필요할 때",
         "summary": "서산의료원과 서산중앙병원 응급실은 연중 24시간입니다. 공휴일 당직 병원과 휴일지킴이약국은 서산시 보건소 페이지에서 당일 명단을 확인하세요.",
         "meta": "서산시 보건소 041-661-8100",
         "link": "https://www.seosan.go.kr/health/contents.do?key=335", "linkLabel": "당직·휴일진료",
         "tags": ["병원", "약국", "응급", "휴일"]},
        {"id": "n-bus-link", "date": "2026-12-02", "cat": "교통",
         "title": "버스 시간표·터미널 안내",
         "summary": "시외·고속버스 시간표와 요금은 서산공용버스터미널 홈페이지에서, 시내버스 요금과 노선 안내는 서산시 문화관광 교통안내 페이지에서 확인할 수 있습니다.",
         "meta": "서산공용버스터미널 1688-4813",
         "link": "http://www.seosanbus.co.kr", "linkLabel": "터미널 홈페이지",
         "link2": "https://www.seosan.go.kr/tour/contents.do?key=6210", "link2Label": "교통안내",
         "tags": ["교통", "버스", "시간표"]},
    ],
}

meta = {
    "siteName": "통키의 서산 톡톡",
    "tagline": "병원·마트·아이랑 갈 곳부터 오늘의 특가까지",
    "region": "충남 서산시",
    "updated": "2026-12-02",
    "placeCount": len(places),
    "blog": "https://blog.naver.com/wns9022",
    "sources": "카카오맵·네이버지도·구글 지도에서 확인한 주소·전화·영업시간과 서산시 누리집 공고를 바탕으로 했습니다. 영업시간은 2026-12-02 확인 기준이며, 방문 전 전화로 한 번 더 확인하세요.",
}

os.makedirs(DATA, exist_ok=True)

# 식당·카페·술집은 scripts/build_food.py 가 data/places-food.json 으로 따로 만들고,
# 여기서 합쳐 하나의 places.json 으로 내보낸다.
food_path = os.path.join(DATA, "places-food.json")
if os.path.exists(food_path):
    with open(food_path, encoding="utf-8") as f:
        food = json.load(f)
    have = {p["id"] for p in places}
    for p in food.get("items", []):
        if p["id"] not in have:
            places.append(p)
            have.add(p["id"])
    meta["placeCount"] = len(places)
    meta["tagline"] = "지금 문 연 식당·카페·술집부터 병원·마트·특가까지"
    meta["sources"] = ("카카오맵·구글 지도에서 확인한 주소·전화·영업시간과 서산시 누리집 공고를 바탕으로 했습니다. "
                       "식당·카페·술집의 요일별 영업시간은 2026-12-02 구글 지도 표시 기준이며, "
                       "방문 전 전화로 한 번 더 확인하세요.")

for name, obj in (("places", {"updated": "2026-12-02", "items": places}),
                  ("deals", deals), ("news", news), ("meta", meta)):
    with open(os.path.join(DATA, name + ".json"), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
print("places:", len(places))
from collections import Counter
print(Counter(p["cat"] for p in places))
print("with hours:", sum(1 for p in places if p["hours"]), "always:", sum(1 for p in places if p["always"]))
