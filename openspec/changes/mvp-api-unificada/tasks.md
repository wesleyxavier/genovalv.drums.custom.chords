# Tasks: MVP API Unificada

> Regras inegociáveis:
> 1) Trabalhar, testar e commitar EXCLUSIVAMENTE dentro de `worktrees/<branch>/` (nunca na raiz principal).
> 2) Sessão principal: exigir autorização explícita antes de `git commit`, `git push` e `PR`.
> 3) Subagent (em `worktrees/<branch>/`): pode fazer `git commit` local por grupo; PROIBIDO `git push` ou `PR` sem perguntar ao usuário se pode gerar o PR.

## 0. Branch
- [ ] 0.1 Validar base `develop` limpa e criar worktree isolado via `openspec-worktree`:
  `git worktree add worktrees/mvp-api-unificada -b feature/mvp-api-unificada develop`
- [ ] 0.2 Validar hook `pre-commit` ativo (`.git/hooks/pre-commit`) e ligar `graphify-out/cache` do worktree para a pasta mãe via junction (`New-Item -ItemType Junction -Path worktrees/mvp-api-unificada/graphify-out/cache -Target <repo-root>/graphify-out/cache`).

## 1. Domain (`src/domain/`)
- [ ] 1.1 Criar entidades (`ProcessingJob`, `TrackResult`, `Bar`, `DrumEvent`, `DrumPattern`, `LyricSegment`) e padrão **State** (`PendingState`, `RunningState`, `CompletedState`, `FailedState`)
- [ ] 1.2 Implementar regras puras (validação de entrada, cálculo de compassos, quantização 16 passos, classificação por `dicionario.yaml`, alinhamento de cifra e validação pós-LLM `KNOWN_DRUM_CODES`)

### 1.3 Commit Grupo 1
- [ ] 1.3.1 Sessão principal: pedir autorização -> `git commit` + `git push` | Subagent: `git commit` local em `worktrees/mvp-api-unificada/` (sem push)

## 2. Application (`src/application/`)
- [ ] 2.1 Definir ports (`Protocol`) para `JobRepository`, `TrackRepository`, `PathValidator`, `PlaylistDownloader`, `AudioSeparator`, `LyricsTranscriber`, `BeatTracker`, `DrumDetector`, `LlmReviewer` e `ArtifactStore`
- [ ] 2.2 Implementar use cases (`SubmitJobUseCase`, `GetJobHistoryUseCase`, `DownloadArtifactUseCase`, `RunWorkerUseCase`) e cadeia **Chain of Responsibility** das etapas com cache `manifest.json` e retry (1x)

### 2.3 Commit Grupo 2
- [ ] 2.3.1 Sessão principal: pedir autorização -> `git commit` + `git push` | Subagent: `git commit` local em `worktrees/mvp-api-unificada/` (sem push)

## 3. Infrastructure (`src/infrastructure/`)
- [ ] 3.1 Criar app Django de persistência (`ProcessingJobModel`, `TrackResultModel`, migrations SQLite) e `DjangoJobRepository` / `DjangoTrackRepository`
- [ ] 3.2 Implementar adaptadores locais sem Docker (`yt-dlp`, `demucs` 320kbps MP3, `faster-whisper`, `librosa`, `ffmpeg` + `numpy`, `llama.cpp` HTTP para `Gemma`/`Qwen3.6` com fallback, escrita atômica `.tmp` + `os.replace`) e `config/dicionario.yaml`

### 3.3 Commit Grupo 3
- [ ] 3.3.1 Sessão principal: pedir autorização -> `git commit` + `git push` | Subagent: `git commit` local em `worktrees/mvp-api-unificada/` (sem push)

## 4. Interfaces (`src/interfaces/`, `config/urls.py`)
- [ ] 4.1 Implementar endpoints DRF (`POST /api/jobs/`, `GET /api/jobs/`, `GET /api/jobs/<job_id>/`, `GET /api/tracks/<track_id>/download/<artifact>/` com proteção de path traversal)
- [ ] 4.2 Implementar comando `python manage.py runworker` (preflight `ffmpeg` + execução sequencial na fila SQLite)

### 4.3 Commit Grupo 4
- [ ] 4.3.1 Sessão principal: pedir autorização -> `git commit` + `git push` | Subagent: `git commit` local em `worktrees/mvp-api-unificada/` (sem push)

## 5. Execute Tests (`tests/unit/`, `tests/integration/`)
- [ ] 5.1 Criar testes em `tests/unit/` (State, regras puras, Chain of Responsibility, Use Cases e fallback LLM com fakes) e `tests/integration/` (endpoints DRF + SQLite repository), rodar em `worktrees/mvp-api-unificada/` e confirmar 100% pass

## 6. Pre-PR Checklist
- [ ] 6.1 Atualizar `README.md` com endpoints, `manage.py runworker`, configuração `Gemma`/`Qwen3.6` e testes
- [ ] 6.2 Executar `graphify update .` dentro de `worktrees/mvp-api-unificada/`
- [ ] 6.3 Atualizar `Status: Implementada` em `docs/prd/genovalv-drums-custom-chords.md`

## 7. Create PR
- [ ] 7.1 Perguntar explicitamente ao usuário se pode fazer `git push` + gerar o PR (`source: feature/mvp-api-unificada` -> `target: develop`)
- [ ] 7.2 Após confirmação explícita: Commit final (se pendente) + `git push` + criar PR via MCP
