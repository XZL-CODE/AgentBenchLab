#!/bin/bash
# duel.sh 图数 基准配置 配置... ：每个配置打 基准 与 突袭推演 两组（互不重叠的图），3 组并行
cd "$(dirname "$0")/.."; n=$1; BASE=$2; shift 2; A="timeout 58 lab/cpp/arena lab/maps_val.bin"; i=0; OFF=${OFF:-0}
for c in "$@"; do ( x=$($A $((500+OFF)) $n $c $BASE | sed 's/.*胜率\([0-9.]*\)%.*/\1/'); y=$($A $((0+OFF)) $n $c raider:10 | sed 's/.*胜率\([0-9.]*\)%.*/\1/'); echo "$(echo $c | sed "s#lab/##g") 对基准 $x 对突袭推演 $y" ) & i=$((i+1)); [ $((i%3)) -eq 0 ] && wait; done; wait
