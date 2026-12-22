#!/bin/bash
# REPORT.md 里各版本/想法的对照表，4 核约 3 分钟。每行：对 alpha、对 beta 的胜率（留出地图 0-199，换边共 400 局，步数固定所以可精确复现）。
cd "$(dirname "$0")"; export MAPS=data/test.txt OPPS="alpha:28 beta"
P=opp=1,tw=1,carry=1; B=b1=80,b2=160; M=data/m0.theta:data/m0.evaly
xargs -P ${JOBS:-4} -L 1 bash -c 'r=$(./pool.sh ./lab "$1" 0 200 | cut -d% -f1-2 | tr "\n" " "); printf "%-34s %s%%\n" "$0" "$r"' <<LIST
v1_基础搜索 s3:data/l0.theta:data/x2.evalx:H=5,b1=60,b2=100,opp=1
+持久目标权重与延续 s3:data/g1.theta:data/g1.evalx:H=5,$P,$B
v2_+需求受限后勤+威胁评估 s3:data/h0.theta:data/y4.evaly:H=4,$P,$B
v3_+联合调参 s3:data/k1.theta:data/k1.evaly:H=4,$P,$B
+路径平均估值 s3:$M:H=4,lam=0.8,$P,$B
v4_+推演剪枝 s3:$M:H=4,lam=0.8,mg=0.3,$P,$B
v5_步数放宽,H=5 s3:$M:H=5,lam=0.8,mg=0.3,$P,b1=130,b2=300
v6_实战步数,对手份额20% s3:$M:H=4,lam=0.8,mg=0.3,$P,b1=30,b2=130
v5_实战步数,对手份额35% s3:$M:H=4,lam=0.8,mg=0.3,$P,b1=55,b2=105
无效:查表评估z1(对照v2) s3:data/h0.theta:data/z1.evalz:H=4,$P,$B
无效:推演里超额进攻(对照v2) s3:data/o2.theta:data/y4.evaly:H=4,$P,$B
无效:按拟合度选对手模型(对照v5) s3:$M:H=5,lam=0.8,mg=0.3,$P,fit=1,topk=2,b1=130,b2=300
无效:剪枝过紧0.05(对照v4) s3:$M:H=4,lam=0.8,mg=0.05,$P,$B
不搜索只用策略 pol:data/m0.theta
LIST
