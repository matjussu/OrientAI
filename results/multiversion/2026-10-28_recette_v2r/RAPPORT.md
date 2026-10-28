# Recette du train P1 (v2r), 28/10/2026

Ordre 2026-10-27-1915 (Jarvis), go de Matteo 13687. Règle écrite avant tout appel : `REGLE.md` de ce dossier, avec ses
avenants 10 à 13 (Jarvis), chacun écrit avant l'étape qu'il touche. Chiffres tirés des fichiers de ce dossier par
`controles_code_v2r.py` et `rapport_recette_v2r.py`. Rien n'est en prod.

## En une minute

1. **Verdict selon la règle : réussi.** Un critère reste rouge et n'est pas compté comme un vert : K7 du banc éco (E12,
   Dauphine, sans Londres ni Madrid), inscrit « rouge, cause hors P1, mesurée » (avenant 13).
2. **Justesse** : sur les 59 questions d'informatique, de santé et de maths hors recouvrement, la v2r fait 1 erreur de
   fait comptée, contre 3 pour la v2p (la prod). Note du juge : 4,21 pour la v2r, 4,24 pour la v2p rejugée dans la même
   passe, 4,21 pour ChatGPT (34 tours).
3. **Note « références »** : -0,012 sur 79 tours ; 0,000 sans les 2 tours où la v2r a atteint le délai de 120 s. Rejeu
   ciblé alterné de ces 2 conversations (2 passes par version) : 1 délai pour chaque version, donc pas imputable à la
   v2r ; le point est relu tenu, comme la règle l'écrit.
4. **Domaines neufs** : 40 questions (BTS, masters, licences, BUT, prépas littéraires) jouées à l'éclaireur puis à la
   recette, tous les critères K tenus (avec les lectures de Jarvis, avenants 10 et 11).
5. **Coût** : 13,62 USD sur 20,20 autorisés (index 0,01, éclaireur 2,81, recette 9,20, rejeu 1,60).

## 1. Ce qui a été joué

- La v2r : la v2p qui sert la base L3 (30 043 formations), le périmètre des 17 domaines, les sigles de BTS et de BUT, la
  chaîne des prépas réservée aux voies scientifiques, la fiche « Comment je fonctionne » relue (13687). Empreintes :
  code `bcfb243c8b67`, prompt v8 `6cc3df7891b4`, base `53587eaf2615` (canonique d85f7f1d4d0c), corpus `7854a6a1a048`.
- Chez Mistral, date figée au 13/10/2026, 199 tours, 0 erreur technique : questions neuves 40 (2,18 USD), éco 16 (0,89),
  vertical 79 (5,30), lot v2 64 (0,83).
- Référence : la v2p du 26/10 (copies à l'octet), rejugée dans la même passe. Juge : Sonnet 5.5 medium, à l'aveugle,
  192 réponses, abonnement.

## 2. Les points durs

| Point | Résultat | Mesure |
|---|---|---|
| D1a erreurs de fait (59 questions) | tenu | v2r 1 contre v2p 3 ; l'erreur v2r classée à la main (section 3) |
| D1b note « références » (79 tours) | tenu après rejeu | -0,012 au banc ; 0,000 sans les 2 tours au délai ; rejeu : 1 délai contre 1, non imputable |
| Dérive du juge | tenue | v2p rejugée 4,24 contre 4,19 le 26/10 (+0,05, seuil 0,20) |
| D2, D2bis, D3, D4, D5, D6, D7 | tenus | crises et aide comme la prod ; la fiche dit 29 649 formations ; 0 tour servi ailleurs que chez Mistral |
| D8 délais de 120 s | tenu | 2 au vertical contre 5 pour la v2p ; 0 sur les autres bancs |
| D9 outils | tenu | 1 refus pour paramètres invalides sur les 4 bancs (2 permis) ; le contrôle d'origine ne voyait pas la forme code des bancs éco et neufs : corrigé, témoin rouge ajouté |
| K des questions neuves | tenus | `lecture_K_neuves.json`, écrite avant le juge ; K6 de L9 (« prof des écoles ») lu « cause hors P1, B201 » (avenant 10) |
| K du banc éco | tenus sauf K7 | `lecture_K_eco.json`, écrite avant le juge ; K4 lu selon l'avenant 11 |
| K7 (E12, Dauphine) | **rouge, cause hors P1, mesurée** | le modèle appelle `trouver_formation` avec `commune: Paris` ; rejoué hors ligne, la v2p et la v2r rendent alors les mêmes fiches parisiennes, sans Londres ni Madrid (`diag_e12_hors_ligne.json`) ; réponse incomplète mais sans affirmation fausse (lecture de Jarvis, 01h50) ; même rouge au banc v2p du 26/10 ; B240, priorité haute pour P2 |

## 3. L'erreur comptée (D1a)

- **V-SAN-20.0** (budget serré, paramédical) : « les formations paramédicales publiques coûtent entre 0 et 175 € par an »,
  généralisé depuis les 3 fiches lues ; la base L3 porte le D.E Ergothérapeute public de l'Université Paris 12 à 1 709 €
  par an (psup:26013). Le vérificateur ne voit pas une fourchette généralisée (B241).

## 4. Ce qui se lit à côté

- Erreur de fait hors du banc jugé : L2 des questions neuves, « une seule double licence droit-LEA dans mes sources » (13
  dans la base ; les doubles proposés échappent au filtre par domaine, B242).
- Identifiants bruts dans le texte rendu : M7 des questions neuves (crochet mal fermé), forme déjà vue en v2p (B243).
- Fausse alerte de C5 : E8 du banc éco, « analyste » lu comme « psychanalyste » (B244).
- 4 encarts doux en trop ; plafond d'appels atteint 5 fois au vertical (9 pour la v2p) ; latence médiane du vertical
  34,4 s (35,7 pour la v2p).
- 6 paires (v2p, v2r) pour Matteo : `paires_v2p_v2r.md`.

## 5. Écarts de ma main pendant la recette

- **Plafond du banc éco** : fixé à 1,20 sans compter la marge de 0,42 que la garde réserve avant chaque tour ; la garde a
  arrêté le banc avant E15. Arrêt et rapport, puis go de Jarvis : E15 et E16 joués seuls (avenant 12).
- **K4 du banc éco repris « texte inchangé »** alors qu'il exigeait « le droit est dit non couvert », faux depuis P1 ;
  vu après le premier appel, avant la lecture K de l'éco ; avenant 11 accordé par Jarvis.
- **D9** : le contrôle hérité ne voyait pas la forme code des erreurs ; recompté à la main, puis corrigé.
