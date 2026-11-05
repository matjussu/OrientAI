# Passer L1 en prod : plafond, billet, budget (geste de Matteo)

**Rien de ce fichier n'a été joué en prod.** PR moteur et PR site vers `main` : ouvertes, vertes, jamais fusionnées par un agent.
Ordre imposé : le moteur d'abord, car le site passe ensuite par `POST /v2/court`. Le moteur seul ne change rien au service : billet en `verifie`, budget actif.

## Variables

| Où | Nom | Valeur |
|---|---|---|
| Railway | `CLAIRIERE_BILLET_SECRET` | `openssl rand -base64 32`, la même que sur Vercel |
| Vercel, prod | `CLAIRIERE_BILLET_SECRET` | la même |
| Vercel, prod | `CLAIRIERE_SUJET_SECRET` | `openssl rand -base64 32`, Vercel seulement : le moteur n'en a pas besoin |
| Railway, facultatif | `ORIENTIA_BUDGET_JOUR_USD` | absent : 30 (D8) |
| Railway, facultatif | `ORIENTIA_ALERTE_TELEGRAM_JETON`, `ORIENTIA_ALERTE_TELEGRAM_CHAT` | bot dédié, en envoi seul. Absents : journal seul |

Poser une variable Railway redéploie le dernier commit de `main` (`reference_railway_variable_deploie_le_dernier_commit`). À faire avant la fusion, sans effet sur le service.

## Étapes et témoins

1. **Variables** ci-dessus. Témoin : `GET /health` toujours vert.
2. **Fusion de la PR moteur.** Témoins : `railway deployment list` en SUCCESS ; `GET /health` : `v2.src_v2_sha` toujours `e9f4e54923d4`, `billet.etat` `verifie`, `billet.secret` true, `budget.plafond_usd` 30 ; canary vert.
3. **Fusion de la PR site.** Témoins, depuis un navigateur : une question reçoit sa réponse et son titre ; au journal du moteur, plus de `absent_toleré` ; `budget.depense_usd` monte.
4. **`ORIENTIA_BILLET=exige` sur Railway.** Témoin gratuit : un appel avec la bonne clé et sans billet rend 401. Une question depuis le navigateur répond toujours.
5. Dans les jours qui suivent : retirer `MISTRAL_API_KEY` de Vercel, que le site n'utilise plus. **Vérifier d'abord qu'aucun autre code ne la lit.**

## Retour arrière

| Symptôme | Geste |
|---|---|
| Élèves refusés après l'étape 4 | `ORIENTIA_BILLET=verifie` sur Railway : un déploiement, sans code |
| Budget qui bloque à tort | `ORIENTIA_BUDGET_JOUR_USD` plus haut : un déploiement |
| Site en cause | Revert de la fusion du site. Le moteur en `verifie` accepte l'ancien site. Mais en `exige`, repasser d'abord en `verifie` |
| Moteur en cause | **Revert du site d'abord**, sinon titre et résumé tombent, puis revert du moteur |

## Limites connues de L1 seul

- `mur` s'affiche en ligne de panne : les écrans de pause arrivent avec LC. **Filtre en panne ET budget atteint : `aide: true` n'est pas encore affiché par le site de L1 seul.** Les deux en même temps seulement, et le budget atteint est déjà une alerte.
- Un redémarrage oublie les tours lancés : un billet déjà servi peut repartir une fois pendant ses 300 s. Borné par le budget.
- Tous les élèves restent en classe `gratuit` : pause à 24 USD sur 30 (part 0,8). Réglable par `ORIENTIA_BUDGET_PARTS`.
- Le plafond chez Scaleway n'est pas posé ni essayé (`MESURES-L0.md`).
