# Fast-boot ComfyUI template for RunPod (FLUX.1 / Wan 2.x friendly, persistent /workspace)
# Keep weights OFF the image so cold boot stays fast; optional pull via env vars in start.sh.
FROM runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PIP_NO_CACHE_DIR=1 \
    COMFY_DIR=/workspace/ComfyUI \
    COMFY_PORT=8188

RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl wget libgl1 libglib2.0-0 ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast dependency installs on container startup
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin:${PATH}"

COPY start.sh /start.sh
RUN chmod +x /start.sh

EXPOSE 8188
CMD ["/start.sh"]
