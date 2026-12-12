#!/usr/bin/env bash
# Bench runner for MS-A2, 2026-12-04. Read-only w.r.t. existing checkouts; no ports, no kind, no installs.
set -u
[ -f "$HOME/.cargo/env" ] && . "$HOME/.cargo/env"
export PATH="$HOME/.cargo/bin:$PATH"
command -v cargo >/dev/null || { echo "ABORT: cargo not on PATH"; exit 4; }
D=~/bench-scratch/2026-12-04
L=$D/logs
mkdir -p "$L"
export RUSTUP_AUTO_INSTALL=0
export CARGO_TERM_COLOR=never
stamp(){ date -u +%Y-%m-%dT%H:%M:%SZ; }
log(){ echo "$(stamp) $*" | tee -a "$L/runner.log"; }

log "START runner pid=$$"
[ -x /usr/bin/time ] || { log "ABORT: /usr/bin/time missing"; exit 2; }

# Guard: no bench source should open sockets.
if grep -nE 'TcpListener|UdpSocket|\.bind\(|serve\(' \
    $D/ehdb/crates/*/benches/*.rs $D/ehgraph/crates/ehgraph/benches/perf.rs > "$L/port_guard.txt" 2>&1; then
  log "ABORT: socket/bind usage found in bench sources (see port_guard.txt)"; exit 3
fi
log "port guard clean"
ss -ltnp > "$L/ss_before.txt" 2>&1

{ hostname; lscpu; grep MemTotal /proc/meminfo; uname -a; } > "$L/machine.txt" 2>&1

run(){ # name, dir, cmd...
  local name=$1 dir=$2; shift 2
  log "BEGIN $name :: $*"
  ( cd "$dir" && /usr/bin/time -v -o "$L/$name.time" timeout 4h "$@" ) > "$L/$name.log" 2>&1
  local rc=$?
  log "END $name rc=$rc"
  echo "$rc" > "$L/$name.rc"
}

# ---- ehdb ----
cd $D/ehdb
cargo --version > "$L/ehdb_toolchain.txt" 2>&1; rustc --version >> "$L/ehdb_toolchain.txt" 2>&1
run ehdb_compile $D/ehdb cargo bench --workspace --no-run
for t in ehdb-catalog:snapshots ehdb-feed:drain ehdb-l0:l0_engine ehdb-l0:vector_query \
         ehdb-reference:engine_micro ehdb-reference:local_runtime ehdb-service:local_scan_service \
         ehdb-storage:local_store ehdb-transaction:reference_models; do
  c=${t%%:*}; b=${t##*:}
  run "ehdb_${b}" $D/ehdb cargo bench -p "$c" --bench "$b"
done
# keep criterion estimates
tar czf "$L/ehdb_criterion.tgz" -C $D/ehdb/target criterion 2>>"$L/runner.log" || log "no criterion dir"

# ---- ehgraph ----
cd $D/ehgraph
cargo --version > "$L/ehgraph_toolchain.txt" 2>&1; rustc --version >> "$L/ehgraph_toolchain.txt" 2>&1
run ehgraph_compile $D/ehgraph cargo bench -p ehgraph --bench perf --no-run
run ehgraph_perf_50k $D/ehgraph cargo bench -p ehgraph --bench perf -- --elements 50000 --check --json $L/ehgraph_perf_50k.json
run ehgraph_perf_1m  $D/ehgraph cargo bench -p ehgraph --bench perf -- --elements 1000000 --check --json $L/ehgraph_perf_1m.json

ss -ltnp > "$L/ss_after.txt" 2>&1
du -sh $D > "$L/scratch_size.txt" 2>&1
log "DONE"
