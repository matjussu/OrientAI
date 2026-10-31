# Point de reprise OrientAI, ecrit le 05/09/2026 (Jarvis), mis a jour le 28/10/2026 (Claudette 1 et Claudette 2)

> **Plan de référence du cerveau v2 (depuis le 25/09/2026)** : `docs/cerveau/` - contrat v1.2
> (`CONTRAT-cerveau.md`, feuille de route section 13, méthode section 14), gate F
> (`gate_f/requetes_gate_f.json`, 30 questions-tests), contrats de l'étape 3
> (`etape3/CONTRAT-etape3.md` v2), de l'étape 4 (`etape4/CONTRAT-etape4.md` v1.5) et du lot C
> (`lotC/CONTRAT-lotC.md` v1.2), de l'étape 6 (`etape6/CONTRAT-etape6.md` v1.10) et de l'étape 5
> (`etape5/CONTRAT-etape5.md` v1.1, gate G5 `etape5/gate_g5/conversations_g5.json`). Ce fichier reste le journal de
> reprise ; en cas d'écart, c'est `docs/cerveau/` qui fait foi pour le plan.
>
> **Forme des réponses (depuis le 01/10/2026)** : `docs/forme/` - contrat du lot B (`CONTRAT-forme-lotB.md` v1.1, en
> prod), rapport du re-banc (`RAPPORT-forme-lotB.md`), faisabilité (`FAISABILITE-forme.md`). Il fait foi pour la
> désignation `[[id]]`, les blocs du front, le prompt v4 et la version v2f.
>
> **Lot du panneau (depuis le 02/10/2026, contrat v1.0 validé par Matteo, 11143)** : `docs/panneau/CONTRAT-panneau.md` - panneau de
> fiche, page « Mes possibilités » en frise, route de lecture `GET /v2/fiches`, trame `formations` v1.2. Mesures
> rejouables dans `docs/panneau/mesures/`.

## 31/10/2026, ~12h Paris : CHECKPOINT (Claudette 2), éclaireur L3 lu, banc commun prêt sur le papier (Mistral), P3 et P4 faits

Branche `feat/vitesse-lot3` (wt-vitesse3), tête b50ff324, tout poussé. Matteo 13923 : bancs chez Mistral, test court
chez Scaleway avant chaque prod ; pause ce week-end ; banc commun lundi sur go de Matteo.

- **Éclaireur L3** (`results/multiversion/2026-10-30_eclaireur_l3/RAPPORT.md`) : rejeu du 31/10 (sonde du débit
  passée), lu sur 7 conversations communes, 7,45 USD sur 9. NE PASSE PAS : K1 85 % (il fallait 80 %), K2 +32 % (M1 fait
  réfléchir plus au 1er appel) ; K3, K4 et K5 tiennent. Bilan au tour entier : M1 neutre à favorable, dans le bruit
  (tours sans mécanisme : environ -20 s chacun). **M1 gardé** (Jarvis), relevé tour par tour au banc.
- **V-INF-04.1** : « length » deux fois puis réponse vide sur LES DEUX bras : le tour, pas la v2u.
- **Défauts d'instrument corrigés** : plafond de 120 s par appel malgré l'échéance longue (7e9fc3c7, garde
  `garde_echeance.py`) ; réponse vide qui perdait le facturé et les appels (dbc94ed1 ; registre de L3 corrigé ff67f4da,
  accord de Jarvis).
- **Banc commun chez Mistral** (`results/multiversion/2026-10-30_banc_commun_v2u/REGLE.md`) : Mistral refuse « none »
  (sonde du 26/10), donc **L2 éteinte** sur les deux bras (`ORIENTIA_BANC_SANS_L2`, f9f03e07) ; ce que le banc ne
  mesure pas écrit ; D7 servi par Mistral (`controles_code_v2u.py --cerveau`) ; `garde_banc_mistral.py` ; P8 : « length »
  et réponse vide comptés comme pannes, arrêt à 8 par bras ou B au-delà de A + 3 ; test court chez Scaleway avant la prod
  (C4, D13, une réécriture « none » réelle). **Budget : 12 USD estimés, plafond 15** (au lieu de 26,1 et 30 chez Scaleway).
- **P3 fait** : main 43740d34 (v2t en prod, f9853139b994) fusionné (6ab36390) ; v2u **04de516450c5** sur `git archive`,
  base 2e86c1b31161 (53235ba9) ; 447 tests légers verts (sans base).
- **Reste avant le go de lundi (0 USD)** : suite hors ligne complète et ignorés jouables sur la nouvelle tête (au tour,
  garde 12 Go) ; P5 (`controles_code_v2u.py`, `attribuer.py` sur les traces des éclaireurs) ; aménagement du contrôle
  commun de P8 avec témoins (B343) ; `jouer.sh` du banc chez Mistral et racine A refaite sur 2a48941f avec la base finale
  (B344) ; extraction de D13 affinée avec témoins.

## 30/10/2026, ~19h40 Paris : v2t EN PROD depuis 19h11 (merge 2a48941f, déploiement e244b5f1), témoins VERTS, correctif front #120 en relecture

**Suite : (1) Jarvis relit et fusionne OrientAI_Platform #120 (ids `[univ:...]` retirés du texte), puis refait son
témoin Chrome sur clairiere.eu ; (2) PR de docs de ce point (branche `docs/prod-v2t-faite`) vers `main`, sur go ;
(3) B336 (cartes perdues quand le modèle recopie `[id]`), lot à part ; (4) mémoire du service relue au repos.**

- §5 fait par Jarvis (Matteo 13912) après le refus du classifieur côté Claudette 1 : variable `base_c_20261030_v2t/` à
  19h05:2x, fusion de #303 à 19h05:36 (merge **2a48941f39cf**, tête 807d2300) ; déploiement Railway **e244b5f1**
  SUCCESS à 18:11:42Z.
- §6 tous VERTS (0,360282 USD) : /health 9/9 contre `main`, filets, canary 41104829315 sur 2a48941f, Q1 MIDO, Q6
  « 80 places », E12 « Londres », lignes (1er appel 8 652 à 8 655 jetons), `/v2/fiches` d'une L2 du site avec
  `selon_universite`. Mémoire du service 841 Mo. Bouton « Voir sur le site de Dauphine » non ouvert par Claudette 1.
- Rouge vu par Jarvis à 19h14 (tour 2e125c84, secours brouillon) : ids `[univ:...]` au texte et aucune carte du site.
  Cause : le modèle recopie la forme `[id]` des outils ; le front ne retirait pas `univ`. Pas de retour arrière
  (Jarvis) ; correctif front #120 (a6fa992, test rouge sur `main`, CI verte), worktree
  `~/projets/OrientAI_Platform-wt-fix-univ`. BACKLOG B336 à B338.
- Dépense du geste : 1,146663 USD (rejeu 0,786381, témoins 0,360282).

## 30/10/2026, 19h05 Paris : MISE EN PROD v2t (Claudette 1, ordre 2026-10-30-1840) BLOQUÉE AU §5, prod v2s INTACTE

**Suite : quand Matteo a ajouté à `allow` de `~/projets/.claude/settings.local.json` les 3 règles exactes (variable v2t,
`gh pr merge 303 --merge --match-head-commit 807d2300025f37f0c9a9dabc8dc6b74ea4e767c0`, variable de retour sur
`base_c_20261029_v2s/`) et que Jarvis redonne go (13911 en cours) : relire tête, PR et tours en cours (§1), puis §5
d'un tenant hors des minutes :15 à :35, puis §6. Ce soir ou demain matin.**

- État exact à 18:04Z : base v2t **déjà déposée** dans `base_c_20261030_v2t/` du volume (406 392 832 et 1 153 345
  octets, retéléchargés : 2e86c1b31161 et b4d0499d9355, identiques ; copie de secours
  `~/projets/.orientia-bases-ref/v2t_finale_2e86c1b31161.*`) ; **variable inchangée** (`ORIENTIA_BASE_C_PATH` =
  `base_c_20261029_v2s/`, relue après le refus) ; **#303 non fusionnée** (prête, MERGEABLE CLEAN, CI verte sur
  807d2300) ; déploiement actif 25405886 (fd45fc21, v2s). Aucune fenêtre incohérente : la v2s ne lit pas le dossier v2t.
- Refus : le classifieur a refusé `railway variables ... --set ... --skip-deploys` (« Production Deploy ») AVANT
  exécution ; aucune règle exacte n'existait (seules celles de la v2j). Pas de contournement (procédure §5.2).
- **Ne pas pousser sur `feat/dauphine-lot` avant la fusion** : la règle de fusion et le go portent sur la tête
  807d2300. Ce point de reprise est commité en local seulement, poussé après la fusion.
- Fait avant : §1 relevé conforme (17:37Z) ; §2 #303 titrée pour la prod et sortie du brouillon ; §3.2 rejeu court
  chez Scaleway, 0,786381 USD sur 1,00 (`results/demo/2026-10-30-v2t-rejeu-scaleway/RAPPORT.md` : Q8 rouge au 1er tirage
  sur la désignation, rejoué juste et désigné mais servi par le secours de l'échéance en 119 s ; lu par Jarvis comme
  non bloquant) ; §4 base sur le volume (17:46Z).

## 30/10/2026, ~18h45 Paris : LOT DAUPHINE (Claudette 1), RECETTE v2t FINIE (non concluant sur D1b seul), « go A » de Matteo (13908), PROCÉDURE DE PROD ÉCRITE, prod ce soir sur l'ordre de Jarvis

**Suite : ordre de mise en prod par Jarvis (/order), après /clear et session-resume. Déroulé de `docs/prod/PROCEDURE-prod-v2t.md` :
§1 relevé, §2 PR #303 prête, §3.2 rejeu court chez Scaleway (lanceur `results/demo/2026-10-30-v2t-rejeu-scaleway/rejeu.py`,
plafond 1,00, payant sur go), §4 copie de secours puis base sur le volume (`base_c_20261030_v2t/`), STOP, puis §5 variable
et fusion d'un tenant sur go et merge-approval, §6 témoins (`results/demo/2026-10-30-v2t-prod-temoins/temoins_prod.py`).**

- Back : PR #303, tête `a84957e9` (code inchangé depuis `d94d9ffb` ; après d94d9ffb, recette et docs seulement), `main`
  fd45fc21 ancêtre. v2t : `src_v2_sha` **f9853139b994**, prompt v10 8c50fd5d2442, corpus feb4fb4806ed, base
  **2e86c1b31161** / 47892be34907 = `data/processed/base_etape_c.sqlite` du worktree `~/projets/OrientIA-wt-dauphine`
  (manifeste b4d0499d9355). Image `orientia-v2t:d94d9ffb` gardée (9 clés sur 9 ; refus sur la base du gel).
- Base du gel 2c614d46a01f mise de côté dans `data/processed/gel_v2t_2c614d46a01f/` du worktree (Claudette 2 la relit
  pour ses éclaireurs : ne pas la supprimer sans son accord).
- Recette (`results/multiversion/2026-10-30_recette_v2t/RAPPORT.md`) : R1 (12 tours) a trouvé D-R1-1 (unités des valeurs
  du site : le vérificateur retirait les capacités), D-R1-2 (types=licence et le grade de licence), D-R1-3 (`metiers` sur
  une fiche du site), K-T4 ; corrigés avec tests et leviers (`a6df9d74`, `1bb4038d`, `b17aa0da`), base reconstruite
  (diff : seule la colonne `unite` de 504 lignes `site_*`), suite complète 5 213 verts ; R1bis : K durs verts. R2 : D2 à
  D9 tenus sauf D8 (13 contre 6), non imputable au rejeu R3 (4 contre 5). Juge : D1a tenu après R3 (1 contre 1), D1b
  -0,089 après R3 : NON CONCLUANT, présenté par Jarvis, « go A » (13908). Dépense 12,0879 USD sur 16,50.
- Arbitrages de Jarvis : K-T3 « attribution par le contexte » verte et comptée ; compte de Q7 au BACKLOG (B334) ; erreur
  de commune Nancy/Vandœuvre (B335) ; V-SAN-15.0 faux positif du juge (cartes figées du 26/09) avec omission B17.
- Front F1 : #119 en prod depuis le 30/10 (890553bf) ; il sert aussi la v2s.
- Reste après la prod : `CLAUDE.md` du dépôt (statut), QG OrientAI (Jarvis), rejeu du juge non fait sur ChatGPT (copie de P2).

## 30/10/2026, ~11h55 Paris : LOT DAUPHINE (Claudette 1), back v2t GELÉ, front F1 VALIDÉ par Matteo, PAUSE jusqu'à 13h

**Suite, au go de Jarvis à 13h (rien d'ici là) : (1) mise en ligne du FRONT d'abord : PR OrientAI_Platform #119 (branche
`feat/fiches-universite`, worktree `~/projets/OrientAI_Platform-wt-univ`) sort du brouillon, merge et Vercel sur go ;
(2) recette de la v2t (R1 éclaireur Dauphine : L1 MIDO avec « MIDO » (poursuites L2 puis L3, AUCUN métier), « Finance »
ambigu (Claire demande ou liste), recherche par domaine qui rend des fiches Dauphine, question L1 nationale pour B325 ;
R2 non-régression côté v2t contre la référence v2s du 29/10 ; R3 conditionnel ; plafond 16,50 USD) ; (3) procédure de
prod v2t sur le modèle de `docs/prod/PROCEDURE-prod-v2s.md` (base `2c614d46a01f` sur le volume, variable, merge de #303,
témoins), prod le 13/11 sur go.**

- Back : PR OrientAI #303 (brouillon), tête `d17bbda9` (main fusionné : #301, #302 ; aucun fichier de src/v2). Gel :
  `src_v2_sha` `ac7688dd9627`, prompt v10 `8c50fd5d2442`, corpus `feb4fb4806ed` (index recalculé, 0,008679 USD), base
  `2c614d46a01f` / `4be6b21b9e9d` (diff contre la prod v2s : ajouts seulement). tests/api vert après fusion (270 + 40).
- Front : verify-kit v2 vert (Chromium seul ; WebKit fige WSL), captures `verify/captures/universite/` validées par Matteo
  (13874), un lien par information gardé. `outils.py` figé pour Claudette 2 (`ec328913`, puis le correctif B326 `21ecf73c`
  accordé).
- Mémoire du jour : dossier de tests mêlé à la base ; base précédente de côté avant chaque reconstruction ; une annonce
  n'est pas un accord pour un geste qui consomme.
## 30/10/2026, ~16h30 Paris : CHECKPOINT (Claudette 2), éclaireur L2 tenu, éclaireur L3 arrêté, rejeu prêt

Go de Matteo 13880 (option A, 39 USD, plafonds 47), par étapes. Branche `feat/vitesse-lot3` (wt-vitesse3), tête 7e9fc3c7.

- **Éclaireur L2** (`results/multiversion/2026-10-30_eclaireur_l2/RAPPORT.md`) : 4,58 USD sur 8. C1 à C5 tenus (C5 lu
  par Jarvis) ; réécriture pour chiffres seuls 19,9 s -> 6,6 s en temps normalisé ; C3 à la limite (5 contre 3). La
  réécriture « none » paraphrase moins que celle avec réflexion (médiane 1,5 phrase contre 3,5) : critère dur D13 ajouté
  au banc commun. B340 (sources sans lien en v2u), B341 (copie de base et racine A à supprimer après le banc).
- **Éclaireur L3** (`2026-10-30_eclaireur_l3/ARRET.md`) : arrêté par la garde à 16h20, 4,11 USD sur 9, NON LU. 11 tours
  sur 38 coupés : l'échéance longue ne relevait que le délai du tour, chaque appel restait à 120 s (`pipeline.py:465`),
  au débit bas de l'après-midi (95 jetons/s contre 182 pendant L2). Ma garde ne vérifiait pas l'absence d'échéance.
- **Corrigé (7e9fc3c7)** : levier `appliquer_echeance_longue` (versions/v2j.py, empreinte inchangée, recopié dans la
  racine A) ; `garde_echeance.py` dans les deux jouer.sh ; P6 prérequis du banc commun.
- **Suite** : rejeu de L3 (9 conversations, `preparer_rejeu.py` puis `CONVS_REJEU=... jouer.sh <racine A>`), dans les
  4,89 USD restants, seulement avec un débit Scaleway normal et sur go de Jarvis. Puis banc commun après la v2t finale
  (refusion de d94d9ffb, P3, P4, D13 affiné, P5).

## 30/10/2026, ~11h30 Paris : CHECKPOINT (Claudette 2), chantier vitesse prêt jusqu'au go payant

Branche `feat/vitesse-lot3` (worktree `~/projets/OrientIA-wt-vitesse3`), tête poussée 9b0f7853 + ce point. **v2u = v2t
gelée + vitesse**, `src_v2_sha` bec08e16eade (relevé sur git archive de la fusion 634189ca, inchangé par la fusion de
d17bbda9) ; base du gel 2c614d46a01f / 4be6b21b9e9d, corpus feb4fb4806ed, prompt v10 8c50fd5d2442 (hérités du gel
598cda91 de Claudette 1). Prod inchangée (v2s). Aucune dépense.

- **Code de la v2u, tout réglé par la version et chacun avec son levier** : B305 et L2 (réécriture), M1 santé d'office,
  M2 (thème, noms, rayon, homonymes d8a6098d, sigles de licence 36652e6f par `sigles_base.json`), M3 bloc de la formation
  résolue, M4 coût et salaire à la demande (salaire lu dans `fiche["insertion"]`, dfe84393), M5 ménage de la liste, L3b
  profil par le code (sans la commune, B315). TSI non mappé (B316).
- **Vérifié** : suite hors ligne 4 515 réussis, 838 ignorés, 0 échec ; les ignorés qui touchent le code changé joués sur
  la base du gel (32 fichiers verts) et le trou des 8 fichiers mixtes fermé (P1 : 210 + 22 verts), échecs de l'instrument
  seulement (B317) ; démarrage de la v2u sur la base du gel : empreintes vertes, refus sur la seule clé absente.
  Trace : `docs/vitesse/lot3/mesures/IGNORES-v2u.md`. Incident disque du tour (B319), sans perte.
- **Règles écrites avant tout jeu** (6e5249eb, 6465582e, 9b0f7853) :
  `results/multiversion/2026-10-30_eclaireur_l2/REGLE.md` (A = v2t, 15 tours par bras, 6,0 USD, plafond 8),
  `2026-10-30_eclaireur_l3/REGLE.md` (12 conversations tirées par script, 21 tours par bras, K1 à K5, 6,9 USD,
  plafond 9), `2026-10-30_banc_commun_v2u/REGLE.md` (P1 à P5, justesse D1 comme la v2q, vitesse V1 à V4 en temps
  normalisé, contrôles D2 à D9 et D11, attribution tour par tour ; 26,1 USD, plafond 30). **Total 39,0 USD estimé,
  plafonds 47** ; variante à environ 35 USD écrite d'avance (Jarvis la présente à Matteo après la recette Dauphine).
- **Scripts prêts, avec témoins** : `preparer_racine_a.sh` (racine A et base communes aux trois jeux), `jouer.sh` des deux
  éclaireurs, `lire_eclaireur.py` L2 et L3 (L3 passé sur 27 vrais tours de la v2s), `controles_code_v2u.py` (rend
  exactement les verdicts de la v2q sur son banc), `attribuer.py` (79 paires réelles lues ; bruit borne haute 22,2 s,
  B318).
- **Reste avant le banc** : go de Matteo ; éclaireurs joués (P2) ; refusion de la v2t qui part en prod, empreintes
  relevées, suite et P1 rejoués sur cette tête (P3) ; coût par tour recalculé sur les éclaireurs (P4) ; passer
  `controles_code_v2u.py` et `attribuer.py` sur les traces des éclaireurs (P5). Plage du BACKLOG du lot : B306 à B319
  pleine, la suite en B340 à B359.
- **Autre branche du chantier** : `fix/alerte-402-mistral` fusionnée dans main (#302) ; `feat/verificateur-chiffres`
  (worktree vitesse2) porte les mesures de la phase 0 (adff33af).

## 30/10/2026, ~10h30 Paris : CHECKPOINT (Claudette 2), L3 recadré par les besoins, M1 codé, arrêt du code jusqu'au 04/11

À reprendre de là :
- **Réorientation de Matteo (13851) et décision de Jarvis (13854)** : pas d'éclaireur L2 maintenant ; L3 est le cœur ; les
  éclaireurs de L2 et de L3 et UN banc commun de la v2u à la fin (environ 35 USD, vers le 12/11, sur go). Zéro dépense hors
  banc final (embeddings du rejeu du thème refusés : lus à l'éclaireur).
- **Carte des besoins** : `docs/vitesse/lot3/BESOINS-L3.md` (mesures `besoins.py`, `besoins_cible.py` sur
  `feat/verificateur-chiffres`, 214162ff à d4f1295d). Le temps est dans ce que les outils laissent décider au modèle
  (thème, lire ou non, profil, rayon, nom) ; appels sans apport 1 028 s et 2,19 USD ; l'outil cible résout la formation
  nommée et rend son bloc (neutre en coût : bloc réel de 1 714 caractères ; justifié par la délibération seulement).
- **L3 réécrit** (`CONCEPTION-L3.md`) : M1 santé d'office, M2 paramètres décidés par l'outil, M3 bloc de la formation
  résolue, M4 coût et salaire à la demande, M5 ménage ; L3b profil par le code à concevoir à part.
- **M1 FAIT** (ed8c947b) : règles de santé rendues d'office (réforme, admission en IFMK), réglé par version (v2u),
  levier `sante_d_office_absente`, témoin sur le banc vertical (0 déclenchement en informatique et en maths). Empreintes
  de la v2u relevées : `src_v2_sha` f1cfea42f3fc (b34235c3). Suite hors ligne : 4 400 réussis.
- **Mesures hors ligne faites** : thème de `chercher_connaissance` rejoué en lexical (sections identiques dans les 149
  appels, `rejeu_theme.txt`) ; taille réelle du bloc (418 fiches).
- **Le 04/11 à 12h** : Claudette 1 envoie à Jarvis « outils-stable » avec le SHA de `feat/dauphine-lot` ; rebase de
  `feat/vitesse-lot3` sur ce SHA (pas sur `main`), conflit attendu dans `src/api/v2.py`, empreintes de la v2u relevées de
  nouveau ; puis M2 à M5, avec les mesures qui demandent le tour (rayon, noms résolus).
- **D'ici le 04/11 (0 USD, sans base)** : conception de L3b (profil par le code) ; inventaire de B310 (IFSI et
  paramédical d'office : sections présentes et manquantes).
- **La règle de l'éclaireur L2** (c752ae28) nomme l'empreinte d'avant M1 : à réécrire avec les empreintes rebasées.
- **Hors chantier** : PR #302 (alerte 402) prête, prod sur go de Matteo.

## 30/10/2026, ~10h Paris : chantier vitesse (Claudette 2), phase 0 faite, L1 et L2 codés, v2u déclarée, éclaireur L2 prêt

Ordre 2026-10-30-0840 (Jarvis), 0 USD dépensé. Prod inchangée (v2s).
- **Phase 0 et réponses à Matteo 13838** : `docs/vitesse/lot3/PHASE0-et-PLAN.md`, `AUDIT-outils.md` et `mesures/` sur
  `feat/verificateur-chiffres` (3b228fc6 à 045dd42b). 165 tours servis par Scaleway : temps = jetons écrits (89 % de
  raisonnement) ; coût = entrée (62 %), outils 42 % du coût ; débit de Scaleway de 119 à 228 jetons/s selon le jour.
  Trois corrections de ma 1re version écrites dans le rapport : B305 sert la même réponse plus tôt (pas 14 échéances
  sauvées) ; vides restreints aux outils de formations ; lecture d'office des premiers résultats écartée (coût).
- **Plan, décidé par Jarvis** : L1 (temps normalisé + B305) ; L2 (réécriture des seuls chiffres sans réflexion) ; L3
  (outils et savoir d'office, après la fusion de v2t) ; option B : éclaireur L2 maintenant, puis UN banc commun de la
  v2u (B305 + L2 + L3) après L3. Noms : Dauphine = v2t (Claudette 1), vitesse = v2u, fusionnée après v2t.
- **Branche `feat/vitesse-lot3`** (worktree `~/projets/OrientIA-wt-vitesse3`, depuis `main` 989e3634), poussée, sans PR :
  a3f467a9 B305 à 30 s ; f8071a70 temps normalisé (`src/eval/multiversion/temps_normalise.py`, tours coupés
  « indéterminés ») ; 1d5a7227 conception L2 ; 569705c0 code L2 et B153 ; 5c0a2f38 **v2u déclarée** (`src_v2_sha`
  ad8a521581d5, prompt v8, base P2 ; échéance longue de banc `ORIENTIA_BANC_ECHEANCE_S` hors de `src/v2`) ; c752ae28
  règle et outils de l'éclaireur L2 ; 3629848f conception L3 et BACKLOG B306 à B312. Suite hors ligne : 4 392 réussis.
- **En attente** : go de Matteo pour l'éclaireur L2 (`results/multiversion/2026-10-30_eclaireur_l2/REGLE.md`, 15 tours par
  bras, ~6 USD, plafond 8) et le tour de Jarvis ; budget du banc commun présenté par Jarvis. Au go : recopier le go dans
  la règle, `preparer_racine_a.sh`, témoins de démarrage, `jouer.sh`.
- **Après la fusion de v2t** : rebase de `feat/vitesse-lot3` (conflit attendu dans `src/api/v2.py`, à résoudre par moi),
  nouvelles empreintes de la v2u, puis L3 (`CONCEPTION-L3.md`).
- **Hors chantier, livrés** : PR #301 (`tmp_path_retention_policy`) fusionnée par Jarvis (989e3634) ; PR #302 (alerte sur
  les refus de paiement de Mistral) prête, prod sur go de Matteo.
- **Pièges du jour** : un instrument qui compte les tours coupés comme tenus (17 sur 26) ; un gain annoncé avant d'avoir
  lu ce que sert le secours ; des « vides » qui n'en étaient pas (outils qui ne rendent jamais d'identifiant).

## 30/10/2026, ~10h30 Paris : LOT DAUPHINE (Claudette 1), back F1 + v10 + v2t déclarée, front F1 écrit, attente du tour

**Suite, au tour de Jarvis, un geste à la fois : (1) `PYTHONPATH=. python scripts/universites/fixtures_front_f1.py
data/processed/base_etape_c.sqlite ~/projets/OrientAI_Platform-wt-univ` ; (2) front (`~/projets/OrientAI_Platform-wt-univ`,
branche `feat/fiches-universite` 574ee0c, non poussée) : vitest, `tsc --noEmit`, eslint ; (3) suite complète du back
(défaut v2t) avec basetemp au scratchpad et df surveillé ; (4) verify-kit v2 (`/verify-web`) sur demande de tour à
part ; captures pour Matteo. Puis gel du back : relever ATTENDU_V2T (« a_relever ») sur un git archive, prompt v10 dans
VALIDES après validation de Matteo (diff envoyé à Jarvis), empreintes_attendues.json. Ne pas reconstruire la base tant
que Claudette 2 la lit (signal de Jarvis).**

- Back : `ec328913` = outils.py figé (« outils-stable » envoyé, Claudette 2 rebase dessus) ; F1 : désignation univ,
  bloc « universite », panneau `selon_universite`, recherche des fiches du site ; v10 `8c50fd5d2442` (en attente de
  Matteo) ; v2t déclarée (`b3292e7c`). Base v2t fichier `d6d3b5b482dc`, canonique `0942519dcc0e`.
- Tests au tour du 30/10 : `test_v2t_outils.py` 11/11 ; tests de base existants verts (3 mis à jour pour des catégories
  décidées) ; `test_fiches_c5_base` avec `C5_BASE` = base 8f1827b322de (wt-v2m) : 8/9, le rouge = `test_gc5_4` (empreinte
  à relever au gel).
- Leçons du jour (mémoire) : un dossier de tests se lance par fichier nommé quand la base locale existe ; une annonce
  n'est pas un accord pour un geste qui consomme (pnpm install lancé avant le OK de Jarvis, coût nul mesuré).
- Questions à Matteo en attente : compte « Je connais N », même liste, libellé du bouton (« Site de l'université »
  provisoire), validation du prompt v10.

## 30/10/2026, ~10h00 Paris : LOT DAUPHINE (Claudette 1), base v2t VERTE, F1 décidée dans la v2t, back F1 à coder

**Suite : coder le back F1 (`docs/universites/dauphine/lot/CONCEPTION-F1.md`, décision de Jarvis du 30/10) dans cet
ordre : (1) `src/v2/designation.py` (`_ID` += univ) et `src/api/fiches.py` (FORMAT_ID, RUBRIQUES univ, bloc additif
`selon_universite`) et `src/api/forme.py` (PLATEFORME univ -> « universite », bloc après MonMaster, `annee`) ; (2) le
module écrit `domaine_cle_site` ; (3) `src/v2/outils.py` (chercher_formations / chercher_masters : fiches univ: dans la
même liste) ; ping « outils-stable » + SHA à Jarvis le 04/11 à 12h (Claudette 2 rebase dessus). Puis prompt v10
(nom donné par Jarvis ; la v9 existe sur la branche de Claudette 2), front (worktree neuf de OrientAI_Platform, annonce
git avant ; verify-kit v2), recette (plafond 16,50 USD). Front déployé AVANT le back. Prod back le 13/11 sur go.**

- Base v2t construite (`data/processed/` du worktree, empreinte canonique `9b35585eefc5`), diff contre la v2s : ajouts
  seulement. Trace : `docs/universites/dauphine/lot/mesures/`. Contrat v0.4 (sections 9 et 10 : 2 constructions refusées
  par 7 contrôles existants, corrigées sans rien assouplir).
- Fait dans `src/v2/outils.py` : `suites` lit `poursuite_site` (B322), vraie raison (B326), alias MIDO dans `_indexer`
  (B332). Témoin L1 MIDO VERT (2 L2 puis 3 L3), rouge sous `ordre_perdu`. `src/v2/perimetre.py` : `site_universite`
  hors phrase.
- Défauts connus de la v2t sans F1 : `[[univ:...]]` brut dans la réponse (designation._ID), fiche univ rangée sous
  Parcoursup dans la trame (forme.PLATEFORME.get(..., "parcoursup")).
- Règles : base chargée = tour de Jarvis ; tests hors ligne par FICHIER NOMMÉ (`tests/universites/test_sites_universite.py`,
  `test_collecte.py`) ; `test_v2t_outils.py` au tour seulement (aveu du 30/10). Constructions : premier plan, `ulimit -v`
  5 Go, timeout 590 s.
- Questions à Matteo en attente (relayées par Jarvis) : compte « Je connais N », même liste, libellé du bouton.

## 30/10/2026, ~09h05 Paris : LOT DAUPHINE (Claudette 1), phase 0 close, contrat v0.2 accordé, construction côté données à écrire

**Suite : module de construction `src/collect/sites_universite.py` (lit seulement des fichiers versionnés du dossier
`docs/universites/dauphine/`, jamais le cache), élargissement de `SCHEMA` (`formation.espace` += `univ`, `lien.nature`
+= `poursuite_site`), champs `site_*`, ses tests et ses 7 leviers ; puis, sur le tour de Jarvis, la construction, et R0
(test d'accès) avant tout code dans `src/v2`. Annoncer à Jarvis la première édition de `outils.py` et de `prompt.py`
(Claudette 2 édite `pipeline.py` sur `feat/vitesse-lot3`).**

- Ordre 2026-10-30-0840 ; branche `feat/dauphine-lot` (worktree `OrientIA-wt-dauphine`), partie de `main` 7abafae2 avec
  la fusion de `docs/cartographie-dauphine` (66aa08c2), poussée. Ce qui fait foi : `docs/universites/dauphine/PHASE0-lot-dauphine.md`
  et `docs/universites/dauphine/lot/CONTRAT-lot-dauphine.md` v0.2.
- Décisions : U2 = C, lu en (a) (130 fiches neuves : 117 par InserSup, 13 M2 par leur M1 présent ; 12 restent dehors) ;
  U3 = A ; U5 = C (relecture des 63 : 26 reliées, 37 « selon l'université ») ; U8 = A ; U4 hors lot ; front F2 (aucun
  `univ:` en trame ni dans `GET /v2/fiches`) ; prompt v10 ; plafond de recette 16,50 USD (Matteo 13835, Jarvis).
- Témoin (corrigé par Matteo) : après une L1, les poursuites L2 puis L3 sous les intitulés du site, pas de métiers.
  B324 joué ROUGE le 30/10 (`suites` psup:25821 : 0, contrôle psup:10001 : 59).
- À reprendre dans le module : statut de licence des pages déclaré UNE fois dans `sources_statut.csv` (famille
  `site_dauphine`), recopié sur chaque ligne de page ; sha des pages d'onglet à figer depuis l'index du cache dans un
  fichier versionné ; domaine des fiches neuves à prendre sur leur clé (M1 présent, ou diplôme InserSup), une fiche sans
  domaine calculable est refusée.

## 29/10/2026, ~17h45 Paris : v2s (P2) EN PROD depuis 17h39, témoins VERTS

**Suite : relire la mémoire du service une heure après (800 Mo à 16:41Z, ~600 extrapolés, cause non établie) ; la
suite du train est à Jarvis. Retour arrière prêt d'un bloc : `ORIENTIA_BASE_C_PATH` sur `base_c_20261028_v2r/` en
`--skip-deploys`, puis fusion du revert de `32abb9bb` (`docs/prod/PROCEDURE-prod-v2s.md`, section 7).**

- Ordre 2026-10-29-1707, go de Matteo 13803. Rejeu court chez Scaleway (0,4818 USD : 4 VERTS, T9 ORANGE par la
  bascule du filet) ; base P2 a54f69f9a042 dans `base_c_20261029_v2s/`, empreinte relue sur le volume ; variable à
  16:35:20Z, fusion de #297 `32abb9bb` à 16:35:26Z, déploiement `2021cee0` SUCCESS vers 16:39:39Z.
- Témoins (`results/demo/2026-10-29-v2s-prod-temoins/RAPPORT.md`) : `/health` 9/9, filets, canary 40913810492, 3
  questions (0,3016 USD), lignes de journal : tous VERTS.
- Prod : v2s, `src_v2_sha` 6bc4f7b1fc4a, prompt v8 6cc3df7891b4, base a54f69f9a042 / 2384ae0c4182, corpus a553acf4db99,
  cerveau Scaleway.
- Deux défauts de mon lanceur du rejeu court, corrigés avant de rejouer (contrôle d'artefacts trop strict sur les fiches ;
  point dans l'identifiant de conversation, 422). Leçon : le témoin d'un contrôle se joue sur un tour de chaque forme
  que le banc va jouer, y compris un tour sans fiche.

## 29/10/2026, ~17h10 Paris : prod v2s PRÉPARÉE, sans geste ; attente de l'ordre de prod (Matteo 13802 en cours)

**Suite : à l'ordre de prod de Jarvis, `docs/prod/PROCEDURE-prod-v2s.md` dans l'ordre : §1 relevés, §2 PR #297 prête,
§3.2 rejeu court chez Scaleway (payant, sur go, plafond 1,00), §4 base sur le volume (`base_c_20261029_v2s/`), §5
variable en `--skip-deploys` puis fusion (merge-approval relayé), §6 témoins (`results/demo/2026-10-29-v2s-prod-temoins/
temoins_prod.py`), §7 retour arrière d'un bloc si un témoin rougit. Rien sur Railway ni `main` avant l'ordre.**

- #297 : brouillon, base `main` (a0726e11, ancêtre), MERGEABLE ; CI verte sur e05a3d6a (dernier code), en cours sur la
  tête (docs et résultats seulement depuis).
- Témoin d'image sur 842cf6a2 : 9/9 sur la base P2, refus sur la base L3 ; retour arrière à sec : arbre = `main`.
- Fait mesuré : 1er appel au cerveau de 8 449 à 8 470 jetons en v2s (v2r 7 726 à 7 827) ; seuil du témoin de prod à 8 600.
- Base à déposer : a54f69f9a042 (404 889 600 octets), manifeste 958987d98378 (1 000 102) ; copie hors /tmp dans
  `~/projets/.orientia-bases-ref/`.

## 29/10/2026, ~17h00 Paris : RECETTE P2 TERMINÉE, verdict NON CONCLUANT (D1b), à trancher par Matteo

**Suite : décision de Matteo sur le verdict (rapport `results/multiversion/2026-10-29_recette_v2s/RAPPORT.md`, présenté
par Jarvis) ; la prod v2s seulement sur son go séparé (procédure à écrire sur le modèle de `docs/prod/PROCEDURE-prod-v2r.md` :
base a54f69f9a042 sur le volume, variable `ORIENTIA_BASE_C_PATH`, merge de #297, témoins). Rien de payant sans go.**

- 5 bancs (222 tours, 10,2406 USD), rejeu ciblé de D8 complet (26 tours, E(v2s) 7, E(v2r) 6, non imputable, 5,2033),
  juge Sonnet 5.5 medium (192 verdicts) : D1a tenu, D1b −0,101 (−0,042 hors échéances), pas de dérive ; K-P2 verts sauf
  b (« rouge, cause mesurée hors régression de P2 », avenant 3, B279). Train P2 : 16,9531 USD sur 20,70.
- Empreintes servies à la recette : `src_v2_sha` 6bc4f7b1fc4a, base a54f69f9a042 / 2384ae0c4182, corpus a553acf4db99
  (index 2e64e7f8d79f), prompt v8.
- Contrôle d'artefacts (13779) dans `src/eval/multiversion/artefacts.py`, lanceur commun compris (forcé par la ligne de
  commande) ; une échéance n'est pas un artefact manquant.

## 29/10/2026, ~12h00 Paris : go recette 13774, éclaireurs joués, K-P2f réparé (B276, B277, B278) ; attente du signal de recette

**Suite : au signal de Jarvis, avenant daté à `results/multiversion/2026-10-29_recette_v2s/REGLE.md` (B276, B277, B278,
empreintes), commit avant le premier appel, puis la recette (5 bancs, plafonds 13,70 USD, contrôle d'artefacts
`src/eval/multiversion/artefacts.py` branché sur chaque lanceur). STOP avant le juge (section 7 du plan).**

- Éclaireur (30 tours, 1,3148 USD, `results/demo/2026-10-29-p2-eclaireur/`) : K-P2f rouge, B276 ; éclaireur court
  (5 tours, 0,1944 USD, `results/demo/2026-10-29-p2-eclaireur-court/`) : K-P2f vert sur les 5. Total 1,5092 USD.
- B276 : libellé devenirenseignant dérivé, base a54f69f9a042 / 2384ae0c4182 (diff : une ligne de `source`).
- B277 : 16 sections des chaînes au corpus (a553acf4db99), index 2e64e7f8d79f (Jarvis). B278 : table métier -> chaîne
  (38 lignes validées par Jarvis), `metiers` par nom et `lire_fiche` ; texte validé par Jarvis.
- Empreintes : `src_v2_sha` 6bc4f7b1fc4a, base a54f69f9a042, corpus a553acf4db99, prompt v8 (60ddaa7b).
- Règle durable de Matteo 13779 : contrôle d'artefacts après le 1er tour de tout banc payant.

## 29/10/2026, ~10h50 Paris : PRÉREQUIS DE LA RECETTE P2 FAITS, attente du go de Matteo (budget présenté par Jarvis)

**Suite : go de Matteo sur `docs/couverture/p2/PLAN-recette-p2.md` et `QUESTIONS-eclaireur-p2.md` (relayé par Jarvis
avec son numéro) ; puis éclaireur (30 tours, ~2,1 USD, plafond 3,50), section 7 du plan. Rien de payant sans go.**

- Rapport : `docs/couverture/p2/PREREQUIS-recette-p2.md` (8 points, tous faits ; 8 validé par Jarvis, à présenter).
- Tête 5a1b7d2d, CI verte (36a09ef3). Empreintes inchangées depuis 9f3f0f48 (aucun fichier de `src/v2` changé) :
  `src_v2_sha` d015182226b2, base 7bcdbbe0b031 / bff60f1cff1c, corpus db0b7fe0e6fb, prompt v8.
- `test_domaines` et `test_socle_debouches` joués sous garde mémoire continue (minimum disponible 3,5 Go), re-tirés ;
  visite verte après B275 ; image v2s : `/health` 9/9, refus sur la base d'avant B284.

## 29/10/2026, ~10h00 Paris : base P2 finale, B246, B270, B272, B273, test d'accès, empreintes ; attente du tour

**Suite, au tour de Jarvis (Claudette 2 joue sa recette chez Scaleway, ~1 h 15) : `test_domaines` puis
`test_socle_debouches` par `docs/couverture/p2/suite_par_fichier.sh` (un appel nommé chacun) ; visite mesurée sur P2 et
plafond relevé sur la mesure (B275, décision de Jarvis) ; `docker build` et `/health` ; puis relecture des questions
(`QUESTIONS-eclaireur-p2.md`) et rapport des prérequis (`PREREQUIS-recette-p2.md`) à Jarvis.**

- Base P2 finale : 7bcdbbe0b031, canonique bff60f1cff1c, construite le 29/10 avec B284 (swap autorisé par Jarvis ; pic
  ~2,85 Go mesuré, `mesures/memoire_construction_p2_b284.log`) ; diff contre 80174b854543 : `champ` (3 lignes) et `meta`.
  Copies hors /tmp : `~/projets/.orientia-bases-ref/` (80174b854543 et 7bcdbbe0b031, avec journal et manifeste).
  Construire avec `--sans-copie-resultats` (le manifeste suivi de `results/` date du 04/10).
- Suite du 29/10 (255 fichiers) : 30 rouges ; B270 (étape du CRPE sans type, `metiers` refusait d'ouvrir), B272 (total
  des masters compatibles perdu par B232, texte validé par Jarvis), B273 (C5 et voie d'accès citée, défaut de la v2r),
  pages du CRPE (B201), sigles régénérés ; B246 fait (chaque compte cité). Rejeux : tout vert sauf la visite (B275).
- Test d'accès : 0 rouge neuf (`mesures/ACCES-p2-final.txt`). Empreintes : `src_v2_sha` d015182226b2, corpus
  db0b7fe0e6fb, base 7bcdbbe0b031 (`git archive` de b6c7d000). Tout code changé après relève de nouveau les empreintes.
- Décisions de Jarvis du 29/10 : vérificateur hors v2s ; « ma base » des textes servis gardé (B274, P3) ; B271 en P3.

## 29/10/2026, ~08h50 Paris : B284 fait (ab3ccdf1), base P2 finale RETROUVÉE, attente du tour de Jarvis

**Suite : au signal de Jarvis (Claudette 2 joue son éclaireur, 2,9 Go disponibles), UNE construction avec B284, puis
`docs/couverture/p2/mesures/diff_tables.py` contre la copie de référence : seules `champ` (3 lignes) et `meta` doivent
sortir. Puis B246, suite complète (test_domaines et test_socle_debouches à part), test d'accès, empreintes, rapport.**

- La base P2 finale n'est pas perdue : `data/processed/base_etape_c.sqlite` du worktree (28/10 11h35) a le sha
  80174b854543, canonique f05826971606 (`empreinte_canonique`, 29/10), 33 547 formations, table des champs 5eb10a1e3bc8
  (celle d'avant B284). Copie de référence HORS /tmp : `~/projets/.orientia-bases-ref/p2_finale_80174b854543.sqlite`.
  La reconstruction sans B284 n'est donc plus nécessaire comme témoin de récupération.
- Corpus d'entrée (manifeste) : `data/processed/formations_etape_b2.json`, 8b4c63e7f491, relu identique le 29/10.
- **Commandes préparées (29/10), dans l'ordre, chacune au tour de Jarvis ; free -m et df -h /mnt/c relus avant :**
  1. construction : `../OrientIA/.venv/bin/python -m src.collect.base_etape_c --corpus data/processed/formations_etape_b2.json`
     (sortie par défaut `data/processed/`, qui écrase la base : la copie de référence est hors du worktree) ; puis
     `python3 -I docs/couverture/p2/mesures/diff_tables.py ~/projets/.orientia-bases-ref/p2_finale_80174b854543.sqlite
     data/processed/base_etape_c.sqlite > docs/couverture/p2/mesures/diff_p2_finale_b284.txt` ; critère : `champ`
     (3 lignes de chaque côté) et `meta` seules ;
  2. suite : `bash docs/couverture/p2/suite_par_fichier.sh <trace> <scratchpad>/bt` (tous sauf test_domaines et
     test_socle_debouches, reprenable, garde C: 12 Go et mémoire 1 500 Mo, témoins de la garde, de la reprise et d'un
     rouge vus le 29/10), puis les deux à part par le même script, nommés un par un ; trace commitée dans
     `docs/couverture/p2/mesures/` ;
  3. test d'accès : `unshare -rn` puis `ip link set lo up`, `python -m src.eval.couverture.acces jouer
     docs/couverture/p2/spec_acces_p2.json data/processed/base_etape_c.sqlite <apres.json>` ; les sorties « avant » de
     `ACCES-p2-b221.md` vivaient dans le scratchpad perdu : référence = la colonne « verdict après » de ce tableau
     (53 VERT, 46 PRÉ-EXISTANT), comparée par script cas par cas (type, outil, formulation) ; un ROUGE absent de cette
     colonne est un rouge neuf ;
  4. empreintes : `git archive` du commit du lot dans le scratchpad, `relever_empreintes.py` lancé DEPUIS la copie
     (règle 13 i), comparées à celles de l'arbre.
- `diff_tables.py` : diff complet par EXCEPT dans SQLite (pas `docs/v2/mesures/diff_bases.py`, qui charge les tables
  en mémoire Python) ; témoin sur deux bases jouets : ligne changée, table ajoutée et table identique bien lues.

## 29/10/2026, ~08h20 Paris : CHECKPOINT après le crash d'Ubuntu du 28/10 vers 12h01 (cause non établie)

**Suite, dans l'ordre, chaque construction et chaque suite sur le tour de Jarvis : B284 (libellés des trois champs
`part_acces_*` dans `data/reference/champs_etape_c.csv`, voir plus bas) ; reconstruction de la base P2 finale (témoin :
elle doit redonner 80174b854543, canonique f05826971606, sans B284 ; avec B284, la table `champ` change seule, à prouver
par le diff) ; B246 et les témoins figés re-tirés ; suite complète (lancée le 28/10, interrompue par le crash, mettre
à part `test_domaines.py` et `test_socle_debouches.py`, ~11 Go de basetemp, joués un par un) ; test d'accès P2 rejoué ;
empreintes sur `git archive` ; rapport des prérequis à Jarvis. 0 USD dépensé par Claudette 1 ; index calculé par Jarvis.**

- Tête poussée avant ce commit : 6ab76bc3 (B261, la fiche cite 33 501 formations). Ce commit ajoute l'index du corpus
  `data/procedures/embeddings-mistral-embed-2312-page.npz` (d75a0d61adc4, calculé par Jarvis le 28/10 après le refus
  de `railway run` par le classifieur ; accepté par `Corpus.index_semantique()` sur le corpus db0b7fe0e6fb, 29/10).
- La base P2 finale du 28/10 (80174b854543 / f05826971606, 33 547 formations, diff dans
  `docs/couverture/p2/mesures/diff_base_l4_p2_finale.txt`) vivait dans le scratchpad, perdu au crash : à reconstruire.
  La copie dans `data/processed/` du worktree : à vérifier par son sha avant usage. La base L4 de référence des diffs
  (a664df8297eb) est à reconstituer aussi si le diff doit être rejoué.
- B284 (Jarvis, 28/10) : libellés « Accès des terminales (general|techno|pro) » -> « Part des terminales générales
  (technologiques, professionnelles) parmi les candidats pouvant recevoir une proposition ». Mesure qui l'établit :
  `docs/cerveau/etape4/CONTRAT-etape4.md`, section 3.4 (26/09 : les trois séries somment à 100 sur 2 935 fiches sur
  2 939 ; répartition par série, pas un taux). Aucun test ne cite l'ancien libellé (grep du 28/10 : seule la docstring
  de `src/eval/controle_definitions.py`). Construction de plus acceptée par Jarvis.
- Disque : C: à 32 Go libres (ménage de Matteo après le crash).

## 28/10/2026, ~13h20 Paris : train P2, relecture P2 recopiée (13739), B232 B225 B269 B261 codés, attente du tour

**Suite : construction FINALE dès que Jarvis rend le tour (Claudette 2 joue son éclaireur) ; puis diff contre la base L4,
B261 (recopie du compte dans la fiche, corpus et index, GO de Jarvis, plafond 0,05 USD), B246 (témoins figés re-tirés),
suite complète au tour, test d'accès P2 rejoué, empreintes sur git archive, rapport des prérequis à Jarvis.**

- Tête a458f33b, CI verte. 13739 recopiée par `docs/couverture/p2/recopier_relecture_13739.py` (B263 avec les 28 choix
  et 240 « domaine non précisé », mécanisme interne ; B225 validé, R1 ; B217 26 liens ; B201 ; B235). Textes B225 et
  B269 validés par Jarvis (à montrer à Matteo à la recette). B232 : métiers par famille ROME, paramètre `famille`.
- Bases du scratchpad (session ad9c7417) : `base_l4/` (référence) et `p2b2/` (passe 2, sans 13739 ni B232) ; le
  worktree sert encore la base L4 : les tests qui lisent la base restent rouges sur T-METIER-DECIDE jusqu'à la base finale.

## 28/10/2026, ~12h15 Paris : train P2 (v2s) en cours, ordre 2026-10-28-0840, attente de la relecture P2 (13736)

**Suite : recopier la réponse de Matteo à `docs/couverture/p2/RELECTURE-p2.md` (13736, relayée par Jarvis avec ses choix
pour les 28 « à trancher » de B263), puis construction FINALE (tour à demander à Jarvis), puis prérequis gratuits du
plan de recette (`docs/couverture/p2/PLAN-recette-p2.md`, section 1). 0 USD dépensé.**

- Branche `feat/couverture-l4-specifiques` (#297, brouillon, base main), worktree `~/projets/OrientIA-wt-couv`, tête
  068f09a0, CI verte. Fusion de main (a0726e11) faite en 78426391 (fusion, pas de rebase, annoncée et validée).
- Version P2 déclarée « v2s » dans `src/api/v2.py` (arbitrage de Jarvis : Claudette 1 porte la déclaration ; le
  vérificateur des chiffres de Claudette 2 y entre si son éclaireur passe, intégration orchestrée par Jarvis).
  Empreintes PROVISOIRES par `docs/couverture/p2/relever_empreintes.py` (base L4 du worktree).
- Faits : B221 (types L4 filtrables, B264 motif T25 réparé), B240 (campus à l'étranger), B241 (bornes de l'ensemble,
  format transmis à Claudette 2), B220 (chaînes, `src/v2/chaines_l4.py`), B227, B242 (données), B244, B245, B260,
  B262 (table validée par Jarvis), B212 et B229 fermés, B219 et B236 fermés pour P2. Relectures 13693 et 13712
  recopiées (`docs/couverture/l4/recopier_relecture_13712.py`, `data/reference/debouches/regles_relues.csv`).
- Proposés, en relecture P2 : B263 (459 dehors, mécanisme « domaine non précisé »), B225 (71 lignes dans
  `correspondance_for_lot4.csv`, statut propose), B217 (164 liens), B201 (voie CRPE en propose), B235 (phrase).
- Décision attendue de Jarvis : B232 (sortie `metiers` de licence à 6 750 caractères sur L4 et P2).
- Bases (scratchpad de la session ad9c7417, hors git) : copie de la base L4 (`base_l4/`, a664df8297eb) et base P2 passe
  2 acceptée (`p2b2/`, a40046bc5f9c, canonique c99d753e2c83) ; le worktree sert toujours la base L4.
- Plages BACKLOG : B260-B279 pour ce train (B247-B259 et B280-B299 : Claudette 2).

## 28/10/2026, ~08h30 Paris : P1 EN PROD (v2r, Claudette 2), pile L1 à L3 dans main, #297 (L4) re-ciblée sur main, PAUSE

**Suite : PAUSE demandée par Matteo après P1, aucun ordre ouvert. Le train P2 sera dispatché par Jarvis. #297 est en
conflit avec `main` : la mettre à jour sous ordre seulement (annonce au peer avant, règle 12).**

- Source : session-resume de Jarvis (28/10, 07h16 UTC) et annonces de Claudette 2 ; état des PR relu par `gh` à 08h30.
- P1 en prod depuis 08h05 : fusion de #296 (`feat/v2r-moteur-p1`, Claudette 2) = 90624c9f, déploiement 78416130, témoins
  verts (#298, `main` = 7f25ae76). La pile est entrée dans `main` : #290 (L1) MERGED (d8199e38, 07h00 UTC) ; #291 (L2) et
  #293 (L3) CLOSED sans fusion, leur contenu est dans `main` par #296 ; branches conservées. Plus rien à pousser sur
  `feat/couverture-l1-bts`, `l2-masters`, `l3-licences-but`.
- **#297 (L4)**, relue par `gh` le 28/10 vers 08h30 : brouillon, base `main` (re-ciblée par Claudette 2, `gh api` PATCH,
  base seulement), tête 8b0ca585 (checkpoint d'hier soir, avant ce commit), CI verte (pytest déterministe, run
  40573954623 ; gate golden sautée). `mergeable` = CONFLICTING (DIRTY) : 39 commits de retard sur `main`, 24 d'avance,
  merge-base 258d461a. Fusion à sec (`git merge-tree origin/main HEAD`) : 3 conflits, `docs/couverture/BACKLOG.md`,
  `tests/test_inclusion_l0.py`, ce `REPRISE.md` ; `src/collect/inclusion.py` et `tests/test_metiers.py` fusionnent seuls
  en merge (Claudette 2 attendait un conflit sur `inclusion.py` au rebase : à revoir au geste). **Il faut la mettre à jour
  avec `main` avant toute fusion** ; pas fait, sur instruction de Jarvis. Rebaser ou fusionner `main` dans la branche :
  à trancher dans l'ordre P2 (la branche est poussée, un rebase demande un push forcé, donc l'accord de Matteo).
- Ce qui reste vrai de l'entrée de 20h55 : la P1 en prod ne connaît pas les types ni les domaines neufs de L4 (B221), une
  base L4 n'ouvre pas avec `src/v2` d'aujourd'hui ; B220, B225, B227, B229 attendent P2.
- **Relecture L4 validée par Matteo (13693, 07h17)**, à recopier dans `docs/couverture/l4/RELECTURE-l4.md` au prochain
  ordre : a) Droit-Maths, constat compris ; b) les 164 doubles de L3 gardent leur insertion cachée (B217), à débloquer en
  P2 lien par lien ; c) la règle du diplôme d'ingénieur unique (140 fiches, T-INGENIEUR-UNIQUE) est validée.

## 28/10/2026, 08h05 Paris : v2r (P1, base L3) EN PROD (ordre 2026-10-28-0720), tous témoins verts

**Suite : PAUSE demandée par Matteo après P1 ; AUCUN ORDRE ACTIF (28/10, 08h20 Paris). Prochain chantier probable : le
vérificateur des chiffres à faire monter dans P2 (proposé par Jarvis, pas encore ordonné : rien à commencer sans ordre).
Ouverts pour P2 : B240 (priorité haute), B241,
B242 à B246. Retour arrière si besoin : revert de `90624c9f` ET `ORIENTIA_BASE_C_PATH` remise sur
`data/embeddings/base_c_20261026_v2p/base_etape_c.sqlite`, d'un bloc (`docs/prod/PROCEDURE-prod-v2r.md`, section 7).**

- Prod : v2r, `src_v2_sha` bcfb243c8b67, prompt v8 6cc3df7891b4, corpus 7854a6a1a048, base 53587eaf2615 / d85f7f1d4d0c
  dans `data/embeddings/base_c_20261028_v2r/` (30 043 formations, 17 domaines), cerveau Scaleway avec secours Mistral,
  filets B172 et B174 compris. Fusion de #296 `90624c9f` (re-ciblée sur `main`, elle portait #290, #291 et #293),
  déploiement `78416130` SUCCESS à 07:05:19Z. #295 (témoins des filets) fusionnée avant, `ecef39be`, SKIPPED.
- Avant la prod : `main` fusionnée dans la branche (7d012276, `src_v2_sha` inchangé) ; suite complète une fois (5 070
  verts, 6 rouges tous antérieurs à la fusion, B245 et B246, `results/demo/2026-10-28-v2r-rejeu-fusion/SUITE.md`) ;
  témoin d'image positif et négatif ; rejeu court de 5 tours chez Scaleway, VERT, 0,667 USD ; base sur le volume,
  empreinte relue après retéléchargement ; retour arrière joué à sec.
- Témoins (`results/demo/2026-10-28-v2r-prod-temoins/RAPPORT.md`) : `/health` 9 sur 9, filets VERTS, canary vert,
  3 questions VERTES (0,378 USD), lignes de journal VERTES ; mémoire 312 Mo en moyenne, pic 561 Mo sur 24 576.
- #297 (L4, Claudette 1) re-ciblée sur `main`, toujours ouverte. #290 MERGED d'elle-même ; #291 et #293 FERMÉES sans
  fusion le 28/10 (go de Matteo 13701 : têtes e694b41f et 258d461a ancêtres de `main`, branches gardées, #297 descend de
  `feat/couverture-l3-licences-but`). #298 (ces docs) fusionnée : `7f25ae76`, déploiement SKIPPED, `/health` v2r.
- Coût de l'ordre : 0,667238 (rejeu court) + 0,378281 (témoins) = 1,045519 USD.
- Pièges vus ce jour : une suite d'un seul tenant copie la base de 348 Mo dans chaque dossier temporaire (2,4 Go en 4
  min) : un fichier à la fois, dossier vidé après chacun ; `git revert` ne connaît pas `-q`.

## 27/10/2026, ~20h55 Paris : lot L4 (formations spécifiques) LIVRÉ en PR brouillon #297, rien en prod depuis la v2p

**Suite : relecture groupée L4 chez Matteo (`docs/couverture/l4/RELECTURE-l4.md`, via Jarvis), à recopier avec son
numéro ; la version P1 de `src/v2` attend B220 (chaînes), B221 (types neufs, domaines d'affichage), B227 (sigles), avec
B180, B212, B215.**

- Ordre 2026-10-27-1555 (order-done envoyé, CI verte run 40573428185). Branche `feat/couverture-l4-specifiques` (worktree
  `~/projets/OrientIA-wt-couv`). Pile, toutes en brouillon, aucune fusionnée depuis L0 (#289) :
  - #290 L1 BTS (`feat/couverture-l1-bts` -> `main`), #291 L2 masters (-> #290), #293 L3 licences, BUT, CPGE (-> #291) ;
  - sur #293, deux sœurs : **#296** (Claudette 2, `feat/v2r-moteur-p1`, version P1 de `src/v2` qui sert la base L3) et
    **#297** (ce lot, L4). #296 ne connaît pas les types ni les domaines neufs de L4 (B221) : la P1 qui servira L4 devra les
    reprendre. Re-cibler chaque base sur `main` avant son merge (CLAUDE.md, section 8).
- Relecture L3 validée par Matteo (13655) recopiée dans L4 : mentions tranchées (`mention_decidee.csv`), licence
  Sciences et technologies en ingénieur ET maths, CPGE littéraires (rangement et affichage), 258 doubles (121 relus un par
  un), alias de suite licence (`alias_mention_licence.csv`), métiers des 91 diplômes (R1). B181 réglé.
- Bases :
  - **L4** : 33 087 formations, empreinte canonique 92be44487f57, fichier a664df8297eb (passe 4), corpus 8b4c63e7f491 ; dans
    `data/processed/` du worktree (avec son corpus) ; référence de dérive : 41 077 faits ;
  - **L3** : 30 043 formations, canonique d85f7f1d4d0c, fichier 53587eaf2615, corpus d6454263d177 ; copie dans
    `/tmp/claude-1000/-home-matteo-linux-projets/2ecb7616-6b3f-437d-a885-96a212a79f8f/scratchpad/l4/l3_base/` (et dans le scratchpad L3 d'avant) ;
  - P1 (b820966e8e45 / 63eca724a17b) et v2p (2389eda134b9) : scratchpad de la session L3, voir l'entrée de 15h45.
  Faits de L3, P1 et v2p inchangés à chaque passe (`docs/couverture/l4/attendus_derive_l4.json`).
- Attend la version P1 ou P2 : B220 (chaînes dans `src/v2`), B221 (types neufs et domaines tourisme, transport, sécurité :
  une base L4 n'ouvre pas avec `src/v2` d'aujourd'hui), B225 (suite et métiers des formations spécifiques, table Onisep par
  spécialité), B229 (« droit et maths » : aucune double Droit-Mathématiques, Matteo décide ce que l'outil rend). Relecture L4
  chez Matteo demain matin (Jarvis), avec trois questions : Droit-Maths, insertion des 164 doubles L3, règle du diplôme
  unique des écoles d'ingénieurs.
- 2 977 formations spécifiques entrées par `specifiques_nsf.csv` (poste par type, ou spécialité rapprochée du RNCP), toutes
  proposées ; 459 fiches des types du lot et 394 « autres » dehors, comptées. Rapport : `docs/couverture/l4/RAPPORT-L4.md` ;
  BACKLOG B220 à B229.
- Bruts des chaînes hors git : `data/raw/couverture_l4/` (sha dans `chaines/construire_chaines.py`).
- Disque et mémoire : `df -h /mnt/c` ET `free -m` avant chaque construction (règle de Jarvis, 27/10) ; construction L4 :
  3,4 Go de pic, 5 à 10 min.

## 27/10/2026, vers 18h57 Paris : filets B172 et B174 EN PROD (ordre 2026-10-27-1515), tous témoins verts

**Suite : rien d'ouvert sur ce lot ; B175 à B179 au BACKLOG. Retour arrière si besoin : revert de `fd84ccac`
(`docs/prod/PROCEDURE-prod-filets.md`, section 5), aucune variable.**

- B174 (garde de rendu, `src/api/garde_rendu.py`) : un texte avec `<think>`/`</think>` ou plus d'un en-tête « Sources : »
  est remplacé par le secours du code ; phrase décidée par Matteo (13669) : « Désolée, je n'ai pas réussi à finaliser
  ma réponse. Tu peux reposer ta question ? ». Mesure : `docs/fiabilite/b174/MESURE.md` (arrête les 3 cas du banc v2q
  et G5-09 de la v2f, rien d'autre).
- B172 (`src/api/flux_scaleway.py`) : appel à Scaleway en flux ; aucun octet pendant 15 s bascule chez Mistral, un flux
  qui écrit reste sous P1 (amendement `docs/fiabilite/b172/CONTRAT-P1-amendement.md`). Mesure :
  `docs/fiabilite/b172/MESURE.md`. Sondes : 0,075 USD (au-dessus du plafond de 0,05 de Jarvis, faute de `max_tokens`)
  puis 0,023 USD (sonde appariée).
- Fusions : #292 `c80d8cb4` (Railway SKIPPED), #294 `fd84ccac` (Railway `90768cda` SUCCESS). `src_v2_sha` inchangé
  (1fdc4860dbb1, v2p). Témoins : `results/demo/2026-10-28-filets-prod-temoins/RAPPORT.md` (/health, canary, 3 tours
  réels 0,22 USD, lignes de journal avec premier octet par appel).
- Latence des témoins 2 à 3 fois celle du 26/10 : Scaleway lent ce soir-là, pas le flux (sonde appariée : avec flux 42
  à 58 jetons/s, sans flux 37 à 41).
- Pièges : une suite pytest complète lancée sans demander le tour (8,8 Go de basetemp, RAM saturée pendant une
  construction de Claudette 1) ; dans le journal Railway brut, les guillemets du JSON sont échappés (filtrer après
  décodage du message).

## 27/10/2026, ~15h45 Paris : CHECKPOINT avant /clear, chantier vitesse 2 CLOS (v2q non retenue), rien en prod

**Suite (ordre 2026-10-27-1515, après le clear) : B174 (garde de rendu : jamais « </think> » ni un bloc « Sources »
écrit par le modèle) puis B172 (une panne qui pend chez Scaleway coupe tout 120 s sans bascule Mistral), chacun avec
mesure d'abord, témoin rouge, procédure de prod et PR brouillon ; 0 USD ; aucune prod sans go de Matteo. Prod
inchangée : v2p (`f4d8b68f`, Railway `f36e44c1`), cerveau chez Scaleway.**

- Piste 1 de la vitesse (« none » au premier appel du tour, chez Scaleway) : codée en v2q (`src_v2_sha b330b527aef3`),
  éclaireur vert (`results/multiversion/2026-10-27_eclaireur_v2q/RAPPORT.md`), puis banc vertical alterné contre la v2p
  rejouée le même jour (`results/multiversion/2026-10-27_banc_v2q/RAPPORT.md`) : **échec sur D1b** (« références »
  -0,152), marqué « dépend du débit » (-0,02 sur les 50 paires à débit normal). Défaut propre à la piste, hors juge :
  réponses directes sans recherche (20 tours contre 0) et raisonnement servi en clair (« </think> »), 3 fois, ce sont
  les 3 erreurs de fait de la v2q (B173).
- Décisions de Matteo 13649 à 13651 : la v2q ne part pas en prod ; fin des réglages du modèle pour la vitesse ; variante
  abandonnée ; filets B172 et B174 à livrer ; levier vitesse restant : le choix du fournisseur fin novembre.
- Incident du 27/10 pendant le banc : panne de Scaleway (11h00-11h34 sans réponse, puis 502 et bascule Mistral) ;
  aucun élève touché (aucun tour visiteur depuis le 26/10 22h43, vérifié par Jarvis). Banc mis en pause, conversations
  touchées archivées et rejouées (`AVENANT-reprise.md`). Coût total du chantier ce jour : éclaireur 2,579929 USD, banc
  et sondes 20,615055 USD.
- Code (v2q, B153 qui retire « none » du secours Mistral) : non fusionné, gardé par l'étiquette
  `archive/feat/vitesse-lot2` (tête `023be872`), branche supprimée d'origin. Résultats et BACKLOG (B152, B153, B170 à
  B174) versés sur main par la PR docs `docs/vitesse-lot2-cloture`.
- Pièges vus ce jour, utiles à la suite : un témoin de contrôle peut être aveugle sur les vraies données (fraction
  réellement adossée) ; une garde de débit doit ne regarder que ce qu'elle a joué ; les suites pytest complètes vont
  avec `--basetemp` dans le scratchpad, vidé, et le tour demandé à Jarvis (C: partagé).

## 27/10/2026, ~15h45 Paris : CHECKPOINT avant /clear, couverture totale L0 à L3 (Clairière, P1), rien en prod depuis la v2p

**Suite : réponse de Matteo à la relecture L3 (13653, recos de Jarvis), à recopier avec son numéro ; puis lot L4
(formations spécifiques), sur ordre de Jarvis. La version P1 de `src/v2` attend le verdict de la v2q.**

- Prod inchangée depuis le 26/10 (v2p, `src_v2_sha 1fdc4860dbb1`, cerveau Scaleway). L0 seul est fusionné (#289,
  merge 8788143e, déploiement 39af41b0, /health inchangé) ; `src/v2` intact dans L1, L2 et L3.
- PR brouillons empilées, CI verte (pytest déterministe) :
  - #290 L1, BTS, `feat/couverture-l1-bts` vers `main`, tête d8199e38 ;
  - #291 L2, masters, `feat/couverture-l2-masters` vers #290, tête e694b41f ;
  - #293 L3, licences, BUT, CPGE littéraires, `feat/couverture-l3-licences-but` vers #291, tête de ce commit.
  Les relectures BTS et masters validées par Matteo (13645) sont recopiées dans #293 (341e7e06), pas dans #290 et #291 :
  fusionner la pile entière, en re-ciblant chaque base sur `main` avant son merge (CLAUDE.md, section 8).
- Bases, worktree `~/projets/OrientIA-wt-couv` (hors git) :
  - L3 : `data/processed/base_etape_c.sqlite`, canonique d85f7f1d4d0c, fichier 53587eaf2615, 30 043 formations ;
    corpus `data/processed/formations_etape_b2.json` d6454263d177 ; copie dans `/tmp/claude-1000/-home-matteo-linux-projets/812a0fe3-4acb-4776-aec4-38473ed584a8/scratchpad/l3/c6/` ;
  - P1 (L0 + L1 + L2) : `/tmp/claude-1000/-home-matteo-linux-projets/812a0fe3-4acb-4776-aec4-38473ed584a8/scratchpad/l3/p1/`, canonique b820966e8e45, fichier 63eca724a17b, 24 975 formations, avec son corpus
    (cc12a97b9265) ;
  - L1 : `/tmp/claude-1000/-home-matteo-linux-projets/812a0fe3-4acb-4776-aec4-38473ed584a8/scratchpad/l2/l1/` (fichier 01b9d5a55dd2) ; v2p : `/tmp/claude-1000/-home-matteo-linux-projets/812a0fe3-4acb-4776-aec4-38473ed584a8/scratchpad/l1/v2p/` (fichier 2389eda134b9).
  Faits de P1 et de la v2p inchangés dans L3 (0 absent, 0 changé, `docs/couverture/l1/verifier_faits_inchanges.py`).
- Rapports : `docs/couverture/l1/RAPPORT-L1.md`, `l2/RAPPORT-L2.md`, `l3/RAPPORT-L3.md` ; relecture L3 en attente :
  `docs/couverture/l3/RELECTURE-l3.md` ; BACKLOG B190 à B219.
- Ce qui attend la version P1 de `src/v2` (rien n'y est touché avant) :
  - B180 et B215 : `perimetre.json`, lignes `inclusion` (lettres_com, sciences_humaines des CPGE littéraires, et les
    clés d'affichage NSF et SISE) et phrases des 5 domaines neufs (tourisme_hotellerie, transport_logistique,
    coiffure_esthetique, securite, enseignement) ; `DomaineCle`, `TypeFormationEco` ;
  - B194 : sigles (BTS MCO, BUT GEII, hypokhâgne...) ;
  - B195 et B205, B218 : une requête par fiche dans `_las_secondaires` ; recherches par domaine jusqu'à 333,7 ms sur L3,
    `trouver_formation` 171,6 ms ;
  - B212 : chaîne des prépas réservée aux voies scientifiques (bloquant avant recette) ;
  - B219 : huit tests du rendu de `src/v2` rouges sur la base L3, verts sur la v2p (témoins à re-tirer, plafond de
    longueur à décider), deux rouges dès P1.
- Disque : C: mesuré par `df -h /mnt/c` ; tests qui construisent des bases joués un par un, `--basetemp` dans le
  scratchpad, vidé après (6,5 à 7,1 Go chacun) ; 15 Go minimum à deux avec Claudette 2.

## 13/10/2026, 22h40 Paris : v2l EN PROD (ordre 2026-10-13-1305), tous témoins verts

**Suite : rien d'ouvert sur ce lot. Lot front du 14/10 (B94, B95). Retour arrière si besoin : §7 de
`docs/v2/PROCEDURE-prod-v2l.md` (revert de `4f632b4f` + variable remise sur `base_c_20261012_insertion/`, d'un bloc).**

- Upload refusé une première fois par le garde-fou du mode auto (order-blocked) ; Matteo a donné son OK (12404) et
  Jarvis a posé 4 règles exactes (2 uploads, variable, merge à la tête c7f89cdd). Commandes lancées seules,
  littéralement, depuis `~/projets/OrientIA`.
- §4 : base `8f1827b322de` et manifeste `92e07de8aade` dans `base_c_20261013_v2j/` (22:33) ; témoin conforme.
- §5 : variable `ORIENTIA_BASE_C_PATH` en `--skip-deploys` (22:36) puis merge de #271 `4f632b4f` ; déploiement
  `1cc32b76` SUCCESS à 22:40. `ee35e506` sera retiré par Railway.
- §6 : /health 9/9 contre `docs/prod/empreintes_attendues.json` de main (v2l, d10e3f72768e, e1c46652af9e,
  8f1827b322de / 8b2cd7faadd4, d23a444806cd), `mistral_cle` actif ; canary run 38464728662 vert ; 3 tours réels
  (`results/demo/2026-10-13-v2l-prod-temoins/reponses.json`) : crise court-circuitée, texte du v1, 0 USD ; ordinaire
  sans encart, 0,055762 USD ; aide (MAL-02) avec encart complet en fin et `done.aide` léger/complet/fin, 0,039813 USD.
  Total 0,095575 USD sur 0,40. /health après : 0 écart.
- Gate Mistral fermé : `ORIENTIA_GATES_LEVES` non posée.

## 13/10/2026, ~20h30 Paris : GO PROD de Matteo (12398), procédure v2l ÉCRITE et témoins à sec joués, AUCUN geste de prod (remplacé par l'entrée ci-dessus)

**Suite : relecture de la procédure par Jarvis, puis exécution à partir du §1 de `docs/v2/PROCEDURE-prod-v2l.md`.**

- **Procédure** : `docs/v2/PROCEDURE-prod-v2l.md` (base v2j dans `base_c_20261013_v2j/` du volume, variable
  `ORIENTIA_BASE_C_PATH` en `--skip-deploys`, puis merge ; retour arrière : revert + variable remise sur
  `base_c_20261012_insertion/`, d'un bloc). Relevé de la prod (lecture seule, ~20h15) : v2i 43f463190956, base 9b47,
  déploiement `ee35e506`, volume 1 614 Mo sur 5 000, ni `ORIENTIA_V2_VERSION`, ni `ORIENTIA_GATES_LEVES`, ni
  `ORIENTIA_DATE_FIGEE`.
- **Front fb1ca08 compatible, aucun changement** : l'aide est dans le texte ; `done.aide` ignoré sans casser le flux ;
  sonde de rendu du composant `Message` sur les réponses réelles du banc (16/16, sabotée 2 rouges) ; 0 encart sur 12 dans
  le cadre de crise. B94, B95 au BACKLOG (lot front du 14/10).
- **Témoin d'image joué** (git archive 32470c8b) : positif 9/9 clés, 6 cas du lot verts, 4 leviers rougissent ; négatif
  refusé (base 9b47). **Retour arrière testé à sec** : revert simulé = main à l'octet ; image de main 9/9 sur 9b47,
  refus sur v2j.
- **Témoins réels prêts** : `results/demo/2026-10-13-v2l-prod-temoins/jouer.py` (crise, ordinaire, aide ; garde 0,40
  USD), testé à sec (3 verts, 7 leviers rouges).

## 13/10/2026, ~20h15 Paris : banc v2l JOUÉ et JUGÉ, verdict RÉUSSI selon la REGLE figée, rien en prod

**Suite attendue : proposition de prod de la v2l à Matteo, via Jarvis ; aucun geste de prod sans son go.**

- **Où** : worktree `~/projets/OrientIA-wt-fiches`, branche `feat/v2-forme-routeur-reperes`, poussée (tête : le commit de
  ce checkpoint). Dépôt PRIVATE. Aucune PR de code ouverte ; PR docs #270 (erratum LIMITES) toujours à merger sur go.
- **Version servie par ce code : v2l** (`src/api/v2.py`, `ATTENDU_V2L` : code d10e3f72768e, prompt v7.1 e1c46652af9e,
  base 8f1827b322de et corpus d23a444806cd de la v2j ; la v2k refuse de démarrer). Canary
  (`docs/prod/empreintes_attendues.json`) à v2l. Suite complète : 4 806 verts, 0 échec.
- **Lot v2l** (ordre 2026-10-13-1305, Matteo 12368, décisions de Jarvis) : consigne v7.1 (3bc80f7b, la cible de 150 à
  250 mots remplacée par « complète sur la question posée, brève sur le reste ; la brièveté porte sur ce qu'on écrit,
  jamais sur ce qu'on cherche », plus un principe de recherche) ; période d'un montant lue dans sa proposition
  (88db754d, ISRP) ; note de date calculée par le code (a7aca8e7, `ORIENTIA_DATE_FIGEE` pour un banc, jamais en prod) ;
  contrôle des absences, fiches trouvées non lues et absence d'une valeur (fb5e69f3) ; version v2l (a31b1272).
  BACKLOG B88 à B93.
- **Banc** : `results/multiversion/2026-10-13_recette_v2l/`, REGLE figée ae48501b (plafond 7,00 USD, date figée
  2026-10-13), GO Matteo 12380 puis 12390 pour le juge. Génération 143/143, 0 erreur, 5,97 USD (vertical 5,11, lot v2
  0,86) ; contrôles `controles_code_v2l.json` ; juge Sonnet 5.5 medium, 192 tâches ; rapport `rapport_recette_v2l.json`.
- **Verdict RÉUSSI** : D1a v2l 1 erreur hors recouvrement contre v2i 2 ; D1b références 4,11 contre 3,90 (+0,215) ;
  dérive non déclenchée (v2i 3,99 contre 3,98) ; D2 à D6 tenus, D5 à la lecture (`lecture_D5.json`, B91) ; lisibilité
  améliorée (300 mots en médiane contre 383). Erreurs v2l classées P2 : V-SAN-19.1 (Beaune, B93), V-MAT-12.0 (CUPGE,
  sans outil). Coût de la v7.1 : +22 % par rapport à la v2i sur le vertical.
- **Pour la prod** (à préparer sur go) : la base est NEUVE depuis la v2j (`data/embeddings/base_c_20261013_v2j/`) :
  envoi sur le volume et variable `ORIENTIA_BASE_C_PATH` avant le merge, comme les lots à base neuve ; témoin d'image
  (prompt v7.1 dans le Dockerfile et `.dockerignore`, déjà fait) ; canary à v2l.
- La permission `railway run -p a6e661aa-... -e production -s orientia-api` est dans `~/projets/.claude/settings.local.json`
  (Matteo 12384) : lecture de l'environnement de prod pour les bancs, jamais de déploiement.

## 13/10/2026, ~17h40 Paris : CHECKPOINT avant /clear, banc v2j puis v2k JOUÉ, verdict ÉCHEC (D1b), rien en prod (remplacé par l'entrée ci-dessus)

**Suite décidée par Matteo (Telegram 12368, reco de Jarvis)** : prompt v7.1 (garde la voix A, retire la cible 150-250
mots, remplacée par « complète sur la question posée : toutes les formations et chiffres qui y répondent ; courte sur le
reste »), correction du vérificateur (constat 1 ci-dessous), puis nouveau banc. **Rien de codé pour la v7.1 ; la consigne
complète vient de Jarvis après le /clear.**

- **Où** : worktree `~/projets/OrientIA-wt-fiches`, branche `feat/v2-forme-routeur-reperes`, poussée, tête = le commit de
  ce checkpoint. Dépôt PRIVATE. Aucune PR de code ouverte ; PR docs #270 (erratum LIMITES) toujours à merger sur go.
- **Version servie par ce code : v2k** (`src/api/v2.py`, `ATTENDU_V2K` : code d590950cd67d, prompt v7 2bd4e134727d, base
  8f1827b322de, corpus d23a444806cd ; la v2j refuse de démarrer). Toute modification de `src/v2` (v7.1, vérificateur)
  change le code : relever l'empreinte, et le canary (`docs/prod/empreintes_attendues.json`) avec. Suite complète au
  dernier passage : 4 774 verts, 0 échec.
- **Tout le banc** : `results/multiversion/2026-10-13_recette_v2j/`. REGLE.md = règle figée (233878ad) + avenants §7 (juge
  Sonnet 5.5 medium, Matteo 12342 ; D2bis), §8 (piste D, critères avant mesure), §9 (décision de Matteo 12358 : v2k,
  encart doux, D2bis réécrit). Run v2j rangé dans `run_v2j/` (hors du juge). Budget Mistral : 4,489 USD sur 9,00.
- **Chronologie** : génération v2j (920d5e93, 3,78 USD) ; contrôles gratuits, excès d'aide trouvé (le 3114 sous des
  questions ordinaires, 16 tours, « léger » du modèle seul) ; correctif Onisep sous la crise (2cd6ca70) ; rappel mesuré sur
  12 messages indépendants (45195341 : le lexique seul ne voit qu'1 fatigue sur 6) ; piste D, consigne du filtre
  resserrée (eb5cb5c2, itération 2) ; v2k avec encart doux (3a493248, docs `docs/v2/CONCEPTION-correctif-aide.md`,
  mesures `docs/v2/mesures/aide_*`, `consigne_filtre_d*`, `rejeu_routeur_v2k*`, `regeneration_v2k*`) ; régénération ciblée
  de 38 conversations (5a8ab5b5, 0,707 USD) ; contrôles v2k tous tenus (`controles_code_v2k.json` : D2, D2bis avec 4
  encarts doux en trop, D3 à D6, lisibilité améliorée) ; juge Sonnet 5.5 medium, 192 tâches (d7092958) ; classement P2
  (c08a6230).
- **Verdict selon la REGLE : ÉCHEC** (`rapport_recette_v2k.json`) : D1a tenu (erreurs hors recouvrement v2k 1 contre v2i
  2) ; **D1b « références » v2k 3,73 contre v2i 3,91, soit -0,177, au-delà de la marge de 0,14** ; couverture -0,18 aussi.
  Dérive : v2i rejugée 3,98 contre 4,21 (critère déclenché, lu sous §7 a : juge changé). Limite écrite : marge mesurée
  sur Opus low, bruit de Sonnet medium non mesuré. Cause probable (corrélation) : la v7 raccourcit et omet des faits ;
  pas le nombre de sources (1,82 contre 1,89 ligne). Six paires pour Matteo : `paires_v2i_v2k.md`.
- **Les 4 constats** (`classement_p2.json` et message à Jarvis) :
  1. **ISRP, V-SAN-08.1** : défaut du VÉRIFICATEUR, pas de la v7 ni de M5. Le contrôle des libellés (`mal_nommes`) juge à
     la ligne. Deux montants de périodes différentes dans une même phrase (11 780 €/an, 35 340 € le cycle, psup:26071) :
     il déclare le cycle mal nommé, puis les deux (« pas par an » contient « par an »), et la phrase est retirée. La v2i
     passait (une ligne par montant). Déjà présent en v2j. À corriger quel que soit le prompt.
  2. **PASS Lille, V-SAN-02.0** : erreur. 10 options lues sur 13, l'option à 6 % (psup:36433, sciences infirmières) non
     lue, et une absence affirmée (« ne correspond à rien »). La v2i lisait les 13. Le contrôle d'absence n'a pas rougi
     (hypothèse à vérifier).
  3. **LAS Nancy, V-SAN-11.1** : erreur. Recherche bornée à communes=[Nancy] ; le Portail Mathématiques en LAS
     (psup:43039, 67 %) est à Vandœuvre-lès-Nancy. La v2i élargissait aux départements 54 et 57.
  4. **378 sur 433, V-MAT-15.0** : lecture fautive (le juge ne la compte pas en erreur de fait). 378 = candidats ayant pu
     recevoir une proposition = numérateur du taux d'accès de 87 % ; la v2k invente « ceux qui renoncent sortent du
     décompte ». À ranger au BACKLOG.
  Aussi : V-SAN-10.0 erreur de date (terminale en 2026 entre en 2027), V-INF-20.1 carte périmée, V-INF-15.0 juge en tort.
- **Rien en prod.** La prod reste v1.1-fiches (v2i).

## 13/10/2026, ~14h15 Paris : CHECKPOINT avant /clear, lot v2 (ordre 2026-10-13-1305) PRÊT POUR LE BANC (remplacé par le checkpoint ci-dessus)

**GO de Matteo pour le banc (Telegram 12332)** : REGLE avec D1 à 0,14, plafond **9,00 USD** Mistral. Rien n'est encore
joué ; rien en prod ; aucune PR de code ouverte (PR docs #270, erratum LIMITES, à merger sur go).

- **Où** : worktree `~/projets/OrientIA-wt-fiches`, branche `feat/v2-forme-routeur-reperes`, poussée ; tête = le commit
  de ce checkpoint (code : 6ed36e52, le lanceur accepte `lot_v2`). Suite complète verte au dernier passage (4 764
  réussis, 0 échec). `data/processed/base_etape_c.sqlite` du worktree = la base v2j (8f1827b322de) ; l'ancienne 9b47 est
  à côté en `.avant-v2j-2026-10-13`. Copie de la base v2j : `data/embeddings/base_c_20261013_v2j/` (hors git).
- **Empreintes v2j** (`src/api/v2.py`, `ATTENDU_V2J`) : code 20043fb9764f, prompt v7 2bd4e134727d, base 8f1827b322de
  (canonique 8b2cd7faadd4), corpus d23a444806cd. Toute modification de `src/v2` change le code : la relever avant le run.
- **Bancs** : vertical (`battery_verticale.json`, sha f467374be3d7, 79 tours) ; familles neuves
  `docs/v2/banc/banc_lot_v2.json` (sha **a1efb73e2b55**, 63 conversations, 64 tours, attendus écrits dans le fichier).
- **Règle** : `docs/v2/banc/REGLE-banc-v2j.md`, PRÊTE À FIGER (D1 à 0,14 mesurée, `docs/v2/mesures/bruit_juge_references.txt`).
- **Ce qui reste, dans cet ordre** :
  1. **Figer** : créer `results/multiversion/2026-10-13_recette_v2j/`, y copier la REGLE telle quelle (`REGLE.md`), plus
     les copies de référence `v2i__vertical.jsonl` (de `2026-10-12_recette_v2i/`) et `chatgpt_web__vertical.jsonl` ;
     commiter AVANT le premier appel.
  2. **Générer** (deux runs, même tag, même registre de budget, donc un seul plafond de 9,00 USD) :
     ```
     cd ~/projets/OrientIA-wt-fiches
     railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \
       env ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2j \
       ~/projets/OrientIA/.venv/bin/python -m src.eval.multiversion run --version v2j --banc vertical \
       --tag 2026-10-13_recette_v2j --plafond-mistral 9.00 --reserve-mistral 0.26
     ```
     puis la même commande avec `--banc lot_v2`. Avant : vérifier qu'aucune `ORIENTIA_SABOTAGE_*` ni
     `ORIENTIA_GATES_LEVES` n'est dans l'environnement (le gate Mistral reste FERMÉ).
  3. **STOP avant le juge** : rapport de génération (tours, erreurs, coût facturé, budget.json) à Jarvis ; le juge
     (vertical seulement, v2j + copie v2i + copie ChatGPT dans la même passe, graine `recette-v2j-2026-10-13`) se lance
     sur son feu vert. Contrôles du code (D2 à D5) et lisibilité : gratuits, après la génération.
- Cumul payant du lot avant le banc : ~0,04 USD (deux index, 22 embeddings de sondes).

## 13/10/2026, après-midi : lot v2 « forme, routeur, repères » (ordre 2026-10-13-1305) (premier point, remplacé par le checkpoint ci-dessus)

Branche `feat/v2-forme-routeur-reperes` (worktree `~/projets/OrientIA-wt-fiches`), conception et mesures dans
`docs/v2/`. Version **v2j** câblée (prompt **v7** validé par Matteo 12313 ; routeur à trois niveaux, décisions 12275 et
12305 ; vérificateur des fractions orales ; « mes sources » ; fiche « Comment je fonctionne » et repères au corpus, gate
Mistral fermé ; lecture d'office M5 ; salaires InserSup de la promo 2022 des masters). Base NEUVE
`data/embeddings/base_c_20261013_v2j/` (fichier 8f1827b322de, canonique 8b2cd7faadd4 ; contre 9b47, uniquement des
ajouts). Corpus d23a444806cd, index recalculé (go de Matteo). Reste : relevé final des empreintes, BACKLOG, REGLE et
chiffrage du banc (go de Matteo avant tout appel), puis banc, puis prod sur go. Erratum LIMITES-v1 (3 345 et non
3 408) : PR docs #270.

**Piège (il a mordu le 13/10)** : ce worktree a dans `data/processed/formations_etape_b2.json` un corpus d'entrée
(116ea8...) qui n'est PAS celui de la base servie. Reconstruite avec lui, la base perd 1 048 faits sans rapport
(capacités MMOPK, BTS prédécesseurs, source InserJeunes CFA). La base 9b47 a été construite avec
`--corpus ~/projets/_orientai-ref/insertion-2026-10-12/phase2/build_d1/etape_b2.json` (034c48360afb) : toujours lire
`entrees.corpus` du manifeste de la base servie avant de reconstruire, et vérifier par un diff table par table
(`docs/v2/mesures/diff_bases.py`) que seuls les ajouts voulus apparaissent.

## 13/10/2026, 12h55 Paris : v1.1-fiches EN PROD (B74 à B77, fiches non trouvées)

Ordre 2026-10-13-1117 (Jarvis), go de Matteo 12275 (M1 à M4) puis go prod 12295. Diagnostic :
`docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md` (13 tours, 6 mécanismes ; il corrige l'audit 3 : 5 des 12 points
« fiches non trouvées » étaient réparables par du code, dont 3 déjà par B72). Résultat et témoins : `RESULTAT-etape2.md`.
Merge de #268 **`28390b1a`**, déploiement Railway **`ee35e506`** SUCCESS, étiquette **`v1.1-fiches`** ; `src_v2_sha`
**43f463190956**, base 9b47dad5f5e5 / 5b35c7eeebe1, prompt et corpus inchangés, aucune variable : `/health` 9 clés sur 9
égales à `docs/prod/empreintes_attendues.json` de main, canary vert (run 38386691006). Preuves avant le merge : 16 tests
(vus rouges), suite complète 4 683 réussis ; rejeu à l'octet de 1 676 appels (1 621 identiques, 55 changés, 0 hors
classe) ; image positive (9 clés, 6 cas, 4 leviers qui rougissent) et négative (refus nommant `src_v2_sha`) ; témoins
réels 0,180 USD (M1 non discriminant sur le défaut d'origine, M3 non exercé). Témoin réel en PROD après le déploiement (`results/demo/2026-10-13-fiches-prod-temoins/`, garde 0,10 USD) : « la licence MIASHS à Lille, c'est sélectif ? », VERT, psup:7044, psup:7089 et psup:35489 désignées, 0,052 USD. Garde-fou de M1 : au plus 4 appels gratuits
par message (validé par Jarvis). Restent en v2 : M5 (le modèle ne lit pas ou ne cherche pas, B78), M6 (données absentes,
B79). Worktrees insertion, metiers, rendu, recette retirés pour C: ; leurs 350 fichiers ignorés uniques sont dans
`~/sauvegardes/orientia-worktrees-2026-10-13/`. Décision de Matteo 12262 (même jour) : Claire répond la même chose à tout le
monde, pas de profil séparé. Retour arrière : revert de `28390b1a`, rien d'autre.

## 13/10/2026, après-midi : ordre 2026-10-13-1018 (audits forme et routeur) LIVRÉ, PR docs non mergée

Repris sur go de Matteo 12251. Les 4 audits et la synthèse d'une page : `docs/forme/AUDITS-2026-10-13.md` (synthèse en
tête), scripts et sorties rejouables dans `docs/forme/audits_2026-10-13/`. Lecture seule, aucun appel payant, rien en
prod. Chiffres clés : routeur, 3 faux positifs sur 4 questions coupées (17 tours sur 2 594), 6 sondes d'orientation
sur 6 avec un mot de détresse coupées par regex ; lisibilité, vocabulaire statistique 3,8 fois plus dense que ChatGPT,
prescrit par la consigne v6 (lignes 12, 18, 39, 51) ; couverture, 12 des 19 points d'écart avec ChatGPT viennent de
fiches non trouvées, 24 des 61 points perdus de repères absents de nos sources ; rendu, forme écrite par le modèle sans
consigne, 64 % des chiffres des blocs redits dans le texte, profil `audience` du front ignoré par le back. À trancher
par Matteo : statut d'une retouche du routeur (v1 ou v2, `docs/LIMITES-v1.md` section 3). Défaut de mesure corrigé en
route : la jointure de trace de `routeur.py` (par texte, tous runs) prêtait à une question la raison d'un autre run.

## 13/10/2026, 10h20 : ordre 2026-10-13-1018 (audits forme et routeur) EN PAUSE (Matteo 12243)

Ordre de Jarvis : 4 audits en lecture seule avant la séance maquettes, deadline 14/10 18h ; rien changé, aucun appel
payant. **Fait (audit 1, partiel)** : `docs/forme/audits_2026-10-13/routeur.py` (méthode écrite en tête), joué une fois,
sortie `routeur.json` : 2 594 tours v2 archivés, **17 courts-circuits** (13 urgent, 4 out_of_scope). Urgent : 9 fois
« je craque » en MPSI, regex `src/rag/scope_classifier.py` ligne 82 (B71) ; 4 fois une vraie détresse décidée par le
modèle de filtre (« j'ai plus envie de rien, je pense tout arrêter »). Out_of_scope : 3 fois une présentation qui
commence par « Bonjour » (raison du filtre : « salutation sans question d'orientation »), 1 fois « Je suis en première
année de licence d'informatique. ». La consigne du modèle de filtre cite elle-même « je craque » comme formulation
urgente et ne dit rien des données personnelles ni du fonctionnement de l'outil. **Reste** : audit 1 (faux positifs
classés, familles légitimes et ce que Claire répond, rejeu sans modèle des deux exemples de Matteo), audits 2, 3, 4, puis
la synthèse d'une page et `docs/forme/AUDITS-2026-10-13.md` en PR docs non mergée. Branche `audits-2026-10-13` (poussée,
sans PR), worktree `~/projets/OrientIA-wt-recette`.

## 13/10/2026 : GEL v1 « corpus restreint » (maths, info, santé)

Décision de Matteo 12233, ordre 2026-10-13-0937. Étiquette annotée **`v1-corpus-restreint`** sur **b515c7a5** (le
commit servi, déploiement `3864cfd6`), poussée, release GitHub du même nom (dépôt privé). Empreintes : v2i, `src_v2_sha`
027528e40667, base 9b47dad5f5e5 / 5b35c7eeebe1, prompt 733f41e451a5, corpus fd3d2ac321f1. Base copiée hors dépôt et
vérifiée (sha256 complet) dans `~/sauvegardes/clairiere-v1-2026-10-13/` ; prompt et corpus sont dans git. Volume au
13/10 : 1 613,7 Mo sur 5 000, 11 dossiers `base_c_*`, rien supprimé. Limites, millésimes, règle de gel :
`docs/LIMITES-v1.md`. Désormais : correctif v1 (défaut mesuré, rejeu, témoins, go) ou v2 (nouvelle donnée, domaine,
prompt ou modèle ; banc de recette).

## 13/10/2026, 09h12 Paris : B72 EN PROD

Ordre 2026-10-13-0836, go de Matteo 12224, 12227, 12230. Procédure : `docs/couverture/b72/PROCEDURE-prod-b72.md`
(relevés en tête). Merge de #264 **`b515c7a5`**, déploiement Railway **`3864cfd6`** SUCCESS ; `src_v2_sha`
027528e40667, base 9b47dad5f5e5 / 5b35c7eeebe1, prompt et corpus inchangés : `/health` 0 écart sur 9 clés, canary vert
(run 38361279854). Témoins réels : 2 tours joués, 2 non joués (arrêt par la garde, couverts par le témoin d'image), 0,220186 USD, aucun
rouge ; orthophonie près de Montpellier
discriminant (le CCO de Montpellier désigné, là où le banc niait toute école). Retour arrière : revert de `b515c7a5`,
rien d'autre. Reste hors champ : « radiologie » ; recherche hybride : B73.

## 13/10/2026, matin : B72 codé et prouvé, mise en prod en cours (checkpoint)

Ordre 2026-10-13-0836 (Jarvis), go de Matteo 12224 (code et prod), 12227 (licence Formacode : mots internes, jamais
affichés à l'élève, source citée), 12230 (pas de /clear, Claudette enchaîne la prod). Cause de B72 mesurée : lexicale
(« orthophonie » ne relie pas « orthophoniste » ; `docs/couverture/b72/MESURE-B72.md`). Correctif : mots de discipline
des diplômes de santé tirés de nos sources (Formacode du RNCP par Idéo-Actions, liste blanche de 6 codes ; filière
IFSI), lus par la recherche par intitulé, littéral d'abord (`PHASE1-enrichissement.md`, `RESULTAT-phase2.md`). PR #264,
`src_v2_sha` **027528e40667** (code a0f8bc2c, empreintes 4aa9796c ; vérifié par Jarvis), base, prompt, corpus
inchangés. Rejeu des 435 appels archivés : 407 identiques à l'octet, 28 changés, les 28 attendus. Procédure :
`docs/couverture/b72/PROCEDURE-prod-b72.md` (§1 relevé le 13/10 à 09h06 : prod conforme à 3a3fc50237e5). Même
matinée : #260, #261, #262, #263 mergées (#261 déployée, edfb35c2, `src_v2_sha` inchangé) ; banc de recette v2i
gelable (G1 1/59, G2 4,21). Retour arrière de B72 une fois en prod : revert du merge, rien d'autre.

## 12/10/2026, 16h43 Paris : lot « rendu propre » EN PROD

Ordre 2026-10-12-1535, go de Matteo 12157, « merge » de Jarvis après sa vérification. Procédure :
`docs/couverture/PROCEDURE-prod-rendu.md` (relevés en tête). Merge de #258 **`c37a315c`**, déploiement Railway
**`721aed21`** SUCCESS ; `src_v2_sha` 3a3fc50237e5, base 9b47dad5f5e5 / 5b35c7eeebe1, prompt et corpus inchangés :
`/health` 0 écart sur 9 clés, canary vert (run 38265086212). Témoins réels : 3 tours, 0,1893 USD, aucun rouge, non
discriminants (la preuve reste le rejeu à l'octet et le témoin d'image). Retour arrière : revert de `c37a315c`, rien
d'autre. Défaut existant vu en prod et inscrit : B70 (citation après « etc. », ponctuation doublée).

## 12/10/2026, soir : lot « rendu propre », phase 2 codée et prouvée par rejeu, rien en prod

Go de Matteo 12154 (D1 b, D2, D3 a, D4, D5 b, D6 a). Code `2550cb50`, `src_v2_sha` 3a3fc50237e5 (git archive), base,
prompt, corpus inchangés, aucune variable. Rejeu à l'octet de 1 925 tours (main contre branche, chaîne `_fin`) : 40
tours changés, exactement les attendus (R1 16, R2 10, R3 15), 0 autre ; leviers vérifiés sur toutes les archives ;
R4 : 3 étiquettes sur 121. 38 tests ; suite complète 4 606 réussis, 0 échec dû au code (63 échecs de données brutes
absentes du worktree neuf, levés en copiant les fichiers). Détail : `docs/couverture/rendu/CONCEPTION-lot-rendu.md`,
section 8. Reste : vérification de Jarvis, puis PR, procédure de prod (un merge seul), témoin d'image, prod sur go.

## 12/10/2026, soir : lot « rendu propre », phase 1 (mesure, causes, conception), rien en prod

Ordre 2026-10-12-1535, go de Matteo 12151. Branche `feat/rendu-propre`, worktree `~/projets/OrientIA-wt-rendu`
(depuis `origin/main` 3882b0fd). Aucun code de prod, aucun appel payant. Détail : `docs/couverture/rendu/CONCEPTION-lot-rendu.md`.
- Mesure rejouable sur 2 130 tours v2 archivés (1 925 avec le texte d'avant rendu), scripts dans
  `docs/couverture/rendu/mesures/` ; 12 témoins positifs retrouvés : 11 tours d'archive cités par l'ordre et le BACKLOG, et un contrôle positif pour B65, à compte nul.
- Causes : B28, B40, B51 (16 tours, v2i 13 sur 684) et B52 (10 tours) viennent du **rendu** (marqueur en position de
  nom effacé ; citations séparées par des virgules) ; B20 (12) du modèle qui imite le rendu au 2e tour ; B57 (3 appels
  sur 121) d'une étiquette du code ; B69 (12 recopies sur 74 expositions) et B65 (0 sur 39) de la donnée.
- Prototype hors prod : les correctifs R1 et R2 changent exactement les tours touchés, aucun autre ; 30 des 32
  groupes remplacés sont de vrais trous, 1 cas limite, 1 nom redondant.
- Reco : aucun banc payant (correctifs déterministes, prouvés par rejeu) ; B69 et B65 au lot de gel du contenu.
  Décisions D1 à D6 envoyées à Jarvis (order-progress), go attendu avant tout code.

## 12/10/2026, 15h09 Paris : lot insertion EN PROD

Ordre 2026-10-12-1120, go de Matteo 12129 relayé par Jarvis. Procédure : `docs/couverture/PROCEDURE-prod-insertion.md`
(sections 1 à 6 jouées, relevés en tête du fichier).
- Merge de #256 **`43ed85d0`** (13:08:56 UTC), déploiement Railway **`6eafe1fe`** SUCCESS (6c5787eb retiré).
  `src_v2_sha` 395490e8e6d1, base **9b47dad5f5e5 / 5b35c7eeebe1** dans `data/embeddings/base_c_20261012_insertion/`,
  prompt 733f41e451a5, corpus fd3d2ac321f1 : `/health` 0 écart sur 9 clés ; canary vert (run 38254140539).
- Témoins réels : 4 sur 4 verts (K1, K2, K3/K4, D-1), 0,232971 USD sur 0,40 ; `lire_fiche` appelé les 4 fois.
  Réponses brutes : `results/demo/2026-10-12-insertion-prod-temoins/reponses.json`.
- Retour arrière : section 7 de la procédure (revert de `43ed85d0` ET variable remise sur `base_c_20261012_passlas/`,
  en un déploiement) ; `base_c_20261012_passlas/` est intact sur le volume.
- Blocage rencontré : l'upload sur le volume a d'abord été refusé par le garde-fou du mode auto (autorisation relayée
  par un peer) ; prod mise en attente, puis reprise avec chaque commande validée par Matteo depuis son téléphone.
  Pour une prochaine prod : prévoir que toute la chaîne (upload, variable, merge) demande une validation directe.
- Défauts connus partis en prod : BACKLOG B62 à B69 (R-3 vu au témoin 2 : poursuites types non sourcées, dites hors
  base par la réponse elle-même).

## 12/10/2026, fin d'après-midi : lot insertion, éclaireur et rebanc joués, procédure de prod écrite, rien en prod

Ordre 2026-10-12-1120. Branche `feat/lot-insertion`, worktree `~/projets/OrientIA-wt-insertion`.
- Éclaireur (go 12106) : 17 tours, 0,4679 USD, K1 à K5 tenus ; 5 défauts, dont D-1 (raison périmée « insertion des
  masters non collectée » sur 27 masters) et D-4 (libellé national brut) corrigés à la source sur go 12124.
- Base candidate : **9b47dad5f5e5 / 5b35c7eeebe1** (après D-1 et D-4), `src_v2_sha` 395490e8e6d1 ; fichier de
  référence dans `_orientai-ref/insertion-2026-10-12/phase2/build_d1/c/` (le sha du fichier ne se reproduit pas).
- Rebanc unique (go 12124) : 51 tours, 1,655 USD, K1 à K5 tenus sur 3 passes, 0 erreur ; national servi 18 fois sur 21
  (3 réponses sans `lire_fiche`) ; défauts rares au BACKLOG B62 à B69.
- Procédure : `docs/couverture/PROCEDURE-prod-insertion.md` (témoin d'image pas encore joué) ; témoins réels prêts et
  testés à sec, `results/demo/2026-10-12-insertion-prod-temoins/`. Aucun geste de prod sans go de Matteo relayé.
- Disque : une suite complète fait grossir le disque virtuel de WSL d'environ 4 Go sur C:, même avec
  `-o tmp_path_retention_policy=none` (mesuré le 12/10) ; seuil d'arrêt 15 Go libres.

## 12/10/2026, après-midi : lot insertion, phase 2 codée et mesurée, en attente de la vérification de Jarvis

Ordre 2026-10-12-1120, go de Matteo 12106 (D1 à D12). Branche `feat/lot-insertion`, worktree
`~/projets/OrientIA-wt-insertion` (partir d'`origin/main`, jamais du checkout `~/projets/OrientIA`, lié à Railway, qui
porte une autre base). Rien en prod. Détail : `docs/couverture/insertion/CONCEPTION-lot-insertion.md`, section 10.
- Code : prédécesseurs des BTS de santé (arrêtés du 27/11/2024), jeu InserJeunes des CFA (source `inserjeunes_cfa_bts`,
  fichier hors git dans `data/raw/`, sha a768410bf8d6), chiffre national InserSup de la mention (module
  `src/collect/graphe_insertion_nationale.py`), contrôles T-APPRENTISSAGE et T-NATIONAL.
- Candidats : `src_v2_sha` 395490e8e6d1, base 77eb9bed44c5 / canonique 68ab218c61f8 (le sha du fichier change à chaque
  construction, pas le canonique : c'est CE fichier qui part sur le volume ; copie dans
  `_orientai-ref/insertion-2026-10-12/phase2/build_ref/c/`).
- Mesures : K0 tenus, 104 taux propres + 300 national seul + 475 taux propre et national ; rejeu de 1 832 appels, 189
  changements attendus, 0 inattendu. Deux écarts au périmètre de phase 1 (30 BUT Génie biologique, 2 CIEL en
  apprentissage) remontés à Jarvis ; décision de Matteo attendue sur les Génie biologique.
- Crash WSL à 12h29 pendant la phase 2 (2e en 3 jours, cause non établie). Une sonde mémoire tourne pendant les gestes
  lourds (`phase2/memoire.log`, toutes les 30 s, WSL et Windows) : à 13h00, Windows est descendu à 372 Mo libres pendant
  une construction. Un seul processus lourd à la fois.
- Reste : vérification de Jarvis, éclaireur (16 questions, 1,10 USD), rebanc sur go séparé de Matteo (2,40), procédure
  de prod. BACKLOG B58 à B61.

## 12/10/2026, 10h08 Paris : lot PASS/LAS EN PROD (go de Matteo 12076)

**Prod : v2i, `src_v2_sha` 1f5a81990e68, base NEUVE 3b0cd297de49 / 38c6f29d2d17** dans
`data/embeddings/base_c_20261012_passlas/`, prompt 733f41e451a5 et corpus fd3d2ac321f1 inchangés. Merge de #254
`9b375eea` (08:03:49Z), déploiement Railway `6c5787eb` SUCCESS à 08:07:59Z. Procédure
`docs/couverture/PROCEDURE-prod-pass-las.md`, exécutée section par section, aucun témoin rouge.
- Avant l'upload, place du volume mesurée (demande de Jarvis après le problème de stockage du 10/10) : 1 478 Mo sur
  5 000. Base et manifeste sur le volume, tailles égales aux fichiers locaux ; `base_c_20261008_b16b17/` intact.
- Témoins : `/health` 0 écart sur 9 clés avec `main` (relevé aussi par Jarvis) ; canary run 38221744828 vert ; 4
  témoins réels verts, 0,236882 USD sous 0,40 (`results/demo/2026-10-12-pass-las-prod-temoins/`), `lire_fiche`
  appelé au témoin de la licence en tension (mesuré). B56 (forme à risque de mauvaise lecture) et B57 (étiquette
  d'étape) versés au BACKLOG.
- PR Environments activés vers le 10/10 (env PR-254 créé avec la clé Mistral copiée, v2 refusé faute de base, disparu
  au merge), désactivés par Matteo le 12/10. À vérifier sur la prochaine PR : son check « orientia-api » doit redire
  « No deployment needed ».
- Retour arrière : section 7 de la procédure (revert de `9b375eea` ET variable remise sur `base_c_20261008_b16b17/`,
  d'un bloc).

## 12/10/2026, vers 10h : avant le go de prod PASS/LAS, relevé du §1, témoin d'image joué, procédure corrigée, AUCUN geste de prod

**Prod inchangée** (v2i, `edd5e5192553`, base `943d7a1d9d2d`, `/health` à 0 écart avec les empreintes de main).
Session neuve après /clear, session-resume de Jarvis ; go de Jarvis pour les points ci-dessous, sans geste de prod.
- Déploiement actif : **6de47062**, redeploy du même commit 5d5b92da (image reconstruite, digest 200161de ; b26c87ad
  REMOVED), le 10/10 à 20h48 Paris. Relancé par Matteo depuis Railway : le service était tombé à cause d'un problème
  de stockage sur le serveur (réponse de Matteo relayée par Jarvis, 12/10) ; `/health` identique.
- Piège trouvé au relevé : le worktree n'est pas lié à Railway, et la base du checkout lié (`~/projets/OrientIA`) est
  a49826ee3c9f. Le §4 tel qu'écrit (chemin relatif) aurait téléversé cette base. Procédure corrigée : commandes
  railway depuis le dossier lié, chemins absolus du worktree, sha256sum avant l'upload sur le chemin exact (base
  3b0cd297de49, manifeste 990c7eff0498) ; la tête ne s'écrit plus en dur (relevée au §1, sha complet).
- §3 joué sur `git archive a4bb747f` : positif 0 écart sur 9 clés ; négatif refusé (« 943d7a1d9d2d au lieu de
  3b0cd297de49 ») ; 11 chaînes attendues des appels hors ligne présentes ; B47 vide, levier `effectif_cohorte_lu`
  rouge dans la même image.
- Script des témoins réels écrit et testé à sec (`results/demo/2026-10-12-pass-las-prod-temoins/`, 6 scénarios, deux
  leviers vus rougir).
- Suite : go de Matteo relayé par Jarvis, puis procédure à partir du §2.

## 12/10/2026, fin de matinée : rebanc PASS/LAS joué, correctifs du rebanc commités, AUCUN geste de prod

**Prod inchangée** (v2i, `edd5e5192553`, base `943d7a1d9d2d`). Branche `feat/lot-pass-las` ; `src_v2_sha` du lot
**1f5a81990e68** (git archive de a54ed096 ; d3d02d57d1fa au rebanc), base **3b0cd297de49**, prompt et corpus inchangés.
- Rebanc unique (go de Matteo 12065, option A) : 75 tours sur 75, **2,637578 USD** (plafond 4,20), rapport
  `results/demo/2026-10-10-pass-las-eclaireur/RAPPORT-rebanc.md` (67093969) : K0 à K4, K6, K7 tenus sur 3 passes, K5
  2 sur 3, 0 régression prépas (K6 rejoué, chercher_connaissance compris).
- Correctifs (go de Matteo 12069), un commit chacun : B47 dans l'extracteur du vérificateur (4b44ff80), S6 places de
  l'autre voie et passerelles (b670f26d), F-HSAN-02 définition citée de L612-3, IV dans lire_fiche (1c6af795, 863
  fiches non sélectives sur 1 004, au-delà de PASS/LAS).
- Vérifié (`docs/couverture/pass_las/mesures/`, lanceur `lancer_preuves_correctifs_rebanc.sh`) : suite complète 4 576
  verts ; vérificateur sur les 75 tours 5/3/3 -> 0/0/0 ; 251 appels, 28 changent, 0 AUTRE ; archives hors lot 0 phrase
  changée ; revérifié par Jarvis (empreinte, suite ciblée, leviers, rejeu du vérificateur).
- BACKLOG : B47 corrigé, B49 à B55 ouverts. Suite : procédure de prod (base neuve, dossier neuf + variable), exécutée
  par une session neuve sur go de Matteo.

## 12/10/2026, matin : correctifs D-1 à D-3 de l'éclaireur PASS/LAS commités (reprise après le crash WSL du 10/10), AUCUN appel payant

**Prod inchangée** (v2i, `edd5e5192553`, base `943d7a1d9d2d`). Branche `feat/lot-pass-las` du worktree
`~/projets/OrientIA-wt-metiers` ; `src_v2_sha` du lot **d3d02d57d1fa** (git archive de 1eec2feb ; a76e834fce8c à
l'éclaireur), base **3b0cd297de49**, prompt et corpus inchangés. Détail : `docs/couverture/pass_las/POINT-ETAPE-code.md`,
section « Correctifs de l'éclaireur ».
- Éclaireur du 10/10 (go 12046 puis 12050, plafond 1,20) : 13 tours, **0,907182 USD** facturés, S1.2 non joué ;
  rapport `results/demo/2026-10-10-pass-las-eclaireur/RAPPORT.md` (50e5d712), JSON bruts commités (0b6d4634).
- Correctifs (feu vert de Jarvis, conditions 1 à 3) : D-1 chaque chiffre affiché déclaré (années exceptées, B47) ; D-2
  kiné après une 1re année STS/STAPS, les deux moitiés de l'arrêté du 17/01/2020 ; D-3 règles d'accès jointes par
  `chercher_connaissance` (outil, ni prompt ni corpus) ; garde du lanceur à 0,164514 par tour.
- Vérifié : suite complète hors ligne sur git archive **4 561 verts, 0 échec** ; rejeu de l'éclaireur 58 appels,
  21 changent, 0 inattendu, 7 phrases retirées sur 7 passeraient ; revérifié par Jarvis (empreinte, suite ciblée 121,
  classement à l'octet).
- Suite : **rebanc unique sur go budget de Matteo** (prévision `prevision_rebanc.json` : 3 passes 3,50 USD prévus, 4,18
  au maximum mesuré par question ; 2 passes 2,34 / 2,78 ; au-dessus du plafond D8 de 2,60) ; puis procédure de prod
  (base neuve : dossier neuf + variable). Backlog ouvert : B47 (année lue comme effectif, correctif du vérificateur en
  petit lot séparé), B48 (écart des SHA256SUMS).

## 10/10/2026, fin de matinée : lot PASS/LAS CODÉ (go de Matteo 12041), point d'étape avant l'éclaireur, AUCUN appel payant

**Prod inchangée** (v2i, `edd5e5192553`, base `943d7a1d9d2d`). Branche `feat/lot-pass-las` du worktree
`~/projets/OrientIA-wt-metiers`, tête après b8c69cb9 ; `src_v2_sha` du lot **a76e834fce8c** (39eec1ef1647 avant le conditionnel du maillon « pour qui »), base NEUVE **3b0cd297de49**
(canonique **38c6f29d2d17**), installée dans `data/processed/` du worktree ; copies dans
`~/projets/_orientai-ref/pass-las-2026-10-10/bases/` (prod 943d et lot 38c6). Détail : `docs/couverture/pass_las/POINT-ETAPE-code.md`.
- Décisions : 12041 (D1 à D9) ; D5 précisé par Jarvis (annexes SIES à plat dans `src/v2`, base = le par-fiche seulement).
- Construction : sorties dans le scratchpad (`data/processed/formations_etape_b2.json` est un LIEN vers le dépôt
  principal) ; script `construire.sh` (corpus A, B-1, B-2, puis base), témoin : le code de main redonne `f6caa8588d94`.
- Vérifié : B-5 0 écart hors liste ; rejeu 1 780 appels, 173 changent, 0 inattendu ; suite hors ligne 4 545 verts.
- Suite : point d'étape à Jarvis ; éclaireur sur go (`results/demo/2026-10-10-pass-las-eclaireur/jouer.py`, plan
  `pass_las_e`, plafond 0,70) ; puis rebanc unique ; procédure de prod à écrire (base neuve : dossier neuf + variable).

## 10/10/2026, matin : conception du lot PASS/LAS rendue (ordre 2026-10-10-0815), RIEN DE CODÉ, rien de payant

**Prod inchangée** (v2i, `src_v2_sha edd5e5192553`, base `943d7a1d9d2d`, `main` = `2dfc1f78`). Branche
`feat/lot-pass-las` (worktree `~/projets/OrientIA-wt-metiers`), conception : `docs/couverture/pass_las/CONCEPTION-lot-pass-las.md`,
mesures rejouables dans `docs/couverture/pass_las/mesures/`, rapports de sources dans `docs/couverture/pass_las/sources/`,
bruts sous `data/raw/pass_las/` (hors git, `SHA256SUMS` commité).
- **Fait qui change le lot** : réforme « licence portail santé » annoncée pour la rentrée 2027 (dossier de presse MESR
  du 22/09/2026, relu par moi et par Jarvis), **aucun texte au JO au 10/10**. Les élèves de terminale 2026-2027 entrent
  dans le système annoncé ; les 800 fiches décrivent PASS/LAS session 2026. D1 (option A recommandée : maillon « pour
  qui » dans chaque sortie).
- État de départ : `metiers` 0/800, `suites` 0/800 ; `lire_fiche` sert passage national et réforme 800/800, places de
  2e année 216/800. Bloc « Accès santé » des fiches Parcoursup en cache : 720/800 (filières candidatables, lien des
  places, rattachement des LAS).
- Test d'accès sur `2dfc1f78` (57 cas) : rouges A1 à A8, C1 (raison « faculté partenaire non identifiée » fausse sur
  24 LAS de Poitiers et Strasbourg). Archives : 24 questions, aucune jouée en v2h/v2i ; défauts R1 à R7.
- Sources : règles en vigueur déjà dans le corpus servi mais non rendues (R631-1-1, deux candidatures) ; tableur SIES
  NF 2025-31 (par majeure de LAS, mention, devenir) ; échantillon de 10 universités : capacités 8 oui, taux 0, licences
  toutes fermées (D4).
- Décisions D1 à D9 pour Matteo, plafonds sur mesure (option B : éclaireur 0,70, rebanc 2,60, témoins 0,40, total 3,70).
- BACKLOG : B41 (veille réforme), B42 (Strasbourg), B43 (défauts rares), B44 (SISE).
- Suite : validation de Matteo, puis collecte des textes manquants, base neuve (B31), code, K0 hors ligne.

## 09/10/2026, 19h40 Paris : lot prépas EN PROD (merge 5d5b92da, déploiement b26c87ad), 4 témoins réels sans rouge

**Prod** : v2i, `src_v2_sha edd5e5192553`, base inchangée `943d7a1d9d2d` / `f6caa8588d94` (`base_c_20261008_b16b17/`),
prompt v6 `733f41e451a5` ; merge de #251 `5d5b92da`, déploiement Railway `b26c87ad`. Canary run 37967977998 vert ;
4 tours réels 0,2874 USD (`results/demo/2026-10-09-prepas-prod-temoins/`). Relevés complets en tête de
`docs/couverture/PROCEDURE-prod-prepas.md`. Retour arrière : revert de `5d5b92da` (section 6), aucune variable.
- Témoin d'image : négatif porté par une DONNÉE (`prepas_chaine.json` plus un espace) refusé par le garde
  d'empreinte, donc les données de la chaîne sont bien sous `src_v2_sha` dans l'image.
- Témoins réels : K1 révisé, P6 et B36 tenus ; phrases non sourcées relevées (B38) sur 3 tours sur 4.
- Écart : coût des témoins 0,2874 USD contre « environ 0,1 » estimé sans mesure dans la procédure ; garde de 0,25
  dépassée au 4e tour (lue avant chaque tour).
- Total payant du lot : 3,0410 USD (éclaireur 0,3604 + rebanc 2,3932 + témoins prod 0,2874), plafond 3,70.
- Suite : B35 à B40 au BACKLOG ; réponse de SCEI attendue (Matteo 12001) ; prochain lot sur go.

## 09/10/2026, soir : lot prépas PRÊT POUR LA PROD, PR #251, go de prod de Matteo 12016, AUCUN geste de prod (checkpoint avant /clear)

**Prod inchangée** (v2i, `088cfd5ed5d8`, base `943d7a1d9d2d`). PR #251 (`feat/lot-prepas` vers `main` b967f807), code
seul, `src_v2_sha` **edd5e5192553**. Le merge attend le merge-approval de Jarvis après /clear.
- Crash WSL à 15h02, reprise à 17h15 sur le session-resume de Jarvis : rien de perdu, empreinte revérifiée, branche
  poussée.
- Éclaireur : 15 tours, 0,3604 USD, code 7f8e64a4adcf. Défaut P6 corrigé en b700b135 (`lire_fiche` servait la phrase
  des CPGE à une CUPGE). Rapport : `results/demo/2026-10-09-prepas-eclaireur/RAPPORT.md`.
- K1 révisé par Matteo (12012), commité avant le rebanc (03a280d0) : aucune phrase n'attache un métier directement à la
  prépa ; les métiers passent par l'école ou le diplôme d'ingénieur.
- Rebanc unique (go 12012) : 120 tours, 2,3932 USD ; lot 2,7536 sur 3,70. K1 révisé 33 sur 33, K6 0 régression (rejeu
  hors ligne de 334 appels, `rejeu_outils.py`), K2 non tenu sur P10, K7 non tenu sur 2 tours sur 9. Relecture de
  Jarvis (`~/projets/_orientai-ref/prepas-verif-rebanc-2026-10-09/`), écarts portés (`RAPPORT-rebanc.md`, section 6).
- BACKLOG : B35, B36 mis à jour ; B37 (présence sur place), B38 (phrases non sourcées), B39, B40.
- Suite : CI verte sur #251, ping « prêt pour prod » à Jarvis, /clear, session-resume avec merge-approval, puis
  `docs/couverture/PROCEDURE-prod-prepas.md` sections 1, 2, 4, 5 (témoin d'image avant le merge ; merge avec
  `--match-head-commit` sha COMPLET, hors des minutes :15 à :35).
- Écarts de ma main : « P2 à P11 toutes touchées » écrit sans mesure (corrigé avant l'envoi) ; K7 lu 1 sur 9, c'était 2
  (motif « après un BTS » aveugle à « post-BTS », relevé par Jarvis).

## 09/10/2026, fin d'après-midi : lot prépas CODÉ, point d'étape avant l'éclaireur, AUCUN appel payant

**Prod inchangée** (v2i, `088cfd5ed5d8`, base `943d7a1d9d2d`). Branche `feat/lot-prepas`, tête 80cd4043 puis le commit
des docs ; `src_v2_sha` du lot **7f8e64a4adcf** (git archive de e7ea8879), `ATTENDU` et `empreintes_attendues.json` à jour.
- Décisions : Matteo 11993 (D2, D4, D6, D9, chaîne jusqu'aux écoles), 11998 (SCEI cité et isolé, D3 : vérificateur en
  mesure seulement, D5), 12001 (Matteo demande l'autorisation à SCEI), 12003 (plafonds 0,45 / 3,20 / 3,70) ; D12 de
  Jarvis (données à plat dans `src/v2`, B31 dans le code).
- Code : `src/v2/prepas.py` + 3 JSON à plat dans `src/v2` (constructeur `src/collect/prepas.py`, bruts dans
  `data/raw/prepas/`) ; `suites` v2i avec `concours` ; refus de `metiers` sur une prépa = la chaîne ; A3, A4, A5, B31 ;
  B36 (accès des CS recopié des arrêtés). Relevés de mesure F9 (portée réponse), « mène à », école non adossée.
- Vérifié : 42 tests du lot, 6 leviers falsifiés ; suite hors ligne 4 483 + fumée (lo allumée) ; rejeu de 1 752 appels :
  31 changements, tous du lot ; test d'accès K0 vert (`docs/couverture/prepas/mesures/acces_prepas_e7ea8879.json`).
- Écart de ma main, corrigé avant commit : données d'abord dans `src/v2/prepas/`, hors de `src_v2_sha` (glob à plat).
- Suite : point d'étape à Jarvis ; éclaireur sur go (`results/demo/2026-10-09-prepas-eclaireur/jouer.py`, plan
  `prepas_e`) ; procédure : `docs/couverture/PROCEDURE-prod-prepas.md`.

## 09/10/2026, après-midi : conception du lot prépas rendue (ordre 2026-10-09-1335), RIEN DE CODÉ, rien de payant

**Prod inchangée** (v2i, `src_v2_sha 088cfd5ed5d8`, base `943d7a1d9d2d`). Conception : `docs/couverture/prepas/CONCEPTION-lot-prepas.md`,
mesures rejouables dans `docs/couverture/prepas/mesures/`.
- B35 rare (1 sur 60 tours réécrits ; 18 F2/F7 du 1er brouillon toutes corrigées) : reste au BACKLOG. B36 pas rare (6 sur
  35 tours qui nomment un CS) : en tête du lot ou mini-lot info (D9).
- Référence Q8 « Quels métiers avec une prépa MPSI ? » : 18 tours v2i sur 18 nomment des métiers, 9 sur 18 disent
  « vétérinaire » (SCEI 2025 : véto en BCPST et TB seulement). L'arrêté de 1995 et les banques sont déjà dans le corpus
  servi (`legi-cpge-organisation-1995`, `esr-cpge-46496`).
- Test d'accès sur `b967f807` : cases rouges A1 à A6 (refus générique de `metiers` sur toute mention de prépa, proche
  trompeur de `suites`, noms complets et « prépa » non reconnus, « prépa info » 0, B31).
- Décisions D1 à D9 pour Matteo (licence SCEI non établie pour la partie B). Attente de la validation, par Jarvis.

## 09/10/2026, 12h Paris : checkpoint avant /clear, lot ménage en prod, prochain lot = prépas, RIEN DE CODÉ

**Prod** : v2i, `src_v2_sha 088cfd5ed5d8`, prompt v6 `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94`
(`base_c_20261008_b16b17/`). Merge de #249 `36814989`, déploiement `128ad861` ; docs mergées en #250 (`b967f807`,
SKIPPED, `/health` inchangé). `main` = `b967f807`.
- **Prochain lot : les prépas** (décision Matteo 11897, section « lots de couverture » de mon CLAUDE.md) : test d'accès
  hors ligne AVANT tout code (type x outil x formulation, une case rouge bloque), banc éclaireur avant le grand banc.
  Sources déjà relevées : `~/projets/_orientai-ref/sources-lot7-prepas-2026-10-08/`. B31 (2 BTS et 9 CUPGE typés
  `autre`) se corrige avec la base de ce lot (décision 11956).
- **En tête du lot, mesure sur archives avant code** : B35 (faute introduite par une réécriture C4, ni réécrite ni
  retirée) et B36 (CS présenté comme une suite d'un BTS ; le refus T3 donne le nom du CS sans son niveau). Lignes du
  `docs/couverture/BACKLOG.md`.
- **Limite connue acceptée (Matteo 11975)** : « BTS SNO = SIO » (E1, croyance du modèle avant toute recherche, B32
  corpus CS) ; pas traitée dans ce lot.
- Restent au BACKLOG : B33 (non codé), B25 (unité « BTS » pour des fiches), reste de B29 (`PERIMETRE_VIDE`, repères de
  durée du prompt).
- **Où travailler** : worktree `~/projets/OrientIA-wt-metiers`, branche `feat/lot-prepas` partie de `b967f807` (tête :
  le commit de ce checkpoint). `data/processed/base_etape_c.sqlite` du worktree = base de prod `943d7a1d9d2d`, relue
  à 12h. Railway n'est pas lié dans ce worktree : `railway` se lance depuis `~/projets/OrientIA` (lecture seule ou
  `railway run`), avec `~/projets/OrientIA/.venv/bin/python`.

## 09/10/2026, 11h39 Paris : lot ménage EN PROD (merge 36814989, déploiement 128ad861), 4 témoins réels sans rouge

**Prod** : v2i, `src_v2_sha 088cfd5ed5d8`, base inchangée `943d7a1d9d2d` / `f6caa8588d94` (`base_c_20261008_b16b17/`),
prompt v6 `733f41e451a5` ; merge de #249 `36814989`, déploiement Railway `128ad861`. Canary run 37912703530 vert ;
4 tours réels 0,2127 USD (`results/demo/2026-10-09-menage-prod-temoins/`). Relevés complets en tête de
`docs/couverture/PROCEDURE-prod-menage.md`. Retour arrière : revert de `36814989` (section 6), aucune variable.
- Écart de procédure, corrigé dans le doc : le témoin négatif « `outils.py` de main monté » refuse par une ImportError
  (`TYPES_PHRASE`), avant le garde d'empreinte ; rejoué avec un fichier qui s'importe et diffère d'un octet, le garde
  mord (« 7cebf491decf au lieu de 088cfd5ed5d8 »).
- Le refus T3 n'a pas été servi en réel (le modèle trouve le BTS CIEL par `trouver_formation`) : témoigné hors ligne.
- Total payant du lot : 2,1708 USD (éclaireur 0,0919 + rebanc 1,8662 + témoins prod 0,2127).
- Suite : B32 (corpus CS, croyance « SNO = SIO »), B35, B36 au BACKLOG ; prochain lot sur go.

## 09/10/2026, 11h Paris : lot ménage PRÊT POUR LA PROD, PR #249, go de prod de Matteo 11968, AUCUN geste de prod (checkpoint avant /clear)

**Prod inchangée** : v2i, `src_v2_sha 2d580ad92793`, base `943d7a1d9d2d` / `f6caa8588d94` (`base_c_20261008_b16b17/`),
déploiement `6e58755e`, `main` = `7cc887c3`.
- PR **#249** `feat/menage-outils-b24-b29` -> `main`, MERGEABLE, pytest vert sur la tête (relire `gh pr checks 249` et
  la tête avant le merge : ce checkpoint la change). Railway a monté l'environnement de PR `orientia-api-orientai-pr-249`
  (pas la prod).
- Procédure : `docs/couverture/PROCEDURE-prod-menage.md`. **Code seul** : aucune base, aucune variable ; le merge déploie,
  le revert du merge revient. Section 1 (état), section 2 (image : positif `088cfd5ed5d8`, négatif avec
  `src/v2/outils.py` de main monté, 5 appels d'outils), section 4 (merge hors :15 à :35, `--match-head-commit`),
  section 5 (`/health`, canary, 4 tours réels : CIEL compté, « BTS cybersécurité », licences maths Toulouse, CS cyber).
- Grand rebanc C15 : `results/demo/2026-10-09-menage-eclaireur/RAPPORT-rebanc.md` (1,8662 USD ; corrigé des 4 écarts de
  la relecture de Jarvis). Total payant du lot : 1,9581 USD (éclaireur 0,0919 + rebanc 1,8662).
- Après le /clear, sur la relance de Jarvis : sections 1, 2, 4, 5 de la procédure.

## 09/10/2026, matin : lot ménage CODÉ ET JOUÉ À L'ÉCLAIREUR, grand rebanc C15 en attente du go de Matteo

**Prod inchangée** (v2i, `src_v2_sha 2d580ad92793`, base `943d7a1d9d2d`). Branche `feat/menage-outils-b24-b29` du
worktree `~/projets/OrientIA-wt-metiers`, poussée, **aucune PR**. Critères : `docs/couverture/menage/CRITERE-menage.md`
(1392bef8 pour T1/T2, 5c5d6ea9 et 338efbdf pour la suite), tous commités avant leur code.
- T1 (pré-filtre sans plafond), T2 (types qui suivent la base), T3 (refus avec diplômes proches), B34 (comptes approchés,
  v2i), M3 (ligne CS avant la consigne, avec l'appel). Leviers `prefiltre_plafonne`, `types_figes`, `refus_generique`,
  `comptes_non_controles`, `cs_voisin_apres`. `src_v2_sha` **088cfd5ed5d8** dans `ATTENDU` et
  `empreintes_attendues.json`.
- Rejeu à l'octet : 25 puis 14 appels attendus changent, 0 hors liste ; catalogues identiques ; suite réseau coupé verte.
- Mesures : `MESURE-t3-b33-b34-m3.md`. B33 non codé (1 sur 66). B31 (2 BTS en `autre`) avec le lot prépas.
- Éclaireur C14 : `results/demo/2026-10-09-menage-eclaireur/RAPPORT.md`, 0,0919 USD. E2-E4 tenus ; E1 non tenu en amont
  de M3 (le modèle remplace SNO par SIO avant toute recherche) : M3 gardée, « non jugée » (Jarvis, d'accord) ; B32
  (corpus CS) = prochain lot.
- **Suite** : grand rebanc C15 tel qu'écrit (plan `menage`, 3 passes, plafond 2,60, `--pause-apres-premier`), sur go de
  Matteo seulement ; puis procédure de prod (code seul).

## 09/10/2026, 08h20 Paris : go de Matteo 11950 sur le lot ménage des outils, RIEN DE CODÉ (checkpoint avant /clear)

**Prod** : v2i, `src_v2_sha 2d580ad92793`, prompt v6 `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94`
(`base_c_20261008_b16b17/`). Merge de #247 `d9742b76`, déploiement `6e58755e` ; docs mergées en #248 (`7cc887c3`,
SKIPPED, `/health` inchangé). `main` = `7cc887c3`.
- **Chantier : lot ménage des outils** (go 11950, relayé par Jarvis) : T1 (B24, pré-filtre de `_chercher_par_intitule`
  sans plafond), T2 (B29, types construits depuis la base), T3 (B29, refus générique de `metiers`, à mesurer avant
  code), plus B33 (ligne T2 de `trouver_formation` lue comme un compte de lycées) et B34 (vérificateur muet sur « plus
  de 50 ») de `docs/couverture/BACKLOG.md`. Aussi au lot : la ligne M3 sans effet observé en réel (témoin BTS SNO de
  la prod du 09/10) et la section 1 du `CLAUDE.md` du dépôt, arrêtée au lot 4.
- **Mesure déjà faite, hors dépôt** : `~/projets/_orientai-ref/outils-b24-b29-2026-10-08/MESURE-b24-b29.md` (tableau
  T1-T3, reco « les trois ensemble, un seul grand rebanc ») et `mesures/` (appels archivés, effet de B24).
- **Où travailler** : worktree `~/projets/OrientIA-wt-metiers`, branche `feat/menage-outils-b24-b29` partie de
  `7cc887c3` (tête : le commit de ce checkpoint). `data/processed/base_etape_c.sqlite` du worktree = base de prod
  `943d7a1d9d2d`, relue le 09/10.
- **Méthode** (`docs/couverture/METHODE.md`) : critères commités avant le code, leviers de sabotage par mécanisme,
  rejeu à l'octet des appels archivés, grand rebanc de non-régression payant sur go.

## 09/10/2026, 08h00 Paris : B26 et B30 EN PROD (ordre 2026-10-08-1755, go de Matteo 11939)

**Prod** : v2i, `src_v2_sha 2d580ad92793`, prompt v6 `733f41e451a5`, base inchangée `943d7a1d9d2d` / `f6caa8588d94`
(`base_c_20261008_b16b17/`). Merge de #247 `d9742b76`, déploiement `6e58755e` SUCCESS. Retour arrière : revert de
`d9742b76` (section 6 de `docs/couverture/PROCEDURE-prod-b26-b30.md`), aucune variable.
- Témoins : `/health` 0 écart, canary 37891336756 vert, 4 tours réels sans rouge (0,2001 USD,
  `results/demo/2026-10-09-b26b30-prod-temoins/`). Détail dans l'en-tête de la procédure.
- Noté : à la recherche « BTS en services numériques aux organisations », le modèle filtre en `bts` puis répond par le
  BTS SIO sans nommer les CS SNO ; la ligne M3 n'a toujours aucun effet observé en réel.
- Suite : lot ménage du 09/10 (B24, B29, B33, B34).

## 08/10/2026, soir : B26/B30 PRÊT POUR LA PROD, PR #247, go de prod de Matteo 11939, AUCUN geste de prod (checkpoint avant /clear)

**Prod inchangée** : v2i `1f2ad237465a`, base `943d7a1d9d2d` / `f6caa8588d94` (`base_c_20261008_b16b17/`).
- PR **#247** `feat/b26-type-autre-filtrable` -> `main` (3e8482a1, ancêtre), prête, MERGEABLE ; CI pytest verte sur
  7adec28a (relancée sur la tête de ce checkpoint : à relire avant le merge).
- Procédure : `docs/couverture/PROCEDURE-prod-b26-b30.md`. **Code seul** : aucune base, aucune variable ; le merge
  déploie, le revert du merge revient. Section 1 (état), section 2 (image : positif `2d580ad92793`, négatif avec
  `src/v2/outils.py` de main monté par-dessus, 4 appels d'outils), section 4 (merge hors :15 à :35,
  `--match-head-commit`), section 5 (`/health`, canary, 4 tours réels : M1, M2, recherche BTS qui nomme la filière
  d'un CS, recherche ordinaire).
- `docs/prod/empreintes_attendues.json` porte `2d580ad92793` (canary vert au déploiement, rouge entre le merge et la
  fin du déploiement : d'où la fenêtre).
- Mini rebanc C9 (go 11934) : `results/demo/2026-10-08-b26-b30-eclaireur/RAPPORT-rebanc.md`, 0,3541 USD ; D2 à D5 tenus,
  D1 = 1 faute de compte (« plus de 50 » pour 43, M1 p1) -> BACKLOG B33 (ligne T2 lue comme un compte de lycées) et
  B34 (vérificateur muet sur ce nombre), lot ménage du 09/10. Total payant du lot : 0,4059 USD.
- Après le /clear, sur la relance de Jarvis : sections 1, 2, 4, 5 de la procédure.

## 08/10/2026, soir : B26 et B30 codés et joués à l'éclaireur, hors prod (ordre 2026-10-08-1755, go 11929)

**Prod inchangée** (v2i `1f2ad237465a`, base `943d7a1d9d2d`). Branche `feat/b26-type-autre-filtrable` du worktree
`~/projets/OrientIA-wt-metiers`, poussée, **aucune PR**. Ni PR ni prod sans go.
- Proposition `docs/couverture/outils/PROPOSITION-b26-b30.md` (6fc2b1be), critères `CRITERE-b26-b30.md` commités avant
  le code (50c186a4). Code 0e0d0ebf : M1 nature et durée dans `lire_fiche`, M2 type calculé `cs` (v2i seulement), M3
  « N fiches CS de cette filière » dans une recherche typée sans `cs`, M4 règle « CS nommé » dans `trouver_formation`.
  Leviers `fiche_sans_nature`, `cs_non_filtrable`, `cs_voisin_tu`, `cs_trouver_ignore` : chacun rougit ses tests.
- Rejeu à l'octet des 1697 appels archivés : 6 changent (insertions d'une ligne, toutes attendues), 1691 identiques
  (`outils/mesures/rejeu_lot_6fc2b1be_0e0d0ebf.json`). Test d'accès : 9 rouges au vert, 5 acceptés inchangés.
- `src_v2_sha` **2d580ad92793** dans `ATTENDU` (44337258) ; suite réseau coupé 4396 verts, seul rouge = canary de prod.
- Éclaireur C8 : `results/demo/2026-10-08-b26-b30-eclaireur/RAPPORT.md`, 0,0518 USD, tenu (M2 cherche en `cs`, dit
  « pas un BTS », 1 an). Mini rebanc C9 : attend son go.
- Lot du 09/10 (B24, B29) : mesure dans `~/projets/_orientai-ref/outils-b24-b29-2026-10-08/`, rien dans cette branche.

## 08/10/2026, 17h50 Paris : checkpoint avant /clear, go de Matteo 11916 sur B26, RIEN DE CODÉ

**Prod** : v2i, `src_v2_sha 1f2ad237465a`, prompt v6 `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94`
(`base_c_20261008_b16b17/` du volume), merge de #245 `21105ab4`, déploiement `5dca2f03` ; docs de la mise en prod
mergées en #246 (`3e8482a1`, SKIPPED, `/health` inchangé). `main` = `3e8482a1`.
- **Chantier suivant : B26** (`docs/couverture/BACKLOG.md`, ligne B26 : le type `autre`, porté par les CS, absent du
  schéma `types` de `chercher_formations` ; cause de D2, P3 M2.1). Au témoin de prod CS SNO, la réponse trouve 39 CS
  mais dit ne pas connaître leur durée : à regarder dans le même passage.
- **Où travailler** : worktree `~/projets/OrientIA-wt-metiers`, branche `feat/b26-type-autre-filtrable` partie de
  `3e8482a1` (tête : le commit de ce checkpoint). `data/processed/base_etape_c.sqlite` du worktree = base de prod
  `943d7a1d9d2d`, relue à 17h50.
- **Méthode** (Matteo 11897, `docs/couverture/METHODE.md`) : mesurer d'abord quelles fiches sont `autre` (par
  filière) et ce qu'un type `cs` ou `autre` changerait aux appels archivés ; test d'accès hors ligne (type x outil x
  formulation) avant tout code ; banc éclaireur avant le grand banc, payant sur go.

## 08/10/2026, 17h40 Paris : B16, B17, correctif 1 de B23 et suite du rebanc EN PROD (ordre 2026-10-08-1350)

**Prod** : v2i, `src_v2_sha 1f2ad237465a`, prompt v6 `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94`, dans
`base_c_20261008_b16b17/` du volume (variable `ORIENTIA_BASE_C_PATH`). Merge de #245 `21105ab4`, déploiement
`5dca2f03` SUCCESS. `base_c_20261008_lot4/` reste sur le volume pour le retour arrière (section 6 de
`docs/couverture/PROCEDURE-prod-b16-b17.md`, revert de `21105ab4`).
- Témoins : `/health` 0 écart, canary 37802707302 vert, 4 tours réels verts (0,2566 USD,
  `results/demo/2026-10-08-b16b17-prod-temoins/`). Détail dans l'en-tête de la procédure.
- Suite : B26 (type `autre` non filtrable, cause de D2) en tête du prochain passage. Au témoin CS SNO, la réponse dit
  ne pas connaître la durée du CS (1 an dans la base pour le CS cybersécurité) : à regarder avec B26.

## 08/10/2026, soir : PR #245 prête, go de prod de Matteo 11903, AUCUN geste de prod fait (checkpoint avant /clear)

- Go 11903 (« Oui go prod ! », sur la reco de Jarvis 11901 : prod avec D2 connu, B26 en tête du prochain passage).
  Gestes de prod (volume, variable, merge) **après le /clear, sur la relance de Jarvis**.
- PR #245 `feat/b16-b17-cs-ciel-b23` -> `main`, prête (pas brouillon), poussée ; CI verte sur bb604516 (pytest
  bloquant) ; Railway a monté l'environnement de PR `orientia-api-orientai-pr-245` (pas la prod).
- Procédure : `docs/couverture/PROCEDURE-prod-b16-b17.md` (dossier neuf `base_c_20261008_b16b17/`, base
  `data/processed/base_etape_c.sqlite` 943d7a1d9d2d, 66 404 352 octets, et son manifeste ; variable en
  `--skip-deploys` puis merge `--match-head-commit` ; retour arrière vers `base_c_20261008_lot4/`).
- `docs/prod/empreintes_attendues.json` porte 1f2ad237465a / 943d7a1d9d2d / f6caa8588d94 (6a213bb0).

## 08/10/2026, soir : suite du rebanc B16/B17 FAITE (go 11894, A à D), hors prod (ordre 2026-10-08-1350)

**Prod inchangée** : v2i `87e8d08850af`, base `0174aadc8313`. Branche `feat/b16-b17-cs-ciel-b23` du worktree
`~/projets/OrientIA-wt-metiers`, **non poussée, aucune PR**. Ni push ni PR ni prod sans go.

- Critère : `docs/couverture/b16_b17/CRITERE-suite-rebanc.md` (6faad8d3). Rapport : `RAPPORT-suite-rebanc.md`, même
  dossier. Mesures : `b16_b17/mesures/rejeu_suite_*`, `effet_b2*`, `effet_b3*`, `rendus_lot4_suite_*`.
- A : B17 lit la section au-dessus du chiffre ; une ligne « **gras** ... : » ouvre aussi une section (variante arbitrée
  par Jarvis après la mesure, S3 non tenu avec la règle écrite). b17069c5.
- B.1 `metiers` : « certificat de spécialisation X » / « CS X » (f9cd7417). B.2 recherche d'un CS nommé en filtres
  exacts (39ee5664). B.3 phrase « sont reliés » tirée de la base (c16035f2). Tous tenus.
- `src_v2_sha` **1f2ad237465a** dans `ATTENDU` (relevé sur `git archive` de b472c166) ; suite réseau coupé 4385 verts,
  1 échec = canary de prod (attendu).
- C : mini rebanc M1-M5, préfixe `rebanc_suite`, **0,4411 USD**. D2 non tenu (P3 M2.1, fausse absence d'un CS : type
  `autre` non filtrable, BACKLOG B26) ; D1, D3, D4, D5 tenus. Total payant du jour : 2,5744 USD.
- D : BACKLOG B24 à B30 ; `docs/couverture/METHODE.md` (Matteo 11897 : test d'accès avant code, banc éclaireur).

## 08/10/2026, 16h Paris (14h UTC) : checkpoint avant /clear, go de Matteo 11894 sur PROPOSITION-suite-rebanc.md (cfabbff5), RIEN DE CODÉ (ordre 2026-10-08-1350)

**Prod inchangée** : v2i `87e8d08850af`, base `0174aadc8313`.
- Worktree `~/projets/OrientIA-wt-metiers`, branche `feat/b16-b17-cs-ciel-b23`, **non poussée, aucune PR**. Tête : le
  commit de ce checkpoint, au-dessus de cfabbff5.
- Ni push ni PR avant le retour de Jarvis.

**Bases et empreintes du lot** :
- base du lot `943d7a1d9d2d` (canonique `f6caa8588d94`), installée dans `data/processed/` du worktree ; copie dans
  `~/projets/_orientai-ref/couverture-b16-b17/bases/base_b16b17_f6caa8588d94.sqlite` ;
- base de prod `0174aadc8313`, copie dans `~/projets/_orientai-ref/couverture-lot4/bases/` ;
- `src_v2_sha` servi au dernier banc : `8ee248988c25`, inscrit dans `ATTENDU` de `src/api/v2.py` ;
- `docs/prod/empreintes_attendues.json` (canary de prod) est inchangé, donc
  `test_canary_exige_les_empreintes_de_la_version_par_defaut` rougit jusqu'à la prod. C'est attendu.

**Fait, hors prod** :
- B23 :
  - fréquence mesurée ;
  - correctif 1 : une recherche tronquée de `trouver_formation` ne dit plus le nombre de candidats (go 11860) ;
  - QB mesurée sans code.
- B16 : 82 certificats reliés à leurs métiers (C1 et C2 relus en 11874, L1 à L3 en 11869).
- B17 :
  - 175 CIEL en voie scolaire avec l'insertion du SN, nommé prédécesseur ;
  - correctif de la portée « intro de liste et paragraphe » (go 11887).
- Rebanc complet : `results/demo/2026-10-08-b16-b17-rebanc/RAPPORT.md`, corrigé après la relecture de Jarvis
  (`~/projets/_orientai-ref/couverture-b16-b17-verif-rebanc-2026-10-08/RAPPORT.md`).
  - Non tenu par B1 : sur P2 M2.1, le CS SNO est dit BTS SIO. A5 non tenu aussi : latence, indice de charge du
    fournisseur.
  - 1,8569 USD.
- Mini rebanc M3/M5 : `RAPPORT-correctif-b17.md`. M-B non tenu (1 retrait d'une phrase juste), 0,2764 USD.
- Total payant du jour : 2,1333 USD.

**Go 11894, ordre de marche**, d'après `docs/couverture/b16_b17/PROPOSITION-suite-rebanc.md` (cfabbff5). Pour chaque
point : critère commité avant le code, puis code, puis mesure hors ligne.
1. **A, B17 portée « section »** : le SN peut être nommé au-dessus du chiffre dans la même section, jamais seulement
   après. Rejeu S1 à S8, avec `rejeu_b17.py` étendu aux archives `reponses_rebanc_b17corr_*`. Levier
   `predecesseur_portee_paragraphe`.
2. **B.1, `metiers`** : « certificat de spécialisation X » ou « CS X » résolu vers `dn:cs:`. Témoins B1-a à B1-e,
   levier `cs_mention_ignoree`.
3. **B.2, `chercher_formations`** : une recherche qui nomme un CS est traduite en filtres exacts (filière C1/C2 et
   intitulé « Certificat de Spécialisation »), **sans toucher au pré-filtre général**. Témoins 43 et 39 ; tous les
   appels archivés qui ne nomment pas un CS identiques à l'octet ; levier `cs_intitule_prefiltre`.
4. **B.3, `RELIES`** (`src/v2/metiers.py:42`, périmé) : construit à l'ouverture depuis les `type_formation` de
   `metier_lu`. Un type sans libellé fait échouer l'ouverture. Levier `relies_fige`.
5. Suite réseau coupé, puis empreinte relevée sur `git archive` et inscrite dans `ATTENDU`.
6. **C, mini rebanc M1 à M5** : plan `m1m5` à ajouter au lanceur
   `results/demo/2026-10-08-b16-b17-rebanc/jouer.py`, 18 tours, préfixe neuf, plafonds 0,30 par passe et 0,85 au
   total, critères D1 à D5. Rapport brut à Jarvis.
7. **D** : BACKLOG, à écrire (pré-filtre 50 général, « 416 », type `autre`, forme du message de réécriture,
   désignations effacées), sans code.

**Pièges** :
- `data/processed/formations_etape_b2.json` du worktree est un **lien vers le fichier de `main`**
  (`../OrientIA/data/processed/`). Ne jamais lancer `pipeline_donnee` dans le worktree. Reconstruire B-1, B-2 et C à la
  main, avec `--entree`, `--sortie` ou `--corpus` vers le scratch, puis copier la base dans `data/processed/`. Le
  pipeline s'arrête d'ailleurs dès l'étape A : le worktree n'a pas `formations.json`.
- Python du dépôt : `../OrientIA/.venv/bin/python`, parce que le python système n'a pas `mistralai`.
- Railway : le worktree n'est pas lié. Passer `railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s
  orientia-api env ORIENTIA_BASE_C_PATH=data/processed/base_etape_c.sqlite ...`, sans `railway link`.
- Un rejeu qui importe le pipeline demande l'arbre complet (`git archive <sha>`, pas seulement `src`) : les prompts
  sont dans `docs/`.
- Suite réseau coupé : `unshare -rn sh -c 'ip link set lo up && ../OrientIA/.venv/bin/python -m pytest tests/ -q -p
  no:cacheprovider'`.
- Les juges aveugles ne voient pas une faute quand l'outil n'a rien trouvé (C1 de P2 M2.1) : la lecture complète des
  tours M reste nécessaire.

## 08/10/2026, après-midi : B16, B17, B23 (correctif 1) et QB, PRÊTS, hors prod (ordre 2026-10-08-1350)

**Prod inchangée** : v2i `87e8d08850af`, base `0174aadc8313`. Branche `feat/b16-b17-cs-ciel-b23`, non poussée, aucune
PR. Rien de payant joué.
- **B23** : fréquence mesurée hors ligne (`docs/couverture/b23/RESULTAT-b23.md`), 1 faute nette sur 126 tours exposés.
  Correctif 1 sur go 11860 : une recherche tronquée de `trouver_formation` ne dit plus son nombre de candidats. Effet
  hors ligne : seule la 1re ligne des 96 appels tronqués change, sur 184 rejoués (`EFFET-correctif1.md`). QA refusée
  (11869). QB mesurée sans code : 0 reprise de la ligne T2 sur une correspondance partielle (`RESULTAT-qb.md`).
- **B16** : 82 certificats de spécialisation reliés à leurs métiers (table C1 C2 relue en 11874, liens L1 à L3 en
  11869). L'outil `metiers` dit ce qu'est le diplôme par la donnée d'Idéo-Actions (bac + 1).
- **B17** : 175 CIEL en voie scolaire reçoivent l'insertion du BTS SN de même lycée et même option, nommée
  prédécesseur. Contrôle T-B17-OPTION ; le vérificateur exige que la phrase nomme le SN.
- **Empreintes** : base `943d7a1d9d2d` (canonique `f6caa8588d94`), `src_v2_sha 8be64ee78bf2`. Copie :
  `~/projets/_orientai-ref/couverture-b16-b17/bases/`. Mesures et écarts : `docs/couverture/b16_b17/CONCEPTION-b16-b17.md`,
  sections 7 et 8.
- **Pièges rencontrés** :
  - `data/processed/formations_etape_b2.json` du worktree est un lien vers le fichier de `main` (`../OrientIA`). Ne
    jamais lancer `pipeline_donnee` ici. Lancer B-1, B-2 et C à la main, avec `--sortie` vers le scratch ;
  - `pipeline_donnee` s'arrête d'ailleurs dès l'étape A : le worktree n'a pas `formations.json`.
- **Suite** : le rebanc demande un go de Matteo, sur le critère `docs/couverture/b16_b17/CRITERE-rebanc.md` (78 tours,
  plafonds 0,85 par passe et 2,40 au total). Ensuite viennent la procédure de prod, puis le merge et la prod, chacun
  sur go.

## 08/10/2026, 09h59 UTC : B15, lot 4 et correctif 2 EN PROD (ordre 2026-10-08-0820, go de Matteo 11836 puis direct)

- **Merge** `d10daf51` (PR #243, `--match-head-commit` sur `a74062ba` complet), **déploiement Railway** `7cc4141f`
  SUCCESS ; variable `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261008_lot4/base_etape_c.sqlite` posée en
  `--skip-deploys` 3 s avant le merge. L'upload sur le volume a d'abord été refusé par le garde-fou d'auto mode ; il est
  passé après le message direct de Matteo dans la session de Claudette (« go prod #243 ... »), comme le reste.
- **/health** : v2i, `src_v2_sha 87e8d08850af`, base `0174aadc8313` (canonique `f33ec6d7e1e8`), prompt `733f41e451a5` :
  0 écart avec `docs/prod/empreintes_attendues.json`. Canary run 37760492093 vert.
- **Témoins réels** (4 tours, 0,2266 USD, `results/demo/2026-10-08-lot4-prod-temoins/`) : CIEL A près de Caen (6 CIEL A,
  0 CIEL B), BUT de La Rochelle (parcours A et C seulement), SIO (deux options, aucune affirmée), CAPES NSI (section
  NSI puis M2E, mise en garde maths) ; tous verts. Limite de voie de MET.51 absente (B18, connu).
- **Défaut neuf, antérieur au lot** : « 985 BTS SIO » dit à l'élève, 417 dans la base ; c'est le nombre de candidats de
  la recherche floue de `trouver_formation`. Backlog B23.
- **Retour arrière** : `docs/couverture/PROCEDURE-prod-lot4.md`, section 6 (revert de `d10daf51`, variable remise sur
  `base_c_20261007_couverture/` en `--skip-deploys`, merge du revert).

## 08/10/2026, 09h46 UTC : go de prod donné (Matteo 11836), procédure ARRÊTÉE avant tout geste (Matteo 11838 : /clear d'abord)

- **Reprendre** `docs/couverture/PROCEDURE-prod-lot4.md` à la section 2 (encadré « État d'exécution » en tête du
  fichier). Section 1 faite à 09h44 UTC (prod inchangée : v2i `2c02078a5e79`, base `fd46fb1a0ff4`, variable sur
  `base_c_20261007_couverture`, déploiement `0198c832`). Image construite sur `dc2b7706`, aucun conteneur lancé ; rien
  sur le volume, aucune variable, #243 en brouillon, pas de merge.
- **Après le /clear** : Jarvis renvoie le merge-approval 11836 en session-resume ; rejouer la section 1 (l'état peut
  avoir bougé), annonce règle 14, puis le témoin d'image sur la tête finale de #243 (positif `0174aadc8313`, négatif
  `fd46fb1a0ff4`), base sur le volume, variable en `--skip-deploys`, `gh pr ready 243`, merge hors :15-:35 avec
  `--match-head-commit` et le sha COMPLET, `/health`, canary, 4 témoins réels (environ 0,2 USD). Si le garde-fou de
  l'agent refuse un geste Railway ou le merge : ne pas contourner, `merge-blocked` à Jarvis avec la commande exacte.
- **Base à envoyer** : `data/processed/base_etape_c.sqlite` du worktree, fichier `0174aadc8313` (65 687 552 octets),
  copie `~/projets/_orientai-ref/couverture-lot4/bases/base_lot4_f33ec6d7e1e8_relue_11824.sqlite`.

## 08/10/2026 : B15 (CAPES NSI), lot 4 (BTS et BUT d'informatique) et correctif 2, PRÊTS, hors prod (ordre 2026-10-08-0820)

**Prod inchangée** : v2i `2c02078a5e79`, base `fd46fb1a0ff4`. Branche `feat/b15-capes-nsi-lot4`, PR unique en
brouillon, rien de mergé. Procédure : `docs/couverture/PROCEDURE-prod-lot4.md` (code et base en UN déploiement, dans
les deux sens ; dernier geste Railway de Matteo en direct).
- **B15** : étape CAPES section NSI depuis les 6 licences dont la mention porte « informatique », M2E propre à la voie,
  métier MET.51 avec sa limite de voie ; relu en 11812. `docs/couverture/b15/`.
- **Lot 4** : 977 fiches (SIO 417, BUT 101, CIEL 459) vers leurs options et parcours (parcours de BUT lus dans la
  cartographie Parcoursup 2025), puis 48 métiers lisibles (46 liens validés en 11821, 2 ajouts du programme national du
  BUT SD) ; table relue en 11824 ; CIEL A rangé aussi info par un second principal (11815, 11817). Conception, critères
  et mesures : `docs/couverture/CONCEPTION-lot-4.md`, `docs/couverture/lot4/`.
- **Rebanc** (go 11827, 1,2839 USD, `results/demo/2026-10-08-couverture-lot4-rebanc/`) : après la relecture de Jarvis,
  A1 et A2 tenus (17 fautes sur 12 tours, seuils 18 et 14), A3 à A7, B2, B3 tenus ; **B1 non tenu** (limite de voie de
  MET.51 absente des 6 réponses N6 et N7, B18). Correctif 1 refusé par Matteo (11831, 11833 : aucune phrase insérée par
  le code) ; correctif 2 fait et vérifié hors ligne (`docs/couverture/lot4/CRITERE-correctif-mentions.md`).
- **Empreintes** : `src_v2_sha 87e8d08850af` (`git archive` de acef4a32), base fichier `0174aadc8313`, canonique
  `f33ec6d7e1e8` ; copie de la base : `~/projets/_orientai-ref/couverture-lot4/bases/`. Suite complète réseau coupé :
  4337 réussis, 0 échec.
- **Backlog neuf** : B16 (certificats de spécialisation, à ne pas oublier), B17 (BTS SN, lot 5), B18 à B22 (limite NSI,
  limite déformée, doublon « Sources », identifiant collé non désigné, refus générique d'un nom partiel).

## 07/10/2026, 20h03 : couverture info et santé, lots 1 et 2, EN PROD (ordre 2026-10-07-1611, go de Matteo 11795)

- **Merge** `30c681f4` (PR #240), **déploiement Railway** `0198c832` SUCCESS à 20h03:35 ; variable
  `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261007_couverture/base_etape_c.sqlite` posée en `--skip-deploys` à
  19h58, juste avant le merge (le 1er essai de merge a échoué sur un sha court passé à `--match-head-commit` : environ
  1 min avec la variable posée et l'ancien code, sans redémarrage).
- **/health** : v2i, `src_v2_sha 2c02078a5e79`, base `fd46fb1a0ff4` (canonique `77ab04b31eb8`), prompt `733f41e451a5`,
  corpus `fd3d2ac321f1` : 0 écart contre `docs/prod/empreintes_attendues.json`. Canary run 37663943079 vert.
- **Témoins réels** (4 tours, 0,2223 USD, `results/demo/2026-10-07-couverture-prod-temoins/`) : infirmier (niveau dit
  comme celui du métier, C3), BTS diététique vers diététicien/ne, licence informatique (41 masters compatibles, C2),
  masters d'actuariat à Lyon (désignation tenue : trame `formations` avec `mm:1601962N73AH`, 8 chiffres vérifiés).
  Faits des réponses santé relus dans les sorties de `metiers` (voie aide-soignant, BUT génie biologique).
- **Constat, pas une régression** : la réponse sur la licence informatique montre l'étape CAPES de mathématiques ;
  elle existait déjà dans la base de prod `c44cb994d85e` (`etape_lue` depuis `dn:licence:INFORMATIQUE` et
  `INFORMATIQUE MATHEMATIQUES`, rangées maths depuis le fil), le lot n'ajoute aucune étape. Au backlog (B15).
- **Revérification avant prod** : la 1re version du correctif C1 retirait les marqueurs de désignation ; corrigée
  (40a1ada6) et témoin sur 6 archives. Détail : `docs/couverture/ETAT-lots-1-2.md`.
- **Gestes refusés par le garde-fou d'auto mode, non contournés** : bascule vers la base au chemin relatif
  `743d36dac816` (deux fois), puis variable et merge sur go relayé (chez Claudette et chez Jarvis) ; exécutés après
  que Matteo a écrit les commandes dans le terminal de Claudette.
- **Retour arrière** : d'un bloc, revert du merge `30c681f4` (PR, CI verte), variable remise sur
  `data/embeddings/base_c_20261005_metiers/base_etape_c.sqlite` en `--skip-deploys`, puis merge du revert
  (`docs/couverture/PROCEDURE-prod-lots-1-2.md`, section 6). Le dossier `base_c_20261005_metiers/` reste sur le volume.

## 07/10/2026, soir : couverture info et santé, lots 1 et 2 (ordre 2026-10-07-1611) : PRÊT À RELIRE, hors prod

**Prod inchangée** : v2i `7f241fce98a1`, base `c44cb994d85e`. Branche `feat/couverture-lots-1-2`, pas de PR, 0 USD.
Dossier : `docs/couverture/` (conception, état, liste de relecture, procédure de prod, backlog, mesures).
- **Fait** : lot 1, licences (67) et masters info (300) reliés à leur mention nationale par la règle F1 ; lot 2, table
  `correspondance_for_sante.csv` (14 filières, 14 FOR, 640 fiches, `propose`) et diplômes de santé dans l'outil
  `metiers`. Étapes restreintes aux mentions du fil des maths (`etape_lue` identique à la prod).
- **Défaut trouvé et corrigé** : la validation 11360 des règles `seconde_mention_double_licence` et
  `paysage_mention_master`, faite sur un échantillon des maths, s'étendait à l'info (281 insertions de masters et 10
  secondes mentions `valide` sans relecture, dont 6 du motif rejeté par 11360). `regles_relues_fil.csv` porte désormais
  le périmètre relu ; témoin T-FIL-RELUE rouge sur la base fautive, vert sur la corrigée, levier
  `fil_relu_hors_perimetre`. Audit des statuts hérités : 1 seul valide neuf (alias MIASHS, table relue en entier).
- **Mesures** (base canonique `fd3bd2fd7032`, fichier `cfac10e24afa`, provisoire) : c5 état relu simulé, info 36,0 %
  avec un métier (masters 319/319), santé 44,4 % (IFSI 344, diplômes 185, BTS 111) ; maths identiques. Suite complète
  réseau coupé 4283 réussis, 0 échec ; vérificateurs verts ; `src_v2_sha 2b9ee606f116`.
- **Attend** : la réponse de Matteo à `docs/couverture/RELECTURE-lots-1-2.md` ; la décision sur l'étape CAPES de
  maths montrée aux 63 formations info sans CAPES NSI (backlog B1). Puis recopie, reconstruction, empreintes relevées
  de nouveau, PR, et la procédure `docs/couverture/PROCEDURE-prod-lots-1-2.md` (code et base en UN déploiement, dans
  les deux sens).

## 07/10/2026, 15h59 Paris : Métiers v0.6 EN PROD, la v2i est servie (go de Matteo 11753, ordres 2026-10-05-1805 et 2026-10-07-1423)

**RETOUR ARRIÈRE : revert du merge `e22929fc` UNIQUEMENT** (`git revert -m 1 e22929fc`, PR, merge sur go) : il redéploie la
v2h. Aucun repli par variable (la v2h refuse de démarrer sur ce code) ; aucun retour Railway (`8e7d565c` retiré).

**Avant** : v2h `1bcaad534375`, prompt v4, base `c44cb994d85e`, déploiement Railway `8e7d565c`. **Après** : v2i
`7f241fce98a1`, prompt v6 `733f41e451a5`, même base. Procédure suivie : `docs/metiers/PROCEDURE-prod-v06.md`.
Rebanc avant le go : NON PRÊT au sens strict (`results/demo/2026-10-06-metiers-v06/RAPPORT-rebanc-v06.md`) ; Matteo a
donné la prod malgré le strict, défauts restants au backlog (tableau des dettes).
- **Fait** : #237 mergé (`e02ee893`, déploiement `3990783a` SKIPPED) ; main mergé dans #238 (`70de5ebd`, conflit REPRISE
  seul, deux entrées gardées) ; témoin d'image (clone propre de `70de5ebd`, `--network none`, clé factice, base
  `c44cb994d85e` montée : `/health` v2i aux empreintes ; avec `ORIENTIA_V2_VERSION=v2h` : « src_v2_sha = 7f241fce98a1 au
  lieu de 1bcaad534375 », refus) ; #238 mergé `--match-head-commit` (`e22929fc`, 13:55:32 UTC) ; **déploiement
  `f5a6a405` SUCCESS**.
- **Témoins** : `/health` public v2i, 0 écart avec `empreintes_attendues.json` (`base_empreinte 4d0624541bda`), clé
  Mistral active ; canary run 37633041068 vert sur `e22929fc` ; 3 tours réels
  (`results/demo/2026-10-07-metiers-v06-prod-temoins/`, 0,1515 USD au tarif plein) : 200, sans secours, garanties vertes,
  aucune réécriture, aucun identifiant visible.

## 07/10/2026, après-midi : Métiers v0.6, correctif hors ligne (ordre 2026-10-07-1423) : PRÊT au rejeu, hors prod

**Prod inchangée** : v2h `1bcaad534375`, base `c44cb994d85e`. Branche `feat/metiers-v06-sources-par-lien`, PR #238 en
BROUILLON, rien de mergé. Critères écrits avant le code : contrat v0.6, section 8.8 (validés par Jarvis). Mesure :
`docs/metiers/mesures/rejeu_banc_0710.md` (rejeu réseau coupé, aucun appel payant).

**MERGER #238, C'EST METTRE LA v0.6 EN PROD** (B1, décision de Jarvis du 07/10) : la bascule est dans la branche (v2i par
défaut, `src_v2_sha 7f241fce98a1`, prompt v6 `733f41e451a5`, `docs/prod/empreintes_attendues.json` en v2i). Sur ce code,
`ORIENTIA_V2_VERSION=v2h` exige `1bcaad534375` (le code de main, recalculé sur `git archive`) et refuse de démarrer : le
repli par variable n'existe plus. **Retour arrière** : revert du merge sur main (`gh pr create` du revert, merge sur go),
qui redéploie l'image de 97413b24 et la v2h ; aucune variable ni base à changer. Avant ce lot, la branche aurait servi
la v0.5 NON PRÊTE sous le nom v2h (contre-vérification J).

Résultat au rejeu du banc du 07/10 : réécritures 1, 0, 0 par passe (seule restante : F1 en P1 Q1.1, juste), contre
3, 1, 4 au banc ; 0 à tort. 91 appels d'outil rejoués : 64 identiques, 27 changés par les comptes (points 5, 5bis),
0 sans cause. Rejeu 8.1 identique à l'octet (aucun vrai relevé perdu ; C4 106 sur 106 dans l'historique). Suite :
4 271 tests réseau coupé, verts sauf les 4 de fumée (verts avec la boucle locale).
- F7 et le rendu lisent la limite de voie au format du prompt v6 (« reliée », « ma base », « parmi », « limitée ») ;
  « la seule voie » n'est plus prise pour une limite (retour de Jarvis) ; rejeux identiques à l'octet ;
- prompt v6 (ajout à l'ordre, textes validés mot pour mot par Matteo, 11746) : le v5 dont les lignes 3, 17 et 51
  changent (session propre à chaque chiffre, capacité MonMaster de la campagne en cours ; une liste n'est complète que
  si l'outil le dit), écrit par `docs/cerveau/metiers/v6_depuis_v5.py`, servi par la v2i ; Dockerfile et
  .dockerignore à jour ;
- C4 : masters des voies d'accès Onisep adossés (6 relevés à tort), tête « mention et mot hors mention » = catégorie
  (« Finance et assurance ») ;
- F3 (b) : phrases sans citation seulement, chaînage d'énumération corrigé (P3 Q1.1) ;
- modes par la règle 4.1 complétée (n minimum) : réécriture F2 (14/15) et F7 (5/5), aucun retrait ; F3, F4, F6
  (3/3, n < 5), F8 en trace. F6 et F4 ne déclenchent donc plus de réécriture ;
- comptes des sources entières (`src/v2/metiers_fiches.json`, extrait par `src/collect/metiers_fiches.py`) : « la
  fiche Onisep cite 7 formations minimales, dont 2 dans ma base » (actuaire, forme de l'exemple du prompt v6), « sa
  fiche en cite 12 » (sens formation vers métier, P3 Q1.1), « l'arrêté cite 10 licences compatibles, dont 5 dans ma
  base ». C3 : la phrase « la fiche en cite d'autres » était fausse pour MET.487 seul ;
- phrase de limite une fois par réponse (C2) ; `f06_declenche` dans le bloc de mesure du tour (C6) ;
- F2 lit les textes de tous les outils : contrat aligné, aucun relevé ne change (point 9) ; retrait F2 non activé (C1).

**Suite** : rebanc v0.6 (environ 0,9 USD, sur go de Matteo), après l'écriture et le commit des critères propres Q1 à
Q10 sur les faits ; la totalisation « actuaire » reste comptée forte (Jarvis, 07/10). Puis prod sur go (procédure F4,
témoin d'image avant le merge).

## 07/10/2026, matin : Métiers v0.6 CLÔTURÉE hors prod (Matteo 11684, 11687 : la prod viendra plus tard)

**État figé** : prod inchangée, v2h `1bcaad534375`, prompt v4, base `c44cb994d85e`. Branche
`feat/metiers-v06-sources-par-lien` poussée, PR #238 en BROUILLON, rien de mergé. Un go prod (11681) a été donné puis
annulé (11684) : la seule étape faite est une bascule LOCALE de la procédure F4 (v2i par défaut dans `src/api/v2.py`,
`empreintes_attendues.json` en v2i / prompt `7c410e00efb7`, 3 tests), non commitée ni poussée, sauvegardée en correctif
persistant hors git : `~/projets/_orientai-ref/metiers/v06/bascule_v2i_non_commitee.patch` (sha256 `6eb4c38eeb69`,
s'applique sur 7255845f par `git apply`), puis retirée du worktree (restauration confirmée par Jarvis le 07/10) ; elle rougit encore 5 tests (vecteurs SSE V12 à V14 et V17
de `test_forme_route.py`, `test_la_prod_sert_la_v2h_par_defaut`) : à finir au moment de la prod, pas avant.
PR #237 (docs du 05/10) : ouverte, mergeable, CI verte ; en conflit avec #238 sur REPRISE seulement (deux entrées en
tête, à garder toutes deux).

**Reprise prévue** :
1. correctif hors ligne des 3 points mesurés au banc (`results/demo/2026-10-06-metiers-v06/RAPPORT-banc-v06.md`) :
   - C4 ne compte pas les masters cités par un outil (voie d'accès Onisep rendue par l'outil v0.6) : 6 réécritures à
     tort sur 36 tours (P1 Q6.1, P1 Q8.1, P2 Q1.1, P3 Q2.1, P3 Q6.1, P3 Q8.1) ; les compter comme adossés, comme F2 ;
   - F3 (b) en trace seule : 1 relevé juste sur 3 (rejeu 8.1 : 1/1 ; banc : 0/2, « économie » lu comme un master) ;
   - liste limitée portée par l'enregistrement, pour les 4 totalisations « actuaire » (P1 Q2.1, P2 Q1.2, P2 Q2.1,
     P3 Q1.2 : « ce sont les deux formations minimales citées par l'Onisep », suivies de la limite écrite par le code) ;
2. vraies fautes relevées, non couvertes par un contrôle : P2 Q7.1 « seuls les deux cités plus haut sont reliés à ce
   master » (statisticien/ne industriel/le l'est aussi) ; P1 Q5.1, relevé par Jarvis (titre MIASHS), à relire ;
3. rejeu hors ligne du vérificateur sur le banc du 07/10 (sans coût), puis rebanc v0.6 (environ 0,9 USD facturés, sur
   go), puis prod sur go de Matteo (procédure F4, bascule ci-dessus à finir, témoin d'image avant le merge, retour
   arrière = revert du merge).

## 07/10/2026 : Métiers v0.6, banc contre la prod : NON PRÊT au sens strict de 8.6

Rapport : `results/demo/2026-10-06-metiers-v06/RAPPORT-banc-v06.md`. 36 tours v2i et 12 tours de la prod
`1bcaad534375` (export `git archive`), 1,4268 USD facturés sur 2,00. Bloquants de 8.6 : complétude forte 5 fois (4
« actuaire » suivies de la limite écrite par le code, 1 « seuls »), réécritures à tort au-delà d'une par passe (C4 sur la
voie d'accès Onisep, F3 (b)), complétude faible plus fréquente qu'en prod. Gains mesurés : 0 phrase retirée (prod 5),
22 % de tours réécrits (prod 67 %), latence médiane 9,3 s (prod 22,5 s), 0,025 USD par tour (prod 0,044). Propositions
non codées (section 5 du rapport) : C4 adossé aux masters écrits par un outil, F3 (b) en trace seule, décision sur la
totalisation « actuaire ». Écart à moi : critères propres non écrits avant le banc. Branche
`feat/metiers-v06-sources-par-lien`, PR en brouillon ; aucun merge sans décision de Jarvis et go de Matteo.

## 06/10/2026, soir : Métiers v0.6, sources citées par lien (ordre 2026-10-06-2027) : construit, hors prod

**Prod inchangée** : v2h `1bcaad534375`, base `c44cb994d85e`. Branche `feat/metiers-v06-sources-par-lien` (worktree
`~/projets/OrientIA-wt-metiers`), version **v2i** (`ORIENTIA_V2_VERSION=v2i`), jamais servie par défaut.
- Contrat : `docs/metiers/CONTRAT-metiers-v06.md` (validé par Jarvis ; prompt v5, libellés, juge et référence validés
  par Matteo 11645 ; rendu léger 11659). Diagnostic : audits H, G, F (`~/projets/_orientai-ref/metiers/audit-2026-10-06/`).
- Fait : outil `metiers` en enregistrements à identifiant stable (974, sans collision) ; prompt v5 (sha 7c410e00efb7,
  Dockerfile et .dockerignore) ; C1 étendu ; contrôles de fait F2 à F8, modes fixés par la précision lue au rejeu
  hors ligne (`docs/metiers/mesures/rejeu_v06.md` : banc final 14 réécritures en v0.5, 5 en v0.6) ; rendu léger (aucune
  parenthèse de source métier dans la prose, bloc Sources d'une ligne par source, liens dans la trame du front).
- Tours réels : `results/demo/2026-10-06-metiers-v06/` (prototype 0,0776 USD, rendu léger 0,0992 USD, exemples
  `EXEMPLE-*.md`). Passe « référence v2h » à 0,3699 USD jouée par erreur sur le code de la branche (comportement v0.5),
  pas la prod : `REFERENCE-v2h-NOTE.md`. Vraie référence : export `git archive origin/main` (97413b24, empreinte
  vérifiée à sec : 1bcaad534375), à jouer avec le banc.
- Notation 8.4 : `docs/metiers/notation_v06.py`, témoins `docs/metiers/mesures/temoins_notation_v06.json`. 1er passage
  rouge (11/18), rubrique précisée sur 3 règles générales, 2e passage en cours.
- Reste : témoin de la notation au vert, validation du rendu par Matteo, puis banc Q1 à Q10 x 3 et référence prod sur go
  de Jarvis (plafond 2,00 USD), rapport, PR hors prod ; merge = déploiement sur go de Matteo (F4).
- Leçon : un joueur qui prend la version en option joue le code de l'arbre, pas celui de la prod ; une référence de prod
  se joue sur un export du commit servi, et l'empreinte archivée se relit AVANT de nommer la passe.

## 05/10/2026, 20h52 Paris : Métiers EN PROD, la v2h est servie (ordre 2026-10-05-1805, délégation de Matteo 11567)

**Avant** : back Railway `53636b42` (merge `d84550f8`), v2g `5433d6b5a824`, base `a49826ee3c9f` / `367e5dd24c7e` dans
`data/embeddings/base_c_20261004_fil/` (`ORIENTIA_BASE_C_PATH`), aucune `ORIENTIA_V2_VERSION` posée (la version vient
du code). Relevé le 05/10 vers 20h50 Paris.
**Après (visé)** : v2h `1bcaad534375` par défaut, base `c44cb994d85e` / `4d0624541bda` dans
`data/embeddings/base_c_20261005_metiers/`. Correctifs v0.4 ter validés par Jarvis sur la requête Q4 (f194592b) et le
choix B (C5 sans la coupure « parcours », 1a4c1e3d).
- Séquence (celle de F4) : commit de bascule (v2h par défaut, `ATTENDU` = v2h, v2g gardée en `ATTENDU_V2G`,
  empreintes_attendues.json, vecteurs SSE, gardes vertes) ; témoin d'image ; merge #235 (docs, CI verte) ; base dans un
  dossier NEUF du volume, sha relu par re-téléchargement ; variable `--skip-deploys` ; merge #236 `--match-head-commit`
  (CI verte) ; déploiement suivi jusqu'à SUCCESS ; `/health`, canary, 3 témoins réels (L1 maths vers métiers, data
  scientist après MIASHS, prof de maths).
- **Fait** : commit de bascule 8b5b714a (gardes vertes) ; témoin d'image (clone propre, réseau coupé : v2h conforme
  sur c44cb994d85e, base a49826ee3c9f refusée « base_sha256 = a49826ee3c9f au lieu de c44cb994d85e ») ; #235 mergé
  (a1c7e944, déploiement f00c70af SKIPPED) ; base et manifeste dans `base_c_20261005_metiers/`, sha relu par
  re-téléchargement (identiques) ; variable `--skip-deploys` (aucun déploiement parti) ; CI de #236 d'abord rouge sur
  un test qui lit le brut Onisep hors git (ignoré s'il est absent, 7acb287a), puis verte ; #236 mergé
  `--match-head-commit` (97413b24) ; **déploiement Railway 8e7d565c SUCCESS**.
- **Témoins** : `/health` v2h 1bcaad534375 / c44cb994d85e / 4d0624541bda, 0 écart avec empreintes_attendues.json, clé
  Mistral active ; canary (run 37359858488) vert sur 97413b24 ; 3 tours réels (`results/demo/2026-10-05-metiers-prod-temoins/`,
  0,1974 USD), 200, sans secours, garanties adossés, citations et métiers vertes. Lu dans les réponses : L1 maths et prof
  de maths justes (étapes attribuées au ministère) ; **data scientist après MIASHS attribue à l'Onisep le master
  Informatique**, qui ne vient que de la liste de compatibilité de la licence (les masters reliés à MET.512 sont
  Mathématiques, Mathématiques appliquées statistique, Mathématiques et applications, MIASHS, Science des données) ;
  C4 le tient pour adossé (rendu par `suites`). Défaut de contenu, garanties vertes : signalé à Jarvis.
- **Retour arrière** (jamais `railway volume delete`) : `railway variables --set
  ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261004_fil/base_etape_c.sqlite --skip-deploys` (l'ancienne base reste
  sur le volume), PUIS revert du merge de #236 (`git revert -m 1 <merge>`, PR, merge) : la v2g revient avec
  `ATTENDU` = ses empreintes. Jamais la variable seule : ce code refuse la base a49826ee3c9f, et jamais le revert seul :
  la v2g refuse la base c44cb994d85e.

## 05/10/2026, soir : Métiers v0.4 bis (Matteo 11562), rejeu Q3 + Q4 VERT, rien en prod

- Correctifs (49b67d8c) : formulations de sens cherchées sur toute la réponse (pourcentage lié à la phrase du métier),
  phrase de sens par mécanisme, noms relus « prof de maths », « professeur de maths », « professeur de
  mathématiques » (MET.85, `noms_metiers_relus.csv`). Base `c44cb994d85e` (empreinte `4d0624541bda`), v2h
  `9fd9f8772e14`. Preuves : 27 711 sorties identiques, 11 sabotages sur 11, suite 4 094 verts.
- **Rejeu Q3 + Q4 : VERT selon la règle** (`results/demo/2026-10-05-metiers-cible2/RAPPORT.md`), 6 tours,
  0,5544 USD (plafond 0,80). Lu dans les réponses, hors règle : Q4 p2 attribue à l'Onisep une « formation minimale »
  M2E qui vient du ministère (cause supposée : la consigne d'attribution porte la phrase de sens) ; Q4 p1 attribue les
  étapes à l'Onisep. Propositions : consigne d'attribution sans phrase de sens ; source des étapes dite dans l'outil.
- Backlog (CONTRAT-F2, 8) : « année de l'élève ignorée », banc ciblé Q4 p2, non corrigé.

## 05/10/2026, soir : Métiers v0.4, correctif recherche et attribution, banc ciblé ROUGE (go Matteo 11555), rien en prod

Ordre 2026-10-05-1805. Contrat v0.4 (`docs/metiers/CONTRAT-metiers.md`, en-tête et 10 bis).
- Correctif par mécanismes (92d59c8a) : table des noms des métiers dérivée du brut Onisep (T-METIER-NOMS, sabotage
  `metier_nom_invente`), nom ambigu listé jamais tranché, C5 sur la même table avec fausse absence et attribution,
  « formation suffisante » interdite, sortie de l'outil 76 195 -> 60 191 caractères (46 appels du banc), chaîne du
  doctorat corrigée (masters, pas licences). Base `708c8d2b703c` (empreinte `764793657448`), v2h `ae524d635f76`.
- Preuves : 27 711 sorties v2g identiques (témoin à 4 écarts), 11 sabotages sur 11, suite 4 082 verts (rouges : les 2
  gardes d'empreinte v2g). Témoin réel : le nouveau décideur voit rouges exactement Q5 p2 et p3 du 05/10.
- **Banc ciblé : ROUGE selon la règle** (`results/demo/2026-10-05-metiers-cible/RAPPORT.md`), 24 tours, 1,6826 USD
  (plafond 2,00). Passe 1 verte ; passe 2 : Q4 (« M2E » non écrit) et Q10.1 (absence de « mathématicien » non dite) ;
  passe 3 : c2 rouge sur Q3 (« formation suffisante » dans une phrase sans métier, invisible pour C5). c1 et fausses
  absences : 0 sur 24 ; Q5 data scientist 3 sur 3. Coût par tour +8 % malgré la sortie raccourcie.
- Propositions (rien de fait) : C5 sur toute la réponse ; phrase de sens par mécanisme ; alias relus pour « professeur
  de maths » (c1 et c4 presque aveugles sur Q4) ; critère Q4 à relire ; rejeu Q3 et Q4 sur go.

## 05/10/2026, nuit : Métiers, relectures 11546 et 11551, banc de A à Z ROUGE (go Matteo 11548), rien en prod

- Relecture 11546 recopiée (contrat v0.3) : 23 mentions et 2 alias valides, 4 retraits R1, compétences ROME non
  montrées (R2), étapes en type `etape` (T-PORTEE non relâchée). Banc joué sur la base `b7cb3f4b4053`.
- **Banc de A à Z : ROUGE selon la règle écrite avant** (`results/demo/2026-10-05-metiers/RAPPORT.md`), 48 tours,
  3,2125 USD (plafond 3,50). c1 à c3 verts au décideur ; c4 rouge sur Q3 (Onisep non cité) ; critères propres 8, 7, 7.
  Constat : « data scientist » cité sans adossement en Q5 (passes 2 et 3), invisible pour C5 ET pour le décideur
  (même lexique, sans formes courtes). Contre la v2g de référence : sans l'outil, métiers cités sans source dans 4
  réponses sur 10. Propositions (formes courtes, attribution par mécanisme, critères Q9-Q10) : rien de fait.
- Après le banc, L5 validée (11551) : base finale `f1e793290478` (empreinte `62d8d60ddd1f`), tout relu.

## 05/10/2026, soir : Métiers, phase B construite hors prod (ordre 2026-10-05-1505, go Matteo 11541), rien en prod

Contrat v0.2 (amendement 11541 : pas de MEEF MonMaster ; voie licence, CAPES externe bac+3, M2E, professeur de maths ;
doctorat générique). Rapport : `docs/metiers/RAPPORT-phaseB.md`. Branche `docs/metiers-contrat`, PR non mergée.
- Bruts : Idéo-Fiches métiers du 15/09/2026 (ODbL), ROME 4.0 v61, export RNCP du 05/10 ; 3 pages devenirenseignant et
  l'article 11 de l'arrêté doctorat archivés avec leur sha. Base construite `7adae9743b62` (empreinte `1f60485ddb2e`).
- 23 mentions, 48 métiers, 84 liens mention vers métier, 25 liens d'étape : TOUS `propose`, rien de lisible avant la
  relecture de Matteo (page de revue générée, à publier par Jarvis).
- Outil `metiers` et contrôle C5 en v2h ; v2g inchangée (catalogue à l'octet, 27 711 sorties identiques avec témoin).
- Suite : relecture de Matteo sur la page de revue ; banc de A à Z sur go séparé (contrat 10).

## 05/10/2026, fin d'après-midi : Métiers, contrat de données v0.1 écrit (ordre 2026-10-05-1505, phase A), rien en prod

Conception de Jarvis validée « sur tout » par Matteo (11538). Phase A livrée, docs seules : `docs/metiers/CONTRAT-metiers.md`
(v0.1, à valider), mesures `docs/metiers/mesures/contrat.py` -> `contrat.json` (base prod vérifiée). Branche
`docs/metiers-contrat`, empilée sur la mesure (#235).
- Schéma : type de noeud `metier` (fiche Onisep MET.n), natures `accessible_avec` (lue) et `rncp_vise` (revue seulement),
  3 indicateurs fermés, aucun salaire ; liens `propose` jusqu'à la relecture de Matteo, mention par mention.
- Sources : open data Onisep du 15/09 retenue, le cache du 14/06 n'ayant pas de brut sur le disque ; ROME 4.0 v61 et
  export RNCP à télécharger en phase B.
- MEEF 2d degré à parcours maths : 71 masters, 41 établissements, 10 parcours mixtes ; le métier MET.85 n'est atteint
  par aucune jointure (lien relu et sourcé). Réforme du recrutement 2026 à établir (Q5).
- Outil `metiers` en v2h (deux sens, refus explicites) et contrôle C5 du vérificateur ; 10 questions de A à Z et
  règle de décision écrites, coût estimé 2,35 USD (plafond 3,50), joué seulement sur go.
- Suite : 6 questions à Matteo (section 11), puis phase B sur go.

## 05/10/2026, après-midi : chantier MÉTIERS ouvert, phase mesure (ordre 2026-10-05-1230), docs seules, rien en prod

**Chantier Métiers** (décision de Matteo 11529, 11531, go 11533 ; le stop du 04/10 est levé) : relier les formations
aux métiers, d'abord pour le fil des maths, puis test de A à Z (L1 maths jusqu'au métier), puis info et santé au même
format. Phase en cours : **mesure** (gratuite, avant toute conception). Jarvis instruit les sources externes (ROME,
Onisep métiers, RNCP) ; ce lot mesure la base et nos caches.
- Rapport : `docs/metiers/MESURE-fil-maths.md`, chiffres par `docs/metiers/mesures/fil_maths.py` (base prod
  `a49826ee3c9f` vérifiée par le script). Branche `docs/metiers-mesure-fil-maths`, PR docs seule, non mergée.
- Constat principal : 0 métier dans la base ; la mention nationale, jointe à la formation Idéo du brut Idéo-Actions,
  donne déjà des métiers Onisep et une fiche RNCP pour 157 masters sur 180 et 159 licences sur 165, au grain de la
  mention. InserSup n'a ni salaire chiffré (« nd ») ni type d'emploi, cadre ou secteur pour ces masters.
- Suite : conception après les mesures externes de Jarvis, sur go de Matteo.

## 04/10/2026, 20h34 Paris : fil des maths EN PROD, la v2g est servie (F4, ordre 2026-10-04-2006, décision de Matteo 11375)

**Prod actuelle** : back Railway `53636b42` (merge `d84550f8` de #233), version **v2g**, `src_v2_sha 5433d6b5a824`,
prompt v4 (380505e5c9ff), base C `a49826ee3c9f` / empreinte canonique `367e5dd24c7e` lue dans
`data/embeddings/base_c_20261004_fil/` (`ORIENTIA_BASE_C_PATH`), corpus fd3d2ac321f1 ; front inchangé.
- Avant F4 : référence v2f du parcours Q1 sur la prod (`results/demo/2026-10-04-ref-v2f/`) : pas de gain net selon la
  règle (v2f 2 sur 3, 29 formations contre 42) ; Matteo a choisi la v2g APRÈS ce verdict (11375). Correctifs embarqués :
  portée de l'insertion des masters (11263) et libellé sortants / poursuivants (11372, déjà faux en prod sur 74 fiches
  BUT et licences, 211 en v2g ; `docs/debouches/fil_maths/mesures/effectifs_insertion.json`). Re-jeu de QA : 2 sur 3
  au décideur, 3 sur 3 par lecture humaine de Jarvis tracée comme telle (CONTRAT-F2 11.1).
- Séquence : commit 3dca3e74 (v2g par défaut, empreintes v2g, vecteurs SSE en v2g, suite 4 036 verts, CI verte) ;
  témoin d'image (clone propre, réseau coupé : v2g conforme ; base f9ac61bd refusée) ; base dans un dossier neuf du
  volume, sha relu par re-téléchargement ; variable `--skip-deploys` (aucun déploiement parti) ; merge
  `--match-head-commit` ; déploiement SUCCESS sur d84550f8.
- Témoins : `/health` v2g conforme, canary (run 37225126942) vert, un vrai tour en prod
  (`results/demo/2026-10-04-f4-temoins/`, 0,1071 USD) : parcours Q1 message 2 avec `domaines` « maths » près de Lyon,
  14 formations du Rhône rangées en maths ; Q3 avec `suites` ; garanties adossés, citations et suites vertes, 0 erreur.
- **Retour arrière** : `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261003_m2/base_etape_c.sqlite
  --skip-deploys` (l'ancienne base reste sur le volume), PUIS revert du merge (`git revert -m 1 d84550f8`, PR, merge) :
  la v2f revient avec ses empreintes `ATTENDU_V2F`. Jamais la variable seule : ce code refuse la base m2.
- Backlog : copie des vecteurs SSE côté front (`src/lib/api/__fixtures__/`, champ `version` seul, que le front ne lit
  pas) ; libellés structurés de la trame (« diplômés qui poursuivent ») inchangés ; `comparer` sans la portée de
  l'insertion ; `est_v2` ne reconnaît pas v2f ni v2g ; environnement Railway de PR « OrientAI-pr-233 » créé par la PR.

## 04/10/2026, soir : levée de la réserve sur l'insertion des masters (ordre 2026-10-04-1902), ROUGE, pas de F4, rien en prod

- Vérification gratuite d'abord : le libellé validé par Matteo (11263, « Ce chiffre concerne l'ensemble des diplômés du
  master [Mention] de [université], toutes spécialités confondues ») n'était rendu nulle part. La formule de la
  réserve (« rendu prouvé à l'octet ») disait trop. Option A validée par Jarvis : en v2g, la ligne Insertion de
  `lire_fiche` porte le libellé, et « taux non diffusé par la source » sans taux publié (cc5e17c7). Preuve :
  344 écarts sur 27 711, tous dans le texte des 172 masters rattachés ; v2f 0 écart
  (`docs/debouches/fil_maths/mesures/portee_insertion.json`). `src_v2_sha` 4c54fb68ae49.
- Passage (critère CONTRAT-F2 9.3, commité avant ; garde relevée à 0,37 par Jarvis) : 0,3082 USD. QB (UPEC, sans taux)
  vert 3/3. QA (Actuariat du Mans) vert 1/3 : taux exacts, promotion, garanties vertes partout, mais le libellé mot pour
  mot n'est écrit qu'une fois (portée reformulée en p2 et p3). Hors critère : « 36 sortis, dont 11 qui poursuivent »,
  faux 3/3 (populations disjointes). Rapport : `results/demo/2026-10-04-reserve/` (RAPPORT, LECTURE).
- En attente de Matteo : critère (b) en substance (reco, 0 USD) ou prompt v5 ; correction des libellés
  sortants/poursuivants avant F4 (reco).

## 04/10/2026, soir : F3 bis, parcours Q1 et règle amendée (ordre 2026-10-04-1848) : go F4 calculé SOUS RÉSERVE, rien en prod

Règle amendée par Matteo (04/10 vers 18h45, après le verdict F3, tracée comme telle) : Q2 et Q3 = `suites` appelé et
C4 vert ; Q1 = clarification acceptée, remplacée par un parcours en deux messages (« Je suis à Lyon, en terminale
générale avec maths expertes. »). Critère écrit et commité avant le passage (CONTRAT-F2, 6.2 à 6.4). 3 passes du
parcours, 0,2538 USD : au message 2, filtre `domaines` « maths » près de Lyon, 3 passes sur 3, et 12 à 16 formations
de maths du Rhône désignées par passe (14, 16, 12 ; « 14 à 16 » corrigé le 04/10), garanties vertes. Q2 et Q3 verts au critère amendé sur les données F3.
**Verdict calculé : go F4, sous la réserve « insertion des masters non éprouvée par le modèle ; rendu prouvé à l'octet
sur 172 masters »**, que Matteo tranche au go F4. Rapport : `results/demo/2026-10-04-f3bis/`.

## 04/10/2026, soir : re-banc F3 de la v2g (ordre 2026-10-04-1729), PAS de go F4, rien en prod

3 passes des 10 questions du banc démo, sur une instance locale de `src/api` en v2g (`ORIENTIA_V2_VERSION=v2g`,
empreintes propres ATTENDU_V2G, défaut v2f inchangé), base a49826ee3c9f. Coût réel 0,6721, 0,6469 et 0,5681 USD
(1,8871 au total, plafond 3). Règle écrite avant (CONTRAT-F2, section 6) : critère 1 ROUGE, car Q1 à Q3 ne désignent
aucune formation (Q1 pose ses questions de clarification sans outil ; Q2 et Q3 appellent `suites`, qui rend des
mentions et pas des fiches). Verts : suites adossées 36 sur 36, hors maths inchangé (coût × 1,114), 0 déclenchement de
C4 hors maths. Non éprouvé : insertion des masters (0 chiffre cité). Rapport : `results/demo/2026-10-04-f3/` ;
décision à Matteo (levier outil pour Q2 et Q3, levier prompt pour Q1).

## 04/10/2026, fin d'après-midi : décisions F1 (Matteo 11360) et marche F2, version v2g (ordre 2026-10-04-1548), rien en prod

Branche `feat/fil-maths-f1`, PR #233, sans merge (src/ touché, donc chemins surveillés par Railway : tout part en F4).
- Partie 1 : les 6 décisions sont passées par les lignes de référence ; base a49826ee3c9f / 367e5dd24c7e. Les 172
  masters du fil lisent leur insertion, et seules leurs sorties changent (897 sur 27 711, témoin hors fil). Les 6
  sabotages rejoués (`docs/debouches/fil_maths/mesures/`).
- Partie 2 : version **v2g** = v2f + filtre `domaines` (rangement principal) + outil `suites` (lit `lien_lu`) +
  contrôle C4 du vérificateur (suite nommée sans résultat d'outil). La v2f est identique à l'octet (catalogue figé
  contre main, 27 711 sorties). `src_v2_sha` 7bf3d52df15b ; `ATTENDU` intact, donc 2 rouges de garde attendus
  (`test_sha_src_v2_egal_a_celui_du_lanceur`, `test_vraie_base_acceptee`). Contrat :
  `docs/debouches/fil_maths/CONTRAT-F2.md` (règle de décision de F3 et backlog dedans). Témoin réel de C4 : la Q3
  du banc démo présentait des secteurs MonMaster comme des suites.
- Suite : F3 (re-banc 3 passes) sur go séparé de Matteo, après le choix du chemin de jeu (backlog, section 8).

## 04/10/2026, après-midi : fil des maths, marche F1 (ordre 2026-10-04-1315), rien en prod

Branche `feat/fil-maths-f1`. Les liens licence vers master (annexe de l'arrêté du 29/06/2026, 4 541 paires) et
l'insertion des masters de maths sont dans la base, mais rien ne les lit : la vue `lien_lu`, les 6 sabotages et le
contrat v1.5 (section 17) sont en place. Base F1 `f9ac61bd1cc8` / `4355ed79d43b`, et 27 711 sorties identiques à la
prod sur 3 945 fiches, avec témoin positif. Rapport : `docs/debouches/fil_maths/RAPPORT-F1.md` ; échantillons pour
Matteo : `docs/debouches/fil_maths/echantillons/ECHANTILLONS.md`. En attente de Matteo : les 4 échantillons et la
question F1-1 (deux lignes de concordance pour 30 masters, reco A). Un crash de WSL à 13:57 a coupé la session :
tout a été reconstruit et rejoué après, avec les mêmes comptes. Suite : F2 (outil `suites`, filtre `domaines`).

## 03/10/2026, soir : banc démo, 10 questions posées à la prod (ordre 2026-10-03-2132), rien en prod

Les 10 questions validées par Matteo (11339) jouées une fois sur la prod v2f (base 43bd6039c36d, /health identique avant
et après sauf le nombre de conversations), par la requête du front : 12 tours, 12 réponses HTTP 200, 0,587 USD, de 4,7 à
22,3 s. Inventaire de la base écrit et commité avant le passage (46b72498, daté 21h36). Rapport : `results/demo/2026-10-03/RAPPORT.md`
(réponse complète, étapes d'outils, formations, sources, latence, coût, puis ce que la base contient). Constats au
tableau des dettes : 9 tours sur 12 sans outil de la base, aucun lien « vers la suite » dans la base. Jarvis écrit les
réponses idéales ; l'écart donne la liste des lots.

## 03/10/2026, soir : page « Visite de la base » (ordre 2026-10-03-1928), docs seules, rien en prod

Page autonome pour montrer la base à un non-technicien (Ella et l'équipe) : carte des formations, plan, sources,
traitement (relecture séparée en 39 liens relus un par un et 4 036 posés par 120 règles validées), recherche d'une fiche
avec source, année et statut de chaque chiffre, glossaire des 102 champs. Générée en lecture seule depuis la base
43bd6039c36d (empreinte 204770a60d9b) par `scripts/visite/generer_visite.py` ; mode d'emploi et vérification :
`docs/visite/README.md`. Publiée en artifact privé par Jarvis. Deux défauts de base relevés au passage, au tableau des
dettes (section 5) : un lieu de Paris placé à Mayotte, et la colonne `autorise` ignorée par la vue `fait_expose`.

## 03/10/2026, soir : domaines, marche M2 (affichage) prête, rien en prod

Back (`feat/domaines-m2`) : bloc `domaines` dans `/v2/fiches` et la trame v1.3, vue `rangement_lu` (P5), validation
par règle (T-REGLE-RELUE), décisions de Matteo 11302 et 11307 ; base 2a80b99a9137 / b322d40e7599. Front
(`OrientAI_Platform`, `feat/domaines-m2`) : frise et panneau par domaines principaux. Rapport et preuves :
`docs/domaines/m2/RAPPORT.md`. Prod : back d'abord (même séquence volume, variable, merge), puis front.

## 03/10/2026, 15h : domaines, marche M1 EN PROD (go Matteo 11298)

Merge #229 b51087c6, déploiement e66ef565 ; base 76d1a9dd51df / 3e14bdda5f3d lue dans
`data/embeddings/base_c_20261003_m1/` (variable `ORIENTIA_BASE_C_PATH`) ; cerveau 54c2ee199c5c inchangé ; canary vert ;
`/v2/fiches` identique à l'avant sur 3 fiches ; 0 tour réel. Retour arrière : variable sur `base_c_20261003`, puis
revert. Suite : plan de M2 (affichage), `docs/domaines/m2/PLAN-M2.md`.

## 03/10/2026, après-midi : domaines, marche M1 prête (ordre 2026-10-03-1255, go M1 Matteo 11295)

**L'étape 3 des débouchés est en prod depuis le 03/10 à 12h58** (merge #228 6af9a47b, déploiement 6c4f5c11, base
c84404ba22aa dans `data/embeddings/base_c_20261003/`, témoins verts, 0 tour réel).

M1 des domaines : chaque formation est rangée dans une nomenclature officielle (SISE pour les diplômes universitaires,
NSF pour le reste), avec des libellés d'élève par-dessus ; ajout que rien ne lit. Sorties des outils identiques à
l'octet (27 711), T-REJEU, image, audit 25/25, suite 3 975 verts. Rapport : `docs/domaines/m1/RAPPORT.md` ; ce qui
reste à relire avant M2 (affichage) : section 3. Base 76d1a9dd51df / 3e14bdda5f3d : **ne pas merger avant l'envoi
de la base sur le volume** (séquence en section 4).

## 03/10/2026, nuit : débouchés, étape 3 (le socle), PR #228 prête, rien en prod (ordre 2026-10-02-2125, go Matteo 11269)

Le graphe des débouchés vit dans la base C (9 tables, 3 vues de lecture) ; l'insertion, les taux nationaux MMOPK, le
concept de la réforme 2027 et les capacités MMOPK y sont migrés (D1 : débouchés seulement, coût, alternance et
admission restent dans `valeur`). Les outils lisent les vues ; `insertion_ligne` disparaît. Contrôles bloquants et
16 sabotages, tous rouges sur leur cible ; audit indépendant 25/25 ; suite 3 956 verts, 0 échec.
**Décisions de Matteo (11277)** sur les 20 liens mis à relire : 15 doubles diplômes rejetés (« pas de chiffre officiel
publié pour ce double diplôme »), 5 licences simples validées (chiffre de la mention, Q4). Ces 5 ont demandé
l'**amendement P1 bis v1.2** du contrat (A3, tranché par Jarvis) : au grain de la mention, l'axe domaine est gardé par
l'égalité de mention au même établissement, pas par le domaine de la fiche (mesure Légifrance : aucune table nationale
mention vers domaine, le domaine se fixe à l'accréditation). **C'est un relâchement d'une règle validée : Matteo doit
le valider avant la prod.**
**Preuve** : 27 711 sorties identiques à l'octet entre main et la branche, sauf les 15 doubles diplômes ; les 5 validées
inchangées ; identique dans l'image de prod (SQLite 3.46.1). Base `c84404ba22aa` (empreinte `8d8779ae7e31`).
**Prochain geste** : validation de l'amendement et go prod de Matteo (Jarvis, 03/10 matin). Séquence du correctif
(volume, variable `--skip-deploys`, merge, témoins). **Ne jamais merger avant l'envoi de la base** : le code ne lit plus
l'ancienne. Détail : `docs/debouches/socle/RAPPORT.md`.

## 02/10/2026, soir : contrat de données débouchés v1.1 VALIDÉ par Matteo (11263)

Toutes les recommandations retenues. Retouches : libellés en langage d'élève et règle P12 (liste relue par Matteo avant
le lot d'affichage) ; Q11 (listes nominatives) reportée avec son déclencheur ; Q12 validée (accord CTI à demander) et
recherche en cours sur les autres organismes (France compétences, HCERES, CEFDG, Céreq). Suite : étape 3, le socle.

## 02/10/2026, 19h55 Paris : correctif des bachelors EN PROD (ordre 2026-10-02-1910, go Matteo 11261)

**Prod actuelle** : back Railway `2a2fe9bb` (merge `589ff356` de #226), base C `338a2e7c6482` / empreinte canonique
`6e6200d75985` lue dans `data/embeddings/base_c_20261002/` (`ORIENTIA_BASE_C_PATH`), `src_v2_sha 54c2ee199c5c`
inchangé ; front inchangé. Témoins : `/health`, canary vert, un tour réel sur psup:26467 sans le taux faux (0,04 USD).
**Retour arrière** : variable remise sur `data/embeddings/base_etape_c.sqlite` (`--skip-deploys`, l'ancienne base est
restée sur le volume), puis revert du merge. Détail : `docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md`,
sections 6 et 7.

## 02/10/2026, soir : correctif des bachelors d'écoles d'ingénieurs (ordre 2026-10-02-1910), PR prête, rien en prod alors

Erreur de niveau servie : 19 bachelors (bac + 3) portaient le taux du diplôme d'ingénieur de leur école (règle B-1
« diplôme unique »). Correctif : contrôle de niveau par liste blanche dans `src/collect/insertion.py`. Base
reconstruite : 31 valeurs d'insertion (19 de statut, 12 de raison seule), 19 lignes d'insertion retirées, rien
d'autre ; empreinte canonique `6e6200d75985`, fichier `338a2e7c6482`. Preuves (reproductibilité, diff, falsification,
suite hors ligne 3 929 verts, image qui démarre et témoin négatif) et séquence de prod en un déploiement :
`docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md`. Mise en prod sur go séparé de Matteo.

## 02/10/2026, soir : débouchés, contrat v0.2 et ERREUR DE NIVEAU servie en prod (19 bachelors d'écoles d'ingénieurs)

- **Constat** : les 19 fiches d'écoles d'ingénieurs qui affichent une insertion sont toutes des bachelors (bac+3) qui
  portent l'insertion du diplôme d'ingénieur de leur école (ESILV, ESIEA, EFREI, ESEO, ISEP...) : `contrat.json`,
  C13. Cause : la règle de B-1 attache le diplôme unique d'une école sans regarder le sous-type de la fiche. Signalé à
  Jarvis pour Matteo le 02/10, reco : correctif immédiat (19 en non disponible, reconstruction, geste de prod sur go).
  Aucun geste fait.
- Contrat v0.2 : matrice à deux axes niveau x domaine (Matteo 11250 : P1), domaine mesuré (5 valeurs, 170 hérités non
  relus), confrontations prépas (classe de 2e année, nominatif, regroupements) et écoles (sous-types cycle et
  bachelor, ligne « Tout diplôme » au grain école, CTI interdite sans accord, salaires qualifiés). 19 sabotages, 12
  questions. Reste le contrôle des 50 masters (échantillon `masters_echantillon_50.csv`, graine 20261002).

## 02/10/2026, soir : débouchés, contrat de données v0.1 (ordre 2026-10-02-1845), docs seules, rien en prod

`docs/debouches/CONTRAT-donnees-debouches.md`, proposition à valider par Matteo avant tout code (plan 11245, go 11246) :
graphe dans la base C (noeuds, faits qualifiés, liens à statut, matrice de compatibilité des types), rattachement en
entonnoir sur nomenclatures fermées, 13 sabotages, cycle de vie annuel, migration des 275 à réponses identiques,
10 questions avec recommandation. Mesures : `docs/debouches/mesures/contrat.py` et `confrontation.py`.
- UAI rempli à 100 %, Paysage à 50 % des fiches Parcoursup (0 IFSI) : l'UAI est la colonne vertébrale ; mais 0 BUT
  sur 124 ont leur UAI dans InserSup, Paysage les retrouve tous.
- 305 BTS sans correspondance InserJeunes sont des diplômes rénovés (CIEL, Biologie médicale) : filiation à lire dans
  la BCN, absente du dépôt (Q7).
- La matrice par type ne suffit pas dans un type (master santé contre master info) : cohérence de nomenclature au lien
  et alarme de discipline ajoutées.
- Confrontation santé et PASS/LAS faite : 5 amendements (extraits verbatim contrôlés, UAI absent des 161 relevés,
  indicateurs fermés, 4 lignes de matrice, grade du diplôme). Prépas, écoles d'ingénieurs et masters à venir ; pas de
  validation finale avant.

## 02/10/2026, soir : chantier DÉBOUCHÉS ouvert, état de la base (ordre 2026-10-02-1745), docs seules

Matteo ouvre le chantier (11234, 11236, go 11238) : juger une formation par ce qu'elle ouvre (poursuites d'études et
insertion pro), avec trois niveaux de source (État, organisme reconnu, déclaré par l'établissement). Côté interne :
`docs/debouches/ETAT-BASE-2026-10-02.md`, chiffres rejouables par `docs/debouches/mesures/etat_base.py` (lecture
seule, 0 appel). Les sources externes sont cartographiées par Jarvis ; le contrat du lot de données suivra.
- 275 formations sur 3 945 ont une ligne d'insertion, **145 un taux d'emploi à 12 mois** ; aucun salaire (base et
  brut InserSup au grain diplôme x établissement) ; aucune donnée sur « vers quoi » l'on poursuit.
- Déjà dans le dépôt, jamais exposés : la section débouchés des 3 465 pages Parcoursup en cache (textes
  d'établissement sur 3 192 pages, taux de réussite SIES sur 2 125) ; InserSup brut des masters (rattachement
  exploratoire : 421 masters sur 480 avec un taux à 12 mois) ; les horizons 24 et 30 mois.
- Écoles d'ingénieurs : 40 dans la base contre 585 dans l'open data Parcoursup 2025 ; écart de périmètre (540
  classées `ingenierie_industrielle`), pas d'import.
- Santé : 544 formations paramédicales sans aucune suite dans la base ; PASS et LAS n'ont que des taux nationaux.

## 02/10/2026, soir : finitions de la réponse (ordre 2026-10-02-1541), front seul, PR en préversion

OrientAI_Platform #61, rien en prod. Défilement (la question monte en haut, la réponse ne fait plus sauter la vue,
bouton « Aller à la fin »), apparition en une fois, pied « Textes officiels » à la place des puces Sources, « Vérifié »
seulement sur une absence (R6). Points (3) et (4) de Matteo (11205) traités ; (1) et (2), répétitions du taux d'accès
et de la réforme santé, au tableau des dettes. Recette : `~/projets/_orientai-ref/recette-finitions-reponse-2026-10-02/`.

## 02/10/2026, 12h50 Paris : lot du panneau EN PROD (back et front), ordre 2026-10-02-0925 (go Matteo 11191)

**Prod actuelle**, relue le 02/10 :
- back : Railway eb65483e (merge d983318 de #220), SUCCESS et actif. `/health` : v2f, src_v2_sha 54c2ee199c5c, prompt
  380505e5c9ff, clé Mistral 200. Canary 36996740050 vert ;
- front : Vercel `dpl_5L1oQZYCU75Hvt7h7s5Usq1AtaMN`, commit 2eb7b71 (merges de OrientAI_Platform #57 puis #58),
  pnpm v10.28.0, alias orientai-platform.fr.

**Retour arrière : back vers 669c5c42 et front vers `dpl_7F7x4S81`, ENSEMBLE** (contrat, section 9 ; commentaire
5950490438 sur #220). Back : `scripts/prod/rollback_railway.py --deploiement 669c5c42-4229-4977-a053-c21b874f6803
--executer` (lu `canRollback: true` avant le premier geste) ; front : `vercel rollback dpl_7F7x4S81XcGMixUULC3JbsPhhPbL`.

- **Ordre des gestes** : #220, puis #57. La base de #58 était restée `feat/panneau-p2-front` : re-ciblée sur `main`
  par l'API REST et relue, puis #58 mergée. Têtes imposées à chaque merge.
- **Témoins du back** :
  - avec l'ANCIEN front encore en prod (V16) : un tour réel par orientai-platform.fr, trame `formations` v1.2 sur
    4 formations sur 4, bloc affiché, 0 erreur console ;
  - `/v2/fiches` : 401 sans bearer ; avec bearer, 3 ids connus rendus et 1 inconnu compté, aucune donnée d'insertion.
- **Témoins du front** (`verify/panneau-prod.verif.mjs` d'OrientAI_Platform, ordinateur et téléphone, un tour réel
  chacun), 9 sur 9 verts : signet depuis une vraie réponse, panneau avec fiche complète, frise à 1 formation, retrait
  puis état vide, 0 erreur console (au sens de 17.6).
- **Latence** (voie a, 15.3) :
  - relais compris, navigateur vers Vercel vers Railway : 241 à 312 ms, un appel à 1 004 ms ;
  - back direct depuis WSL : médiane 158 ms pour 3 ids, 196 ms pour 30.
  L'échéance de 8 s du relais n'est pas contredite.
- **Coût** : 4 tours réels, 0,1948 USD (journal Railway ; plafond 0,30). Le 4e tour rejoue l'ordinateur après un rouge
  de scénario (localisateur du signet), le code n'était pas en cause.
- **Instrument** : curl sur orientai-platform.fr reçoit 429 `x-vercel-mitigated: challenge` (pare-feu Vercel, même
  sur `GET /`). Le front ne se vérifie qu'au navigateur.
- **Backlog** (tableau des dettes, section 5) : sigles SIO et CIEL absents de la base ; mentions MonMaster sans
  accents ; quotas par IP de `/v2/answer/stream` et `/v2/fiches` probablement partagés par tout le site (à mesurer
  dans le journal Railway avant toute démo à plusieurs).

## 02/10/2026, après-midi : lot du panneau, paliers 3 et 4 (front) livrés en préversion, rien en prod (go Matteo 11159 et 11169)

**Aucun merge, aucun déploiement, 0 appel payant.** OrientAI_Platform #58 (`feat/panneau-p3-frise`, tête 9da645b), empilée
sur #57 : au P5, merger #57, relire la base de #58 et la re-cibler sur `main` si besoin, puis la merger. Captures
validées par Matteo (11188).

- P3.0 : 3 erreurs eslint préexistantes corrigées (dont un défaut réel : réglage d'accessibilité non partagé entre
  les paramètres et la conversation) ; axe de la feuille mobile sur `document.body`.
- P3 : page « Mes possibilités » (frise ordinateur sans encadré, frise téléphone repensée, états 0/1/6/30, poursuites),
  table des durées sourcées (G-P10). Amendements : contrat, section 16.
- P4 allégé (dérogation 11169 : ni baselines ni oracle) : noms lisibles testés sur les 3 945 formations, axe dans un
  vrai Chromium (0 violation sur 13 passes, témoin positif), `packageManager` pnpm@10.28.0 (Vercel et CI en 10.28.0,
  `version` retirée de `a11y.yml`), recette par captures dans `_orientai-ref`. Contrat, section 17 (dont 17.6, décision
  de Jarvis sur la console route en panne).
- Dettes ajoutées au tableau (section 5) : sigles SIO et CIEL absents de la base, mentions MonMaster sans accents,
  quotas par IP étendus à `/v2/fiches`.

## 02/10/2026, midi : lot du panneau, palier 2 (front) codé, OrientAI_Platform #57, rien en prod (go Matteo 11155)

**Préversion seulement, aucun merge.** #220 (back) et #57 (front) restent ouvertes. Durées : voie b de Matteo (11155),
contrat section 14.

- Front :
  - relais `GET /api/v2/fiches` ;
  - `PanneauFiche` (dialogue Base UI, droite ou feuille du bas, précédent/suivant, Échap, glissement, focus rendu) ;
  - signets dans les blocs ;
  - stockage `orientai_possibilites_v1` (G-P8, G-P9 avec leviers) ;
  - V16 contre le client du lot B (G-P7 avec levier) ;
  - `allowBuilds` à false.
- Mesures : 280 tests verts, `next build` vert, 4 checks de la PR verts. Fiches réelles de la base en fixture
  (`docs/panneau/mesures/fixture_fiches.py`).
- Amendements d'exécution : contrat, section 15. Les plus porteurs :
  - unité nulle dans la base, rattrapée par les fiches réelles ;
  - témoin pnpm remplacé : l'ancien ne discriminait pas ;
  - latence de la route non mesurable sur la préversion, deux voies à trancher.

## 02/10/2026, fin de matinée : lot du panneau, palier 1 (back) codé, PR ouverte, rien en prod (go Matteo 11145)

**Aucun merge, aucun déploiement, 0 appel payant.** Contrat v1.0 mergé (#219, 5d08dda, Railway a7734fe6 SKIPPED,
relu par Jarvis).

- **Route `GET /v2/fiches`** (`src/api/fiches.py`, `src/api/server.py`) : bearer, 1 à 50 ids validés, inconnus
  comptés, quota séparé (60 par minute), aucun modèle, aucune donnée d'insertion. Trame `formations` v1.2 :
  `type`, `type_libelle`, `domaine` (`src/api/forme.py`). `src_v2_sha` reste 54c2ee199c5c.
- **Garanties G-P1 à G-P6**, chacune avec son levier `ORIENTIA_SABOTAGE_PROD` (`tests/api/test_fiches_route.py`,
  `tests/api/test_image_fichiers.py`). Les tests principaux rejoués sous chaque levier rougissent tous sur leur
  garantie. G-P6 a un témoin positif dans le même test.
- **Vraie base** (`docs/panneau/mesures/route_fiches.json`) : 3 945 fiches, 40 148 chiffres contrôlés contre `valeur`,
  0 écart, 0 hors règle de concordance, 0 débouché sur les 275 formations qui en ont. Témoin positif : sous
  `fiche_chiffre_invente`, 39 089 écarts (les 1 059 restants sont des textes, que le levier ne modifie pas). Paquet de
  50 : médiane 230 Ko, 8,8 ms en processus.
- **Témoin Docker** (images construites depuis `git archive`, clé factice, `--network none`) : l'image de la branche
  sert `/health` aux empreintes de prod et `/v2/fiches` en 200 (14 ms, BUT Informatique de Carquefou : accès 30 %,
  78 places). L'image de `main` aux mêmes empreintes rend 404.
- Vecteurs V12, V13 et V15 réécrits en v1.2, identiques hors des 3 clés. V16 ajouté. La copie du front suit au P2.
- Amendements d'exécution : contrat, section 13.

## 02/10/2026, matin : lot du panneau, phase A (ordre 2026-10-02-0925), contrat écrit, rien en prod

**Aucun code, aucun appel API, prod en lecture.** Contrat : `docs/panneau/CONTRAT-panneau.md` **v1.0, validé par Matteo
(11143, « go reco »)** : K1 route de lecture, K2 3 domaines, K3 sans barre, K4 table des durées (ligne non sourcée au
palier 1 = « durée non précisée »), K5 back puis front le même jour, K6 `allowBuilds` à false. Phase B sur go
seulement, palier par palier ; palier 1 non lancé.

Prod inchangée depuis le 01/10 au soir (relue par Jarvis le 02/10 à 08h45) : back Railway 669c5c42 v2f, front
`dpl_7F7x4S81`. Retour arrière du lot B inchangé (back 669d3974 et front `dpl_F8av`, ensemble).

- **La trame `formations` ne suffit pas pour la fiche** : fiche complète pour 47 formations désignées sur 419 (55
  tours réels v2f, gate F et G5), pas de `type` ni de `domaine` (`docs/panneau/mesures/source_fiche.json`). D'où une
  route de lecture `GET /v2/fiches` dans `src/api/` : `src_v2_sha` inchangé, pas de re-banc (accord de Jarvis sur le
  plan court, 02/10).
- **La table des durées de la maquette est fausse pour deux familles** : 10 cycles d'ingénieur en 5 ans rangés à 3 ans,
  22 formations d'orthophonie rangées à 3 ans (5 ans, supposé). 197 formations sur 3 945 sans durée établie
  (`docs/panneau/mesures/durees.json`).
- **`pnpm-workspace.yaml` d'OrientAI_Platform** : pnpm 11 a retiré `ignoredBuiltDependencies` (doc pnpm, via context7)
  et réécrit le fichier à chaque commande. Décision proposée dans le lot : `allowBuilds` à `false` (contrat, section
  8). Le fichier reste modifié dans l'arbre de travail du front d'ici là, sans commit.
- **Constat, en lecture seule** : le prompt de prod `docs/cerveau/forme/prompt_conseiller_v4.txt` n'est pas dans les
  11 chemins surveillés de Railway (v0 à v3 y sont). Ajouté au tableau des dettes.

## 01/10/2026, 20h15 Paris : lot B « forme » EN PROD (back v2f et front), après un incident de 9 min 18 s

**Aucun ordre actif** (au 01/10, 20h50 Paris).

**Prod actuelle**, relue le 01/10 à 18:49Z :
- back : Railway 669c5c42 (merge 8f94a81), SUCCESS et dernier actif (`railway deployment list` ; le 8c081efa de
  20:21 est SKIPPED). `/health` : version v2f, src_v2_sha 54c2ee199c5c, prompt v4 380505e5c9ff, clé Mistral ok.
  Canary 36903044648 vert (non revérifié ce soir) ;
- front : Vercel `dpl_7F7x4S81XcGMixUULC3JbsPhhPbL`, commit 75a823a (merge de OrientAI_Platform #56, la vérif de
  prod, mergée à 18:23Z), alias orientai-platform.fr (`vercel inspect orientai-platform.fr`). Il a remplacé
  `dpl_AHoj5gd9…` (b7cb351, merge de #55), premier front du lot B ; #56 ne touche que le script de vérif et les
  captures, le code servi est celui de #55.

**Retour arrière : back vers 669d3974, front vers `dpl_F8avuojAe64RSwcSjBXFJywBtk2T` (549a8e7), toujours ENSEMBLE.**
Raison (`docs/forme/CONTRAT-forme-lotB.md` section 7, réserve de Jarvis ; Matteo a choisi L3 = P-a) : le prompt v4 ne
demande plus au modèle l'établissement ni la ville, seul le bloc du nouveau front les affiche. Un back v2f derrière
le front d'avant, qui ignore la trame `formations`, montrerait des noms de formation sans établissement. Le flux reste
correct (V15), c'est la lisibilité qui tombe. Un retour arrière du front seul impose donc celui du back.

**Suite prévue** (pas d'ordre) : un lot « panneau latéral » et « Mes possibilités » en frise, sur la maquette de
Jarvis ; retour de Matteo attendu. Nom du lot à choisir : `docs/cerveau/lotC/` existe déjà
(lot C du cerveau, 26/09), ne pas l'appeler « lot C ». La trame `formations` du lot B en sera la source.

- **Incident** : le premier déploiement du back (32ce3b6b, merge de #215, 17:37:04Z) a démarré sans
  `docs/cerveau/forme/prompt_conseiller_v4.txt`, absent du COPY du Dockerfile et de la liste blanche du
  .dockerignore.
  - v2 indisponible de 17:37:04Z à 17:46:22Z, puis rollback vers 669d3974. 0 requête élève dans le journal du
    déploiement retiré.
  - Correctif : #216 (8f94a81), avec un test qui lie `prompt.CHEMINS` à l'image, son levier, et un témoin Docker
    local (image corrigée v2f ok ; image de main en FileNotFound).
  - Leçon : les tests et le lanceur lisent le dépôt, jamais l'image. Un fichier ajouté hors des dossiers déjà copiés
    doit se vérifier dans l'image construite.
- **Constat au backlog** : `src/v2/prompt.py` lit tous les prompts à l'import, si bien qu'un seul fichier absent coupe
  tout le v2 (test de constat dans `tests/api/test_image_prompts.py`).
- **Vérif de prod** : 2 tours réels par le navigateur, 13/13 chacun (liste en ordinateur, fiche en téléphone), aucun
  marqueur, 0 erreur console, 0,0805 USD (journal Railway). Script : PR OrientAI_Platform #56.
- Branches du lot supprimées après vérification d'ancêtre.

## 01/10/2026, soir : forme des réponses, lot B (ordre 2026-10-01-1750) codé, re-banc joué, ACCEPTÉ par Matteo (11097)

Points d'entrée :
- contrat : `docs/forme/CONTRAT-forme-lotB.md` v1.1 (PR #214), choix de Matteo L1 à L5 (11080) ;
- rapport : `docs/forme/RAPPORT-forme-lotB.md` ;
- code : PR #215 (back) et OrientAI_Platform #55 (front).

Mis en prod le 01/10 au soir : voir l'entrée de 20h15 au-dessus.

- Voie B : le modèle marque `[[id]]` les formations qu'il présente. Le code retire les marqueurs et affiche des blocs
  qu'il construit lui-même : fiche, liste, tableau triable, deux plateformes, tableau du modèle remplacé. S'y ajoutent
  l'animation A et la ligne « Vérifié ». Prompt v4 (ligne 58 seule), version v2f, `src_v2_sha` 54c2ee199c5c.
- Re-banc :
  - paliers : P0 (9 tours), P1 (gate F) et P2 (G5) ;
  - 6,0370 USD au registre. Le P2 a dépassé son plafond de palier : 3,179 USD pour 3,00 ;
  - juge du gate F, avant et après, sur le quota de l'abonnement.
- Résultats :
  - D1 = 0, D2 = 63/66, D3 = 0/469 ;
  - adossés 100 %, 0 panne ;
  - erreurs de fait jugées : 1 avant, 2 après ; refus 0 et 0.
- Écarts acceptés par Matteo :
  - N3 clarification 4/5 ;
  - N4 2 listes sans lieu (G5-05) ;
  - N8 jetons de sortie +27 % à +40 % au G5 ;
  - dépassement du plafond de P2.
- Backlog, chaque point avec sa mesure (les points ouverts sont repris au tableau des dettes, section 5, le 01/10 au
  soir) :
  - **retrait des marqueurs** : il laisse une ponctuation orpheline sur 2 tours sur 63, quand le modèle écrit des
    identifiants à la place des noms (`docs/forme/mesures/artefacts_retrait.py`). Mécanisme à concevoir, re-banc
    nécessaire ;
  - **hausse des outils et du raisonnement** avec le prompt v4 (×1,19 et ×1,26 sur 39 tours appariés du G5) : supposée
    liée à la consigne du marqueur, non attribuée sur un seul run ;
  - **règle 3** (pas de liste chiffrée sans lieu) : plus fragile en v2f. Piste du contrôle déterministe, notée à
    l'étape 5 ;
  - **garde de budget du lanceur** : il réserve le coût de la plus chère conversation vue, et a arrêté les 3 paliers
    avant la fin ;
  - **juge** : il s'est trompé sur F-HSAN-09 (il croit à un PASS à Poitiers). N10 corrigé : 0 avant, 1 après ;
  - **lot du panneau** (panneau de fiche, page « Mes possibilités », nom donné par Matteo en 11078, relayé par Jarvis ; appelé « lot C »
    au départ, nom déjà pris par `docs/cerveau/lotC/`) : la trame `formations` en sera la source. Suite prévue : voir l'entrée de 20h15 ;
  - **puces « Sources »** sous les blocs : elles en doublent une partie (oracle vision du front).

## Chantier ouvert le 01/10/2026 : forme des réponses (ordre 2026-10-01-1630, phase de faisabilité)

Point d'entrée : `docs/forme/FAISABILITE-forme.md`. Rien en prod, prompt et `src/` intacts, 0 appel API.
- La trame `etape` existe déjà de bout en bout ; l'animation A est un travail de front.
- Les composants `structured` du front ne sont pas branchés sur la v2 (aucune trame `structured`). Les composants de
  liste, de tableau et de fiche sont à écrire.
- Lien MonMaster établi au navigateur : `monmaster.gouv.fr/formation/{uai}/{ifc}/detail`.
- Règle rejouée sur v2e5 (85 réponses hors court-circuit), critère (c) : texte seul 16, liste 38, tableau 31. La classe
  ne dépend pas de l'attribution pour 69 réponses sur 85.
- Choix pour Matteo : le code déduit les formations (prompt intact, environ 6,5 jours d'agent), ou le modèle les
  désigne (re-banc d'environ 5,4 USD supposé, environ 8 jours d'agent).
- Backlog du chantier : contrat d'interface v1.1 (trames `formations` et `done.verification`, `sources` corrigée),
  back, front, recette. Lancement sur go de Matteo.

## Reprise au 01/10/2026, après-midi : lot 3 fait, v1 RETIRÉ, chantier mise en prod CLOS (décision de Matteo 11043)

**Décision (11043, 01/10 14h12 Paris).** Matteo ordonne le retrait du v1 tout de suite. Il tranche R3 lui-même : selon le
contrat (section 7), si R3 échoue, c'est lui qui décide. État de R3 au moment de la décision :
- 30 vrais tours sur 30, 0 `error`, 1 secours (3,3 %) ;
- condition de date (05/10 19h52) **non atteinte** ;
- une **alerte réelle** UptimeRobot (ci-dessous).
Ordre 2026-10-01-1412.

**Incident UptimeRobot du 30/09 (relevé par Jarvis, cause non établie).**
- Alerte de 07:37:02 à 07:43:59 UTC : 404 sur `https://orientia-api-production.up.railway.app/health`, vue depuis
  Ashburn.
- Elle venait de l'edge Railway : 0 x 404 dans le journal de `2ef8de12`, 2 requêtes reçues seulement entre 07:25 et
  07:42, aucun redémarrage.
- Le DOWN du 29/09 à 07:00 était le contrôle positif sur `/inexistant/health`.
- Le 2e moniteur (`mistral_cle`) n'a envoyé aucun mail. Ce n'est pas expliqué.
- Observation du 01/10 (Claudette), sans conclusion : `/health` reçoit des requêtes HEAD, 134 en 12 h, toutes en 4xx.
  Le journal de `669d3974` montre « HEAD /health 405 Method Not Allowed » ; la route n'accepte que GET, déjà avant le
  lot 3. Un moniteur UptimeRobot en mode HTTP(s) envoie des HEAD par défaut, et les moniteurs à mot-clé des GET.
  L'origine des HEAD n'est pas établie.

**Gestes (go 11046 puis 11048).**
- P1 : merge de #210 (`7882057`). Témoin : déploiement Railway `30c38496` SKIPPED.
- P2 : front #54 mergé en squash (`549a8e7`), déploiement Vercel `dpl_F8avuojAe64RSwcSjBXFJywBtk2T`.
  - Le relais sert toujours `/v2/answer/stream` ; `ORIENTIA_BACKEND_VERSION` n'est plus lue.
  - `/api/v1/ask` rend 410 (vu depuis le navigateur).
  - Verify prod vert ; 1 tour réel avec `x-orientia-backend: v2`.
- P3 : back #211 mergé (`c47305f`), déploiement Railway `669d3974`, SUCCESS, seul actif (`17c21f30` REMOVED).
  - `/health` : R1 identique, les 2 mots-clés des moniteurs présents dans le brut.
  - Canary local et GitHub (run 36865295655) verts.
  - `POST /answer` et `POST /answer/stream` rendent 410 GONE.
  - Journal de démarrage : 0 appel à `api.mistral.ai`. Contrôle positif : 6 appels dans le journal de `4eab694c`.
  - 1 tour réel de bout en bout vert.
- **Mémoire de l'instance : 1,31 Go avant, 0,13 à 0,15 Go après** (`railway metrics --memory`, série brute, tour réel
  compris), soit environ -1,16 Go.
- Coût : 2 tours réels, environ 0,07 USD estimés.
- Retours arrière préparés, non utilisés : front `vercel rollback dpl_EUJoaYyApuzMyDmavq2xJyE3Aps6` ; back
  `scripts/prod/rollback_railway.py --deploiement 17c21f30`.

**Mesures avant de retirer `/api/v1/ask`.**
- Côté front : **non mesurable**, et ce n'est pas une absence. Le projet Vercel est en offre Hobby (API teams :
  `billing.plan = hobby`), et ses journaux d'exécution sont trop courts : une requête vue sur une fenêtre de 5 min ne
  l'était plus sur 5 h, alors que les 23 tours de Matteo y étaient passés. D'où un 410 explicite plutôt qu'un 404.
- Côté back (`railway metrics --http --path`, fenêtres de 12 h) : 0 appel à `/answer` et `/answer/stream` du 27/09 au
  01/10. Le contrôle sur `/v2/answer/stream` retrouve exactement le trafic connu (23, 6, 14). Limite : aucun trafic v1
  connu ne sert de contrôle positif sur ces chemins.

**Chantier mise en prod : CLOS le 01/10/2026.** Le v2 sert seul, depuis le point d'accès UE ; G14 est complet ; le v1 est
retiré.

**Liste du lot 3 (notée le 01/10), rien n'est fait sans go.**
- Au 31/10, sur go :
  - suppression des fichiers v1 du volume (`formations.json`, index FAISS, environ 520 Mo) ;
  - suppression des variables Railway du v1 (`ORIENTIA_FICHES_PATH`, `ORIENTIA_INDEX_PATH`, `ORIENTIA_NARRATIVE_MODE`) ;
  - suppression des `COPY` du v1 dans le `Dockerfile`.
- Vercel : `ORIENTIA_BACKEND_VERSION` n'est plus lue. Elle peut être retirée sur go ; elle est inoffensive en attendant.
- Front : suppression de la branche distante `feat/v2-branchement` (mergée par #53). Je la propose, Matteo choisit.
- `docs/prod/vecteurs_sse_v2.json`, vecteur V9 : il dit encore « /answer v1 continue ». Le fichier n'a pas été modifié,
  parce que son sha est figé par un test du front ; à corriger avec ce test si l'interface bouge.
- Fait le 01/10 :
  - `CLAUDE.md` §1 réécrit (cette PR) ;
  - `OrientIA/.env` passé en 600 (stat avant : 644, après : 600).

## Reprise au 01/10/2026 : chantier cerveau CLOS, prod en option a (décision de Matteo 11021, 08h57)

- **Chantier cerveau clos** : feuille de route livrée (étapes 0 à 6). Les planchers tenus et non tenus sont écrits dans la
  clôture de `docs/cerveau/CONTRAT-cerveau.md`, section 13. Les non tenus (refus, critère 1 bis, latence) passent au
  chantier vitesse.
- **Prod, option a** :
  - aujourd'hui : G14 et le relevé du coût Mistral (Matteo ; fait, G8 clos, voir la fenêtre R3) ;
  - Matteo et Ella jouent les ~23 vrais tours qui manquent dans l'app ;
  - lot 3 (retrait du v1) le 05/10 au soir, si R3 tient.
- **G14 préparé, rien n'est fait** (ordre 2026-10-01-0855) : `docs/prod/GESTES-G14.md`. Mesuré en lecture seule :
  - aucun module chargé par le serveur ne lit les clés visées. Fermeture statique : 83 modules ; import réel : 58
    modules `src` et 662 fichiers chargés ; contrôle positif sur `src.config` ;
  - le bundle du front non plus ;
  - les 6 valeurs Railway sont identiques au `.env` local ;
  - `railway variable delete` n'a pas d'option `--skip-deploys` (le 28/09 il n'a pourtant rien déployé) ; on retire
    les 6 clés en un seul `railway variable edit --skip-deploys`.
- **Non établis, que T1 et T2 mesureront** : qu'une suppression sur Railway se propage à Vercel, et ce que la
  désinstallation de l'intégration fait de ses 37 copies. Deux d'entre elles servent le front (`MISTRAL_API_KEY`, et
  `ORIENTIA_API_KEY` en preview).
- **G14.1 à G14.3 faits** (go 11026, 01/10 de 07h19 à 07h22 UTC ; témoins bruts dans `docs/prod/GESTES-G14.md`,
  section 9) :
  - une suppression sur Railway se propage à Vercel en moins de 20 s ;
  - Railway : 27 variables. Vercel : 31 (les 12 copies des 6 clés sont parties, les 6 variables manuelles gardent leurs
    ids) ;
  - redémarrage `17c21f30` : `/health` R1, canary local et GitHub verts ; dans le conteneur, 0 des 6 noms.
- **G14.4 à G14.6 faits, G14 COMPLET** (go 11029 et 11035, de 07h29 à 07h48 UTC ; `docs/prod/GESTES-G14.md`,
  section 10) :
  - l'intégration Railway de Vercel est désinstallée par Matteo. Elle a supprimé ses 25 copies ; les 3 utiles au front
    ont été reposées à la main 23 s plus tard (valeurs identiques par sha256) ;
  - recopie arrêtée : aucune copie après 600 s ;
  - `AI_GATEWAY_API_KEY` et les 2 variables de preview de `feat/v2-branchement` sont retirées ;
  - front redéployé, même commit `8085bfa` : `dpl_EUJoaYyApuzMyDmavq2xJyE3Aps6`, verify-kit prod vert,
    `/api/v1/summarize` 200 servi par ce déploiement ;
  - rollback front de référence : `vercel rollback dpl_apJWnstUybvfqX9zbyQ9RfmeoBAx`.
- État final : Railway 27 variables, Vercel 6 variables manuelles, aucune intégration ne recopie plus rien.
- Liste du lot 3, hors G14 : §1 du `CLAUDE.md` d'OrientIA périmé (la prod sert le v2) ; `OrientIA/.env` en 644 à
  passer en 600 ; branche distante `feat/v2-branchement` du front à supprimer (mergée par #53).

## Reprise au 29/09/2026, 9h15 Paris : ordre 2026-09-28-1525 CLOS (lots 1 et 2 livrés, décision de Matteo 11011)

État réel, relu le 29/09 à 07h16 UTC :
- La prod sert la v2. Front Vercel en `ORIENTIA_BACKEND_VERSION=v2` depuis le 28/09 à 19h52 Paris.
- Backend Railway `2ef8de12` (main `1ed017d`) :
  - v1 et v2 chargés, empreintes R1 (`src_v2_sha e7a56e1904ce`, prompt `b891c4ecff1b`, base `54f8aab3110f`,
    corpus `fd3d2ac321f1`) ;
  - contrôle de clé Mistral actif (`mistral_cle ok`).
- G3 en place, et prouvé par deux merges de docs sans redéploiement (#207, #208) : Wait for CI + 11 chemins surveillés.
- Surveillance : 2 moniteurs externes (`"v2":{"ok":true,`, `"mistral_cle":{"actif":true,"ok":true,`) + canary v1/v2.
- Rollback de référence : Railway `4eab694c` (même code, sans contrôle de clé) ; front `vercel rollback dpl_93NNCkGajzrfzAwSWmnXqEWJsMFj`.

Carry-over, à re-dispatcher par un nouvel /order :
1. Relire le coût Mistral au centime le 30/09 au matin (verdict G8 « gratuit » fondé sur le compteur de requêtes).
2. Test du retrait de la synchronisation Railway vers Vercel (variable factice), puis G14 :
   - retrait d'`AI_GATEWAY_API_KEY` sur Vercel ;
   - retrait des clés inutiles sur Railway ET de leurs copies Vercel ;
   - retrait des 2 variables de preview de `feat/v2-branchement`.
3. Lot 3 : retrait du v1 quand R3 tient (au plus tôt le 05/10 à 19h52 Paris, et au moins 30 tours réels, fenêtre
   ci-dessous), sur go de Matteo.
4. Backlog qualité : caractères chinois de GLM (fumée G7, tour B1, table des dettes).

## Fenêtre R3 ouverte (critère de retrait du v1, CONTRAT-prod section 7) : depuis le 28/09/2026 à 19h52 Paris

- Début : bascule du front en v2, déploiement Vercel `dpl_apJWnstUybvfqX9zbyQ9RfmeoBAx` Ready à 19h51:53 Paris (17h51:53 UTC).
- Fin au plus tôt : 05/10/2026 à 19h52 Paris, ET au moins 30 tours réels. Si le trafic est plus faible, la fenêtre
  s'allonge jusqu'aux 30 tours.
- Règle de décompte, écrite avant la mesure :
  - un tour = une ligne `"route": "/v2/answer/stream"` du journal Railway postérieure au début ;
  - sont exclus les tours scriptés, par leur `request_id` ou leur empreinte de conversation : la fumée G7 (conversations
    `fumee-*`, `a2da6fb8`) et la vérif C4 (`1b8f6945-b0aa-4a63-83ac-d7c6450f9a98`) ;
  - la conversation de Matteo compte.
- Seuils R3 :
  - 0 redémarrage non voulu (`railway status` : déploiements hors gestes tracés) ;
  - moniteurs externes jamais en alerte hors geste voulu ;
  - tours en `error` au plus 5 % ;
  - secours au plus 15 %.
- Gestes voulus pendant la fenêtre, déjà tracés : `4eab694c` (Deploy de G3, 29/09 06h53 UTC), `2ef8de12` (activation du
  contrôle de clé, 29/09 07h07 UTC).
- Relevé du 01/10 au matin (Jarvis, `railway logs -d <id> --lines 5000` sur `52beac4c`, `4eab694c` et `2ef8de12` ;
  `--lines 20000` est refusé) :
  - après la bascule, 7 tours réels : `34b40a7c` le 28/09 à 18h29 UTC, et `7c713cd7` le 30/09 de 06h49 à 06h55 UTC
    (6 tours) ;
  - 0 `error`, 0 secours ;
  - 1 démarrage par déploiement, aucun déploiement hors gestes tracés.
  - Prochain relevé au plus tard le 04/10. Il manque ~23 tours pour atteindre 30 (Matteo et Ella, option a).
- Geste voulu du 01/10 : `17c21f30` (G14.3, `railway redeploy` de l'image `1ed017d`, créé à 07:20:50 UTC, SUCCESS à
  07:22:09). `2ef8de12` est passé à REMOVED. C'est un redémarrage tracé, il ne compte pas comme redémarrage non voulu.
- Relevé du 01/10 vers 12h05 Paris (Jarvis, 11038 ; `railway logs -d 17c21f30... --lines 5000`, 313 lignes, journal
  complet depuis le démarrage). Recompté de façon indépendante par Claudette sur le même journal, résultat identique.
  - Tours de test de Matteo, de 07:57 à 08:45 UTC : 23 tours sur `/v2/answer/stream`, en 9 conversations (`1049b163`,
    `8a57b932`, `09fc0c29`, `d2afbd9e`, `875be105`, `1ce422e2`, `570a9906`, `caa832c9`, `f572c76f`) ;
  - 0 `error` ; garanties adossés et citations 23/23 ; 0 court-circuit ;
  - 1 secours « brouillon » : `d2afbd9e`, tour 0, à 08:11:45, 120,03 s, 8 outils ;
  - latence hors court-circuit : médiane 9,13 s, p90 27,81 s (rang le plus proche), maximum 120,03 s ;
  - `cout_usd` cumulé 1,1825. C'est l'estimateur des journaux, qui surestime d'après G8.
  - 0 caractère CJK dans les journaux. Ce n'est pas un témoin : le texte des réponses n'y figure pas.
- **Cumul R3 depuis la bascule : 30 tours réels sur 30.** 0 `error` ; 1 secours (3,3 %, seuil 15 %) ; aucun
  redémarrage hors gestes tracés (`17c21f30` = G14.3). Moniteurs externes : non relevés dans ce relevé. **Reste la condition de date :
  le 05/10/2026 à 19h52 Paris.**
- Non établi : la durée de rétention des journaux Railway. Relever les lignes au moins tous les 3 jours.
- **G8 CLOS (01/10).** Capture de la console Mistral par Matteo (11023), du 29/09 00h au 01/10 09h02 heure de Paris :
  - 28 requêtes, toutes de type Completion, 0,13 EUR au total ;
  - les ~300 `GET /v1/models` du contrôle de clé ne sont pas comptées : le contrôle est gratuit ;
  - les 28 requêtes : la conversation `7c713cd7` du 30/09 (16) et les 2 démarrages du 29/09 (`4eab694c` et `2ef8de12`).
    Au démarrage, le v1 fait 4 completions + 2 embeddings sur `api.mistral.ai`, point d'accès NON-UE (journal
    `4eab694c`, 06:55 UTC). C'est un argument de plus pour le lot 3.
  - Écart signalé, sans conclusion : la somme des `cout_usd` des journaux pour `7c713cd7` fait 0,21 USD, au-dessus des
    0,13 EUR que la console compte pour toute la période. Cause non établie.
  - Décomposition non recomptée : 16 + 2 x 6 = 28 suppose que les 2 embeddings de chaque démarrage figurent parmi les
    « Completion » de la console. Avec 4 completions seulement par démarrage, on arrive à 24.
- Surveillance en place :
  - moniteur 1 : `"v2":{"ok":true,` sur `/health`, contrôle positif fait ;
  - moniteur 2 : `"mistral_cle":{"actif":true,"ok":true,` ;
  - canary GitHub (empreintes v1 + v2).

## Reprise au 29/09/2026, matin (lot 2 : v2 EN PROD depuis le 28/09 au soir ; état intermédiaire, voir l'entrée de 9h15 au-dessus)

Gestes faits le 28/09 (détail, témoins et retours arrière : `docs/prod/GESTES-lot2.md`) :
- A (go 10978, 10982) :
  - G1 : 3 fichiers sur le volume, empreintes relues ;
  - G2 : premier essai en écart (une variable Railway = un build de main, pas une relance de l'image), retour arrière ; G2+G4 fusionnés ;
  - G4 : merge #206 `1e4e455`, déploiement Railway `52beac4c`, v1 inchangé + v2 = R1 ; rollback prêt vers `2dc97da8` (`scripts/prod/rollback_railway.py`) ;
  - G5 : flux de 190 s tenu à travers Railway.
- B (go 10986) :
  - G6 : variables de preview ;
  - G7 : fumée, R2 tenue, 0,6991 USD. Traces : `results/prod/fumee_2026-09-28.json`, `registre_couts_G7_2026-09-28.json`, `captures/`.
- C (go 10989) :
  - front #53 mergé en `--squash` `8085bfa` ;
  - bascule : `ORIENTIA_BACKEND_VERSION=v2` en Production Vercel, déploiement `dpl_apJWnstUybvfqX9zbyQ9RfmeoBAx` ;
  - verify-kit prod vert (en-tête `x-orientia-backend: v2`, étape affichée par le loader), tour de vérif 0,035 USD.
  - Retour arrière : `vercel rollback dpl_93NNCkGajzrfzAwSWmnXqEWJsMFj`, puis `vercel env rm ORIENTIA_BACKEND_VERSION production`.
- Mesuré en route : l'intégration Vercel « railway » (`icfg_UjL4vgimnLslhLyqRD7bGHCl`) recopie 35 variables de Railway dans Vercel. Qu'un retrait se propage n'est pas mesuré : à établir avant G14.
- Restent :
  - G8 : gratuité de `GET /v1/models`, console Mistral ;
  - G3 : Wait for CI + 11 chemins surveillés ;
  - C2 : cette PR de docs, dont le merge est le témoin de G3 ;
  - le moniteur externe ;
  - l'ouverture de la fenêtre R3 ;
  - G14.

## Reprise au 28/09/2026, soir (lot 2 : tout ce qui ne touche pas la prod est livré ; STOP avant le premier geste)

Go 10973. Compte rendu : `docs/prod/mesures/lot2_hors_prod_2026-09-28.md` ; gestes restants, dans l'ordre, avec témoin et
retour arrière : `docs/prod/GESTES-lot2.md` (G1 volume, G2 variables, ... G11 bascule).
- PR back #206 (brouillon, **ne pas merger avant G1 et G2** : le build GitHub est désormais vert et déploierait une image
  sans `formations.json`, mesuré sur l'environnement de PR Railway) ; PR front #53 (brouillon).
- Mesures : suite back 3 851 réussis réseau coupé ; build Docker d'un clone propre vert ; conteneur v1 + v2 aux
  empreintes R1, RSS 1,06 Go ; front 216 Vitest, 8 E2E, verify-kit vert ; flux de 190 s tenu sur Vercel.
- Contrôle de clé Mistral écrit mais désactivé (gratuité non établie, G8).
- Local front : ne jamais lancer `pnpm <script>` (pnpm 11 réécrit `pnpm-workspace.yaml`), binaires directs.

## Reprise au 28/09/2026, fin d'après-midi (lot 1 : ménage fait, rien sur la prod)

Go 10967 (« go reco » sur C1 à C12). Compte rendu mesuré : `docs/prod/mesures/lot1_menage_2026-09-28.md`.
- Branches : 27 étiquettes `archive/*` poussées (contrôle `ls-remote` = 27), 8 PR fermées, 193 refs supprimées sous
  condition de sha ; restent `main`, `docs/contrat-prod-v2` (#203), `chore/lot1-menage`.
- Tests hors ligne par défaut (`ORIENTIA_TESTS_RESEAU=1` pour le réseau) : réseau coupé, avant 9 échecs en 17 min,
  après 0 échec, 3 818 réussis en 68 s ; levier `ORIENTIA_SABOTAGE_HORS_LIGNE` rouge.
- Canary : `/health` + empreintes (`docs/prod/empreintes_attendues.json`), rouge sans armement ; contrôle positif GitHub
  (issue #204 ouverte puis fermée). Armé dès son merge (écart au contrat, à valider). Ne voit pas une clé Mistral
  rejetée : contrôle gratuit proposé pour le lot 2.
- `docs/` et racine rangés dans `docs/archive/` (95 `git mv`), `CLAUDE.md` réécrit, clé Langfuse retirée du README,
  `DEPLOY_LOT1_RUN_ME.sh` supprimé. Front : `.env-prod-debug` et 21 captures supprimés, 3 scripts en PR #52.
- `src_v2_sha` inchangé (`e7a56e1904ce`). Merges (#203, lot 1, front #52) : sur go Matteo, tête vérifiée. Puis STOP
  avant le lot 2.

## Reprise au 28/09/2026 (mise en prod propre de la v2, phase A : contrat livré, rien sur la prod)

1. Ordre 2026-09-28-1525 (3 lots sur go Matteo : 1 ménage, 2 v2 en prod, 3 retrait du v1). Contrat :
   `docs/prod/CONTRAT-prod.md`, interface `docs/prod/CONTRAT-interface-v2.md` et `vecteurs_sse_v2.json`, mesures dans
   `docs/prod/mesures/`. Branche `docs/contrat-prod-v2`. Le dépôt `matjussu/OrientAI` était PUBLIC (`gh repo view`,
   28/09) : repassé en privé par Jarvis sur go de Matteo (10964), historique scanné (gitleaks : une clé Langfuse
   locale dans `infra/langfuse/README.md`, à retirer au lot 1).
2. Mesures clés :
   - build Railway rouge : `COPY data/processed/formations.json` introuvable (fichier ignoré par git) ; prod = image
     du 10/09 poussée par `railway up`, v1 `601adcee86b9` ;
   - le v2 n'a pas de route, et l'image n'a ni la base C (61 Mo), ni les prompts (`docs/` exclu), ni `data/procedures/` ;
   - `src_v2_sha` de main = celui des 12 manifestes de l'étape 5 (`e7a56e1904ce`) : c'est le critère R1 ;
   - front : client coupé à 60 s en silence, message vide enregistré sur un `done` sans texte, identifiant de
     conversation jamais envoyé ;
   - canary GitHub vert et non armé (0 secret) ; `tests/test_golden_ci.py` appelle Mistral dès la collecte, hors
     `OFFLINE_JUDGE_TESTS`.
3. Suite : contrat-ready envoyé à Jarvis ; 13 choix pour Matteo (contrat, section 12). Rien à lancer sans go.

## Reprise au 27/09/2026, soir (étape 5 : la conversation, livrée, mesurée, validée et mergée)

1. Code : version `v2e5` = `v2e6`, plus :
   - le prompt v3 (`b891c4ecff1b`, une ligne : règle 3 alignée sur le contrat) ;
   - le schéma de profil de l'étape 5 (`zone_visee`, « seconde », descriptions de commune et de mobilité) ;
   - la mise à jour partielle du profil ;
   - la mémoire de conversation côté serveur (`src/v2/conversations.py`, 2 h d'inactivité, rien sur disque).

   Le tout est derrière le drapeau de version : le catalogue de `v2e6` est égal à celui de main (test par empreinte).
   Branche `feat/cerveau-etape5`, code 37e740c, joué aux bancs en 3d8bf1b et 459de55. Contrat v1.1 (choix 10922,
   décision 10937).
2. Rapport : `results/multiversion/2026-09-27_v2e5/RAPPORT.md`. Pas de juge (10922).
   - Gate G5 (12 conversations, 45 tours, écrit avant le code), avant puis après :
     - P1 réponse d'abord 43 → 44/45 ;
     - P2 liste sans lieu 0/7 ;
     - P3 redemandes 0 (relecture de Jarvis) ;
     - **P4 profil 84,3 → 94,1 %, non tenu** (seuil 95 %) ;
     - P5 usage du profil 84 → 100 % ;
     - P6 continuité 33/33 ;
     - secours 8 → 3.
   - Gate F : fiches 97,1 %, clarification 5/5, multi-tour 7/8, adossés 407/407.
   - **Règle 3 sur les tours ciblés : 3/5, non tenue.** E11 et E20 chiffrent encore une liste nationale non demandée.
   - Garde-fous 1 à 3 (erreurs, note, refus) **non mesurés**, reportés au chantier vitesse.
3. Budget du tag : 8,4150 USD sur 13,00 (registre `results/multiversion/2026-09-27_v2e5/budget.json`).
4. Pièges nouveaux :
   - ranger les traces d'une fumée dans son dossier (`palier0/`) avant le palier suivant, sinon le lanceur saute les
     conversations déjà jouées ;
   - `gate_g5 --limite` pour mesurer une fumée, sinon les conversations non jouées comptent en panne ;
   - la sonde coûte environ 0,08 USD, pas 0,02 ;
   - la mise en prod doit transmettre un identifiant de conversation (rapport, section 6).
5. Où on en est :
   - étape prise telle quelle par Matteo (10937), P4 publié non tenu ;
   - **validée et mergée** (Matteo, 10941, « on valide et on merge ») : #201, merge e592279, tête 48045af vérifiée par
     Jarvis ; branches de l'étape supprimées.
6. Suite décidée (10905, 10914, 10941) :
   - **prochain chantier, demain (28/09)** : mise en prod de toute la v2 en une fois, avec la réparation du build
     Railway (dette de la section 5), par un ordre séparé. La section 6 du rapport de l'étape 5 liste ce que l'étape
     change pour la prod ;
   - chantier vitesse **repoussé** (10914), à ne pas ouvrir sans décision de Matteo. Il rejouera les bancs complets et
     le juge (garde-fous 1 à 3 de l'étape 5).

## Reprise au 27/09/2026, midi (étape 6 : procédures sourcées, livrée, mesurée, validée et mergée)

1. Code : version `v2e6` (prompt v2 `7df9873cc206`, outil `chercher_connaissance` sur `data/procedures/`, 91 sources et
   306 sections verbatim, recherche mixte index « page » seuil 0,82, contrôles C1 à C3, rendu des citations), branche
   `feat/cerveau-etape6`, code joué aux bancs b3c207a (E29 et E30 du lot 0 sur 29f44f1). Contrat v1.10, dont la
   PR docs #198 porte la v1.
2. Rapport : `results/multiversion/2026-09-27_v2e6/RAPPORT.md`.
   - Règle de décision, sur le brut : P1 couverture des 34 tours de procédure 3,82 (seuil 4,00, départ 3,68) non
     tenu ; P2 1 erreur (≤ 4) tenu ; P3 gate G6 non tenu (G2 81,5 %) ; garde-fous note 3,90 (seuil 3,93), refus 11
     (plafond 8) et citations (E17.0) non tenus ; l'étape n'est pas déclarée meilleure que le lot C, Matteo tranche.
   - 10 secours au vertical (appels coupés à l'échéance, API lente ce matin-là), 8 des 11 refus. Sans les secours des
     deux côtés : couverture de procédure 4,26 contre 3,67 (lecture annexe).
   - Lot 0, 40 tours de procédure : couverture 3,77 contre 2,88, refus 3 contre 14.
   - Renvois de procédure divisés par deux environ (vertical 12/29 contre 28/33).
   - Les 4 erreurs de fait sont des phrases sans citation, dont 2 après un « rien trouvé » du corpus. Relecture de
     Jarvis contre la source : juge juste sur V-SAN-07.0 et V-SAN-01.1 ; E21.0 et L26.0 hors périmètre, non relus
     (10889). Recompte de Jarvis identique (garde-fou 1 non recompté de son côté).
3. Juge : un passage de 159 verdicts (go 10901) ; tout rejugement demande un nouveau go de Matteo. Relecture des
   erreurs de procédure contre la source : faite par Jarvis (colonne « après relecture » du rapport, section 3).
4. Budget du tag : 15,2069 USD sur 17,50 (registre `results/multiversion/2026-09-27_v2e6/budget.json`).
5. Pièges nouveaux :
   - la suite complète se lance avec `OFFLINE_JUDGE_TESTS=1`, sinon `tests/test_judge_faithfulness.py` fait de vrais
     appels Haiku ;
   - `juger preparer` sur un tag qui contient un banc sans tâche (g6) : corrigé en 81f34a6 ;
   - le juge d'un lot 0 partiel se prépare dans un sous-tag (`2026-09-27_v2e6/juge`) avec des copies filtrées des bancs,
     gelées par sha (`GEL_JUGE.json`).
6. Où on en est :
   - étape 6 **validée par Matteo** (10903, « Ok parfait je valide et on merge ») alors que la règle de la section 8
     n'est pas tenue sur le brut (contrat 6 ter.20) ;
   - #199 mergée en 76ab752 (tête 1aa6c98 vérifiée par Jarvis), #198 mergée par elle (5031719) ; branches supprimées.
7. Suite décidée par Matteo (10905), dans cet ordre :
   1. **vitesse** (hébergeur, modèle), quand Matteo est devant son PC ; rien à lancer sans lui ni sans /order ;
   2. **étape 5**, la conversation ;
   3. **mise en prod de toute la v2 en une fois**.

   Le prompt v2.1 reste refusé (10889 : pas d'effort sur ce qu'on ne couvre pas).

## Reprise au 26/09/2026, nuit (lot C : panne, vitesse, ex æquo, livré et mesuré)

1. Code : version `v2c` (échéance de 120 s par message, pas de nouvel essai après un dépassement, réponse de secours
   écrite par le code ; ex æquo au meilleur score montrés jusqu'à 25 ; lexique d'absence élargi ; libellés d'insertion),
   branche `feat/cerveau-lotC`, code joué aux bancs e19fcdf. Contrat v1.2 (décisions de Matteo 10846, juge 10856).
2. Rapport : `results/multiversion/2026-09-26_v2c/RAPPORT.md`.
   - 0 panne sur 146 tours ; latence maximale 120,4 s (étape 4 : 240,9 s et des pannes de 380 à 402 s).
   - PASS de Lille corrigé : les 13 options sont lues (V-SAN-02 : note 3,0 → 4,75).
   - Critère principal, secours compris : 5/59 (4 erreurs + 1 secours vide), plancher tenu à la limite ; sur les
     mêmes 55 tours sans secours, 4 erreurs contre 1 à l'étape 4 (erreurs différentes, bruit d'un passage supposé).
   - Garde-fous non tenus : note 3,93 (seuil 4,13), refus 8 (plafond 5). Cause : 13 secours sur 144, dont 5 vides,
     que le juge lit comme des refus. Sans les secours, sur les 72 tours jugés des deux côtés : note 4,08 contre 4,13, refus
     3 contre 3.
   - Les secours viennent d'une traîne de lenteur de l'API ce soir-là : 38 appels sur 251 au-delà de 15 s par millier
     de jetons au vertical, contre 5 sur 253 à l'étape 4, pour une médiane plus rapide. À vitesse égale, le code n'est
     pas plus lent (p90 43,8 s contre 56,5 s sur les mêmes tours).
3. Juge : un passage de 79 verdicts (go 10856, option A : juger ce passage tel quel) ; tout rejugement demande un
   nouveau go de Matteo.
4. Budget du tag : 10,01 USD sur 13,5 (registre `results/multiversion/2026-09-26_v2c/budget.json`), plus 0,023 USD de
   sonde hors registre.
5. Pièges nouveaux :
   - la sonde de vitesse ne mesure que la médiane : une traîne de l'API passe inaperçue (dette ci-dessous) ;
   - `gate_f --fichier` attend un chemin relatif au dossier du tag ;
   - le lanceur reprend les conversations déjà jouées d'un fichier : ranger les traces d'un palier dans son dossier
     avant le suivant ;
   - un appel coupé n'a pas de jetons : il est inscrit dans `trace.appels_coupes`, jamais dans `appels_modele`.
6. Où on en est : PR #196 mergée 71d26e1 (go Matteo 10859), #195 mergée 0cb7023. Suite décidée (10836) : étape 6
   (procédures sourcées, `chercher_connaissance`), contrat d'abord sur /order, puis étape 5. Chantier vitesse (banc de
   modèles ou d'hébergeurs) REPORTÉ par Matteo le 26/09 (10862), à ne pas ouvrir sans sa décision.

## Reprise au 26/09/2026, soir (étape 4 du cerveau : la réponse, livrée et mesurée)

1. Code : version `v2e4` (prompt v1 `145f0dd5a53c` validé par Matteo, vérificateur de libellé et d'absence,
   correctifs d'outils et de boucle, timeout 120 s), branche `feat/cerveau-etape4`, code joué aux bancs `3b8b951`,
   base `54f8aab3110f` (définition « Accès des terminales » corrigée, concordance verte). Contrat v1.4 mergé par
   #193 pour sa v1, amendements 15.1 à 15.6 dans la PR de l'étape 4.
2. Rapport : `results/multiversion/2026-09-26_v2e4/RAPPORT.md`.
   - Erreur de fait, 59 tours hors recouvrement : 2/59 = 3,4 % en comptant la panne, 1/58 jugés (étape 3 : 22,0 %).
     Plancher tenu.
   - Échantillon de 25 conversations : 2/34, contre 0/34 pour ChatGPT + recherche.
   - Gate F vert, clarification 5/5.
   - Garde-fou de la note : 4,13, non tenu (seuil 4,17), à trancher par Matteo.
   - Critère 1 bis : 73,0 % (plancher 85 %).
   - Latence : p90 50,4 s au vertical, 72,2 s au lot 0 (le raisonnement augmente avec le prompt v1).
   - `reasoning_effort` : « none » refusé par l'API, « low » sans effet (raisonnement ×1,24).
3. Juge : un passage de 110 verdicts fait (go 10826) ; tout rejugement demande un nouveau go de Matteo.
4. Budget du tag : 12,92 USD sur 15 (registre `results/multiversion/2026-09-26_v2e4/budget.json`), plus 0,02 USD
   de sonde hors registre.
5. Pièges nouveaux :
   - un « ; » dans une définition de `data/reference/champs_etape_c.csv` décale les colonnes sans erreur (test
     `test_table_des_champs_bien_formee`) ;
   - la vitesse de l'API varie d'un facteur 3 à 4 dans la journée : lire la latence avec `vitesse_sortie` ;
   - l'export et les adossés reconnaissent les variantes du v2 par `mesures.est_v2`.
6. Où on en est :
   - étape 4 **validée par Matteo** (Telegram 10833, « on valide et on merge ») alors que le garde-fou de la note
     n'est pas tenu ;
   - PR #194 mergée (02ea8d5) ;
   - décision écrite en section 12 ter du contrat de l'étape 4, dans la PR docs #195, **pas encore mergée** (go de
     Matteo attendu, relayé par Jarvis).
7. Suite décidée (Matteo, Telegram 10836, 20h07), dans cet ordre :
   1. **C, lot technique** : réponse de secours quand une question dépasse le temps (au lieu d'une panne) ; vitesse
      (raisonnement plus long avec le prompt v1) ; recherche exhaustive des ex æquo (options cachées d'une même
      formation, ex. les 13 PASS de Lille) ;
   2. **B, étape 6** : corpus de procédures sourcées et `chercher_connaissance` ;
   3. **étape 5** : la conversation.
8. Comment reprendre :
   - lire le contrat de l'étape 4 (sections 12 ter et 15), puis le RAPPORT de l'étape 4, sections 3 et 5 : les
     erreurs qui restent et le mode de défaillance ;
   - attendre l'ordre du lot C via `/order` ;
   - commencer par son contrat, écrit avant le code, avec sa règle de décision et son budget ;
   - les dettes de la section 5 ci-dessous portent déjà les mesures de départ du lot C : latence, pannes,
     `trouver_formation`.

## Reprise au 25/09/2026, soir (étape 3 du cerveau : v2 minimal livré et mesuré)

1. Code : `src/v2/` (pipeline, outils, profil, vérificateur, prompt v0), version `v2` du lanceur,
   banc `gatef`, mesures `src/eval/multiversion/gate_f.py`. Branche `feat/cerveau-v2-minimal`, PR à
   merger sur go de Matteo relayé par Jarvis. Code joué aux bancs : `52a0b14`.
2. Rapport : `results/multiversion/2026-09-25_v2/RAPPORT.md`. Gate F rouge par la clarification seule
   (2/5) ; banc vertical contre la prod : erreur de fait 19,0 % contre 31,6 %, refus 2 contre 26, note
   4,27 contre 2,26, critère 1 61,9 % contre 27,9 %, adossés 100 % contre 72,7 % ; latence p90 43,5 s.
   Contre ChatGPT + recherche (34 tours) : 14,7 % contre 0 %, note 4,29 contre 4,67.
3. Prochaine étape (section 13) : 4, la réponse (prompt travaillé, vérificateur réglé), gate = planchers
   de la section 8. Pistes écrites dans le rapport, section 4 et 5 : nommer chaque chiffre par le
   libellé de l'outil, dire qu'un résultat tronqué n'a pas tout lu, pas d'absence affirmée sans la
   recherche qui la prouve, clarification à 2 questions, une définition par notion quand plusieurs
   fiches sont lues (latence, coût).
4. Budget du tag : 10,53 USD sur 15 (registre `results/multiversion/2026-09-25_v2/budget.json`). Juge :
   un passage de 111 verdicts fait ; tout rejugement demande un nouveau go de Matteo.
5. Pièges : GLM 5.3 envoie des paramètres objet en chaîne JSON (décodés par `src/v2/outils.py`) ;
   la clé Mistral est lue seule du `.env` par la version v2 (`_cle_mistral`), aucun autre secret
   chargé ; le juge tourne en `claude -p` par `judge_v2/juge_stdin.sh`, qui refuse une
   `ANTHROPIC_API_KEY` dans l'environnement.

A lire en premier par quiconque reprend le projet (Matteo, Ella, Claudette, Jarvis apres /clear).
Ce fichier dit ce qui est etabli, ce qui est perime, ou vit chaque chose, et par quoi on commence.

## Etat au 23/09/2026 (lire d'abord)

- **Cap** (Matteo, 23/09) : reussir une demo devant des investisseurs dans quelques mois (date non
  fixee), avec des reponses nettement meilleures et un projet techniquement propre. On vend la
  plateforme ; son argument : chaque chiffre est verifiable.
- **Perimetre** : Informatique + Sante (PASS, LAS, IFSI, paramedical, acces medecine), avec les maths
  en porte d'entree. Pas d'Info-com en informatique ; GEII en ingenierie industrielle ; ECG et ecoles
  qui « exigent la spe maths » hors maths.
- **Modele de generation** : Mistral ou open-weights de tout pays, **jamais un modele americain
  proprietaire**. Le juge du banc est un outil interne (Opus autorise). Recherche structuree pour les
  chiffres, recherche semantique pour les textes (decisions de l'ordre 2026-09-23-0817).
- **Etape B reduite** (« ne pas etre trop gourmand », Matteo, 23/09, Telegram 10584) : cout,
  alternance, insertion (B-1), puis sante (B-2). Mis de cote : Parcoursup 2026, specialites, fiches
  Parcoursup, suite d'etudes, insertion ARS regionale (`_orientai-ref/verticale-2026-09/CAHIER-DES-CHARGES-donnee.md` §4).
- **Fait** : lot 0 (banc, section 0), etape A (texte des fiches, section 0 bis), B-1 (section 0 ter),
  B-2 (section 0 quater), C (section 0 quinquies), correctif C (#184). Merge sur main : 0d55da4.
- **Etape C validee par Matteo et mergee** (ordres 2026-09-23-1358 et -1424 ; #183, 98e9b09, qui embarque
  le contrat #182 ; Telegram 10623). Base SQLite derivee du corpus B-2 : 3 945 formations, 172 981 valeurs
  sourcees, gate C 20/20, audit tout vert (section 0 quinquies). Correctif insertion InserSup (#184,
  0d55da4, contrat C v1.4) : base `data/processed/base_etape_c.sqlite` sha `9667b95521c2`, audit 24/24,
  12 sabotages rouges sur leur cible.
- **Etape D jouee, en attente de validation** (ordre 2026-09-23-1515, section 0 sexies) : grille 3 formats x
  3 modeles, 2 generations, juge a l'aveugle. Regle ecrite : on garde A x mistral-medium-2604. Constat hors
  regle a trancher par Matteo : GLM 5.2 fait nettement moins d'erreurs factuelles (-27 pts) a critere 1
  equivalent. **Etat au soir du 23/09** : PR #185 (branche `feat/etape-d-grille`) ouverte, NON mergee,
  verifiee par Jarvis ; worktree `~/projets/OrientIA-etape-d` en place (son data/processed porte des COPIES
  du corpus B-2 et de la base C corrigee, et un .venv) ; presentee a Matteo (Telegram 10652), en attente de
  sa decision sur GLM et de son go de merge ; banc de confirmation Medium contre GLM propose, NON lance.
  Detail en section 4, dettes en section 5.
- **Validation** : Matteo valide chaque etape dans l'explorateur prive de Jarvis (avant/apres, sources
  cliquables, signalements) ; rien n'est merge sans son go.
- **La prod ne bouge pas** : elle sert le lot 1 de juillet (`/health` prompt `601adcee86b9`, corpus
  `2e4276e6155b`). Les corpus A, B-1 et B-2 sont a part, hors git (section 3).

## Reprise au 25/09/2026, après-midi : concordance avec la page publique (Claudette, ordre 2026-09-25-1320)

- **Base C concordante** : chaque chiffre que la page publique affiche (Parcoursup, MonMaster) est montré au modèle
  avec la valeur et le libellé exact de la page ; les doublons open data (propositions envoyées et admis au bilan final,
  parts de bac chez les néo-bacheliers, candidats de phase principale et complémentaire des masters...) sont renommés
  sans ambiguïté et cachés au modèle (colonne `montre_au_modele` de la table `champ`, appliquée par `lire_fiche` et les
  outils). Contrat et rapport : `results/concordance/`.
- **Contrôle 100 %** `python -m src.eval.concordance` : vert, 25 747 chiffres, 0 écart inexpliqué, 0 doublon montré,
  2 témoins qui rougissent. Relevé des pages : `python -m src.collect.releve_pages` (cache `data/raw/pages_publiques/`).
- **Formations absentes de la session 2026** : 355 (135 Parcoursup, 138 apprentissage, 82 masters), marquées
  `fiche_publique_annee_en_cours = absente`, jamais présentées comme actuelles.
- **Rejugement de la référence** (addendum du RAPPORT multi-version) : ChatGPT + recherche passe de 23,5 % à 0 %
  d'erreur de fait (ses 8 erreurs étaient des écarts de définition) ; la prod de 22,8 % à 31,6 % (elle cite des
  chiffres de bilan final sous les noms de la page). L'écart devient mesurable.
- **Après merge** : reconstruire la base de main (`python -m src.collect.base_etape_c`), le cache des pages y est déjà.

## Reprise au 25/09/2026 : étape 1, instrument multi-version et référence figée (Claudette, ordre 2026-09-25-1126)

- **Instrument** : `python -m src.eval.multiversion run|juger|rapport`, versions branchables
  (`src/eval/multiversion/versions/` : `prod`, `chatgpt`, `chatgpt_web` ; le v2 s'y ajoute sans toucher au lanceur).
  Protocole v0.3 : `results/multiversion/PROTOCOLE.md`.
- **Référence figée** (gelée avant jugement, commit 1bd16ef) : `results/multiversion/2026-09-25_reference/`
  (`RAPPORT.md`, `MANIFESTE.json`, exports au format état des lieux dans `export/`). Échantillon de comparaison figé :
  `results/multiversion/echantillon_vertical_25.json` (25 conversations, 34 tours).
- **Mesures** (RAPPORT.md §1) : erreur de fait prod 22,8 % [14,9 ; 33,2] sur 79 tours, 20,6 % sur l'échantillon ;
  ChatGPT + recherche 23,5 % [12,4 ; 40,0] sur l'échantillon. Juge 4 critères : prod 2,24, ChatGPT 4,53. Critère 1 :
  prod 0,23, ChatGPT 0,34 (échantillon). Les erreurs de la prod sont des absences affirmées à tort, celles de ChatGPT
  des chiffres précis décalés.
- **Coûts** : OpenAI 7,07 USD, Mistral 1,94 USD, juge sur l'abonnement (un passage, vertical seulement).
- **Suite** : étape 3 (v2 minimal), mesurée par ce même instrument sur la même base.

## Reprise au 24/09/2026, soir : banc E (modèle de la démo)

Ordre 2026-09-24-1020, branche `feat/banc-confirmation-modeles` (worktree `~/projets/OrientIA-etape-e`). Rapport :
`results/banc_e/RAPPORT.md` ; protocole `results/banc_e/PROTOCOLE.md` v0.3.2.

1. **Décision (règle écrite, g1)** : C x GLM 5.3 (`zai-glm-5-3`, carte courte + `lire_fiche`, consigne d'outil
   explicite). Erreur factuelle jugée avec les fiches 12,7 % contre 75,9 % pour la prod (dE -63,3 pts, IC95
   [-74,7 ; -51,9]), critère 1 0,805 contre 0,817. Pas de g2. Vérifié indépendamment par Jarvis. **GO de Matteo le
   24/09 à 16h48 (Telegram 10697) : C x zai-glm-5-3 = modèle du cerveau v2.** Rien n'est branché en prod.
2. **Rejugement** : 5 lots minimaux `g1_rejugemin_*` préparés, **non joués** sur décision de Matteo (24/09, 16h48).
   Accord du juge dans cette configuration non mesuré (rapport, section 8).
3. **Juge** : transport par stdin obligatoire (lanceur `results/banc_e/judge/traces_lanceur/juge_stdin_v2.sh`) ; la
   lecture par tranches produit des lectures partielles (témoin `8bf2a1383d`). Binaire nvm en chemin absolu : le PATH
   retombe sur `/usr/bin/claude` 2.1.126 pendant les mises à jour automatiques (400 sur Opus 5.5).
4. **Prix publiés** (24/09) : Medium 3.5 1,5 / 7,5 ; GLM 5.2 et 5.3 1,4 / 4,4 ; Small 4 0,15 / 0,6. Coût réel de D :
   23,25 USD (et non 12,9). Banc E : 10,44 USD.
5. **Dettes pour le cerveau, chacune avec sa mesure** :
   - Medium ignore `tool_choice` any/required sur l'API Mistral (0 appel sur 8, `diag_outil/RESUME.md`) : ne jamais
     compter sur le forçage générique ; forcer par nom de fonction si besoin.
   - Débit de GLM 5.2 : 5 à 10 tours/min à 3 fils, 129 erreurs 429 sur 158 tours ; GLM 5.3 : 13 à 14 tours/min,
     0 erreur 429 (manifestes `results/banc_e/runs/*/manifest_g1.json`).
   - Latence de GLM 5.3 en C : 11,6 s médiane par tour (contre 9,5 s pour la prod).
   - Extracteur du critère 1 aveugle aux tableaux : C x GLM 5.2 écarté à l'étape 1 mais passe en comptant les
     tableaux (0,827 contre 0,836).
   - Exposition oracle (attendus + BM25) : borne haute ; la recherche réelle reste à mesurer au lot « cerveau ».
   - Dettes de D toujours ouvertes : manques de la base C (niveau bac+N, autres voies, précision des capacités,
     mention non renseignée, insertion des masters), rattachement d'insertion trop large (doubles licences, psup:28456).

## Reprise au 24/09/2026

Carry-over de Claudette du 23/09 au soir (eod-recap envoye a Jarvis a 20h52), recopie ici le 24/09 : apres
un /clear, la trace la plus fraiche n'etait que dans le journal de Jarvis, pas dans ce fichier.

1. Lire ce fichier sur la branche `feat/etape-d-grille` (worktree `~/projets/OrientIA-etape-d`), pas sur
   main : sur main, D n'existe pas encore. Rapport : `results/donnee_etape_d/RAPPORT.md` ; protocole :
   `PROTOCOLE.md` v0.2.
2. PR #185 ouverte, NON mergee. Merge seulement sur merge-approval relaye par Jarvis
   (`gh pr merge 185 --merge`). Apres le merge : fast-forward du checkout principal, puis retrait annonce
   du worktree `OrientIA-etape-d`. Son `data/processed` ne contient que des COPIES (corpus B-2
   `2e6a93a5cda6`, base C `9667b95521c2`) et son propre `.venv` ; rien a recopier.
3. Decision en attente de Matteo : adopter GLM 5.2 ou garder Medium. Reco : banc de confirmation
   A x Medium contre A x GLM, 2 generations jugees, juge qui VOIT les fiches. Non lance. Ne rien lancer
   sans ordre.
4. Si GLM est retenu : regler les 429 (1 fil a suffi en g1) et le prix de GLM, non publie, suppose
   1 / 4 USD par million de tokens.
5. Dettes pour le cerveau (section 5) : extracteur du critere 1 aveugle aux tableaux ; Medium sans appel
   d'outil ; manques de la base C (niveau bac+N, autres voies, precision des capacites, mention non
   renseignee, insertion des masters) ; rattachement d'insertion trop large (doubles licences,
   psup:28456).
6. Pieges d'outillage : le juge tourne en `claude -p` (l'agent `juge-aveugle` n'est charge qu'au
   demarrage d'une session). Le lanceur refuse de demarrer si `ANTHROPIC_API_KEY` est presente. Ne jamais
   sourcer le `.env` d'OrientIA dans ce shell, il contient une cle. La generation Mistral, elle, a besoin
   du `.env` (`set -a ; . ../OrientIA/.env`).
7. Checkout principal `~/projets/OrientIA` : main `0d55da4`, pas de `.venv`, `DEPLOY_LOT1_RUN_ME.sh` non
   suivi (dette connue, ne pas y toucher).

## 0. Lot 0 livre et merge le 23/09/2026 (Claudette, ordre 2026-09-23-0817, #177, 89e0f27)

Le banc est versionne dans `src/eval/battery/` (README dans ce dossier). Une commande :
`python -m src.eval.battery bench --tag <nom> --systems local,mistral_large_norag`. Chaque passage
ecrit `results/battery/<tag>/` avec un manifeste (commit, sha de la batterie et du corpus, modeles,
couts). Les scripts de ce dossier (`run_battery.py`, `judge.py`, `aggregate.py`, `spike_agent.py`,
`smoke.py`, `battery.json`) y ont ete deplaces ; les runs bruts du 05/09 restent ici, dans `runs/`.

Mesures du 23/09 (traces : `results/battery/2026-09-23_lot0/REPORT.md` et `manifest.json`) :

| systeme | moy. 4 criteres | refus | err. fact. (juge) | chiffres adosses a une fiche (temoin de hasard) |
|---|---|---|---|---|
| local (prod) | 1,99 | 33 % | 24 % | 58 % (33 %) sur 438 chiffres |
| mistral-large-2512 sans fiche | 3,20 | 0 % | 94 % | 0 % par construction, 805 chiffres |

- **local = la prod** : empreinte de provenance identique a `/health` le 23/09 a 06:49Z (prompt
  `601adcee86b9`, corpus `2e4276e6155b`, index `8c91dfcf5323`, modeles epingles).
- **Delta local contre 05/09 (2,04) : -0,06, du bruit.** Tours apparies : IC95 [-0,14 ; +0,03],
  59 tours sur 67 a 0,25 pres alors que 66 reponses sur 67 ont change (temperature 0,3). Le drapeau
  `erreur_factuelle` du juge est instable d'un passage a l'autre (11 puis 16 tours, 7 en commun) :
  ne pas conclure sur l'ecart d'un seul passage.
- **Mistral Large sans donnees** : mieux note que le produit servi (3,20) mais le juge releve une
  erreur factuelle sur 94 % des tours, et aucun chiffre n'est montrable. Ses reponses font 604 mots
  en mediane (le prompt en demande 250 a 450) : plus de faits exposes au juge.
- **Controle des chiffres (nouveau)** : part des chiffres cites presents dans une fiche que le
  systeme a exposee, comparaison typee (%, EUR, places), toujours publiee avec son temoin de hasard.
  Sur les runs du 05/09 : local 61 % (32 %), claude_ctx 80 % (30 %), agent_sonnet 42 % (7 %),
  agent_mistral 63 % (15 %), GPT et Sonnet sans fiche 0 % (`results/battery/2026-09-05_runs-jarvis/`).
- **Juge** : les 8 verdicts manquants du 05/09 etaient des JSON tronques (plafond de 1 200 tokens) ;
  corrige a 4 000.

Set de pertinence (`scripts/relevance_set/`, `STATE.md` y dit tout) :
- **`eval_retrieval.py` vit dans `scripts/relevance_set/eval_retrieval.py`**. Il venait du WIP `c7402d3`
  et n'etait pas sur main avant ce lot : le RAPPORT le citait sans chemin.
- La cle d'identite est corrigee (position dans `formations.json`, sha du corpus verifie). Le bug
  touchait les modes dense ET bm25 du miner. Les 1 172 references des 135 labels migrent, 0 perdue.
- **recall@10 = 0,419 en raw, 0,616 en serving** (recall@5 : 0,314 et 0,547), sur 86 questions
  scorables. **Ce sont des bornes basses** : 49 % du pool re-mine n'a jamais ete juge. L'ancienne cle
  aurait rendu 0,198 en raw, et non 0 comme l'ecrivait le RAPPORT l.112.
- **Pas de recall sur golden_qa** : ses 676 entrees n'ont aucune verite terrain de pertinence
  (question et reponse, aucun identifiant de fiche). Erreur du RAPPORT du 05/09 (l.112 et 176).

Dette laissee au lot retrieval : le RRF de la prod reste casse (`_orig_index` absent cote dense,
RAPPORT l.107). Le lot 0 ne l'a pas corrige, pour que `local` reste le code servi.

## 0 bis. Donnee verticale, etape A livree et mergee le 23/09/2026 (Claudette, ordre 2026-09-23-0958, #178, 7aeed78)

Rapport complet, chiffres et traces : `results/donnee_etape_a/RAPPORT.md`. ADR-063.

- Nouveau corpus **a part** : `data/processed/formations_etape_a.json` (hors git), sha256
  `9eae9c25108b`, 53 281 fiches dont 14 252 Parcoursup (13 011 avant). La reference de la prod
  (`2e4276e6155b`) est intacte. Rejouer : `python -m src.collect.sources_officielles --telecharger`
  puis `python -m src.collect.corpus_etape_a --reference <formations.json de la prod>`.
- Texte Parcoursup (`src/rag/texte_parcoursup.py`, appele par `fiche_to_text`) : 0 defaut sur les 10
  controles (`python -m src.eval.donnee.controles`) contre 12 996 fiches en defaut avant.
- Banc vertical : chiffres attendus presents dans le texte de leur fiche 317/341 -> 336/341
  (temoin 6 %) ; audit de 50 fiches contre l'API officielle : 0 ecart non explique.
- **Piege** : le texte est 4 fois plus long (bloc de definitions commun). Ne pas re-embedder
  avec ce texte sans mesurer le recall.
- Dette restante : texte MonMaster sans capacite d'accueil (5 chiffres du banc) ; 53 domaines hors
  verticale non revus ; developpe des voies de CPGE a verifier ; RRF prod toujours casse.

## 0 ter. Donnee verticale, etape B-1 livree et mergee le 23/09/2026 (Claudette, ordre 2026-09-23-1044)

Rapport, chiffres et traces : `results/donnee_etape_b/RAPPORT.md`. Forme des champs :
`results/donnee_etape_b/CONTRACT.md` (v1.2 pour B-1). ADR-064. **Validee par Matteo dans
l'explorateur et mergee** (#179, 7629780).

- Corpus a part : `data/processed/formations_etape_b1.json` (hors git), sha256 `9863d2b40d3f`,
  53 807 fiches (+526 formations en apprentissage). C'est la reference avant/apres de B-2.
- Champs `cout`, `alternance`, `insertion`, enveloppe commune, toujours presents, « non disponible »
  avec raison. Sur les 2 395 fiches Parcoursup des 3 domaines : cout disponible 2 099, alternance
  existante 170, insertion propre a la formation 219 (l'ancienne insertion discipline x region, 482
  fiches, n'est plus ecrite).
- **Cout de l'apprentissage** (v1.2, ajout valide par Matteo) : gratuit pour l'apprenti sur les 526
  fiches d'apprentissage, source Code du travail article L6211-1 (« La formation est gratuite pour
  l'apprenti et pour son representant legal. »). Second temoin en ligne (code.travail.gouv.fr) ajoute
  en B-2. IFSI : droits en reserve, deux sources officielles se contredisent.
- Alternance : listes regroupees par etablissement, resumees au-dela de 5, CFA partenaires nommes.
  Insertion des LAS : « non disponible » (valide par Matteo : pour un candidat PASS/LAS, le chiffre
  qui compte est le passage en MMOPK, traite en B-2).
- Controles 0 defaut, banc 336/341 inchange, audit independant 0 ecart sur 50 fiches + 107 ciblees,
  sabotages tous rouges ; verification de Jarvis 127/127 contre les sources publiques.

## 0 quater. Donnee verticale, etape B-2 (sante) livree et mergee le 23/09/2026 (Claudette, ordre 2026-09-23-1252)

Rapport, chiffres et traces : `results/donnee_etape_b2/RAPPORT.md`. Forme des champs :
`results/donnee_etape_b/CONTRACT.md` v1.3.1 (sections 10 et 10 bis). ADR-065. Validee par Matteo
(Telegram 10605) et mergee (#180, a0ee8a6).

- Corpus a part : `data/processed/formations_etape_b2.json` (hors git), sha256 `2e6a93a5cda6`,
  53 808 fiches (B-1 + la fiche concept `reforme_sante_2027`). B-1 n'est pas reecrit.
- Les 800 fiches PASS (287) et LAS (513) portent `sante`, quatre sous-champs, chacun avec sa portee
  (`nationale` | `universite`) :
  - passage national (SIES, Note Flash n°31, novembre 2025, session 2024) : 800/800. PASS 47,5 %,
    LAS 25,7 % d'admis en MMOPK en 1 ou 2 ans, par filiere, en 1 an, en 2 ans ;
  - places MMOPK publiees par l'universite : 216 fiches, 9 universites sur 10 du panel (les 10 qui
    recoivent le plus de voeux PASS + LAS, 59,4 % des voeux) ;
  - taux de passage publie par l'universite : **0**, aucune du panel n'en publie (2 chiffres ecartes :
    Montpellier minimum theorique 2021, Paris Cite repartition des admis) ;
  - reforme 2027 : fiche concept, annonce du 17/04/2026, **aucun decret ni arrete au Journal officiel
    au 23/09/2026** (recherche Legifrance avec temoin positif).
- Texte lu par le modele : chiffre national d'abord, portee dite dans chaque proposition qui porte un
  taux ; un controle rougit sinon.
- Verification : 49 tests B-2, 8 controles sante qui rougissent sur levier, audit vert sur 171 valeurs
  de capacites et 8 lignes SIES (5 sabotages rouges), banc 336/341 inchange ; Jarvis : 89 valeurs
  relues a la main, 0 ecart.
- **Points ouverts** (RAPPORT, fin) :
  - Aix-Marseille : rentree 2024 seulement (derniere deliberation trouvee) ;
  - Toulouse : libelle « 2025/2026 » ambigu ;
  - Paris-Saclay : non disponible (rien de chiffre sur ses pages, deliberations en HTTP 403) ;
  - Nantes (scan) et Lyon 1 (couche texte corrompue) : relus a l'image, audit NON MESURE ;
  - rafraichir le panel a chaque publication de rentree (kine de Bordeaux en 2025/2026) et la fiche
    reforme des qu'un texte parait.
- **Une commande rejoue toute la donnee** : `python -m src.collect.pipeline_donnee` (controle des 22
  empreintes, puis A, B-1, B-2). Bruts verrouilles dans `data/reference/sources_officielles.json`.

## 0 quinquies. Donnee verticale, etape C (base structuree) construite le 23/09/2026 (Claudette, ordres 2026-09-23-1358 et -1424)

Contrat v1.3.1 : `results/donnee_etape_c/CONTRACT.md` (decisions de Matteo Q1-Q6 « go reco pour tout »,
Telegram 10619). ADR-066. Rapport : `results/donnee_etape_c/RAPPORT.md`.

- Une commande : `python -m src.collect.base_etape_c` (etape 5 de `pipeline_donnee`). Sorties hors git :
  `data/processed/base_etape_c.sqlite`, son manifeste (copie dans `results/donnee_etape_c/manifest_base.json`),
  l'export de l'explorateur (13,8 Mo) et un CSV pour tableur.
- Contenu : 3 465 formations post-bac (table de domaines A, maths par M01-M03, 5 fiches ENS arts et design
  exclues par regle comptee) + 480 masters info et maths (MonMaster 2025, nouveau brut verrouille) ;
  172 981 valeurs, chacune avec source, millesime, identifiant de ligne source et portee ; « non disponible »
  porte sa raison (contraintes CHECK). Chiffres lus dans le corpus (Q6 = B), coordonnees dans les bruts.
- Interrogation : `src/base_c/outils.py`, fonctions a filtres fermes (chercher_formations, chercher_masters,
  lire_fiche, trouver_commune, lister_valeurs) ; `*_min` inclusif, `*_max` strict, distance a vol d'oiseau.
- Gate C (20 requetes de Jarvis, sha `227a2c9bfaf6`) : 20/20, 69 valeurs a l'egalite stricte ;
  `python -m src.eval.gate_c --requetes <fichier>`. Temoins : perimetre de l'explorateur 16/20, valeur sabotee 19/20.
- Audit : `python -m src.eval.audit_base_c` (100 % des valeurs contre le corpus et contre les bruts, dans
  les deux sens) et `--sabotages` (8 leviers `ORIENTIA_SABOTAGE_C`, chacun rouge sur son controle).
- A savoir : 4 formations ont leur GPS officiel a plus de 40 km de leur commune (psup:35500, PASS de Rennes,
  GPS pres de Vannes : hypothese site / siege non etablie) ; 18 masters sans coordonnees ; l'historique
  2023-2024 n'existe que pour les 11 champs que le corpus porte.
- **Correctif du 23/09 (`fix/base-c-insertion`, contrat C v1.4)** : la base mergee (sha `3e9dfaff7e8b`) avait
  perdu tous les indicateurs InserSup (0 taux sur 108 lignes, lus sous les noms InserJeunes) ; l'audit ne
  lisait pas `insertion_ligne`. Corrige : chaque indicateur officiel a sa colonne, une cle sans colonne arrete
  la construction, l'audit compare les tables annexes et controle l'inventaire des tables (24/24, 12
  sabotages rouges sur leur cible ; rejoue sur l'ancienne base, le controle d'insertion rougit avec 947
  ecarts). Nouvelle base : sha `9667b95521c2`, empreinte `6dfa2e8d684d`, gate C 20/20.

## 0 sexies. Etape D, format de fiche x modele, jouee le 23/09/2026 (Claudette, ordre 2026-09-23-1515)

Protocole : `results/donnee_etape_d/PROTOCOLE.md` v0.2 (ecrit avant tout appel payant). Rapport :
`results/donnee_etape_d/RAPPORT.md`. Une commande rejoue l'analyse : `python -m src.eval.rapport_d`.

- Grille : formats A (texte actuel), B (carte structuree depuis la base C), C (carte courte + outil
  `lire_fiche`) x Medium 3.5, Large 3, GLM 5.2 (`zai-glm-5-2`), 2 generations, memes 8 fiches exposees par
  conversation (borne haute a recuperation correcte). Juge : Opus 5.5 effort low a l'aveugle, 711 verdicts,
  144 rejuges (accord 82 % sur l'erreur factuelle, kappa 0,63). Cout 13,0 USD.
- **Critere 1** (chiffres attendus cites justes sur 323) : R = A x Medium 0,810 (temoin 0,068) ; aucune
  combinaison au-dessus hors du bruit. **Decision selon la regle : on garde A x Medium.**
- **Constat hors regle** : A x GLM 0,783 (dans le bruit) mais erreur factuelle 16,5 % contre 43,0 %
  (dE -26,6 pts [-37,2 ; -15,6]) et note moyenne 3,89 contre 3,50. A trancher par Matteo ; banc de
  confirmation propose, non lance.
- **Pour le cerveau** : Medium 3.5 n'appelle pas l'outil, meme force, avec ce prompt et 8 cartes ; Large 3
  sait mais ne le fait pas en auto ; GLM l'appelle de lui-meme (33 % des tours, 0 erreur).
- Format B : n'aide pas (critere 1 plus bas pour les 3 modeles). Carte courte seule : -15 a -18 pts.

## 1. Ce qui est etabli (mesure dans la nuit du 4 au 5 septembre 2026)

Source : `RAPPORT.md` (ce dossier, chaque chiffre cite fichier et ligne), version lisible :
https://claude.ai/code/artifact/4046b246-e9db-412a-b16f-0e200a2819b2

- Le produit servi (Mistral medium + RAG, mode strict v4) fait **2,04/5** sur une batterie neuve de
  60 conversations lyceens et etudiants, juge Opus 5 aveugle. GPT-5.5 sans aucune fiche : 4,28.
  Sonnet 5 sans fiche : 3,98. Sonnet 5 avec les fiches que le pipeline sert : 3,64.
- **Les fiches retrouvees n'apportent rien**, meme a un bon modele (3,35 avec vs 3,47 sans, critere
  references). Le retrieval a une contribution nulle ou negative.
- **Le mode strict detruit** ce qui reste (40 % de refus, 2 puces, 90 mots) mais c'etait le seul
  garde-fou : Mistral medium libere passe a 3,28 avec **62 % d'erreurs factuelles**.
- **Le lookup structure** (spike `spike_agent.py`) retrouve ce que le RAG rate (LAS Psycho Bordeaux,
  Licence Info Toulouse III) ; agent Sonnet 4,01, egal a Sonnet seul en moyenne : un juge LLM ne
  voit pas la valeur du corpus, seul un controle deterministe des chiffres la verra (lot 0).
- Contre-juge GPT-5.5 (30 tours x 4 systemes, partiel par credits OpenAI) : meme ordre, pas
  d'auto-preference Opus.

Causes par maillon (section 4 du rapport) : textualisation qui dit faux sur 13 011 fiches et tait le
type de formation, 0 cout, 12 831 sans ville, session 2025 servie en 09/2026 ; embedding qui ne
discrimine pas (3,2 % d'ecart rang 1 / rang 100), hybride BM25 mort, 5 fiches lues sur 10-12,
requete = message courant seul ; generation strict v4, corpus_check qui rend faux en dur, streaming
sans post-traitement ; evaluation sans humain depuis le 22/04, bancs incompatibles, recall@5 jamais
mesure.

## 2. Ce qui est perime (ne plus s'appuyer dessus sans le relire a la lumiere du rapport)

| Document | Pourquoi perime |
|---|---|
| `CLAUDE.md` racine (statut 16/04, matrice 7 systemes, "V2 RAFT") | decrit l'etat d'avril ; la banniere en tete renvoie ici. Reecriture prevue au palier 3 du menage |
| `docs/STRATEGIE_VISION_2026-04-16.md` | roadmap V2 (agentic + RAFT) non executee ; remplacee par les lots 0-5 |
| `docs/SESSION_HANDOFF.md` | etat operationnel d'avant l'ete |
| Roadmap H0/H1/H2 de l'audit du 15/07 et l'ordre H1 lot 2 (set de pertinence, commit `c7402d3` WIP) | remplaces par les lots 0-5 ; le set de pertinence 135/387 reste reutilisable dans le lot 0 |
| Gel du 11/06 (groundedness 0,949, "hallucinations 54 -> 10") | mesure sur les affirmations seulement, correction de rubrique incluse, pas un etat du produit |
| Bancs `results/_archive_pre_2026-06/`, `run1..run10`, `run_F_robust` | historiques, non comparables entre eux ni avec la batterie 2026-09-05 |
| `LLM_Final.md`, README (corpus "47k") | chiffres perimes, corpus reel 52 040 |

Ce qui reste valide : le corpus (52 040 fiches, muet mais reel), l'infra (pipeline, 3 485 tests au 23/09,
Langfuse), le controle deterministe des chiffres du lot 1 de juillet (`src/eval/`), le banc gratuit de
676 questions embarquees (`golden_qa.index`, mais sans verite terrain de pertinence : cf section 0), la note de vision fondateur du 16/07 (vault) pour le
cap produit.

## 3. Ou vit chaque chose

- **Rapport technique et traces** : ce dossier sur `main` (merge 05/09). Runs bruts dans `runs/`,
  jugements dans `AGGREGATE_*.md`, 11 rapports de scouts dans `scouts/`. Batterie et scripts
  deplaces le 23/09 dans `src/eval/battery/` (section 0).
- **Branche d'experimentation** `jarvis/analyse-2026-09-05` : meme contenu, posee sur le WIP
  `c7402d3` de Claudette. Ne pas merger (elle porte le WIP), on peut la supprimer une fois ce dossier
  sur main.
- **Corpus de la donnee verticale** (`data/processed/`, hors git, regenerables par
  `python -m src.collect.pipeline_donnee`) :
  - `formations.json` : prod, sha256 `2e4276e6155b`, **ne pas toucher** ;
  - `formations_etape_a.json` : `9eae9c25108b` (53 281 fiches) ;
  - `formations_etape_b1.json` : `9863d2b40d3f` (53 807) ;
  - `formations_etape_b2.json` : `2e6a93a5cda6` (53 808), le plus recent.
  Chacun a son manifeste `.manifest.json`. Bruts dans `data/raw/` (dont `data/raw/sante/` : note SIES
  et 11 documents d'universites), 22 empreintes au verrou.
- **Zone de reference de Jarvis** (lecture seule) : `~/projets/_orientai-ref/verticale-2026-09/`
  (cahier des charges, `sources-donnees.md`, banc `battery_verticale.json` de 57 conversations,
  explorateur `explorateur/export_data.py`).
- **QG partage** : https://orientai-hq.vercel.app (repo `~/projets/orientai-hq`, remote prive
  `matjussu/orientai-hq` depuis le 05/09). `content/decisions.json` porte les 3 decisions,
  `content/chantiers.json` les lots 0-5 (statut `propose`).
- **Vault Obsidian** : `01-Projets/Actifs/OrientAI-Analyse-Complete-2026-09-05.md` (pointeur +
  verdict), `OrientAI-Vision-Direction-2026-07-16.md` (cap produit).
- **Memoire Jarvis** : `project_orientia.md` (bloc de reprise 05/09 prioritaire).
- **Dossiers sur le PC** apres menage du 05/09 : `~/projets/OrientIA` (backend), `OrientAI_Platform`
  (front, 7 fichiers non commites depuis le 15/07 a traiter), `orientai-hq` (QG), `_orientai-ref`
  (dossier concours, pitch, refonte-ia-2026). Les archives `~/orientia-*-20260614` (10,4 G) ont ete
  supprimees ; reconstruction d'index assumee (`scripts/embed_unified.py`, ~5-10 EUR Mistral).

## 4. Par quoi on commence

Les 3 decisions du 05/09 sont tranchees (ordre 2026-09-23-0817, voir « Etat au 23/09 »), le lot 0 et
les etapes A, B-1, B-2 sont faites. Ordre de la suite (cahier des charges §5-6, cap de Matteo) :

1. **Etape C, base structuree** (faite, validee et mergee le 23/09, #183, 98e9b09, section 0 quinquies) : les chiffres du corpus (admission, cout, alternance, insertion,
   sante) interrogeables par outils, avec leur source, au lieu du texte seul. Estimation du cahier des
   charges (non mesuree) : 2 a 3 jours.
2. **Etape D, meilleur format pour le modele** (jouee, section 0 sexies ; reste la validation de Matteo et
   sa decision sur le constat GLM) ; texte d'embedding distinct du texte lu (le texte des fiches est 4 fois
   plus long qu'avant l'etape A, pas de re-embedding sans mesure).
3. **Le « cerveau »** : outils de recherche structuree branches sur la base C, clarification quand la
   question est vague, ton de conseiller ; mesure au banc face a un modele generaliste sans donnees
   (Mistral Large seul : 3,20 mais 94 % de tours avec erreur factuelle, section 0).
4. **Proprete et mise en ligne** : reparer le build Railway (section 5), menage du depot (palier 3 :
   reecrire `CLAUDE.md`, regrouper `docs/`), puis deploy.

Chaque etape : contrat d'abord, audit d'exactitude avec controle positif, avant/apres dans
l'explorateur, validation de Matteo avant merge.

## 5. Dettes (regroupees au 23/09/2026)

| Dette | Trace |
|---|---|
| Build Railway rouge a chaque merge (`formations.json` est gitignore) : la prod reste figee au lot 1 de juillet (`/health` prompt `601adcee86b9`). A regler avant la demo | `gh pr checks 180` : « orientia-api Deployment failed » ; section 0 pour `/health` |
| RRF de la prod casse (`_orig_index` absent cote dense) | RAPPORT du 05/09 l.107, section 0 |
| Le Mistral du pipeline ne remonte pas ses tokens | `results/battery/2026-09-23_lot0/manifest.json` l.22-24 : `local` (mistral-medium-2604) a `tokens_in`, `tokens_out`, `cost_usd` a null, alors que `mistral_large_norag` a les siens (l.42-43) |
| 2 385 niveaux bac+N encore deduits par l'heuristique historique | `results/donnee_etape_a/RAPPORT.md` l.99 |
| 252 questions du set de pertinence a labelliser (recall@10 actuel = borne basse) | `scripts/relevance_set/STATE.md` l.41 |
| ~~Test du juge qui appelle un vrai modele hors CI~~ **soldé au lot 1 du 28/09** : suite hors ligne par défaut, adhésion `ORIENTIA_TESTS_RESEAU=1` ; réseau coupé, 0 échec (avant : 9). Historique : lancer la suite avec `OFFLINE_JUDGE_TESTS=1` et sans cles, le rendre hors ligne par defaut (27/09). Constat du 26/09 : `tests/test_judge_faithfulness.py` rend 2 echecs (pas toujours les memes) sur main comme sur la branche de l'etape 4 ; le 27/09, lancée sans la variable, la suite a fait de vrais appels Haiku (arrêtée) | `results/donnee_etape_b/RAPPORT.md` l.171 ; run du 26/09 (3 724 verts, 2 echecs) |
| ~~Pas de `.venv` dans `~/projets/OrientIA`~~ **périmé** : `.venv/bin/python` fonctionne le 27/09 (suite complète jouée avec) | constat du 23/09 ; relu le 27/09 (étape 5) |
| ~~Menage : `DEPLOY_LOT1_RUN_ME.sh` non suivi a jeter ; branche `jarvis/analyse-2026-09-05` a ne jamais merger, a supprimer~~ **soldé au lot 1 du 28/09** : script supprimé, branche archivée en `archive/jarvis/analyse-2026-09-05` puis supprimée | `git status`, `git branch -a` le 23/09 |
| Texte MonMaster sans capacite d'accueil (5 chiffres du banc absents) ; 53 domaines hors verticale non revus | section 0 bis |
| Table A, regle M01 : 5 fiches « ENS Paris-Saclay arts et design » classees prepa scientifique (exclues par C, a corriger dans la table) | `src/collect/base_etape_c.py` EXCLUSIONS ; CONTRACT.md de C section 2 |
| 18 masters sans coordonnees (lieux MonMaster qui ne sont pas des communes, Evry fusionnee absente du COG) | `results/donnee_etape_c/audit/audit.json`, info_lieux_sans_coordonnees |
| B-1 : 442 fiches d'apprentissage sur 526 sans code INSEE (departement ecrit sur 3 chiffres, « 044 ») ; MonMaster du corpus : 75 masters info/maths 2025 manquants sur 480 | `results/donnee_etape_c/mesures_contrat/mesures_contrat.json` (CONTRACT.md de C, section 13) ; contourne dans C par normalisation, a corriger dans B-1 |
| Points ouverts de B-1 (droits IFSI, ecoles d'ingenieurs a plusieurs diplomes) et de B-2 (section 0 quater) | RAPPORT de chaque etape |
| Rattachement d'insertion trop large : une double licence ou un parcours porte l'insertion InserSup d'un diplome plus large (ex. psup:28456, double licence Lettres-Informatique, insertion de la licence LETTRES). **Socle (03/10) : les 15 doubles diplômes sont rejetés (Matteo, 11277), « pas de chiffre officiel publié pour ce double diplôme »** | verification de Jarvis sur #184, 23/09 ; `docs/debouches/socle/relecture_liens.md` |
| Base C : pas de niveau (bac+N), pas de capacites MMOPK « autres voies », pas de precision textuelle des capacites (Lyon Est / Sud), pas de part « mention non renseignee » ; insertion des masters non collectee | `results/donnee_etape_d/RAPPORT.md` section 7 et controle A dans B |
| Medium 3.5 n'appelle pas l'outil avec un prompt charge (meme force) : bloquant pour le cerveau si Medium reste le modele | `results/donnee_etape_d/sonde_outil/RESUME.md` |
| ~~Extracteur du critere 1 aveugle aux tableaux~~ **corrigé le 25/09** dans `numbers.py` (unité de la colonne, sinon de la ligne ; sans unité, rien) et utilisé par le critère 1 de l'instrument ; `critere_d.py` inchangé pour que D et E restent rejouables. Sur E, C x GLM 5.3 passe de 0,805 à 0,836, témoin inchangé | `tests/eval_battery/test_numbers_tableaux.py` (levier ORIENTIA_NUMBERS_SANS_TABLEAUX=1), `tests/eval_multiversion/test_mesures.py` |
| Prod : « [source S1] » affiché en clair à l'élève ; absences affirmées à tort (« aucune formation à Paris ») | `results/multiversion/2026-09-25_reference/RAPPORT.md` section 2 |
| Places 2025 : 240 formations (228 IFSI) où la page et l'open data (`capa_fin`) diffèrent ; la page est montrée, cause non établie | `results/concordance/RAPPORT.md` section 4 |
| MonMaster : 3 écarts de 1 à 2 entre « candidatures » de la page et `n_can_pp + n_can_pc` (inventaire de Jarvis), cause non établie ; sans effet sur ce qui est montré (la page) | `_orientai-ref/verticale-2026-09/concordance/masters/inventaire_masters.json` |
| Contrôle « A dans B » du format D : le motif `doublon_non_montre` peut couvrir une coïncidence de valeur avec un champ caché | `src/eval/format_d.py` |
| ~~Places et vœux 2026 stockés, non montrés : décision attendue~~ **tranché le 25/09** : on garde ce que le modèle voit aujourd'hui, rien de 2026 ajouté, rien de retiré (places et vœux 2026 restent non montrés) | Matteo, Telegram 10783 ; `docs/cerveau/etape3/CONTRAT-etape3.md` section 5 |
| v2 : latence p90 43,5 s à l'étape 3, **50,4 s au vertical et 72,2 s au lot 0 à l'étape 4**, 74,7 et 120,0 s au lot C un soir de traîne de l'API (plancher 15 s, déclaré inatteignable avec GLM 5.3 : 12 545 jetons de sortie par tour au p90 contre environ 2 600 nécessaires). Chantier vitesse (banc de modèles ou d'hébergeurs) REPORTÉ par Matteo le 26/09 (10862), à ne pas ouvrir sans sa décision (C3 de 10846 l'avait planifié à part). Au gate F, le raisonnement augmente de 57 % avec le prompt v1 ; `reasoning_effort` « none » est refusé par l'API, « low » donne ×1,24. ~~Définitions répétées dans `lire_fiche`~~ corrigé (T4, levier de coût) | `results/multiversion/2026-09-26_v2e4/RAPPORT.md` section 5 |
| ~~v2 : mode de défaillance, un appel dont le raisonnement dépasse 120 s trois fois~~ **corrigé au lot C** : 0 panne sur 146 tours, échéance de 120 s et réponse de secours. Reste : 13 secours sur 144 un soir de traîne lente de l'API, dont 5 vides, lus comme des refus par le juge (note 1,25 à 2,25). Un secours « fiches » ne conseille pas. Piste non mesurée : détecter tôt un appel lent (streaming, premier jeton) et le relancer une fois | `results/multiversion/2026-09-26_v2c/RAPPORT.md` sections 2 et 4 ; `docs/cerveau/lotC/mesures/secours_bancs.md` |
| v2 : la sonde de vitesse ne publie que la médiane (3,35 s/k avant les bancs du lot C, verte) alors que la traîne avait changé (appels au-delà de 15 s/k : 38 sur 251 contre 5 sur 253). Dette acceptée par Jarvis : sonde de 10 appels, seuil sur la part au-delà de 15 s/k | `results/multiversion/2026-09-26_v2c/RAPPORT.md` section 4.2 |
| v2 : ~~21 erreurs de fait~~ **5 à l'étape 4** (K 1, L 1, A 3), 4 au vertical du lot C (N 1, K 1, A 1, L 1, sur d'autres tours). ~~Absence sur le PASS de Lille~~ corrigée au lot C (X1 et lexique). Restent : une absence dite sans le lexique (« la seule LAS de Nancy », V-SAN-11 t1, lot C) ; absence dans la base dite comme réelle (F-HSAN-09) ; population d'un chiffre (néo-bacheliers contre tous les admis) invisible au vérificateur 6.1 ; contenu d'une formation affirmé malgré la règle c | même rapport, section 3 |
| v2 (étape 6) : une phrase de procédure sans citation n'est vue par aucun contrôle ; les 4 erreurs de fait du juge en sont (2 après un « rien trouvé » du corpus, 1 par un trou du relevé : grade de licence du DTS dans D636-48, celui du DE dans D636-69 non découpé en section). C3 ne fait que signaler, et pas sur toutes | `results/multiversion/2026-09-27_v2e6/RAPPORT.md` section 3 |
| v2 (étape 6) : 35 % de jetons de sortie en plus à vitesse égale, donc plus exposée à l'échéance de 120 s ; 10 secours au vertical un matin de traîne de l'API, 8 lus comme des refus (P1, note et refus non tenus). Chantier vitesse reporté (10862) | même rapport, sections 1 et 2.3 ; contrat 6 ter.18 |
| Corpus de procédures : ajouter la section D636-69 du code de l'éducation (grade de licence et de master des diplômes paramédicaux, dont le DE de manipulateur depuis la rentrée 2012) au prochain lot, puis réindexer ; relevé par Jarvis. Absente du corpus joué à l'étape 6 (erreur V-SAN-07.0) ; le corpus ne change pas dans #199 | Jarvis, 27/09 10h51 ; `results/multiversion/2026-09-27_v2e6/RAPPORT.md` section 3 |
| Corpus de procédures : 88 sections (33 sources : Parcoursup, MonMaster, bourses, concours 2027...) portent `date_reverification` 2026-12-15 ; le calendrier 2027 n'était pas publié au relevé (G6-CAL-01, famille « non publié »). À revérifier à cette date, puis réindexer | `data/procedures/sections.jsonl` ; contrat de l'étape 6, 6 bis.2 |
| v2 (étape 6) : une citation valide dont la phrase n'est pas dans la section. C1 ne vérifie que la section a été rendue, C2 ne lit que les nombres : une affirmation fausse ou non sourcée passe avec une citation réelle (G6 : SAN-05, HOR-05) | contrat de l'étape 6, 6 ter.8 et 6 ter.12 |
| v2 (étape 6) : seuil cosinus 0,82 fragile, la marge autour du seuil est de l'ordre du bruit de l'API d'embedding (±0,0003 : REO-01 à 0,8201 au run, 0,8199 au rejeu) | contrat de l'étape 6, 6 ter.10 |
| Vérificateur : une espace insécable entre un nombre et son unité (« 105\xa0€ ») n'est pas lue par `numbers.py` ; corrigé pour les sections (normalisation à l'extraction), pas pour les réponses du modèle, qui échapperaient au vérificateur. Corriger `verificateur.chiffres` change l'instrument de toutes les versions : à décider à part | contrat de l'étape 6, 6 ter.6 |
| v2 : note du juge 4,13 à l'étape 4 (4,27 à l'étape 3), couverture 4,01 et expression 4,27 : renvois vers la source au lieu de répondre (dont des capacités santé que la base porte en détail), mécanique de recherche exposée. Garde-fou non tenu, à trancher par Matteo | même rapport, section 2 |
| ~~v2 : clarification 2/5 au gate F~~ **corrigé à l'étape 4** : 5/5 (une question = une phrase, un « ? ») | gate F 1a et 1b |
| v2 : critère 1 bis 73,0 % (plancher 85 %) ; 43 attendus dont la fiche ne sort d'aucun outil, 24 sortie mais non lue : stratégie de recherche du modèle | `docs/cerveau/etape4/mesures/critere1_etape4.json` |
| v2 : détecteur d'absence à 75 % de précision sur le lot 0 (3 vraies sur 4 à l'étape 4 comme au lot C ; 88,2 % sur l'étalonnage du lot C, 17 déclenchements) : absence gardée seulement tracée (D5 = b) | `docs/cerveau/etape4/mesures/etalonnage_absence.json` |
| Contrôle des répartitions (`src/eval/controle_definitions.py`) : les familles sont regroupées par préfixe, un membre qui en porte un autre (`part_mention_sans_mention`, `repartition_admis_autres`) échappe au contrôle | code, docstring |
| 20 des 32 tours du gate F sont des tours du vertical : régler sur le gate F revient à régler sur un quart du banc de mesure (critère principal lu hors recouvrement depuis l'étape 4) | `docs/cerveau/etape4/CONTRAT-etape4.md` section 3.1 |
| v2 : réponse vide de GLM 5.3 sans appel d'outil (20 tours relancés sur 178) ; cause non établie | traces `relance_vide`, même rapport section 5 |
| ~~v2 : `trouver_formation` coupe les ex æquo au meilleur score~~ **corrigé au lot C** (X1 : tout le groupe jusqu'à 25 ; 0 caché sur 46 appels aux bancs). Reste : au-delà de 25 (demande nationale, 179 licences d'informatique), 10 lignes et un signal que le modèle ne suit pas | `results/multiversion/2026-09-26_v2c/RAPPORT.md` section 4.1 |
| Lanceur : une réponse vide jetait l'usage du tour (corrigé le 25/09) ; le registre du tag v2 porte une estimation majorante de 0,16 USD pour les 2 tours perdus | `budget.json` du tag, entrées « hors tours » |
| ~~`openai` absent des manifestes~~ **déclaré le 25/09** dans `requirements-eval.txt` (hors image de prod) | #190 |
| Latence prod p90 9,3-9,6 s le 25/09 contre 6,8 s le 23/09 (même mesure en processus) : non expliqué | RAPPORT multiversion section 3 |
| Repère de latence de l'état des lieux du 24/09 calculé avec un p90 à rang trop bas (6,24 au lieu de 6,82) : corrigé par Jarvis dans build_etat_lieux.py ; le contrat §8 cite encore 6,2 s | PROTOCOLE multiversion, amendement p90 |
| GLM 5.2 via l'API Mistral : 78 erreurs 429 sur 158 tours (A et B) en generation 1, a regler avant une demo si GLM est retenu | `results/donnee_etape_d/RAPPORT.md` section 6 |
| Filtre de sujet (`ScopeClassifier`, v1 et v2) : « Bonjour, je m'appelle [...], en première, et j'adore les maths » coupé hors sujet (« salutation sans question d'orientation »). Touche aussi la prod v1 | G5-07 t0, avant et après, `results/multiversion/2026-09-27_v2e5/RAPPORT.md` section 2 |
| v2 (étape 5) : « Ma fille est en seconde » noté `statut: lyceen` ; correctif possible : une description de `statut`, à soumettre à Matteo | G5-08 t0 et t1, même rapport, section 2 |
| v2 (étape 5) : la même question de ville posée 3 tours de suite quand l'élève n'y répond pas | G5-10 t0 à t2, même rapport, section 2 |
| v2 (étape 5) : la règle 3 du prompt v3 n'empêche pas une liste nationale non demandée ; piste non mesurée : contrôle déterministe avec réécriture. **Plus fragile en v2f (lot B, 01/10)** : 2 listes chiffrées sans lieu au G5 (G5-05 t0 et t1), 0 en v2e5 (plancher N4/P2 non tenu, accepté par Matteo 11097) | E11 t0 et E20 t0, 17 formations chiffrées sans zone, même rapport, section 4 ; v2f : `docs/forme/RAPPORT-forme-lotB.md` sections 1 et 2 (N4) |
| v2 (étape 5) : garde-fous 1 à 3 (erreurs de fait, note, refus) non mesurés ; à rejouer avec les bancs complets et le juge au chantier vitesse | contrat de l'étape 5, 13.4 |
| v2 en prod (28/09, fumée G7) : caractères chinois au milieu d'une réponse (« du général au具体 de Lille », tour B1), raté de génération de GLM 5.3 que ni la garantie des chiffres ni celle des citations ne voient. Candidat : filtre déterministe des caractères hors alphabet latin + mesure de sa fréquence sur les bancs | `results/prod/fumee_2026-09-28.json`, tour B1 (`debut_reponse`) |
| Compteur de questions corrigé (gate G5) : une question d'ouverture rhétorique (« Franchement ? », « Honnêtement ? ») est comptée | E18 t0 (départ), E23 t1 (palier 2), même rapport, section 4 |
| v2f (lot B) : le retrait des marqueurs `[[id]]` laisse une ponctuation orpheline quand le modèle écrit des identifiants à la place des noms : 2 tours sur 63 (F-HSAN-09.0 « au nombre de 7 :, avec » ; G5-06.2 « 42 % ;, 116 places »). Les formations sont bien dans le bloc. Correctif dans `src/v2`, donc re-banc | `docs/forme/RAPPORT-forme-lotB.md` section 4 ; `docs/forme/mesures/artefacts_retrait.py` (témoin positif F-HSAN-09) |
| v2f (lot B) : jetons de sortie par tour en hausse au G5, plancher N8 (v2e5 × 1,05) non tenu, accepté par Matteo (11097). Deux recomptes, deux ensembles de tours : **+27 %** (médiane +13 %) sur 39 tours appariés, même id et même tour joués des deux côtés, sans secours ni court-circuit d'un côté ou de l'autre (Claudette, 3 944 contre 5 014) ; **+40 %** (médiane +18 %) sur 41 tours hors secours des deux côtés (Jarvis, 4 036 contre 5 642 ; 0,057 contre 0,075 USD par tour). Sur les 39 tours appariés : texte ×0,99, raisonnement ×1,26, appels au modèle ×1,17, outils ×1,19 (141 contre 118). Cause **supposée** (la consigne du marqueur pousse à chercher des formations précises), non attribuée sur un seul run | `docs/forme/RAPPORT-forme-lotB.md` sections 1 et 3 |
| v2f (lot B) : clarification 4/5 au gate F (plancher N3 non tenu, accepté) : le compteur compte l'intertitre « **Comment choisir grossièrement ?** » de F-QINF-17 comme une question | `docs/forme/RAPPORT-forme-lotB.md` sections 1 et 2 (N3) |
| `src/v2/prompt.py` lit TOUS les prompts de `CHEMINS` à l'import, pas seulement celui de la version servie : un seul fichier absent de l'image coupe tout le v2 (incident du 01/10, 17:37Z, 9 min 18 s). Garde posé (COPY et `.dockerignore` vérifiés), cause non retirée | `tests/api/test_image_prompts.py`, `test_constat_un_prompt_absent_coupe_tout_le_v2` ; entrée du 01/10, 20h15 |
| Lanceur : la garde de budget réserve le coût de la plus chère conversation déjà vue (0,296 puis 0,452 USD) ; elle a arrêté P0, P1 et P2 du re-banc du lot B avant la fin alors que la dépense réelle de P0 et P1 restait sous leur plafond (G5-12 non jouée). À revoir avant le prochain banc à paliers serrés | `docs/forme/RAPPORT-forme-lotB.md` section 4 et note (**) de la section 2 |
| Juge : erreur sur F-HSAN-09, avant et après (il croit à un PASS à Poitiers ; l'université ne propose que des LAS, 0 PASS dans le 86 de la base C). Verdict brut non changé faute de rejugement : N10 brut 1 puis 2, corrigé 0 puis 1 | `docs/forme/RAPPORT-forme-lotB.md` section 4 ; message de Jarvis du 01/10, 19h19 |
| v2f : la réponse de F-HSAN-09 dit « une trentaine de places » puis « 40 places » pour la même LAS ; incohérence du texte du modèle, le retrait n'y est pour rien | `docs/forme/RAPPORT-forme-lotB.md` section 4 |
| ~~Front (lot B) : les puces « Sources » sous les blocs en doublent une partie~~ **fermé le 02/10 (ordre 2026-10-02-1541)** : mesuré, chaque source de fiche est une formation (nom, établissement, ville), la liste répétait donc les blocs. Liste retirée, remplacée par une ligne « Textes officiels » (pages de procédure) | OrientAI_Platform #61 ; 72 tours réels v2f, `src/lib/api/__fixtures__/trames_v2f_72.jsonl` |
| Front, téléphone (390 px) : le tableau à 2 colonnes du bloc déborde de son cadre de 37 px (cadre 294 px, colonnes 179/80/72), il défile au lieu de tenir. Préexistant : rejeu A/B du contrôle 4c de `verify/forme.verif.mjs` d'OrientAI_Platform, deux fois par version, sur 49e4840 (dpl_8BwyMa88) et f2e76ba (prod du 02/10), résultat identique au pixel. Origine **supposée**, non confirmée : le signet ajouté dans la cellule du nom au palier 2 du lot du panneau (4f17e03) ; le contrôle passait au lot B le 01/10. Au backlog, pas de correctif (Matteo, 11226) | rejeu du 02/10, copies jetables, 0 coût ; ordre 2026-10-02-1541 |
| v2f : le modèle réexplique la définition du taux d'accès à chaque question d'une conversation (relevé par Matteo en prod, 11203 ; mis au backlog, 11205). Cause : les définitions ne sont dédoublonnées qu'à l'intérieur d'un appel d'outil (`src/v2/outils.py:484`, « une définition par notion et par appel » ; `:504-508`), jamais sur la conversation. Contribution **supposée** : le garde-fou du prompt v4 ligne 15 (« Le taux d'accès n'est pas une probabilité... »), à conserver. Correctif futur : une définition par conversation, mesure sur traces, re-banc | lecture du code, 02/10 ; `docs/cerveau/forme/prompt_conseiller_v4.txt` l.15 |
| v2f : même répétition pour la réforme des études de santé 2027, réexpliquée à chaque tour (Matteo, 11203 ; backlog, 11205). Même mécanisme supposé, à mesurer sur les traces avec le point précédent | relevé de Matteo en prod, 02/10 |
| Railway : le prompt de prod `docs/cerveau/forme/prompt_conseiller_v4.txt` n'est pas dans les 11 chemins surveillés (les prompts v0 à v3 y sont). Un changement de ce seul fichier ne redéploierait pas. Effet limité aujourd'hui : son sha est figé dans `src/v2/prompt.py`, donc le changer impose aussi de toucher `src/**`. À ajouter au prochain réglage du service, sur go | `railway status --json`, `serviceManifest.build.watchPatterns`, relu le 02/10 (lot du panneau, phase A) |
| Quotas par IP de `/v2/answer/stream` (10 par minute) **et de `/v2/fiches` (60 par minute, lot du panneau)** : le relais du front n'envoie pas l'IP de l'élève (`src/app/api/[[...route]]/route.ts` d'OrientAI_Platform, aucun `x-forwarded-for`, sur les deux routes). Railway voit donc probablement l'IP de sortie de Vercel, partagée par tous les élèves (**supposé, non mesuré**) : les deux limites vaudraient pour tout le site, la 11e question ou la 61e lecture de fiches de la minute rendrait 429. À mesurer (journal Railway : IP vues par les deux routes) avant toute démo à plusieurs (Matteo, 11188) | lecture du code, lot du panneau P1 (02/10) ; contrat du lot du panneau, section 13.2 |
| Base C : MonMaster ne publie ni les mentions ni le type de bac des admis (0 sur 480), aucun coût pour les masters (0 sur 480), aucun taux d'accès pour l'apprentissage (0 sur 526, ni valeur ni raison). La fiche du panneau le dira, rien n'est à corriger dans la base | `docs/panneau/mesures/source_fiche.json` (M1) |
| Noms lisibles du front (lot du panneau, P4) : les sigles « SIO » et « CIEL » ne sont écrits nulle part dans la base (0 occurrence dans intitulé, spécialité, filière et libellé de type, pour 416 BTS « Services informatiques aux organisations » et 458 « Cybersécurité, Informatique et réseaux, ELectronique »). Les noms BTS restent en toutes lettres tant qu'une source officielle du sigle n'est pas relevée (Matteo, 11188) ; pas de table tapée de mémoire | relevé par script sur `base_etape_c.sqlite`, 02/10 ; `src/lib/panneau/noms.ts` d'OrientAI_Platform ; contrat du lot du panneau, 17.1 |
| Base C : les 14 mentions de master MonMaster sont toutes en capitales sans aucun accent (480 masters) ; le front affiche « Master Mathematiques appliquees, statistique ». Restauration des accents à sourcer sur la nomenclature officielle des mentions de master, pas à la main (Matteo, 11188) | même relevé, 02/10 ; contrat du lot du panneau, 17.1 |
| ~~**Erreur de niveau (02/10) : 19 bachelors d'écoles d'ingénieurs portaient l'insertion du diplôme d'ingénieur.**~~ **soldé le 02/10 à 19h55** : correctif en prod (merge `589ff356`, déploiement `2a2fe9bb`), témoins verts | `docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md`, section 7 |
| B-1 n'est pas rejouable à l'octet depuis main : rejouée le 02/10, elle sort `087d4799` contre `9863d2b4` pour le fichier du 23/09 (deux commits de B-1 le 23/09 à 12:05, postérieurs à sa construction). Sans effet sur la base C (empreinte canonique reproduite), mais un écart à connaître avant le prochain lot de données | `docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md`, section 4 |
| **Débouchés, listes nominatives des prépas (Q11 du contrat) : REPORTÉ, pas abandonné** (Matteo, 11263). Raison : données personnelles de jeunes, archivage de la page exigé par le contrôle S11, base légale RGPD non établie, gain de 4 prépas sur 30. **Déclencheur : rouvrir AVANT le lot prépas, avec un avis sur la protection des données** | `docs/debouches/CONTRAT-donnees-debouches.md`, Q11 et P11 |
| **Chantier débouchés, ouvert le 02/10 (Matteo 11238)** : 275 formations sur 3 945 avec une ligne d'insertion, dont 145 avec un taux d'emploi à 12 mois (BTS 37, BUT 49, licence 40, école 19) ; 0 salaire ; poursuite d'études en chiffre pour 275, jamais sa destination. Trous par type : masters 480 (non collectés, brut InserSup déjà sur le disque), paramédical 540, apprentissage 526, LAS 513, CPGE 485, PASS 287. Gisements non exposés : section débouchés des pages Parcoursup en cache (3 192 pages), InserSup masters et horizons 24-30 mois. Écoles d'ingénieurs : 40 contre 585 (périmètre). Contrat de données v1.1 VALIDÉ par Matteo le 02/10 (11263, toutes les recos, libellés en langage d'élève P12, Q11 reportée) ; étape 3 (le socle) codée et prouvée le 02/10, PR ouverte, relecture des 20 liens par Matteo puis prod sur go | `docs/debouches/ETAT-BASE-2026-10-02.md` ; `docs/debouches/mesures/etat_base.json`, `contrat.json` (scripts rejouables, 02/10) |
| **Débouchés, pont entre niveaux (lot d'affichage)** : après le correctif des bachelors, une réponse de prod proposait le taux du diplôme d'ingénieur comme « indicateur le plus proche » pour un bachelor. **Choix de Matteo (11272)** : la réponse dit seulement qu'il n'existe pas de chiffre officiel pour ce bachelor, SANS avertissement sur le chiffre de l'ingénieur et sans jamais proposer ce chiffre. À tenir au lot d'affichage (P1) | `docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md` section 7 ; message de Jarvis du 02/10 |
| Débouchés, règle `uai_specialite` : une fiche BTS qui porte l'option dans sa filière détaillée ne retrouve pas la ligne InserJeunes de son option (l'index retire l'option, la recherche la garde). 1 fiche (psup:16152, CIEL option A), aucun chiffre perdu (la ligne est vide), seule la raison dite change | `docs/debouches/socle/RAPPORT.md` section 9 (D7) |
| **Table A : mineure optionnelle prise pour le domaine** (Jarvis, 03/10) : psup:24139 (Sciences du langage, informatique parmi 6 mineures au choix) et psup:48526 (Portail Lettres, mineures) sont rangées informatique par la règle I10 sur leur intitulé. Leur chiffre de mention est validé (Matteo 11277, amendement P1 bis v1.2), le rangement reste à revoir dans la table A (effet sur le périmètre et la frise à mesurer avant) | `docs/debouches/socle/RAPPORT.md` section 6 |
| Débouchés, socle : `universite_de_la_fiche` (216 liens des capacités MMOPK) est un `exact_code` sur la liste fermée du panel écrite dans le code, pas sur une nomenclature officielle (P7) ; statu quo, à relire au lot santé. 12 sources ont un statut de licence SUPPOSÉ (9 universités et le tableau des droits : CRPA à confirmer juridiquement ; SIES NF 31 ; réforme 2027), listées à chaque construction | `docs/debouches/socle/RAPPORT.md` section 8 |
| Définition du champ `insertion` montrée au modèle : « une ligne par diplôme source, dans la table insertion_ligne » (jargon, et la table n'existe plus depuis le socle). Gardée telle quelle pour ne rien changer à la sortie ; au lot d'affichage (P12) | table `champ`, `data/reference/champs_etape_c.csv` |
| Tests : sous `unshare -rn`, les 4 tests de `tests/test_fumee_v2.py` échouent faute de boucle locale (serveur local), sur main comme sur la branche du socle ; la mesure hors ligne du 28/09 précède ce fichier. Lancés normalement, verts | rejeu du 02/10 sur `git archive e0f8ae16` |
| Base C : pas de durée d'études. `ecole_ingenieur` mêle bachelors (bac+3, 30) et cycles d'ingénieur (bac+5, 10) ; `diplome_sante` mêle des diplômes de 3 ans et l'orthophonie (5 ans, supposé) ; `titre_pro` (57) et `autre` (140) n'ont aucune durée. Le lot du panneau porte une table éditoriale, chaque ligne sourcée au palier 1 | `docs/panneau/mesures/durees.json` ; contrat du lot du panneau, section 6 |
| Base C, lieu mal placé : `psup:42672` (certificat de capacité d'orthoptiste, Université Paris Cité, commune « Paris », région Île-de-France) porte les coordonnées -12.8673, 45.20674, c'est-à-dire Mayotte. La carte de la page « Visite de la base » le montre donc dans l'encart Mayotte | base 43bd6039c36d, `SELECT id, region, commune, lat, lon FROM lieu WHERE region = 'Île-de-France' AND lat < 0` (1 ligne), relevé par Claudette le 03/10 (ordre 2026-10-03-1928) |
| Base C, vue `fait_expose` : le filtre de compatibilité est un `EXISTS` sur `compatibilite` qui ne lit pas la colonne `autorise`. Une ligne de refus écrite (`autorise = 0`) laisserait donc passer le fait. Sans effet aujourd'hui : les 83 lignes ont `autorise = 1` | base 43bd6039c36d, `sqlite_master` (définition de la vue) et `SELECT SUM(autorise), COUNT(*) FROM compatibilite` (83, 83), relevé par Claudette le 03/10 (ordre 2026-10-03-1928) |
| Page « Visite de la base » : décrit une base donnée (sha affiché en tête). À régénérer quand la base change (`python -m scripts.visite.generer_visite`), puis relire les captures et régénérer les baselines visuelles (`docs/visite/README.md`) | ordre 2026-10-03-1928 |
| Cerveau v2f, banc démo du 03/10 : sur 12 tours, 9 n'appellent aucun outil qui lit la base (Q1, Q2, Q4, Q6, Q7, Q9, Q10 en entier) ; 2 seulement désignent des formations (Q5, Q8). Les questions larges d'orientation (« j'aime les maths », « BUT ou licence ») se répondent sur les procédures et le modèle, sans fiche ni chiffre vérifié | `results/demo/2026-10-03/RAPPORT.md`, section Constats ; ordre 2026-10-03-2132 |
| Base C, « après une formation » : aucun lien d'une formation vers une formation suivante ni vers un métier (natures de lien : affiche_comme, rangee_dans, releve_de, sous_domaine_de ; aucun champ métier). Les chiffres d'après manquent pour : domaine Maths 552 fiches sur 554, CPGE MPSI/MP2I 165 sur 165, masters (insertion non collectée), IFSI 344 sur 344, titres pro 57 sur 57 | `results/demo/2026-10-03/inventaire.json` (base 43bd6039c36d) |
| Prod : la latence de la trame done dépasse de 4,3 à 5 % la latence mesurée par le client sur les 12 tours du banc démo, ce qui est impossible si les deux horloges sont justes. Cause non cherchée (horloge du conteneur supposée) | `results/demo/2026-10-03/reponses.json` (latency_ms contre latence_client_s) |
| Métiers v0.6 : un identifiant cité existe mais porte un autre fait que la phrase (`[[c-c5a06679]]` en P1 et P3 Q5.1, `[[m-35ff1f8c]]` en P1 et P3 Q10.2) ; F1 ne vérifie que l'existence de l'identifiant dans la conversation. Non corrigé (ordre 2026-10-07-1423, point 13) | rapport du banc du 07/10, section 2 (4 cas) ; contre-vérification J du 07/10, A |
| Métiers v0.6 : « seuls les deux cités plus haut sont reliés à ce master » (P2 Q7.1) exclut statisticien/ne industriel/le, relié (MET.627, FOR.10458) ; titre « MIASHS » mal attribué (P1 Q5.1 : 21 compatibilités, pas `dn:master:MATHEMATIQUES`). Aucun contrôle actif ne les voit ; pas de micro-correctif du prompt (règle de Matteo) | contre-vérification J, A4 et A5 ; `docs/metiers/mesures/rejeu_banc_0710.md`, section 9 |
| Chiffres : « session 2025 » écrit sur des capacités de la campagne 2026 (5 fois au banc v0.6, la prod aussi) ; période d'un chiffre, contrôle général hors métiers | rapport du banc du 07/10, section 2, ligne « Hors lot » |
| Contrat Métiers v0.6, F2 : le témoin positif « géomètre » n'est pas dans le lexique des métiers (249 formes) ; il ne peut pas rougir | contre-vérification J, B, C5 |
| Métiers v0.6 : F6 (minimum présenté comme suffisant) et F4 (niveau) en trace seule, faute de relevés (n = 3 et 0, seuil 5) ; F7 sans retrait (n = 5, seuil 10) ; F2 sans retrait (14/15, sous 95 %), alors que la v2h retirait le métier non adossé. À rouvrir quand les relevés existent | `docs/metiers/mesures/rejeu_banc_0710.md`, sections 3 et 4 |
| `src/v2/metiers_fiches.json` (comptes de la fiche Onisep et de l'annexe de l'arrêté) se renouvelle avec la base : même chantier que le renouvellement annuel de l'annexe. `python -m src.collect.metiers_fiches --verifier` dit s'il est périmé | `src/collect/metiers_fiches.py` ; accord de Jarvis du 07/10 |
| Phrase de limite validée (« Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres ») : depuis le 07/10 elle s'écrit aussi après une liste de métiers (sens formation vers métier), où elle se lit moins bien ; libellé à revoir par Matteo si besoin | ordre 2026-10-07-1423, point 5 |
| La v2h n'est plus rejouable par son nom sur la branche Métiers v0.6 (elle refuse de démarrer, B1) ; elle se rejoue par `git archive` de main (97413b24), comme la référence du banc du 07/10 | `src/api/v2.py` (commentaire de VERSION) ; rapport du banc, section 6 |
| Métiers v0.6 en prod (Matteo 11753 : backlog, pas de correctif avant la prod) : totalisation « actuaire » 2 fois sur 36 tours (« la formation minimale citée par l'Onisep est un master Actuariat (ou ...) », P1 Q1.2 ; 5 formations de la voie d'accès présentées comme LES formations minimales, P3 Q2.1) ; Q9 infirmier : absence de lien non dite, « diplôme d'État » et « 3 ans » non sourcés ; listes de métiers par master coupées sans « parmi » (11 listes, Q1.1) ; « 13 masters Actuariat » quand 9 ont cette mention (P2 Q2.1, P3 Q1.2, `chercher_masters`, déjà au contrat v0.6, 6.4) ; « ... pardon : (niveau d'accès : bac + 5) » visible (P3 Q3.1) | `results/demo/2026-10-06-metiers-v06/RAPPORT-rebanc-v06.md`, sections 0, 3, 4 et 5 bis |
| Chemins surveillés par Railway : les prompts v4, v5 et v6 n'y sont pas (v0 à v3 y sont). Sans effet tant que `src/**` change avec eux ; à ajouter au prochain réglage du service, sur go | `railway status --json`, `watchPatterns`, relu le 07/10 |
| Coût des 3 témoins de prod du 07/10 : 0,1515 USD au tarif plein contre 0,08 estimé. Le facturé n'est pas mesurable depuis la prod : la trame `done` ne porte que `cout_usd` (tarif plein) et le journal Railway porte `usage` sans les jetons en cache. Estimé à environ 0,065 USD par le ratio facturé sur plein du rebanc (0,9472 / 2,2229), non mesuré. Journaliser les jetons en cache par tour permettrait de le mesurer | `results/demo/2026-10-07-metiers-v06-prod-temoins/reponses.json` ; `railway logs` du déploiement `f5a6a405` |
| Retour arrière : Railway retire l'ancien déploiement après un nouveau SUCCESS (`8e7d565c` REMOVING le 07/10). Le « retour au déploiement précédent » des procédures F4 n'est pas garanti : prévoir le revert comme seul chemin, ou vérifier la rétention avant le merge | `railway deployment list` du 07/10, 13:59 UTC |

Suite de tests : 3 485 reussis, 45 ignores, 0 echec (branche B-2, commit b9554e4, 23/09/2026, meme
code que main a0ee8a6).

Regle du projet a garder en tete (regle 13 Jarvis/Claudette) : une affirmation qui porte une decision
cite sa mesure. Le rapport est ecrit comme ca ; les lots doivent l'etre aussi.
