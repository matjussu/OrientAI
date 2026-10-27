#!/bin/sh
# Reprise du banc vertical v2q (AVENANT-reprise.md, section 3) : les conversations restantes, dans l'ordre du banc, même
# alternance que la boucle d'origine (rang pair : v2p d'abord), même tag, registre et plafond. Les conversations retirées
# pour la panne du 27/10 (retirer_panne.py) sont absentes des sorties : elles sont donc rejouées, à leur rang. Gardes
# avant chaque conversation, sur les 3 dernières jouées : un tour en panne (sans Scaleway, ou servi par Mistral) -> pause ;
# débit médian sous 100 jetons/s (au moins 6 appels) -> pause.
# Usage : sh reprendre_banc.sh <racine archive v2p> <plafond USD> <réserve USD> <date figée>
set -u
TAG=2026-10-27_banc_v2q
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
D=$WT/results/multiversion/$TAG
V2P_RACINE=$1; PLAFOND=$2; RESERVE=$3; DATE=$4
jouer() {
  (cd "$2" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api env \
     ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=$1 \
     ORIENTIA_DATE_FIGEE=$DATE $WT/.venv/bin/python -u -m src.eval.multiversion run --version $1 --banc vertical \
     --tag $TAG --limite $3 --plafond-mistral $PLAFOND --reserve-mistral $RESERVE)
}
# (rang dans le banc, conversation) des conversations que les deux versions n'ont pas finies.
RESTE=$(cd "$WT" && .venv/bin/python -I -c "
import json, pathlib
b = json.loads((pathlib.Path.home() / 'projets/_orientai-ref/verticale-2026-09/battery_verticale.json').read_text())
d = pathlib.Path('$D')
def tours(v):
    out = {}
    for x in (d / f'{v}__vertical.jsonl').read_text().splitlines():
        if x.strip():
            r = json.loads(x); out[r['id']] = out.get(r['id'], 0) + 1
    return out
faites = [tours(v) for v in ('v2p', 'v2q')]
# complète = autant de tours écrits que la conversation en a, pour chaque version
print(' '.join(f'{i}:{it[\"id\"]}' for i, it in enumerate(b['items']) if not all(f.get(it['id']) == len(it['turns']) for f in faites)))")
JOUEES=""                              # conversations jouées par cette reprise, dans l'ordre
for rc in $RESTE; do
  i=${rc%%:*}; c=${rc#*:}
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
  if [ "$libre" -lt 14 ]; then echo "STOP C: a ${libre} Go avant $c"; exit 3; fi
  DERN=$(echo $JOUEES | tr ' ' '\n' | tail -3 | paste -sd, -)
  if [ -n "$DERN" ]; then set -- $(cd "$WT" && .venv/bin/python -I "$D/debit.py" "$D" "$DERN"); else set -- nan 0 0; fi
  if [ "$3" -gt 0 ]; then echo "STOP PANNE : $3 tour(s) sans Scaleway ou servis par Mistral (3 dernieres conversations) avant $c"; exit 5; fi
  if [ "$2" -ge 6 ] && $WT/.venv/bin/python -I -c "import sys; sys.exit(0 if float('$1') < 100 else 1)" 2>/dev/null; then
    echo "STOP DEBIT : mediane $1 jetons/s sur $2 appels (3 dernieres conversations) avant $c"; exit 4; fi
  if [ $((i % 2)) -eq 0 ]; then jouer v2p "$V2P_RACINE" $c; jouer v2q "$WT" $c
  else jouer v2q "$WT" $c; jouer v2p "$V2P_RACINE" $c; fi
  JOUEES="$JOUEES $c"
done
echo "fini"
