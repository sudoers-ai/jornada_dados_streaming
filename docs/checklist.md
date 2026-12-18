# Checklist do aluno

> ⬅️ [README principal](../README.md)

Marque cada item **so depois de ver a evidencia**. `make status` mostra onde voce
parou; `make conferir e=N` confere a etapa N.

### 0) Ambiente

* [ ] **Windows:** segui [Preparando o Windows](./windows.md) e estou no terminal do Ubuntu (WSL)
* [ ] `make verificar` terminou com **Tudo certo**
* [ ] `make subir` terminou com **Tudo no ar**
* [ ] `make status` mostra **3 de 3 prontos**

### 1) A fila e o log

* [ ] Criei `resposta/01_fila.py` (produtor + dois grupos de consumo)
* [ ] `make conferir e=1`: **Etapa 1 conferida**

### 2) Ordem e particao

* [ ] `make conferir e=2`: **Etapa 2 conferida**

### 3) CDC

* [ ] `make cdc` subiu o Connect
* [ ] `make conferir e=3`: **Etapa 3 conferida**

### 4) Janelas

* [ ] `make conferir e=4`: **Etapa 4 conferida**

### 5) Dados atrasados

* [ ] `make conferir e=5`: **Etapa 5 conferida**

### 6) Entrega e lag (extra)

* [ ] `make conferir e=6`: **Etapa 6 conferida**

### 7) Replay (extra)

* [ ] `make conferir e=7`: **Etapa 7 conferida**

### 8) O alerta de fraude

* [ ] `make conferir e=8`: **Etapa 8 conferida**
* [ ] `make status` mostra as etapas que contam concluidas

### 9) Chamados do dia a dia

* [ ] `make cenarios` lista os chamados do Junior
* [ ] `make conferir c=j1`, `c=j2` e `c=j3`: resolvidos

### Ao fim de cada aula

* [ ] `make derruba` (para os containers e **mantem** o seu progresso)
