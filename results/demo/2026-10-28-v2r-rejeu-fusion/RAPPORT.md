# v2r fusionnée avec `main` : témoin d'image et rejeu court, 28/10/2026

Ordre 2026-10-28-0720 (Jarvis), étape 5. Code : fusion de `origin/main` ecef39be dans `feat/v2r-moteur-p1`, commit
7d012276 (CI « pytest deterministe » verte). `src_v2_sha` bcfb243c8b67 avant et après la fusion : les filets B172 et
B174 vivent dans `src/api`, `src/v2` n'a pas bougé. Aucun geste de prod.

## Témoin d'image (gratuit) : VERT

`temoin_image.txt`. Image `orientia-v2r:7d012276` construite depuis `git archive` de la tête, réseau coupé :

| cas | résultat |
|---|---|
| base L3 53587eaf2615 au futur chemin `base_c_20261028_v2r/` | 9 clés sur 9, `ok` true, v2r ; prête en 14 s ; 250 Mo |
| idem, `ORIENTIA_CERVEAU=scaleway` | 9 sur 9 ; cerveau Scaleway, secours Mistral, `silence_s` 15.0 (B172 sert) |
| base de prod v2p 2389eda134b9 au même chemin | refus : « ce n'est pas le cerveau mesuré : base_sha256 = 2389eda134b9 au lieu de 53587eaf2615 » |

Le refus impose le déploiement unique (variable et fusion ensemble), comme pour la v2p.

## Rejeu court (0,667238 USD sur 1,50) : VERT

Lanceur et critères commités avant tout appel (ea986d89, `rejeu.py`), contrôle du contrôle à sec sur de vraies lignes de
prod (`controle_a_sec.txt` : rouge sur la version, et sans filets rouge sur `garde_rendu` et les premiers octets).
Serveur : la même image, réseau ouvert, cerveau Scaleway avec secours Mistral comme en prod, base L3, date figée au
13/10 comme la recette. Cinq premiers tours de la recette, une conversation chacun :

| tour | latence | coût USD | verdict | fiches de la recette retrouvées | ligne de journal |
|---|---|---|---|---|---|
| T9, BTS électrotechnique à Marseille | 16,0 s | 0,081667 | VERT, 3 appels Scaleway | 4 sur 4 | VERT, `garde_rendu` null |
| M10, master de chimie à Montpellier | 27,9 s | 0,195941 | VERT, 5 appels | 8 sur 8 | VERT |
| L6, BUT GEII à Toulouse | 22,8 s | 0,164085 | VERT, 8 appels | 1 sur 1 | VERT |
| E5, le DCG | 27,5 s | 0,096544 | VERT, 3 appels | aucune fiche des deux côtés | VERT |
| V-INF-02, BUT info de Lens | 25,4 s | 0,129001 | VERT, 4 appels | 5 sur 7 (8 rendues) | VERT |

Premiers octets des appels Scaleway : 0,16 à 0,95 s. `/health` du conteneur conforme avant chaque tour et après. Mémoire
du conteneur après les 5 tours : 257 Mo.

### Réponses relues en entier, contre la recette

- **Chiffres des fiches communes identiques** : T9 (places 30/30/24/15, apprentissage 18/12/15, emploi à 6 et 12 mois,
  poursuites 37 %, 56 %), M10 (admis 30, 24, 21, 8+12, 8+3, 5, 3), L6 (78 %, 1 241 et 738, chiffres nationaux),
  V-INF-02 (51 %, 78 places, 35 % de bacs technologiques, 19 % et 61 % de mentions, 89 % de l'académie).
- **Écarts de choix, pas de chiffres** : L6 relie le BUT GEII à technicien électrotechnicien et technicien intégrateur
  électronique, la recette à technicien en automatisme (C5 vert des deux côtés) ; E5 ne cite pas le DSCG (« je n'ai pas
  de page vérifiée sur les diplômes qui viennent après le DCG »), la recette le cite : réponse moins complète, sans
  erreur ; V-INF-02 ajoute le BTS CIEL de Béthune et un conseil Parcoursup sourcé.
- **Un défaut lu** : T9 annonce en tête « 2 diplômés sur 3 en emploi 12 mois après dans le meilleur des cas », alors que
  sa propre liste donne 3 sur 4 au CFA de la bourse du travail ; la recette disait « 6 à 7 sur 10 » sans cette borne.
  Généralisation du modèle, de la famille de B241 ; la garde n'y est pour rien (elle n'a rien remplacé). Coquille
  « admi » dans le même tour.
- **La fusion n'a rien changé au texte** : `garde_rendu` null sur les 5 lignes, donc la garde de rendu (B174) n'a
  remplacé aucune réponse ; le flux de B172 ne change que le transport. Les écarts relevés sont ceux d'un modèle non
  déterministe : la recette a joué chez Mistral, ce rejeu chez Scaleway (même modèle glm 5.3).

## Ce qui n'est pas établi

- Cinq tours ne mesurent pas la qualité : la recette (192 verdicts du juge) reste la mesure de la v2r ; ce rejeu montre
  que le code fusionné sert, avec les filets, des réponses de même fond sur les mêmes fiches.
- La garde de rendu n'a pas été vue se déclencher sur la v2r (aucun cas ici) ; son test de falsification est celui de
  #294 (`tests/api/test_garde_rendu.py`), joué dans la suite sur l'arbre fusionné.
