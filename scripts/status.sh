#!/usr/bin/env bash
# ==========================================================================
# make status - "onde eu parei?"  Mostra os servicos e o placar da trilha.
# Nao mexe no seu trabalho.
# ==========================================================================
set -uo pipefail
cd "$(dirname "$0")/.."
V="\033[92m"; A="\033[93m"; R="\033[91m"; C="\033[90m"; N="\033[1m"; F="\033[0m"

if ! docker info >/dev/null 2>&1; then
  echo; echo -e "  ${R}XX${F} O Docker nao esta respondendo. Ele esta aberto? (make verificar)"; echo; exit 1
fi

saude() {
  docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "${1}" 2>/dev/null || echo ausente
}

echo
prontos=0; linha=""
for s in streaming_kafka streaming_postgres streaming_lab; do
  case "$(saude "$s")" in
    healthy)  prontos=$((prontos + 1)); bola="${V}*${F}" ;;
    starting) bola="${A}*${F}" ;;
    ausente)  bola="${C}o${F}" ;;
    *)        bola="${R}*${F}" ;;
  esac
  linha="$linha${linha:+   }$bola ${s#streaming_}"
done
echo -e "  ${N}servicos${F}  $prontos de 3 prontos"
echo -e "   $linha"
if [ "$prontos" -lt 3 ]; then
  echo -e "   ${C}* verde: pronto   * amarelo: iniciando   * vermelho: parado   o: nao criado${F}"
  echo -e "   ${C}Parado ou nao criado? Rode make subir. O motivo: make logs s=NOME${F}"
  echo; exit 0
fi
echo
docker compose exec -T lab python -m liga.progresso 2>/dev/null || {
  echo -e "  ${A}O lab ainda esta iniciando. Espere e rode de novo.${F}"; echo; }
