# Tasks: Pipeline Parity & README Badges

> Regras inegociáveis:
> 1) Trabalhar, testar e commitar EXCLUSIVAMENTE dentro de `worktrees/<branch>/` (nunca na raiz principal).
> 2) Sessão principal: exigir autorização explícita antes de `git commit`, `git push` e `PR`.

## 0. Branch
- [x] 0.1 Validar `develop` atualizada e criar worktree isolado:
  `git worktree add worktrees/pipeline-parity-and-readme -b feature/pipeline-parity-and-readme develop`
- [x] 0.2 Validar hook `pre-commit` ativo e ligar `graphify-out/cache` via junction para a pasta mãe.
- [x] 0.3 Limpar worktree antigo `worktrees/mvp-api-unificada` após migrar o `README.md` com badges.

## 1. Alinhamento da Cifra (`src/domain/cifra.py`)
- [x] 1.1 Implementar quebra de segmentos longos e alinhamento horizontal de códigos sobre a palavra exata via `LyricSegment.words`

### 1.2 Commit Grupo 1
- [x] 1.2.1 Pedir autorização -> `git commit` + `git push` (commit local realizado no worktree; sem push)

## 2. Paridade de Áudio & Dependências (`requirements.txt`, `separator.py`, `drum_detector.py`)
- [x] 2.1 Completar `requirements.txt` com `demucs`, `faster-whisper`, `librosa`, `soundfile`, `numpy`, `PyYAML`, `yt-dlp`
- [x] 2.2 Adicionar reuso de stems `separated/<model>/<id>/` em `separator.py` e refinamento de decaimento/choke em `drum_detector.py`

### 2.3 Commit Grupo 2
- [x] 2.3.1 Pedir autorização -> `git commit` + `git push` (commit local realizado no worktree; sem push)

## 3. Execute Tests (Unit / Integration)
- [x] 3.1 Adicionar testes em `tests/unit/` para alinhamento horizontal, silêncio/fallback, reuso de stems e decaimento, rodar `tests/unit/` e `tests/integration/` e confirmar 100% pass

## 4. Pre-PR Checklist
- [x] 4.1 Aplicar `README.md` completo com badges pertinentes
- [x] 4.2 Executar `graphify update .` dentro de `worktrees/pipeline-parity-and-readme/`

## 5. Create PR
- [ ] 5.1 Perguntar explicitamente ao usuário se pode fazer `git push` + gerar o PR (`source: feature/pipeline-parity-and-readme` -> `target: develop`)
- [ ] 5.2 Após confirmação explícita: Commit final + `git push` + criar PR via MCP/`gh`
