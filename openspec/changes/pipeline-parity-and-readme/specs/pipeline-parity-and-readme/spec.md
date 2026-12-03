# Delta Spec: Pipeline Parity & README Badges

## ADDED Requirements

### Requirement: Alinhamento horizontal por palavra e silêncio vocal na cifra
The system SHALL posicionar cada código de bateria na linha imediatamente acima da letra, alinhado horizontalmente à palavra correspondente ao tempo do compasso via `word_timestamps`, quebrando linhas longas e sinalizando pausas instrumentais/vocais.

#### Scenario: Segmento com palavras e mudança de padrão no meio da frase
- **WHEN** `build_deterministic_cifra` recebe segmento com `words` e mudança de padrão entre palavras
- **THEN** o código é inserido na coluna horizontal exata da palavra onde o padrão começa ou muda

#### Scenario: Segmento sem alteração de código
- **WHEN** o padrão do compasso se mantém igual ao anterior
- **THEN** o código não é repetido desnecessariamente sobre a linha seguinte

### Requirement: Reuso de stems pré-separados
The system SHALL verificar a existência de `separated/<model>/<id>/drums.mp3` e `no_drums.mp3` (ou `vocals.mp3`) antes de invocar `demucs.separate`, reutilizando os stems válidos.

#### Scenario: Stems já presentes em `separated/`
- **WHEN** os arquivos em `separated/htdemucs/<id>/` existem e não estão vazios
- **THEN** `DemucsSeparator` copia/converte os stems para `work/` e `out/` sem reexecutar Demucs

### Requirement: Refinamento de detecção por decaimento/choke
The system SHALL distinguir `ha` (hi-hat semi-aberto) vs `h` (fechado), `pa1` (ataque seco) e `rc` (cúpula do ride) considerando envelope/decaimento além de pico por banda.

#### Scenario: Ataque curto vs sustentado na banda de pratos
- **WHEN** detector analisa picos em banda de hi-hat ou ataque
- **THEN** classifica eventos curtos/secos separadamente de eventos sustentados
