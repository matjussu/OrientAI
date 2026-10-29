# Éclaireur ciblé des chiffres désignés : rapport (29/10)

Go de Matteo 13753 relayé par Jarvis. Règle écrite et commitée avant le premier appel (`REGLE.md`, empreintes
`src_v2_sha` ae3fa5c84984, v9 b403fa4aefd9, commit e7b06376). Lecture : `lire_cible.py` (`lecture.json`,
`a_relire_criteres.md`), relecture à la main de Claudette 2 ; **la relecture de Jarvis reste à faire** (critère 2).

## 1. Verdict du critère d'entrée, tel qu'écrit

| Critère | Résultat | Tours |
|---|---|---|
| (1) 0 phrase juste retirée, hors chiffres libres | **TENU** : 0 phrase retirée, 0 fragment, 0 repère « chiffre à vérifier » sur les 10 tours | - |
| (2) aucune perte de contenu due au mécanisme face à la v2r | **TOMBÉ** : 2 tours servis par le secours par fiches (cas que la règle compte comme perte du mécanisme) | V-INF-05.0, V-INF-10.0 |
| (3) paire 0 fausse | **TOMBÉ** à ma lecture : 2 chiffres nationaux auxquels le code a accolé le nom d'une formation | PIE-02.0, V-MAT-02.0 |

**Le mécanisme n'entre pas dans la recette P2 en l'état.** Les deux défauts sont diagnostiqués ci-dessous.

## 2. Mesures

- **Coût facturé** : 0,644596 USD (plafond 1,10), contre 0,549229 USD en v2r sur les mêmes tours (+17 %) et
  0,779957 USD en v2r9 au passage du 28/10. Aucune erreur technique.
- **Réécritures** : 4 tours sur 10, contre 7 sur 10 au passage du 28/10 sur les mêmes tours (réécriture commencée,
  secours sur brouillon compris). Relevés du 1er brouillon : PIE-02.0,
  1 chiffre libre ; V-INF-05.1, 1 jeton invalide ; V-MAT-02.0, 2 paires suspectes ; V-MAT-02.1, 1 jeton invalide et 1
  paire suspecte. Après réécriture, plus rien à retirer.
- **B285 à l'œuvre** : 23 valeurs hors proposition non suspectes relevées aux 1ers brouillons, aucune réécriture
  pour elles seules (V-INF-11.0 : 7 valeurs, 0 réécriture) ; 16 noms écrits par le code dans les réponses servies.
- **Citation** : 1 rendue (V-INF-05.1), juste, à l'octet : « 30260 euros en 2024 (10400 euros en 1re année, 9900 euros
  en 2e et 3 années) » (selon l'Onisep, EPITA Paris, 2024).
- **B283** : le « pas 9 sur 10 » de PIE-02 n'a plus été relevé.
- **Échéances** : 2 sur 10, toutes deux avant le premier brouillon, donc secours par fiches.
- **Latence** : médiane 37,8 s contre 23,5 s en v2r.

## 3. Défaut A : le nom d'une formation accolé à un chiffre national (critère 3)

- PIE-02.0 : « À l'échelle nationale, toutes les MIAGE de France : 65 % en emploi salarié en France à 12 mois (diplômés
  2024, chiffre national) (Université Toulouse Capitole). »
- V-MAT-02.0 : « nationalement ... environ 2 700 diplômés poursuivent leurs études, contre 193 sortis des études
  (promotion 2024, chiffre national) (Licence - Portail Portail Mathématiques et applications, Université de Rennes
  (EPE)). »

Le jeton porte l'identifiant de la fiche qui transporte la valeur, mais la valeur a la portée `nationale`
(`insertion_nationale_emploi_salarie_fr`, `insertion_nationale_poursuivants`, `insertion_nationale_sortants`, relevé
dans les traces). La phrase du modèle était juste ; c'est **le nom écrit par le code** qui attache un chiffre national à
une formation. Le rejeu des 24 tours (`docs/chiffres/mesures/rejeu_b285.py`) ne l'a pas vu : son contrôle des paires
vérifiait que le nom écrit était celui de l'identifiant, pas la portée de la valeur. Un témoin qui reprend le critère
du code est aveugle au même trou.

**Correctif proposé** (non codé) : une valeur dont la portée n'est pas `formation` n'est jamais nommée par B285, et la
règle de même proposition ne s'applique pas à elle (elle ne dit rien d'une formation). Témoin rouge sur ces deux phrases
réelles, levier dédié, rejeu des 24 tours et des 10 avec un contrôle des paires qui lit la portée.

## 4. Défaut B : deux échéances avant le premier brouillon (critère 2)

- V-INF-05.0 : un appel de rédaction coupé à 75 s (ReadTimeout), après 46 s d'appels ; échéance à 121,7 s. v2r : 62 s,
  rédaction en 47 s. Au passage du 28/10, ce tour v2r9 avait abouti en 76 s.
- V-INF-10.0 : l'appel final (outils fermés) coupé à 106 s ; échéance à 122,4 s. v2r : 43 s. Au 28/10 : 89 s, abouti.
- **Cause non établie.** Un appel coupé ne laisse ni raisonnement ni jetons mesurables. Ce qui est mesuré, sur la 1re
  rédaction des 24 mêmes tours (v2r contre v2r9 du 28/10) : raisonnement médian 11 429 contre 13 748 caractères
  (+20 %), durée médiane 14,6 contre 29,0 s ; ce matin, le débit médian de Mistral était de 934 caractères par seconde,
  contre 581 le 28/10. La v9 fait raisonner un peu plus le modèle, et la variation du débit de Mistral d'un jour à
  l'autre pèse au moins autant ; ces 10 tours ne permettent pas de faire la part des deux.
- Le secours par fiches n'est pas propre au mécanisme (lot C, la v2r l'a aussi) ; la règle le compte comme perte du
  mécanisme parce que c'est lui qui remplace la réponse. **À trancher par Jarvis** : la perte vient de l'échéance, pas
  du vérificateur ; si la v9 en est la cause, elle est imputable au mécanisme.

## 5. Défauts de forme, hors critère

- Noms complets répétés : V-MAT-02.1 écrit 5 fois « (Licence - Mathématiques - Parcours DEFI Mathématiques, Université
  de Rennes (EPE)) ». Le nom court y est refusé parce que le portail porte le même établissement (règle B253). Proposé :
  un nom par bloc et non par proposition.
- Noms au milieu de la phrase : « 82 % (IUT Aix-Marseille - Site d'Aix-En-Provence) des admis à Aix », V-INF-11.0.
- Nom de jeton de fiche très long, avec l'option recopiée deux fois : V-INF-10.1 (« BTS - Production - Cybersécurité,
  Informatique et réseaux, ELectronique - Option A : Informatique et réseaux, Lycée Alfred Kastler, Talence »).
- Parenthèse du modèle redondante après le nom rendu : « ... Site de Marseille Saint Charles (60 places ...)
  (Saint-Charles) », V-INF-11.0.
- Fraction mal accordée : « c'est plutôt 1 sur 2 des diplômés », PIE-02.0.
- Hors mécanisme, signalé : V-INF-05.1 dit l'Efrei « gratuite en apprentissage », alors que la source ne le dit que de
  la 3e année.

## 6. Pertes face à la v2r par choix du modèle (montrées à part, hors critère, à relire par Jarvis)

Aucune phrase retirée sur les 8 tours servis normalement. Les différences relevées sont des choix de rédaction :
- PIE-02.0 : sans le taux à 6 mois ni l'effectif de 107 diplômés ; il ajoute le taux à 18 mois et Toulouse III ;
- V-INF-11.0 : sans l'évolution des taux depuis 2023, le coût, les distances ni les licences de Toulon et d'Avignon ;
- V-MAT-02.0 : sans MIASHS ni le taux national d'insertion.
Réponses côte à côte : `a_relire_criteres.md`.
