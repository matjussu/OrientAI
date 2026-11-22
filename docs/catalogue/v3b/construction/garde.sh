#!/usr/bin/env bash
# Garde de Claudette 1 (ctrl/garde_mem_300.sh, 18/11), seuil mémoire en argument (précision de Jarvis du 18/11 : 300 Mo
# seulement pour les étapes C à 3 Go de pic, 1 Go ailleurs). Lance la commande dans sa propre session, surveille toutes
# les 2 s la mémoire disponible et l'espace disponible de C:, et tue le GROUPE de la commande (son PID, jamais un motif)
# sous l'un des seuils. Usage : garde.sh <seuil_disque_Mo> <seuil_memoire_Mo> <journal> -- commande args...
# Sortie : celle de la commande, ou 99 si la garde l'a tuée.
set -u
SEUIL=$1; SEUIL_MEM=$2; JOURNAL=$3; shift 3; [ "$1" = "--" ] && shift
dispo() { df -BM --output=avail /mnt/c | tail -1 | tr -dc 0-9; }
mem() { awk "/MemAvailable/ {print int(\$2/1024)}" /proc/meminfo; }
note() { echo "$(date +%H:%M:%S) $*" >> "$JOURNAL"; }
vivant() { local s; s=$(ps -o stat= -p "$1" 2>/dev/null); [ -n "$s" ] && [ "${s#Z}" = "$s" ]; }
note "début, C: $(dispo) Mo, mémoire $(mem) Mo, seuils disque $SEUIL Mo mémoire $SEUIL_MEM Mo : $*"
setsid "$@" &
PID=$!
TUE=0; MIN_MEM=$(mem); MIN_D=$(dispo)
while vivant "$PID"; do
  D=$(dispo); M=$(mem)
  [ -n "$M" ] && [ "$M" -lt "$MIN_MEM" ] && MIN_MEM=$M
  [ -n "$D" ] && [ "$D" -lt "$MIN_D" ] && MIN_D=$D
  if [ -n "$M" ] && [ "$M" -lt "$SEUIL_MEM" ]; then note "mémoire $M Mo < $SEUIL_MEM : SIGTERM au groupe $PID"; kill -TERM -- "-$PID" 2>/dev/null; sleep 5; vivant "$PID" && kill -KILL -- "-$PID" 2>/dev/null; TUE=1; break; fi
  if [ -n "$D" ] && [ "$D" -lt "$SEUIL" ]; then note "C: $D Mo < $SEUIL : SIGTERM au groupe $PID"; kill -TERM -- "-$PID" 2>/dev/null; sleep 5; vivant "$PID" && kill -KILL -- "-$PID" 2>/dev/null; TUE=1; break; fi
  sleep 2
done
wait "$PID"; CODE=$?
[ "$TUE" = 1 ] && CODE=99
note "fin, code $CODE, C: $(dispo) Mo, minimum vu : mémoire $MIN_MEM Mo, C: $MIN_D Mo"
exit $CODE
