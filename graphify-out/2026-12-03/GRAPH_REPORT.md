# Graph Report - pipeline-parity-and-readme  (2026-12-03)

## Corpus Check
- 75 files · ~16,351 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 591 nodes · 1612 edges · 40 communities (31 shown, 9 thin omitted)
- Extraction: 80% EXTRACTED · 20% INFERRED · 0% AMBIGUOUS · INFERRED: 323 edges (avg confidence: 0.51)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c60dcecc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- genovalv.drums.custom.chords — Instruções para Agentes de IA
- genovalv.drums.custom.chords
- main
- asgi.py
- settings.py
- urls.py
- wsgi.py
- __init__.py
- ADDED Requirements
- Tasks: MVP API Unificada
- PRD — genovalv.drums.custom.chords
- Tasks: [Change Name]
- Delta Spec: [Capability Name]
- Proposal: MVP API Unificada (DrumsCustomChords)
- Proposal: [Change Name]
- Design: MVP API Unificada
- Design: [Change Name]
- ArtifactStore
- FakeArtifactStore
- main
- InfrastructureConfig
- InterfacesConfig
- asgi.py
- wsgi.py
- 0001_initial.py
- __init__.py
- PipelineContext
- ._process_track
- FakeStore
- DemucsSeparator

## God Nodes (most connected - your core abstractions)
1. `ProcessingJob` - 80 edges
2. `PipelineContext` - 55 edges
3. `Bar` - 54 edges
4. `LyricSegment` - 53 edges
5. `TrackResult` - 53 edges
6. `LlmModel` - 44 edges
7. `DrumEvent` - 44 edges
8. `JobStatus` - 32 edges
9. `PipelineHandler` - 31 edges
10. `ArtifactStore` - 27 edges

## Surprising Connections (you probably didn't know these)
- `InMemoryJobRepo` --uses--> `ArtifactNotReadyError`  [INFERRED]
  tests/unit/test_application_use_cases.py → src/application/exceptions.py
- `TestJobsApiAndRepository` --uses--> `JobStatus`  [INFERRED]
  tests/integration/test_api_and_repository.py → src/domain/entities.py
- `FakeDownloader` --uses--> `JobStatus`  [INFERRED]
  tests/unit/test_application_use_cases.py → src/domain/entities.py
- `FakePathValidator` --uses--> `JobStatus`  [INFERRED]
  tests/unit/test_application_use_cases.py → src/domain/entities.py
- `FakePipeline` --uses--> `JobStatus`  [INFERRED]
  tests/unit/test_application_use_cases.py → src/domain/entities.py

## Import Cycles
- None detected.

## Communities (40 total, 9 thin omitted)

### Community 0 - "genovalv.drums.custom.chords — Instruções para Agentes de IA"
Cohesion: 0.07
Nodes (26): Comandos, Convenções, Fluxo de especificação, genovalv.drums.custom.chords — Instruções para Agentes de IA, Propósito, Regras de operação, Restrições, Stack (+18 more)

### Community 1 - "genovalv.drums.custom.chords"
Cohesion: 0.10
Nodes (31): Enum, _build_annotation_line(), build_deterministic_cifra(), _codes_in_window(), extract_drum_codes(), find_bar_for_time(), is_valid_llm_review(), _resolve_col() (+23 more)

### Community 2 - "main"
Cohesion: 0.05
Nodes (30): APIView, FileResponse, LookupError, Request, Response, ArtifactNotReadyError, Raised when a requested job or track does not exist., Raised when a requested artifact has not been generated yet. (+22 more)

### Community 3 - "asgi.py"
Cohesion: 0.11
Nodes (16): datetime, JobStatus, utc_now(), InvalidStateTransitionError, Raised when a job attempts an invalid lifecycle state transition., CompletedState, FailedState, JobState (+8 more)

### Community 6 - "wsgi.py"
Cohesion: 0.20
Nodes (9): ADDED Requirements, Delta Spec: Pipeline Parity & README Badges, Requirement: Alinhamento horizontal por palavra e silêncio vocal na cifra, Requirement: Refinamento de detecção por decaimento/choke, Requirement: Reuso de stems pré-separados, Scenario: Ataque curto vs sustentado na banda de pratos, Scenario: Segmento com palavras e mudança de padrão no meio da frase, Scenario: Segmento sem alteração de código (+1 more)

### Community 7 - "__init__.py"
Cohesion: 0.07
Nodes (25): APITestCase, BaseCommand, Exception, JobRepository, TrackRepository, GetJobDetailUseCase, GetJobHistoryUseCase, Any (+17 more)

### Community 8 - "ADDED Requirements"
Cohesion: 0.13
Nodes (14): ADDED Requirements, Delta Spec: MVP API Unificada, Requirement: Histórico, Status & Download (Spec 03), Requirement: Revisão LLM (`Gemma` / `Qwen3.6`) & Fallback (Spec 04), Requirement: Submissão e Fila SQLite (Spec 01), Requirement: Worker Sequencial & Pipeline Integrado (Spec 02), Scenario: Cache válido e retry, Scenario: Consulta e download de faixa concluída (+6 more)

### Community 9 - "Tasks: MVP API Unificada"
Cohesion: 0.14
Nodes (13): 0. Branch, 1.3 Commit Grupo 1, 1. Domain (`src/domain/`), 2.3 Commit Grupo 2, 2. Application (`src/application/`), 3.3 Commit Grupo 3, 3. Infrastructure (`src/infrastructure/`), 4.3 Commit Grupo 4 (+5 more)

### Community 10 - "PRD — genovalv.drums.custom.chords"
Cohesion: 0.18
Nodes (10): 1. Resumo & Dor, 2. Escopo, 3. Regras Globais & Invariantes Técnicos, 4. Mapa de Fases & Specs, 5. Specs Funcionais (Atômicas), PRD — genovalv.drums.custom.chords, Spec 01 — Submissão & Fila SQLite, Spec 02 — Worker Sequencial & Pipeline Integrado (+2 more)

### Community 11 - "Tasks: [Change Name]"
Cohesion: 0.20
Nodes (9): 0. Branch, 1.3 Commit Grupo 1, 1. [Nome do Grupo 1], 2.2 Commit Grupo 2, 2. [Nome do Grupo 2], 3. Execute Tests (Unit / Integration / E2E), 4. Pre-PR Checklist, 5. Create PR (+1 more)

### Community 12 - "Delta Spec: [Capability Name]"
Cohesion: 0.25
Nodes (7): ADDED Requirements, Delta Spec: [Capability Name], MODIFIED Requirements, REMOVED Requirements, Requirement: [Nome do requisito], Scenario: [Caminho feliz], Scenario: [Caso de borda / erro]

### Community 13 - "Proposal: MVP API Unificada (DrumsCustomChords)"
Cohesion: 0.29
Nodes (6): Capabilities & Impact, Out of Scope, Proposal: MVP API Unificada (DrumsCustomChords), Success Criteria, What Changes, Why

### Community 14 - "Proposal: [Change Name]"
Cohesion: 0.29
Nodes (6): Capabilities & Impact, Out of Scope, Proposal: [Change Name], Success Criteria, What Changes, Why

### Community 15 - "Design: MVP API Unificada"
Cohesion: 0.33
Nodes (5): Context & Constraints, Contracts & Data Model, Design: MVP API Unificada, Risks & Mitigations, Technical Decisions

### Community 16 - "Design: [Change Name]"
Cohesion: 0.33
Nodes (5): Context & Constraints, Contracts & Data Model, Design: [Change Name], Risks & Mitigations, Technical Decisions

### Community 17 - "ArtifactStore"
Cohesion: 0.20
Nodes (3): ArtifactStore, Any, Path

### Community 19 - "main"
Cohesion: 0.20
Nodes (9): 0. Branch, 1.2 Commit Grupo 1, 1. Alinhamento da Cifra (`src/domain/cifra.py`), 2.3 Commit Grupo 2, 2. Paridade de Áudio & Dependências (`requirements.txt`, `separator.py`, `drum_detector.py`), 3. Execute Tests (Unit / Integration), 4. Pre-PR Checklist, 5. Create PR (+1 more)

### Community 22 - "asgi.py"
Cohesion: 0.29
Nodes (6): Capabilities & Impact, Out of Scope, Proposal: Pipeline Parity & README Badges, Success Criteria, What Changes, Why

### Community 23 - "wsgi.py"
Cohesion: 0.33
Nodes (5): Context & Constraints, Contracts & Data Model, Design: Pipeline Parity & README Badges, Risks & Mitigations, Technical Decisions

### Community 35 - "PipelineContext"
Cohesion: 0.08
Nodes (36): Protocol, DetectDrumsHandler, Any, Path, SeparateVocalsHandler, TempoCompassoHandler, TranscribeHandler, _param_hash() (+28 more)

### Community 36 - "._process_track"
Cohesion: 0.09
Nodes (14): CompletedProcess, RuntimeError, normalize_bitrate(), Path, YtDlpDownloader, FfmpegNumpyDrumDetector, Any, Path (+6 more)

## Knowledge Gaps
- **95 isolated node(s):** `Migration`, `Meta`, `Propósito`, `Stack`, `Comandos` (+90 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProcessingJob` connect `__init__.py` to `genovalv.drums.custom.chords`, `main`, `asgi.py`, `PipelineContext`, `ArtifactStore`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Why does `PipelineContext` connect `PipelineContext` to `ArtifactStore`, `FakeArtifactStore`, `genovalv.drums.custom.chords`, `__init__.py`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Why does `TrackResult` connect `__init__.py` to `genovalv.drums.custom.chords`, `main`, `asgi.py`, `PipelineContext`, `ArtifactStore`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `ProcessingJob` (e.g. with `ArtifactStore` and `AudioSeparator`) actually correct?**
  _`ProcessingJob` has 35 INFERRED edges - model-reasoned connections that need verification._
- **Are the 12 inferred relationships involving `PipelineContext` (e.g. with `DetectDrumsHandler` and `SeparateVocalsHandler`) actually correct?**
  _`PipelineContext` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Are the 28 inferred relationships involving `Bar` (e.g. with `DetectDrumsHandler` and `SeparateVocalsHandler`) actually correct?**
  _`Bar` has 28 INFERRED edges - model-reasoned connections that need verification._
- **Are the 28 inferred relationships involving `LyricSegment` (e.g. with `DetectDrumsHandler` and `SeparateVocalsHandler`) actually correct?**
  _`LyricSegment` has 28 INFERRED edges - model-reasoned connections that need verification._