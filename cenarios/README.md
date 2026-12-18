# Os chamados do dia a dia: como são feitos

> ⬅️ [README principal](../README.md)

Para quem mantem o repositório. O aluno usa so os comandos do README.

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

* **Nenhum atalho resolve.** O `make gabarito` e o `make carregar` não fecham chamado.
* **So vale com o chamado aberto:** sem o `make cenario`, o `make conferir c=` reprova.
* **A conferencia refaz a conta:** compara o que o seu script gravou em `chamados.*` com a
  referencia (`liga.fluxo`), e checa que a entrada do chamado não foi adulterada.
* **A ultima linha diz o que falta**, em portugues: e ela que a Jornada mostra.
* **O repositório não sabe de tokens.** O relógio, o preço das dicas e os tokens de conhecimento são da Jornada.
* **Sem solução aqui:** o repositório e publico. As solucoes ficam num lugar privado.

## Os três do Júnior

| Chamado | Título | De |
|---|---|---|
| `j1` | O alerta de fraude chega com horas de atraso | Marta, do antifraude |
| `j2` | O painel voltou e pulou os pedidos da manhã | Paulo, da Logística |
| `j3` | O total de pedidos no painel está maior que o real | Diego, da Engenharia de Dados |

## Os três do Pleno

Duas horas cada. O chamado traz só o sintoma, e a causa fica para o aluno achar. A
conferência refaz a conta a partir dos eventos determinísticos e checa que a entrada
do chamado não foi adulterada.

| Chamado | Título | De |
|---|---|---|
| `p1` | Dois relatórios do mesmo dia não batem | Paulo, da Logística |
| `p2` | O relatório por minuto perde pedido e some com os atrasados | Bianca, de Dados & BI |
| `p3` | O histórico do cliente aparece fora de ordem | Diego, da Engenharia de Dados |

## Os três do Sênior

Três horas cada. O chamado conta o sintoma, a causa fica para o aluno, e a correção
pede uma decisão de projeto. A conferência refaz a conta e exige a entrada intacta.

| Chamado | Título | De |
|---|---|---|
| `s1` | O replay dobrou os alertas de fraude | Marta, do antifraude |
| `s2` | O total do dia encolhe toda vez que o job reinicia | Mariana, da Plataforma de Dados |
| `s3` | O mesmo cliente aparece com duas cidades | Diego, da Engenharia de Dados |

## Testar

```bash
make testar-cenarios            # abre, reprova, pede as 3 dicas e desfaz cada chamado
make testar-cenarios s=PASTA    # e roda PASTA/<c>.py como chamados/<c>.py e confere que passa
```

O teste guarda e devolve o estado do aluno, e falha se algo fora do schema chamados mudar.
