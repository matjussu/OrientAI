# Mise en prod des filets B172 et B174 : témoins du 27/10/2026 au soir

Ordre 2026-10-27-1515, go de Matteo 13669 relayé par Jarvis, procédure `docs/prod/PROCEDURE-prod-filets.md`.

## Gestes

| geste | résultat |
|---|---|
| fusion de #292 (docs du lot vitesse 2) | `c80d8cb4`, Railway `c9e6e7c7` SKIPPED, `/health` inchangé |
| contrôles d'avant, 18h52 | aucune ligne v2 dans les 200 dernières lignes du journal ; canary local VERT ; `temoins_filets.py sante` ROUGE (attendu) ; aucune variable `ORIENTIA_SABOTAGE_*` parmi 29 |
| fusion de #294 (tête 8a1b92c2, CI verte) | `fd84ccac`, Railway `90768cda` SUCCESS (créé à 18h52:51), `39af41b0` REMOVED |

## Témoins (section 3 de la procédure)

| témoin | résultat | trace |
|---|---|---|
| `/health` contre `empreintes_attendues.json` | VERT (v2p, 1fdc4860dbb1) | `temoin_health.txt` |
| `temoins_filets.py sante` | VERT : `silence_s` 15.0, Scaleway actif, `sabotage` null | `temoin_health.txt` |
| canary | run 40555487700, success sur fd84ccac | GitHub Actions |
| trois vraies questions | VERT x3, 40,04 / 60,31 / 42,38 s, 0,221696 USD, `/health` conforme après | `tours.json` |
| lignes de journal, contrôle v2p | VERT x3 | `temoin_lignes_v2p.txt` |
| lignes de journal, contrôle des filets | VERT x3 : `garde_rendu` présent et null ; premier octet de chaque appel Scaleway de 0,38 à 1,75 s | `temoin_lignes_filets.txt`, `lignes_journal_railway.jsonl` |
| réponses relues | justes ; garde jamais déclenchée ; « 7 sur 10 » pour Nanterre | `tours.json` |

## Latence signalée, puis expliquée

Les tours ont duré 40,0 / 60,3 / 42,4 s, contre 22,8 / 20,5 / 15,3 s aux témoins de la v2p du 26/10 : débit de 38 à 53
jetons de sortie par seconde d'appel, contre 142 à 229, pour un volume de sortie comparable. Sonde appariée (go de
Jarvis, vers 19h05, `docs/fiabilite/b172/sonde_appariee_2026-10-27.json`) : même demande, 600 jetons, ordre alterné,
sans flux 37,2 / 40,1 / 41,0 jetons/s, avec flux 42,5 / 57,6 / 57,0. **Le flux n'est pas en cause** : Scaleway était
lent ce soir-là avec ou sans flux. Aucun retour arrière. Coût de la sonde : environ 0,023 USD.
