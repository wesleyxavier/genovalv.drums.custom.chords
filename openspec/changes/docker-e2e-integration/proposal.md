# Proposal: Docker GPU Único & Teste E2E Real com Playlist

- **PRD Ref:** `docs/prd/genovalv-drums-custom-chords.md` (`Spec 01`, `Spec 02`, `Spec 03`, `Spec 04`)
- **PRD Check:** `[x]` Escopo dentro das Specs 01–04 · `[x]` PRD atualizado para suportar container Docker único com GPU e volumes na raiz

## Why
Validar o pipeline completo com áudio real (YouTube playlist -> stems MP3 320 kbps -> Whisper -> librosa -> detecção/classificação -> `<id>-cifra.md`) dentro de um container Docker único com GPU e volumes montados na mesma pasta do projeto, mantendo a `.venv` do host leve.

## What Changes
- **Docker único (`Dockerfile` + `docker-compose.yml`):**
  - Imagem Python 3.12 + CUDA (`nvidia/cuda:12.4.1-runtime-ubuntu22.04` ou base PyTorch CUDA) + `ffmpeg` + `libsndfile1` + `requirements.txt` (incluindo `torch` CUDA).
  - `docker-compose.yml` com `gpus: all`, `LLM_API_URL=http://host.docker.internal:11435/v1/chat/completions`, volumes montados na pasta do projeto (`.:/app`) e cache persistente de modelos (`huggingface`/`torch`).
- **Configuração (`config/settings.py`):** ler `LLM_API_URL` de variável de ambiente com fallback para `http://localhost:11435/v1/chat/completions`.
- **Teste de integração real opt-in (`tests/integration/test_real_playlist_e2e.py`):**
  - Só executa quando `RUN_REAL_E2E=1` (mantém `manage.py test` padrão rápido e offline).
  - Submete `POST /api/jobs/` com `TEST_PLAYLIST_URL`, executa `RunWorkerUseCase.process_next()` real, consulta `GET /api/jobs/<id>/` e valida `<id>-cifra.md`, `<id>-drums.mp3` e `<id>-no_drums.mp3` não vazios no disco.

## Out of Scope
- Múltiplos containers separados por etapa, Redis/Celery, deploy cloud/Vercel.

## Capabilities & Impact
- **Repos / Módulos afetados:** `genovalv.drums.custom.chords` (`Dockerfile`, `docker-compose.yml`, `.dockerignore`, `config/settings.py`, `tests/integration/test_real_playlist_e2e.py`, `README.md`)
- **New Capabilities:**
  - `docker-single-container-gpu`: execução unificada da API e worker em 1 container GPU com volumes locais.
  - `real-playlist-e2e-test`: teste E2E real opt-in validando playlist do YouTube até os 3 artefatos finais.

## Success Criteria
- [ ] `docker compose build` gera imagem única sem erro.
- [ ] `RUN_REAL_E2E=1 TEST_PLAYLIST_URL="https://youtube.com/playlist?list=PLDCA7NMbVgr8&si=8zr4eGAYWUZndJvH"` passa dentro do container gerando `<id>-cifra.md`, `<id>-drums.mp3` e `<id>-no_drums.mp3` em `out/`.
- [ ] `tests/unit/` e `tests/integration/` padrão continuam passando 100% offline.
