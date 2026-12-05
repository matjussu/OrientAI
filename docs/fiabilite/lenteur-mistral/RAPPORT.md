# Rester chez Mistral quand il est lent : ce que coûte et ce que rapporte la bascule (ordre 2026-12-05-1100)

Ordre 2026-12-05-1100 (Jarvis), sur la phrase de Matteo du 04/12 (Telegram 16476) : « on va beaucoup trop passer par le
secours, les lenteurs de Mistral ne sont pas vraiment de notre ressort. Je trouve la règle trop hard. »

Lot de lecture, gratuit. Aucun appel payant, aucun banc, aucun code du moteur modifié, aucune prod rejouée. Tous les
chiffres sortent de `mesure_lenteur.py` (sortie : `mesure_lenteur_sortie.txt`, sections 1 à 6), qui lit les journaux
et traces archivés par `corpus.py`. Rejouer :

    python3 -I docs/fiabilite/lenteur-mistral/mesure_lenteur.py > docs/fiabilite/lenteur-mistral/mesure_lenteur_sortie.txt

Tout ce qui porte sur « ce qui se serait passé » est une estimation, avec son hypothèse écrite à côté. Le dépôt est
public : les tours sont nommés par le numéro de la question dans la séance du 01/12 (`analyse.lire()`), jamais par leur
identifiant de requête, et rien d'une question d'élève n'est recopié ; seuls des comptes et des durées sortent des
journaux.

## La page pour Matteo

**Ma recommandation : abaisser le seuil de lenteur de moitié (de 20 à 10 jetons par seconde), et ne rien changer
d'autre.** Concrètement, on ne bascule plus sur un Mistral qui écrit lentement mais écrit, seulement sur un Mistral qui
se traîne vraiment. C'est une seule constante dans le code (`DEBIT_MIN_JETONS_S`, `src/api/flux_mistral.py`), et le
retour en arrière est la même constante.

Ce que disent les journaux :

1. **Le secours sert surtout pour les silences, pas pour les lenteurs.** Sur 94 questions servies en prod depuis
   B685 (dont 82 de la séance du 01/12), 23 sont passées par le secours : 16 parce que Mistral s'est tu, 7 parce
   qu'il était lent. Si on ne basculait plus jamais sur lenteur, on passerait de 24,5 % à 17 % de questions par le
   secours, pas à zéro. Si l'impression est « beaucoup trop de secours », le gros du levier est le silence.
2. **Le secours ne sauve pas bien les lenteurs.** Sur les 7 questions basculées pour lenteur, Scaleway a répondu 3
   fois (en 142 à 198 s) ; les 4 autres ont été coupées quand même, Scaleway étant trop lent ou arrivé trop tard.
3. **Il y a deux sortes de lenteur.** 3 cas sur 7, Mistral se traînait (3 à 6 jetons par seconde) : rester ne
   pouvait rien donner, il n'aurait pas écrit le quart d'une réponse dans le temps restant. 4 cas sur 7, il écrivait
   à 12 à 20 jetons par seconde, et pour les deux dont on a la mesure sur une minute entière, l'appel était en fait
   rapide (67 et 27 jetons par seconde sur une minute) avec un creux de 20 secondes à la fin. C'est sur ces 4 cas que
   la règle est trop dure, et c'est eux seuls que le seuil à 10 laisse chez Mistral.
4. **On ne sait pas si un creux se referme.** Un seul appel du corpus est descendu presque au seuil sans le franchir
   (20,8 jetons par seconde) : il a fini normalement, à 91 jetons par seconde de moyenne. Avant B685, quand rien ne
   basculait, 8 tours sur 11 qui avaient un appel lent ont quand même répondu. Ce sont des indices, pas une preuve.

Ce que coûte la recommandation, sur les 94 questions : 4 bascules de moins (secours de 24,5 % à 20,2 %).
- Si Mistral reprend après son creux : 2 réponses gagnées (deux questions coupées aujourd'hui répondraient vers 90 et
  140 s).
- S'il reste lent jusqu'au bout : 2 réponses perdues (deux questions auxquelles Scaleway a répondu en 142 et 191 s
  seraient coupées à 210 s).
- L'argent ne compte pas ici : 0,06 USD économisés sur les 94 questions.

Pourquoi pas plus doux :
- « Jamais de bascule sur lenteur » laisse aussi les 3 Mistral qui se traînaient, dont un que Scaleway a sauvé
  aujourd'hui.
- « Garder seulement le plancher sur une minute » bascule ces mêmes cas 30 s plus tard, et cette réponse sauvée
  arrivait à 198 s : elle serait coupée.
- « Tolérer tant que le débit permet de finir » ne sauve rien : à moins de 20 jetons par seconde, 210 s ne suffisent
  jamais à une réponse (il en faut environ 3 500 jetons, soit 175 s au mieux, depuis le début du tour).

Faut-il un banc payant pour trancher ? Non. La lenteur de Mistral ne se provoque pas : 1 tour lent sur 64 aux bancs
archivés. Pour en voir 10, il faudrait environ 640 tours, soit environ 45 USD, et seulement si Mistral a un mauvais
jour pendant le banc. Le seuil à 10 en prod répond à la question lui-même : chaque cas resté chez Mistral écrit dans
le journal s'il a fini, et en combien.

## 1. Déjà fait ailleurs ?

- **Conception des seuils : `docs/fiabilite/b685/MESURE.md`** (24/11).
  - Le seuil de 20 jetons par seconde sur 20 s de temps actif (1 548 caractères) a été posé dans le « trou » entre
    les lents observés le 24/11 et les appels normaux. Les lents allaient de 4,2 à 14,4 jetons par seconde, en débit
    moyen sans flux, premier octet compris. Les appels normaux étaient au moins à 38,2 jetons par seconde (77 appels
    en flux du 20/10).
  - Le plancher réel (10 jetons par seconde sur 60 s réelles, 2 322 caractères) ferme la brèche des rafales espacées.
  - Ce que B685 laissait non établi (section 7) : la variabilité à l'intérieur d'un appel normal. Elle porte B706.
  - La présente mesure est la première qui lit des fenêtres réelles d'appels basculés.
- **Rejeu papier du lot 2** : `docs/fiabilite/lot2-secours/rejeu_papier.py`, option 2 « secours réservé aux vraies
  pannes ». Il estimait déjà qu'un Mistral lent laissé seul finirait au-delà de 210 s pour 4 des 6 lents du 01/12.
  Deux limites, levées ici :
  - il prenait le débit de la fenêtre minimale comme débit de tout l'appel, ce que la fenêtre de 60 s réelles dément
    pour deux cas sur trois (section 3 ci-dessous) ;
  - il ne regardait que le 01/12.
- **Relance (#388, fusionnée le 05/12, éteinte par défaut)**, `docs/fiabilite/lot2-secours/RELANCE.md` : Claire ne relance plus Mistral sur
  lenteur, seulement sur silence, et seulement s'il reste 89 s au secours. Elle ne touche pas au seuil de lenteur ;
  les deux sont indépendants.
- **Backlog** :
  - B706 (variabilité dans un appel normal : « une bascule à tort constatée fait relire le seuil »), c'est cette
    relecture ;
  - B688 (surveillance de la semaine, bascules pour lenteur comptées à part) ;
  - B708 (aucun débit minimal chez Scaleway) : explique pourquoi un Scaleway lent en secours attend l'échéance.

## 2. Combien de questions passent par le secours, et pourquoi (sortie, section 1)

Corpus : tous les tours servis sous le transport en flux de B685 (un appel au moins porte `silence_max_s`), lus dans
les journaux et traces archivés.
- Dédoublonnage : par la suite (fournisseur, durée, premier octet) des appels. Le `.log` du serveur et le `.json` du
  lanceur d'un même banc portent les mêmes tours.
- 9 sources de prod et 7 de banc ont été listées par recherche du champ `fenetre_min_car` dans `results/` et `ref/` ;
  la liste figée est dans `corpus.py`.

| | tours | par le secours | silence sans octet | silence en écrivant | lenteur | panne franche |
|---|---|---|---|---|---|---|
| prod | 94 | 23 (24,5 %) | 11 | 5 | 7 (7,4 %) | 0 |
| bancs | 64 | 3 (4,7 %) | 0 | 2 | 1 (1,6 %) | 0 |

- **82 des 94 tours de prod viennent d'une seule journée**, la séance simulée du 01/12 (rapport #380). Les 12 autres
  sont des témoins de mise en prod et le contrôle du 03/12. Le taux de prod est donc celui d'un jour chargé, pas une
  moyenne de semaine.
- Les bancs tournent depuis ce PC, à d'autres heures, et voient 5 fois moins de bascules. Non établi : si l'écart
  tient à l'heure, à la charge ou au hasard.
- Trois tours de prod sont allés à l'échéance chez Mistral sans basculer (01/12) : aucun n'était lent. Leur plus
  petite fenêtre active était de 1 607, 6 773 et 3 672 caractères ; ce sont des raisonnements longs, qu'aucune règle
  de lenteur ne touche.

## 3. Chaque bascule sur lenteur (sortie, sections 2 et 3)

- **Débit au jugement** : la fenêtre de 20 s actives qui a déclenché, en jetons par seconde (caractères / 3,87 / 20).
  C'est aussi la plus petite de l'appel, puisque la bascule a lieu à la première fenêtre sous le seuil.
- **60 s réelles** : la plus petite fenêtre d'une minute, connue seulement si l'appel a duré plus de 60 s après son
  premier octet.
- **Reste** : 210 s moins le début de l'appel lent et sa durée.
- **Écrit par Scaleway** : ce qu'il a écrit pour la suite du même tour (même modèle, mêmes messages). C'est
  l'estimation du travail qui restait ; ce que Mistral avait déjà écrit n'est pas retranché, le journal ne le garde
  pas.

| cas | début de l'appel lent | débit au jugement | 60 s réelles | reste | écrit par Scaleway | Mistral fini à ce débit ? | aujourd'hui |
|---|---|---|---|---|---|---|---|
| 01/12 n°14 | 29 s | 19,9 | - | 143 s | rien (coupé) | non probable (2 844 jetons possibles, moins qu'une rédaction médiane de 3 498) | coupé, vide |
| 01/12 n°20 | 1 s | 6,0 | - | 173 s | 14 949 | non (il faudrait 2 488 s) | réponse, 198 s, 0,178 USD |
| 01/12 n°21 | 1 s | 2,9 | - | 183 s | au moins 16 301 | non | coupé, vide, 0,145 USD |
| 01/12 n°59 | 66 s | 15,4 | - | 106 s | 9 323 | non (605 s) | réponse, 191 s, 0,079 USD |
| 01/12 n°68 | 51 s | 2,7 | **116** | 51 s | rien (coupé) | non au creux ; oui à 116 jetons/s | coupé, fiches |
| 01/12 n°69 | 12 s | 12,6 | **67** | 113 s | 7 299 | non au creux (577 s) ; oui de justesse à 67 jetons/s (fin vers 207 s) | réponse, 142 s, 0,113 USD |
| 03/12, contrôle | 44 s | 14,7 | **27** | 90 s | rien (5 s de reste) | non, même à 27 jetons/s | coupé, fiches |
| banc v12 | 23 s | 19,5 | - | 162 s | 11 197 | non (575 s) | réponse, 104 s, 0,220 USD |

- **Verdict au débit du jugement** : Mistral n'aurait fini dans aucun des 8 cas.
  - Le reste du délai, à ce débit, permet d'écrire de 138 à 3 152 jetons.
  - Une rédaction médiane de Mistral le 01/12 en fait 3 498 (57 appels), un tour entier 6 901 (médiane de 57 tours).
- **Mais ce débit est celui d'un creux, pas de l'appel.** Pour les trois appels qui ont duré plus d'une minute, la
  plus lente minute réelle allait de 27 à 116 jetons par seconde, soit 2 à 43 fois le débit du creux. Les trois ont
  basculé sur une fenêtre de 20 s actives en fin d'appel, après une à deux minutes d'écriture normale.
- **Côté secours** : sur les 7 cas de prod, Scaleway a répondu 3 fois (142 à 198 s, 0,079 à 0,178 USD par tour) et
  a été coupé 4 fois.
  - n°14 et n°68 du 01/12 : coupé à l'échéance sans rien rendre.
  - n°21 : la troisième reprise a été coupée.
  - le contrôle du 03/12 : premier octet en 0,96 s, coupé faute de temps, 5 s après une relance lente (le défaut que corrige
    #388).
  - Un appel interrompu chez Mistral est facturé en plus (entrée sans cache, rapport #380, section 1).
  - Qualité des réponses de Scaleway : non jugée ici.

## 4. Avant B685, rien ne basculait (sortie, section 4)

Jusqu'au 25/11, un Mistral lent allait au bout. Lus dans les bancs v2w du 15 au 24/11 (`results/multiversion/`) et
les témoins de prod du 24/11, il y a 11 tours avec un appel d'au moins 21 s sous 20 jetons par seconde de débit moyen :
- 8 ont répondu (durée médiane 102 s), 3 ont été coupés ;
- les appels lents écrivaient peu : médiane 510 jetons, de 127 à 2 992.

Ce n'est pas comparable terme à terme : sans flux, le débit moyen compte le premier octet, et on ne sait pas si ces
appels étaient lents d'un bout à l'autre ou muets puis rapides (B685, section 7). C'est un indice que rester ne coupe
pas toujours, pas une mesure de ce que ferait Mistral aujourd'hui.

## 5. Les appels qui ont frôlé le seuil (sortie, section 5)

Sur les 97 appels Mistral aboutis qui ont duré au moins 20 s actives :
- la plus petite fenêtre était de 1 607 caractères (20,8 jetons par seconde, 59 caractères au-dessus du seuil) ;
- cet appel a fini en 109,8 s avec 9 979 jetons, 91 jetons par seconde de moyenne ;
- tous les autres sont au-dessus de 2 799 caractères (36 jetons par seconde) ; la médiane est à 9 817.

Deux conséquences :
- la règle d'aujourd'hui ne frôle presque jamais un appel normal, et l'abaisser à 774 caractères ne change rien pour
  eux ;
- le seul creux observé qui n'a pas basculé s'est refermé. C'est un cas, pas une loi : c'est ce que le seuil à 10
  mesurera en prod.

## 6. Les règles plus douces (sortie, section 6)

| règle | ce qu'elle fait | bascules sur lenteur évitées (prod) | secours (prod) |
|---|---|---|---|
| R0 | aujourd'hui : 20 jetons/s sur 20 s actives, ou 10 sur 60 s réelles | 0 sur 7 | 23 sur 94, 24,5 % |
| **R1** | **fenêtre active à 10 jetons/s (774 caractères), plancher réel inchangé** | **4** | **19, 20,2 %** |
| R2 | tolérer tant que le débit permet une rédaction médiane dans le reste du délai | 0 | 23, 24,5 % |
| R3 | jamais de bascule sur lenteur (silence de 15 s gardé) | 7 | 16, 17,0 % |
| R4 | plancher réel seul (fenêtre active retirée) | 5 (les 2 lents restants basculent 30 et 35 s plus tard) | 18, 19,1 % |

Pour chaque tour resté chez Mistral, trois estimations de la suite :
- **creux** (pessimiste) : le débit qui a déclenché tient jusqu'au bout ;
- **60 s** : le plus bas débit sur une minute réelle, connu pour 3 cas ;
- **médian** (optimiste) : Mistral reprend ses 168 jetons par seconde du 01/12 juste après le creux.

Le besoin est ce que Scaleway a écrit pour la suite, ou au moins une rédaction médiane s'il a été coupé.

| règle | creux : sauvés / perdus, secondes | 60 s : sauvés / perdus / inconnus | médian : sauvés / perdus, secondes |
|---|---|---|---|
| R1 | 0 / 2, +85 s | 0 / 0 / 2 | 2 / 0, -225 s |
| R2 | 0 / 0 | 0 / 0 / 0 | 0 / 0 |
| R3 | 0 / 3, +96 s | 1 / 0 / 4 | 4 / 0, -410 s |
| R4 | 0 / 3, +96 s | 1 / 1 / 2 | 3 / 1, -245 s |

- « Sauvés » : coupés aujourd'hui, réponse sous la règle. « Perdus » : réponse aujourd'hui, coupés sous la règle.
- Secondes : somme des écarts de durée des tours touchés.
- Économie : coût Scaleway évité moins coût Mistral de la même suite, 0,057 USD pour R1 et R4, 0,152 USD pour R3, sur
  94 questions.

**Ce qui est établi** :
- les comptes de bascules par motif ;
- l'issue réelle de chaque bascule ;
- le débit au jugement et, pour 3 cas, sur une minute ;
- qu'au débit du creux aucun Mistral n'aurait fini ;
- que R2 ne peut rien sauver. Sous 20 jetons par seconde, il faut au moins 175 s pour 3 498 jetons, plus que ce qui
  reste à n'importe quel moment de bascule observé (51 à 183 s) ;
- que R4 retarde de 30 s la seule lenteur sauvée par le secours (n°20 du 01/12, 198 s), donc la coupe.

**Ce qui ne l'est pas** :
- si un creux de 20 s se referme : un témoin qui s'est refermé (section 5), deux minutes rapides avant le creux pour
  2 cas, aucun appel lent observé au-delà de sa bascule ;
- le travail qui restait vraiment à Mistral : Scaleway écrit plus que Mistral pour la même demande (rédaction médiane
  4 991 contre 3 498 jetons le 01/12, rejeu papier), et ce que Mistral avait déjà écrit n'est pas connu ;
- la fréquence hors du 01/12 : 82 des 94 tours viennent de ce jour.

**Banc payant pour trancher : non recommandé.**
- La lenteur ne se provoque pas : 1 tour lent sur 64 aux bancs archivés.
- Pour 10 cas, environ 640 tours à 0,074 USD (prix réaliste à cache froid, B683), soit environ 47 USD, sans garantie
  que Mistral soit lent ce jour-là.
- R1 en prod donne la mesure gratuitement : chaque appel resté chez Mistral journalise sa durée, sa sortie et ses
  fenêtres.

## 7. Recommandation

**R1 : `DEBIT_MIN_JETONS_S` de 20 à 10 dans `src/api/flux_mistral.py`, plancher réel inchangé.**

- **Elle vise exactement ce que Matteo trouve trop dur.** Ce sont les 4 bascules sur 7 où Mistral écrivait encore à
  12 à 20 jetons par seconde. Pour 2 des 4, la minute réelle montre un appel rapide avec un creux final.
- **Elle garde la bascule là où rester ne peut rien.** Pour les 3 Mistral qui se traînaient (2,7 à 6,0 jetons par
  seconde), le reste du délai permettait au plus 1 038 jetons. Elle les garde au même moment qu'aujourd'hui, ce que
  R4 ne fait pas.
- **Le risque est borné et se mesure tout seul.** Au pire, 2 réponses perdues sur 94 ; au mieux, 2 gagnées. Les
  données ne départagent pas, la prod le fera.
  - Relire au bout d'une semaine chaque appel Mistral dont la fenêtre active est passée sous 1 548 caractères sans
    basculer : a-t-il fini, en combien ?
  - Revenir à 20 si plus de la moitié de ces tours sont coupés là où le secours aurait répondu.
  - Ce suivi est B855.
- **Ce n'est pas le levier du volume de secours.** 16 bascules sur 23 sont des silences. Si l'objectif est
  « nettement moins de secours », c'est la relance sur silence (#388, en prod depuis le 05/12 mais éteinte ; la rallumer est la décision de Matteo) qui joue. Elle
  reste non établie : aucune relance réussie observée.

Ce que la recommandation engage, hors de ce lot :
- un changement de code dans `src/api/flux_mistral.py`, qui touche `src/` : la fusion déploie seule (CLAUDE.md du
  dépôt, section 7) ;
- les tests du flux (`tests/api/test_flux_mistral.py`) citent 1 548 et devront suivre ;
- `src_v2_sha` inchangé (`src/api` hors empreinte) ;
- sur go de Matteo seulement.

## 8. Fichiers

- `corpus.py` : la liste des journaux lus, le dédoublonnage.
- `mesure_lenteur.py`, `mesure_lenteur_sortie.txt` : toutes les tables de ce rapport.
- Réutilisés sans changement : `results/capacite/2026-12-02-lecture-journal-01-12/analyse.py` (PR #380, prix et
  journal du 01/12), `ref/controle-trace-2026-12-03/journal_controle.txt` (hors dépôt, `CLAIRIERE_REF`).

## 9. Mise en œuvre : seuil à 10 (ordre 2026-12-05-1203)

Décisions de Matteo du 05/12 (16498, « double A ») : oui au seuil à 10 (16496) ; relance rallumée (16497, réglée par
Jarvis à 12h02, déploiement c08ea698).

**La fusion de cette PR redéploie la prod** : elle touche `src/api/` (CLAUDE.md du dépôt, section 7).

- **Code** :
  - `DEBIT_MIN_JETONS_S` passe de 20 à 10 dans `src/api/flux_mistral.py`. La fenêtre de 20 s actives coupe sous 774
    caractères au lieu de 1 548.
  - Plancher réel (10 jetons/s sur 60 s réelles, 2 322 caractères) et silence (15 s) sont inchangés.
  - Nouveau levier de sabotage `seuil_d_avant` (déclaré dans `cerveau.SABOTAGES`) : il remet le seuil de 20.
- **`src_v2_sha` inchangé** : 52851797606f sur la tête, celui que sert la prod depuis la fusion de #390 (relevé le 05/12 à 13:52Z). Le diff ne touche que `src/api` (hors
  empreinte).
- **Retour arrière** : la constante remise à 20 (une ligne), ou le revert du commit eff3cad5. Dans les deux cas, la
  fusion redéploie.
- **Où le 20 était porté** :
  - le code (constante, commentaires) ;
  - `/health` (`v2.cerveau.debit.jetons_s` et `caracteres_min`), qui dira 10 et 774 après le déploiement ;
  - `tests/api/test_cerveau.py` (bloc `/health` attendu) et `tests/api/test_flux_mistral.py` (témoin de marge, témoin
    `pause_comptee`).
  - Le canary et la garde de version ne lisent pas le bloc `debit` : ni l'un ni l'autre ne rougit au changement.
    Conséquence : rien ne signale si la prod tourne encore à 20 ; le témoin de mise en prod est `/health`.
  - Docs datées, laissées telles quelles (ce sont des mesures à leur date) : `docs/fiabilite/b685/MESURE.md` et
    `PROCEDURE-prod.md`, `docs/prod/PROCEDURE-cerveau-mistral.md`, `docs/prod/surveillance-cerveau-mistral/`, la
    section 1 du CLAUDE.md du dépôt (statut de B685, à compléter par l'entrée de mise en prod).
- **Tests** (`tests/api/test_flux_mistral.py`, garantie M8) :
  - aux 4 débits relâchés (12,6 ; 14,7 ; 15,4 ; 19,3), une réflexion de 150 s va au bout. Sous `seuil_d_avant`, elle
    bascule une fenêtre après le premier octet. 19,3 au lieu de 19,9 : la cadence factice arrondit chaque paquet, et à
    19,8 la fenêtre comptait 1 558 caractères, au-dessus de l'ancien seuil, donc le témoin ne rougissait pas ;
  - aux 3 débits gardés (2,7 ; 2,9 ; 6,0) et à 9, l'appel bascule toujours. Sous `lenteur_ignoree`, il va au bout ;
  - un creux de 30 s à 12,6 entre deux phases à 100 jetons/s (la forme du n°69) ne bascule plus. Sous `seuil_d_avant`,
    il bascule dans le creux ;
  - un appel resté à 15 jetons/s porte au journal sa fenêtre (entre 774 et 1 548). Fini, il porte sa durée sans échec ;
    à l'échéance, `ReadTimeout`, sans bascule ;
  - témoin `pause_comptee` : au seuil de 10, une pause comptée entière ne fait plus basculer à 38,2 jetons/s (1 264
    caractères). Le témoin est porté à 20 jetons/s, où il rougit.
- **Rejeu sur le papier** (`suivi_seuil.py rejeu`, qui lit le seuil dans le code ; sortie `suivi_seuil_rejeu.txt`) :
  des 7 lenteurs, 4 restent chez Mistral (n°14, 59, 69 du 01/12 et le contrôle du 03/12) et 3 basculent toujours
  (n°20, 21, 68).
- **Suivi en prod** : `suivi_seuil.py suivi <journal Railway>` liste les appels passés entre 774 et 1 548 caractères,
  « resté, a fini en N s » ou « resté, pas fini », avec l'issue du tour. Le journal portait déjà tout ce qu'il faut :
  rien n'est ajouté au code. Témoin sur le journal du 01/12 avec un plafond à 1 700
  (`suivi_seuil_temoin_01-12.txt`) : il trouve l'appel à 1 607 caractères qui a fini en 109,82 s.
- **Réglages** :
  - `scripts/reglages_prod.env` porte `ORIENTIA_CERVEAU_RELANCE=1` ;
  - le `/health` réel du 05/12 (13:52Z, après la fusion de #390) est en fixture (`tests/fixtures/health_prod_v2_2026-12-05.json`) ;
  - les tests de la garde de version sont réalignés : l'ancien fichier de réglages rougit contre la prod du jour
    (vérifié sur une copie jetable : 2 tests rouges).
