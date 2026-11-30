# Consigne v12 : d'où viennent les phrases fausses du modèle, et où se corrige chacune

Ordre 2026-11-30-1950 (Claudette 2), nuit du 30/11. Propositions seulement : aucun outil n'est codé ici (Claudette 1
tient `src/v2` cette nuit), aucun texte n'est servi sans la validation par Matteo du texte exact.

Matériau : le banc vérité du 30/11 sur la prod et son rejeu (`results/demo/2026-11-30-banc-verite/LECTURE.md`, branche
docs/banc-verite-2026-11-30, dba6d760). Pour chaque cas, la réponse servie (`tours.json`, `tours_rejeu.json`) est lue à
côté des sorties d'outil du même tour, rejouées hors ligne sur la base 9956b97769a3 (`preuves/`, `preuves_rejeu/`).
Une passe : chaque compte est « vu k fois sur n occasions », jamais une fréquence établie.

Règle de placement (ordre et règles du projet) : on corrige par mécanisme ; un principe de consigne seulement quand aucun
mécanisme ne peut porter la règle, formulé comme un principe et non comme un cas ; rien quand c'est trop rare.

## Origine de chaque phrase

| Item | Phrase servie | Ce que disait la sortie d'outil du tour | Origine |
|---|---|---|---|
| B38 | P4 : « Après une prépa, la voie principale est la même pour tous » | Seul `chercher_connaissance` ; une section dit l'inverse : les ATS ouvrent des écoles sur dossier (`preuves/P4__t1.txt:7`) | Modèle seul : jugement sans source |
| B38 | P8 : « « rater les concours » veut rarement dire les rater tous » | Un nombre de concours, aucune fréquence (`preuves/P8__t1.txt:18`) | Modèle seul : fréquence tirée d'un dénombrement |
| B38 | P8 : « MPSI [...] conduit en seconde année en MP, MPI ou PSI » | La citation de l'arrêté porte « dans les conditions fixées aux art. 4 et 18 » (`preuves/P2__t1.txt`, item 1 de `suites`) | Sortie juste, condition perdue en résumant : la sortie ne donne pas de libellé court qui garde la condition |
| B771 | P2 : « École Polytechnique (89) » | « ECOLE POLYTECHNIQUE Info. 89 (1,9 %) », avec un avertissement en tête de liste (« une école peut avoir plusieurs lignes : options, voies, campus ») | Libellé ambigu : « Info. » est une abréviation de SCEI que rien ne définit sur la ligne ; l'avertissement est loin de la ligne |
| B772 | Q5 : « l'Institut Catholique ne publie pas le sien » (coût) | « Coût : non disponible (aucune formation de ce lieu d'enseignement dans les données de l'Onisep) » (psup:27793) | Mot trompeur dans la consigne : la v11, l.25, dit « dis qu'il n'est pas publié » pour tout chiffre absent ; la sortie, elle, dit « non disponible ». Sur les 3 phrases d'absence « publié » du banc, 2 disent « mes sources », 1 prête l'absence à l'établissement |
| B773 | S5 : « Biologie et psychologie concentrent les candidatures (plus de 3 000 chacune) [...] chimie [...] moins sous pression » | Tous les chiffres servis : chimie 3 024 candidats, psychologie 3 208 (`preuves/S5__t1.txt:15`) | Modèle seul : comparaison de groupe fausse pour un membre, chiffres justes sous les yeux |
| B96 | V-INF-05 t1 : « à l'EPITA comme à l'EFREI, environ 1 admis sur 2 [...] mention bien ou plus, et 1 sur 10 sans mention » | Parts par mention, séparées : EFREI bien 34 %, très bien 6 %, sans mention 22 % ; EPITA 36 + 12 = 48 %, 11 % | Modèle seul contre la l.22 (qui interdit déjà les chiffres calculés) ; la question appelle un cumul que l'outil ne rend pas. Les 2 arrondis à 2 points (« 5 sur 6 » pour 83,3 %, « 2 sur 5 » pour 42 %) sont permis par la l.7 : pas un défaut au regard de la consigne |
| B780 | V-INF-05 t2 : « tu paies pour entrer sans sélection » | En-tête des deux fiches : « formation sélective », taux d'accès 83 % et 85 % ; aucune définition de « formation sélective » n'est rendue (la non sélective en a une, `src/v2/sante.py:553`) | Modèle seul, sur la prémisse de l'élève (« l'epita prend presque tout le monde ») et des taux hauts ; la l.31 dit déjà que la sélectivité se lit dans les outils |

Ce que le banc n'a pas trouvé, et qui borne la note : 0 chiffre mal attribué sur 40 occasions (G1), 0 absence affirmée
alors que la chose est en base sur 38 (A1). Les défauts restants ne sont pas des chiffres de fiche faux : ce sont des
phrases que le modèle ajoute autour des chiffres.

## Correctif à la bonne place

**(1) À la source ou au rendu de l'outil**, parce que la sortie induit l'erreur ou la rend probable :
- **B771 (rendu de `suites`)** : écrire chaque ligne de la distribution comme une voie quand SCEI en donne une
  (« École polytechnique, ligne « Info. » de SCEI (une voie de l'école) : 89 »), et donner un libellé à reprendre pour la
  distribution, comme il en existe un pour les regroupements. Mesurer d'abord combien de lignes de la distribution
  portent une abréviation de voie, et combien d'écoles du « top 5 » ont plusieurs lignes (non mesuré).
- **B38, condition omise (rendu de `suites`)** : un libellé court de la 2e année qui garde la condition (« en MP ; en PSI
  ou en MPI dans les conditions des art. 4 et 18 »). La citation reste ; c'est le résumé qui manque.
- **B772 (rendu de `lire_fiche`)** : un « non disponible » suivi de la même réserve que l'alternance porte déjà (« ce n'est
  pas la preuve que [la chose] n'existe pas ») : « ce n'est pas la preuve que l'établissement ne le publie pas ».
- **B96 (outil)** : la proposition déjà écrite au backlog : les cumuls utiles (part « mention bien ou très bien », coût sur
  la durée du cursus) calculés par le code dans `lire_fiche` et `comparer`, avec leur hypothèse dite ; le modèle n'a plus
  à additionner. Le vérificateur des chiffres reste éteint (Matteo 16121).
- **B780 (rendu de `lire_fiche`)** : une définition de « formation sélective » comme celle de la non sélective
  (l'établissement choisit ses admis ; un taux d'accès élevé n'est pas une absence de sélection). Source de la définition
  à lire avant d'écrire (non faite) ; 1 cas, donc après les trois précédents.

**(2) Principe de consigne**, parce qu'aucun mécanisme ne peut le porter : un jugement ou une comparaison ne se repère
pas par motif dans une sortie, et le vérificateur, seul contrôle qui retirait ces phrases, ne revient pas.
- **Jugement, généralité, comparaison (B38, B773, B780, et B49)** : une ligne neuve après la l.31.
- **Absence (B772)** : la l.25 réécrite, parce que son mot (« non publié ») est celui de l'erreur.
Deux lignes en tout, dans la variante **v12b** (`prompt_conseiller_v12b.txt`, écrite par `v12b_depuis_v12.py`). La v12
seule ne les porte pas : Matteo choisit.

**(3) Rien** : aucun des six. Le plus rare (B780, 1 cas) est couvert par le principe de (2) sans ligne à lui.

## Ce que l'éclaireur en dit (une passe, `results/demo/2026-12-01-eclaireur-consigne-v12/LECTURE.md`)

- Les principes de la v12b n'ont pas réduit les jugements sans source : aussi nombreux qu'en v12, dont une chaîne de
  concours fausse (P9, PSI) et un « meilleur levier » prêté à Service-public (S11). Ma recommandation : **la v12 seule**,
  et les mécanismes de la section (1). Un principe de consigne s'est montré fragile ailleurs dans ce projet : la l.22
  interdit déjà les chiffres calculés, et B96 en sert 12 sur 12 occasions.
- Le défaut du taux d'accès (B484) ne revient dans aucune des deux variantes ; en revanche la l.24, écrite en modèle à
  trou, a été recopiée avec la lettre « N % » dans 2 réponses sur 3 en v12b (0 sur 3 en v12). Voir la décision 1 de la
  lecture.

## Ce que cette note n'établit pas
- Les fréquences : une passe de 25 questions, choisies là où les défauts avaient été vus.
