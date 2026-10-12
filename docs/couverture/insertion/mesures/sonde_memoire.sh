#!/bin/bash
# Relevé mémoire WSL + hôte Windows + libre de C: toutes les 30 s (demandes Jarvis 12/10). Usage : sonde_memoire.sh <fichier>
# Seuil d'arrêt fixé par Jarvis : C: sous 15 Go libres -> s'arrêter, pousser, prévenir. La sonde écrit ALERTE_C dans le journal.
while true; do
  w=$(powershell.exe -NoProfile -Command '"{0} {1}" -f (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory, [math]::Round((Get-PSDrive C).Free/1GB,2)' 2>/dev/null | tr -d '\r')
  l=$(free -m | awk '/^Mem:/{print "wsl_used="$3" wsl_avail="$7}/^Swap:/{print "swap_used="$3}' | tr '\n' ' ')
  c=${w#* }; alerte=""
  awk -v c="${c/,/.}" 'BEGIN{exit !(c+0 < 15)}' && alerte="ALERTE_C"
  echo "$(date -Is) win_free_ko=${w%% *} c_libre_go=$c $l $alerte" >> "$1"
  sleep 30
done
