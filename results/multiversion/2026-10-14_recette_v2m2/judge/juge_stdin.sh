#!/bin/bash
# usage : juge_stdin.sh <lot.json> <dossier_sortie>   (copie du lanceur du banc v2l, 2026-10-13_recette_v2l/judge, chemins
# de ce tag ; protocole v0.1 : lot passé en entier sur stdin). Binaire nvm en chemin absolu, mise à jour automatique coupée.
J=/home/matteo_linux/projets/OrientIA-wt-v2m/results/multiversion/2026-10-14_recette_v2m2/judge
S=/home/matteo_linux/projets/OrientIA-wt-v2m/results/multiversion/2026-10-14_recette_v2m2/judge/sorties_juges
mkdir -p $S $J/$2
cd $J
# Garde facturation : une clé API dans l'environnement ferait passer le juge sur l'API payante sans
# signal (le .env d'OrientIA en contient une). Ce lanceur ne source aucun .env ; il refuse si une clé est là.
NCLE=$(env | grep -c "^ANTHROPIC_API_KEY=")
if [ "$NCLE" != "0" ]; then echo "$(basename $1 .json) REFUS : ANTHROPIC_API_KEY present ($NCLE)"; exit 1; fi
AG=$(python3 -c "
import json
t=open('/home/matteo_linux/projets/.claude/agents/juge-aveugle.md').read()
print(json.dumps({'juge':{'description':'juge aveugle','prompt':t.split('---',2)[2].strip(),'tools':['Read','Write'],'model':'claude-sonnet-5-5'}}))")
nom=$(basename $1 .json)
timeout 2400 env DISABLE_AUTOUPDATER=1 /home/matteo_linux/.nvm/versions/node/v22.22.1/bin/claude -p "Le lot est entièrement contenu dans ce message, après cette ligne : ne lis aucun fichier, lis le lot ci-dessous en entier (rubrique puis chaque tâche avec toutes ses fiches).
Dossier de sortie : $J/$2/" --agents "$AG" --agent juge --model claude-sonnet-5-5 --effort medium --setting-sources project --strict-mcp-config --disable-slash-commands --no-session-persistence --permission-mode acceptEdits --allowedTools Read Write --output-format json < $J/lots/$nom.txt > $S/juge_stdin_$nom.json 2>&1
echo "$nom exit $? cle_api=$NCLE $(date +%H:%M:%S)"
