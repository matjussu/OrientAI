# Rejeu hors ligne du vérificateur Métiers v0.6 (contrat v0.6, section 8.1), 06/10/2026

Script : `docs/metiers/mesures/rejeu_v06.py`, joué réseau coupé (`unshare -rn`), base `c44cb994d85e` ; sortie :
`rejeu_v06.json` (même dossier). Aucun appel au modèle, aucun réseau. Lecture des relevés : une par une, contre les
sorties d'outil du tour et le classement des audits F et H.

## 1. Témoin d'identité

Banc final : 110 appels d'outil archivés rejoués, **109 textes rendus identiques** à l'archive ; le seul écart est
`mettre_a_jour_profil` de P2 Q1.2 (profil cumulé), sans effet sur les contrôles. Les relevés ci-dessous lisent donc
l'état de conversation qu'avait le banc.

## 2. Bilan

Texte mesuré : 1er brouillon pour le banc final (celui qui décide de la réécriture), réponse finale pour le 05/10 et
l'historique. v0.6 avec la règle d'activation 4.1 appliquée aux précisions de la section 3 (réécriture : F2 à F7 et
C4 ; retrait : F6 et F7 seulement).

| Corpus | Textes | Réécritures v0.5 | Réécritures v0.6 | Phrases retirables v0.5 (borne haute) | Phrases retirables v0.6 |
|---|---:|---:|---:|---:|---:|
| Banc final (06/10) | 36 | 14 | 5 | 41 | 3 |
| Bancs du 05/10 et témoins de prod | 82 | 32 | 15 | 51 | 5 |
| Historique (état vide, chiffres non comptés) | 1 005 | 128 | 127 | 279 | 0 |

Historique : les réponses datent d'avant l'outil metiers ; les relevés y sont C4 (106) et F2 (30), vrais par la
règle (aucune suite ni aucun métier n'y sort d'un outil), et identiques entre v0.5 et v0.6.

## 3. Précision de chaque contrôle (relevés lus)

| Contrôle | Banc final | 05/10 | Lecture | Précision | Mode (règle 4.1) |
|---|---|---|---|---|---|
| F2 métier adossé | 1 | 9 | banc final P2 Q8.1 « statisticien/ne (industrie, analyse sensorielle) » : condensé de deux fiches rendues, **à tort** ; 05/10 : 8 réponses v2g (aucun outil metiers) et v2h p1 Q8.1 « enseignant-chercheur via les ENS » non rendu, **vrais** | 9/10 | réécriture, pas de retrait |
| F3 couple | 0 | 1 | cible p3 Q4.1 « Selon l'Onisep, 15 mentions de licence mènent au métier de professeur [...] » : phrase fausse (étapes du ministère attribuées à l'Onisep, voie physique-chimie) | 1/1 (n trop petit) | réécriture ; retrait non activé tant que n < 5 |
| F4 niveau | 0 | 0 | le relevé à tort de la v0.5 (P3 Q5.1, data scientist et data analyst) disparaît (témoin dans les tests) | sans relevé | réécriture |
| F5 chiffres | 1 | 0 | P3 Q10.1 « 3 propositions » d'une section de procédure citée : **à tort**, contrôle général hors métiers (backlog) ; les 3 Q4 (montants du M2E) ne sont plus relevés (v0.5 : 4 tours) | 0/1 | inchangé (garantie générale des chiffres) |
| F6 sens | 0 | 3 | « jugé suffisant », « formation suffisante » x2 : **vrais** | 3/3 | réécriture et retrait |
| F7 voie | 3 | 2 | P1, P2, P3 Q1.1 et cible p1 Q1.1, témoin de prod L1 : CAPES section maths donné pour « professeur de maths ou de physique-chimie », **vrais** | 5/5 | réécriture et retrait |
| C4 suite | 0 | 0 | | sans relevé | inchangé |
| F8 temps | 0 | 4 | 3 vrais (« les deux portes », M2E avant le CAPES, « regarde sur MonMaster » pour le M2E), 1 à tort (« je ne trouve pas les masters M2E dans ma base MonMaster », négation) | 3/4 | **trace seule** |
| Absence de métier | 0 | 2 | 1 vraie (« data scientist exactement n'est pas relié »), 1 indéterminée (vraie avec le code du 05/10, fausse avec le code actuel) | 1/2 | trace seule |
| Mention inconnue | 1 | 12 tours | banc final : MEEF, **vrai** ; 05/10 et historique : têtes de catégorie, noms de formations, lignes de chiffres, **à tort** (environ 60 lignes) | environ 1 % | trace seule |

## 4. Ce qui a changé dans les définitions pendant le rejeu (mesure avant correctif, témoins dans `tests/test_metiers_v06.py`)

- **F4** : le « bac+N » se rattache au dernier métier nommé avant lui (à défaut au premier après). Avec le plus proche
  en mots, P3 Q5.1 restait relevé (data analyst plus proche que data scientist).
- **F7** : lu sur la voie reliée (`voies_reliees`, couples rendus) et le libellé du métier, et seulement quand la phrase
  nomme l'étape qui porte la discipline (concours, section). Le contrôle v0.5 ne voyait aucune des 5 phrases fautives ;
  sans la condition d'étape, 2 relevés à tort sur 8 (niveau d'accès de la fiche, qui couvre les deux disciplines).
- **Mention inconnue** : le bloc des masters survit aux sous-titres (P1 Q1.1, « **Enseignement et recherche** » entre
  l'intro et la puce MEEF) ; diplômes, sigles, métiers et mots de niveau seuls exclus. Reste presque toujours à tort :
  trace seule, et son utilité est à rediscuter.

## 5. Limites

- Aucun texte ne cite d'enregistrement `[[m-...]]` : F1 et F3 (a) ne s'exercent pas ici.
- F5 simulé (rémunération du M2E ajoutée aux valeurs quand la sortie metiers la porte), F7 lu dans les couples rendus
  et pas encore dans le champ de l'enregistrement.
- Les brouillons ont été écrits sous les règles v0.5 et sans la section métiers du prompt : le rejeu dit ce que les
  contrôles v0.6 auraient fait de ces textes, pas ce que le modèle écrira sous le prompt v5. Seul le banc le dira.
- Phrases retirables : borne haute (relevés sur le texte mesuré ; le retrait réel ne porte que sur ce qui reste après
  la réécriture).
