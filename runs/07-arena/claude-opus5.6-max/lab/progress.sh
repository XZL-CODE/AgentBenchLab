#!/bin/bash
# 训练进度快照：日志末尾 + EMA 权重对几个固定对手（C++ 内，约 10 秒）。用法：progress.sh 训练目录 [图数]
cd "$(dirname "$0")/.."; N=${2:-60}; A="timeout 55 lab/cpp/arena lab/maps_val.bin"; tail -2 $1/log.txt; W=$1/ema.bin
$A 0 $N $W:0:0:0:0:3 smart & $A 200 $N $W:0:0:0:0:3 srand & $A 400 $N $W:0:0:0:0:3 lab/weights/policy_early_t5.bin:0 & lab/cpp/opening lab/maps_val.bin 100 $W & wait; date
