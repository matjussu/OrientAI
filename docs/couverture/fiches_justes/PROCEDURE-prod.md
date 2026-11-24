# Lot fiches justes : procédure de mise en prod et de retour arrière (ordre 2026-11-24-0720)

Écrite le 24/11 après la relecture de l'affichage (close par Jarvis sur 384cef26). Tout geste de prod se fait sur la
phrase de Matteo (section 6), tapée dans le terminal de Claudette 1.

`P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"`

## 0. Ce que le lot change

- **Moteur** (OrientIA #352, `feat/fiches-justes`) : code seul. `src/v2` (rendu des fiches, concours, renvoi), `src/api`
  (bloc `ecole` version 3, fichier de référence régénéré : une seule entrée change, HEC/X en MSc), `src/eval` (banc
  ciblé). `src_v2_sha` **6a1d911a1be7** (C6 rejoué le 24/11 sur git archive de 930740f9, après le correctif de la désignation, FJ-04 ; avant : c37367e9c9c3 sur 384cef26 ; témoin de la mesure : 48e853905c25 sur 4e391892).
  Aucune base, aucune variable, aucun prompt ; catalogue d'outils inchangé à l'octet.
- **Site** (OrientAI_Platform #196, `feat/fiche-ecole-v3-delivre`) : ligne « Lieu de la formation » sous le titre quand
  le bloc porte `delivre_par` (8 fiches) ; schéma tolérant. Sans le moteur neuf, rien ne change à l'écran.

## 0 bis. Établi le 24/11 (avant le geste)

| Fait | Valeur et trace |
|---|---|
| Tête moteur testée | df29296c (fusions de main #350, #351, #353 comprises) ; tête de #352 = df29296c + docs et résultats seulement |
| `src_v2_sha` | 6a1d911a1be7 (C6 sur git archive de 930740f9, revérifié sur df29296c ; égal à ATTENDU_V2W et à empreintes_attendues.json) |
| Suite complète | VERTE, 6 804 verts, 0 échec, tout sur df29296c (`SUITE-tete-finale.md`) ; couverture 6 886 = 6 886 |
| Banc ciblé | 0,432 USD sur 1,20 (Matteo 15969) ; FJ-01 (B654), FJ-02 (B571), FJ-04, FJ-05, FJ-06, Q07 conformes ; Q01, Q08, Q09, FJ-03 partiels, par le modèle (`results/multiversion/2026-11-24_fiches_justes*/LECTURE.md`) |
| Relecture de l'affichage | close par Jarvis (APRÈS-3, puis contrôle des 52 noms du correctif FJ-04) |
| Témoin de prod | `temoin_prod.py` ROUGE sur les corps de main (8 sur 10), VERT sur la branche avec 6a1d911a1be7 |
| Site | #196, tête e4740d7 (fusion de main du site 5045ae8, #195) ; tsc vert, 297 tests verts dans src/lib |

## 1. Avant (lecture seule et gratuit)

1. **`main` ancêtre de la tête** : #350 (cerveau 402/404/410) et #351 (Mistral en principal) passent avant. Après leur
   fusion : fusion de `main` dans `feat/fiches-justes`, annoncée au peer avant ; si `git diff <ancienne tête>..<nouvelle> --
   src/v2` n'est pas vide, C6 rejoué (empreinte de `git archive`, `src/api/v2.py` et `docs/prod/empreintes_attendues.json`).
2. **Suite locale complète d'un seul tenant, verte, sur la tête finale** (`docs/catalogue/v3b/construction/suite_locale.sh`,
   sous `/tmp/clairiere-lourd.lock`, base servie, worktree complet avec son décor `data/`). Site : `tsc` et `vitest`.
3. **Témoin hors ligne prouvé discriminant** : `temoin_prod.py` sur les corps calculés sans réseau par le code de main
   4e391892 : ROUGE, 8 critères sur 10 ; par la branche : VERT (relevé le 24/11).
4. **Banc ciblé** joué et lu (`banc/REGLE-banc.md`, devis 0,50 à 0,80 USD, plafond 1,20 USD), sur go de Matteo.
5. État relevé au geste : `/health` (`v2.src_v2_sha`, `base_sha_fichier` 6c6761484548, cerveau), déploiement actif
   (`railway deployment list $P --json`, noté comme ancre), PR MERGEABLE et dépôt PRIVATE, aucun tour en cours, hors des
   minutes :15 à :35 (canary à :23), `df /mnt/c` au-dessus de 10 Go.

## 2. Site d'abord

1. `gh pr ready 196` puis `gh pr merge 196 --merge --match-head-commit <sha COMPLET de la tête>` (dépôt OrientAI_Platform).
2. Déploiement Vercel de `main` jusqu'à READY ; noter son identifiant et celui de la production précédente.
3. Témoin du site seul : sur https://clairiere.eu, la fiche univ:ebb1200083c reste celle d'avant (le moteur n'envoie pas
   encore `delivre_par`) ; 0 erreur console.

## 3. Moteur

1. `gh pr ready 352` puis `gh pr merge 352 --merge --match-head-commit <sha COMPLET de la tête>`. Si le garde-fou refuse :
   `order-blocked`, pas de contournement.
2. `railway deployment list $P --json` : SKIPPED attendu (constaté du 12/11 au 22/11) ; sinon attendre SUCCESS et passer au 4.
3. `railway up` depuis le commit de fusion :
   ```
   D=<dossier jetable> ; rm -rf "${D:?}" ; mkdir -p "$D"
   CHEMINS=$(git show <fusion>:Dockerfile | grep -E "^COPY " | awk '{print $2}' | sed 's:/$::' | sort -u)
   git archive <fusion> Dockerfile .dockerignore $CHEMINS | tar -x -C "$D"
   # témoins avant envoi : sha_src_v2($D/src/v2) == empreinte du §1 ; $D/src/api/fiche_ecole_ref.json présent
   cd "$D" && railway up "$D" $P --ci      # chemin ABSOLU
   ```
4. `railway deployment list $P --json` jusqu'à SUCCESS. Un build en échec laisse l'ancre servir : rien à défaire.

## 4. Témoins après déploiement

1. `/health` et `GET /v2/fiches?ids=univ:ebb1200083c,psup:43298,psup:26156` (bearer, aucun modèle), corps enregistrés,
   puis `python docs/couverture/fiches_justes/temoin_prod.py <fiches.json> <health.json>` : VERT.
2. Canary local (`scripts/prod/canary_health.py`) : vert.
3. Site, sur https://clairiere.eu à 390 px : univ:ebb1200083c titrée « MSc, délivré par l'École polytechnique » avec
   « Lieu de la formation : École des Hautes Études Commerciales de Paris » ; psup:26156 inchangée ; 0 erreur console.
4. Un tour réel, FJ-01 (« Je suis en prépa B/L, combien il y a de places en école de commerce après ? »), plafond
   0,10 USD, sur go de Jarvis : réponse lue en entière par Jarvis contre l'attendu du banc ; ligne de journal du tour
   (`railway logs $P --json -n 200`) : version v2w, fournisseur du cerveau noté tel quel. Pas de critère sur un mot : un
   critère de mot n'était pas discriminant sur la réponse de prod du 22/11 (mesure du 24/11, `temoin_prod.py`).

## 5. Retour arrière (NON joué)

Hors des minutes :15 à :35. Railway retire l'ancien déploiement dès le succès du nouveau (constaté les 20 et 22/11) : la
voie sûre est le revert.
- **Moteur** : sur `main` à jour, `git revert -m 1 <fusion de #352>`, PR annoncée au peer, fusion sur go, puis `railway up`
  du commit de revert (même commande qu'au §3.3 ; témoin avant envoi : `sha_src_v2` = l'empreinte d'avant). Témoins :
  SUCCESS ; `temoin_prod.py` redevient ROUGE ; `/health` redonne l'empreinte d'avant. Le site tolère l'absence de
  `delivre_par` : la ligne de lieu disparaît d'elle-même.
- **Site** : « Promote » du déploiement Vercel noté au §2 ; s'il n'est plus disponible, revert de la fusion de #196.
- Les deux retours sont indépendants ; aucun ne touche la base ni une variable.

## 6. La phrase de Matteo

Une seule phrase, tapée dans le terminal de Claudette 1 ; elle tient lieu de merge-approval pour les deux PR :

« J'autorise Claudette 1 à mettre en prod le lot fiches justes : passer les PR #196 (site) puis #352 (moteur) en prêtes et
les fusionner à leurs têtes vérifiées, déployer le commit de la fusion du moteur avec la commande railway up de la
procédure si Railway saute le déploiement, et jouer les témoins jusqu'à 0,10 USD. »

## 7. Non établi

- Que Railway saute le déploiement de la fusion : supposé d'après les 12/11 à 22/11 ; relu au geste.
- L'effet du lot sur Claire hors des fiches relues : mesuré seulement par le banc ciblé, s'il est joué.
- L'empreinte finale si #351 touche `src/v2` : à relever après la fusion de `main` (§1.1).
