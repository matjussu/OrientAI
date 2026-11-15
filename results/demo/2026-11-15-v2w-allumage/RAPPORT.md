# Allumage de la mémoire de l'élève côté moteur (15/11/2026)

Procédure `docs/memoire/PROCEDURE-prod-v2w.md`, section 6 ; ordre 2026-11-14-1900, go de Matteo 15495 (« Go texte puis on
allume ») et autorisation écrite dans le terminal de Claudette 2 (« J'autorise Claudette 2 à poser CLAIRIERE_MEMOIRE_SECRET
et ORIENTIA_MEMOIRE=on sur le moteur de prod puis à le redéployer par railway up depuis la tête de main, comme elle l'a
préparé »). Le site (Claudette 1) : secret posé et `CLAIRIERE_MEMOIRE=on`, `dpl_EJcpxyi7` Ready à 18h18Z (signal de Jarvis).

## Déroulé

| Heure (Z) | Geste | Témoin |
|---|---|---|
| 16h12 | Secret créé par Claudette 2 : `~/.config/clairiere/allumage-memoire/secret`, dossier 700, fichier 600, 44 octets sans saut de ligne (`openssl rand -base64 32 \| tr -d '\n'`) | empreinte courte e3f98a57 ; valeur jamais affichée |
| après la phrase de Matteo | `railway variable set CLAIRIERE_MEMOIRE_SECRET --stdin --skip-deploys`, sortie jetée | code 0 ; valeur relue chez Railway : 44 caractères, empreinte e3f98a57 ; aucun déploiement |
| avant 18h18 | Claudette 1 pose le même fichier côté Vercel, puis l'efface | dossier absent (constaté par Jarvis et par Claudette 2) |
| 18h36 | `ORIENTIA_MEMOIRE=on --skip-deploys` (19h36 Paris, hors :15 à :35, aucun tour en cours, `/health` v2w off) | code 0 ; aucun déploiement |
| 18h36 | `railway up` du contexte de 21e23e1d (tête de `main`, témoin `src_v2_sha` cfd4c9b6fc26 avant envoi) | **SKIPPED** (e7aff692, « no changes detected in watch paths, build will skip », `railway_up_skipped.log`) ; prod inchangée, toujours off |
| 18h54 | « Redeploy » de 491e578e au tableau de bord, par Matteo (option A de Jarvis) | déploiement **897839e5-faef-4f58-a313-cd4cc4372580**, SUCCESS à 18h54:59Z |

## Témoins après l'allumage

| Témoin | Résultat |
|---|---|
| `/health` (`health_apres_allumage.json`, 18h55Z) | `ok` true ; bloc `v2` égal au fichier d'empreintes de `main`, 0 écart (v2w, cfd4c9b6fc26 : même code) ; **`memoire` = `{etat: on, effectif: true, anomalie: null, secret: true}`** ; `relecture` copie, `billet` exige ; Scaleway sans anomalie ; `mistral_cle` ok |
| Canary local (`scripts/prod/canary_health.py`) | VERT |
| Journal du démarrage (`logs_demarrage.jsonl`) | « v2 prêt » (v11, b76f2e49189e), démarrage complet ; aucune erreur, aucun avertissement, aucune `memoire_perdue` |
| `/v2/court` usage `memoire`, billet `temoin` (`court_memoire_on.py`, `court_memoire_on.txt`) | **200** (n'est plus 403) ; résumé « L'utilisateur hésitait entre une licence et un BUT en informatique à Lyon, cherchant des précisions sur les différences entre ces deux parcours. » ; aucun pronom en tête de phrase ; mistral-small-2603, 0,000054 USD |

Le témoin d'avant (`results/demo/2026-11-15-v2w-prod-temoins/court_memoire_off.py`) rougirait désormais : c'est attendu.

**Dépense de l'allumage : 0,000054 USD** (le résumé). La chaîne réelle par le site (deux conversations d'un compte
témoin, reprise, proposition puis Oui, 204 au journal) est jouée par Claudette 1, plafond 1 USD (go de Jarvis).

## Chaîne réelle par le site (Claudette 1, 18h58 à 19h01Z), relevée dans le journal du moteur

Journal du déploiement 897839e5 (`logs_chaine.jsonl`) :

| Route | Lignes | Coût |
|---|---|---|
| `/v2/answer/stream`, v2w | 3 tours (conversations 6ca6161b, c4090c44 deux fois) | 0,182301 + 0,120645 + 0,101983 = **0,404929 USD** |
| `/v2/court` usage `memoire` | 2 résumés (18h59:01, 18h59:51), `texte` rendu | 0,000040 + 0,000080 = **0,000120 USD** |
| `/v2/court` usage `titre` | 2 titres (18h59:01, 18h59:55) | 0,000054 + 0,000052 = **0,000106 USD** |
| Envoi de la mémoire au site (`POST /api/v1/moteur/memoire`) | 3 envois, après chaque tour | **204** à chaque fois ; 0 `memoire_perdue` |

`/v2/court` de la chaîne : **0,000226 USD**. Le texte des résumés n'est pas au journal (le moteur n'y écrit que `texte`
vrai ou faux) ; celui que Jarvis a relevé (une préférence non dite) est noté en B418.

## Appris

- `railway up` est SKIPPED quand les chemins surveillés de Railway (`src/**`) ne changent pas par rapport au déploiement
  actif : pour un changement de variable seule, la voie est « Redeploy » du déploiement actif (même image, variables du
  moment). Noté dans la procédure (section 6).
- Retour arrière : `ORIENTIA_MEMOIRE=off --skip-deploys`, puis « Redeploy » du déploiement actif ; témoin `memoire.etat`
  `off`.
