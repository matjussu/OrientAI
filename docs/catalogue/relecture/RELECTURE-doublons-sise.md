# Relecture du risque de doublon des fiches nées de SISE (vague 2)

Ordre 2026-11-16-1340, revirement de Matteo du 16/11 (15573, relayé par Jarvis). Pour Matteo, un doublon est une erreur
en base, et c'est sa première crainte. Relecture faite par Claudette 2 le 16/11/2026, sur la base V2 construite
(`_orientai-ref/v2-milieu-2026-11-16/base_a/`), sans modèle et sans coût.

## 1. Méthode

- **Premier tirage** (`doublons_sise.py`, graine 20261116, `random.Random.sample` sur les fiches triées par id) : 30 L3 et
  30 M2 parmi les fiches créées par la première règle, qui exigeait une clé exacte (Paysage, type, mention normée)
  absente de la base. Pour chaque fiche, le script liste toutes les mentions de la base servies au même lieu (même UAI,
  même Paysage ou même commune). Je les ai complétées par des requêtes ciblées : portails STAPS de l'université,
  mention de même nom dans la commune. Le verdict est donné à la main.
- **Second tirage** (`doublons_sise_residuel.py`, graine 20261117) : 30 M2 parmi celles que le filtre corrigé garde.
  Ce tirage est indépendant du premier, qui a servi à écrire le filtre. Il mesure le doublon résiduel.
- Les sorties brutes sont dans `doublons_sise.json` et `doublons_sise_residuel.json`.

## 2. Premier tirage : L3 (30)

**26 doublons sur 30 (87 %).**

| Cause | Fiches du tirage |
|---|---|
| Portail Parcoursup de la même université : la L3 est une spécialisation du portail. Cela couvre tous les STAPS, la L3 Informatique d'Angers (portail MI), Sciences de la Terre à Sorbonne Université et Gestion à CY | 01, 07, 08, 09, 10, 11, 13, 17, 19, 20, 21, 22, 24, 29 |
| Même mention, mais un autre identifiant Paysage pour la composante (Université de Brest contre UBO, Paul-Valéry, Bourgogne Europe, UFR de Lorraine) | 03, 05, 12, 15, 23, 25, 26, 30 |
| Mention écrite autrement dans le nœud `dn:` : suffixe « APAS », libellé LLCER tronqué à 60 caractères | 02, 28 |
| Autre site de la même licence (Informatique à Montbéliard contre Besançon) ; mention renommée (Études politiques contre Science politique à Paris 8), probable | 18, 16 |

Pas de doublon trouvé : 04 et 27 (Sciences et société, Bordeaux et Caen), 06 (Humanités, Avignon), 14 (Mécanique,
Mulhouse). Même pour ces quatre fiches, rien ne dit qu'on entre en L3 sans être passé par la L1 et la L2.

**Décision appliquée : aucune L3 n'est créée.** Une L3 est une année d'une licence. On ne la rend pas sûre par un
meilleur raccord : le portail, la spécialisation et l'autre site sont des cas de sens, pas d'orthographe.

## 3. Premier tirage : M2 (30)

**8 doublons certains sur 30 (27 %), et 1 incertain.** Tous sont des co-accréditations : la même mention est portée par
un autre établissement du même département, et MonMaster la recense sous ce partenaire.

| Fiche | Jumeau en base |
|---|---|
| 41 OIVM, INSA Strasbourg | OIVM, Université de Strasbourg |
| 43 Mondes médiévaux, ENS Lyon | Mondes médiévaux, Lyon 2 |
| 44 TMR, UPHF | TMR, INSA Hauts-de-France (Valenciennes) |
| 47 SOAC, Centrale Lyon | SOAC, Lyon 1 (Villeurbanne) |
| 49 Mathématiques et applications, ENS Lyon | Lyon 1 (Villeurbanne) |
| 50 Innovation, entreprise et société, UMLP Belfort | UTBM (Belfort) |
| 55 Énergie, INSA Rouen | Énergie, Université de Rouen Normandie |
| 58 LLCER, ENS Lyon | LLCER, Lyon 3 |

L'incertain est la fiche 32 (Littérature générale et comparée, Paris Cité, avec Sorbonne Nouvelle dans Paris).

**Règle corrigée.** Une M2 n'est pas créée si un master de la base porte la même mention normée, au pluriel près, dans
le même département. Le département est celui de l'établissement ou de la commune d'implantation SISE. Sur le premier
tirage, la règle retire les 8 doublons. Elle retire aussi 7 fiches que j'avais jugées distinctes :
- 37, 56 et 57 sont probablement des co-accréditations eux aussi (Évry avec Paris-Saclay, Sciences de l'eau à Montpellier) ;
- 31, 42 et 60 sont des masters de même nom dans une autre université du département.

C'est le prix assumé : un refus plutôt qu'un doublon.

## 4. Second tirage, indépendant : M2 gardées (30)

**2 doublons certains sur 30.** Les fiches 14 et 20 (Analyse et politique économiques, Strasbourg et Saint-Étienne) ne
différaient de la fiche en base que par un S final. Correction appliquée : la comparaison se fait au pluriel près. Elle
retire 14 M2 de plus sur l'ensemble (12 « Analyse et politique économiques »).

**2 probables restent :**
- 13 : Biologie-santé à Nîmes, probablement co-accréditée avec Montpellier, dans un autre département que la règle ne voit pas ;
- 29 : Mathématiques à Sorbonne Paris Nord, à côté de « Mathématiques et applications » dans le même établissement, possible renommage.

Les 26 autres sont des mentions distinctes de tout master du département, par exemple :
- Pédagogie en sciences de la santé ;
- Sciences cognitives ;
- Journalisme, distinct d'Information-communication ;
- Finance, distinct de Monnaie, banque, finance, assurance ;
- Management, distinct de Management et commerce international.

**Doublon résiduel estimé : 2 sur 30 probables, 0 certain après la correction du pluriel.**

## 5. Licences pro

Je n'ai pas fait de tirage : la base ne contient que 4 licences pro (Parcoursup). Je les ai comparées toutes, à la
main : chacune avait sa jumelle née de SISE dans la même commune.
- Limoges : Applications web ;
- Béziers : Mécatronique, robotique ;
- Cergy : Réseaux et télécommunications ;
- Mulhouse : Conception, développement et test de logiciels, deux fiches.

Le même filtre par département s'applique aux licences pro. Il retire 6 fiches : 1 092 deviennent 1 086.

## 6. Ce que la base contient après correction

1 269 fiches neuves au lieu de 2 024 : **1 086 licences pro et 183 M2, aucune L3**. 172 M2 et 6 licences pro n'ont pas
été créées, et le décompte de chaque cause est dans `meta.fiches_sise`.

Aucun fait d'inscrits n'est posé sur une fiche existante : 0 lien ajouté depuis une fiche de la base servie. Témoin :
diff SQL table par table contre la base servie. Il ne montre que des ajouts, plus une ligne modifiée voulue : le champ
`insertion` est ouvert à l'espace `univ` pour les 1 017 licences pro qui ont leur ligne InserSup.

Contrôle `T-SISE-DOUBLON` : il refuse la base si une L3 est créée, ou si une M2 ou une licence pro a une jumelle de même
mention dans le département. Il se falsifie par les leviers `l3_creee`, `m2_coaccredite` et `lp_double` de
`ORIENTIA_SABOTAGE_FICHES_SISE`, testés dans `tests/test_fiches_sise.py`.

## 7. Ce que dit une fiche sur l'accès (point 3 de Jarvis)

Lu par `lire_fiche` sur la base construite (moteur v2w inchangé), pour Master Danse M2 (Paul-Valéry), Master MAE M2
(Poitiers) et la licence pro Tourisme et loisirs sportifs (Limoges). La fiche ne donne que le nombre d'inscrits, avec sa
définition, et l'insertion InserSup pour la licence pro. Sur l'accès, elle dit seulement ce que la donnée ne dit pas :
« l'entrée directe dépend de l'université et n'est pas publiée nationalement ; ni la capacité d'accueil, ni les
conditions d'admission ». Rien n'est inventé.

Aucune de nos sources ne dit, fiche par fiche, d'où l'on entre. Deux pistes, non faites et à décider :
- les poursuites nationales de l'Onisep, prévues dans la vague, pour les liens « après tel diplôme » ;
- pour les licences pro, la règle nationale d'accès après un bac+2, qui demande d'abord une source réglementaire relue.
