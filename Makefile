# ==========================================================================
# Liga Sudoers - Streaming (Real-Time Data Engineering) - atalhos
#
#   make ajuda      lista tudo
#
# Todo make corresponde a comandos docker (veja docs/comandos.md).
#
# Dois atalhos acompanham a trilha inteira:
#   make status          onde eu parei?  (os servicos e o resumo de cada etapa)
#   make conferir e=N    fiz certo?      (uma etapa, item por item)
# ==========================================================================
.DEFAULT_GOAL := ajuda
SHELL := /bin/bash
DC    := docker compose
LAB   := $(DC) exec -T lab
PY    := $(DC) exec -T lab python

# as pecas comuns da familia (imagens + momento): instalar, atualizar,
# restaurar-momento, conferir-momento, liga-momento-instalado.
# Esta disciplina NAO guarda o momento no banco: ele chega imutavel pela
# imagem liga-dados num volume (/momento) e o gerador de eventos so o le.
# Por isso o "banco" do liga.mk aponta para o servico liga-dados e o momento
# e lido/conferido por liga.momento (dentro do lab).
LIGA_SERVICO_BANCO := liga-dados
LIGA_VOLUME_BANCO  := momento
LIGA_CMD_MOMENTO   := $(DC) exec -T lab python -m liga.momento qual
LIGA_CMD_CONFERIR  := $(DC) exec -T lab python -m liga.momento conferir
include liga.mk

export UID := $(shell id -u)
export GID := $(shell id -g)

$(shell [ -f .env ] || cp .env.example .env 2>/dev/null)
-include .env
export PORTA_KAFKA PORTA_POSTGRES PORTA_CONNECT

.PHONY: ajuda verificar instalar subir carregar status derruba limpar logs consertar diagnostico cdc \
        shell psql topicos conferir progresso gabarito rodar \
        cenario dica cenarios testar-trilha testar-cenarios testar-logica testar-docs \
        testar-sem-solucao testar-com-solucao

ajuda:  ## mostra esta ajuda
	@echo ""
	@echo "  Liga Sudoers - Streaming (Real-Time Data Engineering)"
	@echo "  ---------------------------------------------------------------"
	@grep -hE '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[1m%-16s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  Etapas do make conferir e=N: 1 fila e log, 2 ordem e particao, 3 CDC,"
	@echo "  4 janelas, 5 dados atrasados, 6 entrega e lag, 7 replay, 8 alerta de fraude"
	@echo "  Chamados do dia a dia (depois da trilha): make cenarios"
	@echo ""

# ---------------------------------------------------------------- ambiente
verificar:   ## confere Docker, portas e memoria ANTES de subir
	@bash scripts/verificar.sh

subir: .liga.lock liga-aviso ## sobe o Kafka, o Postgres e o lab, e prepara os dados
	$(DC) up -d
	@echo "aguardando os containers ficarem prontos..."
	@bash scripts/esperar.sh
	@$(LAB) bash carga/carregar.sh
	@echo ""
	@echo "  Tudo no ar. Comece em trilha/01_fila_e_log/README.md"
	@echo "  Voltando?  make status mostra onde voce parou"
	@echo ""

cdc:         ## sobe tambem o Kafka Connect + Debezium (so a etapa 3 precisa)
	$(DC) --profile cdc up -d
	@bash scripts/esperar.sh cdc
	@echo "  Kafka Connect no ar: http://localhost:$${PORTA_CONNECT:-9622}/connectors"

carregar:    ## (re)gera os dados deterministicos (dados/eventos.jsonl)
	@bash scripts/esperar.sh
	@$(LAB) bash carga/carregar.sh

status:      ## onde eu parei? os servicos e o que ja foi feito em cada etapa
	@bash scripts/status.sh

derruba:     ## para os containers (MANTEM os dados e o seu trabalho)
	$(DC) --profile cdc down

limpar:      ## para tudo e APAGA os volumes do Kafka e do Postgres
	@SIM=$(SIM) bash scripts/limpar.sh

logs:        ## segue os logs de um servico (make logs s=kafka)
	$(DC) logs -f $(s)

consertar:   ## recria os containers (NAO apaga os dados)
	$(DC) up -d --force-recreate
	@bash scripts/esperar.sh

diagnostico: ## junta tudo que o instrutor precisa para te ajudar
	@bash scripts/diagnostico.sh

# --------------------------------------------------------------- trabalho
shell:       ## abre um shell no container lab (onde o seu codigo roda)
	@$(DC) exec lab bash

psql:        ## abre o psql no banco da loja (saia com \q)
	@docker exec -it streaming_postgres psql -U sudoers -d loja

topicos:     ## lista os topicos do Kafka
	@docker exec streaming_kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --list

rodar:       ## roda um arquivo .py no container lab (make rodar f=resposta/01_produtor.py)
	@test -n "$(f)" || (echo "uso: make rodar f=resposta/01_produtor.py" && exit 1)
	@bash scripts/esperar.sh
	@$(PY) $(f)

# ---------------------------------------------------------------- provas
conferir:    ## fiz certo? uma etapa (e=4) ou um chamado (c=j1)
	@bash scripts/esperar.sh
	@if [ -n "$(c)" ]; then $(PY) -m liga.cenarios conferir "$(c)"; else $(PY) -m liga.conferir $(e); fi

progresso:   ## o seu placar: o que ja esta pronto na trilha
	@bash scripts/esperar.sh
	@$(PY) -m liga.progresso

gabarito:    ## roda por voce o job de referencia de uma etapa (make gabarito e=4)
	@test -n "$(e)" || (echo "uso: make gabarito e=<numero da etapa>" && exit 1)
	@bash scripts/esperar.sh
	@$(PY) -m liga.gabarito $(e)

# ---------------------------------------------------------- chamados do dia a dia
cenario:     ## abre um chamado do dia a dia (make cenario c=j1); c=0 desfaz os abertos
	@test -n "$(c)" || (echo "uso: make cenario c=j1   (c=0 desfaz os abertos; a lista: make cenarios)" && exit 1)
	@bash scripts/esperar.sh
	@$(PY) -m liga.cenarios abrir "$(c)"

dica:        ## a proxima dica de um chamado (make dica c=j1)
	@test -n "$(c)" || (echo "uso: make dica c=j1" && exit 1)
	@$(PY) -m liga.cenarios dica "$(c)"

cenarios:    ## os chamados do dia a dia: abertos, resolvidos e as dicas vistas
	@$(PY) -m liga.cenarios listar

# -------------------------------------------------------------- manutencao
testar-logica: ## (manutencao) prova o gerador e a logica de referencia, SEM Docker
	@python3 tests/testar_logica.py

testar-docs: ## (manutencao) sentinela da familia + links e comandos make da documentacao
	@python3 checar_familia.py
	@python3 tests/conferir_docs.py
	@$(MAKE) --no-print-directory conferir-videos

testar-trilha: ## (manutencao) roda os jobs de referencia (solucoes/), em ordem, e confere
	@bash scripts/esperar.sh
	@$(PY) tests/testar_trilha.py $(args)

testar-cenarios: ## (manutencao) abre, reprova e desfaz cada chamado; s=PASTA testa tambem as solucoes
	@bash scripts/esperar.sh
	@rm -rf saida/solucoes; if [ -n "$(s)" ]; then mkdir -p saida && cp -r "$(s)" saida/solucoes; fi
	@$(PY) tests/testar_cenarios.py $(if $(s),--solucoes saida/solucoes); r=$$?; rm -rf saida/solucoes; exit $$r

# -------------------------------------------------------- provas (publico/privado)
testar-sem-solucao: subir ## (prova publica) etapas e chamados reprovam sem nada feito + docs
	@bash scripts/esperar.sh
	@$(PY) tests/testar_trilha.py --so-reprova
	@$(PY) tests/testar_cenarios.py
	@$(MAKE) --no-print-directory testar-docs

testar-com-solucao: subir ## (prova privada) aplica as solucoes: aprovam, e as erradas reprovam (SOLUCOES=<pasta>)
	@test -n "$(SOLUCOES)" || (echo "uso: make testar-com-solucao SOLUCOES=<pasta das solucoes>" && exit 1)
	@test -d "$(SOLUCOES)" || { echo "  A pasta das solucoes nao existe: $(SOLUCOES)"; exit 1; }
	@$(DC) --profile cdc up -d
	@bash scripts/esperar.sh cdc
	@rm -rf solucoes; cp -r "$(SOLUCOES)" solucoes
	@$(PY) tests/testar_trilha.py; r=$$?; [ $$r = 0 ] || { rm -rf solucoes; exit $$r; }
	@$(PY) tests/testar_cenarios.py --solucoes solucoes/cenarios; r=$$?; rm -rf solucoes; exit $$r
