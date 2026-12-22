#!/bin/bash
# 一次性编译研发工具并生成地图（约 1 分钟）。需要 g++ 与支持 AVX-512 的 x86 CPU（nn.h 的矩阵乘用了 AVX-512）。
cd "$(dirname "$0")/cpp" || exit 1
F="-O3 -march=native -ffast-math -std=c++20 -pthread -DSMD=32 -DSML=1"; S="-O2 -march=native -std=c++20 -shared -fPIC"
(g++ $F -o arena arena.cpp & g++ $F -o train train.cpp & g++ $F -o vlearn vlearn.cpp & g++ $F -o diag diag.cpp & wait)
(g++ $F -o distill distill.cpp & g++ $F -o tunehp tunehp.cpp & g++ -O2 -march=native -o gradcheck gradcheck.cpp & g++ $S -DLL=3 -o libnn.so nnlib.cpp & wait)
(g++ $S -o libsim.so simlib.cpp & g++ $S -o libraider.so raiderlib.cpp & g++ $S -DSMD=32 -DSML=1 -o libhy.so hylib.cpp & wait)
cd ..; [ -f maps_val.bin ] || python3 dump_maps.py 100000 1000 maps_val.bin 1; [ -f maps_train.bin ] || python3 dump_maps.py 1000000 60000 maps_train.bin 2
echo "完成"
