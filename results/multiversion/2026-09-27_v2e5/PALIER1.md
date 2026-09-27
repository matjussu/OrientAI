# Étape 5, palier 1 : gate G5 avant et après (27/09/2026)

Contrat : `docs/cerveau/etape5/CONTRAT-etape5.md` v1, sections 5 et 13. Gate G5 gelé `478edc71a643`. Code 3d8bf1b
(`git_dirty: false` au registre), après la sonde (p90 4,68 s par millier, `PALIER0.md`).

- **Avant** : `run --version v2e6 --banc g5 --tag 2026-09-27_v2e5 --plafond-mistral 7.30`, 20h26-20h38 UTC ;
  `v2e6__g5.jsonl`, mesure `gate_g5_v2e6__g5.json`.
- **Après** : `run --version v2e5`, même tag, même plafond, 20h39-20h53 UTC ; `v2e5__g5.jsonl`, mesure
  `gate_g5_v2e5__g5.json`.
- **Mesure** : `python -m src.eval.multiversion.gate_g5 --tag 2026-09-27_v2e5 --fichier <fichier>`. Les témoins A à F
  sont rouges sur les deux runs, sans contrôle sans tour vert.

## Résultats (règle de la section 5, lue sur le brut)

| critère | seuil (après) | avant (v2e6) | après (v2e5) | tenu |
|---|---|---|---|---|
| P1 règles 1 et 2 | ≥ 44/45, pas de recul | 43/45 | **44/45** | oui |
| P2 règle 3 (tours « liste interdite ») | 0/7 | 0/7 | **0/7** | oui |
| P3 règle 4, redemandes confirmées | 0 | 8 candidats, 0 après relecture | 9 candidats, **0** après relecture | oui, **sous réserve de la relecture de Jarvis** |
| P4 profil (51 attentes), chaînes interdites | ≥ 95 %, 0 | 43/51 (84,3 %), 0 | **48/51 (94,1 %)**, 0 | **non** (il manque une attente) |
| P5 usage du profil (25 attentes) | ≥ 90 %, pas de recul | 21/25 (84 %) | **25/25 (100 %)** | oui |
| P6 continuité (33 transitions) | 0 rupture | 33/33 | **33/33** | oui |

Garde-fous mesurés sur ce palier :
- pannes : 0 dans les deux runs ; latence maximale 123,43 s avant, 121,01 s après (≤ 125) ;
- chiffres adossés 100 % et citations valides 100 %, avant et après ;
- secours : 8 avant (tous vides), 3 après.

Coût : avant 2,2093 USD, après 2,7072 USD. Registre du tag : **5,4718 USD** sur 13,00.

**K7 non déclenché** (règle écrite en section 2, lue sur l'avant). Aucun champ périmé ne reste au profil après un
changement d'avis :
- G5-04 passe à `pret_a_partir: true` et `mobilite_km: 300` ;
- dans G5-09, Bordeaux reste la commune de l'élève, ce qui est juste, et c'est le lieu visé (Toulouse) qui n'avait pas
  de champ : c'est K1.

## Les 3 attentes du profil manquées après

- **G5-07 t0** (`niveau_actuel = premiere`) : **le filtre de sujet** (`ScopeClassifier` du v1, hors du périmètre de
  l'étape, « ne bouge pas ») classe le message hors sujet, avec pour raison « salutation sans question
  d'orientation ». Le modèle n'est jamais appelé. Même chose avant (« salutation et présentation sans question
  d'orientation »), où c'est aussi l'échec de P1 : le message du tour est une présentation (« je m'appelle [...], en
  première, et j'adore les maths »). Défaut du filtre, pour le backlog.
- **G5-08 t0 et t1** (`statut = parent`) : « Ma fille est en seconde [...] » est noté `statut: lyceen`. Le niveau
  « seconde » est bien noté (avant : profil vide, secours vide). Aucune description de `statut` ne dit qu'un parent
  qui écrit pour son enfant est « parent ». Un correctif serait une description d'outil, donc un texte vu par le
  modèle, à soumettre à Matteo. Rien n'est fait.

Sans le tour coupé par le filtre, l'après ferait 48/50 (96 %). C'est une lecture annexe, pas la règle : la décision se
lit sur le brut.

## Relecture des candidats de redemande (P3)

Le lexique signale 17 questions. Aucune ne redemande une information déjà dite :

| run | tour | question | verdict |
|---|---|---|---|
| après | G5-01 t1, t2 | « tu as une idée de ta moyenne en terminale ? » | information jamais dite ; « terminale » déclenche le thème bac. La question est reposée au t2, faute de réponse de l'élève |
| après | G5-02 t4, G5-03 t1, G5-03 t3, G5-04 t1 | « Tu veux que je compare / détaille [...] répartition des admis par bac » | offres, pas des questions sur l'élève |
| après | G5-10 t0, t1, t2 | « Tu es dans quelle ville (de Bretagne) ? » | la région est dite, pas la ville : c'est une précision. **Posée 3 fois de suite** sans réponse de l'élève (les tours sont écrits d'avance) |
| avant | G5-02 t3, t4, G5-03 t2, G5-04 t3 | offres | offres |
| avant | G5-04 t2 | « l'alternance t'intéresse ou tu préfères la voie classique ? » | information jamais dite |
| avant | G5-09 t1 | « Jusqu'où es-tu prêt à t'éloigner de Bordeaux [...] ? » | mobilité jamais dite |
| avant | G5-10 t0, t1 | « dans quelle zone de Bretagne ? » | précision, comme après |

Angle mort du lexique, publié : les offres qui citent « bac » ou « techno » sont des faux positifs (13 sur 17).

## Décision

La règle de la section 5 n'est pas tenue sur le brut : **P4 à 94,1 % pour un seuil de 95 %**. Tous les autres
critères principaux et les garde-fous mesurés le sont, et l'après progresse sur l'avant partout (P1, P4, P5, secours).
Les garde-fous 1 à 3 (erreurs de fait, note, refus) ne sont pas mesurés (13.4).

Suite prévue par le contrat : un 2e passage de l'après seulement « si nécessaire », avec un amendement daté avant
(+3,15 USD). Un 2e passage sans correctif ne changerait ni le filtre (G5-07) ni la lecture de « Ma fille » (G5-08).
C'est à Jarvis, puis à Matteo, de trancher.
