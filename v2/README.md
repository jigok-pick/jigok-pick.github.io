# 지곡픽 v2 (미리보기) — 직원 전용 테스트 페이지

- 주소: `https://jigok-pick.github.io/v2/` (검색 비노출: `robots` `noindex, nofollow, noarchive`)
- 정식 지곡픽(`/`) 파일은 이 폴더 작업으로 바꾸지 않는다. 이 폴더(`v2/`) 안의 파일만 수정한다.
- 계측 스크립트 없음 (Abacus·GA4 미포함).

## 구성
- `index.html` — 페이지 전체 (HTML + CSS + JS 한 파일). 외부 라이브러리 없음.
  - 날씨: Open-Meteo 현재·시간대별(지금~+24h) 예보 (위도 36.890, 경도 126.447 · 충남 서산 지곡, `Asia/Seoul`). 브라우저가 직접 호출하며 키·비용 없음. 실패 시 안내 문구와 `다시 시도` 버튼.
  - 실시간 검색어: `v2/trends.json`을 읽어 한 줄 티커로 1~10위 순환, 탭하면 TOP 10 펼침.
  - 4칸 메뉴: 버스 → `../#bus` · 식사 → `../#menu` · 새벽식당 → `../#night` (정식 지곡픽의 해당 탭) · 핫딜 → `v2` 안의 시트(`#deals`)에서 `../data/deals.json`을 읽어 표시(사진 있는 상품만, 기존 쿠팡 링크 유지, 대가성 문구 포함).
  - 교대근무 캘린더: `localStorage`(`jigok_v2_shifts_v1`)에만 저장. 근무 배지(주간·야간·비번·휴무·연차·특근), 한 줄 메모, 월 요약, 교대 패턴 빠른 채우기(주2·야2·비2 순환 / 평일 주간·주말 휴무 / 이 달 초기화).
  - 다크모드 토글: `localStorage` `jigok_v2_theme` (없으면 기기 설정을 따름).
- `trends.json` — 실시간 검색어 초기 데이터. `items`(rank·keyword 10개), `updated`, `updatedLabel`, `source`.
  - 갱신은 `https://api.signal.bz/news/realtime`의 `top10`에서 뽑아 `trends.json`만 다시 쓰면 된다 (자동 갱신 워크플로우는 아직 없음).

## 주의
- `.share-btn` / `[data-share]` 같은 클래스명은 쓰지 않는다 (광고·SNS 차단 필터 회피).
- 날씨·실검·버스·식사·새벽식당·교대근무 캘린더에는 광고·쿠팡 링크를 넣지 않는다. 쿠팡 링크는 핫딜 칸 안에만 둔다.
- `/`에서 `/v2/`로 가는 링크를 만들지 않는다.
