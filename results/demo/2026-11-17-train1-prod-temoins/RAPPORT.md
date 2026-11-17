# Train 1 en prod : témoins (17/11/2026)

Phrase unique de Matteo tapée à 18h14 (section 8 de `docs/catalogue/train1/PROCEDURE-prod-train1.md`) ; témoins réels
sur le go de Jarvis (délégation de Matteo).

## Mise en prod

- Base sur le volume `base_c_20261117_train1/` : 426 754 048 et 1 161 044 octets ; empreinte relue sur le volume
  (fichiers retéléchargés) 0cf2d76283bc / 5546f167a65a, égale à l'attendue ; copie de secours
  `~/projets/.orientia-bases-ref/train1_0cf2d76283bc.*`.
- 18h36 : `ORIENTIA_BASE_C_PATH` posée en `--skip-deploys` ; PR #339 prête puis fusionnée (09ba8d58) ; déploiement de la
  fusion afa662e3 SKIPPED (CI GitHub bloquée par la facturation) ; `railway up` du contexte tiré de 09ba8d58 (empreintes
  vérifiées avant envoi) : déploiement **25d78a57 SUCCESS**, servi à 18h38. Ancre de retour : c0f44e52.

## Témoins

1. `/health` : ok true ; v2w, src_v2_sha 370fa0340033, prompt b76f2e49189e, base 0cf2d76283bc / 03cf2b976d58, corpus
   7f55d16cf496 ; cerveau Scaleway, secours Mistral, sans anomalie ni sabotage ; mémoire on, effective, secret ;
   relecture copie ; vérificateur en observation ; échéance 210 ; clé Mistral active. 0 écart.
2. Canary : job GitHub non démarré (facturation) ; canary local contre `docs/prod/empreintes_attendues.json`
   d'origin/main : VERT. (Un premier canary local avait lu la `main` locale du worktree, datée du 03/10 : faux rouge
   contre des empreintes v2f, corrigé.)
3. Trois tours réels, 0,227921 USD au total (plafond 0,40) :

| Tour | Verdict | Coût | Ce qui prouve la nouvelle base |
|---|---|---|---|
| Licence pro Commerce et distribution, Clermont | VERT, 37 s | 0,070861 | fiche univ:s8949965feaf (absente de la base v2t) : « à 6 mois : 96 % ; à 12 mois : 100 % ; à 18 mois : 85 % », 26 diplômés sortis, 8 poursuivants |
| Salaire, chef d'exploitation des remontées mécaniques | faux ROUGE du lanceur, juste sur le fond | 0,045641 | salaire du débutant de l'Onisep (absent de la base v2t) : « entre 2 500 et 3 000 euros brut par mois » ; le critère cherchait « 3000 » collé, corrigé (« 3 000 » accepté) et vérifié à sec dans les deux sens |
| PASS option Droit, Chalon-sur-Saône (nouveau 2026) | VERT, 28 s (rejoué seul sur go de Jarvis) | 0,111419 | psup:52262 (absente de la base v2t) : « nouveau au catalogue Parcoursup 2026, et les chiffres de sa première session (...) ne sont pas encore publiés » |

4. Lignes de journal (`lignes_temoins.jsonl`, les trois seules ; le journal brut, qui porte d'autres conversations,
   n'est pas versionné) : v2w, secours « aucun », appels tous Scaleway, premier appel 9 247, 9 244 et 9 240 jetons
   (seuil 9 400).

## Suites (backlog)

- B471 : fourchette Onisep réordonnée au lieu d'être citée telle quelle (fond juste).
- B472 : le vérificateur classe ce salaire « non adossé » (`chiffres_non_adosses`, en observation) : à régler avant tout
  passage en actif.
- B473 : marge du premier appel, 153 jetons ; +378 caractères de catalogue (type licence_pro sur trois outils).
