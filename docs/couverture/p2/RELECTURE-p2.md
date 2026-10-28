# Relecture groupée du train P2, pour Matteo

Une séance, cinq sections. Réponds section par section : « ok » (toutes les recos) ou les lignes à changer. Rien de ce qui suit n'est montré à un élève avant ta réponse ; elle est recopiée dans les tables avec son numéro. Détail : `relecture/*.csv`.

## 1. Les 459 fiches dehors entrent (B263, 13712 section 3)

Par spécialité : les groupes NSF des fiches RNCP de même intitulé (mesure du lot L4). Un seul domaine d'affichage : reco ce domaine. Plusieurs : à trancher. Aucune fiche RNCP (dont toutes les FCIL) : « domaine non précisé ».

| reco | fiches |
|---|---|
| domaine non précisé | 240 |
| à trancher | 100 |
| Sciences de la vie | 43 |
| Économie et gestion | 31 |
| Sciences de l'ingénieur | 25 |
| Lettres, langues et communication | 17 |
| Sciences humaines | 2 |
| Sport | 1 |

« Domaine non précisé » : la fiche entre dans la base, se trouve par son nom, son type et son lieu, jamais par un filtre de domaine ; la phrase de périmètre le dit (« certaines formations n'ont pas de domaine renseigné »). Question : d'accord pour ce mécanisme ? Sinon, ces fiches restent dehors.

Réponse : ok / lignes à changer (dire le domaine).

## 2. Métiers des formations spécifiques (B225)

La formation Onisep de chaque filière : par le libellé pour un diplôme national (la filière nomme le diplôme), par l'établissement (même UAI) pour un diplôme d'école. Les métiers viennent de la fiche Onisep de la formation, R1 appliquée à la recopie (métiers d'accès inférieur à bac + 2 rejetés, comme en 13645). Cas à regarder : un titre professionnel lu sur une formation propre à une école (« assistant de direction (Pigier) »).

| type | reco | fiches |
|---|---|---|
| autre | aucun métier relié (dit) | 367 |
| autre | valider | 486 |
| bpjeps | aucun métier relié (dit) | 147 |
| dejeps | valider | 3 |
| deust | aucun métier relié (dit) | 2 |
| deust | valider | 100 |
| dn_made | valider | 329 |
| dna | valider, toutes les options listées, aucune choisie | 57 |
| ecole_art | aucun métier relié (dit) | 36 |
| ecole_ingenieur | aucun métier relié (dit) | 545 |
| efts | valider | 450 |
| iep | aucun métier relié (dit) | 23 |
| iep | valider | 23 |
| titre_pro | aucun métier relié (dit) | 338 |
| titre_pro | valider | 71 |

Réponse : ok / lignes à changer.

## 3. Insertion des doubles de L3, lien par lien (B217, 13693 b) : 164 liens

| classe | liens |
|---|---|
| double licence | 95 |
| double diplôme, second diplôme non nommé | 43 |
| licence et DU (un diplôme national) | 26 |

Reco : valider les licences avec un DU nommé (le diplôme national est la licence de la ligne InserSup) ; garder cachés les doubles licences et les doubles diplômes dont le second n'est pas nommé. Liste complète dans le CSV.

Réponse : ok / lignes à changer.

## 4. Professeur des écoles (B201)

Voie posée sur le modèle du CAPES (11546), sur deux pages officielles de devenirenseignant.gouv.fr relevées le 28/10 :

| ligne | de | vers | extrait |
|---|---|---|---|
| L9 | *masters_meef_1er_degre | etape:crpe_externe | Le concours à bac+5 continue d’être organisé pendant les deux années de montée en charge de la réforme, afin de permettre aux étudiants en cours de master et de préparation de s’y présenter. |
| L10 | etape:crpe_externe | met:MET.557 | Comment devenir professeur des écoles ? En réussissant un concours |
| F20 | etape:crpe_externe | etape_condition_acces | Depuis la session 2026, le concours externe de recrutement de professeur des écoles (CRPE) est accessible à bac+3. |
| F21 | etape:crpe_externe | etape_transition | Le concours à bac+5 continue d’être organisé pendant les deux années de montée en charge de la réforme, afin de permettre aux étudiants en cours de master et de préparation de s’y présenter. |

Question : relier aussi les licences au CRPE (« toutes les licences permettent de s'inscrire ») ? Option A (reco de Jarvis) : non, la règle vit dans la fiche du concours, rendue quand on parle de professeur des écoles ; option B : oui, le métier s'ajoute à chaque licence de la base.

Réponse : ok (A) / B.

## 5. Phrase de périmètre des écoles spécifiques (B235)

Aujourd'hui (13687) : « Les écoles spécifiques (art, architecture, et d'autres écoles post-bac) ne sont pas encore toutes dans tes sources. » La retirer rendrait le périmètre faux : 0 école d'architecture dans la base (mesure du 28/10), et 394 fiches « autres » encore dehors (mises à niveau, CPES, DU, CMI). Proposition : « Les écoles d'architecture et certaines formations post-bac d'établissement (mises à niveau, diplômes d'université) ne sont pas encore dans tes sources. »

Réponse : ok / autre texte.
