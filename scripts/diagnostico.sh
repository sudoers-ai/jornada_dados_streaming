#!/usr/bin/env bash
# ==========================================================================
# Junta, num relatorio so, tudo que o instrutor precisa. Copie e mande.
# ==========================================================================
set -uo pipefail
linha() { echo; echo "==================== $1 ===================="; }
linha "sistema"
uname -a; docker --version 2>&1; docker compose version 2>&1; make --version 2>&1 | head -1
echo "memoria do Docker: $(( $(docker info --format '{{.MemTotal}}' 2>/dev/null || echo 0) / 1024 / 1024 )) MB"
echo "pasta: $(pwd)"
linha "arquivo .env"
[ -f .env ] && cat .env || echo "(sem .env - usando os padroes)"
linha "containers"
docker ps -a --filter "name=streaming_" --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
linha "topicos do Kafka"
docker exec streaming_kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --list 2>&1 | head -30
linha "schemas e tabelas do banco (stream)"
docker exec streaming_postgres psql -U sudoers -d loja -c '\dn' -c '\dt stream.*' 2>&1 | head -40
linha "placar (make status)"
bash scripts/status.sh 2>&1 | sed 's/\x1b\[[0-9;]*m//g'
for c in streaming_kafka streaming_postgres streaming_lab streaming_connect; do
  linha "ultimas linhas do log: $c"
  docker logs --tail 15 "$c" 2>&1
done
