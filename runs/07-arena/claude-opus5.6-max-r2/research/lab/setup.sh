#!/bin/bash
# 重建实验台：编译、导出地图、核对规则与官方 engine.py 一致。约半分钟。
set -e; cd "$(dirname "$0")"; mkdir -p data
g++ -O3 -march=native -std=c++20 -pthread lab.cpp -o lab
python export_maps.py 1000000 4000 data/train.txt      # 调参用
python export_maps.py 2000000 4000 data/test.txt       # 只用于检验
python export_maps.py 5000 150 data/ver_maps.txt && python gen_verify.py data/verify.txt
./lab verify data/ver_maps.txt data/verify.txt
