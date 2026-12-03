# Graph Report - mvp-api-unificada  (2026-12-03)

## Corpus Check
- 50 files · ~12,249 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 477 nodes · 1513 edges · 35 communities (26 shown, 9 thin omitted)
- Extraction: 66% EXTRACTED · 34% INFERRED · 0% AMBIGUOUS · INFERRED: 509 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dc9ec777`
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

## God Nodes (most connected - your core abstractions)
1. `ProcessingJob` - 80 edges
2. `PipelineContext` - 62 edges
3. `LlmModel` - 54 edges
4. `TrackResult` - 54 edges
5. `Bar` - 53 edges
6. `DrumEvent` - 50 edges
7. `LyricSegment` - 50 edges
8. `PipelineHandler` - 39 edges
9. `JobStatus` - 39 edges
10. `DomainValidationError` - 38 edges

## Surprising Connections (you probably didn't know these)
- `FakeArtifactStore` --uses--> `PipelineContext`  [INFERRED]
  tests/unit/test_application_chain.py → src/application/pipeline.py
- `FakeDownloader` --uses--> `JobStatus`  [INFERRED]
  tests/unit/test_application_use_cases.py → src/domain/entities.py
- `FakePathValidator` --uses--> `JobStatus`  [INFERRED]
  tests/unit/test_application_use_cases.py → src/domain/entities.py
- `FakePipeline` --uses--> `JobStatus`  [INFERRED]
  tests/unit/test_application_use_cases.py → src/domain/entities.py
- `FakePreflight` --uses--> `JobStatus`  [INFERRED]
  tests/unit/test_application_use_cases.py → src/domain/entities.py

## Import Cycles
- None detected.

## Communities (35 total, 9 thin omitted)

### Community 0 - "genovalv.drums.custom.chords — Instruções para Agentes de IA"
Cohesion: 0.12
Nodes (15): Comandos, Convenções, Fluxo de especificação, genovalv.drums.custom.chords — Instruções para Agentes de IA, Propósito, Regras de operação, Restrições, Stack (+7 more)

### Community 1 - "genovalv.drums.custom.chords"
Cohesion: 0.09
Nodes (40): Protocol, build_default_pipeline(), ClassifyDrumsHandler, DetectDrumsHandler, MakeCifraHandler, _param_hash(), PipelineContext, PipelineHandler (+32 more)

### Community 2 - "main"
Cohesion: 0.07
Nodes (29): LookupError, JobRepository, PathValidator, PlaylistDownloader, PreflightChecker, TrackRepository, ArtifactNotReadyError, DownloadArtifactUseCase (+21 more)

### Community 3 - "asgi.py"
Cohesion: 0.09
Nodes (28): APITestCase, datetime, Enum, JobStatus, ProcessingJob, SourceType, utc_now(), CompletedState (+20 more)

### Community 6 - "wsgi.py"
Cohesion: 0.13
Nodes (15): APIView, FileResponse, Request, Response, GetJobHistoryUseCase, LocalArtifactStore, LocalPathValidator, Any (+7 more)

### Community 7 - "__init__.py"
Cohesion: 0.14
Nodes (16): BaseCommand, RuntimeError, Path, LyricWord, normalize_bitrate(), sanitize_folder_name(), DemucsSeparator, FfmpegNumpyDrumDetector (+8 more)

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
Cohesion: 0.22
Nodes (3): ArtifactStore, Any, Path

## Knowledge Gaps
- **67 isolated node(s):** `Migration`, `Meta`, `Propósito`, `Stack`, `Comandos` (+62 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProcessingJob` connect `asgi.py` to `genovalv.drums.custom.chords`, `main`, `wsgi.py`, `__init__.py`, `ArtifactStore`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Why does `PipelineContext` connect `genovalv.drums.custom.chords` to `main`, `wsgi.py`, `__init__.py`, `ArtifactStore`, `FakeArtifactStore`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Why does `LlmModel` connect `genovalv.drums.custom.chords` to `main`, `asgi.py`, `__init__.py`, `ArtifactStore`, `FakeArtifactStore`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Are the 39 inferred relationships involving `ProcessingJob` (e.g. with `ArtifactStore` and `AudioSeparator`) actually correct?**
  _`ProcessingJob` has 39 INFERRED edges - model-reasoned connections that need verification._
- **Are the 26 inferred relationships involving `PipelineContext` (e.g. with `ArtifactStore` and `AudioSeparator`) actually correct?**
  _`PipelineContext` has 26 INFERRED edges - model-reasoned connections that need verification._
- **Are the 38 inferred relationships involving `LlmModel` (e.g. with `ClassifyDrumsHandler` and `DetectDrumsHandler`) actually correct?**
  _`LlmModel` has 38 INFERRED edges - model-reasoned connections that need verification._
- **Are the 33 inferred relationships involving `TrackResult` (e.g. with `ArtifactStore` and `AudioSeparator`) actually correct?**
  _`TrackResult` has 33 INFERRED edges - model-reasoned connections that need verification._