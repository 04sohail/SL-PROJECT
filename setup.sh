#!/usr/bin/env bash
# One-shot setup for the GPU box (Ubuntu, RTX 50-series). Run from the repo root: bash setup.sh
set -euo pipefail
cd "$(dirname "$0")"

# 1. uv
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

# 2. env in ./venv (gitignored)
export UV_HTTP_TIMEOUT=600 UV_HTTP_RETRIES=10
[ -d venv ] || uv venv --python 3.11 venv
# shellcheck disable=SC1091
source venv/bin/activate

# 3. PyTorch for Blackwell (CUDA 12.8+), then POC deps
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
uv pip install numpy opencv-python-headless pose-format fastapi "uvicorn[standard]" jinja2 python-multipart

# 4. GPU check
python -c "import torch;print('torch',torch.__version__,'cuda',torch.cuda.is_available(),torch.cuda.get_device_name(0)); x=torch.randn(4096,4096,device='cuda'); print('matmul ok',(x@x).sum().item())"

# 5. Blender (needs sudo; skipped if present)
command -v blender >/dev/null || sudo snap install blender --classic
blender --version | head -1

# 6. Rebuild the sign library (data is not in the repo)
cd poc
python fetch_poses.py
python sl/build_library.py raw library
echo "DONE. Run the POC: cd poc && ../venv/bin/uvicorn app:app --host 0.0.0.0 --port 8765"
