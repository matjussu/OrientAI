# Mise en prod du lot A après prépa : procédure (écrite le 21/11/2026, NON jouée)

Ordre 2026-11-21-1235 (Jarvis). Déclinée de `docs/catalogue/revue/PROCEDURE-prod-moteur-relecture.md` (moteur seul,
18/11) et des témoins de la mise en prod V3b du 20/11 (`results/demo/2026-11-20-v3b-prod-temoins/RAPPORT.md`, branche
`docs/v3b-prod-temoins`). **Rien ne part sans la phrase unique de Matteo (section 8).** Chaque étape porte son témoin ;
une étape dont le témoin rougit arrête la procédure (section 7 si un geste de prod a déjà eu lieu).

> **Principe : du code seul.** Base, consigne et corpus inchangés. Changent : `src/v2` (moteur, données à plat
> `prepas_chaine.json`, `prepas_scei_2026.json` à la place de `prepas_scei_2025.json`), `src/collect/prepas.py` (hors
> image servie : il construit les données), `src/api/v2.py` (empreinte attendue, C6) et le catalogue d'outils servi
> (+44 caractères, section 9). Aucune variable, aucun fichier sur le volume. La fusion ne déploie pas (CI GitHub qui ne
> démarre pas, 12/11 à 20/11) : déploiement par `railway up` depuis le commit de fusion (section 5).

`P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"`

## 0. Ce que la PR embarque

Branche `docs/apres-prepa-lot-a`, PR brouillon **#347** vers `main`. Version servie : **v2w** (inchangée).

| Empreinte | Prod au 20/11 21h47 (témoins V3b) | PR |
|---|---|---|
| `src_v2_sha` | d496e341b0b5 | **48e853905c25** (C6 du 21/11, `git archive` de 5236f4c6, après les retouches du banc éclaireur) |
| `prompt_fichier_sha` | b76f2e49189e | b76f2e49189e (inchangé) |
| `corpus_sha` | 1c66a8112920 | 1c66a8112920 (inchangé) |
| base, fichier / canonique | 6c6761484548 / 32ea3ed05ef4 | inchangée |

Contenu : `CONCEPTION-lot-a.md` (validée par Jarvis le 21/11, arbitrages 1 à 4 et demandes a, b, c), tests et leviers
dans `tests/test_prepas_lot_a.py`, test d'accès `lot-a/TABLEAU-acces-lot-a.md`, sorties de relecture `lot-a/relecture/`.

## 1. État à relever au moment du geste (lecture seule)

| Fait | Attendu |
|---|---|
| Prod (`/health`) | v2w, d496e341b0b5, b76f2e49189e, 6c6761484548 / 32ea3ed05ef4, 1c66a8112920, `ok` true ; cerveau Scaleway, secours Mistral ; mémoire on (à relire au geste) |
| Déploiement actif | **0688b624-f8e4-4565-9e2e-84d7c088baa5**, SUCCESS du 20/11 à 21:47:14 : c'est l'**ancre de retour**, relue et notée ici au geste |
| Variables (noms seulement) | `ORIENTIA_BASE_C_PATH` sur `base_c_20261119_v3b/` ; ni `ORIENTIA_V2_VERSION` ni `ORIENTIA_SABOTAGE_*` |
| `main` | ancêtre de la tête (`git merge-base --is-ancestor origin/main <tête>`) ; sinon fusion de `main` dans la branche, annoncée au peer avant, et section 3 rejouée |
| Tête | sha COMPLET noté ; `src_v2_sha` de `git archive <tête>` = 48e853905c25 (C6) |
| PR | MERGEABLE ; dépôt PRIVATE (`gh repo view --json visibility`) ; base de la PR = `main` |
| Tour en cours | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle |
| Heure | hors des minutes :15 à :35 (canary à :23) pour les sections 5 et 7 |
| Disque | `df /mnt/c` au-dessus de 10 Go |
| Base de référence en lecture seule | `~/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite` est en `-r--r--r--` depuis le 21/11 (`chmod a-w`, validé par Jarvis) : la suite locale du lot la lit par des liens, et aucun test ne doit pouvoir l'écraser. Un refus d'écriture sur ce fichier est voulu. Retour : `chmod u+w`, seulement si une étape doit vraiment l'écrire, ce qu'aucune de cette procédure ne fait |

## 2. PR (aucun déploiement)

Description de la PR pour la prod par l'API (`gh pr edit` échoue sur ce dépôt sans rien écrire) :
`gh api -X PATCH repos/matjussu/OrientAI/pulls/<n> -F body=@<fichier>`.

## 3. Témoins hors ligne (gratuits, joués sur la tête finale)

1. **Suite locale complète** (`docs/catalogue/v3b/construction/suite_locale.sh`, un fichier par processus, sous
   `/tmp/clairiere-lourd.lock`, garde mémoire et disque, base servie) : 0 échec. Compte rendu à poser ici.
2. Empreintes sur `git archive` de la tête : `src_v2_sha` égal à `ATTENDU_V2W` et à `docs/prod/empreintes_attendues.json`.
3. Test d'accès du lot (`lot-a/acces_lot_a.py` sur `git archive` de la tête, juge `lot-a/verdict_lot_a.py`) : 0 case
   rouge ; témoin du juge sur la sortie de main : des cases rouges (47 le 21/11).
4. Banc éclaireur (12 questions, plafond 1,50 USD), **sur go explicite de Jarvis après la relecture** : lecture, et
   `ENTREE_MAX` du lanceur des témoins = plus haute entrée du 1er appel mesurée + 150 (règle B473).

## 4. (sans objet : aucune base, aucune variable)

## 5. Fusion puis déploiement par `railway up` = mise en prod

Hors des minutes :15 à :35. Relire juste avant les lignes « Tour en cours », « Tête », « Déploiement actif » et « PR »
du §1.

1. `gh pr ready <n>`, puis `gh pr merge <n> --merge --match-head-commit <sha COMPLET de la tête du §1>` (autorisés par la
   phrase unique de Matteo, qui tient lieu de merge-approval ; si le garde-fou refuse : `order-blocked`, pas de
   contournement). Témoin : sha de la fusion.
2. `railway deployment list $P --json` : si un déploiement du commit de fusion part et finit SUCCESS, passer au 4 ;
   s'il est SKIPPED (attendu) : 3.
3. `railway up` depuis le commit de fusion (voie jouée le 15/11 et le 20/11) :
   ```
   D=<dossier jetable> ; rm -rf "${D:?}" ; mkdir -p "$D"
   CHEMINS=$(git show <fusion>:Dockerfile | grep -E "^COPY " | awk '{print $2}' | sed 's:/$::' | sort -u)
   git archive <fusion> Dockerfile .dockerignore $CHEMINS | tar -x -C "$D"
   # témoin avant envoi : sha_src_v2($D/src/v2) == 48e853905c25 (C6) ; $D/src/v2/prepas_scei_2026.json présent,
   # prepas_scei_2025.json absent
   cd "$D" && railway up "$D" $P --ci      # chemin ABSOLU (« railway up . » échoue, 12/11)
   ```
4. Témoin : `railway deployment list $P --json` jusqu'à l'état final, SUCCESS. Un build en échec laisse 0688b624
   servir : `/health` resterait d496e341b0b5, section 6.1 rouge, rapport à Jarvis (rien à défaire en prod).

## 6. Témoins après déploiement (budget 0,40 USD, go de Jarvis du 21/11)

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2w, 48e853905c25, b76f2e49189e,
   6c6761484548 / 32ea3ed05ef4, 1c66a8112920), `ok` true ; cerveau Scaleway, secours Mistral, `anomalie` et `sabotage`
   null ; mémoire on ; `mistral_cle` actif. Rouge : un seul écart.
2. Canary local (`scripts/prod/canary_health.py`, Actions GitHub bloquées) : vert.
3. Trois vraies questions, une conversation chacune, arrêt au premier rouge, plafond 0,40 USD, VERSION v2w, ENTREE_MAX
   9 501 lu dans `results/multiversion/2026-11-21_apres_prepa_lot_a/entree_max.json` : lanceur
   `docs/catalogue/apres-prepa/lanceurs/temoins_prod_lot_a.py` (ÉCRIT le 21/11, non joué). Tours : PCSI du lycée du Parc,
   places en PC au concours Mines-Ponts (« 417 ») ; ECG, places à la BCE et l'ECT (« ECT ») ; B/L hors lot, aucun nombre
   de places (chaînes interdites). Discriminance des critères, outils seuls, moteur servi contre tête :
   `docs/catalogue/apres-prepa/lanceurs/TEMOINS-discriminance.md`.
   ```
   railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- .venv/bin/python docs/catalogue/apres-prepa/lanceurs/temoins_prod_lot_a.py tours --entree-max results/multiversion/2026-11-21_apres_prepa_lot_a/entree_max.json --sortie results/demo/<date>-lot-a-prod-temoins/tours.json
   ```
4. Lignes de journal (`railway logs $P --json -n 500`) : une ligne par tour, v2w, secours « aucun » ; 1er appel au plus
   `ENTREE_MAX` du lanceur (B473 : témoin, pas motif de retour arrière à lui seul).
5. Réponses relues en entier ; `/health` après les tours : 0 écart.

## 7. Retour arrière (UN déploiement), NON joué

Hors des minutes :15 à :35. Si un témoin de la section 6 rougit : retour arrière immédiat, puis Jarvis prévenu. Aucune
variable à remettre : la base et la consigne n'ont pas changé.

1. **« Redeploy » de l'ancre 0688b624** au tableau de bord Railway, par Matteo (même image, variables du moment ; voie
   jouée le 15/11). Ni `railway redeploy` en CLI (il vise le dernier déploiement), ni l'API. Témoins : SUCCESS ;
   `/health` = v2w, d496e341b0b5, b76f2e49189e, 6c6761484548 / 32ea3ed05ef4, 1c66a8112920 ; canary vert avec ces
   empreintes (il lit `main` : rouge tant que le revert n'y est pas, attendu).
2. Ensuite, sans urgence : branche de revert (`git revert -m 1 <sha de la fusion>`), PR vers `main`, annoncée au peer
   avant, pour que `main` redise ce que sert la prod. Le revert remet `prepas_scei_2025.json` (le fichier est dans
   l'historique) : retirer SCEI reste un seul geste dans les deux sens.

## 8. La phrase exacte de Matteo

UNE seule phrase, tapée dans le terminal de Claudette 1 (le classifieur refuse ces gestes sur le seul accord de Jarvis) ;
elle tient lieu de merge-approval. Les témoins de la section 6 sont donnés par Jarvis.

1. Phrase unique (section 5) : « J'autorise Claudette 1 à mettre en prod le lot A après prépa : passer la PR #347 en
   prête et la fusionner à sa tête vérifiée, puis, si Railway saute le déploiement, déployer le commit de la fusion avec
   la commande railway up qu'elle a préparée, et jouer les témoins jusqu'à 0,40 USD ».
2. Retour arrière (section 7), s'il le faut : Matteo clique lui-même « Redeploy » sur 0688b624 dans Railway.

## 9. Ce qui n'est pas établi

- La marge du 1er appel : le catalogue servi passe de 18 204 à 18 248 caractères (+44, mesuré le 21/11 par
  `outils.catalogue` sur la tête, `tests/test_ecoles_moteur.py`), soit environ 14 jetons au ratio de 3,24 mesuré chez
  Scaleway le 26/10. Plus haute entrée du 1er appel au banc de la couche 1 : 9 291 (seuil en vigueur 9 441). Le chiffre
  du lot se mesure au banc éclaireur.
- La taille des sorties grossit (plus longue : `suites` MPSI avec « Concours POLYTECH », 9 215 à 12 151 caractères,
  `lot-a/mesure_tailles_lot_a.json`) : aucune borne de sortie dans le pipeline (lu le 21/11) ; l'effet sur la latence et
  le coût d'un tour n'est pas mesuré hors du banc.
- Que Railway saute le déploiement de la fusion : supposé d'après les 12/11 à 20/11 ; relu au geste (§5.2).
- Le comportement de l'élève sur ces sorties neuves : mesuré seulement par le banc éclaireur, s'il est joué.
