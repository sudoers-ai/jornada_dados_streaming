#!/usr/bin/env bash
# ==========================================================================
# Prepara os DADOS da disciplina (roda dentro do container lab, via make carregar).
#
#   - gera o fluxo canonico de eventos em dados/eventos.jsonl (deterministico);
#   - confere que o banco da loja respondeu.
#
# Nao cria topicos nem produz nada: isso e trabalho seu, na etapa 1. Aqui so
# fica pronto o arquivo de eventos que o seu produtor vai ler.
# ==========================================================================
set -euo pipefail
cd "$(dirname "$0")/.."
V="\033[92m"; C="\033[90m"; F="\033[0m"

python carga/gerar_eventos.py

if psql -v ON_ERROR_STOP=1 -h "${PGHOST:-postgres}" -U "${PGUSER:-sudoers}" -d "${PGDATABASE:-loja}" \
     -tAc "SELECT 1" >/dev/null 2>&1; then
  echo -e "${V}OK${F} banco da loja no ar (schemas loja, stream, chamados)."
else
  echo -e "${C}aviso:${F} o Postgres ainda nao respondeu. Rode make status."
fi
echo -e "${V}OK${F} dados prontos. Comece em trilha/01_fila_e_log/README.md"
