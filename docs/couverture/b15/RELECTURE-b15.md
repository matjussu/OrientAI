# B15 : étape CAPES NSI, liste de relecture pour Matteo

Ordre 2026-10-08-0820 (Jarvis), go de Matteo 11807 (« go CAPES NSI »), arbitrage de Jarvis du 08/10 (option 1).
Rien n'est en prod. Les lignes neuves de `data/reference/metiers/etapes_relevees.csv` sont au statut `propose` : tant
que tu ne les as pas validées, la base les construit mais l'outil ne les montre pas (mesure plus bas).

Réponds ligne par ligne : « OK », « non », ou ta correction. Une ligne validée passe `valide`, relue par toi, à la date
de ta réponse.

**Réponse de Matteo, 08/10, message 11812 (relayé par Jarvis) : « Très bien c'est bon pour moi »**, validation globale
de a1 à a6, b1, b2, c1, c2. Recopiée le 08/10 : L6 à L8 et F11 à F19 en `valide`, relu_par Matteo, relu_le
2026-10-08 ; base reconstruite canonique `f9caea1b938f` (fichier `2e5bf8b89d83`, hors git). Rendus réels identiques aux
rendus simulés, sauf « professeur de collège et de lycée », qui montre en plus les extraits des étapes NSI (faits F11 à
F19, écrits pour les lignes valides seulement).

## (a) Les 6 mentions de licence reliées au CAPES NSI : un choix de pertinence de notre part

La source dit que **toutes** les licences permettent de s'inscrire au concours (ligne F2, devenirenseignant.gouv.fr,
page du CAPES : « Si toutes les licences permettent de s'inscrire aux concours, il est recommandé de suivre une licence
proposant un parcours "enseignant" ou un module de préparation aux concours »). **Relier ces 6 mentions-là, et pas les
autres, est notre choix, il ne vient pas de la source.** Règle retenue : une licence des affichages maths ou info dont la
mention porte le mot « informatique » (mesure du 08/10 sur la base de prod `fd46fb1a0ff4`).

| # | Mention de licence | Fiches dans la base | À regarder |
|---|---|---|---|
| a1 | Informatique | 77 (affichage info) + 13 (affichage maths) | |
| a2 | Informatique, Mathématiques | 1 | les deux CAPES s'affichent |
| a3 | Informatique, Sciences de la vie | 2 | |
| a4 | Droit, Informatique | 1 | |
| a5 | **Mathématiques et informatique appliquées aux sciences humaines et sociales (MIASHS)** | 36 | **moins évidente** : l'informatique y est appliquée aux SHS ; les deux CAPES s'affichent |
| a6 | **Mathématiques, Physique, Chimie, Informatique** | 1 | **moins évidente** : une discipline sur quatre ; les deux CAPES s'affichent |

Lignes du CSV : L6 (`*licences_informatique` vers le CAPES NSI, extrait de L1), règle `capes_externe_nsi_bac3_2026`
(`data/reference/debouches/regles.csv`).

## (b) Les phrases neuves que l'outil écrira

- b1, limite de voie au bout de la chaîne : « (voie reliée : celle du numérique et des sciences informatiques
  seulement ; les autres sections du concours ne sont pas reliées) ». Pour MET.51 seulement (pas MET.880).
- b2, mise en garde du concours, section NSI : « Le concours demande une licence (bac+3) ; la section numérique et
  sciences informatiques évalue cette discipline. » Même forme que celle des maths, validée au contrat 5.2 ; la
  phrase « évalue cette discipline » est la nôtre, pas un extrait de source.

## (c) Le métier au bout de la voie : MET.51, par l'extrait verbatim de sa fiche

Aucune fiche Onisep ne nomme le professeur de NSI (0 sur 1 124 fiches du brut Idéo du 15/09/2026, recherche de « NSI »
et de « numérique et sciences informatiques », 08/10). La voie mène donc à la fiche générale
[professeur/e de collège et de lycée (MET.51)](https://www.onisep.fr/http/redirection/metier/slug/MET.51), « Spécialiste
d'une discipline (français, mathématiques, anglais, histoire-géographie, ...) ».

- c1, ligne L8 : le master M2E de la voie NSI mène à MET.51, extrait de sa fiche (champ « accès au métier ») : « Les
  lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré,
  formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et
  stages et les prépare aux métiers de l'enseignement. »
- c2, lignes L7 et F11 à F19 : copies exactes de L2 et F1 à F9 (que tu as validées le 05/10, message 11546, sur le
  périmètre maths), rattachées au CAPES NSI et à un master M2E propre à cette voie (même libellé). Un M2E partagé
  ferait mener le CAPES NSI au métier « professeur/e de maths ou de physique-chimie ».

## Ce que ça change, mesuré (rendus de l'outil `metiers`, hors ligne)

Rendus complets dans `docs/couverture/b15/rendus/` ; avant = code de `main` (`git archive`) sur la base de prod
`fd46fb1a0ff4` ; après = ce code sur la base construite `bdee737287fa`, puis sur sa copie où L6 à L8 sont simulées
relues (`docs/couverture/mesures/simuler_relecture_b15.py`, `rendus_b15.py`).

| Question | Base construite (lignes à relire) | Après ta relecture (simulée) |
|---|---|---|
| licence Informatique | identique | CAPES NSI, puis M2E, puis MET.51 avec la limite b1 et la mise en garde b2 ; puis la chaîne CAPES maths, inchangée |
| double licence Mathématiques / Informatique (psup:11477) | identique | CAPES maths sous « Licence Mathématiques », CAPES NSI sous « Licence Informatique » |
| licence MIASHS | identique | CAPES maths puis CAPES NSI |
| licence Mathématiques | identique | identique à l'octet |
| métier « professeur/e de collège et de lycée » | identique (« pas encore relié ») | une licence (6 mentions), CAPES NSI, M2E, le métier avec la limite b1 |
| métier « professeur/e de maths ou de physique-chimie » | identique | identique à l'octet |
| métier « enseignant/e-chercheur/euse » (MET.880) | identique | identique à l'octet |
