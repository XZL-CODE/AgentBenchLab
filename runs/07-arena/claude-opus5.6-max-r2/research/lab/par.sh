#!/bin/bash
# 并行跑多组互不依赖的对局：每行一组 "地图数 A B"，每组单线程，最多 JOBS 组同时跑（默认 3，给别的进程留一个核）
# 用法：./par.sh [起始地图下标] <<< "300 botA botB"
LO=${1:-0}; MAPS=${MAPS:-data/train.txt}
grep -v '^\s*$' | THREADS=1 xargs -P ${JOBS:-3} -L 1 bash -c './lab match '"$MAPS $LO"' "$0" "$1" "$2"'
