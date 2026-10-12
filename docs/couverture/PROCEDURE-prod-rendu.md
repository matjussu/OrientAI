# Mise en prod du lot « rendu propre » : procédure (JOUÉE le 12/10/2026, lot en prod)

> **Jouée le 12/10/2026 sur go de Matteo 12157 (conditionnel) et « merge » de Jarvis après sa vérification.**
> - §1 (16h34) : prod conforme (395490e8e6d1 / 9b47dad5f5e5, `mistral_cle` 200, `6eafe1fe` actif).
> - §2 : relevés dans la section 2. PR #258, tête `ca157d4b4bd7707f89440964f2919934ba894a89`, MERGEABLE, pytest vert
>   (run 38264260680).
> - §4 : merge **`c37a315c51820dc6414eaee728b4969a81231c5d`** (14:40:36 UTC, 16h40 Paris), passé sans refus ;
>   déploiement **`721aed21`** SUCCESS à 16h43 (6eafe1fe en REMOVED).
> - §5 : `/health` 0 écart sur 9 clés avec `empreintes_attendues.json` de `main` (v2i, 3a3fc50237e5, 9b47dad5f5e5 /
>   5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1), `mistral_cle` 200 ; canary vert (run 38265086212, sur c37a315c) ;
>   témoins réels demandés par Jarvis (R1 et R3, garde 0,25 USD) : 3 tours, **0,1893 USD**, aucun rouge, tous
>   NON DISCRIMINANTS (aucun bloc Sources au tour CIEL, MPSI nommée par le modèle), lus à la main
>   (`results/demo/2026-10-12-rendu-prod-temoins/reponses.json`, script testé à sec avec ses trois leviers).
>   Défaut existant vu dans la réponse MPSI, non introduit par le lot : « etc.  ; », « etc. . » (BACKLOG B70).

Ordre 2026-10-12-1535. Écrite le 12/10/2026 par Claudette, sans aucun geste de prod, après la vérification de la phase 2
par Jarvis. Forme reprise de `PROCEDURE-prod-b26-b30.md`, le dernier lot en code seul. **Elle s'exécute sur go de
Matteo relayé par Jarvis.** Chaque étape porte son témoin ; une étape dont le témoin rougit arrête la procédure (section
6 si le merge a déjà eu lieu).

> **Principe : un merge seul.** Ni base, ni variable, ni volume : le lot ne change que le code du rendu (`src/v2`) et
> les empreintes attendues. La base servie (9b47dad5f5e5) est celle que le code de la branche exige
> (`ATTENDU["base_sha256"]`, inchangé). Retour arrière = revert du merge, rien d'autre.

## 0. Ce que la PR embarque

PR de `feat/rendu-propre` vers `main`. La tête ne s'écrit pas en dur ici : c'est la tête relevée au jour J (§1), sha
complet, reprise dans `--match-head-commit`. `origin/main` **3882b0fd**, ancêtre de la branche.
- **Code servi** (`src/v2`, sous `src_v2_sha`, commit `2550cb50`) : R1 à R4 (`docs/couverture/rendu/CONCEPTION-lot-rendu.md`,
  sections 4 et 8) dans `designation.py`, `verificateur.py`, `pipeline.py`.
- **Empreintes** (`src/api/v2.py`, `docs/prod/empreintes_attendues.json`) : `src_v2_sha` **3a3fc50237e5** (relevé sur
  `git archive` de 2550cb50 ; témoin 395490e8e6d1 sur 3882b0fd ; revérifié par Jarvis sur 29e6e573) ; base
  **9b47dad5f5e5** / **5b35c7eeebe1**, prompt **733f41e451a5**, corpus **fd3d2ac321f1** inchangés.
- **Tests, mesures, rapports** (`tests/`, `docs/`, `results/`) : non servis.
- **Ce qui sera servi a été mesuré tel quel** : rejeu à l'octet des 1 925 tours archivés sur 3a3fc50237e5 (CONCEPTION,
  section 8) et témoin d'image (section 2 ci-dessous). Aucun banc payant (décision de Matteo 12154).

## 1. État à relever avant le go (lecture seule)

Commandes `railway` lancées depuis `~/projets/OrientIA` (dossier lié), jamais depuis le worktree.

| Fait | Commande | Attendu | Relevé du 12/10, 16h34 |
|---|---|---|---|
| Prod | `curl -s https://orientia-api-production.up.railway.app/health` | bloc `v2` : v2i, `src_v2_sha` 395490e8e6d1, prompt 733f41e451a5, base 9b47dad5f5e5 / 5b35c7eeebe1, corpus fd3d2ac321f1, `ok: true` ; `mistral_cle` actif | conforme (`mistral_cle` actif, 200) |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json`, ce nom seulement | `data/embeddings/base_c_20261012_insertion/base_etape_c.sqlite`, **inchangée par ce lot** | conforme |
| Base servie = base exigée | `base_sha_fichier` de `/health` contre `ATTENDU["base_sha256"]` de la branche | 9b47dad5f5e5 des deux côtés | conforme |
| Déploiement actif | `railway deployment list` | `6eafe1fe` (merge 43ed85d0) ou son successeur | `6eafe1fe` SUCCESS (15h08) ; 79faf26c SKIPPED (docs #257) |
| `main` | `git fetch && git rev-parse origin/main` | 3882b0fd, ancêtre de la tête ; sinon merger `main` dans la branche, CI verte, empreinte relue | 3882b0fd |
| Tête | `git rev-parse origin/feat/rendu-propre` (sha complet) ; `git diff --name-only 2550cb50 <tête> -- src/` | vide (sinon empreinte à relever de nouveau) | relevé à faire le jour J |
| Dépôt | `gh repo view --json visibility` | PRIVATE | PRIVATE (12/10) |

## 2. Témoin d'image (gratuit, avant le merge)

> **Joué le 12/10 vers 16h40 Paris** sur `git archive 29e6e573` (image `sha256:fca2ffe1ad3e`, construite depuis le
> cache ; sonde C: toutes les 10 s pendant le build, minimum 22 Go, seuil 15). Les commits qui suivent 29e6e573 ne
> touchent pas `src/` ni ce que le `Dockerfile` copie : l'image de la tête finale est la même construction. Script :
> `results/demo/2026-10-12-rendu-prod-temoins/temoin_image.py`, monté en lecture seule, archives (`results/demo`) en
> lecture seule.
> 1. Build réussi.
> 2. **Positif** (base 9b47dad5f5e5 + manifeste 808dc9d7c688 au chemin de la variable de prod) : `/health` v2
>    `ok: true`, **0 écart sur 9 clés** avec `empreintes_attendues.json` de la branche (v2i, 3a3fc50237e5,
>    9b47dad5f5e5 / 5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1).
> 3. **Les 4 correctifs visibles, service construit comme en prod** (`demarrer()`, pipeline aux réglages de
>    `fabrique_mistral`, tours d'archive rejoués dans le conteneur) : R1 M2.1 « Cannes ( et). » absent, R2 S9.1
>    « redouble pas,,. » absent, R3 M3.2 un seul bloc « Sources », R4 `metiers` kinésithérapeute « voie d'accès au
>    métier trouvée » ; les trois défauts R1 à R3 sont présents dans le rendu archivé des mêmes tours.
> 4. **Leviers dans l'image** : chacun ramène exactement le défaut de sa famille et aucun autre (`nom_efface` : R1 seul ;
>    `separateurs_laisses` : R2 seul ; `sources_doublees` : R3 seul ; `etiquette_compte` : R4 « aucun métier relié dans
>    ma base » seul). `demarrer()` refuse de construire le service quand le levier est posé au démarrage
>    (« ORIENTIA_SABOTAGE_V2 est posée : un levier de test ne doit jamais tourner en prod ») : le levier est posé après
>    la construction, dans le seul processus du témoin.
> 5. **Négatif sur l'empreinte du code** : même image, même base, `src/v2/designation.py` de `main` (3882b0fd) monté
>    par-dessus : `ok: false`, « ce n'est pas le cerveau mesuré : src_v2_sha = 3eb1ad6b0af6 au lieu de
>    3a3fc50237e5 ». Un code autre que celui mesuré ne démarre pas.

Pour le rejouer, sur la tête finale, `git archive` dans un dossier jetable (hors worktree) :
1. `docker build -t orientia-rendu:<tête> .`, sonde C: pendant le build.
2. Conteneur `--network none`, `MISTRAL_API_KEY=factice`,
   `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261012_insertion/base_etape_c.sqlite`, la base et son manifeste
   montés en `-v <dossier>:/app/data/embeddings:ro`, `docs/prod` en `/attendu`, `results/demo` en `/archives`, le
   script en `/t/temoin_image.py` ; puis `docker exec <c> python /t/temoin_image.py health`, `... correctifs`, et
   `docker exec -e TEMOIN_LEVIER=<levier> <c> python /t/temoin_image.py correctifs` pour chaque levier.
3. Négatif : même commande avec `-v <main>/src/v2/designation.py:/app/src/v2/designation.py:ro`.

## 3. Base et variable : rien

Aucun envoi sur le volume, aucune variable posée. Le témoin du §1 (base servie = base exigée) suffit.

## 4. Merge = mise en prod

1. Hors des minutes :15 à :35 (canary à :23) : le canary lit `docs/prod/empreintes_attendues.json` sur `main`, qui
   porte 3a3fc50237e5 dès le merge, alors que l'ancien code sert 395490e8e6d1 jusqu'à la fin du déploiement.
2. `gh pr merge <n> --merge --match-head-commit <tête complète>`, CI verte sur cette tête. Si le garde-fou du mode auto
   refuse le merge (relayé par un peer), Matteo le fait lui-même ou valide la commande. Témoin : sha du merge, noté.
3. `railway deployment list` jusqu'à SUCCESS du déploiement du merge (la liste fait foi, pas le statut GitHub de
   Railway). Railway retire ensuite l'ancien déploiement : pas de retour au précédent, seulement la section 6.

## 5. Témoins après déploiement

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2i, 3a3fc50237e5, 9b47dad5f5e5 /
   5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1), `ok: true` ; `mistral_cle` actif. Rouge : un seul écart.
2. Canary : `gh workflow run canary-answer.yml`. Témoin : run vert.
3. Tours réels : **non exigés, et non discriminants** pour ce lot. Les correctifs agissent sur une forme que le modèle
   produit dans environ 2 % des tours (13 sur 684 en v2i) : un tour réel montrerait le plus souvent une réponse sans
   défaut, sous l'ancien comme sous le nouveau code. La preuve est le rejeu à l'octet et le témoin d'image (§2). Si
   Matteo veut un tour de fumée : une question, estimée ~0,06 USD (0,0275 USD par tour en moyenne à l'éclaireur
   insertion, 0,145593 au plus cher du rebanc), sur go.

## 6. Retour arrière (un merge aussi)

1. `git revert -m 1 <sha du merge>` sur une branche, PR vers `main`, CI verte. Témoin : PR MERGEABLE ; rien ne s'est
   déployé.
2. Merge du revert (`--match-head-commit`). Il redéploie le code du lot insertion, avec la même base et la même
   variable. Témoins : déploiement SUCCESS ; `/health` égal aux empreintes du lot insertion (v2i, 395490e8e6d1,
   9b47dad5f5e5 / 5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1) ; canary vert.

## 7. Ce qui n'est pas établi

- L'effet sur des tours neufs : prouvé par rejeu sur les 1 925 tours archivés, pas mesuré sur des questions nouvelles
  (aucun banc, décision 12154). La règle de position de nom a été relue sur 32 groupes (30 vrais trous, 1 cas limite,
  1 nom redondant, 0 nom faux) ; un placement de marqueur jamais vu dans les archives n'est pas couvert par cette
  relecture.
- Les noms écrits par R1 sont les intitulés officiels, longs (« BTS - Production - Cybersécurité, Informatique et
  réseaux, ELectronique - Option A : ... ») : forme acceptée par D1 b.
- B21, B65, B69 restent (D5 b, D6 a) : BACKLOG.
