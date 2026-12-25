#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# usage: [CLIPS=dir] [DUR=seconds] venus-run.sh N [extra ffmpeg opts]
# N concurrent real-time hardware decodes of CLIPS/clip01.mp4 .. clip24.mp4 (default dir ~/videos, DUR default 10)
N=$1; shift
CLIPS=${CLIPS:-$HOME/videos}
klog() { dmesg 2>/dev/null || sudo -n dmesg; }
c0=$(klog | grep -c "can't support"); b0=$(klog | grep -ciE 'sys error|smmu|fault')
pids=()
for i in $(seq 1 $N); do
  f=$(printf "$CLIPS/clip%02d.mp4" $(( (i-1)%24+1 )))
  ffmpeg -hide_banner -nostdin -loglevel error -re -c:v hevc_v4l2m2m "$@" -i "$f" -t ${DUR:-10} -an -f null - -progress /tmp/p$i.txt >/tmp/e$i.txt 2>&1 &
  pids+=($!)
done
wait "${pids[@]}"
ok=0
for i in $(seq 1 $N); do
  fr=$(grep '^frame=' /tmp/p$i.txt 2>/dev/null | tail -1 | cut -d= -f2)
  [ "${fr:-0}" -ge $(( ${DUR:-10}*235/10 )) ] && ok=$((ok+1))
  [ "${fr:-0}" -lt $(( ${DUR:-10}*235/10 )) ] && echo "s$i frames=${fr:-0} $(head -c 120 /tmp/e$i.txt | tr '\n' ' ')"
done
echo "N=$N ok=$ok cant=$(( $(klog | grep -c "can't support") - c0 )) bad=$(( $(klog | grep -ciE 'sys error|smmu|fault') - b0 ))"
