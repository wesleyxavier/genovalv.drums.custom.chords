# Proposal: Pipeline Parity & README Badges

- **PRD Ref:** `docs/prd/genovalv-drums-custom-chords.md` (`Spec 02`, `Spec 04`)
- **PRD Check:** `[x]` Escopo dentro das Specs 02 e 04 · `[x]` Respeita `Fora do escopo` e `Regras Globais` do PRD

## Why
A PR #1 (`feature/base-structure`) entregou a estrutura base da API e worker, mas deixou 3 gaps funcionais em relação ao pipeline original (`DrumsCustomChords`) além da atualização do `README.md` com badges.

## What Changes
- **Documentação (`README.md`):** aplicar versão completa com sumário, arquitetura, payloads e badges pertinentes ao repositório `wesleyxavier/genovalv.drums.custom.chords`.
- **Dependências (`requirements.txt`):** adicionar bibliotecas de áudio/IA necessárias ao worker (`demucs`, `faster-whisper`, `librosa`, `soundfile`, `numpy`, `PyYAML`, `yt-dlp`), documentando instalação de `torch` CUDA.
- **Alinhamento horizontal da cifra (`src/domain/cifra.py`):** posicionar códigos de bateria horizontalmente sobre a palavra exata via `words` (word timestamps), quebrar segmentos longos e marcar trechos de silêncio vocal.
- **Detecção e reuso de stems (`drum_detector.py` e `separator.py`):** adicionar distinção por decaimento/choke (`ha` vs `h`, `pa1` seco, `rc` cúpula) e reuso de stems pré-separados em `separated/htdemucs/<id>/`.
- **Testes unitários (`tests/unit/`):** cobrir alinhamento por palavra, silêncio vocal, regras de decaimento e reuso de stems.

## Out of Scope
- Leitura de PDF de cifra (Fase 2), autenticação, player frontend e Docker.

## Capabilities & Impact
- **Repos / Módulos afetados:** `genovalv.drums.custom.chords` (`README.md`, `requirements.txt`, `src/domain/cifra.py`, `src/infrastructure/adapters/drum_detector.py`, `src/infrastructure/adapters/separator.py`, `tests/unit/`)
- **New / Modified Capabilities:**
  - `pipeline-parity-and-readme`: paridade funcional de cifra/detecção/stems + `requirements.txt` completo + `README.md` com badges.
- **Constraints:** Sem Docker; `domain/` puro sem I/O; stems `.mp3` 320 kbps.

## Success Criteria
- [ ] `README.md` atualizado com badges válidos do repositório.
- [ ] `cifra.py` alinha códigos horizontalmente sobre a palavra de início/mudança usando `words`.
- [ ] `separator.py` reaproveita stems em `separated/htdemucs/<id>/` quando existentes.
- [ ] `tests/unit/` e `tests/integration/` passam 100%.
