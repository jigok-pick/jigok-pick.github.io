#!/usr/bin/env bash
# 서산 톡톡을 GitHub 조직 저장소에 올리고 Pages를 켠다.
# 사용법:  ./deploy.sh <조직이름> [저장소이름]
# 예:      ./deploy.sh seosan-tongki seosan-life
#           → https://seosan-tongki.github.io/seosan-life/
set -euo pipefail
ORG="${1:-}"
REPO="${2:-seosan-life}"

if [ -z "$ORG" ]; then
  echo "사용법: ./deploy.sh <조직이름> [저장소이름]" >&2
  exit 1
fi

cd "$(dirname "$0")"

echo "▸ 데이터 검사"
python3 scripts/check_site.py

echo "▸ git 준비"
if [ ! -d .git ]; then
  git init -b main
fi
git add -A
git -c user.name="${GIT_AUTHOR_NAME:-tongki}" -c user.email="${GIT_AUTHOR_EMAIL:-tongki@users.noreply.github.com}" \
  commit -m "서산 톡톡: 서산 생활정보 + 오늘의 쿠팡 특가" || echo "  (커밋할 변경 없음)"

echo "▸ 저장소 확인/생성: $ORG/$REPO"
if ! gh repo view "$ORG/$REPO" >/dev/null 2>&1; then
  gh repo create "$ORG/$REPO" --public --source=. --remote=origin --push
else
  git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$ORG/$REPO.git"
  git push -u origin main
fi

echo "▸ GitHub Pages 켜기 (main 브랜치 / 루트)"
if ! gh api "repos/$ORG/$REPO/pages" >/dev/null 2>&1; then
  gh api -X POST "repos/$ORG/$REPO/pages" \
    -f "source[branch]=main" -f "source[path]=/" >/dev/null || true
fi
gh api -X PUT "repos/$ORG/$REPO/pages" \
  -f "source[branch]=main" -f "source[path]=/" >/dev/null || true

echo "▸ 배포 요청 완료. 1~2분 뒤 확인하세요:"
echo "   https://$ORG.github.io/$REPO/"
