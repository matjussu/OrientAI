#!/usr/bin/env bash
# Garde de Claudette 1 (ctrl/garde_mem_300.sh, 18/11), seuil mémoire en argument (précision de Jarvis du 18/11 : 300 Mo
# seulement pour les étapes C à 3 Go de pic, 1 Go ailleurs). Lance la commande dans sa propre session, surveille toutes
# les 2 s la mémoire disponible et l'espace disponible du disque qui porte le journal (les appelants le posent dans leur
# dossier de sortie), et tue le GROUPE de la commande (son PID, jamais un motif) sous l'un des seuils.
# Usage : garde.sh <seuil_disque_Mo> <seuil_memoire_Mo> <journal> -- commande args...
# Sortie : celle de la commande, ou 99 si la garde l'a tuée ou n'a pas pu mesurer le disque (B862 : jusqu'au 28/12, elle
# lisait /mnt/c, et une mesure vide sautait le seuil sans rien dire). Tests : tests/test_garde_disque_scripts.py.
set -u
SEUIL=$1; SEUIL_MEM=$2; JOURNAL=$3; shift 3; [ "$1" = "--" ] && shift
DOSSIER=$(dirname "$JOURNAL")
dispo() {   # Mo disponibles ; rien et code 1 si df ne rend pas un nombre
  local v; v=$(df -BM --output=avail "$DOSSIER" | tail -1 | tr -d ' M')
  case $v in ''|*[!0-9]*) return 1 ;; esac
  echo "$v"
}
mem() { awk "/MemAvailable/ {print int(\$2/1024)}" /proc/meminfo; }
note() { echo "$(date +%H:%M:%S) $*" >> "$JOURNAL"; }
vivant() { local s; s=$(ps -o stat= -p "$1" 2>/dev/null); [ -n "$s" ] && [ "${s#Z}" = "$s" ]; }
MIN_D=$(dispo) || { note "disque non mesurable ($DOSSIER) : commande non lancée : $*"; exit 99; }
note "début, disque $MIN_D Mo ($DOSSIER), mémoire $(mem) Mo, seuils disque $SEUIL Mo mémoire $SEUIL_MEM Mo : $*"
setsid "$@" &
PID=$!
TUE=0; MIN_MEM=$(mem)
couper() { note "$1 : SIGTERM au groupe $PID"; kill -TERM -- "-$PID" 2>/dev/null; sleep 5; vivant "$PID" && kill -KILL -- "-$PID" 2>/dev/null; TUE=1; }
while vivant "$PID"; do
  D=$(dispo) || { couper "disque non mesurable ($DOSSIER)"; break; }
  M=$(mem)
  [ -n "$M" ] && [ "$M" -lt "$MIN_MEM" ] && MIN_MEM=$M
  [ "$D" -lt "$MIN_D" ] && MIN_D=$D
  if [ -n "$M" ] && [ "$M" -lt "$SEUIL_MEM" ]; then couper "mémoire $M Mo < $SEUIL_MEM"; break; fi
  if [ "$D" -lt "$SEUIL" ]; then couper "disque $D Mo < $SEUIL"; break; fi
  sleep 2
done
wait "$PID"; CODE=$?
[ "$TUE" = 1 ] && CODE=99
note "fin, code $CODE, disque $(dispo || echo '?') Mo, minimum vu : mémoire $MIN_MEM Mo, disque $MIN_D Mo"
exit $CODE
