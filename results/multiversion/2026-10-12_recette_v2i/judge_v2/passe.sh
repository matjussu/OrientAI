#!/bin/bash
# Une passe du juge (REGLE.md, section 2), 4 lots à la fois. P6 : au premier lot en échec (exit non nul, sortie en
# erreur, ou aucun verdict écrit), STOP est posé et aucun lot suivant ne démarre ; rien n'est relancé sans go.
J=$(cd "$(dirname "$0")" && pwd)
lot() {
  nom=$(basename "$1" .json)
  [ -e "$J/STOP" ] && { echo "$nom SAUTE (STOP)"; return 0; }
  "$J/juge_stdin.sh" "$1" verdicts
  sortie="$J/sorties_juges/juge_stdin_$nom.json"
  manquants=$(python3 -I -c "import json,sys,os;l=json.load(open(sys.argv[1]));print(sum(not os.path.exists(os.path.join(sys.argv[2],t['oid']+'.json')) for t in l['taches']))" "$1" "$J/verdicts")
  if grep -q '"is_error":true' "$sortie" 2>/dev/null || ! grep -q '"type":"result"' "$sortie" 2>/dev/null || [ "$manquants" != "0" ]; then
    echo "$nom ECHEC (verdicts manquants : $manquants) : voir $sortie" ; touch "$J/STOP"
  fi
}
export -f lot; export J
ls "$J"/lots/vertical_*.json | xargs -P 4 -I{} bash -c 'lot {}'
echo "FIN $(date -u +%H:%M:%SZ) ; STOP=$([ -e "$J/STOP" ] && echo oui || echo non)"
