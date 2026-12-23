# Liga Sudoers — Streaming (Real-Time Data Engineering)

> 🗺️ **Na Jornada, este curso é «A fraude descoberta tarde demais».** Você monta o fluxo de eventos em tempo quase real, com janelas e replay, para que o alerta de fraude saia em segundos.
> Veja onde ele fica no [Mapa da Jornada](https://sudoers-ai.github.io/#/mapa/jornada_dados_streaming) e [como a Jornada funciona](https://sudoers-ai.github.io/#/como).

> A fraude e descoberta no dia seguinte. A diretoria quer o alerta em segundos.

Nesta disciplina você monta, do zero, um pipeline de eventos em tempo quase
real para o e-commerce da Liga Sudoers: o pedido entra num **log distribuido**
(Apache Kafka), passa por **janelas**, **tolerancia a atraso** e **replay**, e
termina num **alerta de fraude** que sai em segundos. Tudo roda na sua maquina,
em Docker, e cabe em **8 GB**.

## O que você vai aprender

- Filas e logs distribuidos: topicos, particoes, offsets e grupos de consumo;
- Ordenacao por particao e a escolha da chave;
- **CDC** com Debezium: mudancas no banco virando eventos;
- Janelas por **tempo de evento** e **watermark** (dados atrasados);
- Garantias de entrega, **consumer lag**, **replay** e reprocessamento;
- Um alerta de fraude em tempo quase real.

## Como a disciplina funciona

- **A trilha** são 8 etapas, cada uma numa pasta propria sob `trilha/`. Em cada
  uma você escreve um pequeno job (um arquivo em `resposta/`) que le o fluxo e
  grava o resultado no Postgres (schema `stream`).
- **A prova** e `make conferir e=N`: ela não olha o seu código, olha o resultado,
  e compara com a conta certa. Como os eventos são **deterministicos** (os
  mesmos em qualquer maquina), a conferencia e a mesma para todos.
- **Os chamados do dia a dia** (o Junior) vem depois da trilha: `make cenarios`.

> **As duas regras da Jornada, desde o comeco:**
> nenhuma etapa passa so por subir o ambiente (o `conferir` sempre pede algo que
> você fez), e os dados saem **iguais** em qualquer maquina (semente fixa,
> eventos gerados de forma deterministica, nada baixado da internet).

## Instalar

Voce vai precisar do Docker aberto. So isso.

1. `make instalar` — baixa as ferramentas prontas da Jornada (so na primeira
   vez; depois fica guardado no seu computador).
2. `make subir` — liga tudo e deixa o ambiente pronto com os dados da Liga.

Pronto. Comece pela primeira pasta da trilha.

Dica: se um dia aparecer "ha versao nova", e porque a Jornada melhorou as
ferramentas. Enquanto voce estiver no meio de um desafio, nada muda. Quando
quiser atualizar, feche os desafios abertos e rode `make atualizar`.

## Pre-requisitos

### Estou no Windows (a maioria da turma)

Siga o guia [Preparando o Windows](./docs/windows.md): instala o WSL2 com
Ubuntu, o Docker Desktop e o `make`. Depois, volte para ca e trabalhe **dentro do
terminal do Ubuntu**.

### Estou no Linux ou no Mac

Precisa de **Docker**, **Docker Compose v2** e **make**. Reserve pelo menos
**6 GB** de RAM e **~6 GB** de disco para o Docker (as imagens da familia e o
Kafka pesam). Confira com `make verificar`.

## Comecando em 5 minutos

Digite uma linha de cada vez:

```bash
# 1. baixe o repositorio
mkdir -p ~/jornada
cd ~/jornada
git clone https://github.com/sudoers-ai/jornada_dados_streaming.git
cd jornada_dados_streaming

# 2. confira o terreno (Docker, portas 9620-9622, memoria)
make verificar

# 3. baixe as imagens da familia da Jornada (so na primeira vez)
make instalar

# 4. suba o Kafka, o Postgres e o lab, e prepare os dados
make subir

# 5. veja onde voce parou
make status
```

É a mesma pasta do botão **Instalar**, então a Jornada reconhece a cópia. Se ela já estiver aberta, recarregue a página.

Já baixou em outra pasta e ainda não clicou em **Instalar**? No terminal, crie a pasta com `mkdir -p ~/jornada`, mova o curso com `mv ~/jornada_dados_streaming ~/jornada/` (se você baixou em outro lugar, troque `~/jornada_dados_streaming` por ele) e recarregue a página. Se já clicou, peça ajuda na Recepção da Liga antes de mover.

O `make subir` gera o fluxo canonico em `dados/eventos.jsonl` (600 pedidos,
sempre os mesmos). Dai em diante, comece pela etapa 1.

## A trilha

| Etapa | Roteiro | Conta na nota? |
|---|---|---|
| 1. A fila e o log | [01_fila_e_log](./trilha/01_fila_e_log/README.md) | sim |
| 2. Ordem e particao | [02_ordem_e_particao](./trilha/02_ordem_e_particao/README.md) | sim |
| 3. CDC: o banco virando eventos | [03_cdc](./trilha/03_cdc/README.md) | sim |
| 4. Janelas por tempo de evento | [04_janelas](./trilha/04_janelas/README.md) | sim |
| 5. Dados atrasados e watermark | [05_dados_atrasados](./trilha/05_dados_atrasados/README.md) | sim |
| 6. Entrega e atraso de consumo | [06_entrega_e_lag](./trilha/06_entrega_e_lag/README.md) | extra |
| 7. Replay e reprocessamento | [07_replay](./trilha/07_replay/README.md) | extra |
| 8. O alerta de fraude | [08_alerta_de_fraude](./trilha/08_alerta_de_fraude/README.md) | sim |

As etapas 6 e 7 são **extras**: não entram na nota, mas preparam o alerta da
etapa 8. O [checklist do aluno](./docs/checklist.md) acompanha tudo.

## Onde eu parei? Fiz certo?

- `make status` — os servicos e o que ja foi feito em cada etapa;
- `make conferir e=N` — confere a etapa N, item por item;

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=N` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## Chamados do dia a dia

Depois da trilha, você vira Junior e recebe chamados: alguem da Liga relata um
problema, sem dizer a causa.

```bash
make cenarios          # a lista
make cenario c=j1      # abre o primeiro
make conferir c=j1     # resolvi?
make dica c=j1         # travei
```

## O que subiu

| Servico | O que e | Porta |
|---|---|---|
| `kafka` | Apache Kafka (KRaft, um no) — o log de eventos | 9620 |
| `postgres` | o banco da loja (origem do CDC) e o destino dos resultados | 9621 |
| `lab` | imagem `liga-base` da familia (confluent-kafka) — onde o seu código roda | — |
| `connect` | Kafka Connect + Debezium (so a etapa 3; `make cdc`) | 9622 |

## Recursos complementares

As aulas do canal [@TalkSudoers](https://www.youtube.com/@TalkSudoers) acompanham a Jornada em
vídeo. Cada etapa mostra as aulas da sua; aqui ficam os cortes de apoio e as aulas para aprofundar.

<!-- videos:inicio apoio -->
## 📚 Material de apoio

Cortes rápidos sobre streaming e tempo real.

**Streaming e tempo real**

- [Streaming de Dados](https://www.youtube.com/shorts/4Sd3pMO16Ak)
- [Tesla, Web II O  Transformando Informação em Tempo Real!](https://www.youtube.com/shorts/vgyOYsLIjG0)
- [Processamento Distribuído  A Nova Locomotiva da Humanidade](https://www.youtube.com/shorts/o0Tqy5DgRT0)
<!-- videos:fim apoio -->

<!-- videos:inicio aprofundar -->
## Para aprofundar

Aulas mais longas, para quem quer ir além da trilha.

**Eventos e tempo real**

- [Aula 18 -  Ferramentas para Realtime](https://www.youtube.com/watch?v=PHh2s2NsfoQ)

**O curso do Transacional ao Big Data**

- [Aula 01 - do Transacional ao Big Data - Introdução](https://www.youtube.com/watch?v=ynrL9EMXX5A)
<!-- videos:fim aprofundar -->

Deixe seu like e comentario nos vídeos: ajuda e incentiva o trabalho da Liga.

## Comandos do dia a dia

A lista inteira: `make ajuda`. Os detalhes em [docs/comandos.md](./docs/comandos.md).

## Licenca

Material da Liga Sudoers para a Jornada de Dados. Uso educacional.

---

# ➡️ Comece em [trilha/01_fila_e_log/README.md](./trilha/01_fila_e_log/README.md)
