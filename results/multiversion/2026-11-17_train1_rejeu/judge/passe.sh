#!/bin/bash
# Une passe du juge (rejeu ciblé du train 1, 17/11 : même juge que le 16/11, Opus 5.5 effort low), 2 lots à la fois. P6 : au premier lot en échec (exit non nul, sortie en
# erreur, ou aucun verdict écrit), STOP est posé et aucun lot suivant ne démarre ; rien n'est relancé sans go.
J=$(cd "$(dirname "$0")" && pwd)
lot() {
  nom=$(basename "$1" .json)
  [ -e "$J/STOP" ] && { echo "$nom SAUTE (STOP)"; return 0; }
  # Garde C: : sous 10 Go libres (seuil de la garde du disque), STOP avant le lot.
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
  if [ "$libre" -lt 10 ]; then echo "$nom STOP C: a ${libre} Go" ; touch "$J/STOP"; return 0; fi
  deja=$(python3 -I -c "import json,sys,os;l=json.load(open(sys.argv[1]));print(sum(os.path.exists(os.path.join(sys.argv[2],t['oid']+'.json')) for t in l['taches']))" "$1" "$J/verdicts")
  [ "$deja" != "0" ] && { echo "$nom SAUTE ($deja verdicts deja la, pas de rejugement)"; return 0; }
  "$J/juge_stdin.sh" "$1" verdicts
  sortie="$J/sorties_juges/juge_stdin_$nom.json"
  manquants=$(python3 -I -c "import json,sys,os;l=json.load(open(sys.argv[1]));print(sum(not os.path.exists(os.path.join(sys.argv[2],t['oid']+'.json')) for t in l['taches']))" "$1" "$J/verdicts")
  if grep -q '"is_error":true' "$sortie" 2>/dev/null || ! grep -q '"type":"result"' "$sortie" 2>/dev/null || [ "$manquants" != "0" ]; then
    echo "$nom ECHEC (verdicts manquants : $manquants) : voir $sortie" ; touch "$J/STOP"
  fi
}
export -f lot; export J
ls "$J"/lots/*.json | xargs -P 2 -I{} bash -c 'lot {}'
echo "FIN $(date -u +%H:%M:%SZ) ; STOP=$([ -e "$J/STOP" ] && echo oui || echo non)"
