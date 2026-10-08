# Correctif de la règle B17 et mini rebanc M3/M5 : rapport brut (08/10/2026)

- Go de Matteo 11887. Critère commité avant le code : `docs/couverture/b16_b17/CRITERE-correctif-b17.md` (cd21b39a).
- Code : 329a12a1. Rejeu et empreinte : a28cbcb7.
- Relecture de Jarvis à suivre.

## Verdict

| # | Mesure | Verdict |
|---|---|---|
| R1 | code d'avant : 9 brouillons relevés sur 17, les 9 du rebanc, mêmes nombres de chiffres | tenu |
| R2 | code corrigé : **1 sur 9** | **non tenu à la lettre** (voir ci-dessous) |
| R3 | introduction sans SN relevée (2 chiffres) | tenu |
| R5 | levier `predecesseur_contexte_ligne` : 9 sur 9 | tenu |
| R6 | 107 tests ciblés verts ; suite réseau coupé : 4367 réussis, 1 échec, le test du canary de prod (`ATTENDU` contre `empreintes_attendues.json`, attendu jusqu'à la prod) | tenu hors empreintes |
| M-A | réécritures à tort, au sens écrit (SN nommé dans la ligne, l'introduction ou le paragraphe) : 0 | tenu à la lettre ; voir 2 |
| M-B | retraits : **1** (P2 M5.1) | **non tenu** |
| M-C | C3 et C4 dans les réponses rendues : 0 | tenu |
| M-D | 9 tours sur 9, 0 erreur, 0 arrêt de garde ; empreinte `8ee248988c25` / `943d7a1d9d2d` / `733f41e451a5` ; 0,2764 USD facturés (0,1027 / 0,1053 / 0,0684), plafond 0,40 | tenu |

**R2 NON TENU à la lettre (1 sur 9). Relevé jugé juste après lecture par Jarvis.** Le brouillon 1 de P2 M3.2 contient
un tableau « **Comparaison avec l'option A du même lycée** » dont les colonnes portent les intitulés des options du
CIEL (« Option B (électronique et réseaux) », alors que le SN B est « électronique et communications »). Le SN n'est
nommé que dans la section d'avant. Lu seul, le tableau donne ces taux au CIEL.

## 1. Rejeu hors ligne

`docs/couverture/b16_b17/mesures/rejeu_b17.py`, base `943d7a1d9d2d`, sur `git archive`. Sorties :
- `rejeu_b17_avant_b4b5cbba.json` : 9 relevés ;
- `rejeu_b17_apres.json` : 1 relevé, et le témoin relevé ;
- `rejeu_b17_levier.json` : 9 relevés.

Le brouillon 2 de P2 M3.2, qui avait entraîné le retrait au rebanc, n'est plus relevé.

## 2. Mini rebanc : la règle se déclenche encore sur 6 tours

Relevés de la règle du prédécesseur, par brouillon. Le contexte lu est celui de `_contexte_predecesseur`.

| Tour | Phrase relevée | Où le SN est nommé | Suite |
|---|---|---|---|
| P1 M3.1, br. 1 | liste « Voici ce que disent les chiffres d'insertion pour cette formation : » | seulement au paragraphe suivant (« ces chiffres portent sur le BTS Systèmes numériques ») | réécrite |
| P3 M3.1, br. 1 | liste sous « **L'insertion publiée pour ce lycée** (InserJeunes, [...]) : » | seulement plus bas | réécrite |
| P3 M3.2, br. 1 | « **Comparé à l'option A du même lycée** [...] (61 %, contre 47 % pour l'option A) » | paragraphe précédent | réécrite |
| P2 M3.1, br. 1 | « Concrètement : environ un diplômé sur deux [...] (45 %) » | dans la liste juste au-dessus | réécrite |
| P2 M3.2, br. 1 | « Concrètement : [...] 61 % à 12 mois. Seuls 28 % [...] » | dans la liste juste au-dessus | réécrite |
| P2 M5.1, br. 2 | « Donc oui, il y a de l'emploi : le taux d'emploi à 12 mois atteint 59 % pour l'option A et 64 % pour l'option B [...] » | dans la phrase d'introduction de la liste juste au-dessus, sous le même titre « ## L'emploi après » | **retirée** (le brouillon 1 avait été réécrit pour un chiffre non adossé) |

**Lecture** :
- **Justes à la lecture** : les trois premières lignes. Le chiffre est présenté pour la formation (le CIEL) avant
  que le SN ne soit nommé.
- **Les trois dernières**, au sens écrit de M-A, ne sont pas à tort, puisque le SN n'est pas dans leur paragraphe. Un
  lecteur les rattache pourtant au SN nommé juste au-dessus. Ce sont des paragraphes de commentaire (« Concrètement »,
  « Donc oui ») qui suivent la liste. La portée « paragraphe » est plus étroite que la portée de lecture, la section
  sous un même titre.
- **Le retrait de P2 M5.1** a enlevé une phrase juste, d'où M-B non tenu.

**Forme** : les réécritures recopient toujours le libellé de l'outil (P3 M3.2 le cite entre guillemets, chiffre par
chiffre). Le message de réécriture de `mal_nommes` montre ce libellé (« 47 % = « Insertion, taux d'emploi à 12 mois
(InserJeunes, [...]) » »), et le modèle le reprend.

## 3. Options, à décider (rien de codé)

1. **Portée = section** : du titre précédent au suivant, ou du dernier paragraphe qui nomme le SN au prochain titre.
   Les 3 relevés à tort à la lecture disparaîtraient, et le retrait de P2 M5.1 aussi. Ce qui reste à mesurer : une
   section qui parle du CIEL puis du SN laisserait passer un chiffre CIEL écrit avant le nom du SN.
2. **Relever sans retirer** : garder la réécriture et ne jamais retirer une phrase pour cette portée. Le défaut restant
   ne ferait plus perdre de texte juste, mais le chiffre mal nommé, s'il l'est vraiment, resterait.
3. **Message de réécriture** : ne pas montrer le libellé de l'outil pour cette portée, seulement la consigne (« nomme
   le BTS SN »). C'est une question de forme, qui ne change pas ce qui est relevé.

## 4. Traces

- Archives : `reponses_rebanc_b17corr_v2i_passe{1,2,3}.json`, `jouer_b17corr.log`.
- Rejeu : `docs/couverture/b16_b17/mesures/rejeu_b17_*.json`.
