# B310 : l'IFSI et le paramédical d'office ? Inventaire et recommandation (30/10)

Chantier vitesse, L3 (M1 couvre la réforme des études de santé et l'admission en kiné ; B310 demande s'il faut aussi
rendre d'office l'IFSI et le paramédical). Claudette 2, 0 USD, sans base. Mesures : `inventaire_b310.py` et
`inventaire_b310.txt` (branche `feat/verificateur-chiffres`, `docs/vitesse/lot3/mesures/`).

## 1. Le corpus, par métier (sections qui le nomment)

| Métier | Sections | Sources |
|---|---|---|
| infirmier (IFSI) | 10 | arrêté du diplôme d'État d'infirmier (consolidé 2026), réforme des études de santé, repères de Clairière, arrêté de 2015 |
| orthophoniste | 6 | arrêté orthophonie 2026, code de l'éducation, droits 2026-2027 |
| manipulateur radio | 4 | arrêté d'admission paramédicale 2020, code de l'éducation |
| ergothérapeute, psychomotricien, pédicure-podologue | 2 chacun | arrêté d'admission paramédicale 2020 |
| orthoptiste | 2 | droits 2026-2027 |
| audioprothésiste | 1 | droits 2026-2027 |
| diététicien | **0** | (BTS et BUT de Parcoursup : la fiche de formation suffit, pas de règle d'accès propre) |

Manque connu : les droits d'inscription du diplôme d'État d'infirmier (B307, reporté après le gel de la v2t, source à
relever à la main).

## 2. Les tours d'IFSI et de paramédical que M1 ne prend pas

23 tours (12 conversations : V-SAN-03, 04, 06, 08, 13, 14, 15, 19, 20). Ce que le modèle y va chercher et y cite :
- cherchées le plus souvent : la page Parcoursup sur l'examen des candidatures (sections 02 à 04), l'arrêté du diplôme
  d'État d'infirmier (01, 02, 11, 12), les bourses régionales (`clairiere-reperes-03`), PASS/LAS 04 ;
- citées le plus souvent : Parcoursup examen des candidatures (04 cinq fois, 02 trois fois), arrêté infirmier (02 trois
  fois, 05 deux fois), bourses régionales (trois fois).

## 3. Ce que rendraient des requêtes fixes (lexical, 30/10)

- « admission en IFSI, Parcoursup, examen des candidatures, diplôme d'État d'infirmier » : arrêté infirmier 12, 05, 01,
  09 (3 849 caractères). **Une seule** de ces sections (05) fait partie de celles que le modèle cite ; la page Parcoursup
  qu'il cite le plus n'y est pas.
- « admission dans les instituts paramédicaux (ergothérapie, psychomotricité, manipulateur, pédicurie) » : arrêté
  d'admission paramédicale 2020 (01, 05), arrêté de 2015, code de l'éducation (4 561 caractères).

## 4. Recommandation : ne pas étendre M1 maintenant

- Le savoir hors données mesuré dans ces tours porte surtout sur les **frais** (9 tirages, section 9 du rapport de
  phase 0), que le corpus ne couvre pas (B307), et sur la procédure Parcoursup, que le modèle trouve et cite déjà.
- Une requête fixe rendrait d'office des sections que le modèle ne cite pas (1 sur 4 pour l'IFSI) : environ 1 200 jetons
  ajoutés à chaque appel de 23 tours, pour un gain de délibération non établi.
- À revoir : (a) quand B307 aura donné les sections de frais (les frais d'office seraient alors le vrai gain) ; (b) à
  l'éclaireur de L3, en lisant si les tours d'IFSI et de paramédical montrent encore un rappel de mémoire au 1er appel.
