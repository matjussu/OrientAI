# Brief : vérifier l'état réel d'entrées de backlog (lecture seule)

Contexte : OrientAI / Clairière, assistant d'orientation pour lycéens. Deux dépôts :
- moteur : `~/projets/OrientIA` (Python, FastAPI) ; backlog `docs/couverture/BACKLOG.md`.
- site : `~/projets/OrientAI_Platform` (Next.js) ; backlog `docs/refonte-clairiere/BACKLOG.md`.
Les deux ont déjà été `git fetch` ; la référence est **`origin/main`**, pas l'arbre de travail.

Ta tranche d'entrées est dans le fichier indiqué dans ta mission (une entrée par bloc `## ligne N`). Pour CHAQUE
entrée, tu décides un statut, avec une preuve. Matteo veut savoir ce qui est encore vrai : beaucoup d'entrées sont
peut-être faites, périmées ou en doublon sans que le backlog le dise.

## Statuts (un seul par entrée)

- `faite` : le travail demandé est sur `origin/main`. Preuve exigée : un commit ancêtre de `origin/main`
  (`git merge-base --is-ancestor <sha> origin/main` vrai) dont le contenu fait la chose, OU une ligne de code/doc
  sur `origin/main` qui la porte (`chemin:ligne`, lue par `git show origin/main:chemin`). Si le texte du backlog dit
  déjà « FAIT (sha) », vérifie que le sha est bien ancêtre de origin/main et qu'il touche le sujet.
- `ouverte` : le défaut ou le manque existe encore sur `origin/main`. Preuve exigée : une ligne lue sur `origin/main`
  qui montre le défaut, ou une recherche négative ACCOMPAGNÉE d'un témoin positif (une recherche du même genre qui
  trouve quelque chose de voisin dans le même périmètre, pour prouver que ta recherche n'est pas aveugle).
- `perimee` : l'entrée vise quelque chose qui n'existe plus ou n'a plus lieu d'être (code retiré, décision de Matteo
  qui l'a remplacée, version servie qui a changé). Preuve : le commit ou la ligne qui le montre.
- `doublon` : la même chose qu'une autre entrée (donne son numéro ou sa ligne). Preuve : la phrase de l'autre entrée.
- `decision` : l'entrée attend une décision de Matteo et rien en code ne peut la trancher. Preuve : la phrase du
  backlog ou d'un doc qui montre que la décision est toujours attendue (sinon `non_reverifiee`).
- `non_reverifiee` : tu n'as pas pu établir. C'est un statut honnête, PAS un échec. **N'invente jamais une preuve.**
  Mieux vaut 30 `non_reverifiee` qu'une seule preuve fausse.

## Règles dures

- **Lecture seule.** Commandes autorisées : `git -C <dépôt> log/show/grep/merge-base/ls-tree/diff` sur `origin/main`
  ou d'autres refs, `grep`/`rg` en lecture, `gh pr view/list` en lecture. Jamais `checkout`, `switch`, `stash`,
  `reset`, `commit`, `fetch`, `worktree`. Ne modifie aucun fichier, sauf ton fichier de sortie.
- Aucun test, aucun build, aucun appel réseau vers un modèle, aucun script du dépôt exécuté.
- Pas de `pkill`, pas de `rm`.
- Un commit qui CITE un numéro ne prouve pas qu'il le fait : lis son message ou son diff (`git show --stat <sha>`,
  puis le fichier concerné).
- Un grep vide n'établit une absence que s'il est accompagné d'un témoin positif dans le même périmètre.
- Pense au temps : l'entrée peut avoir été faite sur une branche non fusionnée. Si le seul commit est hors de
  `origin/main`, c'est `ouverte` (fait sur la branche X, non fusionné) ou `non_reverifiee`, jamais `faite`.
- Budget : ne passe pas plus de ~3 commandes par entrée. Si ça ne suffit pas, `non_reverifiee` avec ce que tu as vu.

## Thèmes du banc Large 4 (pour l'étiquette `theme`, facultative)

Si l'entrée touche la QUALITÉ DES RÉPONSES de l'assistant, indique le ou les thèmes parmi :
`a_cote` (à côté de la question), `trop_long` (trop long, listes), `chiffres_sans_aide` (chiffres sans aide à
choisir), `jargon` (comptes de base et mots internes), `erreur_fond` (erreur de fond sur une procédure, source mal
lue), `francais` (français et syntaxe), `reforme_pass_las`, `chiffre_mal_place`, `situation_ignoree` (situation de
l'élève ignorée, lycéen par défaut), `renonce` (renonce ou renvoie ailleurs, formation/donnée absente du catalogue,
outil qui ne trouve pas), `ton`, `questions_finales` (plusieurs questions finales), `element_absent` (élément
nécessaire absent : voie, étape, mise en garde, donnée manquante). Sinon laisse vide.

## Catégorie (obligatoire)

Une parmi : `qualite` (contenu des réponses : données, prompt, outils), `cout`, `vitesse`, `vente` (comptes,
paiement, légal, abonnements, mise en service), `fiabilite` (prod, pannes, surveillance, sauvegarde),
`interface` (écran, rendu visuel), `outillage` (tests, bancs, scripts internes), `autre`.

## Sortie

Un fichier JSONL (une ligne JSON par entrée, TOUTES les entrées de ta tranche, dans l'ordre), au chemin indiqué
dans ta mission. Champs :
`{"ligne": N, "id": "B123 ou les 60 premiers caractères de l'item", "statut": "...", "preuve": "commande ou
chemin:ligne ou sha + ce qu'on y lit, court", "note": "une phrase : ce que l'entrée est devenue", "categorie":
"...", "theme": ["..."], "taille": "petit|moyen|gros"}`

`taille` : ordre de grandeur de ce qui reste à faire si ouverte (petit = moins d'une demi-journée, gros = un lot).

À la fin, réponds en 5 lignes max : compte par statut, et les 3 entrées ouvertes qui te paraissent les plus lourdes
de conséquence pour un lancement public le 18/01 (avec leur ligne).
