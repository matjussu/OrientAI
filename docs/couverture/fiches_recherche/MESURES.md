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
d'après commence à l'octet par le texte d'avant, donc la liste nationale n'est pas changée et le bloc vient à part,
jamais mêlé à elle (ce qu'exige D4, Matteo 15706). Tailles d'ajout de 0 à
1 568 caractères.

## 5. Témoin positif (règle 13, i)

`tests/test_b589_fiches_recherche.py` rejoué sur l'export de main 0e86132e (scratchpad, hors de l'arbre de travail) :
18 rouges sur 19, **tous par un symbole absent**, ce qui ne prouve rien du comportement. D'où l'ajout de
`test_temoin_par_le_comportement`, qui ne dépend que d'identifiants littéraux. Sur main, il rougit par une AssertionError
(« [psup:26291] » absent de la sortie de `chercher_connaissance` sur Q08 en phrase d'élève). Sur la branche, il passe
avec les 19 autres et avec `test_ecoles_moteur.py` : 42 verts, catalogue identique à l'octet compris.

## 6. Adossement des prix

Le vérificateur ne lit que les valeurs structurées (`verificateur.verifier`). La part réservée ajoute ses ids à
`r.ids` sans valeurs, comme `bloc_ecoles`.

**Hypothèse DÉMENTIE par le banc du 24/11** (passage 1 de Q08, `results/multiversion/2026-11-24_b589_q08_p1`, trace
`verificateur` et `verifications`). J'avais écrit ici, sans l'avoir mesuré, qu'une fiche citée et jamais lue serait lue
d'office (M5, `pipeline._a_lire_d_office`) et que ses prix seraient alors adossés. Mesure : la réponse cite les prix de
3 fiches du bloc (8 600, 11 000, 11 000 euros), et **0 sur 3 sont adossés**. En mode `observation`, celui de la prod, le
vérificateur NOTE la lecture d'office (`lecture_office` : psup:26163, psup:26224) sans l'exécuter, et le premier
brouillon est servi ; psup:26291 n'y figurait même pas, parce qu'il porte déjà un chiffre (son taux d'accès dans les
bornes de la recherche, condition `i not in chiffres` de `_a_lire_d_office`). Les prix cités sont justes, mais aucun
n'est adossé. Le même défaut existe dans `bloc_ecoles` et `bloc_d4`, antérieurs au lot : aucun des trois blocs ne déclare
de valeurs (lecture du code du 24/11, non mesuré sur un tour). Décision de Jarvis (24/11) : livré tel quel, la prod
étant en observation ; correctif au backlog, B725, PRÉALABLE au passage du vérificateur en mode actif.

## 7. Après la relecture indépendante de Jarvis (24/11), `RENDUS-2.md`

**Bloquant 1 (Q09a, 3 masters de HEC).** Le principe demandé (« au moins un terme apparié dans l'intitulé ou le type,
pas dans le nom de l'établissement ») **ne suffisait pas**. Mesure (`o.fiches_titre` des 3 fiches de HEC) : « diplom » est
dans leur titre (« diplôme en marketing », « diplôme en management stratégique ») ou dans leur libellé de type (« école
spécialisée, diplôme à grade »), et « etude » dans le nom de l'école. Les trois passaient la condition. Retenue, la forme
stricte du même principe : **le compte des min(2, n) termes se fait sur le titre seul** (programme sans le préfixe
« <établissement> : » des fiches `univ:e`, 154 sur 154, plus le libellé de type ; pour un concours, son nom). Le nom de
l'établissement ne sert plus qu'au BM25. Levier `fiches_recherche_par_etablissement`.

| Appel | RENDUS (passe 1) | RENDUS-2 |
|---|---|---|
| Q09a | 5 fiches, dont 3 masters de HEC | 37 trouvées, 5 montrées, plus aucune de HEC ; 2 bachelors, puis 3 programmes intitulés « diplôme d'études supérieures » (Excelia, ESRA, Audencia) : les mots sont ceux du titre, mais leur pertinence pour un bachelor est faible (limite du lexical, B723) |
| Q08 reformulée | RUBIKA x2 (sur « privé », tiré de son nom, point 3), Besign, Nantes Atlantique | Besign, Nantes Atlantique (2 trouvées) : RUBIKA ne sort plus ; Q08 n'est pas cassé, 2 écoles de design nommées avec leur valeur |
| Q08, phrase de l'élève | Besign, Nantes Atlantique | inchangé, avec le total dans l'en-tête |
| « admission en master » (T3) | EM Lyon, Master in Finance | **inchangé** : « master » et « admission » sont dans son titre et son libellé de type ; le principe ne règle pas le point 5 |
| Q08, part réservée | Camondo x2, Émile Cohl, Troyes x2 (par id) | **Nantes Atlantique, Strate, Troyes x2, Camondo** (rangées par le message de l'élève, point 4) |
| Q07-cf (commerce, statut privé) | 5 EGC par id | rangées par « Je cherche une école de commerce privée » : 2 « Bachelor in Business » en tête, puis des EGC (seul « privé » est discriminant) |
| 6 autres appels | rien | rien |

**Point 2** : l'en-tête dit le total et que c'est une recherche par mots (« Fiches d'écoles et de concours trouvées par
les mots de la question : N trouvée(s), en voici k (une recherche par mots, pas la liste complète : chercher_formations
pour la liste entière, lire_fiche pour une fiche) »).

**Point 6** (EGC Guyane, « prix de la 1re année : 5 500 euros », vrai mais partiel, `_prix_court`, antérieur au lot) : B724.

Tests : 26 dans `tests/test_b589_fiches_recherche.py` (bloquant 1, point 3, en-tête, part réservée rangée et leurs leviers
compris), 48 verts avec `test_ecoles_moteur.py`.

## 8. Le principe du terme le plus rare, puis l'option A (24/11)

Contre-relecture de Jarvis sur fbd1a0d9 : bloquant restant sur Q09a (ESRA, Excelia, Audencia sortent par « diplom » et
« etude »). Principe demandé : le terme le plus rare de la question, parmi ceux présents dans l'index des titres, doit
figurer dans le titre. Mesure (`sondes/rare.py`, fréquences dans les 387 titres) :

| Appel | Termes discriminants : titres qui les portent | Terme le plus rare |
|---|---|---|
| Q09a | bachelor 92, diplom 159, **etude 63** | « etude », pas « bachelor » : Q09a inchangé |
| admission en master | passe 1, admission 123, master 3 | « passe », un mot vide |
| Q01 | bachelor 92 | bachelor |
| Q07b | concour 8, admission 123 | concour |
| Q08 (deux formes) | design 13, diplom 159 | design |
| Q09b | droit 2 | droit |
| PASS/LAS | acces 1, pass 1 | acces |
| MonMaster | diplom 159 | diplom |

Sur les 14 appels, seul « admission en master » change (`sondes/rendus_apres_terme_rare.json`), et c'est par le mot vide. Le patch
essayé est gardé dans `sondes/terme_le_plus_rare.patch`, non appliqué.

**Lecture** : les questions reformulées par le modèle portent des mots génériques (« diplôme », « études »,
« admission ») qui sont aussi rares, ou plus rares, dans les titres que le mot qui compte ; trois principes successifs
(un terme, deux termes sur le titre, terme le plus rare) n'ont pas tenu sur Q09, et chacun se réglait de fait sur ces 15
questions. **Option A** (recommandation de Jarvis, soumise à Matteo, 16014) : le bloc sous `chercher_connaissance` est
retiré et passe à B723 (sémantique) ; la part réservée de `chercher_formations` reste (elle travaille sur les propres
filtres du modèle ; contre-relecture : Strate en 2e position sur Q08). Q08 reste couvert par le chemin qu'il a pris au
banc ; Q01 et Q07 restent servis par la prod.

Réserve du relecteur, mesurée (`sondes/vide.py`) : sans état, ou avec un état sans message, la part réservée est dans
l'ordre des ids (Q08 : Camondo x2, Émile Cohl, Troyes x2). C'est un comportement connu, gardé par
`test_sans_mot_discriminant_l_ordre_des_ids` ; en prod, le message de l'élève est ajouté avant les outils
(`pipeline._repondre`). `RENDUS-3.md` : les 11 appels de `chercher_connaissance` sont identiques à main à l'octet.

Tests de l'option A : 10 dans `tests/test_b589_fiches_recherche.py`, 32 verts avec `test_ecoles_moteur.py` ; le témoin
`test_temoin_par_le_comportement` rougit sur main par une AssertionError (Camondo absent des 10 listés).
