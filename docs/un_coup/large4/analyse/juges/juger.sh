#!/bin/bash
# usage : juger.sh <lot sans extension>   Passe un lot sur stdin à son juge, isolé : hors du dépôt, sans outil, sans réglage, sans session. Refuse une clé API.
# Sortie : juges/sorties/<lot>.json. Rien d'autre n'est écrit. Aucun .env sourcé.
set -u
ICI=/home/matteo_linux/projets/OrientIA-wt-analyse-l4/docs/un_coup/large4/analyse/juges
CWD=/tmp/claude-1000/-home-matteo-linux-projets/a6d54161-c485-4691-b42d-fd6e1a9244d4/scratchpad/juge_cwd
mkdir -p "$CWD" "$ICI/sorties"
if env | grep -q "^ANTHROPIC_API_KEY="; then echo "$1 REFUS : ANTHROPIC_API_KEY presente"; exit 1; fi
case "$1" in j1_*) M=claude-opus-5-5 ;; j2_*) M=claude-sonnet-5-5 ;; *) echo "juge inconnu $1"; exit 1 ;; esac
SP="Tu es un juge d'évaluation. Tu n'as aucun outil et aucun contexte en dehors du message. Tu appliques la rubrique qu'il contient et tu rends uniquement le tableau JSON demandé."
cd "$CWD" || exit 1
timeout 1500 env DISABLE_AUTOUPDATER=1 /home/matteo_linux/.nvm/versions/node/v22.22.1/bin/claude -p "Le lot est dans l'entrée standard : la rubrique, puis les tâches. Lis tout, puis rends le tableau JSON, une entrée par tâche, dans l'ordre." \
  --model "$M" --effort high --system-prompt "$SP" --tools "" --setting-sources project --strict-mcp-config --disable-slash-commands --no-session-persistence --output-format json \
  < "$ICI/lots/$1.txt" > "$ICI/sorties/$1.json.tmp" 2>&1
rc=$?
mv "$ICI/sorties/$1.json.tmp" "$ICI/sorties/$1.json"
echo "$1 $M exit $rc $(date +%H:%M:%S)"
