#!/bin/bash
# One-time Pod setup for FanFB E02 v02 (runs under nohup; log: /workspace/fanfb_private/setup.log)
set -x
R=/workspace/fanfb_private; mkdir -p $R/tools; cd $R/tools
export HF_HOME=$R/hf; export UV_CACHE_DIR=$R/uvcache
pip install -q uv huggingface_hub
# --- Chatterbox (voice) ---
uv venv -q -p 3.11 tts && VIRTUAL_ENV=$R/tools/tts uv pip install -q chatterbox-tts==0.1.2 "setuptools<81" faster-whisper==1.1.1 pyyaml soundfile
tts/bin/python -c "from chatterbox.tts import ChatterboxTTS; m=ChatterboxTTS.from_pretrained('cuda'); print('chatterbox ok')"
# --- LatentSync 1.6 (lips) ---
git clone -q https://github.com/bytedance/LatentSync.git && cd LatentSync && git log --oneline -1
uv venv -q -p 3.10 .venv && VIRTUAL_ENV=$PWD/.venv uv pip install -q -r requirements.txt
huggingface-cli download ByteDance/LatentSync-1.6 whisper/tiny.pt latentsync_unet.pt --local-dir checkpoints
ls -la checkpoints checkpoints/whisper configs/unet
cd $R/tools
# --- LivePortrait (motion) ---
git clone -q https://github.com/KlingAIResearch/LivePortrait.git && cd LivePortrait && git checkout -q 9b294b3d0536135442ea73cb01e6cb3ca7029dd3
uv venv -q -p 3.10 .venv && VIRTUAL_ENV=$PWD/.venv uv pip install -q torch==2.3.0 torchvision==0.18.0 --index-url https://download.pytorch.org/whl/cu121 && VIRTUAL_ENV=$PWD/.venv uv pip install -q -r requirements_base.txt onnxruntime-gpu==1.18.0
huggingface-cli download KlingTeam/LivePortrait --revision 82a4fa6735ca58432b6ce39301b4b9ee066dea47 --local-dir pretrained_weights --exclude "*.git*" "README.md" "docs"
ls pretrained_weights pretrained_weights/liveportrait
apt-get -qq install -y ffmpeg >/dev/null 2>&1; df -h /workspace | tail -1
echo SETUP_DONE
