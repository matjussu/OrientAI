# Mise en prod du moteur de la relecture de la prod (PR #341) : procédure (écrite le 18/11/2026, NON jouée)

Ordre 2026-11-17-2011 (Jarvis). Contre-relecture rendue (`~/projets/_orientai-ref/relecture-prod-2026-11-18-constats/
apres/SYNTHESE.md`), contrôle ciblé rendu (`apres2-controle.md`, verdict : la partie moteur peut être fusionnée après la
retouche de l'en-tête des métiers, faite en 59acba7c). Déclinée de `docs/catalogue/train1/PROCEDURE-prod-train1.md`
(sections 5 bis, 6 et 7, jouées le 17/11). **Rien ne part sans la phrase unique de Matteo (section 8).** Chaque étape
porte son témoin ; une étape dont le témoin rougit arrête la procédure (section 7 si un geste de prod a déjà eu lieu).

> **Principe : le moteur seul.** Base, consigne et corpus inchangés : seul `src/v2` (et `src/eval/format_d.py`) change.
> Aucune variable, aucun fichier sur le volume. La fusion ne déploie pas (CI GitHub qui ne démarre pas, 12/11, 15/11 et
> 17/11 : déploiements SKIPPED 1f8207ef et afa662e3) : le déploiement se fait par `railway up` depuis le commit de
> fusion (section 5).

`P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"`

## 0. Ce que la PR embarque

Branche `feat/relecture-affichage-prod`, PR #341 vers `main` (brouillon). Version servie : **v2w** (inchangée).

| Empreinte | Prod au 18/11 (lu à 10h55 Paris) | PR #341 |
|---|---|---|
| `src_v2_sha` | 370fa0340033 | **1764dbaf231a** (relevé sur `git archive` de 59acba7c) |
| `prompt_fichier_sha` | b76f2e49189e | b76f2e49189e (inchangé) |
| `corpus_sha` | 7f55d16cf496 | 7f55d16cf496 (inchangé) |
| base, fichier / canonique | 0cf2d76283bc / 03cf2b976d58 | 0cf2d76283bc / 03cf2b976d58 (inchangée) |

Contenu : corrections moteur des mécanismes M1, M3, M6a, M6b, M6d, M6e, M6g, M6h, M7, M10a, M10d à M10f, M11, M12b et c,
M14, M17d, f, g, M18, M19 (part moteur), M20 (part moteur) du rapport `docs/catalogue/revue/RAPPORT-relecture-prod.md`,
retouches R1 à R10 de la contre-relecture, en-tête « Licence » et « Master » des métiers et type nommé avant la ville
(contrôle ciblé). Un levier `ORIENTIA_SABOTAGE_V2` et un témoin par retouche (`tests/test_relecture_prod_moteur.py`).

## 1. État à relever au moment du geste (lecture seule)

| Fait | Attendu |
|---|---|
| Prod (`/health`) | v2w, 370fa0340033, b76f2e49189e, 0cf2d76283bc / 03cf2b976d58, 7f55d16cf496, `ok` true ; `memoire` `{"etat": "on", "effectif": true, "anomalie": null, "secret": true}` ; cerveau Scaleway, secours Mistral (lu le 18/11 à 10h55 Paris) |
| Déploiement actif | **25d78a57-4c88-42c3-9dbe-b7865bd56b2f**, SUCCESS du 17/11 à 17h37Z (lu le 18/11) : c'est l'**ancre de retour**, relue et notée ici au geste |
| Variables (noms seulement) | `ORIENTIA_BASE_C_PATH` sur `base_c_20261117_train1/` ; ni `ORIENTIA_V2_VERSION` ni `ORIENTIA_SABOTAGE_*` |
| `main` | ancêtre de la tête (`git merge-base --is-ancestor origin/main <tête>`) ; sinon fusion de `main` dans la branche, annoncée au peer avant, et section 3 rejouée |
| Tête | sha COMPLET noté ; `src_v2_sha` de `git archive <tête>` = 1764dbaf231a |
| PR | MERGEABLE ; dépôt PRIVATE (`gh repo view --json visibility`) ; base de la PR = `main` |
| Tour en cours | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle |
| Heure | hors des minutes :15 à :35 (canary à :23) pour les sections 5 et 7 |
| Disque | `df /mnt/c` au-dessus de 10 Go |

## 2. PR (aucun déploiement)

Description de #341 pour la prod par l'API (`gh pr edit` échoue sur ce dépôt) :
`gh api -X PATCH repos/matjussu/OrientAI/pulls/341 -F body=@<fichier>`.

## 3. Témoins hors ligne (gratuits, joués sur la tête, voir le compte rendu en bas de section)

1. Suite ciblée (fichiers qui touchent `src/v2`, `format_d`, `metiers`, `trouver_formation`), un processus par fichier,
   sous `/tmp/clairiere-lourd.lock` et la garde mémoire et disque, base du train liée.
2. Empreintes sur `git archive` de la tête : `src_v2_sha` 1764dbaf231a, égal à `ATTENDU_V2W` et au canary.
3. Test d'accès des 3 témoins réels (section 6.3), outils seuls, sur la tête ET sur le moteur servi
   (`git archive origin/main src`, 370fa0340033, mêmes données) : chaque chaîne attendue sort sur la tête et pas avant.

**Joués le 18/11/2026 sur la tête 59acba7c** (empreintes relevées ensuite, `src/v2` inchangé) :

1. Suite ciblée, 28 fichiers, un processus par fichier, sous le verrou et la garde (C: 10,5 Go, mémoire 1 Go), base du
   train liée : 28 verts, dont `test_metiers` après le relevé des empreintes (seule rouge de la passe : la garde
   d'empreinte `test_api_v2h_fabrique_metiers_et_garde_ses_empreintes`, ATTENDU_V2W encore à fba37b0ec1c3), puis les 5
   fichiers qui lisent les empreintes : 125 réussis, 6 ignorés. Journaux :
   `~/projets/_orientai-ref/relecture-prod-2026-11-18-apres3/suite/par_fichier/`.
2. `src_v2_sha` 1764dbaf231a sur `git archive` de 59acba7c et sur l'arbre ; `ATTENDU_V2W` et le canary à jour.
3. Test d'accès (`results/demo/2026-11-18-relecture-moteur-prod-temoins/acces/`) :

   | Témoin | Appels | Moteur servi (370fa0340033) | Tête |
   |---|---|---|---|
   | alternance | `trouver_formation`, puis `lire_fiche` psup:9555 `detail=true` | aucune chaîne | « autres établissements », « d'autres établissements » |
   | comparer_prix | `comparer` psup_app:24981 et psup:25090 | aucune chaîne | « gratuit » |
   | las | `trouver_formation` « licence portail Sciences de la vie et de la terre Université de Bretagne Sud Lorient » | aucune chaîne | « LAS », « accès santé » |

   Sans `detail=true`, `lire_fiche` ne rend pas la ligne d'alternance (elle est hors de la vue essentielle) : le
   témoin réel suppose que le modèle la demande, ce que le tour mesure.

## 4. (sans objet : aucune base, aucune variable)

## 5. Fusion puis déploiement par `railway up` = mise en prod

Hors des minutes :15 à :35. Relire juste avant les lignes « Tour en cours », « Tête », « Déploiement actif » et « PR »
du §1.

1. `gh pr ready 341`, puis `gh pr merge 341 --merge --match-head-commit <sha COMPLET de la tête du §1>` (autorisés par
   la phrase unique de Matteo, qui tient lieu de merge-approval ; si le garde-fou refuse : `order-blocked`, pas de
   contournement). Témoin : sha de la fusion.
2. `railway deployment list $P --json` : si un déploiement du commit de fusion part et finit SUCCESS, passer au 4.
   S'il est SKIPPED (attendu, voir le principe) : 3.
3. `railway up` depuis le commit de fusion (voie jouée le 15/11, 491e578e) :
   ```
   D=<dossier jetable> ; rm -rf "${D:?}" ; mkdir -p "$D"
   CHEMINS=$(git show <fusion>:Dockerfile | grep -E "^COPY " | awk '{print $2}' | sed 's:/$::' | sort -u)
   git archive <fusion> Dockerfile .dockerignore $CHEMINS | tar -x -C "$D"
   # témoin avant envoi : sha_src_v2($D/src/v2) == 1764dbaf231a
   cd "$D" && railway up "$D" $P --ci      # chemin ABSOLU (« railway up . » échoue, 12/11)
   ```
   Le classifieur refuse ce geste sur le seul accord de Jarvis (12/11) : il faut la phrase de Matteo (section 8).
4. Témoin : `railway deployment list $P --json` jusqu'à l'état final, SUCCESS. Un build en échec laisse 25d78a57
   servir : `/health` resterait 370fa0340033, section 6.1 rouge, rapport à Jarvis (rien à défaire en prod).

## 6. Témoins après déploiement (budget 0,40 USD)

Dossier : `results/demo/2026-11-18-relecture-moteur-prod-temoins/` (lanceur `temoins_prod.py`, ÉCRIT, tours NON joués).

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2w, 1764dbaf231a, b76f2e49189e,
   0cf2d76283bc / 03cf2b976d58, 7f55d16cf496), `ok` true ; cerveau Scaleway, secours Mistral, `anomalie` et `sabotage`
   null ; `memoire` on, effective, secret ; `mistral_cle` actif. Rouge : un seul écart.
2. Canary : `gh workflow run canary-answer.yml` sur le sha de la fusion ; si Actions ne démarre pas, contrôle local
   `python scripts/prod/canary_health.py`.
3. Trois vraies questions, une conversation chacune, arrêt au premier rouge, plafond 0,40 USD :
   ```
   railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- .venv/bin/python results/demo/2026-11-18-relecture-moteur-prod-temoins/temoins_prod.py tours --sortie results/demo/2026-11-18-relecture-moteur-prod-temoins/tours.json
   ```
   Questions et critères : voir le tableau `TOURS` du lanceur, chacun mesuré discriminant hors ligne (section 3.3).
4. Lignes de journal (`railway logs $P --json -n 500 > .../logs.jsonl`), puis `temoins_prod.py lignes` : une ligne par
   tour, v2w, secours « aucun », appels tous Scaleway, 1er appel au plus 9 400 jetons.
5. Réponses relues en entier ; `/health` après les tours : 0 écart.

## 7. Retour arrière (UN déploiement), NON joué

Hors des minutes :15 à :35. Si un témoin de la section 6 rougit : retour arrière immédiat, puis Jarvis prévenu. Exception (B473, tranché par Jarvis le 18/11) : l'entrée du 1er appel au-dessus de `ENTREE_MAX` (6.4) seule n'est pas un motif de retour arrière ; c'est un témoin du lanceur, pas un garde du moteur, et elle se rapporte à Jarvis. Aucune
variable à remettre : la base et la consigne n'ont pas changé.

1. **« Redeploy » de l'ancre 25d78a57** au tableau de bord Railway, par Matteo (même image, variables du moment ; voie
   jouée le 15/11). Ni `railway redeploy` en CLI (il vise le dernier déploiement), ni l'API. Témoins : SUCCESS ;
   `/health` = v2w, 370fa0340033, b76f2e49189e, 0cf2d76283bc / 03cf2b976d58, 7f55d16cf496, `memoire` on ; canary vert
   avec les empreintes de 370fa0340033 (le canary lit `main` : il rougira tant que le revert n'y est pas, attendu).
2. Ensuite, sans urgence : branche de revert (`git revert -m 1 <sha de la fusion>`), PR vers `main`, annoncée au peer
   avant, pour que `main` redise ce que sert la prod.

## 8. La phrase exacte de Matteo

UNE seule phrase, tapée dans le terminal de Claudette 1 (le classifieur refuse ces gestes sur le seul accord de Jarvis) ;
elle tient lieu de merge-approval pour #341. Les témoins de la section 6 sont donnés par Jarvis.

1. Phrase unique (section 5) : « J'autorise Claudette 1 à mettre en prod le moteur de la relecture : passer la PR #341
   en prête et la fusionner à sa tête vérifiée, puis, si Railway saute le déploiement, déployer le commit de la fusion
   avec la commande railway up qu'elle a préparée, et jouer les témoins jusqu'à 0,40 USD ».
2. Retour arrière (section 7), s'il le faut : Matteo clique lui-même « Redeploy » sur 25d78a57 dans Railway.

## 9. Ce qui n'est pas établi

- La marge du 1er appel : le catalogue d'outils envoyé au modèle passe de 18 053 à 18 204 caractères mémoire allumée
  (17 128 à 17 279 sans), mesuré le 18/11 par `outils.catalogue` sur `git archive` de `origin/main` et sur la tête
  (description des types). Le train 1 a servi 9 240 à 9 247 jetons au 1er appel (B473) ; +151 caractères font
  quelques dizaines de jetons (rapport caractères/jeton **non mesuré**) : le seuil de 9 400 du témoin 6.4 reste
  supposé suffisant, à relire sur les lignes des 3 tours.

- Que Railway saute le déploiement de la fusion : supposé d'après les 12/11, 15/11 et 17/11 ; relu au geste (§5.2).
- Le comportement de l'élève sur ces phrases neuves : aucun banc n'a été joué sur la PR (relectures humaines seulement).
