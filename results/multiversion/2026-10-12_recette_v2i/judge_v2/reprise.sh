#!/bin/bash
# Reprise du juge coupé le 12/10 à 16:58Z (limite d'usage), ordre 2026-10-12-1748 : lots vertical_038 à vertical_046
# seulement, 2 à la fois. Ne rejoue aucun lot déjà jugé (passe.sh relancé tel quel rejouerait les 37 premiers).
# P6 comme passe.sh : au premier lot en échec, STOP_REPRISE est posé, aucun lot suivant ne démarre, rien n'est relancé
# sans go. Le STOP du 12/10 reste en place comme trace ; cette reprise ne le lit pas.
# Gardes avant tout appel : STOP_REPRISE absent, et aucun verdict déjà présent pour les 49 tâches visées. La garde
# horaire (refus avant le 13/10 08:00 Paris) a été levée sur décision de Matteo 12214, 07h45, relayée par Jarvis.
J=$(cd "$(dirname "$0")" && pwd)
LOTS="038 039 040 041 042 043 044 045 046"

if [ -e "$J/STOP_REPRISE" ]; then echo "REFUS : STOP_REPRISE présent, aucune relance sans go"; exit 1; fi
deja=$(python3 -I -c "
import json,os,sys
J=sys.argv[1]
n=0
for l in sys.argv[2:]:
    for t in json.load(open(f'{J}/lots/vertical_{l}.json'))['taches']:
        n+=os.path.exists(f\"{J}/verdicts/{t['oid']}.json\")
print(n)" "$J" $LOTS)
if [ "$deja" != "0" ]; then echo "REFUS : $deja verdict(s) déjà présent(s) dans les lots visés, ce serait un rejeu"; exit 1; fi

lot() {
  nom=$(basename "$1" .json)
  [ -e "$J/STOP_REPRISE" ] && { echo "$nom SAUTE (STOP_REPRISE)"; return 0; }
  "$J/juge_stdin.sh" "$1" verdicts
  sortie="$J/sorties_juges/juge_stdin_$nom.json"
  manquants=$(python3 -I -c "import json,sys,os;l=json.load(open(sys.argv[1]));print(sum(not os.path.exists(os.path.join(sys.argv[2],t['oid']+'.json')) for t in l['taches']))" "$1" "$J/verdicts")
  if grep -q '"is_error":true' "$sortie" 2>/dev/null || ! grep -q '"type":"result"' "$sortie" 2>/dev/null || [ "$manquants" != "0" ]; then
    echo "$nom ECHEC (verdicts manquants : $manquants) : voir $sortie" ; touch "$J/STOP_REPRISE"
  fi
}
export -f lot; export J
echo "DEBUT $(date -u +%H:%M:%SZ) ; lots $LOTS"
for l in $LOTS; do echo "$J/lots/vertical_$l.json"; done | xargs -P 2 -I{} bash -c 'lot {}'
echo "FIN $(date -u +%H:%M:%SZ) ; STOP_REPRISE=$([ -e "$J/STOP_REPRISE" ] && echo oui || echo non)"
