#!/bin/bash
# ls_run.sh <video> <audio> <out> [steps] [guidance]  -- LatentSync 1.6 (512) with nvidia-smi log
set -e
cd /workspace/fanfb_private/tools/LatentSync
export HF_HUB_ENABLE_HF_TRANSFER=0 HF_HOME=/workspace/fanfb_private/hf MPLBACKEND=Agg
( while true; do nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used --format=csv,noheader >> "$3.nvsmi.csv"; sleep 2; done ) & MON=$!
t0=$(date +%s)
.venv/bin/python -m scripts.inference --unet_config_path configs/unet/stage2_512.yaml --inference_ckpt_path checkpoints/latentsync_unet.pt \
  --inference_steps ${4:-25} --guidance_scale ${5:-1.5} --seed 1247 --enable_deepcache --video_path "$1" --audio_path "$2" --video_out_path "$3" --temp_dir "$3.tmp" > "$3.log" 2>&1 || { kill $MON; tail -30 "$3.log"; exit 1; }
kill $MON
echo "RESULT sec=$(( $(date +%s) - t0 )) steps=${4:-25} guidance=${5:-1.5} $(awk -F', ' '{gsub(/ %/,"",$2); gsub(/ MiB/,"",$3); u+=$2; n++; if($3>m)m=$3} END{printf "util_mean=%.0f%% vram_peak_mib=%d", u/n, m}' "$3.nvsmi.csv")"
