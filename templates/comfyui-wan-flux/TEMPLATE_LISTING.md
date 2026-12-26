# RunPod Marketplace Template Spec — Fast-Boot ComfyUI (LTX-2.5, Wan 2.2 & FLUX.1)

Образ собирается и публикуется автоматически через GitHub Actions (`.github/workflows/build-runpod-template.yml`) — Docker Hub и локальный Docker не нужны.

Публикация в **RunPod Console → Templates → New Template** (выплаты: **1% пожизненно** за использование шаблона + **3% Pod / 5% Serverless** первые 6 мес, после 25 платящих — **10–12% деньгами** через PartnerStack).

## Поля шаблона
- **Template Name:** `Fast-Boot ComfyUI + Manager (LTX-2.5 / Wan 2.2 / FLUX.1)`
- **Container Image:** `ghcr.io/mattooo-9/comfyui-fastboot:latest`
- **Container Disk:** `20 GB`
- **Volume Disk:** `60–100 GB` (mount path: `/workspace` — все веса и кастом-ноды сохраняются между перезапусками)
- **Expose HTTP Ports:** `8188`
- **Environment Variables (опционально для пользователя):**
  - `MODEL_DOWNLOAD_URL` — прямая ссылка HuggingFace на нужный вес (например `fp8`)
  - `MODEL_TARGET_SUBDIR` — например `checkpoints` или `diffusion_models`
- **Рекомендуемые GPU:** `RTX 4090` / `RTX 5090` / `A6000` (24–48 GB VRAM) или `L40S / A100 / H100`

## Партнёрская ссылка 1-клик запуска
После одноразового сохранения шаблона в RunPod скопируйте `TEMPLATE_ID` и задайте GitHub Actions Variable `RUNPOD_TEMPLATE_WAN` (или в `.env`):
```text
https://console.runpod.io/deploy?template=TEMPLATE_ID&ref=qyhj6rft
```
Эту ссылку автоматически отдаёт `mcp_server.py` (`ltx-video` и `wan-video`).
