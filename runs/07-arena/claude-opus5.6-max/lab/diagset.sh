#!/bin/bash
# diagset.sh 起始图 图数 策略 价值 配置...  每 3 个配置并行，打印对"突袭推演"的总胜率与咽喉图胜率
cd "$(dirname "$0")/.."; lo=$1; n=$2; P=$3; V=$4; shift 4; i=0
for c in "$@"; do ( timeout 58 lab/cpp/diag lab/maps_val.bin $lo $n $P $V $c > lab/dg_$$_$c.txt; awk -v c="$c" '/^全部/{a=$3} /最小割 1/{b=$4} /打满/{d=$3} /^产能/{p=$3"/"$4"/"$5"/"$6} END{printf "%-24s 全部 %s | 咽喉图 %s | 打满100 %s | 产能 %s\n", c, a, b, d, p}' lab/dg_$$_$c.txt; rm -f lab/dg_$$_$c.txt ) & i=$((i+1)); [ $((i%3)) -eq 0 ] && wait; done; wait
