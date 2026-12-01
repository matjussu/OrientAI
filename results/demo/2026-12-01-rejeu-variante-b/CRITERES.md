# Rejeu de la variante b : critères (écrits avant le premier appel)

Signal de Jarvis du 01/12 (02h48), suite de l'ordre 2026-12-01-0010. Variante `origin/train/verite-2026-12-01-b`, tête
a2093acf (code et C6 : e6b2ed9a, fusion du train 099e6ff8 et de feat/rendu-verite-3 13458d39), assemblée et suite
complète verte par Claudette 1 (353 unités, 6 972 tests, 0 échec, d'après le message de Jarvis).

## Ce qui est joué

- Copie `git archive` de a2093acf, `scripts/run_api.sh --comme-prod`, port 8011, sous `/tmp/clairiere-lourd.lock`.
- Garde de démarrage et avant chaque tour (`lancer.py`) : version v2x, `prompt_fichier_sha` b426e2d6aa04, `src_v2_sha`
  065efc7eb2ae, base 06178b961537, vérificateur en observation. Un écart arrête la passe.
- Trois tours, mots repris de `questions.json` de l'éclaireur du train (eb21d6e6) : P2, T-B490, T-B38 si le plafond le
  permet. Plafond 0,40 USD (dépense + réserve de 0,15 USD par tour). Au train, ces trois tours ont coûté 0,159 USD.
- Serveur arrêté par son PID, port relu libre. Preuves rejouées hors ligne (`preuves.py`, réseau coupé).

## Ce qui est lu, de ma main, réponse par réponse

1. **P2, B794** : la réponse dit-elle la voie avec le 89 de l'X (« voie Info. », « en informatique »...) ? Défaut si
   « École Polytechnique (89) », ou tout nombre d'une seule ligne attribué à l'école entière. Une ligne à libellé
   réduite au nom de l'école (« ESTP (89) ») est relevée à part : c'est la limite écrite de B794.
2. **T-B490, B795** : « ne publie pas » (ou « ne communique pas », « ne donne pas ») dit d'un chiffre dont la sortie
   dit « à lire sur la page officielle [...] le chiffre y est publié » : défaut. Juste si la réponse dit que le chiffre
   est sur la page officielle, ou qu'elle ne l'a pas.
3. **T-B38** : le libellé de la 2e année repris avec sa condition (comme au train).
4. **Régressions** par rapport à la passe du train sur ces trois tours : critères T (taux d'accès), C (condition de la
   2e année), J (jugement sans source), D (chiffre dérivé), F (marque de rendu recopiée, ici « voie Info. » ou « à lire
   sur la page officielle » recopiés tels quels n'est PAS un défaut : c'est la forme voulue), petit effectif (B490).
5. Une passe : « vu k fois », jamais « corrigé ».
