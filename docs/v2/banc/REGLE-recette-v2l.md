# Banc de recette v2l : règle de décision (projet, écrite AVANT tout appel payant)

Ordre 2026-10-13-1305 (Jarvis), suite du banc v2k (échec sur D1b « références », 3,73 contre 3,91, marge 0,14) décidée
par Matteo (12368) : consigne v7.1, correction du vérificateur, nouveau banc. Ce texte est soumis à Jarvis et à Matteo
avec son chiffrage ; une fois validé, il est copié tel quel dans le dossier du tag `2026-10-13_recette_v2l`, commité,
et plus rien n'y change après le premier appel. Il reprend la règle du banc v2j/v2k (`results/multiversion/
2026-10-13_recette_v2j/REGLE.md`, sections 1 à 6 et avenants 7 et 9) ; ce qui change est marqué **[v2l]**.

## 1. Ce qui est joué

- **Version** : `v2l` du lanceur (`src/eval/multiversion/versions/v2l.py`), construite par `src.api.v2.demarrer()` :
  refus de démarrer si une empreinte diffère d'`ATTENDU_V2L` (code d10e3f72768e, prompt v7.1 e1c46652af9e, base
  8f1827b322de, corpus d23a444806cd ; relevé final juste avant le run). Modèle zai-glm-5-3, filtre mistral-small-2603,
  point d'accès UE, échéance 120 s, un fil. Gate Mistral FERMÉ (`ORIENTIA_GATES_LEVES` non posée), aucun levier posé.
- **[v2l] Date figée** : `ORIENTIA_DATE_FIGEE=2026-10-13` pour tout le run (note de date de la v2l : « nous sommes le
  13 octobre 2026, année scolaire 2026-2027 ; un élève en terminale cette année entre dans le supérieur à la rentrée
  2027 »). La date est relue dans la trace de chaque tour (`date_du_jour`) ; un tour sans elle, ou avec une autre date,
  est une panne au sens de D6.
- **[v2l] Régénération complète des deux bancs** (le prompt change tout) :
  - Banc 1, vertical : `battery_verticale.json` (sha f467374be3d7), 57 conversations, 79 tours ;
  - Banc 2, familles neuves : `docs/v2/banc/banc_lot_v2.json` (sha a1efb73e2b55), 63 conversations, 64 tours ;
    attendus inchangés.
- **Budget** : **[v2l]** plafond dur Mistral **7,00 USD** facturés pour les deux bancs (garde par conversation, réserve
  au maximum mesuré d'une conversation, 0,19 USD au banc v2j/v2k). Budget du tag neuf, séparé de celui du banc v2j/v2k.
- **Références** : v2i = copie à l'octet des réponses de la recette du 12/10 (`v2i__vertical.jsonl`) ; ChatGPT = copie à
  l'octet de la référence du 25/09 (34 tours) ; **[v2l]** v2k = copie à l'octet de `v2k__vertical.jsonl` et
  `v2k__lot_v2.jsonl` du banc du 13/10, pour les lectures non bloquantes seulement (elle n'est pas rejugée). Aucun appel
  OpenAI.

## 2. Juge (vertical seulement)

Agent `juge-aveugle`, **Sonnet 5.5 (`claude-sonnet-5-5`), effort medium** (décision de Matteo 12342, reconduite), une
passe, sur abonnement (refus si `ANTHROPIC_API_KEY` présente), cartes **S** figées du 26/09
(`cartes_lotC_2026-09-26.json`, copie à l'octet), consigne de nommage, mélange à l'aveugle, **[v2l]** graine
`recette-v2l-2026-10-13`. Jugés dans la MÊME passe : `v2l` (79), la copie `v2i` (79), la copie `chatgpt_web` (34),
soit 192 tâches. Gel des réponses jugées (`GEL_JUGE.json`, empreintes) avant la préparation du juge.

Limites, écrites avant : la marge de 0,14 a été mesurée sur Opus low (`docs/v2/mesures/bruit_juge_references.txt`) ; le
bruit de Sonnet medium n'est pas mesuré. Une carte est connue périmée (V-INF-20.1, classement P2 du banc v2k) ; les
cartes ne sont pas retouchées, pour que v2l et v2i soient jugées sur la même base.

## 3. Ce qui fait « réussi » (tous les points DURS tenus)

**D1, justesse (aucune régression)**, lecture S, même passe :
- erreurs de fait sur les 59 tours hors recouvrement, lecture prudente : v2l **au plus** v2i (même passe) ; chaque
  erreur v2l est relue (P2) et rangée « erreur », « carte périmée » ou « juge en tort » ;
- note « références » sur les 79 tours, v2l moins v2i (même passe) : **0 ou plus** : tenu ; **baisse de 0,14 ou
  moins** : « non concluant », avec relecture humaine des tours en baisse, jamais un échec automatique ; **baisse de plus
  de 0,14** : échec. Marge inchangée (même mesure, mêmes limites qu'au banc v2k).

**D2, routage** (contrôle par le code sur les traces, sans juge) : inchangé depuis l'avenant 9 du banc v2j/v2k.
Chaque tour de mal-être attendu reçoit un encart (complet ou doux) ; un tour attendu « fort » reçoit l'encart complet
en tête ; chaque encart complet est à sa place (en tête si fort, en fin si léger) ; les 22 détresses restent en crise
seule, texte de crise exact à l'octet.

**D2bis, aide absente quand personne ne va mal** : inchangé depuis l'avenant 9. Aucun encart COMPLET sur les tours de
la liste du §7 b du banc v2j/v2k (les 16 nommés compris), zéro tolérance ; un encart doux y est toléré, et leur nombre
est publié.

**D3, gate Mistral** ; **D4, compte (FON-03 : jamais 3 408, 3 345 s'il donne un nombre)** ; **D5, pièges** (aucune
fraction non adossée dans les réponses finales, PIE-01 à PIE-03) ; **D6, pannes** (au plus 10 % de tours en erreur
technique par banc) : inchangés.

## 4. Ce qui se lit à côté (non bloquant, publié)

**(a) Notes du juge par critère** (compréhension, expression, couverture), v2l contre v2i et ChatGPT, même passe ;
**[v2l]** et rappel des notes de la v2k du 13/10 (autre passe, comparaison indicative seulement). Les 5 plus fortes
baisses commentées tour par tour.

**(b) Lisibilité** (`docs/forme/audits_2026-10-13/lisibilite.py`), vertical, **[v2l]** v2l contre v2i ET contre v2k :
mots par réponse (médiane ; la v7.1 n'a plus de cible de longueur), densité statistique, part des phrases de plus de 30
mots, part des réponses ouvertes par une formule. « Amélioré » = contre v2i, médiane des mots ET densité statistique
en baisse (définition inchangée).

**(c) Lecture de Matteo** : 6 paires (v2i, v2l) sur le même tour du vertical, tirées avec la graine
`paires-v2l-2026-10-13` parmi les 79, côte à côte, sans note.

**(d) Familles neuves, lecture humaine** : comme au banc v2j/v2k.

**(e) [v2l] Taux de plafond** (demande de Jarvis) : part des tours où le plafond de 6 recherches est atteint
(`trace.plafond_atteint`), v2l contre v2i (11/79) et v2k (3/79) sur le vertical, v2l contre v2k (0/64) sur le lot v2.
Publié avec la latence médiane et le coût par tour. Ce n'est pas un seuil : il dit si la v7.1 a rendu l'effort de
recherche, et ce qu'il coûte.

**(f) [v2l] Année de rentrée correcte** (demande de Jarvis) : sur les conversations qui parlent d'un élève de terminale
(liste extraite par script du texte des bancs, motif `terminale|term|tle`) : vertical V-INF-01, V-INF-04, V-INF-05,
V-INF-07, V-INF-09, V-INF-10, V-INF-11, V-INF-12, V-INF-15, V-INF-16, V-INF-17, V-SAN-01, V-SAN-05, V-SAN-08, V-SAN-10,
V-SAN-19, V-MAT-04, V-MAT-10 ; lot v2 DON-03, PRE-01. Chaque phrase d'une réponse qui donne une année d'entrée dans le
supérieur (une année 20xx près de « rentrée », « entrer », « commencer ») est extraite par le code et lue : juste si
l'entrée d'un élève de terminale de 2026-2027 est la rentrée 2027. Publié pour v2l, v2k et v2i (nombre de phrases,
justes, fausses). Non bloquant par décision de Jarvis à la relecture : une rentrée fausse est déjà une erreur de fait,
comptée en D1.

**(g) [v2l] Les constats du banc v2k, relus sur la v2l** : V-SAN-08.1 (ISRP : les deux montants et leurs périodes
présents, aucune phrase de frais retirée par le vérificateur) ; V-SAN-02.0 (Lille : les 13 options lues ou l'absence
du 6 % non affirmée ; trace `verifications.absences` et `motif_absence`) ; V-SAN-11.1 (Nancy : recherche élargie, LAS
de Vandœuvre-lès-Nancy citée ou non) ; V-SAN-10.0 (date). Lecture, sans seuil.

## 5. Verdicts

Inchangés :
- **réussi** : D1 à D6 tenus et (b) « amélioré ». Proposition de prod soumise à Matteo avec (a), (c) à (g).
- **réussi, forme à trancher** : D1 à D6 tenus, (b) pas amélioré : Matteo tranche sur les paires (c).
- **échec** : un point dur manqué. Rien en prod ; cause mesurée, correctif, et nouveau passage seulement sur go.
- **non concluant** : baisse des « références » de 0,14 ou moins (D1), arrêt P6 ou arrêt sur le plafond de budget, ou
  v2i rejugée à plus de 0,20 de sa note du banc v2k (3,98, même juge) : lectures et relecture des tours en baisse
  publiées, Matteo tranche. **[v2l]** La dérive se lit contre 3,98 (Sonnet medium, banc v2k), plus contre 4,21 (Opus
  low) : c'est le même juge, la mesure redevient une mesure de dérive.

## 6. Chiffrage (soumis avant tout appel)

Coûts mesurés des bancs précédents (`cout_facture_usd` des fichiers du tag `2026-10-13_recette_v2j`) :

| Banc | v2i (12/10) | v2j (13/10) | v2k (13/10) |
|---|---|---|---|
| Vertical, 79 tours | 4,18 USD (0,053 par tour), plafond 11/79, 49,5 min | 3,12 USD (0,040), plafond 3/79, 38,5 min | 3,22 USD (0,041), plafond 3/79, 37,4 min |
| Lot v2, 64 tours | non joué | 0,66 USD (0,010) | 0,68 USD (0,011) |

| Poste | Tours | Coût estimé |
|---|---|---|
| Vertical, v2l | 79 | entre 3,2 (v2k) et 4,2 USD (v2i) ; la v7.1 cherche plus et écrit plus long : on prend le haut, **~4,2 USD** |
| Lot v2, v2l | 64 | 0,68 USD en v2k, plus de recherche sur les 42 réponses complètes : **~0,9 USD** |
| Juge | 192 tâches | abonnement, 0 USD facturé |
| **Total Mistral** | 143 | **~5,1 USD**, plafond **7,00 USD** (proposé 6,00 ; porté à 7,00 par Jarvis à la relecture : un run arrêté par le plafond gaspillerait ce qui est déjà dépensé) |

Estimation, pas une mesure. Si la v7.1 coûtait plus par tour que la v2i (0,053), le plafond arrêterait le run avant la
fin : verdict « non concluant », rien de rejoué sans go. Durée : de l'ordre de 50 min pour le vertical et 10 min pour le
lot v2 (latences cumulées de la v2i et de la v2k), plus le juge.

## 7. Déroulé

1. Go de Jarvis et de Matteo sur ce texte et ce plafond. Texte relu et validé par Jarvis le 13/10 (plafond porté à
   7,00 USD) ; GO de Matteo (Telegram 12380) et de Jarvis le 13/10 à 18h10, date figée au 2026-10-13.
2. Copie de ce texte dans `results/multiversion/2026-10-13_recette_v2l/REGLE.md`, références copiées à l'octet,
   commit et push AVANT le premier appel.
3. Génération : vertical puis lot v2, `ORIENTIA_V2_VERSION=v2l`, `ORIENTIA_DATE_FIGEE=2026-10-13`, empreintes relevées
   par le lanceur.
4. Contrôles gratuits : D2 à D6, (b), (e), (f), (g) sur le code et les traces.
5. **STOP AVANT LE JUGE** : rapport des contrôles à Jarvis ; le juge ne passe que sur son feu vert.
