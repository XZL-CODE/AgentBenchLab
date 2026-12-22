#!/bin/bash
# 编译试验台，用与 Python 版对应的最终配置评测。它只算理论码长，不产生压缩串。
#
#   bash dev/lab/run.sh text   samples/*.txt
#   bash dev/lab/run.sh wide   samples/prose_zh.txt
#   bash dev/lab/run.sh binary dev/corpus/bin/*.bin
#   bash dev/lab/run.sh text samples/*.txt sweep="lrmin=0.01;lrmin=0.03"      一次比较多个参数
#   bash dev/lab/run.sh text samples/*.txt mode=gain cand=o5,wxw,cola         加一个上下文的收益
#   bash dev/lab/run.sh text samples/*.txt mode=drop                          去掉一个上下文的代价
#
# 上下文的名字和定义在 hist.h 末尾；试验台读不到的“未来”要靠自己留意，收益以 Python 版能还原为准。
here=$(cd "$(dirname "$0")" && pwd); kind=$1; shift
files=(); extra=()
for a in "$@"; do if [ -f "$a" ]; then files+=("$(realpath "$a")"); else extra+=("$a"); fi; done
cd "$here" || exit 1
[ -x ./lab ] && [ ./lab -nt lab.cpp ] && [ ./lab -nt hist.h ] && [ ./lab -nt bexp.h ] ||
  g++ -std=c++20 -O3 -march=native -ffast-math -o lab lab.cpp -lpthread || exit 1
common="hk=7 lim=10 smd=0.05 dpd=0.214 dcap=90 apmw=0.95 apmr=0.028 aw1=0.33 aw2=0.335 l2min=0.0028 early=4 en=2 sst=0.01 skips=0.01 mr=0 m4=0.2"
case $kind in
  text) set -- ctx=o1,w0,fc12,ww,fcw8,fc4,p3,o6,x4,o2,sl,lft,q2,ttt,h1,Iwt nox=fc12,fcw8,o2,p3,q2,x4 noy=lft,o6,ttt,h1 \
          sel=c0,cls,ord,sl2,kn tree=3 numx=1 lrmin=0.02 m2=0.2 ;;
  wide) set -- ctx=o1,u0,u2,u1,o2,ww,o3,o6,p3,x4,w0,tt,ux3,o8,h6,fc4 nox=u2,o2,o3,p3,x4,ux3 noy=o6,tt,o8,h6 \
          sel=c0,cls,ord,c1,c2 tree=4 numx=1 lrmin=0.012 m2=0.2 ;;
  binary) export WORD=1; set -- ctx=o1,s24,s4,fm6,b4,w0,o3,i1 noy=s4,b4,w0,o3,i1 sel=c0,rc3,c2 bin=1 tree=5 numx=0 \
          LTH=1.2 bmask=181 lrmin=0.014 ;;
  *) sed -n '2,13p' "$0"; exit 1 ;;
esac
./lab "${files[@]}" "$@" $common jobs=2 "${extra[@]}"
