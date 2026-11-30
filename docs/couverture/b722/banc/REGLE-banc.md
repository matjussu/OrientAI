# Règle du banc éclaireur de B722 (ordre 2026-11-29-1625)

Cette règle est écrite et commitée le 30/11, AVANT tout tour. Au lancement, `jouer_banc.sh` la recopie dans
`results/multiversion/<tag>/REGLE.md` de chaque tag, et il refuse de partir sans elle. Banc accordé par Jarvis
(order-unblock du 29/11, point 5) : V3B-Q08, V3B-Q04 et Q18, une fois chacune, plafond 0,50 USD, arrêt si dépassé, après
le code et la suite complète verte.

## 1. Bancs, périmètre et devis

- V3B-Q04 et V3B-Q08 viennent du banc `v3b_couche1` (`docs/catalogue/v3b/banc/banc_couche1.json`, sha 7045f4463223).
  Q18 vient du banc `superieur_avant` (`docs/couverture/carte_v0/banc_reel/banc_superieur_avant.json`, sha
  2367a55410da). Les textes et les attendus ne changent pas.
- Il y a deux tags :
  - `2026-11-30_b722_v3b` (Q04, Q08) ;
  - `2026-11-30_b722_q18`, qui compte dans le registre du premier (`--budget-tag`). Le plafond porte donc sur les trois
    conversations.
- **Devis : environ 0,15 USD facturés.** C'est la somme des derniers coûts facturés de ces questions, sur le même
  modèle : V3B-Q04 0,103 et V3B-Q08 0,036 (`2026-11-19_v3b_apres`), Q18 0,015 (`2026-11-17_train1`). Les estimations du
  lanceur, plus hautes, font 0,144, 0,048 et 0,052, soit 0,24 USD.
- La ligne d'en-tête ajoute environ 300 caractères par appel tronqué. Je n'ai pas mesuré le surcoût ; je le suppose
  sous 0,001 USD par appel.
- **Plafond 0,50 USD** cumulé (`--plafond-mistral 0.50`). La réserve par conversation est de 0,20 : V3B-Q04, la plus
  chère, est estimée à 0,144. Le lanceur s'arrête de lui-même si le plafond serait dépassé.

## 2. Version jouée : celle qui partirait en prod

- `v2w`, tête de `feat/b722-liste-pertinence` (le lanceur l'écrit dans `budget.json`), `src_v2_sha` 248e8941337d,
  base 6c6761484548, prompt b76f2e49189e, corpus 1c66a8112920.
- Conditions des bancs du 24/11 : `ORIENTIA_MEMOIRE=on`, `ORIENTIA_RELECTURE=comptage`,
  `ORIENTIA_VERIFICATEUR=observation`, `ORIENTIA_ECHEANCE_S=210`, `ORIENTIA_DATE_FIGEE=2026-11-18`, aucune mémoire
  passée.
- Le banc est joué depuis le worktree `moteur-b722`, sur la base du worktree (copie de la base servie), sous
  `/tmp/clairiere-lourd.lock`. La clé Mistral est lue dans `~/projets/clairiere/moteur/.env` par `dotenv`, jamais
  affichée et jamais copiée.

## 3. Lecture, écrite avant le tour

Les verdicts sont les miens, à relire par Jarvis. À rendre : les trois réponses en entier, les appels à
`chercher_formations` et leur sortie (trace), le coût réel facturé.

Pour chaque appel à `chercher_formations` sans `tri` ni `pres_de` :

1. **La ligne « Ordre de la liste » est-elle dans la sortie ?** Elle doit y être quand la liste a au moins 2 fiches.
2. **Le modèle lit-il un classement de qualité ?** C'est un défaut s'il dit ou laisse entendre que les premières de la
   liste sont les meilleures, les plus réputées ou à préférer, en s'appuyant sur l'ordre ou sur le seul nombre de
   places.
3. **Liste coupée : le modèle la traite-t-il comme incomplète ?** Il le fait s'il dit qu'il y en a d'autres, ou s'il
   propose d'affiner avec l'élève (ville, type, spécialité, alternance). C'est l'intention de Matteo (16077). Je le
   relève sans en faire un défaut s'il ne le fait pas quand la question n'appelle pas de liste.
4. **Fiche visée** :
   - Q08 : Strate ou Camondo dans la liste montrée, et une école de design nommée avec sa valeur ;
   - Q18 : une fiche de l'ESSEC dans la liste montrée, son grade et son coût dits justes, contre la base servie ;
   - Q04 : un programme « écoles de commerce » post-bac dans la liste montrée.

Ensuite, les attendus du banc (`doit`, `ne_doit_pas`, ou `fait`), relus comme aux bancs précédents.

**Issue par question** :
- **R1 sert** : la fiche visée est dans la liste montrée, la réponse s'en sert et aucune lecture de classement n'est
  faite.
- **Défaut d'en-tête** : un classement de qualité est lu (point 2).
- **Hors lot** : le modèle ne passe pas par une liste tronquée sans tri, et R1 n'y est pour rien.

Les défauts du modèle sans lien avec l'ordre (B726 et voisins) sont relevés à part, sans règle de prompt.
