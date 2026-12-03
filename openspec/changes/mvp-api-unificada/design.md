# Design: MVP API Unificada

## Context & Constraints
- **Referências:** `AGENTS.md`, `docs/prd/genovalv-drums-custom-chords.md` (`Specs 01–04`), `graphify` (`27 nodes`).
- **Restrições:** Python 3.12 + Django + DRF + SQLite; sem Docker; execução sequencial na GPU (RTX 3060 12 GB VRAM); stems `.mp3` 320 kbps; escrita atômica `.tmp` + `os.replace`.

## Technical Decisions
- **Arquitetura Limpa com `repository` SQLite:** `domain/` (entidades, **State** do `ProcessingJob`, regras puras de compassos/grade 16 passos/classificação/alinhamento/validador LLM), `application/` (ports `Protocol`, use cases e **Chain of Responsibility** das etapas), `infrastructure/` (`DjangoJobRepository` + `DjangoTrackRepository`, adaptadores `yt-dlp`, `demucs`, `faster-whisper`, `librosa`, `ffmpeg`, `llama.cpp`, `manifest.json`), `interfaces/` (views/serializers DRF + `manage.py runworker`).
- **State persistido em SQLite:** coluna `status` gravada no banco; ao hidratar o `ProcessingJob`, o `domain/` instancia o `State` correspondente (`PendingState`, `RunningState`, `CompletedState`, `FailedState`) para validar transições antes de persistir.
- **Chain of Responsibility no Worker:** cada etapa é um `PipelineHandler` recebendo `TrackContext` e consultando cache `manifest.json`, facilitando testes unitários em `tests/unit/` com adaptadores fake.

## Contracts & Data Model
- **Endpoints:**
  - `POST /api/jobs/` -> `202` (`job_id`, `status`, `status_url`)
  - `GET /api/jobs/` -> lista paginada com filtro `?status=`
  - `GET /api/jobs/<job_id>/` -> detalhe do job + lista de `TrackResult`
  - `GET /api/tracks/<track_id>/download/<artifact>/` -> `cifra | drums | no_drums`
- **Modelos SQLite:** `ProcessingJobModel` e `TrackResultModel`.

## Risks & Mitigations
- **Risco:** worker cair com job em `RUNNING` -> **Mitigação:** no startup do `runworker`, detectar jobs presos em `RUNNING` e marcar `FAILED` (ou retomar com segurança via `manifest.json`).
- **Risco:** concorrência na GPU -> **Mitigação:** worker único sequencial (`runworker`) consumindo 1 job por vez.
