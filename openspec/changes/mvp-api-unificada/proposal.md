# Proposal: MVP API Unificada (DrumsCustomChords)

- **PRD Ref:** `docs/prd/genovalv-drums-custom-chords.md` (`Spec 01`, `Spec 02`, `Spec 03`, `Spec 04`)
- **PRD Check:** `[x]` Escopo dentro das Specs 01–04 · `[x]` Respeita `Fora do escopo` e `Regras Globais` do PRD

## Why
Unificar em uma única entrega a API Django + DRF com Arquitetura Limpa, fila e histórico em SQLite, worker sequencial (Chain of Responsibility + State) integrado sem Docker e revisão opcional por LLM (`Gemma` ou `Qwen3.6` via `llama.cpp`).

## What Changes
- **Arquitetura Limpa (`src/`):** `domain/` (entidades, **State** do `ProcessingJob`, regras puras de compasso/grid 16 passos/classificação/alinhamento/validação LLM), `application/` (ports `Protocol`, use cases e **Chain of Responsibility** das etapas), `infrastructure/` (`repository` SQLite via Django ORM, adaptadores `yt-dlp`, `demucs`, `faster-whisper`, `librosa`, `ffmpeg`, `llama.cpp`, `manifest.json` + escrita atômica `.tmp`), `interfaces/` (endpoints DRF + `manage.py runworker`).
- **API REST (`Spec 01` + `Spec 03`):** `POST /api/jobs/`, `GET /api/jobs/`, `GET /api/jobs/<job_id>/` e `GET /api/tracks/<track_id>/download/<artifact>/` (`cifra`, `drums`, `no_drums`).
- **Worker Sequencial (`Spec 02` + `Spec 04`):** `manage.py runworker` consumindo fila SQLite, rodando 1 música/etapa por vez na GPU (12 GB VRAM) sem Docker, exportando MP3 320 kbps e `<id>-cifra.md` com fallback determinístico caso `llama.cpp` (`Gemma`/`Qwen3.6`) esteja offline ou altere códigos.
- **Testes (`tests/unit/` e `tests/integration/`):** suíte unitária offline para `domain/` e `application/` + testes de integração de endpoints/repository.

## Out of Scope
- Autenticação/usuários, multi-tenant, billing, PDF da Fase 2, player frontend, Redis/Celery e Docker.

## Capabilities & Impact
- **Repos / Módulos afetados:** `genovalv.drums.custom.chords` (`src/`, `config/`, `tests/unit/`, `tests/integration/`, `requirements.txt`, `README.md`)
- **New Capabilities:**
  - `submissao-fila-sqlite`: `POST /api/jobs/` e persistência `PENDING` em SQLite.
  - `worker-pipeline-integrado`: `manage.py runworker` com **Chain of Responsibility** + **State**, cache `manifest.json`, sem Docker.
  - `historico-download-artefatos`: listagem, status por etapa e download seguro de `<id>-cifra.md`, `<id>-drums.mp3`, `<id>-no_drums.mp3`.
  - `revisao-llm-fallback`: revisão opcional `Gemma` / `Qwen3.6` preservando contagem de códigos com fallback determinístico.
- **Constraints:** Sem Docker; GPU sequencial (12 GB VRAM); stems sempre MP3 320 kbps (mín. 192); `status` persistido em SQLite e governado por **State**.

## Success Criteria
- [ ] `POST /api/jobs/` enfileira no SQLite (`202 Accepted`) e `manage.py runworker` processa sequencialmente até `COMPLETED` ou `FAILED`.
- [ ] `GET /api/jobs/`, `GET /api/jobs/<id>/` e download dos 3 artefatos funcionam com proteção de path traversal.
- [ ] `tests/unit/` e `tests/integration/` passam 100% sem GPU/Docker/áudio real (usando fakes).
