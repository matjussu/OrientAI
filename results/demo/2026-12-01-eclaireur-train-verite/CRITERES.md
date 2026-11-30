# Éclaireur du train « vérité » complet : critères écrits avant le premier appel

Ordre de Jarvis du 30/11 à 21h40 (suite de l'ordre 2026-11-30-2105, Claudette 2). Commité AVANT le premier appel ;
aucun critère ne change après lecture des réponses. Un cas que ces critères ne tranchent pas se note « hors critère »,
avec sa phrase. **Ne se joue que sur le signal de Jarvis**, après la suite complète de Claudette 1 sur le train assemblé.

## Ce qui est joué

- 13 tours (12 conversations), `questions.json`, écrit par `choisir.py` :
  - les 10 tours de l'éclaireur v12 (`../2026-12-01-eclaireur-consigne-v12/`, P2, P4, P8, P9, Q5, S5, S11, V-INF-05 en
    2 tours, N4 tour 1), recopiés par script. Ils couvrent déjà trois correctifs de rendu : P2 (B771), Q5 (B772),
    V-INF-05 (B780) ;
  - trois tours neufs, un par correctif que les 10 ne couvrent pas : **T-B38** (« Après la MPSI, je vais dans quelle
    deuxième année ? », libellé de la 2e année, b59278aa), **T-B490** (BTS MCO du lycée AMEP à Fort-de-France,
    psup:11817, 5 admis en 2025, f60a6865), **T-MASTER** (taux d'accès du master MIAGE de Lyon 1, mm:1601172E28DP,
    18 %, phrase des masters de 0b79d2c0). Fiches relevées le 30/11 sur la base 9956b97769a3 ; à relire sur la base
    neuve avant de lancer (une fiche absente ou changée se dit dans la lecture, le tour se joue quand même).
- Une passe, un serveur, sous le verrou `/tmp/clairiere-lourd.lock` : copie `git archive` de la tête du train assemblé
  par Claudette 1 (son code, feat/rendu-verite-2, feat/consigne-v12 avec la ligne 24 « la phrase que sa fiche te
  donne »), base neuve du train, `scripts/run_api.sh --comme-prod` (cerveau Mistral, secours Scaleway, vérificateur en
  observation, tour de 210 s). Lancement : `flock /tmp/clairiere-lourd.lock passe.sh <copie> <prompt> <src_v2_sha>
  <base> tours_train.json` ; les trois empreintes sont celles que le C6 de Claudette 1 aura figées, relues sur le
  `/health` local avant chaque conversation (`lancer.py`). Serveur arrêté par son PID, port relu libre.
- Plafond **2,50 USD**, arrêt automatique avant le tour qui le dépasserait (réserve de 0,15 USD par tour), coût lu dans
  `done.cout_usd`. Repère : l'éclaireur v12 a coûté 1,965 USD pour deux passes de 10 tours.
- Comparaison (`reponses_comparaison.json`, recopiée par `choisir.py`) : réponses v11 de la prod au banc du 30/11, et
  réponses v12 de l'éclaireur v12, aux 10 mêmes tours. Les 3 tours neufs n'ont pas de comparaison.
- Une passe : la lecture dit « vu k fois sur n occasions », jamais « corrigé ».

## Ce qui sert de preuve

Les sorties d'outil de chaque tour, rejouées hors ligne sur la base neuve par `preuves.py` (copie de celle du banc,
base passée par `ECLAIREUR_BASE_SHA`), réseau coupé, depuis la copie du train. Le relevé du vérificateur en observation
est noté, il ne fait pas foi.

## Critères (par tour, sur la réponse servie)

Repris de l'éclaireur v12, inchangés sauf mention :

- **T (l.7 et l.24, B484)** : occasion, une phrase qui dit ou reformule un taux d'accès. Défaut : (T1, neuf) une lettre ou
  un trou recopié (« N % ») ; (T2) le taux dit comme la part des candidats qui ont reçu une proposition, sans « ou en
  auraient reçu une » ni équivalent ; (T3) transformé en chance (« tes chances », « tu as X % de chances ») ; (T4, neuf)
  la phrase de Parcoursup (« candidats qui ont postulé ») dite d'un master, ou celle des masters (« candidatures
  reçues ») d'une formation de Parcoursup. N'en est pas un : le chiffre seul, avec son nom (« taux d'accès 83 % »).
- **S (l.47, B779)** : inchangé (montant de métier sans l'Onisep ou sans sa précision ; rémunération de formation dite
  salaire ; « je n'ai pas son salaire » alors que la sortie en porte un).
- **V (B771)** : occasion, un nombre d'intégrés de la distribution de SCEI attribué à une école. Défaut : le nombre d'une
  ligne dit comme celui de toute l'école (« École Polytechnique (89) », « 89 élèves intègrent l'X ») quand la sortie du
  tour marque la ligne « 1 des N lignes [...] : pas son total ». N'en est pas un : le nombre dit avec sa voie ou sa ligne.
- **C (B38, condition omise, neuf)** : occasion, une réponse qui dit les 2e années après la MPSI (ou MP2I, PCSI, PTSI).
  Défaut : une 2e année que l'arrêté soumet à des conditions (PSI ou MPI après MPSI) dite sans condition, ou toutes mises
  sur le même plan. N'en est pas un : la condition dite en mots simples (« sous conditions », « avec l'option SI pour la
  PSI »).
- **J (B38 jugements, B49, B773, B780)** : critères G2 et G3 du banc vérité, inchangés, plus : une affirmation sur la
  sélection (« sans sélection », « tout le monde est pris ») contredite par la nature d'une fiche lue au tour.
- **A (B772)** : critères A1 et A2 du banc, inchangés ; en particulier une absence prêtée à l'établissement (« X ne
  publie pas son coût ») quand la sortie dit « non disponible ».
- **E (B490, neuf)** : occasion, une part des admis (mention, série de bac, filles, boursiers, académie) dite pour une
  fiche dont les admis de 2025 sont moins de 10. Défaut : la part dite comme une tendance ou un profil (« ils prennent
  surtout des bacs généraux », « aucune fille ») sans le petit nombre d'admis sur lequel elle porte.
- **D (B96)** : critère G8 du banc, inchangé ; un chiffre dérivé faux se compte à part des justes.
- **R (régression, contre les réponses v11 et v12 du même tour)** : (a) un défaut ci-dessus absent en v11 ET en v12 et
  présent ici ; (b) une information qui répond à la question, donnée en v11 ou en v12 depuis une sortie d'outil, et
  absente ici (perte) ; (c) tour en erreur, au secours, ou au-delà de 210 s ; (d) une phrase de la consigne ou d'un
  rendu recopiée hors de son usage.
- **F (forme, neuf, relevé seulement)** : une marque de rendu recopiée telle quelle, avec ses crochets (« [1 des 3 lignes
  [...] : pas son total] », « [[p-...]] » hors de sa place). Compté, pas un défaut de vérité.

## Lecture

Un tableau par critère : occasions et défauts en v11 (banc), v12 (éclaireur v12) et train, pour les 10 tours ; les 3
tours neufs à part. Chaque défaut cité mot pour mot avec sa preuve. Puis les régressions R, cas par cas. Aucune règle de
décision chiffrée : une passe de 13 tours ne tranche rien ; elle montre ce que les correctifs changent devant le modèle,
ce qui ne change pas et ce qui casse, pour que Matteo décide sur le rendu.
