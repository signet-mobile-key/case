#!/usr/bin/env bash
# render.sh - reproducible render runner for the Signet One Blender pipeline.
#
#   renders/render.sh [draft|final] [TARGET] [OUTDIR] [options]
#
# TARGET (positional, optional):
#   all | shot1,shot2,...     still shots (default: all stills)
#   N                         animation frame count (implies --anim turntable
#                             unless --anim is given)
#   anim:NAME:N               animation NAME (turntable|exploded), N frames
#
# Options:
#   --remote                  opt-in split between this machine and a remote
#                             render slave (ssh, BatchMode). Local rendering is
#                             the default; --remote requires RENDER_REMOTE_HOST
#                             (and optionally RENDER_SSH_KEY) to be set. Falls
#                             back to local-only if remote is unreachable or
#                             fails.
#   --remote-share F          fraction of work sent to remote, 0..1 (default:
#                             auto — 0.60 when remote resolves to CUDA, 0.20
#                             when remote falls back to CPU)
#   --remote-batch N          still shots per remote Blender job (default 2)
#   --remote-frame-batch N    animation frames per remote Blender job (default 6)
#   --anim NAME               turntable | exploded (animation mode)
#   --frames N                animation length in frames (default 120)
#   --shots LIST              shot list (alternative to positional TARGET)
#   --res WxH                 override resolution (e.g. 640x640)
#   --samples N               override Cycles samples
#   --threads N               override Cycles CPU threads (both machines)
#   --device auto|cpu|cuda    Cycles device for local and remote rendering
#                             (default: local auto = CUDA when this machine has
#                             a CUDA-capable Blender/GPU, otherwise cpu; remote
#                             auto = CUDA when the configured remote host has a
#                             CUDA-capable Blender, otherwise cpu). Explicit
#                             local cuda fails clearly if no CUDA device exists.
#   --blender PATH            local Blender binary (implies BLENDER_BIN/BLENDER)
#   --encode                  after an animation, encode loop + poster
#                             (uses Blender's built-in FFmpeg, no system ffmpeg)
#   --encode-format FMT       webm (VP9) | mp4 (H.264) | both (default both)
#   --web                     after stills, also write web-ready 1200 px
#                             WebP + optimized PNG copies via make_web.py
#   --web-dir DIR             destination for --web (default renders/web)
#   -h | --help
#
# OUTDIR default: renders/drafts (draft) or renders/final (final).
#
# Environment overrides:
#   BLENDER_BIN (or BLENDER), RENDER_REMOTE_HOST (unset by default; opt-in),
#   RENDER_SSH_KEY (optional; default uses ssh-agent/config),
#   RENDER_REMOTE_BLENDER (default: auto -> /opt/blender-4.3.2/blender then
#   /usr/bin/blender on the remote host), LOCAL_DEVICE (auto|cpu|cuda, default
#   auto = CUDA when available, else CPU), REMOTE_DEVICE (auto|cpu|cuda,
#   default auto), RENDER_REMOTE_SHARE (unset = auto: 0.60
#   CUDA / 0.20 CPU), RENDER_REMOTE_BATCH (2),
#   RENDER_REMOTE_FRAME_BATCH (6)

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CASE_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BLENDER="${BLENDER_BIN:-${BLENDER:-/usr/bin/blender}}"
REMOTE_HOST="${RENDER_REMOTE_HOST:-}"
SSH_KEY="${RENDER_SSH_KEY:-}"
REMOTE_BLENDER="${RENDER_REMOTE_BLENDER:-}"
LOCAL_DEVICE="${LOCAL_DEVICE:-auto}"
REMOTE_DEVICE="${REMOTE_DEVICE:-auto}"
REMOTE_SHARE="${RENDER_REMOTE_SHARE:-}"
REMOTE_SHARE_EXPLICIT=0
if [ -n "$REMOTE_SHARE" ]; then REMOTE_SHARE_EXPLICIT=1; fi
REMOTE_BATCH="${RENDER_REMOTE_BATCH:-2}"
REMOTE_FRAME_BATCH="${RENDER_REMOTE_FRAME_BATCH:-6}"
SSH_OPTS=(-o BatchMode=yes -o StrictHostKeyChecking=accept-new
          -o ConnectTimeout=10 -o ServerAliveInterval=30)
if [ -n "$SSH_KEY" ]; then
  SSH_OPTS=(-i "$SSH_KEY" "${SSH_OPTS[@]}")
fi

usage() { sed -n '2,/^[^#]/{/^#/p;}' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; }

QUALITY="draft"
TARGET=""
OUTDIR=""
REMOTE=0
ANIM=""
FRAMES=""
RES=""
SAMPLES=""
THREADS=""
ENCODE=0
ENCODE_FORMAT="both"
WEB=0
WEB_DIR=""
SHOTS_OPT=""
DEVICE_OPT=""

while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --blender) BLENDER="$2"; shift 2 ;;
    --device) DEVICE_OPT="$2"; shift 2 ;;
    --remote) REMOTE=1; shift ;;
    --remote-share) REMOTE_SHARE="$2"; REMOTE_SHARE_EXPLICIT=1; shift 2 ;;
    --remote-batch) REMOTE_BATCH="$2"; shift 2 ;;
    --remote-frame-batch) REMOTE_FRAME_BATCH="$2"; shift 2 ;;
    --encode) ENCODE=1; shift ;;
    --encode-format) ENCODE_FORMAT="$2"; shift 2 ;;
    --web) WEB=1; shift ;;
    --web-dir) WEB_DIR="$2"; shift 2 ;;
    --anim) ANIM="$2"; shift 2 ;;
    --frames) FRAMES="$2"; shift 2 ;;
    --shots) SHOTS_OPT="$2"; shift 2 ;;
    --res) RES="$2"; shift 2 ;;
    --samples) SAMPLES="$2"; shift 2 ;;
    --threads) THREADS="$2"; shift 2 ;;
    --outdir) OUTDIR="$2"; shift 2 ;;
    --quality) QUALITY="$2"; shift 2 ;;
    -*) echo "ERROR: unknown option $1" >&2; usage >&2; exit 2 ;;
    *)
      if [ -z "$TARGET" ] && [ "$1" != "draft" ] && [ "$1" != "final" ] && [ -z "$SHOTS_OPT" ]; then
        TARGET="$1"
      elif [ "$1" = "draft" ] || [ "$1" = "final" ]; then
        QUALITY="$1"
      elif [ -z "$OUTDIR" ]; then
        OUTDIR="$1"
      else
        echo "ERROR: unexpected argument $1" >&2; usage >&2; exit 2
      fi
      shift ;;
  esac
done

if [ "$QUALITY" != "draft" ] && [ "$QUALITY" != "final" ]; then
  echo "ERROR: quality must be draft or final" >&2; exit 2
fi
if [ -n "$DEVICE_OPT" ]; then
  LOCAL_DEVICE="$DEVICE_OPT"
  REMOTE_DEVICE="$DEVICE_OPT"
fi
LOCAL_DEVICE="$(printf '%s' "$LOCAL_DEVICE" | tr 'A-Z' 'a-z')"
REMOTE_DEVICE="$(printf '%s' "$REMOTE_DEVICE" | tr 'A-Z' 'a-z')"
case "$LOCAL_DEVICE" in auto|cpu|cuda) ;; *)
  echo "ERROR: local device must be auto, cpu or cuda (got '$LOCAL_DEVICE')" >&2; exit 2 ;;
esac
case "$REMOTE_DEVICE" in auto|cpu|cuda) ;; *)
  echo "ERROR: remote device must be auto, cpu or cuda (got '$REMOTE_DEVICE')" >&2; exit 2 ;;
esac
case "$ENCODE_FORMAT" in webm|mp4|both) ;; *)
  echo "ERROR: --encode-format must be webm, mp4 or both (got '$ENCODE_FORMAT')" >&2; exit 2 ;;
esac
if [ "$REMOTE_SHARE_EXPLICIT" = "1" ] && \
   ! awk -v s="$REMOTE_SHARE" 'BEGIN{exit !(s ~ /^[0-9]*\.?[0-9]+$/ && s+0>=0 && s+0<=1)}'; then
  echo "ERROR: --remote-share / RENDER_REMOTE_SHARE must be a fraction 0..1 (e.g. 0.2)" >&2; exit 2
fi
if ! [[ "$REMOTE_BATCH" =~ ^[0-9]+$ ]] || [ "$REMOTE_BATCH" -lt 1 ]; then
  echo "ERROR: --remote-batch / RENDER_REMOTE_BATCH must be a positive integer" >&2; exit 2
fi
if ! [[ "$REMOTE_FRAME_BATCH" =~ ^[0-9]+$ ]] || [ "$REMOTE_FRAME_BATCH" -lt 1 ]; then
  echo "ERROR: --remote-frame-batch / RENDER_REMOTE_FRAME_BATCH must be a positive integer" >&2; exit 2
fi
if [ ! -x "$BLENDER" ]; then
  echo "ERROR: Blender not found at $BLENDER (set BLENDER=...)" >&2; exit 1
fi
if [ ! -f "$SCRIPT_DIR/scene_setup.py" ]; then
  echo "ERROR: missing $SCRIPT_DIR/scene_setup.py" >&2; exit 1
fi

# Parse TARGET forms: anim:NAME:N and numeric frame counts
if [ -n "$TARGET" ]; then
  case "$TARGET" in
    anim:*)
      IFS=':' read -r _ a_name a_frames _rest <<< "$TARGET"
      ANIM="${ANIM:-$a_name}"
      FRAMES="${FRAMES:-$a_frames}"
      TARGET=""
      ;;
    *[!0-9]*)
      : # shot list
      ;;
    *)
      if [ -z "$ANIM" ]; then ANIM="turntable"; fi
      FRAMES="${FRAMES:-$TARGET}"
      TARGET=""
      ;;
  esac
fi

if [ -n "$SHOTS_OPT" ]; then
  if [ "$SHOTS_OPT" = "all" ]; then TARGET=""; else TARGET="$SHOTS_OPT"; fi
fi

if [ -z "$OUTDIR" ]; then
  if [ "$QUALITY" = "draft" ]; then OUTDIR="$SCRIPT_DIR/drafts"; else OUTDIR="$SCRIPT_DIR/final"; fi
fi
mkdir -p "$OUTDIR"
OUTDIR="$(cd "$OUTDIR" && pwd)"

LOG_DIR="$(mktemp -d /tmp/opencode/signet_render_log.XXXXXX 2>/dev/null || mktemp -d)"
REMOTE_TMP=""
cleanup() {
  if [ -n "$REMOTE_TMP" ] && [ "${REMOTE_STAGED:-0}" = "1" ]; then
    ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "rm -rf '$REMOTE_TMP'" >/dev/null 2>&1 || true
  fi
  rm -rf "$LOG_DIR"
}
trap cleanup EXIT

log() { echo "[render] $*"; }
warn() { echo "[render] WARNING: $*" >&2; }

# ---------------------------------------------------------------------------
# Local / remote render functions
# ---------------------------------------------------------------------------

resolve_local_device() {
  # Resolve LOCAL_DEVICE=auto by probing Blender for a CUDA device once.
  if [ "$LOCAL_DEVICE" != "auto" ]; then
    return 0
  fi
  local probe devs reason
  probe="$("$BLENDER" -b --factory-startup --python-expr 'import bpy
try:
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "CUDA"
    p.refresh_devices()
    devs = [d.name for d in p.devices if d.type == "CUDA"]
    print("CUDA_PROBE_OK " + ",".join(devs) if devs else "CUDA_PROBE_NONE no CUDA devices")
except Exception as e:
    print("CUDA_PROBE_NONE " + str(e).replace("\n", " "))
' 2>/dev/null | grep -m1 '^CUDA_PROBE_' || true)"
  case "$probe" in
    CUDA_PROBE_OK*)
      devs="${probe#CUDA_PROBE_OK }"
      LOCAL_DEVICE="cuda"
      log "local: blender=$BLENDER device=cuda${devs:+ ($devs)}"
      ;;
    *)
      LOCAL_DEVICE="cpu"
      reason="${probe#CUDA_PROBE_NONE }"
      if [ -z "$reason" ] || [ "$reason" = "$probe" ]; then
        reason="CUDA probe failed with $BLENDER"
      fi
      warn "local: CUDA not available ($reason); using CPU"
      ;;
  esac
}

common_args() {
  local a=()
  [ -n "$RES" ] && a+=(--res "$RES")
  [ -n "$SAMPLES" ] && a+=(--samples "$SAMPLES")
  [ -n "$THREADS" ] && a+=(--threads "$THREADS")
  if [ "${#a[@]}" -gt 0 ]; then printf '%s\n' "${a[@]}"; fi
}

render_stills_local() {
  local shots_csv="$1" out="$2"
  local args=(--quality "$QUALITY" --outdir "$out" --device "$LOCAL_DEVICE")
  [ -n "$shots_csv" ] && args+=(--shots "$shots_csv")
  mapfile -t extra < <(common_args)
  if [ "${#extra[@]}" -gt 0 ]; then args+=("${extra[@]}"); fi
  "$BLENDER" -b -P "$SCRIPT_DIR/scene_setup.py" -- "${args[@]}"
}

render_anim_local() {
  local anim="$1" frames="$2" fstart="$3" fend="$4" out="$5"
  local args=(--quality "$QUALITY" --anim "$anim" --frames "$frames"
              --frame-start "$fstart" --frame-end "$fend" --outdir "$out"
              --device "$LOCAL_DEVICE")
  mapfile -t extra < <(common_args)
  if [ "${#extra[@]}" -gt 0 ]; then args+=("${extra[@]}"); fi
  "$BLENDER" -b -P "$SCRIPT_DIR/scene_setup.py" -- "${args[@]}"
}

share_count() {
  # total, share -> rounded count (at least 1 when share>0 and total>=2)
  awk -v t="$1" -v s="$2" 'BEGIN {
    n = int(t * s + 0.5);
    if (s > 0 && t >= 2 && n < 1) n = 1;
    if (n > t) n = t;
    print n
  }'
}

remote_available() {
  if [ -z "$REMOTE_HOST" ]; then
    warn "RENDER_REMOTE_HOST is not set; remote rendering is opt-in (falling back to local)"
    return 1
  fi
  if [ -n "$SSH_KEY" ] && [ ! -f "$SSH_KEY" ]; then
    warn "ssh key not found: $SSH_KEY"
    return 1
  fi
  timeout 25 ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" 'true' >/dev/null 2>&1
}

remote_resolve() {
  # Pick the remote Blender binary and compute device. Sets REMOTE_BIN,
  # REMOTE_DEVICE_SEL (cpu|cuda) and REMOTE_DEVICES (GPU name(s) if CUDA).
  local qargs out key val
  qargs="$(printf '%q %q' "$REMOTE_BLENDER" "$REMOTE_DEVICE")"
  out="$(ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "bash -s -- $qargs" <<'REMOTE_EOF'
set -u
req_bin="$1"; req_dev="$2"
if [ -n "$req_bin" ]; then
  bin="$req_bin"
elif [ -x /opt/blender-4.3.2/blender ]; then
  bin=/opt/blender-4.3.2/blender
elif [ -x /usr/bin/blender ]; then
  bin=/usr/bin/blender
else
  echo "ERROR=no Blender binary found on remote (looked for /opt/blender-4.3.2/blender, /usr/bin/blender)"
  exit 3
fi
if [ ! -x "$bin" ]; then
  echo "ERROR=Blender not executable on remote: $bin"
  exit 3
fi
echo "BIN=$bin"
if [ "$req_dev" = "cpu" ]; then
  echo "DEVICE=cpu"
  echo "REASON=cpu requested"
  exit 0
fi
# Probe CUDA for 'cuda' and 'auto'; only a CUDA-capable build/GPU succeeds.
if [ "$req_dev" = "cuda" ] || [ "$req_dev" = "auto" ]; then
  probe="$("$bin" -b --factory-startup --python-expr 'import bpy
try:
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "CUDA"
    p.refresh_devices()
    devs = [d.name for d in p.devices if d.type == "CUDA"]
    print("CUDA_PROBE_OK " + ",".join(devs) if devs else "CUDA_PROBE_NONE no CUDA devices")
except Exception as e:
    print("CUDA_PROBE_NONE " + str(e).replace("\n", " "))
' 2>/dev/null | grep -m1 '^CUDA_PROBE_' || true)"
  case "$probe" in
    CUDA_PROBE_OK*)
      devs="${probe#CUDA_PROBE_OK }"
      echo "DEVICE=cuda"
      echo "DEVICES=$devs"
      echo "REASON=cuda available"
      ;;
    *)
      reason="${probe#CUDA_PROBE_NONE }"
      if [ -z "$reason" ] || [ "$reason" = "$probe" ]; then
        reason="CUDA probe failed with $bin"
      fi
      echo "DEVICE=cpu"
      echo "REASON=$reason"
      ;;
  esac
else
  echo "DEVICE=cpu"
  echo "REASON=$bin is not the CUDA-enabled build"
fi
REMOTE_EOF
)" || return 1
  REMOTE_BIN=""
  REMOTE_DEVICE_SEL="cpu"
  REMOTE_DEVICES=""
  while IFS='=' read -r key val; do
    case "$key" in
      ERROR) warn "remote: $val"; return 1 ;;
      BIN) REMOTE_BIN="$val" ;;
      DEVICE) REMOTE_DEVICE_SEL="$val" ;;
      DEVICES) REMOTE_DEVICES="$val" ;;
      REASON)
        if [ "$REMOTE_DEVICE" != "cpu" ] && [ "$REMOTE_DEVICE_SEL" != "cuda" ]; then
          if [ "$REMOTE_DEVICE" = "auto" ]; then
            warn "remote: CUDA not used ($val); using CPU"
          else
            warn "remote: CUDA requested but unavailable ($val); falling back to CPU"
          fi
        fi
        ;;
    esac
  done <<< "$out"
  [ -n "$REMOTE_BIN" ] || { warn "remote: could not resolve Blender binary"; return 1; }
  log "remote: blender=$REMOTE_BIN device=$REMOTE_DEVICE_SEL${REMOTE_DEVICES:+ ($REMOTE_DEVICES)}"
  if [ "$REMOTE_SHARE_EXPLICIT" = "1" ]; then
    log "remote share: $REMOTE_SHARE (explicit)"
  elif [ "$REMOTE_DEVICE_SEL" = "cuda" ]; then
    # Measured throughput: T500 CUDA ~6.7 s/frame, local CPU ~10.3 s/frame
    # -> balanced split is ~6.7/(6.7+10.3) = ~40% local / ~60% remote.
    REMOTE_SHARE="0.60"
    log "remote share: 0.60 (auto: CUDA remote ~6.7 s/frame vs local ~10.3 s/frame)"
  else
    # CPU-only remote is slower than local: keep it as a small helper.
    REMOTE_SHARE="0.20"
    log "remote share: 0.20 (auto: remote CPU fallback is slower than local)"
  fi
}

remote_share_enabled() {
  if [ "$REMOTE_SHARE_EXPLICIT" = "1" ]; then
    awk -v s="$REMOTE_SHARE" 'BEGIN{exit !(s+0>0)}'
  else
    return 0
  fi
}

remote_stage() {
  if ! remote_resolve; then return 1; fi
  REMOTE_TMP="$(ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" 'mktemp -d /tmp/signet_render.XXXXXX')" || return 1
  # Only the setup script + two STLs (~4 MB): no drafts, no outputs, no .git
  if ! tar -C "$CASE_DIR" -czf - renders/scene_setup.py \
        stl/front_shell.stl stl/back_cover.stl \
      | ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "tar -xzf - -C '$REMOTE_TMP'"; then
    return 1
  fi
  REMOTE_STAGED=1
  ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "mkdir -p '$REMOTE_TMP/out'"
}

remote_render_stills() {
  local shots_csv="$1" threads_arg="$2"
  local qargs=(--quality "$QUALITY" --shots "$shots_csv" --outdir "$REMOTE_TMP/out"
               --device "$REMOTE_DEVICE_SEL")
  [ -n "$RES" ] && qargs+=(--res "$RES")
  [ -n "$SAMPLES" ] && qargs+=(--samples "$SAMPLES")
  [ -n "$threads_arg" ] && qargs+=(--threads "$threads_arg")
  local qstr
  qstr="$(printf '%q ' "${qargs[@]}")"
  ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" \
    "$REMOTE_BIN -b -P '$REMOTE_TMP/renders/scene_setup.py' -- $qstr" \
    >>"$LOG_DIR/remote.log" 2>&1
}

remote_render_anim() {
  local anim="$1" frames="$2" fstart="$3" fend="$4"
  local qargs=(--quality "$QUALITY" --anim "$anim" --frames "$frames"
               --frame-start "$fstart" --frame-end "$fend"
               --outdir "$REMOTE_TMP/out" --device "$REMOTE_DEVICE_SEL")
  [ -n "$RES" ] && qargs+=(--res "$RES")
  [ -n "$SAMPLES" ] && qargs+=(--samples "$SAMPLES")
  [ -n "$THREADS" ] && qargs+=(--threads "$THREADS")
  local qstr
  qstr="$(printf '%q ' "${qargs[@]}")"
  ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" \
    "$REMOTE_BIN -b -P '$REMOTE_TMP/renders/scene_setup.py' -- $qstr" \
    >>"$LOG_DIR/remote.log" 2>&1
}

remote_render_stills_batched() {
  # Split a comma-separated shot list into small remote Blender jobs.
  local csv="$1" bsize="$2" rc=0
  local -a arr=()
  IFS=',' read -r -a arr <<< "$csv"
  local total=${#arr[@]} i chunk
  for ((i=0; i<total; i+=bsize)); do
    chunk="$(IFS=,; echo "${arr[*]:i:bsize}")"
    log "remote batch: shots [$chunk]"
    if ! remote_render_stills "$chunk" "$THREADS"; then rc=1; break; fi
  done
  return "$rc"
}

remote_render_anim_batched() {
  # Split the remote frame range into small remote Blender jobs.
  local anim="$1" frames="$2" rstart="$3" rend="$4" bsize="$5" rc=0
  local f="$rstart" e
  while [ "$f" -le "$rend" ]; do
    e=$(( f + bsize - 1 ))
    [ "$e" -gt "$rend" ] && e="$rend"
    log "remote batch: $anim frames $f..$e"
    if ! remote_render_anim "$anim" "$frames" "$f" "$e"; then rc=1; break; fi
    f=$(( e + 1 ))
  done
  return "$rc"
}

remote_fetch() {
  ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "tar -C '$REMOTE_TMP/out' -czf - ." \
    | tar -xzf - -C "$OUTDIR"
}

# ---------------------------------------------------------------------------
# Animation mode
# ---------------------------------------------------------------------------

frame_file() { printf '%s/%s_%04d.png' "$1" "$2" "$3"; }

missing_frame_ranges() {
  local out="$1" anim="$2" total="$3"
  local start="" prev="" f file
  for ((f=1; f<=total; f++)); do
    file="$(frame_file "$out" "$anim" "$f")"
    if [ ! -s "$file" ]; then
      if [ -z "$start" ]; then
        start=$f
      elif [ "$f" -ne $((prev+1)) ]; then
        echo "$start:$prev"
        start=$f
      fi
      prev=$f
    fi
  done
  [ -n "$start" ] && echo "$start:$prev"
  return 0
}

render_missing_frames_local() {
  local anim="$1" frames="$2" out="$3"
  local ranges r mstart mend
  ranges="$(missing_frame_ranges "$out" "$anim" "$frames")"
  if [ -z "$ranges" ]; then return 0; fi
  while IFS=: read -r mstart mend; do
    [ -z "$mstart" ] && continue
    log "local fallback: $anim frames $mstart..$mend"
    render_anim_local "$anim" "$frames" "$mstart" "$mend" "$out" || return 1
  done <<< "$ranges"
}

run_animation() {
  local anim="$1" frames="$2"
  case "$anim" in turntable|exploded) ;; *)
    echo "ERROR: unknown animation '$anim' (turntable|exploded)" >&2; exit 2 ;;
  esac
  if ! [[ "$frames" =~ ^[0-9]+$ ]] || [ "$frames" -lt 1 ]; then
    echo "ERROR: --frames must be a positive integer" >&2; exit 2
  fi
  log "animation $anim: $frames frames, quality=$QUALITY, local_device=$LOCAL_DEVICE, out=$OUTDIR"
  local t0
  t0=$(date +%s)

  if [ "$REMOTE" = "1" ] && remote_share_enabled; then
    if remote_available; then
      log "remote: $REMOTE_HOST reachable, staging project"
      if ! remote_stage; then
        warn "remote staging failed; falling back to local-only"
        REMOTE=0
      fi
    else
      warn "remote $REMOTE_HOST unreachable; falling back to local-only"
      REMOTE=0
    fi
  elif [ "$REMOTE" = "1" ]; then
    log "remote share is 0; rendering local-only"
    REMOTE=0
  fi

  if [ "$REMOTE" = "1" ]; then
    local remote_frames local_end rpid remote_rc=0 nbatches
    remote_frames="$(share_count "$frames" "$REMOTE_SHARE")"
    if [ "$frames" -lt 2 ]; then remote_frames=0; fi
    local_end=$(( frames - remote_frames ))
    [ "$local_end" -lt 1 ] && local_end=1
    nbatches=$(( (remote_frames + REMOTE_FRAME_BATCH - 1) / REMOTE_FRAME_BATCH ))
    if [ "$remote_frames" -gt 0 ]; then
      log "split: local frames 1..$local_end | remote frames $((local_end+1))..$frames in $nbatches batch(es) of <=$REMOTE_FRAME_BATCH (share=$REMOTE_SHARE)"
      remote_render_anim_batched "$anim" "$frames" "$((local_end+1))" "$frames" "$REMOTE_FRAME_BATCH" &
      rpid=$!
    else
      log "split: local frames 1..$local_end | remote none (share=$REMOTE_SHARE)"
    fi
    render_anim_local "$anim" "$frames" 1 "$local_end" "$OUTDIR" \
      >"$LOG_DIR/local.log" 2>&1 || {
        warn "local animation chunk failed; see log below"
        tail -20 "$LOG_DIR/local.log" >&2
      }
    if [ -n "${rpid:-}" ]; then
      wait "$rpid" || remote_rc=$?
      if [ "$remote_rc" -eq 0 ]; then
        local rdev
        rdev="$(grep -h '^DEVICE ' "$LOG_DIR/remote.log" 2>/dev/null | tail -1 || true)"
        [ -n "$rdev" ] && log "remote: $rdev"
        if ! remote_fetch; then
          warn "fetching remote frames failed"
          remote_rc=1
        fi
      else
        warn "remote animation chunk failed (rc=$remote_rc); showing remote log tail:"
        tail -15 "$LOG_DIR/remote.log" >&2 || true
      fi
    fi
    # fetch whatever remote produced even on partial failure, then fill gaps
    if [ "$remote_rc" -ne 0 ]; then
      remote_fetch >/dev/null 2>&1 || true
      render_missing_frames_local "$anim" "$frames" "$OUTDIR" || {
        echo "ERROR: local fallback failed" >&2; exit 1; }
    fi
  else
    render_anim_local "$anim" "$frames" 1 "$frames" "$OUTDIR" \
      >"$LOG_DIR/local.log" 2>&1 || {
        tail -30 "$LOG_DIR/local.log" >&2; exit 1; }
  fi

  local ranges remaining
  ranges="$(missing_frame_ranges "$OUTDIR" "$anim" "$frames")"
  if [ -n "$ranges" ]; then
    log "filling missing frames locally: $ranges"
    render_missing_frames_local "$anim" "$frames" "$OUTDIR" || {
      echo "ERROR: local fallback failed" >&2; exit 1; }
  fi
  remaining="$(missing_frame_ranges "$OUTDIR" "$anim" "$frames")"
  if [ -n "$remaining" ]; then
    echo "ERROR: animation incomplete, missing frame ranges: $remaining" >&2
    exit 1
  fi

  mkdir -p "$OUTDIR"
  local poster_frame=1
  if [ "$anim" = "exploded" ]; then
    # frame ~55% is in the fully exploded hold (assembled hold is 0-12%,
    # exploded hold 48-62%); more representative than the assembled frame 1
    poster_frame=$(( frames * 55 / 100 ))
    [ "$poster_frame" -lt 1 ] && poster_frame=1
  fi
  cp -f "$(frame_file "$OUTDIR" "$anim" "$poster_frame")" \
    "$OUTDIR/${anim}_poster.png"

  if [ "$ENCODE" = "1" ]; then
    log "encoding $OUTDIR/${anim}.webm (format=$ENCODE_FORMAT) with Blender VSE"
    if "$BLENDER" -b -P "$SCRIPT_DIR/encode_webm.py" -- \
        --frames-dir "$OUTDIR" --prefix "$anim" --frames "$frames" \
        --fps 15 --out "$OUTDIR/${anim}.webm" \
        --format "$ENCODE_FORMAT" >"$LOG_DIR/encode.log" 2>&1; then
      grep -h '^ENCODED ' "$LOG_DIR/encode.log" | sed 's/^/[render] /' || true
      log "loop(s) encoded ($ENCODE_FORMAT) in $OUTDIR"
    else
      warn "loop encoding failed; log tail:"
      tail -15 "$LOG_DIR/encode.log" >&2 || true
      exit 1
    fi
  else
    log "frames complete; pass --encode (or run encode_webm.py) for ${anim}.webm/.mp4"
  fi
  log "animation done in $(( $(date +%s) - t0 ))s -> $OUTDIR"
}

# ---------------------------------------------------------------------------
# Still shots mode
# ---------------------------------------------------------------------------

list_all_shots() {
  "$BLENDER" -b -P "$SCRIPT_DIR/scene_setup.py" -- --list-shots 2>/dev/null \
    | sed -n '/^SHOTS_BEGIN$/,/^SHOTS_END$/{/^SHOTS_/d;p;}' | tr -d '\r' | sed '/^$/d'
}

run_stills() {
  local -a shots=()
  local t0 all_shots csv
  t0=$(date +%s)
  if [ -z "$TARGET" ] || [ "$TARGET" = "all" ]; then
    mapfile -t shots < <(list_all_shots)
  else
    IFS=',' read -r -a shots <<< "$TARGET"
  fi
  if [ "${#shots[@]}" -eq 0 ]; then
    echo "ERROR: no shots selected" >&2; exit 2
  fi
  log "stills: ${#shots[@]} shot(s), quality=$QUALITY, local_device=$LOCAL_DEVICE, out=$OUTDIR"

  if [ "$REMOTE" = "1" ] && remote_share_enabled; then
    if remote_available; then
      log "remote: $REMOTE_HOST reachable, staging project"
      if ! remote_stage; then
        warn "remote staging failed; falling back to local-only"
        REMOTE=0
      fi
    else
      warn "remote $REMOTE_HOST unreachable; falling back to local-only"
      REMOTE=0
    fi
  elif [ "$REMOTE" = "1" ]; then
    log "remote share is 0; rendering local-only"
    REMOTE=0
  fi

  if [ "$REMOTE" = "1" ] && [ "${#shots[@]}" -gt 1 ]; then
    local nshots="${#shots[@]}" nremote j idx
    nremote="$(share_count "$nshots" "$REMOTE_SHARE")"
    [ "$nremote" -ge "$nshots" ] && nremote=$(( nshots - 1 ))
    local -a local_shots=() remote_shots=() is_remote=()
    local i
    for ((i=0; i<nshots; i++)); do is_remote[i]=0; done
    for ((j=0; j<nremote; j++)); do
      idx=$(( (2*j + 1) * nshots / (2 * nremote) ))
      [ "$idx" -ge "$nshots" ] && idx=$(( nshots - 1 ))
      while [ "${is_remote[$idx]}" = "1" ]; do idx=$(( (idx + 1) % nshots )); done
      is_remote[idx]=1
    done
    for ((i=0; i<nshots; i++)); do
      if [ "${is_remote[$i]}" = "1" ]; then remote_shots+=("${shots[$i]}")
      else local_shots+=("${shots[$i]}"); fi
    done
    local local_csv remote_csv nbatches
    local_csv="$(IFS=,; echo "${local_shots[*]}")"
    remote_csv="$(IFS=,; echo "${remote_shots[*]}")"
    nbatches=$(( (nremote + REMOTE_BATCH - 1) / REMOTE_BATCH ))
    log "split: local ${#local_shots[@]} [$local_csv] | remote ${#remote_shots[@]} [$remote_csv] in $nbatches batch(es) of <=$REMOTE_BATCH (share=$REMOTE_SHARE)"
    : > "$LOG_DIR/remote.log"
    remote_render_stills_batched "$remote_csv" "$REMOTE_BATCH" &
    local rpid=$!
    render_stills_local "$local_csv" "$OUTDIR" \
      >"$LOG_DIR/local.log" 2>&1 || {
        tail -25 "$LOG_DIR/local.log" >&2; warn "local still subset failed"; }
    local remote_rc=0
    wait "$rpid" || remote_rc=$?
    if [ "$remote_rc" -eq 0 ]; then
      local rdev
      rdev="$(grep -h '^DEVICE ' "$LOG_DIR/remote.log" 2>/dev/null | tail -1 || true)"
      [ -n "$rdev" ] && log "remote: $rdev"
      if remote_fetch; then
        log "remote still outputs merged into $OUTDIR"
      else
        warn "fetching remote outputs failed"
      fi
    else
      warn "remote still subset failed (rc=$remote_rc); fetching any completed outputs and falling back locally"
      remote_fetch >/dev/null 2>&1 || true
      tail -15 "$LOG_DIR/remote.log" >&2 || true
    fi
    # fallback: render any missing shots locally
    local -a missing=()
    local s
    for s in "${shots[@]}"; do
      if [ ! -s "$OUTDIR/$s.png" ]; then missing+=("$s"); fi
    done
    if [ "${#missing[@]}" -gt 0 ]; then
      local missing_csv
      missing_csv="$(IFS=,; echo "${missing[*]}")"
      log "local fallback for missing shots: $missing_csv"
      render_stills_local "$missing_csv" "$OUTDIR" >"$LOG_DIR/fallback.log" 2>&1 || {
        tail -25 "$LOG_DIR/fallback.log" >&2; exit 1; }
    fi
  else
    if [ "$REMOTE" = "1" ]; then
      log "single shot: rendering locally"
    fi
    csv="$(IFS=,; echo "${shots[*]}")"
    render_stills_local "$csv" "$OUTDIR" >"$LOG_DIR/local.log" 2>&1 || {
      tail -30 "$LOG_DIR/local.log" >&2; exit 1; }
  fi

  # verify every requested still exists
  local failed=() s
  for s in "${shots[@]}"; do
    [ -s "$OUTDIR/$s.png" ] || failed+=("$s")
  done
  if [ "${#failed[@]}" -gt 0 ]; then
    echo "ERROR: missing output(s): ${failed[*]}" >&2; exit 1
  fi
  if [ "$WEB" = "1" ]; then
    if [ -z "$WEB_DIR" ]; then WEB_DIR="$SCRIPT_DIR/web"; fi
    if python3 "$SCRIPT_DIR/make_web.py" --src "$OUTDIR" --dst "$WEB_DIR" \
         --shots "$(IFS=,; echo "${shots[*]}")" >"$LOG_DIR/web.log" 2>&1; then
      tail -3 "$LOG_DIR/web.log" | sed 's/^/[render] /'
    else
      warn "web resize failed; log tail:"
      tail -15 "$LOG_DIR/web.log" >&2 || true
      exit 1
    fi
  fi
  log "stills done in $(( $(date +%s) - t0 ))s -> $OUTDIR (${#shots[@]} PNGs)"
}

resolve_local_device

if [ -n "$ANIM" ]; then
  FRAMES="${FRAMES:-120}"
  run_animation "$ANIM" "$FRAMES"
else
  run_stills
fi
