# Design: Docker GPU Único & Teste E2E Real

## Context & Constraints
- **Referências:** `AGENTS.md`, `docs/prd/genovalv-drums-custom-chords.md`.
- **Restrições:** 1 único container (`Dockerfile` + `docker-compose.yml`), GPU NVIDIA (`12 GB VRAM`), execução sequencial, volumes na mesma pasta (`.:/app`).

## Technical Decisions
- **Base CUDA:** usar imagem oficial `pytorch/pytorch:2.5.1-cuda12.4-cudnn9-runtime` (ou `nvidia/cuda` + Python 3.12) com `ffmpeg`, `libsndfile1` e `requirements.txt`. — *Motivo:* evita instalar CUDA toolkit manualmente e garante `torch` + `ctranslate2`/`faster-whisper` com GPU.
- **Volume na raiz + cache de modelos:** montar `.:/app` e volume nomeado `model_cache:/root/.cache` para não baixar `htdemucs` e `large-v3` a cada execução.
- **LLM_API_URL via env:** `os.environ.get("LLM_API_URL", "http://localhost:11435/v1/chat/completions")`, permitindo `http://host.docker.internal:11435/v1/chat/completions` no Docker com fallback determinístico se `llama.cpp` estiver offline.

## Risks & Mitigations
- **Risco:** YouTube bloquear ou alterar extrator no `yt-dlp` -> **Mitigação:** instalar versão mais recente de `yt-dlp` no build do container.
- **Risco:** playlist grande demorar vários minutos no primeiro download de modelos -> **Mitigação:** cachear `/root/.cache` em volume Docker persistente.
