# Delta Spec: MVP API Unificada

## ADDED Requirements

### Requirement: Submissão e Fila SQLite (Spec 01)
The system SHALL aceitar `POST /api/jobs/` com `playlist` (URL ou diretório local) e/ou `mp3` (arquivo ou lista), `lang`, `llm_model` (`gemma`, `qwen3.6` ou `none`) e `force`, validando no `domain/` e persistindo `ProcessingJob` no SQLite com status inicial `PENDING`.

#### Scenario: Submissão válida
- **WHEN** cliente envia `POST /api/jobs/` com `playlist` ou `mp3` válidos
- **THEN** sistema grava `ProcessingJob` (`status = PENDING`) no SQLite e retorna `202 Accepted` com `job_id` e `status_url`

#### Scenario: Entrada inválida ou caminho inexistente
- **WHEN** payload não tem `playlist` nem `mp3`, ou aponta para caminho local inexistente
- **THEN** sistema retorna `400 Bad Request` sem gravar no SQLite

---

### Requirement: Worker Sequencial & Pipeline Integrado (Spec 02)
The system SHALL executar `manage.py runworker` consumindo 1 job `PENDING` por vez do SQLite, governando transições pelo padrão **State** (`PENDING -> RUNNING -> COMPLETED | FAILED`) e executando cada música pela cadeia **Chain of Responsibility** (`Download -> SeparateVocals -> Transcribe -> TempoCompasso -> DetectDrums -> ClassifyDrums -> MakeCifra`) sem Docker, com cache `manifest.json` e escrita atômica (`.tmp` + `os.replace`).

#### Scenario: Execução sequencial na GPU
- **WHEN** existem dois jobs `PENDING` na fila SQLite
- **THEN** worker só inicia o segundo job após concluir (`COMPLETED` ou `FAILED`) o primeiro, garantindo um modelo por vez na VRAM

#### Scenario: Cache válido e retry
- **WHEN** faixa já possui `manifest.json` válido com mesmos parâmetros e `force = false`
- **THEN** handlers em cache são pulados; falhas em `SeparateVocals` ou `Transcribe` aplicam retry automático (1x) antes de falhar

#### Scenario: Transição inválida de State ou falha externa
- **WHEN** ocorre tentativa de transição inválida de estado ou ausência de `ffmpeg` no preflight
- **THEN** `State` bloqueia a transição inválida e falhas gravam `error_message` + log em `work/<playlist>/<id>/logs/` marcando `FAILED`

---

### Requirement: Histórico, Status & Download (Spec 03)
The system SHALL expor `GET /api/jobs/`, `GET /api/jobs/<job_id>/` e `GET /api/tracks/<track_id>/download/<artifact>/` (`cifra`, `drums`, `no_drums`) com proteção contra path traversal.

#### Scenario: Consulta e download de faixa concluída
- **WHEN** cliente consulta job `COMPLETED` e solicita download de `cifra`, `drums` ou `no_drums`
- **THEN** API retorna metadados das faixas/etapas e faz streaming seguro do arquivo dentro de `out/`

#### Scenario: Recurso inexistente ou arquivo ausente
- **WHEN** `job_id`/`track_id` não existe ou arquivo não está presente em `out/`
- **THEN** API retorna `404 Not Found` (ou `409 Conflict` se pendente)

---

### Requirement: Revisão LLM (`Gemma` / `Qwen3.6`) & Fallback (Spec 04)
The system SHALL enviar apenas texto para `llama.cpp` (porta `11435`, modelo `gemma` ou `qwen3.6`) quando `llm_model != none`, aceitando a revisão apenas se preservar a contagem dos códigos de bateria (`KNOWN_DRUM_CODES`).

#### Scenario: LLM offline ou alterando códigos
- **WHEN** `llama.cpp` está offline, dá timeout ou remove/altera códigos na resposta
- **THEN** sistema descarta revisão, registra aviso no log e salva `<id>-cifra.md` determinístico sem falhar o job
