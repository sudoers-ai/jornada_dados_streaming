# Os chamados do dia a dia: como sao feitos

> ⬅️ [README principal](../README.md)

Para quem mantem o repositorio. O aluno usa so os comandos do README.

## Um chamado e uma pasta

| Arquivo | O que e |
|---|---|
| `chamado.md` | o pedido: `# Titulo`, `**De:** quem pediu`, o que e "resolvido" e o passo a passo |
| `dica1.md` a `dica3.md` | onde olhar, o que esta errado, como resolver |
| `modelo.py` | o arquivo do aluno, com o defeito: o `make cenario` copia para `chamados/<c>.py` |
| `cenario.py` | `abrir()`, `desfazer()` e `conferir(aberto_em)`, que devolve `[(ok, texto)]` |

O motor e `liga/cenarios.py` (Python, no container lab), o mesmo desenho dos outros
repositorios da Jornada. Um pre-requisito que falta vira `Recusa("o que fazer")`. O estado
fica em `.cenarios.json` e `chamados/`, os dois fora do git. Os chamados criam o problema
no schema `chamados` do Postgres, a partir dos eventos deterministicos (`dados/eventos.jsonl`).

## As regras

* **Nenhum atalho resolve.** O `make gabarito` e o `make carregar` nao fecham chamado.
* **So vale com o chamado aberto:** sem o `make cenario`, o `make conferir c=` reprova.
* **A conferencia refaz a conta:** compara o que o seu script gravou em `chamados.*` com a
  referencia (`liga.fluxo`), e checa que a entrada do chamado nao foi adulterada.
* **A ultima linha diz o que falta**, em portugues: e ela que a Jornada mostra.
* **O repositorio nao sabe de moedas.** O relogio, o preco das dicas e as moedas sao da Jornada.
* **Sem solucao aqui:** o repositorio e publico. As solucoes ficam num lugar privado.

## Os tres do Junior

| | O defeito | O que o `abrir()` faz |
|---|---|---|
| `j1` | o alerta roda sobre um lote de ontem (`chamados.lote_batch`), nao sobre o fluxo todo | copia so os eventos ate 07:30 para `chamados.lote_batch` |
| `j2` | o painel retoma de um offset salvo e pula a manha | grava `chamados.offset_salvo` = 200 |
| `j3` | o total conta reentregas (sem idempotencia) | cria `chamados.lote_dup` com pedidos duplicados |

A conferencia reprova tambem quem resolve estragando: mexer no lote de entrada em vez de
corrigir o script.

## Testar

```bash
make testar-cenarios            # abre, reprova, pede as 3 dicas e desfaz cada chamado
make testar-cenarios s=PASTA    # e roda PASTA/<c>.py como chamados/<c>.py e confere que passa
```

O teste guarda e devolve o estado do aluno, e falha se algo fora do schema chamados mudar.
