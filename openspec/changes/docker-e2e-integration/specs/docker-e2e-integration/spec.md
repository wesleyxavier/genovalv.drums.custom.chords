# Delta Spec: Docker GPU Único & Teste E2E Real

## ADDED Requirements

### Requirement: Execução unificada em container Docker único com GPU e volumes locais
The system SHALL fornecer `Dockerfile` e `docker-compose.yml` rodando API e worker em container único com acesso a GPU (`--gpus all`) e volume montado na raiz do projeto (`work/`, `out/`, `db.sqlite3`).

#### Scenario: Worker processa dentro do container gravando na pasta local
- **WHEN** container executa `manage.py runworker` com volume `.:/app`
- **THEN** artefatos em `work/`, `out/` e `db.sqlite3` ficam persistidos diretamente na pasta do projeto no host

### Requirement: Teste E2E real opt-in com playlist
The system SHALL disponibilizar teste de integração em `tests/integration/test_real_playlist_e2e.py` que só executa com `RUN_REAL_E2E=1` e `TEST_PLAYLIST_URL`, validando todo o fluxo real até os artefatos finais.

#### Scenario: Execução padrão sem `RUN_REAL_E2E`
- **WHEN** `manage.py test` é executado sem `RUN_REAL_E2E=1`
- **THEN** o teste real é pulado (`skipUnless`) e a suíte offline passa normalmente

#### Scenario: Execução real com playlist do YouTube
- **WHEN** `RUN_REAL_E2E=1` e `TEST_PLAYLIST_URL` apontam para playlist válida dentro do container
- **THEN** job atinge `COMPLETED` e gera `<id>-cifra.md`, `<id>-drums.mp3` e `<id>-no_drums.mp3` não vazios
