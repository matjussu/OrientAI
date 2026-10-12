#!/bin/bash
# Usage : levier.sh <VAR> <valeur> ; construit dans build_lev_<valeur>, journal lev_<valeur>.log
P=/home/matteo_linux/projets/_orientai-ref/insertion-2026-10-12/phase2
echo "free avant : $(free -m | awk '/^Mem:/{print $7}') Mo WSL, $(powershell.exe -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory" | tr -d '\r') Ko Windows"
rm -rf "$P/build_lev_$2"
env "$1=$2" "$P/construire.sh" /home/matteo_linux/projets/OrientIA-wt-insertion "$P/build_lev_$2" > "$P/lev_$2.log" 2>&1
echo "$2 exit=$?"; grep -E "sabotages=|T-[A-Z0-9-]+|refus|canonique" "$P/lev_$2.log" | cut -c1-300 | head -8
