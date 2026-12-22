#!/bin/bash
# 对一组不同风格的对手各打一轮，汇总平均胜率。用法：./pool.sh 二进制 机器人 起始地图 地图数
BIN=$1; BOT=$2; LO=$3; CNT=$4; shift 4; OPP=${OPPS:-"alpha:28 beta rush:0 blob:data/m0.theta"}
THREADS=1 $BIN match ${MAPS:-data/train.txt} $LO $CNT $BOT $OPP | awk -v b="$BOT" '{for(i=1;i<=NF;i++) if($i ~ /%$/){printf "%s ", $i; s+=$i; n++; break}} END{printf " 平均 %.1f  %s\n", s/n, b}'
