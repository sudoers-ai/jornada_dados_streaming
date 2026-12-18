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

## Os tres do Pleno

Duas horas cada. O chamado diz o sintoma, e a causa fica para o aluno achar. Cada
conferencia refaz a conta a partir dos eventos deterministicos e checa que a entrada
do chamado nao foi adulterada.

| | A causa escondida | O que o `abrir()` faz | Resolvido quando |
|---|---|---|---|
| `p1` | o painel e o relatorio da diretoria estao no MESMO grupo de consumo, entao o Kafka divide as particoes entre eles e nenhum ve o fluxo inteiro | cria `chamados.particoes` com os 600 pedidos repartidos em 3 particoes (por `id_cliente % 3`) | cada relatorio, no seu proprio grupo, leu os 600 pedidos |
| `p2` | a janela fecha sem tolerancia (watermark 0) e descarta todo pedido que nao chegou no mesmo segundo do evento | cria `chamados.chegadas` com o atraso real de cada um dos 600 pedidos | a janela conta quem chegou dentro de 120s pela hora do evento, e so os 58 fora da tolerancia ficam a parte |
| `p3` | a chave de particao e a `uf`, entao os pedidos de um cliente se espalham por particoes e sao lidos fora de ordem | cria `chamados.log_p3` com os 600 eventos na ordem do log | os pedidos de cada cliente voltam a ordem do log (a chave passa a ser o `id_cliente`) |

E reprova quem resolve estragando: espalhar os pedidos na tabela de particoes para
caber no grupo compartilhado (`p1`); zerar o atraso das chegadas (`p2`); reescrever a
`uf` do log para jogar tudo numa particao (`p3`).

## Os tres do Senior

Tres horas cada. O chamado conta o sintoma, a causa fica para o aluno, e a correcao
pede uma decisao de projeto. A conferencia refaz a conta e exige a entrada intacta.

| | A causa escondida | O que o `abrir()` faz | Resolvido quando |
|---|---|---|---|
| `s1` | o replay partiu do resultado antigo e ACRESCENTOU os alertas novos, em vez de refazer o historico; o lixo da regra velha (pedido caro sem rajada) ficou | cria `chamados.alertas_estado` com os 10 alertas falsos da regra antiga | `chamados.alertas_s1` tem so os alertas da regra corrigida sobre todo o historico, sem a sobra antiga |
| `s2` | o consumidor confirma o offset ANTES de gravar; a queda no meio perde o lote (no maximo uma vez) | cria `chamados.fluxo_s2` (os 600 em ordem) e `chamados.falha_s2` (a queda no seq 350) | mesmo com a queda, os 600 pedidos foram gravados, cada um uma vez (gravar e depois confirmar, com gravacao idempotente) |
| `s3` | o CDC e aplicado na ordem de CHEGADA (fora de ordem, com reentrega), entao a cidade antiga vence e os apagados voltam | cria `chamados.cdc_log_s3` com os eventos de `liga.cdc` entregues invertidos e com uma reentrega | `chamados.estado_s3` tem a ultima cidade de cada cliente (aplicando pela ordem do log, o `lsn`) |

E reprova quem resolve estragando: apagar o estado antigo em vez de refazer o historico
(`s1`); adiar a queda para fora do fluxo (`s2`); reescrever a ordem de entrega do log
de CDC (`s3`).

## Testar

```bash
make testar-cenarios            # abre, reprova, pede as 3 dicas e desfaz cada chamado
make testar-cenarios s=PASTA    # e roda PASTA/<c>.py como chamados/<c>.py e confere que passa
```

O teste guarda e devolve o estado do aluno, e falha se algo fora do schema chamados mudar.
