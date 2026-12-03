# genovalv.drums.custom.chords — Instruções para Agentes de IA

> Documentação para humanos: [README.md](README.md).
> Campos "A definir" devem ser preenchidos pelo dono do projeto. Não invente valores.

## Propósito
API Python com Django para o ecossistema DrumsCustomChords (detalhes funcionais a definir via PRD em `docs/prd/`).

## Stack
- Python (`python` local via `.venv`)
- Django + Django REST Framework (`requirements.txt`)

## Comandos
| Ação | Comando |
| ---- | ------- |
| Build | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` |
| Testes | `.\.venv\Scripts\python.exe manage.py test` |
| Executar | `.\.venv\Scripts\python.exe manage.py runserver` |

## Regras de operação
1. **Regra Zero:** nunca presuma. Requisito ambíguo vira pergunta curta ao usuário.
2. **Autorização:** nunca `commit`, `push` ou criar PR sem "sim" explícito do usuário na conversa.
3. **Nunca sobrescreva** arquivo existente sem perguntar.
4. **graphify:** com `graphify-out/graph.json` presente, consulte `graphify query "<pergunta>"` antes de varrer arquivos. Após alterar código, rode `graphify update .`.

## Fluxo de especificação
OpenSpec (pendente inicialização: `openspec init` falhou por `MODULE_NOT_FOUND` no pacote `@fission-ai/openspec`).

## Convenções
A definir.

## Restrições
- Não copiar código legado diretamente sem especificação/PRD aprovado.
