#!/usr/bin/env bash
set -euo pipefail

COMFY_DIR="${COMFY_DIR:-/workspace/ComfyUI}"
COMFY_PORT="${COMFY_PORT:-8188}"

mkdir -p /workspace

if [ ! -d "$COMFY_DIR" ]; then
  echo "[boot] Cloning ComfyUI into persistent /workspace..."
  git clone --depth 1 https://github.com/comfyanonymous/ComfyUI.git "$COMFY_DIR"
  cd "$COMFY_DIR"
  uv pip install --system -r requirements.txt
else
  echo "[boot] Reusing existing ComfyUI in $COMFY_DIR"
  cd "$COMFY_DIR"
fi

# Install ComfyUI Manager once for 1-click custom nodes (LTX-2.5/Wan/FLUX/ControlNet)
if [ ! -d "$COMFY_DIR/custom_nodes/ComfyUI-Manager" ]; then
  git clone --depth 1 https://github.com/Comfy-Org/ComfyUI-Manager.git "$COMFY_DIR/custom_nodes/ComfyUI-Manager"
fi

# Optional single-URL model download (e.g., direct HuggingFace fp8 weights)
if [ -n "${MODEL_DOWNLOAD_URL:-}" ] && [ -n "${MODEL_TARGET_SUBDIR:-}" ]; then
  DEST_DIR="$COMFY_DIR/models/$MODEL_TARGET_SUBDIR"
  mkdir -p "$DEST_DIR"
  FNAME="$(basename "${MODEL_DOWNLOAD_URL%%\?*}")"
  if [ ! -f "$DEST_DIR/$FNAME" ]; then
    echo "[boot] Downloading $FNAME -> $DEST_DIR..."
    curl -L --fail --retry 3 -o "$DEST_DIR/$FNAME" "$MODEL_DOWNLOAD_URL"
  fi
fi

echo "[boot] Starting ComfyUI on 0.0.0.0:${COMFY_PORT}..."
exec python3 main.py --listen 0.0.0.0 --port "$COMFY_PORT"
