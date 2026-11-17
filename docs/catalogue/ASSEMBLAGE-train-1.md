# Train 1 : plan d'assemblage (préparé le 17/11/2026, nuit)

Ordre 2026-11-16-1340, train 1 du 04 au 09/12 (plafond) : catalogue 2026, métiers, entrées en cours d'études et licences pro. Rien en prod sans
go de Matteo relayé par Jarvis ; aucune modification de la base servie. Ce plan dit quoi assembler, dans quel ordre, et
où sont les pièges déjà mesurés. Il ne contient aucun geste fait.

## 1. Ce qui part

| Pièce | Branche, tête | Contenu | Part avec |
|---|---|---|---|
| Entrées en cours d'études et licences pro (V2) | `feat/v2-milieu-des-etudes`, cd12b036 puis c420980b et les commits B445 | 1 086 licences pro et 181 M2 neuves, poursuites Onisep (v2x, 632 liens) | sa base |
| Étape C en deux processus | même branche, c420980b | `--sans-controles`, `--controler-seulement` (`docs/catalogue/processus-a-part/MESURE.md`) | rien (outil) |
| B445, catalogue 2026 | même branche, commits du 17/11 | classeur élargi, table de classement, raison des chiffres non publiés + T-CATALOGUE-RAISON, LPE en enseignement, 82 spécialités en non précisé, 60 doubles relus (`docs/catalogue/b445/LECTURE-B445.md`) | la base du catalogue |
| Vague métiers (VM) | `feat/vague-metiers`, 98298404 et 6700988d (Claudette 1), partie de cd12b036 | salaires et marché du travail Onisep, 1 124 métiers lisibles | **base ET moteur VM ensemble** (`docs/metiers/vm/CONCEPTION-VM.md`, section 10 : l'ancien moteur lève KeyError `marche_travail_onisep` sur la base VM) |
| P1 art (34 diplômes du spectacle vivant) | à écrire | type neuf, touche `src/v2` (TYPES_P2, chaines_l4, libellés de metiers) | moteur assemblé ; glisse au train 2 s'il menace la date (Jarvis, 17/11) |

Non compris : P3 (4 campus étrangers, conception de jour, modèle B262).

## 2. Ordre

1. Branche d'intégration depuis `main`, nommée à l'assemblage. Jamais de réécriture de `feat/v2-milieu-des-etudes` ni de
   `feat/vague-metiers` (règle 14) : on fusionne, on ne rebase pas.
2. Fusion de `feat/v2-milieu-des-etudes`, puis de `feat/vague-metiers` (elle part de cd12b036, ancêtre commun).
3. Conflits attendus, tous de texte :
   - `src/api/v2.py` (`ATTENDU_V2W`) et `docs/prod/empreintes_attendues.json` : 9f1fa1bbf3d4 chez moi, a23a4d6d6272 chez
     Claudette 1. Je n'ai pas touché `src/v2` après cd12b036 (mesure du 17/11 : `git diff --name-only cd12b036 HEAD`
     sans `src/v2`) : c'est la branche de Claudette 1 qui fixe l'empreinte de `src/v2` assemblé. Dernière valeur
     annoncée (Jarvis, 17/11 vers 02h10) : 8d73faf56be6, relevée sur `git archive` de b3c7b172 (tête 29a03264, deux
     défauts corrigés dans `src/v2` après a23a4d6d6272). Supposé pour le code fusionné : à relever dessus (`git archive`
     puis le calcul de `src/api/v2.py`), jamais recopiée. Si P1 entre, elle change encore.
   - `docs/couverture/BACKLOG.md` : lignes ajoutées des deux côtés (B445 chez moi, B447 à B452 chez elle).
4. Construction de la base du train sur le code assemblé, catalogue 2026 :
   `session_catalogue --annee 2026`, puis A, B, B2 avec `ORIENTIA_CATALOGUE=2026 ORIENTIA_CATALOGUE_DIR=<dossier>`,
   puis C en deux temps. Premier plan, verrou `clairiere-lourd`, garde du disque, sorties hors de `data/processed/`.
   Durées mesurées le 17/11 sur secteur : session 5 s ; A 22 à 72 s, B 35 à 120 s, B2 40 à 77 s ; C 247 s sans
   contrôles, contrôles 98 s.
5. Geste T-DERIVE : la référence de dérive se réécrit (`--controler-seulement --ecrire-reference-derive`) seulement après
   lecture du diff des faits (7 922 à 8 003 faits hors référence le 17/11, tous attendus de la V2 et du catalogue : à
   vérifier par famille avant le geste).
6. Témoin sans catalogue : base de la branche assemblée sans `ORIENTIA_CATALOGUE` = base attendue table par table
   (`docs/v2/mesures/diff_bases.py`), pour prouver que le catalogue ne déborde pas.
7. Avant le train : banc rejoué (`superieur_avant`, sha 2367a55410da) et revue humaine de 20 fiches tirées au hasard
   (graine écrite, stratifiée par famille, sortie de `lire_fiche`, sources cliquables, lisible sur iPhone ; Matteo 15569).
   Une erreur trouvée : chercher toutes ses sœurs et ajouter le contrôle. Éclaireur payant sur la base du train : sur go.
8. Prod : go de Matteo relayé par Jarvis ; base, moteur et empreintes dans le même déploiement.

## 3. Pièges déjà rencontrés

- Une filière détaillée qui est aussi une mention de licence se fait ranger une seconde fois par
  `principal_supplementaire.csv` (CUPGE « Sciences et technologies », refus du 17/11) : la construction s'arrête,
  c'est voulu.
- Un double diplôme absent de `doubles_licences.csv` est rangé par la seule mention de sa fiche ; T-ECO-AFFICHAGE le voit
  quand E01 le met en éco-gestion (psup:50550, 17/11). Au catalogue 2027 : relancer `docs/catalogue/b445/doubles_2026.py`.
- La garde du disque coupe à 10 Go libres sur C: : une construction complète écrit environ 1 Go. Supprimer les bases à
  blanc après leur diff rend la place à C: sur cette machine (mesure de Jarvis du 11/11 et du 17/11).
- Deux agents se reprennent le verrou entre deux commandes : demander une fenêtre à Jarvis pour une C en deux temps.
- Échecs attendus de la suite du moteur sur la base V2, relevés par Claudette 1 (17/11, relayés par Jarvis) : comptes de
  formations (34 944 au lieu de 33 677), compte de la fiche du corpus (33 631), « autre » 2 712 au lieu de 1 626
  (+1 086 licences pro), T-DERIVE (dont `test_socle_debouches`). Ce sont des comptes à remettre à la base du train,
  pas des régressions : chacun se relève sur la base assemblée, avec l'empreinte de base attendue.
