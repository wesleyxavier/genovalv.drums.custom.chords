# genovalv.drums.custom.chords

<p align="center">
  <img alt="Python 3.12" src="https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white" />
  <img alt="Django 6.1" src="https://img.shields.io/badge/Django-6.1-092E20?logo=django&logoColor=white" />
  <a href="https://github.com/wesleyxavier/genovalv.drums.custom.chords/graphs/contributors">
    <img alt="GitHub Contributors" src="https://img.shields.io/github/contributors/wesleyxavier/genovalv.drums.custom.chords" />
  </a>
  <a href="https://github.com/wesleyxavier/genovalv.drums.custom.chords/issues">
    <img alt="Issues" src="https://img.shields.io/github/issues/wesleyxavier/genovalv.drums.custom.chords?color=0088ff" />
  </a>
  <a href="https://github.com/wesleyxavier/genovalv.drums.custom.chords/pulls">
    <img alt="GitHub pull requests" src="https://img.shields.io/github/issues-pr/wesleyxavier/genovalv.drums.custom.chords?color=0088ff" />
  </a>
  <a href="https://github.com/wesleyxavier/genovalv.drums.custom.chords/commits/develop">
    <img alt="Last Commit" src="https://img.shields.io/github/last-commit/wesleyxavier/genovalv.drums.custom.chords" />
  </a>
</p>

API REST em **Django + Django REST Framework** para geração assíncrona de material de estudo de bateria a partir de músicas com letra: separa o áudio em stems (`.mp3` 320 kbps), transcreve a letra, detecta andamento/compassos/golpes, classifica padrões rítmicos e gera uma **cifra em Markdown** (`<id>-cifra.md`).

> Projeto estruturado em **Arquitetura Limpa** (`domain`, `application`, `infrastructure`, `interfaces`), fila e histórico persistidos em **SQLite**, execução sequencial em GPU via **Worker + Chain of Responsibility + State**, integrado sem Docker.


---


## Sumário

- [O que faz](#o-que-faz)
- [Arquitetura e Padrões](#arquitetura-e-padrões)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Como executar](#como-executar)
- [Endpoints da API](#endpoints-da-api)
- [Etapas do pipeline (Worker)](#etapas-do-pipeline-worker)
- [Dicionário de códigos](#dicionário-de-códigos)
- [Testes](#testes)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Limitações e pendências](#limitações-e-pendências)

---

## O que faz

1. Recebe via HTTP `POST` uma **URL de playlist/vídeo** (YouTube / YT Music) ou **caminhos locais de MP3**.
2. Enfileira o `ProcessingJob` no **SQLite** (`PENDING`) e retorna `202 Accepted` imediatamente.
3. Um worker único sequencial (`manage.py runworker`) consome a fila respeitando o limite de VRAM da GPU (um modelo por vez):
   - Baixa MP3s com `yt-dlp` (quando URL)
   - Separa stems com **Demucs** (`htdemucs`, `.mp3` 320 kbps)
   - Transcreve a letra com **faster-whisper** (`large-v3`)
   - Calcula BPM e compassos com **librosa**
   - Detecta golpes por faixa de frequência (`ffmpeg` + `numpy`) e quantiza em grade de 16 passos
   - Classifica cada compasso segundo [`config/dicionario.yaml`](config/dicionario.yaml)
   - Gera `<id>-cifra.md` de forma determinística e, opcionalmente, revisa texto via **llama.cpp** (`Gemma` ou `Qwen3.6`) com fallback automático
4. Disponibiliza histórico, status por etapa e download seguro de:
   - `<id>-cifra.md`
   - `<id>-drums.mp3`
   - `<id>-no_drums.mp3`

---

## Arquitetura e Padrões

| Camada | Responsabilidade | Principais componentes |
| --- | --- | --- |
| `src/domain/` | Entidades e regras puras (zero I/O) | `ProcessingJob`, `TrackResult`, padrão **State** (`PendingState`, `RunningState`, `CompletedState`, `FailedState`), cálculo de compassos, quantização, classificação, cifra e validação pós-LLM |
| `src/application/` | Casos de uso, portas (`Protocol`) e fluxo | `SubmitJobUseCase`, `GetJobHistoryUseCase`, `GetJobDetailUseCase`, `DownloadArtifactUseCase`, `RunWorkerUseCase`, **Chain of Responsibility** das 6 etapas + cache `manifest.json` |
| `src/infrastructure/` | Persistência e adaptadores externos | `DjangoJobRepository` / `DjangoTrackRepository` (SQLite), `LocalArtifactStore` (escrita atômica `.tmp` + `os.replace`), adaptadores `yt-dlp`, `demucs`, `faster-whisper`, `librosa`, `ffmpeg` + `numpy`, `llama.cpp` |
| `src/interfaces/` | Entrada HTTP e CLI | Views/Serializers DRF (`/api/...`) e comando `python manage.py runworker` |

### Ciclo de vida do Job (`State`)

O campo `status` é persistido no SQLite. Ao carregar um `ProcessingJob`, o domínio instancia o estado correspondente para validar transições permitidas:

```text
PENDING ──▶ RUNNING ──▶ COMPLETED
                   └──▶ FAILED
```

Transições inválidas lançam `InvalidStateTransitionError` antes de gravar no banco.

---

## Requisitos

- **Windows** e **Python 3.12** (`.venv`)
- **ffmpeg** no `PATH` (validado no preflight do worker)
- **GPU NVIDIA** recomendada (referência: RTX 3060, 12 GB VRAM)
- Dependências de processamento de áudio/IA instaladas na `.venv` para execução real do worker:
  - `yt-dlp`, `demucs`, `faster-whisper`, `librosa`, `soundfile`, `numpy`, `PyYAML` (+ `torch` com CUDA)
- **llama.cpp** (opcional) rodando na porta `11435` com modelo `Gemma` ou `Qwen3.6` (sem servidor ativo, o sistema usa a cifra determinística sem falhar)

---

## Instalação

```powershell
git clone git@github.com:wesleyxavier/genovalv.drums.custom.chords.git
cd genovalv.drums.custom.chords
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
```

> **Nota:** `requirements.txt` atual inclui as dependências base da API (`Django`, `djangorestframework`). Para executar o pipeline real de áudio no worker, instale também as bibliotecas de áudio/IA (`demucs`, `faster-whisper`, `librosa`, `soundfile`, `numpy`, `PyYAML`, `yt-dlp` e `torch` CUDA).

---

## Como executar

### Local (`.venv`)

Suba a API e o worker sequencial em terminais separados:

```powershell
# Terminal 1 — API REST
.\.venv\Scripts\python.exe manage.py runserver

# Terminal 2 — Worker sequencial único (protege VRAM da GPU)
.\.venv\Scripts\python.exe manage.py runworker
```

### Docker Compose único (GPU + volumes na raiz)

```powershell
docker compose build
docker compose run --rm --service-ports app python manage.py runserver 0.0.0.0:8000
docker compose run --rm app python manage.py runworker
```

O `docker-compose.yml` monta `.:/app` (persistindo `work/`, `out/` e `db.sqlite3` na mesma pasta do projeto), usa `gpus: all` e aponta `LLM_API_URL` para `http://host.docker.internal:11435/v1/chat/completions`.

Opções do worker:

```powershell
.\.venv\Scripts\python.exe manage.py runworker --once            # processa 1 job e encerra
.\.venv\Scripts\python.exe manage.py runworker --poll-interval 5 # intervalo de polling em segundos
```

---

## Endpoints da API

### 1. Submeter job (`POST /api/jobs/`)

Aceita `playlist` (URL ou diretório local) e/ou `mp3` (caminho ou lista de caminhos), além de `lang`, `llm_model` (`gemma`, `qwen3.6` ou `none`) e `force`.

```json
{
  "playlist": "https://www.youtube.com/playlist?list=SEU_ID",
  "mp3": null,
  "lang": "pt",
  "llm_model": "gemma",
  "force": false
}
```

Resposta `202 Accepted`:

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PENDING",
  "status_url": "/api/jobs/550e8400-e29b-41d4-a716-446655440000/"
}
```

### 2. Listar histórico (`GET /api/jobs/`)

Suporta filtro opcional `?status=PENDING|RUNNING|COMPLETED|FAILED`, `limit` e `offset`.

### 3. Detalhe do job (`GET /api/jobs/<job_id>/`)

Retorna o estado atual do job, eventual `error_message` e a lista de `tracks` com BPM, status de cada etapa e URLs de download.

### 4. Download de artefatos (`GET /api/tracks/<track_id>/download/<artifact>/`)

Valores válidos para `<artifact>`: `cifra`, `drums`, `no_drums`.

- Retorna `200 OK` com streaming do arquivo (validado contra *path traversal* dentro de `out/`)
- Retorna `409 Conflict` se o artefato ainda não estiver pronto

---

## Etapas do pipeline (Worker)

Cada faixa percorre a cadeia **Chain of Responsibility** com cache por hash de parâmetros em `work/<playlist>/<id>/manifest.json`:

| # | Etapa | Ferramenta | Saída principal | Retry |
| --- | --- | --- | --- | --- |
| 1 | `separate_vocals` | Demucs (`htdemucs`) | `vocals.mp3`, `drums.mp3`, `no_drums.mp3` + cópias em `out/` | 1x |
| 2 | `transcribe` | faster-whisper (`large-v3`) | `letra.json` | 1x |
| 3 | `tempo_compasso` | librosa | `compassos.json` (4/4 padrão) | — |
| 4 | `detect_drums` | ffmpeg + numpy | `drums_events.json` (9 bandas) | — |
| 5 | `classify_drums` | `config/dicionario.yaml` | `drums_patterns.json` (grade 16 passos) | — |
| 6 | `make_cifra` | Determinístico + `llama.cpp` (`Gemma`/`Qwen3.6`) | `out/<playlist>/<id>/<id>-cifra.md` | — |

Na etapa 6, a revisão do LLM só é aceita se mantiver ao menos a mesma contagem de códigos de bateria da versão determinística (`KNOWN_DRUM_CODES`).

---

## Dicionário de códigos

Definido em [`config/dicionario.yaml`](config/dicionario.yaml) e sincronizado com [`src/domain/cifra.py`](src/domain/cifra.py):

| Código | Significado |
| --- | --- |
| `S` | Nenhum evento de bateria no compasso |
| `L-h` | Só hi-hat fechado |
| `L-abh` | Aro + bumbo + hi-hat fechado |
| `L-cbh` | Caixa + bumbo + hi-hat fechado |
| `L-cbha` | Caixa + bumbo + hi-hat semi-aberto |
| `L-cbrc` | Caixa + bumbo + cúpula do ride |
| `CR-cs` | Crescendo de caixa + surdo em colcheias |
| `V-cs` | Virada caixa → surdo |
| `V-ct1s` | Virada caixa → tom 1 → surdo |
| `BQ-bpa1` | Bumbo + ataque 1 seco |

---

## Testes

As suítes atuais executam offline usando dublês em memória para os adaptadores externos:

```powershell
# Testes unitários (domain + application)
.\.venv\Scripts\python.exe -m unittest discover -s tests/unit -v

# Testes de integração (endpoints DRF + repository SQLite)
.\.venv\Scripts\python.exe manage.py test tests.integration -v 2

# Teste E2E real com playlist (no container GPU)
docker compose run --rm -e RUN_REAL_E2E=1 -e TEST_LLM_MODEL=qwen3.6 -e "TEST_PLAYLIST_URL=<URL>" app python manage.py test tests.integration.test_real_playlist_e2e -v 2
```

---

## Estrutura do projeto

```text
genovalv.drums.custom.chords/
├── AGENTS.md
├── README.md
├── manage.py
├── requirements.txt
├── config/
│   ├── dicionario.yaml
│   ├── settings.py
│   └── urls.py
├── docs/
│   └── prd/
│       └── genovalv-drums-custom-chords.md
├── openspec/
│   ├── config.yaml
│   ├── schemas/genova-flow/
│   └── changes/mvp-api-unificada/
├── src/
│   ├── domain/          # entidades, State, regras puras (cifra, rhythm, submission)
│   ├── application/     # ports, pipeline (Chain of Responsibility) e use_cases
│   ├── infrastructure/  # models/repositories SQLite, storage atômico e adapters
│   └── interfaces/      # views/serializers DRF e management command runworker
└── tests/
    ├── unit/            # testes unitários puros
    └── integration/     # testes de API + SQLite
```

---

## Limitações e pendências

- Compasso fixo em `4/4` por padrão.
- Leitura de PDF de cifra (Fase 2), autenticação de usuários e player web estão fora do escopo do MVP.
- Os testes atuais validam domínio, cadeia, API e SQLite com fakes; execução real com áudio exige instalar as libs ML/áudio na `.venv` e ter `ffmpeg` no `PATH`.
