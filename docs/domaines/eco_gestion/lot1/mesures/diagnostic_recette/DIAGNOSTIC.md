# Diagnostic hors ligne de la recette v2n (26/10) : V-INF-20.1 et E11

Ordre 2026-10-26-1430. Aucun appel au modèle, aucune dépense. Les appels d'outils EXACTS des traces des bancs
(`appels.json`, 31 appels extraits par script des fichiers de `results/multiversion/2026-10-26_recette_v2n/` et de
l'éclaireur du 22/10) sont rejoués par `rejouer_outils.py`, réseau coupé (`unshare -rn`), sur :
- le code de `main` b6e512e1 (copie `git archive`) et la base de prod `8f1827b322de` : `sorties_main_prod.json` ;
- le code de la branche (cd8f6dd9 et suivants, `src/v2` inchangé, `src_v2_sha` 73ce94059c41) et la base du lot
  `2e84c02478c2` : `sorties_lot.json`.

Témoin de la comparaison : la première recherche d'E11, dont la sortie change avec le lot (doubles licences, note de
domaine non couvert), sort bien « différente » ; la comparaison n'est donc pas aveugle.

## 1. V-INF-20.1 (« CS Cybersécurité, le diplôme bac+3 cité comme formation minimale pour analyste SOC »)

**Verdict : erreur du modèle, pas d'une sortie d'outil, et pas attribuable à une modification identifiée du lot.**

- **Les outils servent la même chose avec et sans le lot.** Les 20 appels du tour (10 de la v2n, 10 de la v2l) donnent
  des sorties identiques à l'octet sur main avec la base de prod et sur la branche avec la base du lot, sauf deux :
  une recherche vide, dont la phrase de périmètre change (la modification voulue du lot, B119 : « l'économie et la
  gestion » ajoutée à la liste des domaines couverts). Le CS n'y est pour rien.
- **Le CS vient d'un autre choix d'appel.** Au tour 0, la v2n a cherché `chercher_formations` avec `filieres:
  ["Cybersécurité"]` : la sortie liste 20 « Certificat de Spécialisation - Cybersécurité », identique sur les deux bases.
  La v2l avait cherché `intitule_contient: "cyber"` : 30 BTS, aucun CS. Rejoué sur les deux bases, chaque appel rend la
  même chose ; c'est le choix de l'appel qui diffère, pas la base.
- **Le « bac+3 » ne vient d'aucune sortie.** Aucune des 20 sorties ne donne le niveau d'un CS. La seule mention bac+3 est
  celle du métier : `metiers` « analyste SOC » rend « niveau d'accès au métier : bac + 3 » et trois formations minimales
  en base (master Cybersécurité, BUT informatique DACS, BUT R&T cybersécurité), pas le CS. La réponse a joint les deux
  (BTS 2 ans + CS 1 an = bac+3, et « cité comme formation minimale »).
- **Liste d'outils montrée au modèle** (`catalogue_main_b6e512e1.json` contre `catalogue_branche.json`, construite par
  `src.v2.outils.catalogue` avec les réglages de la v2l et de la v2n) : 11 outils des deux côtés ; seuls changent le
  type « dcg » (3 outils) et la description de `chercher_masters` (« de la base » au lieu de « informatique et maths »).
  Rien sur la cyber, ni sur `filieres`.
- **Historique du tour** dans les 14 fichiers de réponses du vertical depuis le 25/09 : la v2i citait déjà le CS sur ce
  tour (2 passages distincts du 12/10, v2i et v2iA ; les fichiers v2i des tags du 13/10 en sont des copies à l'octet),
  sans jamais le dire bac+3 ; la v2n du 26/10 est la seule à l'affirmer. Un tirage.
- **Ce qui n'est pas exclu**, faute de rejeu payant : une influence du prompt v8 (deux lignes changées, la phrase de
  périmètre) ou du catalogue sur le choix d'appel du modèle. Rien de mesuré ne l'indique.

## 2. E11 et K4 (« licence de droit à Toulouse » : réponse de secours, LAS en tête)

**Verdict : la défaillance passe par deux mécanismes antérieurs au lot ; la protection ajoutée par le lot était dans les
sorties mais le secours ne la relaie pas. Le dépassement de délai lui-même reste non classé.**

- **Le lot avait bien fait sa part.** Sur la base du lot, 3 des 7 appels d'E11 (chez Mistral) portent la note de domaine non couvert
  (R3 du contrat éco-gestion), et les recherches rendent les doubles licences droit avec la LAS. Sur la base de prod,
  0 note et seulement des LAS (`sorties_*.json`, champ `mentions.droit_non_couvert`).
- **Le secours ne relaie aucune note.** `Pipeline._secours` (src/v2/pipeline.py) liste les fiches lues par `lire_fiche`
  et leurs chiffres, rien d'autre ; dernière modification le 01/10 (884ab4a7), 0 ligne changée par le lot (git diff
  377bb84a..HEAD). La LAS psup:28420 lue en entier (14 mentions LAS, 17 de médecine dans la sortie de `lire_fiche`, les
  deux bases identiques) arrive donc en tête, sans la note.
- **Le type de la LAS** n'est pas marqué dans les recherches : B140, mesuré antérieur le 22/10.
- **Le délai** : chez Mistral le 26/10, E11 a fait 7 appels d'outils et atteint 120,69 s ; chez Scaleway le 22/10, 3
  appels et 39,3 s, sur le même code et la même base. Un rejeu gratuit ne dit rien du nombre d'appels que le modèle
  choisit. Pour le classer : E11 joué 3 fois sur la v2l et 3 fois sur la v2n, en alternance, chez le même fournisseur,
  environ 0,5 USD (coût mesuré d'E11 : 0,080 USD en v2n chez Mistral) ; il est inclus dans la mesure de 6,2 USD proposée
  au rapport de la recette (B146).
- Correctif possible, hors de ce lot et sur décision : que le secours garde la note de domaine non couvert d'une
  recherche du tour (B147).
