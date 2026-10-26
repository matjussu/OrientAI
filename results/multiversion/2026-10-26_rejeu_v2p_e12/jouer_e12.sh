#!/bin/sh
# Rejeu d'E12 (Dauphine, K7), recette v2p : PRÉPARÉ, NON JOUÉ. À lancer seulement sur la réponse de Matteo à la question
# de Jarvis du 26/10 (19:14Z : la règle 13542 « on rejoue les questions particulières » s'applique-t-elle à K7 ?).
# 3 passes de la v2p sur E12, même environnement que le banc (Mistral, date figée 2026-10-13), lanceur éco du banc
# (`../2026-10-26_recette_v2p/jouer_eco.py`, réserve 0,42), plafond 0,30 USD par passe (E12 au banc : 0,026823 facturé).
# Sorties : reponses_rejeu_e12_p<passe>_v2p.json dans le dossier du tag du banc (ICI du lanceur).
set -u
WT=/home/matteo_linux/projets/OrientIA-wt-eco
PY=/home/matteo_linux/projets/OrientIA/.venv/bin/python
cd $WT
for passe in 1 2 3; do
  railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api env ORIENTIA_CERVEAU=mistral \
    ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2p ORIENTIA_DATE_FIGEE=2026-10-13 \
    $PY results/multiversion/2026-10-26_recette_v2p/jouer_eco.py --version v2p --plan recette_eco --questions E12 \
    --prefixe rejeu_e12_p$passe --passes 1 --plafond 0.30
done
echo "fini"
