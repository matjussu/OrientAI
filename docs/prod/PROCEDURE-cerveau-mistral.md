# Procédure : cerveau chez Mistral, Scaleway en secours

Ordre 2026-11-24-0720 (avenant de Jarvis), go de Matteo 15952, option B 15963 : **une seule mise en prod** qui porte
#350 (402, 404, 410 dans les motifs de bascule), le code de l'inversion (`ORIENTIA_CERVEAU_SECOURS`) et le réglage
Mistral. Mise en prod depuis le terminal de Claudette 2, sur la phrase de Matteo, après le point de Jarvis. La page
Confidentialité du site change le même jour (OrientAI_Platform #195).

## 1. Pourquoi

Coût par question aux mêmes jetons, 161 tours de la v2w (15 au 21/11, `results/multiversion/2026-11-*/v2w__*.jsonl`) :
GLM 5.3 chez Scaleway 0,106 USD, chez Mistral 0,042 USD (0,046 avec la majoration UE supposée). Mistral remise le cache
(75 % de l'entrée), Scaleway non (facture d'octobre, B143). Prix Mistral : tarif, pas encore facture (B684). Qualité :
même modèle, non comparée fournisseur contre fournisseur (le banc prévu a été annulé par Matteo, 15950).

## 2. Avant le geste

1. #350 fusionnée, cette PR remise sur `main` et fusionnée, suite complète verte sur la tête fusionnée (sous garde).
2. `/health` relu : `version` v2w, `src_v2_sha` 48e853905c25 (ce lot ne touche pas `src/v2`), `cerveau.actif` scaleway.
3. **Ancre de retour** : l'identifiant du déploiement actif, relu par `railway deployment list --json` au moment du
   geste (d8f208f8 le 24/11 au matin), noté ici.
4. Aucun tour en cours : la ligne de journal du dernier tour `/v2/answer/stream` est écrite.
5. `SCALEWAY_API_KEY` présente sur le moteur (nom relu par `railway variables`, jamais la valeur).

## 3. Le geste

La CI GitHub ne démarre plus depuis le 11/11 : une fusion est SKIPPED chez Railway. Le code part donc par `railway up`
d'un contexte construit depuis la tête de `main` (`git archive`, chemins du `Dockerfile`, chemin ABSOLU ; mémoire
`reference_gestes_railway_vercel_05-11`). Ce geste exige l'autorisation écrite de Matteo dans la session.

1. `railway variable set ORIENTIA_CERVEAU_SECOURS=scaleway --skip-deploys`
2. `railway variable set ORIENTIA_CERVEAU=mistral --skip-deploys`
3. `railway up <contexte absolu> -p <projet> -e production -s <service> --ci`, qui déploie le code ET lit les deux
   variables au démarrage.

Les variables d'abord, le code ensuite : le code d'avant ignore `ORIENTIA_CERVEAU_SECOURS`. Et si `railway up`
échouait, `ORIENTIA_CERVEAU=mistral` posé sans le code donnerait Mistral SANS secours au prochain redéploiement. **En
cas d'échec du `railway up`, remettre `ORIENTIA_CERVEAU=scaleway --skip-deploys` aussitôt.**

## 4. Témoins

1. `/health` : `cerveau.actif` mistral, `modele` zai-glm-5-3, `secours.fournisseur` scaleway, `secours.silence_s` 15,
   `silence_s` null, `demande` mistral, `anomalie` et `sabotage` nuls ; `src_v2_sha` 48e853905c25 ; `mistral_cle` ok.
   Après B685 (`docs/fiabilite/b685/PROCEDURE-prod.md`) : `silence_s` 15 et un bloc `debit` sous l'actif.
2. Canary local : `python scripts/prod/canary_health.py` VERT (il exige désormais un secours : `exige_secours`).
3. **3 tours réels** par le site : chaque ligne de journal porte `cerveau` = liste d'appels `mistral` sans `echec`,
   `appels[].fournisseur` = mistral, et un `cout_facture_usd` vers 0,03 à 0,05 USD. Le texte s'affiche dans le site.
4. Rien ne témoigne du secours en prod sans casser Mistral : le secours est prouvé par les tests (`tests/api/
   test_cerveau.py`, `test_inv_*`, levier `mistral_en_panne`), pas par la prod.

## 4 bis. Le site, le même jour (Matteo 15969, option A : sans annonce préalable, aucun utilisateur)

Ordre qui évite une fenêtre où la page dit faux, proposé par Jarvis le 24/11 :
1. Moteur d'abord : sections 3 et 4, témoins verts.
2. Dans la foulée : la date « Mise à jour le » de OrientAI_Platform #195 recalée sur le jour du geste, module régénéré
   (`node scripts/legal/textes.mjs`), tests juridiques verts, puis fusion de #195 ; témoin : la page
   `/confidentialite` de clairiere.eu dit « Mistral AI ... rédiger les réponses de Claire » et Scaleway en secours.
Entre les deux, la page dit encore « Scaleway rédige » alors que Mistral rédige : fenêtre de quelques minutes, dans le
sens prudent (la page cite déjà les deux fournisseurs et la conservation de 30 jours chez Mistral). L'ordre inverse
ouvrirait une fenêtre où la page annonce un sous-traitant principal qui ne l'est pas encore.
Retour arrière du moteur (section 5) : revert de #195 le même jour.

## 5. Retour arrière

- **Retour au réglage d'avant, sans code** : `railway variable set ORIENTIA_CERVEAU=scaleway --skip-deploys`, puis
  « Redeploy » du déploiement actif au tableau de bord par Matteo (chemin mesuré le 15/11 : 897839e5, même code, variable
  effective ; trois `reason: redeploy` depuis l'arrêt de la CI, aucun SKIPPED). Scaleway redevient principal, avec
  Mistral en secours ; `ORIENTIA_CERVEAU_SECOURS` est alors ignorée (une anomalie le dit si elle vaut autre chose que
  mistral : la retirer ou la poser à vide).
- **Retour du code** : « Redeploy » de l'ancre notée en 2.3, après avoir remis `ORIENTIA_CERVEAU=scaleway`.

## 5 bis. Variables : divergence du 24/11, close à 12h58

Après le 4e témoin (132,6 s), le retour à Scaleway a été préparé sans redéploiement à 12h44 (`ORIENTIA_CERVEAU=scaleway`,
`ORIENTIA_CERVEAU_SECOURS` vide) puis suspendu par Jarvis ; pendant 14 minutes, les variables disaient Scaleway alors que
68cdc6c8 servait Mistral, et un redéploiement aurait basculé le cerveau sans qu'on le veuille. **Décision de Matteo
(15986) : on reste sur Mistral** ; variables remises à 12h58 (`ORIENTIA_CERVEAU=mistral`, `ORIENTIA_CERVEAU_SECOURS=scaleway`,
`--skip-deploys`), relues, /health inchangé (actif mistral, secours scaleway, anomalie nulle), canary VERT.
**Règle pour la suite : un retour préparé sans redéploiement se défait aussitôt que la décision tombe, et `railway
variables` se relit avant tout redéploiement.**

## 6. Surveillance de la première semaine (seuils acceptés par Jarvis le 24/11)

Base : Mistral, 161 tours v2w de banc, médiane 29,4 s, p90 85,2 s, 3 échéances à 210 s (toutes au banc du train 1,
17/11) ; Scaleway, 41 tours réels de prod avec cerveau (09 au 22/11, journaux Railway relus le 24/11), médiane
32,8 s, p90 130,4 s, 1 échéance (13/11), 1 tour en secours (09/11). Environ 4 tours réels par jour : sur une semaine,
un p90 ne se lit pas, d'où des déclencheurs absolus, relus chaque jour dans les journaux Railway
(`railway logs <déploiement> --deployment --json`, lignes `/v2/answer/stream`).

**On revient à Scaleway (section 5) si :**
- (a) 2 tours arrivés à l'échéance de 210 s parmi les 20 derniers ;
- (b) la médiane dépasse 60 s sur au moins 10 tours ;
- (c) un 401 ou un 402 de Mistral sur le cerveau, ou 3 tours de suite en erreur ;
- (d) plus de 1 tour sur 10 servi par le secours Scaleway.

Ces seuils sont prudents, pas mesurés : banc et prod n'ont pas les mêmes questions (BACKLOG B688).

**Après B685, compter à part les bascules pour lenteur et pour silence** (demande de Jarvis du 24/11, B706) : lignes de
journal dont `appels[]` porte une entrée `mistral` avec `echec` = `FournisseurLent` ou `FournisseurMuet`, avec leur
`fenetre_min_car`, `premier_octet_s` et la durée du tour. La variabilité à l'intérieur d'un appel Mistral normal n'est
pas mesurée (`docs/fiabilite/b685/MESURE.md`, section 7) : une bascule pour lenteur sur un tour dont Mistral écrivait
ailleurs à son débit normal est une bascule à tort possible, à rapporter à Jarvis avec sa ligne de journal. Ces
bascules entrent aussi dans le seuil (d).

**État de départ (mise en prod du 24/11, `results/demo/2026-11-24-cerveau-mistral-prod-temoins/RAPPORT.md`) : 1 échéance
sur 4 tours** (décision de Matteo 15986 après le 4e témoin) (témoin bts_info, 199,7 s, 171 s sur un seul appel à Mistral), un tour lent (71,2 s) et un rapide (6,6 s).
Surveillance ouverte le 24/11. Le 4e témoin (132,6 s, sans échéance) sort de la règle : le seuil de 120 s sur un seul
tour, posé par Jarvis pour les témoins, était mal calibré (p90 de la prod Scaleway : 130,4 s), et la décision est revenue
à Matteo. Le seuil (a) compte l'échéance du tour 1 : une 2e parmi les 20 derniers déclenche le retour. **Suivi du coût
réel par tour** en plus : `cout_facture_usd` et `appels[].cache` des lignes de journal (B683).

## 7. Ce qui change pour les lecteurs

- `/health` : bloc `cerveau` ci-dessus. UptimeRobot ne lit que `"v2":{"ok":true,` et `mistral_cle` : inchangé.
- Journal : `cerveau` redevient une liste (Mistral principal, secours Scaleway), comme sous Scaleway.
- Coût : le budget du jour (`src/api/budget.py`) et les avis comptent `cout_facture`, cache remisé : environ 2,5 fois
  plus de tours pour les mêmes 30 USD.
- Un Mistral principal muet n'est pas détecté : il attend l'échéance de 210 s (B685). **Après B685** : muet 15 s, sous
  1 548 caractères sur 20 s de temps actif ou sous 2 322 sur 60 s réelles, il bascule chez Scaleway, et le reste du tour y va directement (bascule collante) ; le
  journal porte `premier_octet_s`, `silence_max_s`, `fenetre_min_car` et `fenetre_reelle_min_car` pour chaque appel à
  Mistral. Chez Scaleway aussi, un morceau de flux illisible fait maintenant basculer (au lieu d'une erreur du tour).
- Un refus de Mistral (401, 402, 403) sur un appel au cerveau s'inscrit au registre des refus réels
  (`comptage.REFUS`) : le bloc `mistral_cle` de `/health` passe au rouge, et le canary avec, même quand Scaleway a servi
  le tour en secours. Voulu : c'est le compte Mistral qui est en cause, et le filtre comme l'embedding en dépendent (B700).
  Constaté par la suite de #351 le 24/11, où ces refus de test rougissaient `test_controle_cle.py` avant l'isolement du
  registre dans `tests/api/test_cerveau.py`.
- Mistral reçoit désormais la conversation entière à chaque tour, plus seulement la question (filtre, embedding,
  résumés). Mode sans conservation demandé par Matteo, sans réponse : la page dit « jusqu'à 30 jours » (B687).

## 8. Limites (relecture indépendante du 24/11 sur 5dc288c7, relayée par Jarvis)

- **B685, variabilité non mesurée** : le débit minimal repose sur des débits moyens par appel (75 appels en flux du
  20/10, plus bas 38,2 jetons par seconde) ; une pause longue à l'intérieur d'un appel Mistral normal n'est pas exclue.
  Surveillance à part des bascules pour lenteur, section 6. Que Mistral facture un flux coupé n'est pas établi : borne
  haute, l'entrée entière de l'appel coupé, une fois par tour (`docs/fiabilite/b685/MESURE.md`, section 6).
- **B685, bascule collante** : après un silence ou une lenteur de Mistral, le reste du tour va chez Scaleway ; si Scaleway
  échoue à son tour, le collant est levé et le nouvel essai du pipeline retente Mistral (relecture du 24/11, point 3).
  Sous Scaleway principal (non servi), un Scaleway muet colle aussi (B709).

- **Le canary vérifie que le secours est déclaré, pas qu'il répond.** Un compte Scaleway mort (clé refusée, compte
  supprimé) laisse le canary VERT, alors que chaque bascule échouerait en 401, 404 ou 410 : on ne le verrait qu'au
  premier tour qui en a besoin. Rattaché à B681 (sonde gratuite de la clé Scaleway).
- **Une panne du compte Mistral (401, 402, 403) ne fait basculer que le cerveau.** Le filtre se rabat sur les mots-clés
  (`src/v2/routeur.py`, lignes 311 et 312, relu le 24/11) et l'embedding de `chercher_connaissance` échoue (`src/v2/pipeline.py`,
  lignes 540 à 542) : dans ce sens, le secours protège moins que dans l'autre, où Mistral gardait tout. B700, sans
  correctif aujourd'hui.
- **Coupure réseau en cours de génération** (`RemoteProtocolError`) : basculée, donc la demande peut être payée deux
  fois (une génération coupée chez le principal, une complète chez le secours). Le cas existait déjà sous Scaleway
  principal ; rien de neuf. B701.
- **Un secours Scaleway muet** échoue en `SILENCE_S` (15 s), pas à l'échéance : testé sur un vrai serveur local,
  `tests/api/test_flux_scaleway.py`, `test_inv_secours_scaleway_muet_echoue_vite_et_journalise`, levier `silence_ignoree`.
