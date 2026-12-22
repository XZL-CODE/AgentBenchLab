#!/bin/bash
# 对一组"非自身"对手评估某个配置：cfg.sh 图数 配置...   （每个对手单线程并行，约 10~20 秒）
cd "$(dirname "$0")/.."; n=$1; shift; A="timeout 55 lab/cpp/arena lab/maps_val.bin"
for c in "$@"; do ( ($A 0 $n $c raider:10 & $A 300 $n $c elite & $A 600 $n $c lab/weights/policy_early_t5.bin:0:0:0:0:3 & wait) | sed 's/.* 对 \([^:]*:*[0-9]*\).*胜率\([0-9.]*\)%.*/\1 \2/' | awk -v c="$c" '{s+=$2; o=o" "$1"="$2} END{printf "%-46s 平均%.1f |%s\n", c, s/NR, o}' ); done
