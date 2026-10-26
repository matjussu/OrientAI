#!/bin/sh
# Rejeu d'E12 (Dauphine, K7), recette v2p : décision de Matteo 13573 (réponse à la question 13570 de Jarvis), avenant
# AVENANT-E12.md du tag du banc, écrit avant tout appel. 3 passes de la v2p sur E12, même environnement que le banc
# (Mistral, date figée 2026-10-13), par jouer_e12.py (lanceur éco du banc, réserve 0,10) ; plafond 0,30 USD au total.
# Sorties : reponses_rejeu_e12_v2p_passe<1..3>.json dans ce dossier. À lancer après le rejeu de D8.
set -u
WT=/home/matteo_linux/projets/OrientIA-wt-eco
PY=/home/matteo_linux/projets/OrientIA/.venv/bin/python
cd $WT
railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api env ORIENTIA_CERVEAU=mistral \
  ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2p ORIENTIA_DATE_FIGEE=2026-10-13 \
  $PY results/multiversion/2026-10-26_rejeu_v2p_e12/jouer_e12.py --version v2p --plan recette_eco --questions E12 \
  --prefixe rejeu_e12 --passes 1 2 3 --plafond 0.30
echo "exit=$?"
