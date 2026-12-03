# genovalv.drums.custom.chords

API Python com Django + DRF em Arquitetura Limpa, fila e histórico em SQLite, worker sequencial (Chain of Responsibility + State) integrado sem Docker e revisão opcional por LLM (`Gemma` ou `Qwen3.6` via `llama.cpp`).

## Objetivo
Receber URL de playlist (YouTube/YT Music) ou MP3s locais via API REST, processar sequencialmente na GPU (12 GB VRAM) e gerar `<id>-cifra.md`, `<id>-drums.mp3` e `<id>-no_drums.mp3` (MP3 320 kbps).

## Arquitetura
- `src/domain/`: entidades, padrão **State** (`PendingState`, `RunningState`, `CompletedState`, `FailedState`) e regras puras.
- `src/application/`: ports (`Protocol`), use cases e **Chain of Responsibility** das etapas.
- `src/infrastructure/`: `repository` SQLite (`DjangoJobRepository`, `DjangoTrackRepository`), storage atômico e adaptadores locais (`yt-dlp`, `demucs`, `faster-whisper`, `librosa`, `ffmpeg`, `llama.cpp`).
- `src/interfaces/`: endpoints DRF e comando `manage.py runworker`.

## Endpoints
- `POST /api/jobs/` — submete `playlist` / `mp3`, `lang`, `llm_model` (`gemma | qwen3.6 | none`), `force` -> `202 Accepted`
- `GET /api/jobs/?status=` — lista histórico de jobs em SQLite
- `GET /api/jobs/<job_id>/` — detalhe do job e faixas
- `GET /api/tracks/<track_id>/download/<artifact>/` — download de `cifra`, `drums` ou `no_drums`

## Como executar
```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
# Em outro terminal (worker sequencial único para GPU 12 GB):
.\.venv\Scripts\python.exe manage.py runworker
```

## Testes
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests/unit -v
.\.venv\Scripts\python.exe manage.py test tests.integration -v 2
```

## Regras de domínio
- Execução estritamente sequencial na GPU (`Demucs`, `Whisper` e `llama.cpp` nunca rodam juntos).
- Stems sempre em `.mp3` 320 kbps (mínimo 192 kbps).
- `status` persistido em SQLite e governado por **State**; LLM (`Gemma`/`Qwen3.6` na porta `11435`) apenas revisa texto preservando contagem de códigos, com fallback determinístico.
