# Consigne v12 : ce qui change depuis la v11, ligne par ligne (texte VALIDÉ par Matteo le 01/12)

Ordres 2026-11-30-1950 puis 2026-12-01-0825 (Claudette 2). Texte validé par Matteo le 01/12 au matin (Telegram 16166 à
16170). La v12 est la v11 à l'octet sauf trois lignes, écrite par script (`v12_depuis_v11.py`, qui refuse une v11 autre
que b76f2e49189e). Fichier : `prompt_conseiller_v12.txt`, sha256 4e8134864012. Toutes les autres lignes sont
identiques (contrôle par script : seules les lignes 7, 24 et 47 diffèrent, 72 lignes de part et d'autre). Ce fichier
est écrit par script depuis les constantes de `v12_depuis_v11.py`, aucune ligne n'est retapée.

Historique des empreintes : proposition servie du 30/11 à 21h40, b426e2d6aa04 (`--l24 fiche --l7 recrite`) ; version à
trou 65ea546222a4 (`--l24 a_trou --l7 recrite`). Les deux restent écrites par le script, à l'octet.

## Ligne 7 (B484) : l'exemple de chiffre dit à l'oral

- **v11** : - Dis les chiffres comme on les dit à l'oral : « 1 candidat sur 2 a reçu une proposition », « 7 diplômés sur 10 ont un emploi salarié un an après », ou le pourcentage arrondi à l'unité. N'arrondis qu'un pourcentage rendu par un outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en écarter de plus de 2 points et demi.
- **v12 validée** (`--l7 sans_exemple`, choisie par Matteo) : - Dis les chiffres comme on les dit à l'oral : « 7 diplômés sur 10 ont un emploi salarié un an après », ou le pourcentage arrondi à l'unité. N'arrondis qu'un pourcentage rendu par un outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en écarter de plus de 2 points et demi.
- **Pourquoi** : l'exemple « 1 candidat sur 2 a reçu une proposition » est la lecture du taux d'accès que B484 corrige,
  écrite en modèle à imiter. Mesure : 9 352 taux sur 13 170 sont à 5 points ou plus de cette lecture
  (`docs/catalogue/revue/relecture-prod/M9.md`, cité par B484). Matteo retire l'exemple et garde celui des diplômés.
- **Variante écartée** (`--l7 recrite`) : - Dis les chiffres comme on les dit à l'oral : « 1 candidat sur 2 a reçu une proposition d'admission, ou en aurait reçu une », « 7 diplômés sur 10 ont un emploi salarié un an après », ou le pourcentage arrondi à l'unité. N'arrondis qu'un pourcentage rendu par un outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en écarter de plus de 2 points et demi.

## Ligne 24 (B484) : le taux d'accès

- **v11** : - Le taux d'accès n'est pas une chance d'être admis : c'est la part des candidats qui ont reçu une proposition. Ne le transforme jamais en « tes chances ».
- **v12 validée** (`--l24 validee`, mot pour mot) : - Le taux d'accès n'est pas une chance d'être admis. C'est, sur tous les candidats qui ont postulé à une formation, la part de ceux qui ont reçu une proposition d'admission, ou qui en auraient reçu une s'ils n'étaient pas déjà partis ailleurs. Certains l'acceptent, d'autres la refusent. Quand une fiche te donne cette phrase avec son chiffre, reprends-la telle quelle. Ne le transforme jamais en « tes chances ».
- **Pourquoi la définition dans la consigne** (Matteo, 01/12) : un élève peut demander « c'est quoi le taux d'accès »
  sans qu'aucune fiche ait été lue ; un renvoi à la fiche ne suffit pas. Quand la fiche donne sa phrase remplie (rendu
  du train « vérité », `ligne_taux_acces` de `src/v2/outils.py`), le modèle la reprend telle quelle.
- **Recopie contrôlée** : `v12_depuis_v11.py --verifier-validee <note d'ordre 2026-12-01-0825>` exige que la ligne
  figure telle quelle, entre guillemets, dans la note d'ordre du vault ; témoin : une note altérée d'un mot
  (« l acceptent ») est refusée (sortie 1, 01/12).
- Plus aucune occurrence de l'ancienne ligne 24, ni de « la part des candidats qui ont reçu une proposition », ni de
  « N % » dans la v12 (contrôle par script : 0, 0, 0).
- **Variantes écartées, gardées nommées** : `--l24 fiche` (proposition du 30/11) : - Le taux d'accès n'est pas une chance d'être admis. Explique-le avec la phrase que sa fiche te donne, telle quelle, avec son chiffre. Ne le transforme jamais en « tes chances ». ;
  `--l24 a_trou` : - Le taux d'accès n'est pas une chance d'être admis. Pour une formation de Parcoursup, explique-le avec ces mots, N étant le taux de sa fiche : « Sur tous les candidats qui ont postulé à cette formation, N % ont reçu une proposition d'admission, ou en auraient reçu une s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont refusée. » Pour un master, reprends la définition que donne sa fiche. Ne le transforme jamais en « tes chances ».
- **Non joué devant le modèle** : la ligne validée n'a pas été rejouée (Matteo, 16168 : rejeu payant de trop) ; elle
  sera vue au témoin de prod.

## Ligne 47 (B779) : les montants que rend metiers (validée telle que proposée)

- **v11** : - Termine chaque phrase qui donne un fait rendu par metiers par son identifiant entre doubles crochets, tel que l'outil l'écrit, par exemple [[m-3f2a91c0]]. Les seuls montants que rend metiers sont la rémunération d'une formation : cite-les comme tels, jamais comme un salaire de métier.
- **v12** : - Termine chaque phrase qui donne un fait rendu par metiers par son identifiant entre doubles crochets, tel que l'outil l'écrit, par exemple [[m-3f2a91c0]]. metiers rend deux sortes de montants : le salaire du débutant d'un métier selon l'Onisep, à citer tel quel, avec sa précision et en nommant l'Onisep ; la rémunération perçue pendant une formation, à citer comme telle, jamais comme un salaire de métier.
- **Pourquoi** : la v11 dit à Claire que metiers ne rend aucun salaire de métier ; il en rend un pour 885 métiers (base
  9956b97769a3, `fait_metier_lu`, indicateur `salaire_debutant_onisep`, 885 portées distinctes, requête du 30/11), sous le
  gabarit « salaire du débutant selon l'Onisep » (`src/v2/metiers.py`, `V06_SALAIRE`). La rémunération d'une étape
  existe aussi (2 faits `etape_remuneration`, élève fonctionnaire du professorat) : elle reste distincte.

## Hors de la consigne du conseiller : B418, la consigne du résumé (validée telle que proposée)

Le texte de B418 est dans la consigne du résumé de conversation (`src/v2/memoire_textes.json`, clé `resume`, usage
`memoire` de `/v2/court`), appliqué par `docs/memoire/textes_valides.py` ; inchangé depuis le 30/11.

## Empreintes

- prompt v12 : 4e8134864012 (avant : b426e2d6aa04, proposition du 30/11).
- `src_v2_sha` de la branche feat/consigne-v12 : change avec l'empreinte de la v12 dans `src/v2/prompt.py` ; valeur
  dans `src/api/v2.py` (`ATTENDU_V2X`) et `docs/prod/empreintes_attendues.json`. L'assemblage au train la recalcule
  sur l'arbre fusionné.

## La variante v12b (principes généraux) : ÉCARTÉE

Écartée par Matteo le 01/12 (pas de principes généraux). `prompt_conseiller_v12b.txt` et `v12b_depuis_v12.py` restent
pour la trace ; le script part de la v12 proposée du 30/11 (b426e2d6aa04) et refuse la v12 validée. Raisons et mesures :
`CONCEPTION-v12-texte-du-modele.md`.
