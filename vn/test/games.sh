#!/bin/bash
# 所有小遊戲並行跑一遍：vn/test/games.sh <網址> <截圖資料夾> [play.mjs 的其他參數]
cd "$(dirname "$0")/../.."; U=$1; O=$2; shift 2; mkdir -p "$O"; P=()
for g in howto,map,look_court look_park,look_office look_work,talk_han talk_gao,talk_xia talk_he,timeline photo,report,rank talk_final; do
  timeout 170 node vn/test/play.mjs "$U" --game=$g --shots="$O/${g%%,*}" "$@" > "$O/${g%%,*}.log" 2>&1 & P+=($!); done
r=0; for p in "${P[@]}"; do wait $p || r=1; done; cat "$O"/*.log; exit $r
