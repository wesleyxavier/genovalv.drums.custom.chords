# Design: Pipeline Parity & README Badges

## Context & Constraints
- **Referências:** `AGENTS.md`, `docs/prd/genovalv-drums-custom-chords.md`, `DrumsCustomChords` (`make_cifra.py`, `detect_drums.py`, `separate_vocals.py`).
- **Restrições:** Manter `src/domain/cifra.py` puro (zero I/O); manter arquivos pequenos (< 150 linhas por módulo).

## Technical Decisions
- **Alinhamento horizontal em `cifra.py`:** usar `LyricSegment.words` para mapear o tempo de cada palavra ao compasso (`find_bar_for_time`) e calcular `col_offset` na linha de códigos acima da linha de letra, com quebra automática em ~72 caracteres. — *Motivo / Trade-off:* preserva precisão rítmica visual sem depender de LLM.
- **Reuso de stems em `separator.py`:** checar `input_mp3.parent / "separated" / self._model / input_mp3.stem` antes de rodar `demucs.separate`.
- **Decaimento em `drum_detector.py`:** calcular razão de decaimento pós-pico (`decay_ratio`) sobre frames seguintes para diferenciar `h`/`ha` e `pa1`.

## Contracts & Data Model
- Sem alteração de schema SQLite nem de endpoints REST.

## Risks & Mitigations
- **Risco:** `words` ausente em segmentos curtos do Whisper -> **Mitigação:** fallback para início do segmento (`seg.start`) na coluna 0.
