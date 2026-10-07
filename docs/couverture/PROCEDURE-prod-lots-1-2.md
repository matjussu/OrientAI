# Mise en prod des lots 1 et 2 (couverture info et santé) : procédure préparée, RIEN d'exécuté

Ordre 2026-10-07-1611. Préparée le 07/10 sans aucun geste de prod : chaque étape se fait sur go nommé de Matteo, relayé
par Jarvis ; aucune ne se fait parce que ce document existe. Forme reprise de `docs/metiers/PROCEDURE-prod-v06.md` et de
la procédure de changement de base du 02/10 (`docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md`, section 4).

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code du lot exige le sha
> de la nouvelle base et l'ancien code celui de l'ancienne : une variable seule ou un revert seul ferait refuser le v2
> (`V2_INDISPONIBLE`) jusqu'au déploiement suivant. Aller : variable en `--skip-deploys`, puis merge (section 4).
> Retour : PR de revert prête, variable remise en `--skip-deploys`, puis merge du revert (section 6).

## 0. Ce qui change, et ce qui n'est pas prêt

- **Code** : `src/v2/metiers.py` (diplômes de santé dans l'outil `metiers`), `src/collect/*` (construction) ;
  `src_v2_sha 2b9ee606f116` (avant `7f241fce98a1`). `src/**` est surveillé par Railway : le merge déploie.
- **Base** : nouvelle base à envoyer sur le volume, dans un dossier NEUF, avec sa variable. Le code exige son sha
  (`ATTENDU["base_sha256"]`) : **code et base vont ensemble, dans un seul déploiement**, dans les deux sens.
- **Pas prêt (prérequis, dans l'ordre)** :
  1. réponse de Matteo à `docs/couverture/RELECTURE-lots-1-2.md`, recopiée dans les fichiers de relecture par un script
     rejouable qui nomme son message (forme de `docs/metiers/relecture_11546.py`) ;
  2. décision sur l'étape « CAPES de mathématiques » montrée aux 63 formations info (Jarvis, 07/10 : trompeur sans le
     CAPES NSI ; backlog) : la montrer telle quelle, la masquer pour l'info, ou attendre l'étape NSI ;
  3. reconstruction de la base au chemin du dépôt (`meta.entrees` embarque le chemin du corpus), une seule à la fois ;
     relevé de son sha et de son empreinte canonique ; `ATTENDU` et `docs/prod/empreintes_attendues.json` remis à jour
     (les valeurs actuelles `cfac10e24afa` / `fd3bd2fd7032` sont provisoires : la relecture change les références) ;
  4. suite complète verte réseau coupé (`unshare -rn` avec `ip link set lo up` : sans lui, 4 tests de fumée tombent
     sur l'instrument, mesure du 07/10) ; `couverture.py --verifier`, `metiers_fiches --verifier`,
     `correspondance_sante --verifier` ; PR ouverte, CI verte.
- Sans les prérequis 1 et 2, mettre en prod n'exposerait que la partie `exact_code` (licences et masters info reliés à
  leur mention, leurs masters compatibles, l'étape CAPES) et aucun métier de santé : à ne pas faire sans décision.

## 1. État à relever avant le go (lecture seule)

| Fait | Commande | Attendu au 07/10 |
|---|---|---|
| Prod | `GET /health` | v2i, `7f241fce98a1`, prompt `733f41e451a5`, base `c44cb994d85e` / `4d0624541bda` |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json` (noms et ce chemin seulement) | `data/embeddings/base_c_20261005_metiers/base_etape_c.sqlite` |
| Déploiement actif | `railway deployment list` | `f5a6a405` (v0.6, merge `e22929fc`) ou son successeur |
| Volume | `railway volume files --volume orientia-api-volume list /` | le dossier neuf n'existe pas encore |

## 2. Témoin d'image (gratuit, avant tout geste)

Sur la tête finale de la PR, clone propre dans l'espace jetable, réseau coupé pour le conteneur :
1. `docker build -t orientia-lots12:<tête> .`
2. Conteneur `--network none`, `MISTRAL_API_KEY=factice`, nouvelle base montée en `-v <dossier>:/app/data/embeddings:ro`
   au chemin de la future variable : `/health` v2 `ok: true`, `version v2i`, `src_v2_sha` et base égaux à
   `docs/prod/empreintes_attendues.json` de la branche.
3. Témoin négatif : même image, ANCIENNE base (`c44cb994d85e`) : le v2 doit refuser (`V2_INDISPONIBLE`, message qui
   nomme le sha attendu). C'est ce refus qui impose le déploiement unique de la section 4.
4. Un appel hors ligne de l'outil `metiers` sur la nouvelle base, dans le conteneur : « diplôme d'État d'infirmier »
   rend infirmier/ère (si relu), « licence Informatique » inchangé hors les ajouts expliqués.

## 3. Base sur le volume (aucun déploiement)

1. `railway volume files --volume orientia-api-volume upload <base> /base_c_<date>_couverture/base_etape_c.sqlite`,
   puis le manifeste à côté (nom fixe `base_etape_c.manifest.json`).
2. Témoin : `list` du dossier ; taille égale au fichier local. L'ancienne base (`base_c_20261005_metiers/`) reste.

## 4. Variable et merge = mise en prod, en UN déploiement

1. Hors des minutes :15 à :35 (canary à :23).
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_<date>_couverture/base_etape_c.sqlite
   --skip-deploys` : la variable est posée, rien ne se déploie (le conteneur actif garde l'ancienne).
3. Aussitôt : `gh pr merge <n> --merge --match-head-commit <tête>` (CI verte sur cette tête). Le merge déploie le code
   ET applique la variable.
4. Suivre `railway deployment list` jusqu'à SUCCESS (la liste fait foi, pas le statut GitHub de Railway). Railway
   retire ensuite l'ancien déploiement (mesure du 07/10) : il n'y a pas de retour au déploiement précédent.

## 5. Témoins après déploiement

1. `GET /health` : bloc v2 égal à `docs/prod/empreintes_attendues.json` de main ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, run vert.
3. Tours réels sur la prod (sur go de coût ; 3 tours ont coûté 0,1515 USD au tarif plein le 07/10, REPRISE, entrée de 15h59) : une question IFSI vers infirmier, une licence
   Informatique vers ses masters et métiers, une question maths déjà jouée le 07/10 (sortie inchangée attendue).

## 6. Retour arrière (UN déploiement aussi)

Le code du lot refuse l'ancienne base, l'ancien code refuse la nouvelle : remettre la variable seule, ou revert seul,
ferait refuser le v2 pendant le déploiement suivant.
1. Branche de revert du merge (`git revert -m 1 <merge>`), PR, CI verte : rien ne se déploie avant son merge.
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261005_metiers/base_etape_c.sqlite
   --skip-deploys`.
3. Aussitôt : merge du revert ; il redéploie l'ancien code avec l'ancienne base. Témoins : `/health` égal aux empreintes
   de la v0.6 (`7f241fce98a1`, `c44cb994d85e`), canary vert.
4. Le dossier `base_c_<date>_couverture/` reste sur le volume.

## 7. Ce qui n'est pas établi

- Que l'upload SFTP d'une base de 64 Mo passe en une fois : le geste a été éprouvé le 02/10 (mémoire
  `reference_orientia_changer_base_c_en_prod`), sur une base dont la taille n'est pas relevée ici.
- Que `railway variables --set ... --skip-deploys` n'applique pas la variable au conteneur actif : établi le 28/09 pour
  ce service (mémoire `reference_railway_variable_deploie_le_dernier_commit`), non rejoué depuis.
