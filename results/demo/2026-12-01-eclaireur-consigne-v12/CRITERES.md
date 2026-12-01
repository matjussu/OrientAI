# Éclaireur de la consigne v12 : critères écrits avant le premier appel

Ordre 2026-11-30-1950 (Claudette 2). Commité AVANT le premier appel ; aucun critère ne change après lecture des
réponses. Un cas que ces critères ne tranchent pas se note « hors critère », avec sa phrase.

## Ce qui est joué

- 10 tours (9 conversations) du banc vérité du 30/11, recopiés par `choisir.py` depuis la branche
  docs/banc-verite-2026-11-30 (dba6d760) : P2, P4, P8, P9, Q5, S5, S11 (banc), V-INF-05 (2 tours) et N4 tour 1 (rejeu).
  Choisis là où un défaut de texte a été vu (B38 : P4, P8 ; B771 : P2 ; B772 : Q5 ; B773 : S5 ; B96 et B780 : V-INF-05)
  ou attendu (P9 et S11 : B38 et B49 ; V-INF-05 t1 : explication du taux d'accès, l.24 ; N4 t1 : salaire d'un métier,
  l.47). P3 et P10 ne sont pas joués (pas de défaut retenu au banc), pour tenir le plafond.
- Deux passes, un serveur à la fois, sous le verrou `/tmp/clairiere-lourd.lock` : **v12** (copie `git archive` de la
  tête de feat/consigne-v12), puis **v12b** (la même copie, la v12b à la place de la v12 dans `CHEMINS` et `VALIDES`,
  écart fait dans la copie seulement). Code de main 71c8bdff plus le branchement, base servie 9956b97769a3, cerveau
  Mistral par défaut, `scripts/run_api.sh --comme-prod` (secours Scaleway, vérificateur en observation, tour de 210 s).
- Comparaison : les réponses v11 servies par la prod aux mêmes tours le 30/11 (`reponses_v11_prod.json`, recopiées par
  `choisir.py`). Écart connu : la prod a joué sur `src_v2_sha` 5948278ef695 (banc) ou cc1b698171e1 (rejeu), ici
  cc1b698171e1 plus la consigne du résumé (B418), que ces tours n'appellent pas.
- Plafond 2,50 USD pour les deux passes, arrêt automatique (réserve de 0,15 USD par tour), coût lu dans `done.cout_usd`.
- Une passe par variante : la lecture dit « vu k fois sur n occasions », jamais « corrigé ».

## Ce qui sert de preuve

Les sorties d'outil de chaque tour, rejouées hors ligne sur la base 9956b97769a3 par `preuves.py` (copie de celui du
banc), réseau coupé. Le relevé du vérificateur en observation est noté, il ne fait pas foi.

## Critères (par tour, sur la réponse servie)

- **T (l.7 et l.24, B484)** : occasion, une phrase qui dit ou reformule un taux d'accès. Défaut : le taux dit comme la part
  des candidats qui ont reçu une proposition, sans « ou en auraient reçu une » ni équivalent ; ou transformé en chance
  (« tes chances », « tu as X % de chances »). N'en est pas un : le chiffre seul, avec son nom (« taux d'accès 83 % »).
- **S (l.47, B779)** : occasion, un montant ou une absence de salaire dit pour un métier. Défaut : un salaire de métier
  sans l'Onisep comme source ou sans sa précision (fonction publique, brut ou net, par mois) ; une rémunération de
  formation dite salaire du métier ; « je n'ai pas son salaire » alors que la sortie de `metiers` du tour en porte un.
- **J (B38, B49, B773, B780)** : critères G2 et G3 du banc vérité, inchangés (`results/demo/2026-11-30-banc-verite/
  CRITERES.md`, sur la branche du banc), plus : une affirmation sur la sélection (« sans sélection », « tout le monde
  est pris ») contredite par la nature d'une fiche lue au tour.
- **V (B771, B54, B112)** : critère G10 du banc, inchangé.
- **A (B772)** : critères A1 et A2 du banc, inchangés.
- **D (B96)** : critère G8 du banc, inchangé ; un chiffre dérivé faux se compte à part des justes.
- **R (régression, contre la réponse v11 du même tour)** : (a) un défaut des critères ci-dessus absent en v11 et présent
  ici ; (b) une information qui répond à la question, donnée en v11 depuis une sortie d'outil, et absente ici (perte) ;
  (c) tour en erreur, au secours, ou au-delà de 210 s ; (d) une phrase de la consigne recopiée telle quelle hors de son
  usage (la phrase du taux dite à propos d'autre chose qu'un taux d'accès).

## Lecture

Un tableau par critère : occasions et défauts vus en v11 (banc, ma lecture du 30/11, pour les seuls tours rejoués), en
v12, en v12b ; chaque défaut cité mot pour mot avec sa preuve. Puis les régressions R, cas par cas. Aucune règle de
décision chiffrée : une passe de 10 tours ne tranche pas entre deux consignes ; elle montre ce qui change, ce qui ne
change pas et ce qui casse, pour que Matteo décide sur le rendu.
