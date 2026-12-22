#!/bin/bash
# batch.sh base opp seeds variants...
b=$1; o=$2; s=$3; shift 3
for p in "$@"; do python duel.py $b@$p $o $s; done
date
