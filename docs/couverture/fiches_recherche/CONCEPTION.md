# B589 option B : les fiches d'école et de concours dans la recherche (conception, 24/11 au soir)

> **Amendements après le GO de Jarvis (24/11)**, détail et chiffres dans `MESURES.md` :
> 1. Arbitrages : (a) Strate est un exemple, pas une exigence ; (b) le seuil de la moitié est accepté, et il n'est PAS
>    un réglage sur le banc (aucune sortie de banc lue pour le choisir) ; (c) A ne corrige pas Q08 quand le modèle part
>    directement sur `chercher_formations`. D'où un second bloc, dans ce lot.
> 2. **Règle de sélection changée à la construction** : la règle « un terme discriminant suffit » de la section 3 rendait
>    des fiches sur 5 questions de procédure sur 7. Elle est remplacée par la règle déjà écrite du lexical du corpus,
>    min(2, n) termes, sur l'**identité seule** (la valeur du diplôme n'est plus indexée, seulement affichée), avec une
>    ligne par couple (intitulé, établissement). Levier ajouté : `fiches_recherche_un_terme`.
> 3. **Part réservée sous `chercher_formations`** (arbitrage (c)) : la liste nationale est rangée par id
>    (`base_c/outils.py`, `ORDER BY f.id`) et tronquée. Les fiches d'école de la recherche que la liste ne montre pas
>    viennent dans un bloc à part (« Formations d'école de cette recherche, avec la valeur de leur diplôme et leur prix », 5 lignes, puis « … et
>    N autre(s) »), seulement si la liste est tronquée. Levier `ecoles_liste_absentes`. Q08 : 31 fiches, dont Camondo,
>    Émile Cohl et Troyes listées.
>    **Correction du 24/11 au soir** : j'avais écrit ici que réordonner la liste « contredirait D4 (« la liste nationale
>    n'est jamais changée », Matteo 15706) ». C'est FAUX : cette phrase n'est pas le texte de D4, elle vient d'un
>    commentaire d'en-tête de `src/v2/ecoles.py` (l. 17). D4 (Matteo 15706, `docs/catalogue/v3b/CONCEPTION-couche-1.md`, l. 210 et 355) : un diplôme d'école de même valeur sort « dans un bloc séparé sous les licences, avec son prix, jamais mêlé » : D4 interdit de MÊLER les écoles à la liste,
>    pas de RANGER la liste par pertinence. La part réservée reste un bloc séparé, donc compatible avec D4 ; ranger la
>    liste nationale l'est aussi (B722, Matteo 16023).
> 4. **Option A (24/11 au soir, recommandée par Jarvis, soumise à Matteo, 16014)** : après trois principes de sélection
>    qui n'ont pas tenu sur Q09 (MESURES.md, sections 7 et 8), le bloc sous `chercher_connaissance` est **retiré** et
>    passe à B723. Le lot se réduit à la part réservée sous `chercher_formations`, rangée par les mots du message de
>    l'élève (point 4 de la relecture), ordre des ids sans message (comportement connu). La sortie de
>    `chercher_connaissance` est identique à main, à l'octet (RENDUS-3.md). Les sections 2 et 3 ci-dessous décrivent le
>    mécanisme retiré ; elles restent pour la trace.

Ordre 2026-11-24-1805 (Matteo 16006). Écrit avant tout code, sur `origin/main` 0e86132e, base servie 6c6761484548
(`_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite`, sha256 relu le 24/11). Mesures à 0 USD, sondes dans
le scratchpad de la session, rejouables (section 5).

## 1. Ce que dit la mesure

**Q08 n'est pas un défaut d'accès, c'est un défaut de classement.** Trace du banc du 24/11
(`results/multiversion/2026-11-24_fiches_justes`, V3B-Q08) : le modèle a appelé `chercher_formations` avec
`domaines ["arts"]`, `types ["dn_made","dna","ecole_art","titre_pro"]`, `limite 10`. Strate (psup:26224, « Diplôme
visé », 11 000 euros par an) était dans les 430 résultats, mais la liste est tronquée aux 10 premiers (DNA, DN MADE) et
les fiches d'école n'y ont aucun rang propre. Le renvoi Q3 A a bien été lu, et le modèle a cherché. Il n'a simplement rien
vu. Un mécanisme qui fait remonter les fiches **dans la sortie de `chercher_connaissance`** règle ce cas sans dépendre
de la seconde recherche.

**L'index sémantique** (`data/procedures/embeddings-mistral-embed-2312-page.npz`, 337 x 1024 float32, 1,44 Mo) est
versionné dans le dépôt et copié dans l'image (`Dockerfile`, ligne 41 : `COPY data/procedures/`). Il est lié à
l'empreinte de `sections.jsonl`. La base C, elle, vit sur le volume Railway.

**Les fiches** : 379 formations portent `ecole_cle` (140 visées sans grade, 96 au grade de licence, 143 au grade de
master), plus les 8 nœuds `concours:*`. Le texte d'identité (intitulé + établissement + libellé de type, et pour un
concours son nom + ses écoles) fait 66 923 caractères au total, soit 172 en moyenne.

## 2. Les deux mécanismes comparés

| | A. Jointure lexicale déterministe | B. Index sémantique des fiches |
|---|---|---|
| Construction | FTS5 en mémoire à l'ouverture, depuis la base servie (comme le lexical du corpus) | appel payant `mistral-embed-2312` : environ 20 000 jetons, soit environ 0,002 USD au tarif de la docstring `embedder` (0,1 USD par million), 13 requêtes de 32, moins d'une minute (estimation : 3,5 caractères par jeton, non mesuré) |
| Disque | 0 | environ 1,6 Mo (387 x 1024 x 4 octets), dans l'image |
| Déploiement | code seul | code + npz dans l'image, **lié à une base qui vit sur le volume** : un changement de base périme l'index. Il faut une empreinte des textes indexés, recalculée à l'ouverture, et une extinction signalée dans `/health` |
| Coût par tour | 0 | 0 appel de plus (le vecteur de la question est déjà calculé en mode mixte) |
| Pertinence | règle écrite sur la fréquence des termes (section 3) | seuil de cosinus à régler par une règle écrite **sur un jeu étiqueté qui n'existe pas** (G6 ne donne que le côté « hors sujet », `embeddings_questions_g6.npz`) |
| Paraphrase | manquée : « graphisme » ne trouve aucune fiche (fréquence 0), alors que « Design graphique » existe | couverte (supposé, non mesuré) |
| Repli | sans objet | en panne d'embedding, il faudrait de toute façon A |

**Recommandation : A ce soir.** B coûte un calibrage honnête (jeu étiqueté, règle écrite avant la mesure, puis un
mécanisme d'empreinte base/index) que la soirée ne permet pas de faire proprement. B devient un item de backlog (B723),
à ouvrir si le banc montre des ratés de paraphrase.

## 3. Mécanisme A

Dans `ecoles.apres_outil`, au même crochet que le renvoi Q3 A : après un `chercher_connaissance` sans erreur, de thème
T3, T5 ou **sans thème**. (Banc du 24/11 : le deuxième appel de Q09 était sans thème. L'élargir n'ajoute du bruit que si la
règle de fréquence trouve un terme discriminant.)

1. **Index** : un FTS5 en mémoire, construit une fois à l'ouverture (`charger`), sur les 379 fiches et les 8 concours.
   Texte d'une fiche : intitulé, établissement, libellé de type, et **la valeur du diplôme dans les mots du renvoi en
   prod** (« visée par l'État sans grade », « au grade de licence », « au grade de master »). C'est une propriété de la
   fiche. Sans elle, « bachelor, ça vaut une licence ? » ne distingue rien (« licence » a une fréquence de 0 sur
   l'identité seule).
2. **Termes** : `connaissance.termes_requete(question)`, la même racinisation que le corpus.
3. **Règle de pertinence** : un terme est **discriminant** s'il apparaît dans au plus la moitié des fiches indexées.
   Une fiche n'est gardée que si elle contient au moins un terme discriminant. **Honnêteté sur la règle** : le seuil de la
   moitié est posé après avoir vu les fréquences de 27 termes (section 5). Il sépare deux groupes sans valeur
   intermédiaire dans ce relevé : d'un côté « ecole » 385, « bac » 384, « commerc » 318, de l'autre « diplom » 164,
   « admission » 123, « bachelor » 96, « design » 14, « concour » 8. Il n'a été réglé sur aucune sortie de banc.
4. **Classement** : BM25, puis identifiant. **5 fiches au plus.** On exclut les concours déjà joints par leur nom
   (`concours_joints`).
5. **Rendu**, à la suite du renvoi : « Fiches qui correspondent à la question (à lire avec lire_fiche) : », puis une
   ligne par fiche. Pour une école, c'est la ligne de `bloc_ecoles` (`_ligne` : id, intitulé, établissement, commune,
   `prix_court`) suivie de sa valeur dans les mêmes mots. Pour un concours, c'est la ligne déjà servie par
   `trouver_formation`. Les ids rejoignent `r.ids` comme dans `bloc_ecoles`, et aucune phrase neuve n'est écrite.
6. **Taille** : environ 900 caractères au plus par appel (5 lignes de 180). L'ENTREE_MAX du premier appel (catalogue)
   ne change pas, et le catalogue reste identique à l'octet.

Ce que la sonde rend sur les phrases du banc (identité seule, avant l'ajout de la valeur, section 5) :
- Q08, phrase de l'élève : Besign (grade de master), Nantes Atlantique (grade de master), **Strate** (visé),
  Troyes, Camondo ;
- Q08, reformulation du modèle : des fiches de design (Designer industriel, jeu vidéo, Besign), mais pas Strate dans
  les 6 premières. L'attendu dit « exemples tirés des fiches, Strate », et je le lis comme un exemple, pas comme une
  exigence. **À trancher par Jarvis** ;
- Q07 : les 5 concours de commerce d'abord (Passerelle, ACCÈS, Ecricome x3) ;
- Q09 : des bachelors de gestion (le terme « gestion » a une fréquence de 38) ;
- Q01 : des bachelors à égalité, départagés par l'identifiant (arbitraire). Avec la valeur dans le texte, ce sont les
  bachelors au grade de licence qui sortent, et ce sont les seuls qui répondent « oui » à « ça vaut une licence ».

Leviers (règle 9) : `fiches_recherche_absentes` (aucun bloc) ; `fiches_recherche_sans_seuil` (la règle de fréquence est
ignorée, et « école de commerce » doit alors lister des fiches : le test de la règle doit rougir).

Tests (hors ligne, base servie, montage habituel) : Q08 en phrase d'élève rend Strate ; « école de commerce » seul ne rend
aucun bloc ; « graphisme » ne rend rien, ce qui est le témoin de la limite connue de A ; les deux leviers rougissent ; le
catalogue est identique à l'octet ; un prix lu dans le bloc est adossé (vérificateur), comme dans `bloc_ecoles`.

## 4. Chemin de prod et retour arrière

Branche `feat/b589-fiches-recherche`, PR moteur, relecture indépendante (Jarvis lance les relecteurs), suite locale par
paquets (montage `suite-fiches-justes-2026-11-24-b`, p07 et test_domaines test par test), banc ciblé Q01, Q07, Q08, Q09
(devis avant, sur go), puis fusion sur la phrase de Matteo. Railway redéploie main **sans toucher au volume ni à la base**.
Témoins : `/health` (`src_v2_sha` neuf, `base_sha_fichier` toujours 6c6761484548) et une sonde gratuite hors ligne.

Retour arrière : revert de la fusion sur main. Railway redéploie l'ancien code (référence : l'ancien déploiement est
retiré, donc le retour se fait par revert). Aucune donnée n'est à restaurer.

## 5. Traces

Sonde lexicale : `proto_lex.py` (scratchpad de la session ; à recopier dans `docs/couverture/fiches_recherche/` avec
sa sortie au moment de la construction). Fréquences relevées le 24/11 sur 387 fiches : bachelor 96, licenc 0, concour
8, admission 123, ecole 385, commerc 318, bac 384, bts 0, design 14, diplom 164, eco 385 (le préfixe « eco » prend
« école »), gestion 38, prive 10, communic 6, architect 2, graphism 0, journalism 1.

## 6. Décisions pour Matteo (relayées par Jarvis)

| N° | Décision | Ce qu'il faut savoir pour trancher |
|---|---|---|
| B722 | ~~Donner un rang à la liste nationale de `chercher_formations` ?~~ **Tranché par Matteo (16023) : TRÈS IMPORTANT, prochain lot, avec B723** | La liste est rangée par identifiant (`base_c/outils.py`, `ORDER BY f.id`) : sur toute question large, une fiche pertinente tombe après la coupure (Q08 du banc du 24/11 : Strate dans les 430 résultats, pas dans les 10 listés). Compatible avec D4 : D4 (Matteo 15706, `docs/catalogue/v3b/CONCEPTION-couche-1.md`, l. 210 et 355) : un diplôme d'école de même valeur sort « dans un bloc séparé sous les licences, avec son prix, jamais mêlé » ; D4 interdit de mêler, pas de ranger. (Ma question d'avant, « jamais mêlée ou jamais réordonnée ? », reposait sur une citation fausse de D4, corrigée en tête de ce document.) |
| B723 | Passer la recherche des fiches en sémantique ? | La jointure lexicale de ce lot ne connaît pas les paraphrases (« graphisme » : 0 fiche) et confond un mot du nom (« études » rend HEC). Le sémantique coûte peu à construire (environ 0,002 USD, estimé), mais il demande d'abord un jeu de questions étiquetées pour régler son seuil honnêtement. |
