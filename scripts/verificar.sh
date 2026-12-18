#!/usr/bin/env bash
# ==========================================================================
# Confere o terreno ANTES de subir: Docker, Compose v2, portas e memoria.
# ==========================================================================
set -uo pipefail
V="\033[92m"; A="\033[93m"; R="\033[91m"; N="\033[1m"; F="\033[0m"
[ -f .env ] && set -a && . ./.env && set +a
PK="${PORTA_KAFKA:-9620}"; PP="${PORTA_POSTGRES:-9621}"; PC="${PORTA_CONNECT:-9622}"
erros=0
ok()   { echo -e "  ${V}OK${F} $1"; }
avi()  { echo -e "  ${A}..${F} $1"; }
err()  { echo -e "  ${R}XX${F} $1"; erros=$((erros + 1)); }

echo; echo -e "${N}Conferindo o ambiente${F}"; echo
if ! command -v docker >/dev/null 2>&1; then err "Docker nao encontrado. Instale: https://docs.docker.com/get-docker/"; echo; exit 1; fi
if ! docker info >/dev/null 2>&1; then err "O Docker esta instalado, mas nao responde. Ele esta aberto?"; echo; exit 1; fi
ok "Docker respondendo ($(docker --version | awk '{print $3}' | tr -d ','))"
if docker compose version >/dev/null 2>&1; then ok "Docker Compose v2 ($(docker compose version --short 2>/dev/null))"
else err "Falta o Docker Compose v2. O comando e 'docker compose' (com espaco)."; fi

porta_ocupada() {
  local p="$1"
  if command -v ss >/dev/null 2>&1; then ss -ltn 2>/dev/null | awk '{print $4}' | grep -qE "[:.]${p}\$"
  elif command -v lsof >/dev/null 2>&1; then lsof -iTCP:"$p" -sTCP:LISTEN >/dev/null 2>&1
  else (exec 3<>"/dev/tcp/127.0.0.1/$p") >/dev/null 2>&1; fi
}
conf_porta() {
  local nome="$1" porta="$2" cont="$3" var="$4"
  if docker ps --format '{{.Names}}' 2>/dev/null | grep -qx "$cont"; then ok "porta $porta ($nome) em uso pelo proprio $cont - ja esta no ar"
  elif porta_ocupada "$porta"; then err "porta $porta ($nome) ocupada por outro programa. Abra o .env e troque $var."
  else ok "porta $porta livre ($nome)"; fi
}
conf_porta "Kafka"      "$PK" streaming_kafka    PORTA_KAFKA
conf_porta "PostgreSQL" "$PP" streaming_postgres PORTA_POSTGRES
conf_porta "Connect"    "$PC" streaming_connect  PORTA_CONNECT

mem_kb=$(docker info --format '{{.MemTotal}}' 2>/dev/null || echo 0)
mem_gb=$(( mem_kb / 1024 / 1024 / 1024 ))
if [ "$mem_gb" -ge 6 ]; then ok "memoria para o Docker: ${mem_gb} GB"
elif [ "$mem_gb" -ge 4 ]; then avi "memoria para o Docker: ${mem_gb} GB. Funciona; feche outros programas pesados (o Kafka pesa)."
else avi "memoria para o Docker abaixo de 4 GB. O Kafka pode nao subir. Aumente em Docker Desktop > Settings > Resources."; fi

echo
if [ "$erros" -gt 0 ]; then echo -e "${R}${erros} problema(s) acima.${F} Corrija e rode ${N}make verificar${F} de novo."; echo; exit 1; fi
echo -e "${V}Tudo certo.${F} Proximo passo: ${N}make subir${F}"; echo
