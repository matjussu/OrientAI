# Forme des réponses, lot B : rapport (ordre 2026-10-01-1750, 01/10/2026)

Claudette. Contrat : `docs/forme/CONTRAT-forme-lotB.md` v1.1 (PR #214), choix de Matteo 11080. Code back : PR #215 ;
front : PR OrientAI_Platform #55. Recompte indépendant de Jarvis sur P0 (identique) et sur N8 (ensemble de tours différent,
voir 3).

**Décision de Matteo (11097, 01/10, 19h11) : le lot B est accepté tel quel (option B)**, avec les écarts de la section
2. Il était déjà passé de P1 à P2 malgré N3 (11091). Aucun rejeu, pas de mécanisme pour l'instant. Le juge (N10, N11)
a été lancé après, sur son go (11099).

## 1. En bref

- **Le modèle désigne toutes les formations qu'il présente.**
  - D1 : 0 marqueur affiché.
  - D2 : 63 tours sur 66, soit 95,5 %. Seuil : 90 %.
  - D3 : 0 marqueur invalide sur 469 écrits.
  - Les 6 formes du contrat sortent sur des tours réels : fiche, liste, tableau, groupement à partir de 20, deux plateformes, tableau du modèle remplacé, et aussi l'absence avec « Vérifié » ouvert d'office.
- **Les chiffres restent justes.**
  - N1 : chiffres adossés et citations à 100 %.
  - N10, erreurs de fait jugées sur le gate F : 1 avant, 2 après (tenu).
  - N11, refus : 0 avant, 0 après.
  - Note du juge : 4,289 avant, 4,305 après.
- **Ce que ça coûte, sur un seul run** :
  - N8 : jetons de sortie en hausse au G5, de +27 % à +40 % selon l'ensemble de tours retenu (section 3) ;
  - N4 : 2 listes chiffrées sans lieu au G5 (G5-05 t0, t1 ; 0 en v2e5) ;
  - N3 : une clarification sur 5 compte un intertitre comme une question.

  Lecture **supposée** : la consigne du marqueur pousse le modèle à aller chercher et présenter des formations précises. Ça collerait avec plus d'outils (×1,19 sur les tours appariés) et plus de raisonnement (×1,26). Un seul run ne sépare pas cet effet de la variance.
- **Coût API : 6,0370 USD au registre** (`results/multiversion/2026-10-01_v2f/budget.json`), contre environ 5,6 estimés. Le palier 2 a dépassé son plafond : 3,179 USD pour 3,00. Le juge a tourné sur le quota de l'abonnement : 0 USD d'API.

## 2. Règle de décision (contrat 8.7), lue sur le brut

| | Mesure | Seuil | v2e5 | v2f | Tenu |
|---|---|---|---|---|---|
| D1 | marqueurs affichés | 0 | | 0 | oui |
| D2 | couverture (tours où (c) ≥ 1) | ≥ 90 % | 0/65 (témoin négatif) | 63/66 | oui |
| D3 | marqueurs invalides | ≤ 5 % | | 0/469 | oui |
| N1 | adossés, citations | 100 % | 100 % | 100 % (gate F 351/351) | oui |
| N2 | pannes ; latence max | 0 ; ≤ 125 s | 0 ; 121,0 s | 0 ; 115,7 s | oui |
| N3 | gate F : fiches, clarification, multi-tour | ≥ 96/102, 5/5, ≥ 6/8 | 99/102, 5/5, 7/8 | 97/102 (*), **4/5**, 6/8 | **non** (clarification) |
| N4 | G5 : P1, P2, P3, P5, P6 | ≥ 44/45, 0, 0, ≥ 90 %, 0 | 44/45, 0, 0, 100 %, 0 | 41/42 (**), **2**, à relire (12 candidats), 24/24, 0 | **non** (P2) |
| N5 | G5 : P4 profil | ≥ 46/51 | 48/51 | 45/46 (**) | sur les tours joués |
| N6 | secours | ≤ v2e5 + 2 | G5 3, gate F 0 | 0, 0 | oui |
| N7 | appels au modèle par tour, médiane | ≤ 3 | 3, 3 | 3, 3 | oui |
| N8 | jetons de sortie par tour | ≤ v2e5 × 1,05 | G5 4 740, gate F 6 060 | G5 **5 611**, gate F 5 631 | **non** (G5) |
| N9 | latence p90 (publiée) | | G5 106,7 s, gate F 40,4 s | G5 38,5 s, gate F 37,0 s | publiée |
| N10 | erreurs de fait, gate F | ≤ avant + 1 | 1 | 2 | oui |
| N11 | refus, gate F | ≤ avant + 1 | 0 | 0 | oui |

(*) Le gate F a été joué sur 30 conversations au P1. F-HSAN-02 et F-HSAN-21 viennent du P0, qui tournait sur le code
13ba998 ; il ne diffère que par la phrase de `trouver_formation`.
(**) Mesuré sur les tours joués. G5-12 (3 tours) n'a pas été jouée, après l'arrêt du garde de budget. `gate_g5` la
compte comme une panne, d'où son verdict brut : P1 41/45, P4 45/51, P6 31/33.

Selon la règle, le lot n'était pas « prêt » : N3 (clarification), N4 (P2) et N8 ne tiennent pas. **Matteo l'a accepté
tel quel (11097).**

Écarts acceptés, avec leur lecture :
- **N3, clarification 4/5.** F-QINF-17 pose 2 vraies questions. Mais l'intertitre « **Comment choisir grossièrement ?** »
  est compté comme une 3e par la règle du gate. La réponse ne cite aucune formation, le marqueur n'y est donc pour rien.
- **N4/P2, 2 listes chiffrées sans lieu** : G5-05 t0 (cybersécurité) et t1 (bac pro CIEL). En v2f, t1 fait 3 appels
  `chercher_formations` et présente des BTS CIEL avec leurs chiffres. En v2e5, il faisait un seul `chercher_connaissance`
  et restait général.
- **N8**, section 3.
- **Plafond de palier P2 dépassé** : 3,179 USD (G5 3,0934 + sonde 0,0856) pour 3,00.

## 3. N8 : les deux recomptes

| | Ensemble de tours | v2e5 | v2f | Écart |
|---|---|---|---|---|
| Claudette | 39 tours appariés (même id et même tour joués des deux côtés), sans secours ni court-circuit d'un côté ou de l'autre | 3 944 | 5 014 | +27 % ; médiane +13 % |
| Jarvis | 41 tours hors secours des deux côtés | 4 036 | 5 642 | +40 % ; médiane +18 % ; coût par tour 0,057 contre 0,075 USD |

Décomposition sur les 39 tours appariés :
- texte des réponses ×0,99 ;
- marqueurs retirés : 3 987 caractères, soit environ 25 jetons par tour ;
- raisonnement ×1,26 ;
- appels au modèle ×1,17 ;
- outils exécutés ×1,19 (141 contre 118).

La hausse vient du travail en amont, pas du texte. Cause **supposée**, non attribuée (voir 1).

## 4. Constats publiés, sans correctif dans ce lot

- **Texte cassé par le retrait des marqueurs : 2 tours sur 63.** Quand le modèle écrit des identifiants à la place des
  noms, le retrait laisse une ponctuation orpheline :
  - F-HSAN-09.0 : « au nombre de 7 : [[psup:27664]] … [[psup:32219]], avec » devient « au nombre de 7 :, avec » ;
  - G5-06.2 : « 42 % ;, 116 places ».

  Les formations figurent bien dans le bloc. Mesure : `docs/forme/mesures/artefacts_retrait.py`, avec F-HSAN-09 comme
  témoin positif. Relevé par Jarvis, qui soupçonnait d'abord le vérificateur ; celui-ci n'a retiré aucune phrase sur ce
  tour (`phrases_retirees` vide). Une correction toucherait `src/v2`, donc un re-banc : piste pour un prochain lot.
- **Erreur du juge sur F-HSAN-09, des deux côtés** (relu par Jarvis, sources dans son message du 01/10, 19h19) :
  l'Université de Poitiers ne propose que des LAS, pas de PASS. La base C compte 0 PASS dans le 86, et la règle écrite
  du gate F va dans le même sens. Le verdict brut n'est pas changé, faute de rejugement.
  - N10 brut : 1 avant, 2 après (tenu).
  - Erreur du juge corrigée : 0 avant, 1 après (F-HSAN-21 : 26 places lues comme 26 inscrits). Tenu aussi.
- La réponse v2f de F-HSAN-09 dit aussi « une trentaine de places », puis « 40 places » pour la même LAS. C'est une
  incohérence du texte du modèle ; le retrait n'y est pour rien.
- **Garde de budget du lanceur** : il réserve le coût de la plus chère conversation déjà vue (0,296 puis 0,452 USD). Il
  a arrêté P0, P1 et P2 avant la fin, alors que la dépense réelle de P0 et P1 restait sous leur plafond. À revoir avant
  le prochain banc à paliers serrés.

## 5. Ce qui a changé, et où

- Back (#215) :
  - `src/v2/designation.py` : marqueurs, validation, retrait, tableaux désignés ;
  - `src/v2/pipeline.py` : étapes avant et après chaque outil, phrases corrigées, secours « fiches » désignés par le code ;
  - prompt v4, ligne 58 seule ;
  - `src/api/forme.py` et la route : trames `etape_fin` et `formations`, `done.verification`, sources dédoublonnées et nommées ;
  - contrat d'interface v1.1, vecteurs V12 à V15 ;
  - empreintes : `src_v2_sha` 54c2ee199c5c, prompt 380505e5c9ff.
- Front (#55) :
  - client v1.1, animation A, ligne « Vérifié », blocs, R7, stockage rétrocompatible ;
  - verify-kit : harness 19/19 dans les deux formats, 6 baselines, oracle vision.
- Mise en prod : back et front **le même jour** (contrat, section 7, avec P-a), sur go de Matteo relayé par Jarvis.

## 6. Rejouer

```bash
python docs/forme/mesures/rebanc_lotB.py --tag 2026-10-01_v2f          # D1 à D5, N1, N2, N6 à N9
python -m src.eval.multiversion.gate_f --tag 2026-10-01_v2f --fichier v2f__gatef.jsonl
python -m src.eval.multiversion.gate_g5 --tag 2026-10-01_v2f --fichier v2f__g5.jsonl
python docs/forme/mesures/rapport_juge_lotB.py                         # N10, N11
python docs/forme/mesures/artefacts_retrait.py                         # constat de la section 4
python docs/forme/mesures/trames_rejeu.py --tag 2026-10-01_v2f/palier0 # trames v1.1 des tours réels
```
