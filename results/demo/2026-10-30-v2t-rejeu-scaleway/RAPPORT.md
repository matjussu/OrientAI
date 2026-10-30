# v2t chez Scaleway : rejeu court avant la prod, 30/10/2026

Ordre 2026-10-30-1840 (Jarvis, go de Matteo 13908), procédure `docs/prod/PROCEDURE-prod-v2t.md`, section 3.2. Aucun
geste de prod. Claudette 2 au repos (Scaleway libre, selon Jarvis).

## Montage

- Lanceur et critères commités avant tout appel (b2e34aa3, `rejeu.py`).
- Serveur : image `orientia-v2t:d94d9ffb`. Code inchangé jusqu'à la tête (`git diff --name-only d94d9ffb b2e34aa3 --
  src/ data/ docs/cerveau/ Dockerfile .dockerignore requirements.lock` vide, 30/10 17:37Z). Réseau ouvert, cerveau
  Scaleway avec secours Mistral, base v2t 2e86c1b31161 et son manifeste b4d0499d9355 (empreintes relues avant le
  montage) en lecture seule au futur chemin `base_c_20261030_v2t/`. Date figée au 13/10. Clés passées par nom depuis
  `railway run`.
- `/health` du conteneur : v2t, f9853139b994, 8c50fd5d2442, 2e86c1b31161 / 47892be34907, feb4fb4806ed, `ok` true,
  cerveau Scaleway, secours Mistral, `silence_s` 15.0, avant chaque tour et après (« health après : conforme »).
  Mémoire du conteneur : 255 Mo au démarrage, 291 Mo après les 5 tours.
- Témoin du contrôle d'artefacts joué avant le premier appel, sur le rejeu v2s du 29/10 :
  `temoin_controle_artefacts.txt` (vert sur le tour complet, rouge sur la réponse vidée, sans journal, fichier absent).

## Résultat : 0,620326 USD sur 1,00, verdict ROUGE (Q8, critère 3)

| tour | latence | coût USD | verdict `tours` | fiches de la recette dans la trame `sources` | `lignes` |
|---|---|---|---|---|---|
| Q1, suites de la L1 MIDO (K-T1) | 49,5 s | 0,197615 | VERT, 5 appels Scaleway | aucune des deux côtés | VERT |
| Q6, places en M1 MIAGE (K-T4) | 7,2 s | 0,070529 | VERT, 3 appels | 2 sur 2 | VERT |
| Q8, métiers après le M2 IASD (K-T8) | 36,5 s | 0,162644 | **ROUGE** : aucune fiche commune | **0 sur 3** (0 fiche rendue) | VERT |
| E12, Dauphine (campus à l'étranger, B240) | 8,4 s | 0,074724 | VERT, 3 appels | 6 sur 6 | VERT |
| V-SAN-13.0, IFSI depuis un bac pro ASSP | 23,4 s | 0,114814 | VERT, 3 appels | 8 sur 10 (12 rendues) | VERT |

Sur les 5 lignes : `garde_rendu` présent et null, secours « aucun », version v2t, aucune bascule. 1er appel au cerveau :
8 652 à 8 671 jetons d'entrée sur les cinq tours (seuil du témoin de prod : 9 000). Tous les appels chez Scaleway (18). Premiers octets des appels
Scaleway : 0,30 à 0,76 s.

### Q8 : les fiches sont dans la trame `formations`, pas dans `sources`

- Trame `formations` du rejeu : `univ:d7ed030ed84`, `univ:d9c314163a7`, `univ:db9819fca18`, **les trois fiches de la
  recette**. Trame `sources` : six entrées Onisep (une par fiche métier citée), aucune fiche de formation.
- Recette (chez Mistral) : la réponse brute désigne les trois fiches par `[[univ:...]]`, d'où leur présence dans
  `sources_front`. Au rejeu, la réponse nomme « le M2 IASD existe en trois versions » sans les désigner : `sources_de`
  ne les porte donc pas. `garantie_citations` et `garantie_adosses` vraies sur la ligne du tour.
- Fond, relu contre la recette : les trois métiers cités par Dauphine sont là (data scientist, analyste quantitatif,
  ingénieur R&D), attribués à l'université, et les deux fiches Onisep renvoyées par ses pages. En moins : places et
  stage de chaque version ; pour la version en alternance, « je n'en ai pas le nom » là où la recette disait data
  scientist. En plus : six métiers Onisep du master Informatique (mention nationale), annoncés comme liste d'accès.
- Lecture (supposée, non mesurée) : variance du modèle sur la désignation, pas un défaut du code ; un seul tour, aucune
  répétition jouée.

Les quatre autres tours : fiches et chiffres des fiches communes identiques à la recette à la relecture (Q6 : « 80
places » présent ; E12 : « Londres » présent). Q1 : « Mathématiques-Économie » présent, aucun métier ; la partie « Hors
Dauphine » de la recette (masters compatibles) absente du rejeu.

## Suite

STOP sur le rouge de Q8 (consigne de l'ordre : toute anomalie, point à Jarvis). Section 4 non commencée.
