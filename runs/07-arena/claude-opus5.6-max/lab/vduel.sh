#!/bin/bash
# 只换价值网络的正面对比（顺序搜索 25 次推演）：vduel.sh 新价值 旧价值 图数 [新策略] [旧策略]；拆成 2 份并行
cd "$(dirname "$0")/.."; P=${4:-lab/final_policy.bin}; Q=${5:-lab/final_policy.bin}; C=seq:25:2:4:3; A="timeout 58 lab/cpp/arena lab/maps_val.bin"; h=$(($3/2))
($A 0 $h $P+$C@$1 $Q+$C@$2 & $A 500 $h $P+$C@$1 $Q+$C@$2 & wait) | sed 's/.*胜\([0-9]*\) 平\([0-9]*\) 负\([0-9]*\) .*/\1 \2 \3/' | awk -v a="$1" -v b="$2" '{w+=$1;d+=$2;l+=$3} END{n=w+d+l;p=(w+d/2)/n;printf "%s 对 %s：%d局 %d/%d/%d 胜率%.1f%% ±%.1f\n",a,b,n,w,d,l,100*p,196*sqrt(p*(1-p)/n)}'
