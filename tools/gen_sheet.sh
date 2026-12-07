#!/bin/bash
# gen_sheet.sh — 제미나이(agy)로 시트 그림을 그린다. Codex 의 run_gen.sh 를 대신한다.
#
# 사용법: tools/gen_sheet.sh <work_dir> <ref_png> <key...>
#   <work_dir>/gen/<key>.txt  키마다 그림 설명문(입력)
#   <work_dir>/gen/<key>.log  래퍼 로그
#   <work_dir>/gen/<key>_1.jpg, _2.jpg …  그려진 그림(시각 순), <key>.jpg 는 가장 나중 것
#   같은 이름의 예전 결과는 덮어쓴다(다시 그리기).
#
# 한 장에 약 2.5분, 제미나이 주간 한도를 6~7% 쓴다. 키는 차례로 하나씩 돌린다.
# 남은 한도가 30% 밑이거나 읽을 수 없으면 STOP 하고 종료 코드 7 로 끝난다.
# 종료 코드: 0 모두 성공 · 1 실패 있음 · 2 사용법 오류 · 7 한도로 멈춤
#
# 환경 변수(시험용): AGY_RUN, AGY_BIN, GEN_SHEET_BRAIN_DIR
set -u

AGY_RUN="${AGY_RUN:-$HOME/.orca/bots/bot-4/skills/gemini-subcontract/agy_run.py}"
AGY_BIN="${AGY_BIN:-$HOME/.local/bin/agy}"
BRAIN="${GEN_SHEET_BRAIN_DIR:-$HOME/.gemini/antigravity-cli/brain}"
MIN_PCT=30

usage() {
  echo "사용법: $0 <work_dir> <ref_png> <key...>" >&2
  echo "  <work_dir>/gen/<key>.txt 에 그림 설명문이 있어야 해요." >&2
  exit 2
}

[ $# -ge 3 ] || usage
W="$1"; REF="$2"; shift 2
[ -d "$W" ] || usage
[ -f "$REF" ] || usage
W="$(cd "$W" && pwd)"
REF="$(cd "$(dirname "$REF")" && pwd)/$(basename "$REF")"
for k in "$@"; do
  [ -f "$W/gen/$k.txt" ] || { echo "설명문 없음: $W/gen/$k.txt" >&2; usage; }
done

T=""
cleanup() { [ -n "$T" ] && rm -rf "$T"; T=""; }
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# agy usage 의 제미나이 줄에서 남은 % 정수를 읽는다(못 읽으면 빈 문자열).
remaining_pct() {
  "$AGY_BIN" usage 2>/dev/null | python3 -I -c '
import re, sys
for line in sys.stdin:
    low = line.lower()
    if "gemini" in low and "remaining" in low:
        m = re.search(r"(\d+(?:\.\d+)?)\s*%", line)
        if m:
            print(int(float(m.group(1))))
            break
'
}

# 한도 확인. 부족하거나 못 읽으면 STOP(종료 7).
check_limit() {
  local pct
  pct="$(remaining_pct)"
  if [ -z "$pct" ]; then
    echo "STOP 제미나이 주간 남은 한도 확인 불가 (${MIN_PCT}% 미만으로 간주)"
    exit 7
  fi
  if [ "$pct" -lt "$MIN_PCT" ]; then
    echo "STOP 제미나이 주간 남은 한도 ${pct}% (${MIN_PCT}% 미만)"
    exit 7
  fi
}

# 로그의 마지막 AGY_RUN_SUMMARY 에서 brain 밖 막힌 대상을 한 줄씩 낸다.
# 요약을 못 읽으면 "?" 한 줄.
denied_outside() {
  python3 -I -c '
import json, sys
log, brain = sys.argv[1], sys.argv[2].rstrip("/")
last = None
try:
    with open(log, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("AGY_RUN_SUMMARY "):
                last = line[len("AGY_RUN_SUMMARY "):]
    data = json.loads(last)
    for d in data.get("denied", []):
        t = str(d.get("target", "")) if isinstance(d, dict) else str(d)
        if brain not in t:
            print(t)
except Exception:
    print("?")
' "$1" "$BRAIN"
}

# marker 보다 나중에 생긴 brain 의 jpg 를 수정 시각 순으로 NUL 구분 출력.
new_jpgs() {
  python3 -I -c '
import glob, os, sys
brain, marker = sys.argv[1], sys.argv[2]
since = os.stat(marker).st_mtime_ns
found = []
for p in glob.glob(os.path.join(glob.escape(brain), "*", "*.jpg")):
    try:
        ns = os.stat(p).st_mtime_ns
    except OSError:
        continue
    if ns > since:
        found.append((ns, p))
found.sort()
sys.stdout.buffer.write(b"".join(os.fsencode(p) + b"\0" for _, p in found))
' "$BRAIN" "$1"
}

check_limit

total=$#
ok=0
failed=()
for k in "$@"; do
  check_limit
  T="$(mktemp -d)"
  cp "$REF" "$T/ref.png"
  : > "$T/.start"
  # 시작 표시와 이후 파일의 수정 시각이 겹치지 않게 잠깐 둔다
  python3 -I -c 'import time; time.sleep(0.05)'

  (cd "$T" && python3 -I "$AGY_RUN" --timeout 600 --label "그림 $k" @"$W/gen/$k.txt") > "$W/gen/$k.log" 2>&1
  rc=$?

  bad=0
  if [ "$rc" -eq 3 ]; then
    outside="$(denied_outside "$W/gen/$k.log")"
    if [ -n "$outside" ]; then
      while IFS= read -r t; do
        echo "WARN $k 막힌 동작: $t"
      done <<< "$outside"
    fi
  elif [ "$rc" -ne 0 ]; then
    echo "FAIL $k rc=$rc"
    bad=1
  fi

  n=0
  last=""
  while IFS= read -r -d '' f; do
    n=$((n + 1))
    cp "$f" "$W/gen/${k}_$n.jpg"
    last="$W/gen/${k}_$n.jpg"
  done < <(new_jpgs "$T/.start")
  [ -n "$last" ] && cp "$last" "$W/gen/$k.jpg"

  if [ "$n" -eq 0 ] && [ "$bad" -eq 0 ]; then
    echo "FAIL $k rc=$rc (그림 0장)"
    bad=1
  fi

  cleanup
  echo "$k rc=$rc jpg=$n"
  if [ "$bad" -eq 0 ]; then ok=$((ok + 1)); else failed+=("$k"); fi
done

if [ "${#failed[@]}" -gt 0 ]; then
  echo "요약: 성공 $ok/$total, 실패: ${failed[*]}"
  exit 1
fi
echo "요약: 성공 $ok/$total, 실패 없음"
exit 0
