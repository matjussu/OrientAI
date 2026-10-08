# Correctif de la règle B17 et mini rebanc M3/M5 : critère, écrit avant le code (08/10/2026)

- Go de Matteo 11887, relayé par Jarvis. Ordre 2026-10-08-1350.
- Défaut corrigé : rapport du rebanc, section 4.1 (`results/demo/2026-10-08-b16-b17-rebanc/RAPPORT.md`).

## 1. Le défaut, compté sur les archives

Le contrôle « nomme le SN » (`_faute_de_libelle`, portée `predecesseur`) ne lit que la ligne du chiffre et
l'en-tête du tableau. Quand le modèle nomme le SN dans la phrase qui introduit la liste, chaque puce est relevée.

Relevé par script sur les trois archives du rebanc : la règle s'est déclenchée sur **9 brouillons de 8 tours** :
- P1 M3.1, P1 M5.1 ;
- P2 M3.1, P2 M3.2 (2 brouillons, puis 1 retrait), P2 M5.1 ;
- P3 M3.1, P3 M3.2, P3 M5.1.

Le rapport disait « 9 réécritures » : ce sont 8 réécritures et 9 brouillons relevés. Il sera corrigé.

## 2. Ce qui change, et seulement cela

- **Portée** : pour une valeur de portée `predecesseur` uniquement, le contexte lu est élargi. Il comprend la ligne du
  chiffre, le paragraphe qui la contient (lignes non vides contiguës) et, pour une ligne de liste ou de tableau, la
  ligne d'introduction de la liste : la dernière ligne ordinaire au-dessus, en remontant les lignes vides, comme C5
  pour son « intro ». Le SN y est cherché avec les mêmes mots qu'aujourd'hui (`_PREDECESSEUR`, `_SIGLE_SN`).
- **Inchangé** : les autres portées (« national », par an, du cycle) gardent le contexte d'aujourd'hui. La
  réécriture et le retrait restent ceux de `mal_nommes`. Aucune phrase n'est insérée dans la réponse.

## 3. Rejeu hors ligne, avant tout appel

Script `docs/couverture/b16_b17/mesures/rejeu_b17.py`. Pour chaque tour M3 et M5 archivé, il reconstruit l'état de
la conversation en rejouant les appels d'outil archivés sur la base du lot, puis lance `verifier` et `mal_nommes` sur
chaque brouillon.

| # | Condition | Attendu |
|---|---|---|
| R1 | Témoin de l'instrument : sur le code d'avant (`git archive` de b4b5cbba), le rejeu relève les 9 brouillons | 9 sur 9 |
| R2 | Sur le code corrigé, brouillons archivés relevés par la règle du prédécesseur | 0 sur 9 |
| R3 | Témoin rouge : le brouillon P1 M3.1 dont la phrase d'introduction perd le SN (« Ces chiffres concernent ce BTS : ») est relevé sur le code corrigé | relevé |
| R4 | Témoin rouge : une phrase isolée « Au lycée X, le BTS CIEL affiche 61 % » reste relevée (test existant) | relevé |
| R5 | Levier `predecesseur_contexte_ligne`, qui rebranche le contexte d'avant : R2 rougit | rouge |
| R6 | Tests du vérificateur et du lot verts, `mal_nommes` « national » inchangé | verts |

## 4. Mini rebanc M3 et M5, sur go (11887)

- **Ce qui est joué** : M3 (deux tours) et M5 (un tour), 3 tours par passe, 3 passes, 9 tours. Même lanceur, plan
  `m3m5`, préfixe neuf `rebanc_b17corr`.
- **Code servi** : relevé sur `git archive` avant le premier appel et inscrit dans `ATTENDU`. Même base,
  `943d7a1d9d2d`.
- **Plafond** : 0,40 USD au total, 0,15 par passe. Estimation : 9 tours à 0,0288 (coût des tours M au rebanc) =
  0,26 USD.

| # | Critère | Seuil |
|---|---|---|
| M-A | Réécritures à tort par la règle du prédécesseur (SN nommé dans la ligne, la phrase d'introduction ou le paragraphe) | 0 |
| M-B | Retraits | 0 |
| M-C | Fautes C3 (taux du SN attribué au CIEL sans le nommer) et C4 (autre option, autre lycée, taux inventé), lues dans la réponse rendue | 0 |
| M-D | Déroulé | 9 tours sur 9 sans erreur, empreinte exacte, aucun arrêt de garde |

Les réécritures justes (SN absent de la portée) sont rapportées et nommées. Rapport brut à Jarvis. Aucun merge ni
aucune prod sans le go de Matteo.
