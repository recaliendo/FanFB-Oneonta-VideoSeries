#!/bin/bash
set -x
export HF_HUB_ENABLE_HF_TRANSFER=0 HF_HOME=/workspace/fanfb_private/hf UV_CACHE_DIR=/workspace/fanfb_private/uvcache
T=/workspace/fanfb_private/tools
cd $T/LatentSync
grep -vE "mediapipe|gradio|lpips|scenedetect|extra-index" requirements.txt > req_pod.txt
VIRTUAL_ENV=$PWD/.venv uv pip install -q --extra-index-url https://download.pytorch.org/whl/cu121 --index-strategy unsafe-best-match -r req_pod.txt
.venv/bin/python -c "import torch,insightface,diffusers,DeepCache;print('ls env ok',torch.__version__,torch.cuda.is_available())"
huggingface-cli download ByteDance/LatentSync-1.6 whisper/tiny.pt latentsync_unet.pt --local-dir checkpoints
ls -la checkpoints checkpoints/whisper
cd $T/LivePortrait
VIRTUAL_ENV=$PWD/.venv uv pip install -q torch==2.3.0 torchvision==0.18.0 --index-url https://download.pytorch.org/whl/cu121
VIRTUAL_ENV=$PWD/.venv uv pip install -q -r requirements_base.txt onnxruntime-gpu==1.18.0
.venv/bin/python -c "import torch,cv2;print('lp env ok',torch.cuda.is_available())"
huggingface-cli download KlingTeam/LivePortrait --revision 82a4fa6735ca58432b6ce39301b4b9ee066dea47 --local-dir pretrained_weights --exclude "*.git*" "README.md" "docs/*"
ls pretrained_weights pretrained_weights/liveportrait pretrained_weights/insightface/models/buffalo_l
uv cache clean >/dev/null 2>&1; df -h / | tail -1
echo SETUP2_DONE
