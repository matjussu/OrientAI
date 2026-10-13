# Mise en prod de B72 (mots de discipline dans la recherche par intitulé) : procédure (JOUÉE le 13/10/2026, B72 en prod)

> **Jouée le 13/10/2026 par Claudette (Matteo 12224, 12227, 12230 ; points d'étape à Jarvis avant le merge et après les
> témoins).**
> - §1 (09h06) : prod conforme à main (3a3fc50237e5, 0 écart sur 9 clés), `mistral_cle` 200, variable inchangée,
>   `ORIENTIA_SABOTAGE_V2` absente, `edfb35c2` actif, main 0b4bc436, PRIVATE, C: 17 Go.
> - §2 : image de `git archive` 54cf32fb, build réussi (sonde C: minimum 16 Go). Positif : `/health` 0 écart sur 9 clés
>   (027528e40667), 7 cas verts. Négatif (`outils.py` de main monté) : « ce n'est pas le cerveau mesuré : src_v2_sha =
>   98b5e471c37c au lieu de 027528e40667 ». Image, conteneurs et dossier jetable supprimés.
> - §4 : merge **`b515c7a51883d388aca8bee7f04691498ce1b9b9`** (07:10:09 UTC, 09h10 Paris), tête 54cf32fb, CI verte ;
>   déploiement **`3864cfd6`** SUCCESS à 09h12:52 (`edfb35c2` retiré).
> - §5 : `/health` 0 écart sur 9 clés avec `empreintes_attendues.json` de `main` (v2i, 027528e40667, 9b47dad5f5e5 /
>   5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1), `mistral_cle` 200 ; canary vert (run 38361279854, sur b515c7a5) ;
>   tours réels (`results/demo/2026-10-13-b72-prod-temoins/reponses.json`, relus à la main) : orthophonie près de
>   Montpellier VERT, **discriminant** (la question de V-SAN-06.0 désigne psup:28053, « 38 places, 4 % », là où
>   l'archive niait toute école à moins de 150 km), 0,149949 USD ; ergothérapie près de Lyon VERT (psup:26024,
>   psup:26041), 0,070237 USD ; **2 tours non joués, arrêt par la garde, couverts par le témoin d'image** (soins
>   infirmiers 344 et sondes de faux voisins égales, §2) : 0,2202 + 0,145593 > 0,30. Total 0,220186 USD, aucun rouge.
>   Décision de Jarvis : arrêt, plafond tenu.
> - **Leçon** : la marge de garde (0,145593, « le tour le plus cher du rebanc insertion ») a été dépassée par le premier
>   tour (0,149949). Une marge prise sur un autre jeu de questions n'est pas un maximum pour celles-ci : la garde a
>   arrêté à temps parce qu'elle compte le coût réel après chaque tour, pas parce que la marge était juste. Pour un
>   prochain lot, prendre la marge sur les tours d'archive des MÊMES questions quand il y en a, et le dire sinon.


Ordre 2026-10-13-0836. Écrite le 13/10/2026 par Claudette, sans aucun geste de prod, après la vérification de la phase 2
par Jarvis (empreinte recalculée de son côté : 027528e40667). Forme reprise de `../PROCEDURE-prod-rendu.md`, dernier lot
en code seul. **Go de Matteo : 12224 (code et prod) et 12227 (licence Formacode) ; 12230 : pas de /clear, Claudette
enchaîne elle-même, point d'étape à Jarvis avant le merge puis après les témoins.** Chaque étape porte son témoin ; une
étape dont le témoin rougit arrête la procédure (section 6 si le merge a déjà eu lieu).

> **Principe : un merge seul.** Ni base, ni variable, ni volume : B72 ne change que le code de recherche et un fichier
> dérivé à plat dans `src/v2`, plus les empreintes attendues. La base servie (9b47dad5f5e5) est celle que le code exige
> (`ATTENDU["base_sha256"]`, inchangé). Retour arrière = revert du merge, rien d'autre.

## 0. Ce que la PR embarque

PR #264, de `feat/b72-enrichissement` vers `main`. La tête s'écrit au jour J (§1), sha complet, reprise dans
`--match-head-commit`. `origin/main` **0b4bc436**, ancêtre de la branche.
- **Code servi** (`src/v2`, sous `src_v2_sha`, commit `a0f8bc2c`) : `outils.py` et `enrichissement_recherche.json`
  (écrit par `src/collect/enrichissement_recherche.py`, non servi).
- **Empreintes** (`src/api/v2.py`, `docs/prod/empreintes_attendues.json`, commit `4aa9796c`) : `src_v2_sha`
  **027528e40667** (relevé sur `git archive` de a0f8bc2c ; témoin 3a3fc50237e5 sur 0b4bc436 ; recalculé par Jarvis) ;
  base **9b47dad5f5e5** / **5b35c7eeebe1**, prompt **733f41e451a5**, corpus **fd3d2ac321f1** inchangés.
- **Tests, mesures, rapports** (`tests/`, `docs/`, `results/`) : non servis.
- **Ce qui sera servi a été mesuré tel quel** : rejeu des 435 appels archivés (407 identiques à l'octet, 28 changés, les
  28 attendus ; `RESULTAT-phase2.md`) et témoin d'image (section 2).

## 1. État à relever avant le go (lecture seule)

Commandes `railway` lancées depuis `~/projets/OrientIA` (dossier lié), jamais depuis le worktree.

| Fait | Commande | Attendu | Relevé du 13/10, 09h06 |
|---|---|---|---|
| Prod | `curl -s https://orientia-api-production.up.railway.app/health` | bloc `v2` égal à `empreintes_attendues.json` de `main` (v2i, 3a3fc50237e5, 9b47dad5f5e5 / 5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1), `ok: true` ; `mistral_cle` actif | conforme, 0 écart ; `mistral_cle` actif, 200 |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json`, ce nom seulement | `data/embeddings/base_c_20261012_insertion/base_etape_c.sqlite`, **inchangée par ce lot** | conforme ; `ORIENTIA_SABOTAGE_V2` absente |
| Déploiement actif | `railway deployment list` | `edfb35c2` (merge 8341aa4e de #261) ou son successeur | `edfb35c2` SUCCESS (08h11) ; `3e482684` SKIPPED (docs #263) |
| `main` | `git fetch && git rev-parse origin/main` | 0b4bc436, ancêtre de la tête ; sinon merger `main` dans la branche, CI verte, empreinte relue | 0b4bc436 |
| Tête | `git rev-parse origin/feat/b72-enrichissement` ; `git diff --name-only a0f8bc2c <tête> -- src/` | seulement `src/api/v2.py` (empreintes) ; rien dans `src/v2` (sinon empreinte à relever de nouveau) | relevé au jour J |
| CI | `gh pr checks 264` | pytest vert sur la tête | vert sur 4aa9796c |
| Dépôt | `gh repo view --json visibility` | PRIVATE | PRIVATE |
| C: | `df -h /mnt/c` | au-dessus de 15 Go | 17 Go |

## 2. Témoin d'image (gratuit, avant le merge)

Sur la tête finale, `git archive` dans un dossier jetable du scratchpad (hors worktree), base de la worktree montée en
lecture seule. Sonde C: toutes les 10 s pendant le build ; sous 15 Go, ping Jarvis.
1. `docker build -t orientia-b72:<tête> .` Témoin : build réussi.
2. **Positif sur la nouvelle empreinte** : conteneur `--network none`, `MISTRAL_API_KEY=factice`,
   `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261012_insertion/base_etape_c.sqlite`, la base 9b47 et son
   manifeste 5b35c7eeebe1 montés en `-v <worktree>/data/processed:/app/data/embeddings/base_c_20261012_insertion:ro`,
   `docs/prod` de la branche en `/attendu`, le script en `/t/temoin_image.py`.
   `docker exec <c> python /t/temoin_image.py health` : `v2.ok` vrai, **0 écart sur 9 clés** (027528e40667).
   `docker exec <c> python /t/temoin_image.py correctifs` : les 7 cas verts (V-SAN-06.0 rend psup:28053, soins
   infirmiers 344, licence psup:4591 rendue, sondes de faux voisins égales, et les deux leviers qui ramènent l'état de
   main).
3. **Négatif sur l'ancienne empreinte** : même image, même base, `src/v2/outils.py` de `main` (0b4bc436) monté
   par-dessus. Attendu : `v2.ok` faux, refus qui nomme `src_v2_sha` au lieu de 027528e40667. Un code autre que celui
   mesuré ne démarre pas.
4. Le conteneur et l'image sont supprimés après le témoin ; le dossier jetable aussi.

## 3. Base et variable : rien

Aucun envoi sur le volume, aucune variable posée. Le témoin du §1 (base servie = base exigée) suffit.

## 4. Merge = mise en prod

0. Point d'étape à Jarvis (12230) : relevés du §1 et du §2.
1. Hors des minutes :15 à :35 (canary à :23) : le canary lit `docs/prod/empreintes_attendues.json` sur `main`, qui porte
   027528e40667 dès le merge, alors que l'ancien code sert 3a3fc50237e5 jusqu'à la fin du déploiement.
2. `gh pr merge 264 --merge --match-head-commit <tête complète>`, CI verte sur cette tête. Témoin : sha du merge, noté.
3. `railway deployment list` jusqu'à SUCCESS du déploiement du merge (la liste fait foi, pas le statut GitHub de
   Railway). Railway retire ensuite l'ancien déploiement : pas de retour au précédent, seulement la section 6.

## 5. Témoins après déploiement

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2i, 027528e40667, 9b47dad5f5e5 /
   5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1), `ok: true` ; `mistral_cle` actif. Rouge : un seul écart.
2. Canary : `gh workflow run canary-answer.yml --ref main`. Témoin : run vert, sur le commit du merge.
3. **Tours réels, plafond 0,30 USD** : `cd ~/projets/OrientIA && railway run python
   <worktree>/results/demo/2026-10-13-b72-prod-temoins/jouer.py`. Quatre questions sans historique, jugées sur la trame
   `formations` (fiches désignées) contre `attendus.json` (extrait de la base par `attendus.py`) :
   - orthophonie près de Montpellier (la question de V-SAN-06.0) : VERT si psup:28053 ou psup:28054 est désignée,
     ROUGE si la réponse dit ne pas trouver de formation d'orthophonie ;
   - ergothérapie près de Lyon : 2 D.E attendus ; soins infirmiers près de Lille : 11 D.E attendus ; même règle ;
   - sonde « prévention » près de Nantes : ROUGE si l'une des 54 fiches que la variante A aurait ajoutées est désignée.
   NON CONCLUANT : aucune fiche attendue désignée, sans négation (le modèle reste libre de ne pas désigner). Un ROUGE
   par « absence » se relit à la main (la règle cherche une négation dans la phrase qui nomme la discipline).
   Garde : avant chaque tour, total + 0,145593 USD (tour le plus cher au tarif plein du rebanc insertion) au plus
   0,30. Script testé à sec (`tester_a_sec.py`, 7 scénarios, 4 leviers, chacun fait rougir sa cible).

## 6. Retour arrière (un merge aussi)

1. `git revert -m 1 <sha du merge>` sur une branche, PR vers `main`, CI verte. Témoin : PR MERGEABLE ; rien ne s'est
   déployé.
2. Merge du revert (`--match-head-commit`). Il redéploie le code de main 0b4bc436, avec la même base et la même
   variable. Témoins : déploiement SUCCESS ; `/health` égal aux empreintes d'avant (v2i, 3a3fc50237e5, 9b47dad5f5e5 /
   5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1) ; canary vert.

## 7. Ce qui n'est pas établi

- L'effet sur des tours neufs : prouvé par rejeu sur les 435 appels archivés et par le tableau d'accès, pas mesuré
  sur un banc (aucun banc payant). Les tours réels du §5 sont quatre questions, pas une mesure.
- « radiologie » reste hors champ (aucune source ne porte ce mot pour le D.E de manipulateur) ; recherche hybride :
  B73, chantier futur.
