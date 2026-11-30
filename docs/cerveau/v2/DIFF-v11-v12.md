# Consigne v12 : ce qui change depuis la v11, ligne par ligne (à valider par Matteo)

Ordre 2026-11-30-1950 (Claudette 2). La v12 est la v11 à l'octet sauf trois lignes, écrite par script
(`v12_depuis_v11.py`, qui refuse une v11 autre que b76f2e49189e). Fichier : `prompt_conseiller_v12.txt`, sha256
b426e2d6aa04 depuis le 30/11 à 21h40 (ligne 24 passée à « la phrase que sa fiche te donne », demande de Jarvis ; la
version à trou, 65ea546222a4, reste écrite par `--l24 a_trou`, contrôlé à l'octet). Toutes les autres lignes sont identiques (contrôle : `diff` des deux fichiers privés des lignes 7, 24 et 47,
vide).

## Ligne 7 (B484) : l'exemple de chiffre dit à l'oral

- **v11** : - Dis les chiffres comme on les dit à l'oral : « 1 candidat sur 2 a reçu une proposition », « 7 diplômés sur 10 ont un emploi salarié un an après », ou le pourcentage arrondi à l'unité. N'arrondis qu'un pourcentage rendu par un outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en écarter de plus de 2 points et demi.
- **v12** : - Dis les chiffres comme on les dit à l'oral : « 1 candidat sur 2 a reçu une proposition d'admission, ou en aurait reçu une », « 7 diplômés sur 10 ont un emploi salarié un an après », ou le pourcentage arrondi à l'unité. N'arrondis qu'un pourcentage rendu par un outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en écarter de plus de 2 points et demi.
- **Pourquoi** : l'exemple est la lecture du taux d'accès que B484 corrige (« a reçu une proposition »), écrite en modèle
  à imiter. Mesure : 9 352 taux sur 13 170 sont à 5 points ou plus de cette lecture (`docs/catalogue/revue/relecture-prod/M9.md`, cité par B484). Ajoutée à la demande de Jarvis (30/11).
- **Variante nommée, si l'exemple récrit paraît lourd** (`--l7 sans_exemple`) : le supprimer et garder le seul exemple des diplômés : « - Dis les chiffres comme on les dit à l'oral : « 7 diplômés sur 10 ont un emploi salarié un an après », ou le pourcentage arrondi à l'unité. [suite inchangée] »

## Ligne 24 (B484) : le taux d'accès

- **v11** : - Le taux d'accès n'est pas une chance d'être admis : c'est la part des candidats qui ont reçu une proposition. Ne le transforme jamais en « tes chances ».
- **v12, servie depuis le 30/11 à 21h40** : - Le taux d'accès n'est pas une chance d'être admis. Explique-le avec la phrase que sa fiche te donne, telle quelle, avec son chiffre. Ne le transforme jamais en « tes chances ».
- **Pourquoi ce choix (demande de Jarvis, 30/11)** : la phrase à trou a été recopiée avec la lettre « N % » 2 fois sur 3
  à l'éclaireur v12b ; un texte validé se donne par l'outil, rempli. Cette ligne suppose le rendu du train « vérité »
  (commit 0b79d2c0 de Claudette 1, `ligne_taux_acces` de `src/v2/outils.py`) : `lire_fiche` y écrit la phrase validée
  remplie du taux de la fiche, pour Parcoursup (TAUX_ACCES_PSUP) et pour les masters (TAUX_ACCES_MASTER, phrase à
  valider par Matteo). La réserve « pour un master » n'est donc plus nécessaire : la fiche du master donne sa propre
  phrase. Sans ce rendu (consigne v12 servie seule sur la v2w), la ligne renverrait à une phrase que la fiche ne donne
  pas : la v12 n'a de sens qu'assemblée au train.
- **Variante nommée, au choix de Matteo** (`--l24 a_trou`, sha256 65ea546222a4) : - Le taux d'accès n'est pas une chance d'être admis. Pour une formation de Parcoursup, explique-le avec ces mots, N étant le taux de sa fiche : « Sur tous les candidats qui ont postulé à cette formation, N % ont reçu une proposition d'admission, ou en auraient reçu une s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont refusée. » Pour un master, reprends la définition que donne sa fiche. Ne le transforme jamais en « tes chances ».
- **Pourquoi** : même mesure que la ligne 7. La phrase entre guillemets est celle que Matteo a validée le 30/11 (16149),
  recopiée par script et contrôlée contre la note d'ordre du vault (`v12_depuis_v11.py --verifier`). « Pour un master » :
  la définition des masters n'est pas la même (rang du dernier appelé rapporté aux candidatures, sortie de `lire_fiche`) ;
  la phrase validée parle de candidats qui ont postulé à une formation de Parcoursup. À trancher par Matteo : garder
  cette réserve, ou une phrase de master à lui.
- Plus aucune occurrence de « la part des candidats qui ont reçu une proposition » dans la v12 (contrôle : 0).
- **Vu à l'éclaireur** (`results/demo/2026-12-01-eclaireur-consigne-v12/LECTURE.md`) : la lecture fautive de la v11 ne
  revient pas (Q5 v11 : « Le taux d'accès est la part des candidats qui ont reçu une proposition. ») ; mais la phrase
  à trou a été recopiée avec la lettre « N % » dans 2 réponses sur 3 de la v12b (0 sur 3 en v12, même l.24).
- La ligne servie n'a pas encore été jouée devant le modèle : elle le sera à l'éclaireur du train complet.

## Ligne 47 (B779) : les montants que rend metiers

- **v11** : - Termine chaque phrase qui donne un fait rendu par metiers par son identifiant entre doubles crochets, tel que l'outil l'écrit, par exemple [[m-3f2a91c0]]. Les seuls montants que rend metiers sont la rémunération d'une formation : cite-les comme tels, jamais comme un salaire de métier.
- **v12** : - Termine chaque phrase qui donne un fait rendu par metiers par son identifiant entre doubles crochets, tel que l'outil l'écrit, par exemple [[m-3f2a91c0]]. metiers rend deux sortes de montants : le salaire du débutant d'un métier selon l'Onisep, à citer tel quel, avec sa précision et en nommant l'Onisep ; la rémunération perçue pendant une formation, à citer comme telle, jamais comme un salaire de métier.
- **Pourquoi** : la v11 dit à Claire que metiers ne rend aucun salaire de métier ; il en rend un pour 885 métiers (base
  9956b97769a3, `fait_metier_lu`, indicateur `salaire_debutant_onisep`, 885 portées distinctes, requête du 30/11), sous le
  gabarit « salaire du débutant selon l'Onisep (millésime), à citer tel quel avec sa précision et en nommant l'Onisep »
  (`src/v2/metiers.py`, `V06_SALAIRE`). La rémunération d'une étape existe aussi (2 faits `etape_remuneration`, élève
  fonctionnaire du professorat) : elle reste distincte.

## Hors de la consigne du conseiller : B418, la consigne du résumé

Le texte de B418 n'est pas dans la consigne du conseiller : il est dans la consigne du résumé de conversation
(`src/v2/memoire_textes.json`, clé `resume`, usage `memoire` de `/v2/court`).

- **Avant** : N'ajoute aucun chiffre, aucune date, aucune formation que l'utilisateur n'a pas citée.
- **Après** : N'ajoute aucun chiffre, aucune date, aucune formation, aucune préférence ni aucun goût que l'utilisateur n'a pas dits lui-même.
- Validé par Matteo le 15/11 (15506), recopié mot pour mot de la ligne B418 du backlog (contrôle par script : les deux
  phrases y figurent telles quelles). Appliqué par `docs/memoire/textes_valides.py` après l'extraction de PLAN-MOTEUR
  (pièce du dépôt du site, `docs/memoire/reference/PLAN-MOTEUR.md`, plan_sha c9ec44470f13 inchangé), qui refuse si la
  phrase d'origine n'y est plus une fois exactement. Le JSON est régénéré par le script, pas édité : deux régénérations
  donnent le même fichier (sha256 415d186ca1a1), seules les clés `_` et `resume` changent.
- Empreinte servie : ce fichier est dans `src/v2`, donc `src_v2_sha` change (cc1b698171e1 -> 4f1fc01aa51b sur la branche,
  puis 1f4c6f65b1e5 avec la ligne 24 du 30/11 à 21h40, l'empreinte de la v12 étant dans `src/v2/prompt.py`).

## La variante v12b (principes, à part)

`prompt_conseiller_v12b.txt` (sha256 d23e9627d1ac depuis la ligne 24 du 30/11 à 21h40 ; f7ee2a68b6bf avant), écrite par `v12b_depuis_v12.py` : la v12 plus deux principes,
expliqués dans `CONCEPTION-v12-texte-du-modele.md`.

- **Ligne 25, v12** : - Un chiffre national se dit national, jamais comme celui d'une université. Un chiffre non publié n'est jamais un zéro : dis qu'il n'est pas publié, et pourquoi si l'outil le dit.
- **Ligne 25, v12b** : - Un chiffre national se dit national, jamais comme celui d'une université. Un chiffre absent n'est jamais un zéro : dis que tu ne l'as pas, et pourquoi si l'outil le dit. Ne dis qu'un chiffre n'est pas publié que si l'outil le dit, et de la source qu'il nomme, jamais d'un établissement à sa place.
- **Ligne ajoutée après la ligne 31, v12b** : - Un jugement, une généralité ou une comparaison (« la plupart », « rarement », « la même pour tous », « sans sélection », « moins demandée ») ne s'écrit que si un résultat d'outil de cette conversation le dit, ou si les chiffres que tu as lus le montrent pour chaque formation qu'il couvre. Sinon, donne les faits, sans le jugement.
