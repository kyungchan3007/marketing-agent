#!/bin/sh
# 서비스 설정(context/brand.md)이 비어 있으면 AI에게 먼저 물어보라고 알려 준다. 설정이 끝나면 아무것도 하지 않는다.
f="${CLAUDE_PROJECT_DIR:-.}/context/brand.md"
[ -f "$f" ] || exit 0
if grep -Eq '^- 서비스 이름:[[:space:]]*$' "$f"; then
  echo "[서비스 설정 전] context/brand.md가 비어 있어요. 사용자의 질문에 먼저 짧게 답하고, 같은 답 안에서 이어서 GUIDE.md '0-1. 서비스 설정'의 첫 질문 묶음을 물어보세요. 사용자가 이 대화에서 이미 '나중에'라고 했다면 묻지 마세요."
fi
exit 0
