# Éclaireur du lot L2 (chantier vitesse) : règle, écrite avant le jeu

Ordre 2026-10-30-0840, 30/10/2026, Claudette 2. Conception : `docs/vitesse/lot3/CONCEPTION-L2.md`. Option (B) de Jarvis
(30/10) : cet éclaireur valide le mécanisme de L2 ; le banc commun de la v2u (B305 + L2 + L3) viendra après L3.

**Go de Matteo 13880 (30/10, relayé par Jarvis à 12h14) : option A (39 USD, plafonds 47), « bien faire attention, on
analyse les tests avant pour voir si on va dans la bonne direction et qu'on fait correctement tourner le test, pour ne
pas faire tourner tout pour rien » ; par étapes : cet éclaireur (plafond 8,00), arrêt et point à Jarvis avant L3.
Racine A : d17bbda9 (gel 598cda91 + main), `src_v2_sha` attendu ac7688dd9627, confirmé par Jarvis.**

## 1. Ce qui est joué

**Réécrit le 30/10 après la fusion du gel de la v2t** (598cda91, puis d17bbda9) dans la v2u : la référence n'est plus la
v2s de la prod du 29/10 mais la **v2t**, qui partira en prod avant ces bancs (recette Dauphine). A et B ne diffèrent
alors que par le code de la vitesse : même base, même prompt, même corpus.

- **A** : la v2t, `src_v2_sha` ac7688dd9627 au gel, depuis une racine d'archive préparée au go par
  `preparer_racine_a.sh <REF> <SHA>` (REF : la v2t servie en prod au jour du go, ou le gel s'il n'y est pas ; SHA à
  recopier ici au go). Le script vérifie l'empreinte et que le seul fichier recopié, `versions/v2j.py`, n'ajoute que
  l'échéance longue de banc.
- **B** : la v2u de cette branche (`feat/vitesse-lot3`, 1ab78b0f au 30/10), `src_v2_sha` bec08e16eade : B305 + L2, et
  aussi L3 (M1 à M5, L3b), puisque la v2u les porte tous. Les critères de cet éclaireur ne lisent que les appels de
  réécriture, que L3 ne touche pas (L3 agit avant le 1er appel et sur les outils) ; les mécanismes actifs de chaque tour
  sont relevés pour le dire (`../2026-10-30_eclaireur_l3/lire_eclaireur.py`, `mecanismes`).
- Les deux : base du gel de la v2t (2c614d46a01f, canonique 4be6b21b9e9d ; copie dans
  `~/projets/.orientia-bases-ref/v2t_gel/`, faite par le même script), prompt v10 8c50fd5d2442, corpus feb4fb4806ed,
  cerveau chez Scaleway, date figée au 2026-10-13 (comme les bancs précédents), **échéance longue 600 s**
  (`ORIENTIA_BANC_ECHEANCE_S`, règle adoptée par Jarvis le 30/10) : aucun tour coupé ; l'échéance de 120 s s'applique
  ensuite en temps normalisé.
- **Tours** : 12 conversations entières du vertical, tirées par `tirer.py` (graine 30102026, 4 par domaine) parmi les 29
  où une réécriture pour les seuls chiffres a eu lieu dans les 165 tours de la phase 0 (`tirage.json`) : V-INF-01, 05,
  13, 16 ; V-SAN-04, 06, 13, 15 ; V-MAT-02, 03, 09, 15. **15 tours par bras.**
- **Ordre** : `jouer.sh`, en série, une conversation à la fois, bras alternés (A B, puis B A), le même jour. 1re
  conversation : V-INF-13 (réécriture pour chiffres seuls sur la v2s le 29/10), pour que la garde d'artefact ne soit
  pas vide dès la 1re conversation.

## 2. Critères (décisifs, écrits avant ; lecture : `lire_eclaireur.py lire`)

Sur les tours où la réécriture est due aux seuls chiffres (même lecture des causes que la phase 0) :
- **C1** : temps normalisé médian de ces réécritures (2,8 s + sortie / 150 par appel) : B au plus la moitié de A.

Sur tous les tours :
- **C2** : tours où des relevés restent à la vérification finale : B au plus A + 1.
- **C3** : phrases retirées par le nettoyage : B au plus A + 2.
- **C4** : 0 « </think> » servi par B, 0 erreur de requête due à `reasoning_effort`.
- **C5** : lecture par Jarvis de 3 réponses de B, choisies avant le jeu sur leur sujet : V-SAN-04 (2e tour),
  V-MAT-02 (2e tour), V-INF-05 (2e tour). Une perte de fond par rapport à A fait tomber C5.

L'éclaireur passe si C1 à C5 tiennent. Si B n'a aucune réécriture pour chiffres seuls, C1 n'est pas mesuré :
l'éclaireur ne passe pas (il ne prouverait rien).

Témoins : `lire_eclaireur.py temoins` (chaque critère et la garde rougissent sur un cas fabriqué, relancé vert le 30/10
après le passage de A à la v2t) ; sur vraies données, la lecture voit les 7 réécritures pour chiffres seuls de la v2s du
29/10 (`2026-10-29_eclaireur_voie_b_2`), et la garde de la v2u les signale toutes (30/10). Après le passage à la v2t, ce
témoin sur vraies données reste celui de la v2s : aucune trace de la v2t n'existe avant le jeu, la garde du 1er tour le
relaiera.

Relevés sans décider : temps normalisé médian et p90 du tour ; échéances simulées à 120 s, avec l'effet de B305 appliqué
au bras B (une réécriture qui partirait avec moins de 30 s restantes en temps normalisé est retirée) ; coût par tour au
prix de Scaleway ; réécritures aux autres causes.

## 3. Budget et arrêts

- Coût d'un tour à échéance longue : 0,165 USD en moyenne sur les 165 tours de la phase 0 (v2p à v2s, prompt v8) ; ces
  conversations réécrivent, donc plus chères : 0,20 USD. 2 × 15 × 0,20 = **6,0 USD environ. Plafond : 8 USD** (réserve
  0,50 USD par conversation). **Non établi** : le coût d'un tour de la v2t (prompt v10, base du gel) ; le registre du
  1er tour le relève, et la prévision du banc commun est recalculée sur le coût médian mesuré ici.
- Arrêts (`jouer.sh`) : plafond ; C: sous 15 Go ; mémoire sous 1 500 Mo ; garde du 402 après chaque conversation ;
  garde d'artefact après chaque conversation (`lire_eclaireur.py garde` : une réécriture pour chiffres seuls de B sans
  « none », ou un effort envoyé par A ; et, depuis le 30/10 après le go 13880, la PRÉSENCE : appels du client et de la
  trace appariés et vérification des chiffres dans la trace, sur chaque tour hors échéance, sans quoi la garde et C1
  seraient muettes ; témoin sur vraies données : 0 arrêt sur v2s, arrêt dès V-INF-13 sur v2sb, 15 tours non appariés sur
  27) ; contrôle générique du lanceur après chaque conversation (`artefacts.manques_lanceur` : trace, appels_modele,
  usage, cout_facture_usd) ; échéance réelle (`garde_echeance.py`, ajoutée le 30/10 après l'arrêt de L3 ; L2 n'en a eu
  aucune) ; premier échec d'un lanceur. La marque `reecriture_effort` n'existe que sur un tour qui
  réécrit pour les seuls chiffres : elle est contrôlée à sa première occurrence, pas forcément au 1er tour.

## 4. Au go, avant le 1er appel

1. Recopier le go de Matteo ci-dessus.
2. Demander le tour à Jarvis (base copiée et chargée par les deux bras).
3. `sh preparer_racine_a.sh <REF> <SHA> 2026-10-30_eclaireur_l2 2026-10-30_eclaireur_l3 2026-10-30_banc_commun_v2u`
   (racine A 1,2 Go et base 0,4 Go, C: vérifié au-dessus de 15 Go ; la même racine sert aux trois jeux).
4. Témoins de démarrage des deux bras (`demarrer()` vert avec la base du gel, empreintes relevées) dans
   `temoins_demarrage.jsonl`.
5. `jouer.sh <racine A>`, puis `lire_eclaireur.py lire`, puis rapport.
