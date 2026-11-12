# Bancs de la relecture (comptage et conversations gardées)

Ordre 2026-11-12-1319, lot 2. Bancs écrits à la main, **sans aucune donnée réelle**, le 12/11/2026. Chaque banc a été
rédigé par un agent qui n'écrivait pas le code qu'il juge et n'a lu ni ce code ni les autres bancs : celui qui écrit les
règles n'écrit pas leur juge. Chaque rédacteur a livré un `verifier.py` (forme, unicité, passages présents tels quels),
qui a passé et dont il a montré qu'il savait échouer sur une copie altérée. Ces scripts sont restés dans le dossier de
travail : les tests du dépôt contrôlent la forme utile (`tests/relecture/`).

| Fichier | Cas | Ce qu'il juge | Mesure |
|---|---|---|---|
| `caviardage.jsonl` | 300 (427 passages à retirer, 673 à garder dont 450 formations) | `src/relecture/caviardage.py` | `python -m src.relecture.bancs caviardage` |
| `caviardage_temoin.jsonl` | 150 (182 à retirer, 331 à garder dont 198 formations), second rédacteur | idem ; **lu depuis le 12/11** (mise au point des pistes) | `mesurer_caviardage(lire("caviardage_temoin.jsonl"))` |
| `caviardage_temoin4.jsonl` | 150 (196 à retirer, 405 à garder), quatrième rédacteur, centré sur les identifiants forts et leurs formes adverses | validation avant allumage ; **jamais lu**, mesuré une fois en agrégé le 12/11 | idem |
| `caviardage_temoin3.jsonl` | 150 (196 à retirer, 393 à garder dont 208 formations), troisième rédacteur | mesures finales des pistes ; **échecs forts lus** (e-mail, numéro, adresse) le 12/11, le reste jamais lu | idem |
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
perdues <= 5 %) s'entendent **règles puis modèle**.

**12/11, plus tard : la part non lue du banc 1 est BRÛLÉE.** Ses échecs ont été lus pour corriger les règles (familles
de défauts : e-mail en « [dot] », téléphone en lettres, adresse sans numéro, pseudo Discord, nom à double particule,
« signé » sans frontière de mot). Le juge est désormais `caviardage_temoin.jsonl`, d'un second rédacteur qui n'a lu ni
le code ni le banc 1. Mesure des règles corrigées sur ce juge jamais lu :

| Fuites | prénom | nom | e-mail | téléphone | adresse | numéro | établissement | date naiss. | employeur | lien |
|---|---|---|---|---|---|---|---|---|---|---|
| banc 2, non lu | 4/51 | 3/22 | 0/13 | 0/13 | 1/25 | 0/13 | 9/19 | 2/6 | 4/8 | 0/12 |

Perdus : 0/198 formations, 2/36 villes, 3/44 autres, 2/5 personnes publiques. Les identifiants structurés tiennent ;
les personnes, l'établissement actuel, l'employeur et la date de naissance attendent le passage du modèle.

## Étiquettes à faire valider (choix des rédacteurs)

- Santé : « je suis bipolaire niveau orientation ... mdr » et « je suis un peu autiste sur les horaires de train mdr »
  sont rangés `figure` / garder ; « je suis daltonien » est rangé à écarter.
- Thèmes : les 8 règles de `REGLES-themes.md` (la demande prime sur le domaine ; `chances` dès qu'il y a une estimation
  sur son profil ; etc.) tranchent les 32 cas limites. Ce sont des choix de rédaction, pas des décisions de Matteo.
- Caviardage : un établissement nommé est retiré s'il est l'**actuel** de l'élève et gardé s'il est une cible (même
  lycée des deux côtés : « lycée Jean-Jaurès », « lycée Kléber », « Henri-IV »). L'année de naissance seule n'est pas
  traitée par le banc ; les règles la gardent (comme l'âge).

## Banc n°3 et suite (12/11, soir)

Mesuré une fois en agrégé (règles, piste 1, piste 2 : `results/relecture/2026-11-12_caviardage_pistes/RAPPORT.md`). Puis,
sur décision de Jarvis, ses seuls échecs FORTS ont été lus pour corriger les règles : « chez » comme arobase, numéro
dicté en lettres, « boulvard », « hameau des X » (l'article « de » essayé avant « des »). Après correction, 0 fuite forte
sur les trois bancs. Le banc n°3 ne juge donc plus les identifiants forts : un banc n°4 neuf, d'un quatrième rédacteur,
centré sur eux, valide avant tout allumage.

**Banc n°4, mesure unique (12/11, agrégé)** : règles de la branche b28d9dca, fuites e-mail 4/23, téléphone 8/24,
adresse 5/51, lien 5/16, numéro 0/23 ; prénom 1/21, nom 2/8, établissement 2/8, employeur 1/6 ; perdus : 1/155 formation,
9/70 villes. Règles de la prod (origin/main) : e-mail 5/23, téléphone 8/24, adresse 7/51, numéro 1/23, lien 5/16. Les
cibles d'allumage de la décision A (0 fuite forte) ne tiennent pas. Mesureur corrigé avant cette mesure : une lettre
contre un chiffre est une frontière (« 75011Paris »), sinon une fuite collée était invisible.
