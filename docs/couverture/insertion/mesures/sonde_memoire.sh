#!/bin/bash
# Relevé mémoire WSL + hôte Windows toutes les 30 s (demande Jarvis 12/10). Usage : sonde_memoire.sh <fichier>
while true; do
  w=$(powershell.exe -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory" 2>/dev/null | tr -d '\r')
  l=$(free -m | awk '/^Mem:/{print "wsl_used="$3" wsl_avail="$7}/^Swap:/{print "swap_used="$3}' | tr '\n' ' ')
  echo "$(date -Is) win_free_ko=$w $l" >> "$1"
  sleep 30
done
