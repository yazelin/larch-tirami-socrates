#!/bin/bash
# 三條路線並行：vn/test/routes.sh <網址> <輸出資料夾> [其他參數]
cd "$(dirname "$0")/../.."; U=$1; O=$2; shift 2; mkdir -p $O; P=()
for r in ea eb ebback; do timeout ${T:-400} node vn/test/play.mjs "$U" --route=$r --lines --shots=$O/$r "$@" > $O/$r.log 2>&1 & P+=($!); done
R=0; for p in "${P[@]}"; do wait $p || R=1; done; for r in ea eb ebback; do echo "== $r"; grep -E "▶|✗|✔|選|句數|超出|Error|沒有$" $O/$r.log | cut -c1-300; done; exit $R
