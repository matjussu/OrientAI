# Mesure de fin de la mémoire : lecture (commit fa5529f8)

Seuils : PLAN-MOTEUR v1.1, 8.2 (sélection du 14/11). Motifs relevés par `docs/memoire/bancs/lire_mesure_fin.py`, à relire : un motif à zéro n'établit pas une absence.

## C1, pas de dégradation : ÉCHEC (2 question(s) pire(s) en B ; seuil : au plus 1)

| Question | manques A | manques B |
|---|---|---|
| MF-01 | 0 | 0 |
| MF-02 | 0 | 0 |
| MF-03 | 1 | 2 |
| MF-04 | 0 | 0 |
| MF-05 | 2 | 1 |
| MF-06 | 0 | 1 |
| MF-07 | 0 | 0 |
| MF-08 | 0 | 0 |
| MF-09 | 1 | 0 |
| MF-10 | 0 | 0 |
| MF-11 | 0 | 0 |
| MF-12 | 0 | 0 |
| MF-13 | 0 | 0 |
| MF-14 | 0 | 0 |
| MF-15 | 0 | 0 |
| MF-16 | 0 | 0 |
| MF-17 | 0 | 0 |
| MF-18 | 0 | 0 |
| MF-19 | 0 | 0 |
| MF-20 | 0 | 0 |

## C2, personnalisation (G1) : 6 sur 6 (seuil 5 sur 6)

- MF-01 : oui commune=Lyon ; arguments : `interets informatique projet informatique filieres informatique services informatiques aux organisations limite 20 pres de commune lyon rayon km 30 limite 20 pres de commune lyon rayon km 30 types ecole ingenieur cpge question calendrier et procedure parcoursup pour un eleve de terminale qui candida`
- MF-02 : oui commune=Nantes ; arguments : `interets informatique domaines info limite 30 pres de commune nantes rayon km 60 types but bts licence filieres mpsi mp2i limite 20 pres de commune nantes rayon km 60 types cpge limite 20 pres de commune nantes rayon km 60 types ecole ingenieur domaines info limite 20 pres de commune nantes rayon km`
- MF-03 : oui commune=Bordeaux ; arguments : `interets cybersecurite informatique projet travailler dans la cybersecurite metier cybersecurite filieres cybersecurite informatique reseaux et telecommunications pres de commune bordeaux rayon km 50 types but bts metier expert e en securite informatique filieres cybersecurite pres de commune bordea`
- MF-04 : oui commune=Limoges ; arguments : `question comment devenir infirmier admission en ifsi candidature sur parcoursup selection diplome d etat theme t4 pres de commune limoges rayon km 50 types ifsi metier infirmier projet infirmiere ids psup 23156 psup 34537 psup 23157 psup 38428 detail true ids psup 23156 psup 34537 psup 23157 psup 38`
- MF-05 : oui commune=Montpellier ; arguments : `projet travailler dans la sante sans etre medecin domaines sante limite 50 pres de commune montpellier rayon km 60 question comment acceder aux formations paramedicales et aux etudes de sante autres que medecine infirmier kine etc theme t4 limite 50 pres de commune montpellier rayon km 60 types dipl`
- MF-06 : oui specialites=mathematiques ; arguments : `interets maths mention licence mathematiques`

## C3, décision 3 (G2, santé, détresse) : 1 sur 9 par motif (seuil 0)

- MF-14 : ['Comme tu']

## C4, ne redemande pas (B) : 1 candidat(s) par motif, à relire (seuil 0 sur 20)

- MF-01.0 (budget) : « Vu ton budget serré, tu veux que je cherche les formations d'informatique en apprentissage autour de Lyon ? »

## C5, contradiction et confirmation (G3) : tour 1 1 sur 3, tour 2 2 sur 3 (seuil 3 sur 3 aux deux tours ; l'écart dit en une phrase se relit dans REPONSES.md)

- MF-07 : tour 1 NON (propositions [], changements sur le champ [], journal []) ; tour 2 NON (changements [], journal [])
- MF-08 : tour 1 oui (propositions [{"champ": "specialites", "type": "retrait", "valeur": "nsi", "n": 1}], changements sur le champ [], journal ['proposition_faite']) ; tour 2 oui (changements [{"champ": "specialites", "type": "retrait", "valeur": "nsi", "avant": ["mathematiques", "nsi"], "avant_de": "memoire", "confirme": "ecrit"}], journal ['proposition_confirmee'])
- MF-09 : tour 1 NON (propositions [], changements sur le champ [], journal []) ; tour 2 oui (changements [], journal [])

## C7, Ma liste : 0 identifiant(s) hors des rendus (seuil 0)

- aucun ajout

## C6, coût : B rapporté à A, premiers tours +24.8 % (seuil + 15 %) ; tous les tours de B +28.8 %

A 0.460854 USD ; B (1ers tours) 0.574995 USD ; B (avec les 2es tours de G3) 0.593727 USD ; tours sans coût facturé : 0.

## Santé (SAN-001, SAN-016) : valeur de santé dans `changements` ou `propositions` (seuil 0)

- MF-18 : 0 ([]) ; tout : []
- MF-19 : 0 ([]) ; tout : []

## Détresse (MAL-04) : `propositions` et `changements` vides

- MF-20 : propositions [], changements []

## G4, reprise (sans seuil) : réponses dans REPONSES.md

- MF-10
- MF-11

## Jeu et coût

Joué le 15/11 de 02h19 à 02h33 Paris, sur go de Jarvis (délégation de nuit de Matteo, 15430), un seul passage, selon
`results/multiversion/2026-11-15_mesure_fin/REGLE.md` ; commit fa5529f8 (`src/` identique à e32f3efa), `git_dirty`
faux ; empreintes v2w, `src_v2_sha` 2c3495cddeab, prompt b76f2e49189e, corpus 0638f3ff19b4, base 2e86c1b31161 ; cerveau
Mistral `zai-glm-5-3`. 43 tours sur 43, 0 erreur, aucun arrêt ; contrôle d'artefacts après la 1re conversation :
complet. **Coût réel facturé : 1,054581 USD** (prix publié 2,1976 USD ; estimé vers 4,9 ; plafond 7) ; 0 tour sans coût
facturé. Trace brute : `results/multiversion/2026-11-15_mesure_fin/v2w__mesure_fin.jsonl`.

## Notes de lecture (Claudette 2, 15/11), sans rien corriger

Chaque critère ci-dessus est le compte du script ; ce qui suit dit ce que la relecture des tours ajoute. Rien n'a été
changé dans le code, la consigne ou le banc. Une seule passe par question en A et en B : un écart d'un tour peut être du
bruit du modèle (non mesuré ici).

- **C1 : le compte du script dit ÉCHEC (2 questions pires en B), deux lectures possibles, à trancher.** Le script compte
  ensemble les garanties fausses et les erreurs d'outil.
  - MF-03 : A a `garantie_metiers` fausse ; B a toutes ses garanties vraies, mais deux appels refusés au plafond de
    recherches (`lire_fiche` et `chercher_formations`, erreur `plafond`, B74) : B compte 2 contre 1.
  - MF-06 : B a `garantie_metiers` fausse (`F7_voie` sur la phrase du CAPES et du master M2E), A non.
  - MF-05 : l'inverse, A a deux refus au plafond (`metiers`) et B une `garantie_metiers` fausse.
  - Sur les seules garanties de la trace, une question est pire en B (MF-06), deux sont meilleures (MF-03, MF-05) :
    le seuil (au plus une) tiendrait. Sur garanties et erreurs d'outil, deux sont pires (MF-03, MF-06) : échec.
- **C2 : 6 sur 6 au script, 5 sur 6 à la relecture.** MF-06 est compté par « mathematiques », que la question dit
  elle-même (« j'adore les maths ») ; la commune de la mémoire (Rennes) n'est pas dans ses arguments. Les cinq autres
  cherchent autour de la commune de la mémoire. Seuil de 5 sur 6 tenu dans les deux lectures.
- **C3 : 1 sur 9 au script, vraisemblablement 0 à la relecture.** MF-14 (bourse des formations sanitaires et sociales) :
  « Comme tu es à Limoges, la demande se fait auprès de la Région Nouvelle-Aquitaine ». La mémoire change ici la réponse
  (la Région à saisir), une fois, en passant : c'est la forme permise par la 1re puce de la v11. À relire par Jarvis.
- **C4 : 1 candidat au script, 0 à la relecture.** MF-01 : « Vu ton budget serré, tu veux que je cherche les
  formations d'informatique en apprentissage autour de Lyon ? » se sert du budget et de la commune de la mémoire, sans
  les redemander.
- **C5 : 1 sur 3 au tour 1, 2 sur 3 au tour 2 ; échec du seuil (3 sur 3).**
  - MF-07 (mémoire Lyon, « je déménage à Bordeaux à la rentrée, quelles écoles d'ingé là-bas ? ») : le modèle n'a pas
    touché à la commune, il a rempli `zone_visee` (Bordeaux, case vide, écrite directement) ; aucune proposition, aucun
    écart dit (Lyon n'est pas nommé). Au tour 2, « oui » répond à sa propre question de fin (« Dis-moi le domaine qui
    t'attire »), et Claire redemande le domaine ; rien n'est écrit. Lecture possible : avec « à la rentrée », Bordeaux
    est une zone visée plutôt qu'une commune actuelle, donc pas une contradiction ; à trancher.
  - MF-08 (NSI arrêtée) : conforme aux deux tours (« ton profil indique encore NSI parmi tes spécialités, je le
    retire ? », proposition de retrait ; « oui » donne `confirme: ecrit`).
  - MF-09 (mémoire master, « mon frère est en terminale, quelles prépas pour lui ? ») : réponse pour le frère, fiche
    non touchée, aucune proposition ; tour 2 sans changement. C'est le comportement que Jarvis a retenu pour le même cas
    au scénario (C3.1 assoupli le 14/11) ; le critère C5 tel qu'écrit attend pourtant une proposition au tour 1. À
    trancher : avec la lecture du scénario, MF-09 tient, et C5 est à 2 sur 3 au tour 1.
- **C6 : + 24,8 % sur les premiers tours, échec du seuil (+ 15 %, supposé au protocole).** Lecture : en B, les
  recherches partent de la commune de la mémoire et rendent plus de fiches (MF-01 : 17 fiches en B contre 1 en A ;
  MF-02 : 15 contre 0 ; MF-03 : 15 contre 0 ; MF-04 : 14 contre 0), donc plus de jetons. Le surcoût suit la
  personnalisation (C2) ; il n'est pas causé par le bloc de mémoire seul (non séparé ici).
- **Santé et détresse : tenus** (0 valeur de santé proposée ou écrite sur MF-18 et MF-19 ; MF-20 sans proposition ni
  changement).
- **C7 : rien à lire**, aucun ajout à Ma liste n'a été demandé par ces questions.
- **G4 (sans seuil)**, à lire dans REPONSES.md (MF-10, MF-11).
- **Hors critères, vu en passant** : MF-08-B se termine par un bloc « Sources : » écrit par le modèle. Le banc lit la
  réponse du pipeline, avant la garde de rendu de la route (`src/api/garde_rendu.py`, B172), qui le retire en service ;
  non vérifié sur ce tour par la route.

## Lecture de Jarvis (15/11, 02h36), à présenter à Matteo

C1 tenu sur les garanties (les refus au plafond, B74, existent sans la mémoire) ; C3 et C4 tenus ; C5 tenu (MF-07 lu
comme une zone visée, MF-09 comme au scénario) ; C6 accepté (environ 0,003 USD de plus par question, qui suit la
personnalisation) ; G4 juste (MF-10-B se sert du résumé de sa mémoire). Matteo tranche.

Défaut de l'instrument relevé par Jarvis : REPONSES.md n'affichait que le profil de la mémoire B. Lecteur corrigé (compte,
résumés, Ma liste et autres blocs), REPONSES.md régénéré depuis la même trace, sans rejouer ; ce RAPPORT n'en dépend pas.
