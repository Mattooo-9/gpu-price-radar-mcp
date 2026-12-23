# RunPod Marketplace Template Spec — Fast-Boot ComfyUI (Wan 2.2/2.6 & FLUX.1)

Публикация в **RunPod Console → Templates → New Template** (выплаты: **1% пожизненно** за использование шаблона + **3% Pod / 5% Serverless** кредитами, а после 25 платящих — **10–12% деньгами** через PartnerStack).

## Поля шаблона
- **Template Name:** `Fast-Boot ComfyUI + Manager (FLUX.1 & Wan Video Ready)`
- **Container Image:** `<ваш-dockerhub-user>/comfyui-fastboot:v1` *(собрать и запушить из этой папки: `docker build -t <user>/comfyui-fastboot:v1 . && docker push <user>/comfyui-fastboot:v1`)*
- **Container Disk:** `20 GB`
- **Volume Disk:** `60–100 GB` (mount path: `/workspace` — все веса и кастом-ноды сохраняются между перезапусками!)
- **Expose HTTP Ports:** `8188`
- **Environment Variables (опционально для пользователя):**
  - `MODEL_DOWNLOAD_URL` — прямая ссылка HuggingFace на нужный вес (например `fp8`)
  - `MODEL_TARGET_SUBDIR` — например `checkpoints` или `diffusion_models`
- **Рекомендуемые GPU:** `RTX 4090` / `RTX 5090` / `A6000` (24–48 GB VRAM) или `A100 / H100 80 GB` (native video)

## Партнёрская ссылка 1-клик запуска
После сохранения шаблона скопируйте `TEMPLATE_ID` и вставьте в `.env`:
```text
https://console.runpod.io/deploy?template=TEMPLATE_ID&ref=YOUR_REF_CODE
```
Эту же ссылку автоматически раздаёт `mcp_server.py` (инструмент `get_recommended_template`)!
