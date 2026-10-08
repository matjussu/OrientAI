# B23, correctif 1 : critère écrit avant le code (08/10/2026)

Go de Matteo 11860, relayé par Jarvis : `trouver_formation` ne rend plus le nombre de candidats d'une recherche
tronquée. Il rend seulement les candidats montrés et le fait qu'il en existe d'autres. Commit séparé dans la PR du lot
B16/B17. `chercher_formations` est hors du go (non mesuré).

## 1. Ce qui change, et seulement cela

**Aucune phrase insérée dans la réponse.** Seul le texte que l'outil rend au modèle change, plus le message de
réécriture qui reprenait ce nombre. Les formes de sortie, relevées dans le code (`src/v2/outils.py`,
`trouver_formation` ; `src/v2/verificateur.py`, `motif_incomplet`) :

| # | Forme | Aujourd'hui | Après |
|---|---|---|---|
| F1 | 1re ligne, recherche non tronquée | « N candidat(s) (à lire avec lire_fiche) : » | **inchangée** (N = montrés) |
| F2 | 1re ligne, tronquée, 10 montrés | « N candidat(s), les 10 plus proches (à lire avec lire_fiche) : » | « les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) : » |
| F3 | 1re ligne, tronquée, groupe ex æquo montré (11 à 25) | « N candidat(s), les G plus proches, dont les G à égalité au meilleur score (à lire avec lire_fiche) : » | « les G candidats les plus proches, tous à égalité au meilleur score, d'autres ne sont pas montrés (à lire avec lire_fiche) : » |
| F4 | aucune correspondance | « aucune formation ne correspond à ... » | **inchangée** |
| F5 | ligne T2 des ex æquo coupés (CONTRAT-etape4, section 7) | « E candidats ont le même score que le 10e, dont C non montrés : ... » | **inchangée dans ce correctif**, voir la question QB |
| F6 | message de réécriture d'une absence (`motif_incomplet`) | « trouver_formation a montré 10 candidats sur N » | « trouver_formation a montré 10 candidats, d'autres ne sont pas montrés » |

- La meta de l'outil garde `nb_candidats`, `tronque` et `montres`. Elle va dans la trace, pas au modèle : `trouve()`
  rend déjà les montrés (`pipeline.py`, F-HSAN-21).
- Les lignes de candidats (identifiant, intitulé, établissement, commune, distance, score) ne changent pas.

## 2. Mesure de l'effet, hors ligne, avant tout rebanc

Script `docs/couverture/b23/effet_correctif1.py`. Il rejoue tous les appels `trouver_formation` des archives (mêmes
fichiers que `mesure_b23.py`), d'abord sur le code de `main` (exporté par `git archive`), puis sur le code de la
branche, avec la même base (`0174aadc8313`).

Le critère est tenu si :
1. **seule la 1re ligne change**, et seulement sur les appels tronqués : sorties identiques à l'octet après la 1re
   ligne, pour tous les appels ;
2. **aucun appel non tronqué ne change** ;
3. **aucune sortie après ne contient le nombre de candidats** d'un appel tronqué en tête de ligne. Contrôle à témoin :
   le même contrôle sur les sorties avant doit relever tous les appels tronqués ;
4. sur les tests, `motif_incomplet` rend la forme F6, sans le nombre.

Les comptes (appels rejoués, tronqués, changés) sont écrits dans `EFFET-correctif1.md` avec les chemins.

## 3. Falsification

Le levier `ORIENTIA_SABOTAGE_*` existant de `outils.py` (fonction `sabotage()`) reçoit la valeur
`compte_candidats_rendu`, qui rebranche l'ancienne 1re ligne. Le test du correctif doit rougir sous ce levier, et
seulement lui.

## 4. Ce que le correctif perd, mesuré

Sur les 8 tours de `mesure_b23.json` où le nombre de candidats est repris, 5 étaient des comptes justes : N égal au
groupe au meilleur score de 1, par exemple 124 MPSI ou 13 PASS de Lille. Ces nombres ne seront plus rendus. Le modèle
pourra encore compter les candidats montrés, et pour un groupe ex æquo rendu en entier (F3), il en verra le compte.

## 5. Questions

- **QA, la perte de la section 4** : la variante « compte rendu seulement quand tous les candidats correspondent à la
  requête entière » garderait les 5 comptes justes et retirerait le faux. Ce n'est pas le go 11860, je ne la fais pas
  sans un nouveau go.
- **QB, la ligne T2 (F5)** : elle dit un compte de candidats à égalité avec le 10e. Mesuré sur les archives le 08/10 :
  elle apparaît aussi quand le 10e n'a qu'une correspondance partielle (scores de 0,25 à 0,83, par exemple sur une
  recherche à 985 candidats). Ce compte peut donc être lu comme un compte de formations, comme dans B23. Ma
  recommandation : la laisser inchangée dans ce correctif, parce que c'est une garantie de l'étape 4, testée sur
  V-SAN-02, et hors du go. B23 peut être rouvert pour elle si Matteo le veut.
