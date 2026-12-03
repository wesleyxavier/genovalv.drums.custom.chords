# PRD — genovalv.drums.custom.chords

> **Tipo:** PRD inicial · **Data:** 2026-12-03 · **Status:** Implementada
> **Fluxo alvo:** OpenSpec (pendente `openspec init` por ausência do pacote `@fission-ai/openspec`)

## 1. Resumo & Dor
- **O quê:** API Python (Django + DRF) com Arquitetura Limpa, fila e histórico em SQLite, que recebe URL de playlist (YouTube/YT Music) ou MP3s locais e gera assincronamente stems em MP3 320 kbps (`drums`, `no_drums`) e cifra de bateria em Markdown (`<id>-cifra.md`).
- **Problema:** O pipeline original funciona apenas via CLI local (`src/run.py`) e espalha dependências em containers Docker separados sem persistência de histórico nem API HTTP.
- **Ator(es):** Músico/operador local ou cliente HTTP (web/desktop) consumindo a API.
- **Objetivo do recorte:** Permitir disparo, acompanhamento, histórico e download dos artefatos via API REST integrada (sem Docker), protegendo os 12 GB de VRAM da GPU.

## 2. Escopo
- **Essencial (MVP):**
  - Endpoint `POST` para submeter playlist URL / MP3(s) e criar job na fila SQLite.
  - Worker único sequencial (`manage.py runworker`) executando as 6 etapas por música sem Docker (`yt-dlp`, `Demucs`, `faster-whisper`, `librosa`, detecção por banda FFT, classificação YAML, montagem da cifra).
  - Persistência de histórico de jobs, músicas, status por etapa e logs em SQLite.
  - Endpoints `GET` para listar histórico, consultar status de job e baixar `<id>-cifra.md`, `<id>-drums.mp3` e `<id>-no_drums.mp3`.
  - Revisão opcional de texto via `llama.cpp` (porta `11435`) suportando modelo configurável (`Gemma` ou `Qwen3.6`), com fallback determinístico.
  - Arquitetura Limpa (`domain/`, `application/`, `infrastructure/` com `repository` SQLite, `interfaces/` Django/DRF) e pasta `tests/unit/`.
- **Fora do escopo (não fazer):**
  - Autenticação/cadastro de usuários, multi-tenant e billing.
  - Leitura de PDF de cifra (Fase 2), OCR, player web/frontend ou Redis/Celery.
  - Reescrita de modelos ML em outra linguagem. (Execução local ou em **container Docker único com GPU e volumes locais** é suportada.)

## 3. Regras Globais & Invariantes Técnicos
- **Regras de negócio transversais:**
  - Execução estritamente sequencial na GPU (12 GB VRAM): `Demucs`, `Whisper` e `llama.cpp` (`Gemma`/`Qwen3.6`) nunca rodam em paralelo.
  - Stems sempre em `.mp3` 320 kbps (`--mp3 --mp3-bitrate 320`, mínimo 192 kbps); proibido `.wav` como saída do pipeline.
  - Tempos, compassos (4/4 padrão), grade de 16 passos e posições dos códigos são calculados deterministicamente no `domain/` em Python — nunca pelo LLM.
  - Escrita atômica em disco (`.tmp` + `os.replace`) e cache por música em `work/<playlist>/<id>/manifest.json`.
  - Lista de códigos sincronizada entre `config/dicionario.yaml` e o catálogo do `domain/`.
- **Stack (alto nível):**
  - Python 3.12 (`.venv`), Django + Django REST Framework, SQLite, `ffmpeg` no PATH, `yt-dlp`, `demucs` (`htdemucs`), `faster-whisper` (`large-v3`), `librosa`, `soundfile`, `numpy`, `PyYAML`, `llama.cpp` externo opcional (porta `11435`, `Gemma` ou `Qwen3.6`).
  - Camadas: `domain/` (entidades + regras puras + padrão **State** do `ProcessingJob`), `application/` (use cases + ports + **Chain of Responsibility** das etapas), `infrastructure/` (`repository` SQLite + adaptadores ML/áudio/LLM/storage), `interfaces/` (views/serializers/URLs DRF + `manage.py runworker`).
- **Contratos & Entidades Conceituais:**
  - `ProcessingJob`: `id, source_type (playlist_url|local_dir|mp3), source_ref, llm_model (gemma|qwen3.6|none), status (PENDING|RUNNING|COMPLETED|FAILED), current_step, error_message, created_at, finished_at`.
  - `TrackResult`: `id, job_id, playlist_name, track_id, title, bpm, status (PENDING|RUNNING|COMPLETED|FAILED), step_statuses, out_cifra_path, out_drums_path, out_no_drums_path, log_path`.
  - `DrumDictionary`: `bands (faixas/limiares), codes (S, L-*, CR-*, V-*, BQ-*)`.
- **Dependências / Impacto no existente:** N/A — repositório novo independente (`genovalv.drums.custom.chords`); não copiar código legado sem passar pelas specs.

## 4. Mapa de Fases & Specs

| Ordem | Fase | Spec | Depende de |
| --- | --- | --- | --- |
| 1 | Fase 1 — Core API | Spec 01 — Submissão & Fila SQLite | — |
| 2 | Fase 1 — Core API | Spec 02 — Worker Sequencial & Pipeline Integrado | Spec 01 |
| 3 | Fase 1 — Core API | Spec 03 — Histórico, Status & Download de Artefatos | Spec 01, Spec 02 |
| 4 | Fase 1 — Core API | Spec 04 — Revisão LLM (`Gemma` / `Qwen3.6`) & Fallback | Spec 02 |

---

## 5. Specs Funcionais (Atômicas)

### Spec 01 — Submissão & Fila SQLite
- **Objetivo -> Intenção:** Receber pedido de processamento via HTTP `POST` e enfileirar em SQLite -> desacoplar requisição web da execução pesada na GPU.
- **Atores & Contexto:** Cliente HTTP -> `interfaces/` (DRF endpoint) -> `application/` -> `repository` SQLite.
- **Comportamento:** Recebe payload (`playlist` URL/caminho ou `mp3` caminho/lista, `lang`, `llm_model`, `force`), valida entrada no `domain/`, cria `ProcessingJob` com status `PENDING` no SQLite e retorna `202 Accepted` com `job_id` e URL de status.
- **Estados / Regras / Validações:** Pelo menos `playlist` ou `mp3` obrigatório; `llm_model` aceita `gemma`, `qwen3.6` ou `none`.
- **Bordas & Erros:** Payload vazio/inválido -> `400 Bad Request` com detalhe; caminho local inexistente -> `400 Bad Request`; falha de escrita no SQLite -> `500` sem criar job parcial.
- **Critérios de Aceite (Dado/Quando/Então):**
  - Dado payload válido com URL de playlist Quando enviado `POST` Então retorna `202` com `job_id` e registro `PENDING` persistido no SQLite.
  - Dado payload sem `playlist` nem `mp3` Quando enviado `POST` Então retorna `400` e nada é gravado.
- **Fora do escopo da spec:** Execução de áudio, upload binário multipart ou autenticação.

### Spec 02 — Worker Sequencial & Pipeline Integrado
- **Objetivo -> Intenção:** Processar jobs `PENDING` em sequência estrita no worker único -> evitar OOM nos 12 GB de VRAM e eliminar dependência de Docker.
- **Atores & Contexto:** Comando `manage.py runworker` -> `application/` (use case orquestrador) -> `infrastructure/` (`yt-dlp`, `demucs`, `faster-whisper`, `librosa`, `ffmpeg`, `manifest.json`, `repository` SQLite).
- **Comportamento:** Faz preflight (`ffmpeg`, scripts/adaptadores), busca próximo `ProcessingJob` `PENDING`, transiciona via **State** para `RUNNING`, resolve músicas (`yt-dlp` se URL) e executa 1 música por vez pela cadeia **Chain of Responsibility** (`Download -> SeparateVocals -> Transcribe -> TempoCompasso -> DetectDrums -> ClassifyDrums -> MakeCifra`), respeitando cache `manifest.json`, gravando saídas em `out/<playlist>/<id>/` e atualizando `TrackResult` e `ProcessingJob` (`COMPLETED` ou `FAILED` via **State**).
- **Estados / Regras / Validações:** O `status` fica persistido no banco SQLite; ao carregar o `ProcessingJob`, o `domain/` instancia o **State** correspondente (`PENDING -> RUNNING -> COMPLETED | FAILED`), bloqueando transições inválidas antes de gravar no `repository`. Cada handler da cadeia verifica cache antes de rodar e aplica retry automático (1x) apenas em `SeparateVocals` e `Transcribe`. Parâmetro alterado invalida cache da etapa e seguintes.
- **Bordas & Erros:** `ffmpeg` ausente no preflight -> aborta worker com erro explícito; falha em uma música -> registra `error_message` + log em `work/<playlist>/<id>/logs/`, marca `FAILED` e libera fila para o próximo job; reinício do worker com job preso em `RUNNING` -> marca ou retoma de forma segura sem corromper `.tmp`.
- **Critérios de Aceite (Dado/Quando/Então):**
  - Dado dois jobs `PENDING` na fila Quando o worker executa Então o segundo job só inicia após término do primeiro.
  - Dado música já processada com mesmo `manifest.json` e `force=false` Quando reexecutada Então etapas válidas são puladas do cache.
- **Fora do escopo da spec:** Paralelismo multi-GPU ou execução em containers Docker.

### Spec 03 — Histórico, Status & Download de Artefatos
- **Objetivo -> Intenção:** Consultar histórico de execuções, progresso por etapa e baixar os arquivos finais -> dar visibilidade completa ao cliente HTTP.
- **Atores & Contexto:** Cliente HTTP -> `interfaces/` (DRF endpoints `GET`) -> `application/` -> `repository` SQLite + storage local `out/`.
- **Comportamento:**
  - `GET` lista de jobs (paginada, ordenada do mais recente, com filtro por `status`).
  - `GET` detalhe do job (status, etapa atual, lista de `TrackResult` com links/rotas para download e erro se `FAILED`).
  - `GET` download de artefato (`cifra`, `drums`, `no_drums`) por `track_id` fazendo streaming seguro do arquivo em `out/<playlist>/<id>/`.
- **Estados / Regras / Validações:** Download só permitido quando arquivo existir e pertencer ao diretório `out/` (proteção contra path traversal).
- **Bordas & Erros:** `job_id` ou `track_id` inexistente -> `404 Not Found`; artefato ainda não gerado ou removido do disco -> `404`/`409` claro.
- **Critérios de Aceite (Dado/Quando/Então):**
  - Dado job `COMPLETED` com 2 faixas Quando cliente consulta detalhe do job Então retorna as 2 faixas, BPM e rotas de download.
  - Dado `track_id` concluído Quando cliente solicita download de `no_drums` Então retorna MP3 320 kbps com `Content-Type` adequado.
- **Fora do escopo da spec:** Streaming HLS/DASH ou exclusão em massa de arquivos via API.

### Spec 04 — Revisão LLM (`Gemma` / `Qwen3.6`) & Fallback Determinístico
- **Objetivo -> Intenção:** Melhorar legibilidade da cifra com LLM local (`llama.cpp`) sem perder precisão rítmica -> garantir segurança contra alucinação e resiliência offline.
- **Atores & Contexto:** Caso de uso `make_cifra` (`application/`) -> `domain/` (validador) + `infrastructure/` (adaptador HTTP `llama.cpp` porta `11435`).
- **Comportamento:** Gera cifra determinística no `domain/`; se `llm_model != none`, envia apenas texto para `llama.cpp` (`Gemma` ou `Qwen3.6` conforme configurado); valida resposta no `domain/` checando preservação da contagem dos códigos de bateria; se válida, salva versão revisada, senão descarta e salva versão determinística.
- **Estados / Regras / Validações:** LLM nunca recebe áudio nem calcula BPM/compassos/códigos; preservação mínima da contagem de códigos obrigatória (`KNOWN_DRUM_CODES`).
- **Bordas & Erros:** Servidor `llama.cpp` offline, timeout ou resposta alterando códigos -> registra aviso no log da etapa, usa cifra determinística e não falha o job.
- **Critérios de Aceite (Dado/Quando/Então):**
  - Dado servidor `llama.cpp` offline Quando `make_cifra` executa Então gera `<id>-cifra.md` determinístico e conclui a faixa sem erro.
  - Dado resposta do `Qwen3.6` ou `Gemma` removendo um código `L-cbh` Quando validada Então resposta é descartada e vale a cifra determinística.
- **Fora do escopo da spec:** Chamada a APIs pagas externas ou gerenciamento de processo do `llama.cpp`.
