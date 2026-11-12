# Bancs de la relecture (comptage et conversations gardées)

Ordre 2026-11-12-1319, lot 2. Bancs écrits à la main, **sans aucune donnée réelle**, le 12/11/2026. Chaque banc a été
rédigé par un agent qui n'écrivait pas le code qu'il juge et n'a lu ni ce code ni les autres bancs : celui qui écrit les
règles n'écrit pas leur juge. Chaque rédacteur a livré un `verifier.py` (forme, unicité, passages présents tels quels),
qui a passé et dont il a montré qu'il savait échouer sur une copie altérée. Ces scripts sont restés dans le dossier de
travail : les tests du dépôt contrôlent la forme utile (`tests/relecture/`).

| Fichier | Cas | Ce qu'il juge | Mesure |
|---|---|---|---|
| `caviardage.jsonl` | 300 (427 passages à retirer, 673 à garder dont 450 formations) | `src/relecture/caviardage.py` | `python -m src.relecture.bancs caviardage` |
| `sante.jsonl` | 251 (131 à écarter, 120 à garder) | `src/relecture/sante.py` | `python -m src.relecture.bancs sante` |
| `themes.jsonl` | 176 (11 par thème, 32 cas limites annotés) | le classement du routeur (lot 1, à venir) | sur go, appels payants |
| `reformulations.jsonl` | 40 paires (20 vraies, 20 fausses) | idem | idem |
| `REGLES-themes.md` | 8 règles de départage appliquées au banc des thèmes | | |

## Protocole d'ajustement (à lire avant de citer un chiffre)

Les règles ont été ajustées en lisant les échecs des cas dont le numéro n'est **pas** multiple de 3 (deux tiers). Les cas
multiples de 3 (un tiers) n'ont été lus que comme chiffres. Seuls ces derniers disent comment les règles généralisent.

Mesure du 12/11 (règles seules, sans modèle) :

| | Part ajustée | Part non lue |
|---|---|---|
| Caviardage : fuite des prénoms | 1 % | 12 % |
| Caviardage : fuite des noms | 0 % | 18 % |
| Caviardage : fuite des e-mails, téléphones | 0 %, 0 % | 11 %, 11 % |
| Caviardage : fuite des adresses, liens | 0 %, 0 % | 17 %, 60 % |
| Caviardage : fuite de l'établissement actuel | 13 % | 11 % |
| Caviardage : formations perdues | 0,7 % | 0,7 % |
| Santé : rappel (à écarter vus) | 100 % | 90,7 % |
| Santé : sur-exclusion | 0 % | 5,0 % |

Lecture : les règles généralisent mal sur les identifiants (la part non lue est loin des cibles) et bien sur ce qu'il faut
garder. Les cibles de l'ordre (0 fuite sur e-mail, téléphone, adresse, numéro, nom complet ; prénom <= 2 % ; formations
perdues <= 5 %) s'entendent **règles puis modèle**. Un second banc de caviardage, écrit par un autre rédacteur, servira de
nouveau témoin non lu quand la part non lue du premier aura servi à corriger (elle sera alors brûlée, et ce fichier le
dira).

## Étiquettes à faire valider (choix des rédacteurs)

- Santé : « je suis bipolaire niveau orientation ... mdr » et « je suis un peu autiste sur les horaires de train mdr »
  sont rangés `figure` / garder ; « je suis daltonien » est rangé à écarter.
- Thèmes : les 8 règles de `REGLES-themes.md` (la demande prime sur le domaine ; `chances` dès qu'il y a une estimation
  sur son profil ; etc.) tranchent les 32 cas limites. Ce sont des choix de rédaction, pas des décisions de Matteo.
- Caviardage : un établissement nommé est retiré s'il est l'**actuel** de l'élève et gardé s'il est une cible (même
  lycée des deux côtés : « lycée Jean-Jaurès », « lycée Kléber », « Henri-IV »). L'année de naissance seule n'est pas
  traitée par le banc ; les règles la gardent (comme l'âge).
