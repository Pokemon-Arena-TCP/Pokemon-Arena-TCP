# Batalha Pokémon em Rede

Jogo de batalha Pokémon por turnos, em terminal, para **2 jogadores** conectados por rede. Projeto acadêmico em Python que usa **sockets TCP** e mensagens em **JSON**.

Um jogador roda o **servidor** e o outro roda o **cliente**. Cada um escolhe 3 Pokémon de um catálogo de 15 e eles lutam até um dos times ficar sem Pokémon vivos.

## Tecnologias

Tudo usa apenas a biblioteca padrão do Python 3. Não há nada para instalar com pip.

- **socket**: comunicação TCP entre servidor e cliente.
- **json**: formato das mensagens de rede e do catálogo de Pokémon.
- **random**: sorteio de acerto dos golpes e desempate de velocidade.
- **pathlib**: localizar o arquivo do catálogo em qualquer sistema operacional.

## Como o jogo funciona

- Cada jogador monta uma equipe de 3 Pokémon, sem repetir.
- A cada turno, o jogador **ataca** com um dos 4 golpes ou **troca** de Pokémon (trocar gasta o turno).
- Quem tem mais **velocidade** age primeiro. Em empate, é sorteado.
- Os golpes podem **errar**, de acordo com a precisão.
- O dano considera o dano do golpe, o ataque contra a defesa e a **vantagem de tipo** (1.5x forte, 0.5x fraco, 1x neutro).
- Quando um Pokémon é nocauteado, o jogador escolhe outro vivo. Perde quem ficar sem Pokémon vivos.

## Arquitetura

O **servidor é a autoridade**: guarda o estado da batalha, sorteia acertos, calcula o dano e envia o resultado. O **cliente** só exibe as telas, lê o teclado e envia a ação escolhida.

As mensagens trafegam em **JSON, uma por linha** (terminada em `\n`), sempre com um campo `tipo`. Tipos usados: `catalogo`, `selecao`, `equipe_confirmada`, `seu_turno`, `atacar`, `trocar`, `solicitar_troca`, `resumo_turno`, `fim_partida` e `erro`.

## Estrutura do projeto

```
pokemon-rede/
├── dados/
│   └── pokedex.json      # catálogo com 15 Pokémon e seus golpes
├── jogo/
│   ├── __init__.py       # arquivo vazio
│   ├── pokemon.py        # classe Pokemon: vida, atributos e golpes
│   ├── treinador.py      # classe Treinador: equipe, ativo e troca
│   ├── batalha.py        # regras: velocidade, precisão, tipos e dano
│   └── equipes.py        # carrega o JSON e valida/monta equipes
├── rede/
│   ├── __init__.py       # arquivo vazio
│   └── protocolo.py      # enviar e receber JSON pelo socket
├── servidor.py           # servidor e lógica da partida
├── cliente.py            # cliente (interface do segundo jogador)
├── teste_json.py         # testes manuais
├── teste_pokemon.py
├── teste_treinador.py
└── teste_batalha.py
```

## O que cada arquivo faz

- **pokemon.py**: representa um Pokémon, com vida, atributos e golpes. Recebe dano sem deixar a vida ficar negativa.
- **treinador.py**: guarda a equipe, o Pokémon ativo, quem está vivo, e faz a troca com validações.
- **batalha.py**: contém as regras do combate, como ordem por velocidade, sorteio de acerto, tabela de tipos e fórmula de dano.
- **equipes.py**: lê o `pokedex.json` e valida a escolha de 3 índices (inteiros, distintos e dentro do intervalo).
- **protocolo.py**: serializa dicionários em JSON e lê do socket até encontrar a quebra de linha.
- **servidor.py**: abre o socket, coordena a seleção de equipes, roda o loop de turnos, trata nocautes e envia o resultado final.
- **cliente.py**: conecta ao servidor, envia a equipe e responde às mensagens recebidas (turno, troca, resumo e fim de partida).
- **teste_\*.py**: scripts simples que imprimem resultados para conferir cada parte separadamente.

## Como rodar

### Requisitos

- Python 3.8 ou superior
- Git (opcional, para clonar)

### 1. Baixar o projeto

```bash
git clone <URL-DO-REPOSITORIO>
cd <NOME-DA-PASTA>
```

Ou baixe o ZIP pelo botão **Code** do GitHub e extraia.

### 2. Criar e ativar o ambiente virtual (.venv)

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

No PowerShell, se der erro de permissão, rode `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo. Para sair do ambiente, use `deactivate`.

O projeto não tem dependências externas, então não é preciso rodar `pip install`.

### 3. Jogar no mesmo computador

Abra **dois terminais** na pasta do projeto, ambos com o `.venv` ativo.

**Terminal 1, servidor:**
```bash
python servidor.py
```
Pressione Enter para aceitar IP `127.0.0.1` e porta `5000`, digite seu nome e escolha 3 Pokémon (exemplo: `0 1 2`).

**Terminal 2, cliente:**
```bash
python cliente.py
```
Pressione Enter para IP e porta padrão, digite seu nome e escolha 3 Pokémon. A batalha começa.

### 4. Jogar em dois computadores

1. No PC do servidor, descubra o IP local (`ipconfig` no Windows, `ip a` no Linux).
2. No servidor, informe o IP `0.0.0.0` e a porta desejada.
3. No cliente, informe o IP do PC do servidor e a mesma porta.
4. Os dois precisam estar na mesma rede, e a porta pode precisar ser liberada no firewall.

### 5. Rodar os testes

```bash
python teste_json.py
python teste_pokemon.py
python teste_treinador.py
python teste_batalha.py
```

Rode sempre a partir da **pasta raiz** do projeto.

## Problemas comuns

- **ModuleNotFoundError: jogo ou rede**: rode da pasta raiz e confira se as pastas `jogo/` e `rede/` existem.
- **FileNotFoundError: pokedex.json**: mantenha o arquivo em `dados/pokedex.json` e rode da raiz.
- **ConnectionRefusedError**: o servidor não está rodando, ou IP e porta estão errados.
- **Address already in use**: a porta está ocupada, use outra (por exemplo `5001`) nos dois lados.
- **python não encontrado**: use `python3` no Linux e macOS, ou `py` no Windows.

## Autores

Projeto desenvolvido para a disciplina de redes de computadores. 
 | Desenvolvedores |
 | Gabriel |
 | Kauan |
 | Gabriel Koch |
 | Diego |
 | Centro Universitário Nobre de Feira de Santana Unifan |
