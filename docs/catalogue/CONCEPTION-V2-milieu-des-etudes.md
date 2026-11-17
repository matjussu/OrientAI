# Vague 2 : entrées en cours d'études et licences pro (L2, L3, licence pro, M2) et poursuites nationales, conception

Libellé du lot changé le 17/11 à la demande de Matteo (15610) : une licence pro est une licence à part, pas une année du
milieu d'une licence. Le nom de la branche et de ce fichier ne changent pas (cités ailleurs).

Ordre 2026-11-16-1340 (périmètre C, Matteo 15538). Claudette 2, 16/11/2026. **Relue par Jarvis le 16/11 : choix 1 = A
(tranché par Jarvis par délégation, signalé à Matteo au récap du soir, renversable), choix 2 = A ; go construction.**
Mise en prod au train 1 seulement, sur go de Matteo.
Règle 13 : chaque chiffre cite sa mesure (bruts dans `_orientai-ref/v2-milieu-2026-11-16/bruts/`).

## 1. Ce que l'élève n'a pas aujourd'hui, mesuré

- Aucune entrée en L2, en L3 ni en licence pro, et 31 entrées en M2 (Dauphine) (`docs/couverture/carte_v0/mesures/`).
- Banc « avant » du 16/11 : Q03 (licences pro en alternance) FAIBLE, Q04 (BTS vers L3) MOYENNE. Q01 (L2 après une L1) et
  Q08 (entrée en M2) sont bonnes par le corpus de procédures, mais sans aucun lieu ni effectif ; Q08 promet des chiffres
  de M2 que la base n'a pas (B440).

## 2. Les sources, mesurées le 16/11

| Source | Ce qu'elle donne | Mesure |
|---|---|---|
| SISE, « principaux diplômes préparés » (`fr-esr-principaux-diplomes-...`, Licence Ouverte 2.0), année 2024-25 | une ligne par établissement public x diplôme (code SISE) x année d'études, avec les inscrits | 13 902 lignes ; L2 2 059, L3 1 909, licence pro 1 193, M1 3 102, M2 3 272, master MEEF 500 (`sise_2024_25.csv`, sha 26fddfd9a27f) |
| InserSup (déjà au verrou) | insertion par établissement x diplôme, même code SISE | licences pro : 926 des 1 092 couples (Paysage, diplôme) de SISE ont leur ligne InserSup |
| Onisep Idéo-fiches formations (ODbL, citée, décision D2 de Matteo) | poursuites d'études formation vers formation, au niveau national | 2 349 fiches, 570 avec poursuites, 2 664 liens ; 1 254 partent d'une formation que la base connaît (surtout des BTS), 287 arrivent aussi en base ; les arrivées sont surtout des licences (pro) et des masters (`onisep_fiches_formations.zip`, sha 4fc73fba123e) |
| Capacités et conditions d'entrée en L2, L3, M2 | aucune source ouverte nationale | hors de cette vague (sites, `REGLE-collecte-sites.md`) |

Raccord à la base :
- L2 et L3 : 1 330 des 2 059 L2 et 1 232 des 1 909 L3 de SISE ont la même université (Paysage) et la même mention
  qu'une licence que la base porte en L1 (Parcoursup) ;
- M2 : 2 784 des 3 272 lignes M2 tombent sur un nœud de diplôme d'établissement déjà en base (InserSup des masters) ;
- licences pro et MEEF : aucun raccord (la base n'en a pas).

## 3. Ce que la vague construit

1. **Années ouvertes** d'une formation déjà en base : un fait par année d'études (L2, L3, M2) porté par le diplôme de
   l'établissement, « 412 inscrits en L2 en 2024-25 (SISE) ». Il dit que l'année existe et combien d'étudiants y sont ;
   jamais une capacité, jamais une condition d'entrée.
2. **Fiches neuves** pour ce qui n'a aucune ancre : licences pro (1 193 lignes SISE), L3 et M2 sans L1 ni M1 en base
   (environ 680 L3 et 490 M2, à compter exactement à la construction), masters MEEF (500). Chaque fiche porte son année
   d'entrée, son établissement, sa commune, les inscrits, et l'insertion InserSup quand elle existe.
3. **Poursuites nationales** d'Onisep, en liens `poursuite_possible` entre diplômes nationaux, source citée (ODbL) :
   d'abord les 287 dont les deux bouts sont en base, puis ceux qui arrivent sur les licences pro neuves.
4. Ce que Claire dira quand une donnée manque, en raison écrite dans la base (comme pour les formations neuves du
   catalogue), sans phrase forcée par le code :
   - L2 et L3 : « capacité et conditions d'entrée : non publiées dans les jeux nationaux, chaque université fixe les
     siennes » ;
   - M2 : « capacité d'accueil en M2 : non publiée dans les jeux nationaux (MonMaster ne recrute qu'en M1) ; certaines
     universités la publient sur leur site ». Mesure du 16/11 : les 8 167 lignes de MonMaster 2025 sont toutes des
     entrées en M1 (aucun champ d'année d'entrée, aucun compte d'admis en M2) ; Dauphine publie la capacité de ses
     masters sur son site (141 fiches `univ` avec `site_capacite`), et la base la sert « selon l'université ». C'est la
     donnée qui manquait à Q08 du banc avant, où Claire promettait de chercher des capacités de M2 (B440).

## 4. Deux choix

**Choix 1, produit : une entrée en L2 ou en L3 d'une licence qui existe déjà en L1, est-ce une fiche à part ?**
- **A (recommandé)** : non. L'année s'ajoute à la fiche existante (« cette licence accueille aussi en L2 et L3 : 412 et
  380 inscrits en 2024-25 »). L'élève ne voit pas trois fois « Licence Économie, Lyon 2 » dans « Mes possibilités ».
  Fiches neuves seulement là où rien n'existe (licences pro, L3 ou M2 sans L1 ni M1, MEEF).
- B : oui, une fiche par année d'entrée. Plus simple à chercher par année, mais trois fiches presque identiques par
  licence (2 562 fiches de plus pour les seules L2 et L3 raccordées).

**Choix 2, technique : l'espace neuf de la base, commun avec V3b (écoles privées reconnues).**
- **A (recommandé)** : élargir l'espace `univ` (aujourd'hui les fiches de Dauphine) à « formation hors Parcoursup et
  MonMaster », avec un attribut `nature` (`site_universite`, `sise`, `ecole_reconnue`) qui choisit le libellé de la
  source et la raison des chiffres absents. Le moteur sait déjà servir `univ:` partout (désignation, mémoire de l'élève,
  route des fiches, panneau du site, année L2 à M2) ; les identifiants ne changent pas de forme ; le changement de code
  se limite aux libellés par nature (`src/api/forme.py`, `src/api/fiches.py`).
- B : un espace neuf avec son préfixe. Mesure du 16/11 : la liste des espaces est écrite en dur dans au moins six
  endroits du moteur (`designation.py`, `memoire.py`, `fiches.py`, `forme.py`, `outils.py`, `connaissance.py`), plus le
  site ; et la mémoire de l'élève stocke des identifiants. Plus long et plus risqué pour le même résultat.

## 5. Témoins et garanties (règle 9)

- Sans les données de la vague, la base reste à l'octet près celle d'avant (témoin canonique, comme V1a).
- Un fait d'année ouverte ne porte jamais de capacité : contrôle bloquant, levier de sabotage qui en glisse une.
- Une fiche neuve sans ligne SISE n'existe pas : contrôle, levier.
- Les raccords (Paysage et mention) sont relus sur un échantillon de 20 avant la construction finale.
- Test d'accès gratuit (licence pro, L3, M2, MEEF), puis banc éclaireur sur la base du train 1.

## 6. Effort et suite

Estimation (supposée) : 6 à 9 jours, comme au plan. Dépend des deux choix ; avec A et A, la part moteur est petite.
Ordre : choix relus, construction des années ouvertes (le plus simple, le plus de valeur sur Q01), fiches neuves des
licences pro, poursuites Onisep, puis le reste.

## 7. Détail de construction des fiches neuves (écrit le 16/11, avant le code)

Relevé sur le lot Dauphine (`src/collect/sites_universite.py`) et sur la base servie, le 16/11 :
- **Identifiant** : `univ:` suivi de 10 caractères tirés de `paysage|diplôme SISE|année`, déterministe ; le motif des
  identifiants du moteur (`univ:[A-Za-z0-9]{1,20}`, `src/api/memoire.py`, `src/api/fiches.py`) l'accepte sans changement.
- **Type** : précédent de la base, une licence pro est de type `autre`, libellé « Licence professionnelle » (les 4
  licences pro passées par Parcoursup) ; L3 et M2 sans ancre : `licence` et `master`, avec l'année dans les attributs du
  nœud (`annee`, comme Dauphine) ; MEEF : `master`.
- **Nature** : attribut `nature` du nœud, `sise` (les fiches de Dauphine restent `site_universite`, par défaut quand
  l'attribut manque, pour ne rien changer à la base servie).
- **Lieu** : commune d'implantation de la ligne SISE (code INSEE), sinon commune de l'établissement.
- **Domaine** : par le secteur disciplinaire SISE de la ligne (`sect_disciplinaire`), avec la table d'affichage SISE
  déjà utilisée pour les masters (`affiche_comme.csv`) ; une fiche dont le domaine ne se calcule pas est comptée, pas
  devinée. Contrairement aux fiches de Dauphine (conception B du lot Dauphine), une fiche `sise` est rangée dans son
  domaine national : c'est ce qui la rend trouvable par domaine et par ville (Q03 du banc avant).
- **Insertion** : la ligne InserSup du même établissement et du même code de diplôme, quand elle existe (926 licences pro
  sur 1 092 couples), par le même mécanisme de nœud que les autres fiches.
- **Contrôles** : `T-UNIV-CLE` (aujourd'hui : une clé de site) devient fonction de la nature ; une fiche `sise` doit
  porter son identifiant `sise_diplome` et son Paysage. Levier de sabotage par contrôle neuf.
- **Moteur** (`src/api/forme.py`, `src/api/fiches.py`, `RAISON_UNIV`) : libellé de la source et raison des chiffres
  absents par nature ; pour `sise` : « formation hors Parcoursup et MonMaster : capacité et conditions d'entrée non
  publiées dans les jeux nationaux ». C'est le seul endroit où `src_v2_sha` ou l'empreinte du moteur bougent : à signaler
  à Jarvis au moment du commit.

## 8. Revirement du 16/11 (Matteo 15573, relayé par Jarvis)

- **Les années ouvertes ne sont plus posées.** Aucun inscrit en L2, L3 ou M2 n'apparaît sur une fiche existante : ils
  n'apprennent rien à un lycéen, qui candidate à une licence et pas à une année, et ils pourraient laisser croire à une
  entrée possible. `graphe_annees_ouvertes` ne sert plus qu'à repérer les clés déjà en base (`poser=False`).
- **Aucune L3 n'est créée. Une M2 ou une licence pro n'est pas créée si sa mention a déjà une jumelle en base dans le
  même département.** Mesure : `relecture/RELECTURE-doublons-sise.md`, avec 26 doublons sur 30 L3 et 8 sur 30 M2 au
  premier tirage, et 0 certain sur 30 M2 au second tirage après correction. Contrôle `T-SISE-DOUBLON`, falsifié.
- Résultat : 1 086 licences pro et 181 M2 (les 2 M2 probables du second tirage sont retirées par `data/reference/sise_fiches_exclues.csv`, avec motif, décision de Jarvis par délégation). Les inscrits ne restent que sur ces fiches.
