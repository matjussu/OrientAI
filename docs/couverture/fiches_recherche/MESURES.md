# Mesures du lot B589 option B (24/11 au soir), toutes à 0 USD

Base servie 6c6761484548 (sha256 du fichier relu le 24/11), main 0e86132e. Sondes et sorties dans `sondes/`.

## 1. Fréquences (avant la conception)

`sondes/proto_lex.py` : 387 fiches (379 `ecole_cle` + 8 concours), 66 923 caractères d'identité. Fréquences de 27
termes : section 5 de CONCEPTION.md.

## 2. Première construction : la règle « un terme » rend du bruit

Premiers rendus (règle de la conception d'origine : un terme discriminant suffit, valeur du diplôme indexée) : le
deuxième appel de Q09 (« Droits d'inscription à l'université pour une licence, montant annuel ») rendait 5 écoles ; Q08
reformulée rendait 3 lignes « Designer Industriel » de RUBIKA (3 fiches homonymes).

## 3. Trois règles comparées (`sondes/variantes.py`, sortie `sondes/variantes.txt`)

15 questions : les 8 appels de Q01, Q07, Q08 et Q09 (arguments du banc et phrases d'élève), plus 7 questions de
procédure témoins. Dédoublonnage (intitulé, établissement) dans les trois.

| Règle | Q01 | Q07b | Q08 modèle | Q08 élève | Q09a | Q09 élève | Questions de procédure qui rendent des fiches |
|---|---|---|---|---|---|---|---|
| V1 : identité, 1 terme | 93 | 87 | 135 | 131 | 213 | 105 | 5 sur 7 (MonMaster 122, admission en master 82, droits 3, PASS/LAS 2) |
| **V2 : identité, min(2, n) termes** | 0 | 0 | 4 | 2 | 48 | 16 | **1 sur 7 (admission en master : 1)** |
| V3 : identité + valeur, min(2, n) | 62 | 0 | 52 | 48 | 48 | 77 | 2 sur 7 (admission en master 62, droits 3) |

Une quatrième règle, contrastive (terme plus fréquent dans les fiches que dans le corpus de procédures,
`sondes/contraste.py`, sortie `sondes/contraste.txt`), rend des fiches sur 4 questions de procédure sur 7 : « licence »
est dans 25 % des fiches avec la valeur indexée, contre 20 % des sections. Écartée.

**Retenue : V2.** Elle reprend la règle « rien trouvé » déjà écrite du lexical du corpus (`Corpus.chercher` : au moins
2 termes de la requête, 1 si elle n'en a qu'un), au lieu d'en inventer une. Je m'arrête de chercher plus loin, parce que
chaque nouvelle règle serait réglée sur ces 15 questions.

Ce que V2 coûte : Q01 et Q07 ne reçoivent rien de ce bloc. Ils restent servis par ce qui était déjà en prod : le renvoi
Q3 A avec ses nombres (Q01) et la jointure des concours par leur nom (Q07, CONFORME au banc du 24/11).

Limite connue, vue sur Q09a : HEC sort sur le mot « Études » de son nom (« Hautes Études Commerciales ») pour une
question qui contient « études ». C'est un lexical, et B723 (sémantique) en est la suite.

## 4. Rendus finaux

`RENDUS.md` (14 appels, produit par `sondes/ecrire_rendus.py`). Ce que le contrôle établit : à chaque appel, le texte
d'après commence à l'octet par le texte d'avant, donc la liste nationale n'est pas changée (D4). Tailles d'ajout de 0 à
1 568 caractères.

## 5. Témoin positif (règle 13, i)

`tests/test_b589_fiches_recherche.py` rejoué sur l'export de main 0e86132e (scratchpad, hors de l'arbre de travail) :
18 rouges sur 19, **tous par un symbole absent**, ce qui ne prouve rien du comportement. D'où l'ajout de
`test_temoin_par_le_comportement`, qui ne dépend que d'identifiants littéraux. Sur main, il rougit par une AssertionError
(« [psup:26291] » absent de la sortie de `chercher_connaissance` sur Q08 en phrase d'élève). Sur la branche, il passe
avec les 19 autres et avec `test_ecoles_moteur.py` : 42 verts, catalogue identique à l'octet compris.

## 6. Adossement des prix

Le vérificateur ne lit que les valeurs structurées (`verificateur.verifier`). Les blocs ajoutent leurs ids à `r.ids`
sans valeurs, comme `bloc_ecoles` : une fiche citée par le brouillon et jamais lue est lue d'office (M5,
`pipeline._a_lire_d_office`), et ses prix sont alors adossés. Ce lot ne crée aucun chemin nouveau. **Non mesuré ici
sur un tour complet** : ce sera visible au banc ciblé (« chiffres_non_adosses » dans la trace).
