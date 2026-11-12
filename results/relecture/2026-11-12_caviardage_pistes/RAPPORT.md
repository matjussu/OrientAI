# Caviardage : les deux pistes, mesure finale sur le banc n°3 jamais lu (12/11/2026)

Ordre 2026-11-12-1319, go payant de Jarvis (plafond dur 0,30 USD ; arrêt d'une piste si sa 1re passe dépasse 0,08 USD).
Coût total : **0,0690 USD** (registre `registre_couts.json` : mise au point de la piste 1 sur le banc n°2, 0,0144 puis
0,0068 ; finales sur le banc n°3, 0,0081 et 0,0397). Aucune garde déclenchée, aucune panne du modèle.

Banc n°3 (`docs/relecture/bancs/caviardage_temoin3.jsonl`, sha256 59e02e06936c) : 150 cas, 196 passages à retirer, 393 à
garder, d'un rédacteur qui n'a lu ni le code ni les autres bancs. **Mesuré une seule fois par version, en agrégé ;
aucun cas lu.** Les fichiers `*_banc3_final/detail.json` et `journal.json` contiennent les échecs : les lire brûle le
banc.

| Fuites (banc n°3) | prénom | nom | e-mail | tél. | adresse | numéro | établ. | date naiss. | employeur | lien |
|---|---|---|---|---|---|---|---|---|---|---|
| Règles seules, prod (origin/main) | 5/64 | 3/26 | 1/10 | 0/11 | 2/25 | 1/10 | 7/22 | 2/6 | 6/12 | 0/10 |
| Piste 1 : candidats, `mistral-small-2603` | **1/64** | **0/26** | 0/10 | 0/11 | 2/25 | 1/10 | 2/22 | 1/6 | 2/12 | 0/10 |
| Piste 2 : consigne actuelle, `mistral-large-2512` | 0/64 | 2/26 | 0/10 | 0/11 | 1/25 | 1/10 | 0/22 | 0/6 | 2/12 | 0/10 |

| Perdus (banc n°3) | formations | villes | noms communs | autres | personnes publiques |
|---|---|---|---|---|---|
| Règles seules, prod | 3/208 (1,4 %) | 6/66 | 2/29 | 5/62 | 0/4 |
| Piste 1 | 9/208 (4,3 %) | 9/66 | 4/29 | 7/62 | 4/4 |
| Piste 2 | 12/208 (5,8 %) | **22/66** | 4/29 | 6/62 | 0/4 |

| | Coût par copie | Latence (médiane, p90) | Appels |
|---|---|---|---|
| Piste 1 | 0,000054 USD | 1,14 s ; 1,73 s | 84 sur 150 cas (sans candidat, aucun appel) |
| Piste 2 | 0,000265 USD (tarif du dépôt 0,5 / 1,5 USD par million, lu le 23/09) | 0,78 s ; 1,22 s | 150 |

Cibles de l'ordre (0 fuite sur e-mail, téléphone, adresse, numéro, nom complet ; prénom <= 2 % ; formations <= 5 %) :
- piste 1 : prénom, nom, e-mail, téléphone, formations TENUS ; adresse (2) et numéro (1) NON ;
- piste 2 : prénom, e-mail, téléphone TENUS ; nom (2), adresse (1), numéro (1), formations (5,8 %) NON, et un tiers des
  villes perdues, contre la décision 5 de Matteo ;
- règles seules : téléphone, formations TENUS ; le reste NON.

Lecture : la piste 1 est la meilleure, pour un coût cinq fois moindre que la piste 2. Elle ramène les identifiants de
personne et d'établissement presque au niveau visé, mais elle fait perdre des personnes publiques et des villes. Les
fuites d'adresse et de numéro restent, quelle que soit la piste : elles relèvent des règles.
