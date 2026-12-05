#!/usr/bin/env bash
set -u
. "$HOME/.cargo/env" 2>/dev/null; export PATH="$HOME/.cargo/bin:$PATH"
export RUSTUP_AUTO_INSTALL=0 CARGO_TERM_COLOR=never
D=~/bench-scratch/2026-12-04; L=$D/logs/ehgraph_retry; mkdir -p $L
log(){ echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $*" | tee -a $L/runner.log; }
l1(){ cut -d' ' -f1 /proc/loadavg; }
log "START pid=$$ load=$(cat /proc/loadavg)"
ok=0
for i in $(seq 1 16); do   # up to ~45 min, 3-min polls
  if awk -v l=$(l1) 'BEGIN{exit !(l<8)}'; then ok=1; break; fi
  log "waiting: load=$(cat /proc/loadavg); top: $(ps -eo pcpu,comm --sort=-pcpu | sed -n 2,4p | tr -s ' ' | tr '\n' ';')"
  sleep 180
done
[ $ok = 1 ] || { log "SKIPPED: load still high after wait"; exit 5; }
cd $D/ehgraph
{ rustc --version; cargo --version; git rev-parse HEAD; } > $L/toolchain.txt 2>&1
run(){ local n=$1; shift
  log "BEGIN $n load=$(cat /proc/loadavg) :: $*"
  /usr/bin/time -v -o $L/$n.time timeout 3h "$@" > $L/$n.log 2>&1; local rc=$?
  echo $rc > $L/$n.rc; log "END $n rc=$rc load=$(cat /proc/loadavg)"; }
run ehgraph_compile cargo bench -p ehgraph --bench perf --no-run
run ehgraph_perf_50k cargo bench -p ehgraph --bench perf -- --elements 50000 --check --json $L/ehgraph_perf_50k.json
run ehgraph_perf_1m cargo bench -p ehgraph --bench perf -- --elements 1000000 --check --json $L/ehgraph_perf_1m.json
du -sh $D > $L/scratch_size.txt
log DONE
