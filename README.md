# 통키의 서산 톡톡

충남 서산 생활정보(식당·카페·술집·병의원·약국·마트·시장·아이랑 갈 곳·나들이)와 오늘의 쿠팡 파트너스 특가를
한 화면에 모은 정적 웹앱입니다. 빌드 도구 없이 HTML/CSS/JS와 JSON 데이터만으로 동작합니다.

핵심 화면은 **'지금 문 연 가게'** 입니다. 홈 상단 초록 카드나 히어로의 `🔥 지금 문 연 가게 보기`를 누르면
`#/life?open=1` 로 이동해, 그 시각에 실제로 영업 중인 가게만 보여 줍니다. 자정을 넘겨 여는 술집·야식집
(`19:00~04:00`)은 어제 시작된 영업으로 이어서 판정하고, 24시간 매장은 `always: true`로 표시합니다.

- 앱 진입: `index.html`
- 모바일은 하단 탭바, 데스크톱은 2~3열 카드 그리드
- 지금 영업 중 판정은 브라우저에서 **KST 기준**으로 계산합니다 (서버 불필요)
- 즐겨찾기는 `localStorage`, 가까운 순은 `navigator.geolocation`

## 폴더

```
index.html            화면 전체 (앱 셸, 시트, 설치 안내 모달)
css/style.css         디자인 토큰과 전체 스타일
js/app.js             라우팅·필터·검색·영업상태·즐겨찾기·거리계산
data/places.json      전체 132곳 (생활정보 51 + 식당·카페·술집 81) — build_data.py가 병합해 생성
data/places-food.json 식당·카페·술집 81곳 원본 (build_food.py가 생성)
scripts/build_food.py 식당·카페·술집 데이터 빌더 (구글 지도 수집값 + 카카오 역지오코딩 주소)
data/deals.json       쿠팡 파트너스 특가 (오늘 + 아카이브)
data/news.json        공연·혜택·교통·생활 소식
data/meta.json        사이트 이름·기준일·출처
assets/               히어로 일러스트(hero.jpg), OG 이미지, 앱 아이콘
scripts/build_data.py 데이터 생성 스크립트 (표를 고치고 다시 실행)
scripts/check_site.py 데이터·파일 정적 검사
deploy.sh             조직 저장소 생성 → 푸시 → GitHub Pages 켜기
```

## 데이터 형식

`places.json`

```json
{
  "id": "cham-ent",
  "name": "참이비인후과의원",
  "cat": "medical",            // food | cafe | bar | medical | pharmacy | mart | kids | nature | life
  "sub": "이비인후과",
  "region": "city",            // city(시내권) | seongyeon(성연·테크노) | outer(대산·해미·기타)
  "addr": "충남 서산시 호수공원6로 53",
  "phone": "041-669-8275",
  "lat": 36.773348, "lng": 126.449511,
  "map": "http://place.map.kakao.com/24484011",   // 식당·카페·술집은 map.kakao.com 검색 링크
  "hours": {
    "mon": ["09:00", "21:00"],              // 영업 시작, 종료
    "tue": ["09:00", "19:00"],
    "sat": ["09:00", "14:00", "13:00", "14:00"], // 4번째·5번째 값은 휴게시간(선택)
    "sun": []                                // 빈 배열 = 휴무
  },
  "hoursNote": "",             // 시간 옆에 붙는 안내 (예: 응급실 24시간)
  "always": false,             // true면 '상시 개방' (공원·산책로)
  "emergency": false,          // true면 응급실 24시 배지 + 휴진일에도 응급실 안내
  "tags": ["이비인후과", "야간진료"],
  "desc": "월·수요일은 21:00까지 …",
  "pick": true                 // 홈 '통키가 자주 가는 곳' 노출
}
```

`hours`가 `null`이면 '시간 확인'으로 표시하고 영업 상태를 계산하지 않습니다.

자정을 넘기는 영업은 `["19:00", "04:00"]` 처럼 **마감이 오픈보다 이른 형태**로 적습니다.
`statusOf()`는 ① 오늘 오픈 시각~23:59는 영업 중, ② 00:00~마감 사이는 어제 요일의 영업이 이어지는지로
판정해 `지금 영업 중 · 새벽 04:00까지` 로 표시합니다. 24시간 매장은 `always: true`(또는 하루 전부
`["00:00","24:00"]`)로 두면 `24시간 영업 중`이 됩니다.

## 식당·카페·술집 데이터 갱신

1. `python3 scripts/fetch_food_raw.py`, `fetch_food_raw2.py` 로 `maps places` 수집값을 `data/raw-food/`에 모읍니다.
2. `scripts/build_food.py` 의 `SEL` 표에 가게를 추가·수정하고 `python3 scripts/build_food.py` 실행.
   (카카오 역지오코딩 주소는 `data/geo-cache.json`에 캐시, 표기 오류는 `OVERRIDES`에서 보정)
3. `python3 scripts/build_data.py` 로 `places-food.json`을 `places.json`에 병합,
   `python3 scripts/check_site.py` 로 검사 후 커밋·푸시.

`deals.json`

```json
{
  "updated": "2026-12-02",
  "disclosure": "이 페이지의 쿠팡 링크는 …",
  "items": [{
    "date": "2026-12-02", "name": "…", "price": 7900, "original": 36000,
    "discount": 78, "badge": "와우할인", "emoji": "🥭",
    "features": ["100ml당 165원"], "link": "https://link.coupang.com/a/…"
  }]
}
```

- `updated`와 같은 `date`의 상품이 '오늘의 특가'로, 나머지는 아카이브로 보입니다.
- `link`는 **실제 검증된 쿠팡 파트너스 링크만** 넣습니다. 임의로 만들지 않습니다.
- 모든 특가 화면에 대가성 문구(`disclosure`)가 자동으로 표시됩니다.

## 매일 갱신하는 방법

1. 새 특가 3건을 `data/deals.json`의 `items` 맨 앞에 추가하고 `updated`를 오늘 날짜로 바꿉니다.
   (이전 상품은 그대로 두면 자동으로 아카이브로 내려갑니다.)
2. 소식이 있으면 `data/news.json`에 항목을 추가합니다.
3. `python3 scripts/check_site.py` → `git add -A && git commit && git push`
   GitHub Pages가 1~2분 안에 반영합니다.
4. 표에서 한 번에 고치고 싶으면 `scripts/build_data.py`를 수정한 뒤 `python3 scripts/build_data.py`.

## 배포

현재 저장소에는 원격이 연결되어 있지 않습니다. 공개 주소에 개인 GitHub 아이디가 드러나지 않도록
**조직(organization) 저장소**로 올립니다.

```bash
./deploy.sh seosan-tongki          # → https://seosan-tongki.github.io/seosan-life/
```

`deploy.sh`는 데이터 검사 → 커밋 → 조직 저장소 생성/푸시 → Pages 활성화까지 합니다.
조직은 GitHub 웹에서 먼저 만들어 두어야 합니다(무료 플랜 가능).

## 정보 출처

- 주소·전화·좌표: 카카오맵 장소 API·역지오코딩, 네이버지도, 구글 지도 (2026-12-02 확인)
- 요일별 진료·영업시간: 네이버지도 플레이스, 구글 지도, 서산시 보건소 당직 안내
- 식당·카페·술집 81곳: 구글 지도 장소 검색(가게명·전화·좌표·요일별 영업시간) + 카카오 역지오코딩 도로명 주소
  — 배달앱 등록 여부는 가게별로 확인할 수 없어 표기하지 않고, 대신 전화번호로 바로 연결되게 했습니다.
- 공연·혜택·교통 소식: 서산시청·서산문화회관 공고, 지역 언론 보도
- 특가: 2026-12-02·12-01·11-30·11-29 쿠팡 화면 확인값 (와우할인 여부 포함)

영업시간과 가격은 바뀔 수 있으므로 화면에도 "방문 전 확인" 안내를 함께 표시합니다.
