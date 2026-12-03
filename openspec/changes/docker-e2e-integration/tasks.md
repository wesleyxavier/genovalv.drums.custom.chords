# Tasks: Docker GPU Único & Teste E2E Real

> Regras inegociáveis:
> 1) Trabalhar, testar e commitar EXCLUSIVAMENTE dentro de `worktrees/<branch>/` (nunca na raiz principal).
> 2) Sessão principal: exigir autorização explícita antes de `git commit`, `git push` e `PR`.

## 0. Branch
- [x] 0.1 Validar base `develop` limpa e criar worktree isolado:
  `git worktree add worktrees/docker-e2e-integration -b feature/docker-e2e-integration develop`
- [x] 0.2 Validar hook `pre-commit` ativo e ligar `graphify-out/cache` via junction para a pasta mãe.

## 1. Container Único GPU (`Dockerfile`, `docker-compose.yml`, `.dockerignore`, `config/settings.py`)
- [x] 1.1 Configurar `LLM_API_URL` via variável de ambiente em `config/settings.py`
- [x] 1.2 Criar `Dockerfile` (Python 3.12 + CUDA 12.4 + `ffmpeg` + `libsndfile1` + `requirements.txt`), `.dockerignore` e `docker-compose.yml` (`gpus: all`, volume `.:/app` e volume de cache de modelos)

### 1.3 Commit Grupo 1
- [ ] 1.3.1 Pedir autorização -> `git commit` + `git push`

## 2. Teste E2E Real Opt-in (`tests/integration/test_real_playlist_e2e.py`)
- [x] 2.1 Criar `tests/integration/test_real_playlist_e2e.py` (`skipUnless(RUN_REAL_E2E=1)`) validando `POST /api/jobs/`, `RunWorkerUseCase.process_next()` e os 3 artefatos gerados

### 2.2 Commit Grupo 2
- [ ] 2.2.1 Pedir autorização -> `git commit` + `git push`

## 3. Execute Tests (Offline + Real Container)
- [x] 3.1 Buildar imagem (`docker compose build`), rodar suítes offline (`tests/unit/` e `tests/integration/`) e rodar o teste real com `TEST_PLAYLIST_URL` dentro do container verificando `out/`

## 4. Pre-PR Checklist
- [x] 4.1 Atualizar `README.md` com instruções de execução via Docker Compose
- [x] 4.2 Executar `graphify update .` dentro de `worktrees/docker-e2e-integration/`

## 5. Create PR
- [ ] 5.1 Perguntar explicitamente ao usuário se pode fazer `git push` + gerar o PR (`source: feature/docker-e2e-integration` -> `target: develop`)
- [ ] 5.2 Após confirmação explícita: Commit final + `git push` + criar PR via `gh`
