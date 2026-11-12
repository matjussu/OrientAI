# Caviardage règles puis modèle : mesure du 12/11/2026 (non concluante sur le modèle)

Ordre 2026-11-12-1319, go payant de Jarvis (plafond dur 0,15 USD, arrêt après P1 au-delà de 0,06 USD). Code mesuré :
`src/relecture/caviardage_modele.py` à la tête ff05b3e5. Modèle : `mistral-small-2603`. Coût : 0,0341 USD (P1 0,0112,
P2 0,0229), aucune panne du modèle sur 450 appels, aucune garde déclenchée.

## Résultats

| Fuites | prénom | nom | e-mail | tél. | adresse | numéro | établ. | date naiss. | employeur | lien |
|---|---|---|---|---|---|---|---|---|---|---|
| Banc témoin jamais lu, règles seules (mesure antérieure) | 4/51 | 3/22 | 0/13 | 0/13 | 1/25 | 0/13 | 9/19 | 2/6 | 4/8 | 0/12 |
| **Banc témoin jamais lu, règles puis modèle** | **4/51** | **3/22** | 0/13 | 0/13 | **1/25** | 0/13 | **9/19** | 2/6 | 4/8 | 0/12 |
| Banc 1 (lu en partie), règles puis modèle | 0/129 | 0/58 | 0/25 | 0/29 | 0/49 | 0/37 | 6/56 | 0/15 | 0/14 | 0/15 |

Perdus, banc témoin : 0/198 formations, 3/36 villes (2 avec les règles seules), 3/44 autres, 2/5 personnes publiques.

**Cibles de l'ordre, sur le banc jamais lu : NON tenues** (prénom 7,8 % pour 2 % ; noms 3 fuites ; 1 adresse). Formations
perdues : tenue (0 %).

## Pourquoi ce n'est pas une mesure du modèle

Sur le banc témoin, les fuites sont identiques, case pour case, à celles des règles seules : le modèle n'a retiré aucun
passage qui comptait. L'instrument ne gardait ni la sortie brute du modèle ni ce que la lecture stricte (`lire`) en a
rejeté. Il ne peut donc pas dire si le modèle a peu proposé, ou s'il a proposé des passages rejetés (accent, espaces,
mot en trop). C'est un défaut de l'instrument : un artefact présent mais vide de sens aurait dû arrêter la mesure. **Corrigé depuis** : l'instrument journalise, par cas, la sortie brute et les
passages gardés (`<passe>_journal.json`), compte les passages proposés et gardés, et s'arrête si le modèle n'a rien
apporté. Une passe de diagnostic sur le banc témoin (environ 0,011 USD) attend le go.
