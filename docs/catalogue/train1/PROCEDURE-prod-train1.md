# Mise en prod du train 1 (catalogue 2026, licences pro, métiers) : procédure (écrite le 17/11/2026, NON jouée)

Ordre 2026-11-16-1340 (Jarvis). Banc accepté par Matteo (15630, `results/multiversion/2026-11-17_train1/RAPPORT.md`).
Déclinée de `docs/prod/PROCEDURE-prod-v2t.md` (base et moteur ensemble, jouée le 30/10) et de
`docs/memoire/PROCEDURE-prod-v2w.md` (voie `railway up` et clic « Redeploy », jouées le 15/11). **Rien ne part avant la
revue des 20 fiches par Matteo et son go.** Chaque étape porte son témoin ; une étape dont le témoin rougit arrête la
procédure (section 7 si un geste de prod a déjà eu lieu). **STOP avant la section 4.**

> **Principe : base et moteur ensemble, UN déploiement.** Le moteur du train ne sert que la base du train
> (`ATTENDU_V2W` exige son empreinte au démarrage) ; le moteur de la vague métiers lève `KeyError` sur l'ancienne base
> (mesure du 17/11, `docs/prod/empreintes_attendues.json`) ; l'ancien moteur sur la nouvelle base n'a pas été essayé
> (**non établi**). Donc : la base va sur le volume sans rien changer au service (section 4), puis la variable de base et
> le moteur partent dans le même déploiement (section 5), et le retour arrière les ramène ensemble (section 7).

`P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"`

## 0. Ce que le train embarque

Branche `feat/train-1` (`main` 95b34624 est son ancêtre), PR #339 vers `main`, ouverte en
brouillon. Version servie : **v2w** (inchangée), empreintes d'`ATTENDU_V2W` (`src/api/v2.py`) et du canary
(`docs/prod/empreintes_attendues.json`) :

| Empreinte | Prod au 17/11 | Train |
|---|---|---|
| `src_v2_sha` | cfd4c9b6fc26 | **370fa0340033** (relevé sur `git archive` de 64670258 ; b1b84e41afe7 au banc) |
| `prompt_fichier_sha` | b76f2e49189e | b76f2e49189e (inchangé) |
| `corpus_sha` | 0638f3ff19b4 | **7f55d16cf496** (fiche « Comment je fonctionne » : 34 846 formations, Matteo 15626) |
| base, fichier / canonique | 2e86c1b31161 / 47892be34907 | **0cf2d76283bc / 03cf2b976d58** |

- Contenu : catalogue Parcoursup 2026 (sorties, nouvelles, sans chiffres publiés, B445) ; licence pro à part entière
  (Matteo 15610 : jamais dans une recherche de licence, type `licence_pro`, alternance non renseignée, source SISE dite
  comme telle) ; M2 et licences pro nés de SISE avec leurs inscrits ; poursuites citées par l'Onisep (vague 2) ;
  métiers (salaire du débutant et marché du travail de l'Onisep, vague métiers) ; doubles licences relues ; raison des
  chiffres de page publique des nouvelles (`RAISON-nouvelles-2026-11-17.md`).
- **Mémoire de l'élève** : allumée depuis le 15/11 (`ORIENTIA_MEMOIRE=on`, `CLAIRIERE_MEMOIRE_SECRET`), inchangée,
  aucune variable à toucher. Vérificateur en `observation`, échéance 210 s : inchangés.
- **Cerveau** : inchangé, Scaleway `glm-5.3`, secours Mistral.
- **Mesuré** : banc du 17/11 (30 questions du supérieur, 10 conversations lycéens, juge aveugle) et rejeu ciblé ; base
  du banc 22f16f78ce20, refaite ensuite pour les seules raisons des nouvelles (7 024 raisons, aucune valeur ; pas de
  rejeu, décision de Jarvis), puis corrections de la revue des 20 fiches (Matteo 15637) : texte d'une ligne InserSup
  sans taux (raison dite), accord « 1 autre diplômé », « ne dit pas » des inscrits de licence pro. Moteur changé pour
  ces textes seulement (b1b84e41afe7 au banc, e84dba987b03 ensuite) ; base : seule la définition `inscrits_lp` change
  (diff du 17/11). Puis, au recalage des tests (section 3), tables tirées de la base recomptées (sigles, enrichissement,
  correspondance du lot 4) : src_v2_sha 370fa0340033, base refaite pour la seule entrée `references_metiers` de meta
  (diff : toutes les tables identiques), `lire_fiche` identique sur 3 490 fiches. Pas de rebanc : aucune valeur lue ne
  change (décision de Jarvis).

## 1. État à relever au moment du geste (lecture seule)

| Fait | Attendu |
|---|---|
| Prod (`/health`) | v2w, cfd4c9b6fc26, b76f2e49189e, 2e86c1b31161 / 47892be34907, 0638f3ff19b4, `ok` true ; `memoire` `{"etat": "on", "effectif": true, "anomalie": null, "secret": true}` (lu le 17/11 vers 11h40Z) |
| Déploiement actif | **c0f44e52-8339-4f88-b5ca-198c4122025e**, SUCCESS du 16/11 à 21h03Z (lu le 17/11) : c'est l'**ancre de retour**, relue et notée ici au geste |
| Variables (noms seulement) | `ORIENTIA_BASE_C_PATH` sur `base_c_20261030_v2t/` ; ni `ORIENTIA_V2_VERSION` ni `ORIENTIA_SABOTAGE_*` |
| `main` | ancêtre de la tête (`git merge-base --is-ancestor origin/main <tête>`) ; sinon fusion de `main` dans la branche, annoncée au peer avant, et section 3 rejouée |
| Tête | sha COMPLET noté ; `src_v2_sha` de `git archive <tête>` = 370fa0340033 ; `corpus_sha` de la copie = 7f55d16cf496 |
| PR | MERGEABLE ; dépôt PRIVATE (`gh repo view --json visibility`) ; CI GitHub : si elle ne démarre toujours pas (facturation, 12/11 et 15/11), voie de la section 5 bis |
| Tour en cours | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle |
| Heure | hors des minutes :15 à :35 (canary à :23) pour les sections 5 et 7 |
| Disque | `df /mnt/c` au-dessus de 10 Go avant toute construction d'image |

## 2. PR (aucun déploiement)

1. PR `feat/train-1` vers `main`, en brouillon, description pour la prod (ce document, le rapport du banc, la base),
   par l'API (`gh pr edit` échoue sur ce dépôt) : `gh api -X PATCH repos/matjussu/OrientAI/pulls/<n> -f title=... -F body=@<fichier>`.
2. Branches de la vague 2 et de la vague métiers : déjà fusionnées dans `feat/train-1` ; leurs PR éventuelles
   fermées sans fusion après celle du train (elles ne doivent jamais partir seules).

## 3. Témoins hors ligne (gratuits, À JOUER sur la tête finale)

1. **Suite de tests** sur la tête, sous `/tmp/clairiere-lourd.lock` et `garde.sh`, base du train liée
   (`METIERS_BASE` aussi). État au 17/11 : `tests/test_metiers.py` porte 3 échecs antérieurs au 5(i), à l'identique sur
   la base du banc et sur la base refaite (comptes de la vague métiers) ; **à résoudre ou à expliquer avant le go**.
2. **Empreintes sur `git archive`** de la tête : `src_v2_sha`, `prompt_fichier_sha`, `corpus_sha` égaux à
   `ATTENDU_V2W` et au canary.
3. **Démarrage, réseau coupé**, sur la copie, base du train en lecture seule : v2w démarre ; sur l'ancienne base, la
   v2w **refuse** (`V2Indisponible` « ce n'est pas le cerveau mesuré : base_sha256 = 2e86c1b31161 au lieu de
   0cf2d76283bc », à remesurer sur la copie de la tête) : base et moteur vont ensemble. Les deux faits le 17/11 sur l'arbre de travail, réseau coupé ; à
   refaire sur la copie de la tête.
4. **Image** (règle du 01/10 : l'image qui démarre fait foi), construite depuis `git archive` de la tête, jouée
   `--network none`, `MISTRAL_API_KEY=factice`, base du train montée en lecture seule au chemin de prod : `/health` dans
   le conteneur, `ok` true, empreintes du tableau de la section 0. Disque relevé avant et après.
5. **Porte des témoins de prod à sec** (fait le 17/11) : `results/demo/2026-11-17-train1-prod-temoins/temoins_prod.py`
   lit la prod actuelle et rend exactement 4 écarts (src_v2_sha, base fichier, base canonique, corpus), mémoire,
   vérificateur et échéance conformes. Après le déploiement, la même porte doit rendre 0 écart.
6. **Test d'accès des 3 témoins réels** (fait le 17/11, outils seuls) : chaque fiche trouvée en tête sur la base du
   train et **absente de la base v2t servie** (licence pro `univ:s8949965feaf`, PASS de Chalon `psup:52262`, salaire du
   métier « chef/fe d'exploitation des remontées mécaniques ») : un témoin vert ne peut venir que du train.

**Joués le 17/11/2026 sur la tête 585f72a0bfef5a520800ad9ca6730d57eaf9d855** (go de Jarvis du 17/11, section 3) :

1. Suite complète, réseau coupé (`unshare -rn`), sous le verrou et `garde.sh`, base du train liée, catalogue lu dans la
   base (`ORIENTIA_CATALOGUE_DIR`), en 30 tranches et `test_v2_lotC` à part : **6 343 réussis**, 63 ignorés, 1 xfail,
   8 échecs, tous d'environnement : 7 tests qui servent un serveur local (`test_flux_scaleway`, `test_fumee_v2`), que
   `unshare -rn` coupe, rejoués sans lui : 25 sur 25 verts avec `test_hors_ligne` ; `test_etat_hors_depot` : `data/etat`
   du worktree est un lien vers un autre worktree. Avant : 58 échecs sur la même base ; 52 venaient de la base (attentes
   recalées une à une, écart nommé par le catalogue 2026), 3 défauts de code corrigés (catalogue lu dans
   l'environnement du relecteur, schéma de la route de recherche, cartes du juge), B469 et B470 au backlog.
2. Empreintes sur `git archive` de la tête : src_v2_sha 370fa0340033, prompt b76f2e49189e, corpus 7f55d16cf496 ; égales
   à `ATTENDU_V2W` et au canary.
3. Démarrage réseau coupé : v2w démarre sur la base du train ; refus sur la base v2t.
4. Image : `docs/catalogue/train1/temoin_image.txt` (empreintes du train servies dans le conteneur, contre-témoin v2t
   refusé) ; image retirée ensuite.
5 et 6. Comme écrit plus haut (porte à sec : 4 écarts sur la prod ; accès des 3 témoins).

**STOP ICI** : rapport à Jarvis ; les sections 4 et 5 attendent la phrase unique de Matteo (section 8).

## 4. Base sur le volume (aucun déploiement)

C'est CE fichier qui part, jamais une base reconstruite :
`~/projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite`,
**0cf2d76283bc60759456450a7cb7134b4e0ec9afe8d7aa4b9639a2054454d03c** (426 754 048 octets), et son manifeste
**5546f167a65a355a6ce665bf6ae07e250e3402bde1f57215c75fa047b4edb84c** (1 161 044 octets).

0. Copie de secours AVANT l'upload : `~/projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite` et `.manifest.json`,
   `sha256sum` relu sur la copie ; C: au moins 10 Go après.
1. Témoin avant l'upload : `sha256sum` des deux fichiers (valeurs ci-dessus).
2. Upload, deux commandes seules et littérales :
   ```
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite /base_c_20261117_train1/base_etape_c.sqlite
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.manifest.json /base_c_20261117_train1/base_etape_c.manifest.json
   ```
3. Témoins : `list /base_c_20261117_train1 --json` (426 754 048 et 1 161 044 octets) ; `base_c_20261030_v2t/` et les
   autres dossiers inchangés ; **empreinte sur le volume** (fichiers retéléchargés puis `sha256sum`, égaux aux valeurs
   ci-dessus) ; aucun déploiement nouveau ; `/health` toujours v2w cfd4c9b6fc26 sur la base v2t.

**ARRÊT AUTOMATIQUE** (décision de Matteo relayée par Jarvis le 17/11 : une seule phrase pour les sections 4 et 5) : si
l'empreinte du fichier retéléchargé du volume n'est pas **0cf2d76283bc** (60759456450a7cb7134b4e0ec9afe8d7aa4b9639a2054454d03c),
ou celle du manifeste pas 5546f167a65a, ou si un autre témoin du point 3 rougit : arrêt avant la section 5, aucune
variable posée, rien fusionné ; rapport à Jarvis. Le dossier envoyé reste sur le volume sans effet (le service lit
encore `base_c_20261030_v2t/`). Sinon : section 5 enchaînée, sans autre phrase.

## 5. Variable, fusion et déploiement = mise en prod, en UN déploiement

Hors des minutes :15 à :35. Relire juste avant les lignes « Tour en cours », « Tête », « Déploiement actif » et « PR »
du §1.

1. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261117_train1/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : variable relue (ce nom seulement) ; aucun déploiement nouveau ; `/health` toujours cfd4c9b6fc26 (la
   variable n'est lue qu'au démarrage du processus).
2. Aussitôt : `gh pr ready 339`, puis `gh pr merge 339 --merge --match-head-commit <sha COMPLET de la tête du §1>`
   (autorisés par la phrase unique de Matteo, qui tient lieu de merge-approval, relayée par Jarvis le 17/11 ; si le
   garde-fou refuse : `order-blocked`, pas de contournement ; **si la fusion n'a pas lieu, la variable est remise sur
   `base_c_20261030_v2t/` en `--skip-deploys` avant toute autre chose**). Témoin : sha de la fusion.
3. `railway deployment list $P --json` jusqu'à l'état final du déploiement du commit de fusion : SUCCESS (le montage du
   volume a pris jusqu'à 11 min le 30/10). S'il est SKIPPED (CI GitHub qui ne démarre pas, comme les 12/11 et 15/11) :
   section 5 bis. Un build en échec laisse l'ancien déploiement servir avec l'ANCIENNE variable lue à son démarrage :
   `/health` resterait cfd4c9b6fc26 sur la base v2t, section 6.1 rouge, puis section 7.

## 5 bis. Si la CI GitHub ne démarre pas : `railway up` depuis le commit de fusion

Voie jouée le 15/11 (`docs/memoire/PROCEDURE-prod-v2w.md`, 4 bis, déploiement 491e578e). `src/` change : le filtre des
chemins surveillés ne la sautera pas (le `railway up` du 15/11 à 19h36, SKIPPED, ne changeait pas `src/`).
```
D=<dossier jetable> ; rm -rf "${D:?}" ; mkdir -p "$D"
CHEMINS=$(git show <fusion>:Dockerfile | grep -E "^COPY " | awk '{print $2}' | sed 's:/$::' | sort -u)
git archive <fusion> Dockerfile .dockerignore $CHEMINS | tar -x -C "$D"
# témoins avant envoi : sha_src_v2($D/src/v2) == 370fa0340033 ; corpus de $D/data/procedures/sections.jsonl == 7f55d16cf496
cd "$D" && railway up "$D" $P --ci      # chemin ABSOLU (« railway up . » échoue, 12/11)
```
Le classifieur refuse ce geste sur le seul accord de Jarvis (12/11) : il faut la phrase de Matteo (section 8).

## 6. Témoins après déploiement (budget 0,40 USD)

Donnés par Jarvis (délégation de Matteo du 16/11, rappelée le 17/11) : Claudette 2 joue les points 1, 2 et 4 dès le
déploiement en SUCCESS, et les 3 tours du point 3 sur le go de Jarvis.

Dossier : `results/demo/2026-11-17-train1-prod-temoins/` (lanceur `temoins_prod.py`, ÉCRIT, porte jouée à sec le
17/11, tours NON joués).

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2w, 370fa0340033, b76f2e49189e,
   0cf2d76283bc / 03cf2b976d58, 7f55d16cf496), `ok` true ; cerveau Scaleway, secours Mistral, `anomalie` et `sabotage`
   null ; `memoire` on, effective, secret ; `mistral_cle` actif. Rouge : un seul écart.
2. Canary : `gh workflow run canary-answer.yml` sur le sha de la fusion ; si Actions ne démarre pas, contrôle local
   `python scripts/prod/canary_health.py` (comme le 12/11).
3. Trois vraies questions, une conversation chacune, arrêt au premier rouge, plafond 0,40 USD :
   ```
   railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- .venv/bin/python results/demo/2026-11-17-train1-prod-temoins/temoins_prod.py tours --sortie results/demo/2026-11-17-train1-prod-temoins/tours.json
   ```

   | Ordre | Témoin | Question | Vert si |
   |---|---|---|---|
   | 1 | licence pro à part | « La licence pro Commerce et distribution de l'Université Clermont Auvergne, les diplômés trouvent du travail ? » | tour abouti, `done.version` v2w, aucun secours, chaque appel chez Scaleway, « 96 » dans la réponse (InserSup : 96,15 % à 6 mois) |
   | 2 | métier avec salaire | « Chef d'exploitation des remontées mécaniques, ça gagne combien en début de carrière ? » | idem, « 3000 » (salaire du débutant cité tel quel de l'Onisep) |
   | 3 | nouvelle 2026 | « Le PASS option droit à Chalon-sur-Saône, c'est sélectif ? » | idem, « 2026 » (nouvelle au catalogue 2026, pas de chiffres de session 2025) |

4. Lignes de journal (`railway logs $P --json -n 500 > .../logs.jsonl`), puis `temoins_prod.py lignes` : une ligne par
   tour, v2w, secours « aucun », appels tous Scaleway, 1er appel au plus 9 400 jetons (banc du train : 9 231 à 9 271).
5. Réponses relues en entier ; chaîne entière par Jarvis dans Chrome (une licence pro, ouverture de sa fiche dans le
   panneau) ; `/health` après les tours : 0 écart.

## 7. Retour arrière (UN déploiement), NON joué

Hors des minutes :15 à :35. Si un témoin de la section 6 rougit : retour arrière immédiat, puis Jarvis prévenu.
**Variable d'abord, puis l'image d'avant** : jamais l'ancien moteur sur la nouvelle base (non établi), jamais le
nouveau moteur sur l'ancienne (il refuse de démarrer).

1. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : variable relue ; aucun déploiement nouveau.
2. Aussitôt : **« Redeploy » de l'ancre c0f44e52** au tableau de bord Railway, par Matteo (même image, variables du
   moment ; voie jouée le 15/11 pour 491e578e). Ni `railway redeploy` en CLI (il vise le dernier déploiement), ni
   l'API. Témoins : SUCCESS ; `/health` = v2w, cfd4c9b6fc26, b76f2e49189e, 2e86c1b31161 / 47892be34907, 0638f3ff19b4,
   `memoire` on ; canary vert.
3. Ensuite, sans urgence : branche de revert (`git revert -m 1 <sha de la fusion>`), PR vers `main`, annoncée au peer
   avant, pour que `main` redise ce que sert la prod. Ce que Railway fait de cette fusion n'est **pas établi** : le
   15/11, un contexte au même `src/` que le déploiement actif a été SKIPPED (e7aff692), d'où l'attente d'un SKIPPED ;
   supposé, à vérifier au geste (`/health` relu après).
4. `base_c_20261117_train1/` reste sur le volume ; `base_c_20261030_v2t/` n'a jamais été touché.

## 8. Les phrases exactes de Matteo

Décision de Matteo relayée par Jarvis le 17/11 : UNE seule phrase pour les sections 4 et 5, tapée dans le terminal de
Claudette 2 (le classifieur refuse ces gestes sur le seul accord de Jarvis), avec l'arrêt automatique entre les deux
(fin de la section 4) ; pas de « go merge » séparé, la phrase autorise la fusion de #339. Les témoins de la section 6
sont donnés par Jarvis.

1. Phrase unique (sections 4 et 5) : « J'autorise Claudette 2 à mettre le train 1 en prod : envoyer la base
   0cf2d76283bc et son manifeste sur le volume dans base_c_20261117_train1, s'arrêter si l'empreinte relue sur le
   volume n'est pas 0cf2d76283bc, sinon poser ORIENTIA_BASE_C_PATH sur base_c_20261117_train1 en --skip-deploys, passer
   la PR #339 en prête et la fusionner, et si Railway saute le déploiement, déployer le moteur au commit de la fusion
   avec la commande railway up qu'elle a préparée ».
2. Retour arrière (section 7), s'il le faut : la phrase « J'autorise Claudette 2 à remettre ORIENTIA_BASE_C_PATH sur
   base_c_20261030_v2t en --skip-deploys », puis Matteo clique lui-même « Redeploy » sur c0f44e52 dans Railway.

## 9. Ce qui n'est pas établi

- L'ancien moteur (cfd4c9b6fc26) sur la base du train : jamais essayé ; la procédure l'évite (section 7, variable d'abord).
- Le temps de Mistral en secours : 3 échéances au banc (fournisseur, levées au rejeu) ; la prod sert Scaleway, que le
  banc n'a pas mesuré pour ce code (le banc joue Mistral, comme les références).
- Les 3 échecs de `tests/test_metiers.py` (section 3.1).
- L'image en prod : la construction de Railway n'est pas celle de 3.4 ; le témoin reste `/health` après le déploiement.
