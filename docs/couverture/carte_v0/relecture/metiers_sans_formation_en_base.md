# Relecture : les métiers Onisep dont la formation requise n'a aucune action en base

16/11/2026. Entrées : Onisep Idéo-fiches métiers du 15/09/2026 (1 124 métiers) ; Onisep actions du supérieur du
20/10/2026 (`a0aa9c8070aa`) ; base servie `2e86c1b31161` ; rapprocheur de `mesures/compare_onisep.py`.

Sur 1 124 métiers (`mesures/mesure_metiers.json`) :
- 782 ont au moins une formation minimale requise présente en base ;
- 137 n'ont aucune formation requise dans la fiche Onisep ;
- 150 ont une formation requise hors du supérieur (CAP, bac pro, ou formation absente du fichier du supérieur) ;
- **55 ont une formation requise dans le supérieur, mais aucune action de cette formation n'est en base.**

Les 55, rangés par la famille Onisep la plus fréquente de leurs actions (calcul fait en ligne de commande le 16/11 sur ces entrées, non versionné en script) :

| Métiers | Famille de la formation requise | Exemples |
|---|---|---|
| 15 | concours et fonction publique | officier de police, gardien de la paix, juge des enfants, directeur d'hôpital |
| 8 | école spécialisée, titre RNCP | machiniste plateau, réalisateur 3D, auxiliaire vétérinaire, pilote de ligne |
| 5 | licence professionnelle | ludothécaire, agent d'opérations aériennes, mandataire judiciaire |
| 4 | certificat d'école (non reconnu) | maquilleur artistique, animateur de radio et de télévision |
| 4 | sport (DE, DES) | moniteur de ski, guide de haute montagne |
| 4 | art et design | réalisateur de films, chef d'orchestre, chorégraphe |
| 4 | école d'ingénieurs | ingénieur papetier, ingénieur réservoir |
| 3 | autre diplôme d'État | IESSA, mécanicien marine navigant, expert automobile |
| 2 | santé | **ostéopathe**, chiropracteur |
| 2 | diplôme d'université | gendarme, agent hydrothermal |
| 2 | architecture | architecte du patrimoine, architecte-ingénieur |
| 1 | diplôme visé | contrôleur aérien |
| 1 | label CGE | ingénieur projet hydrogène |

**Ce qu'on en tire** : les vrais trous du sens « je veux devenir X » sont les **concours de la fonction publique**
(15 métiers, aucun en base, hors du périmètre des formations au sens strict), les **écoles privées** (titres RNCP,
certificats) et les **licences professionnelles**. Ostéopathe, que le banc à sec donne « non » (Q26), est l'un de ces
cas : les écoles d'ostéopathie agréées ne sont pas en base.

**Réserve** : « aucune action en base » est mesuré par le rapprocheur de la carte, qui surestime la couverture (une
fiche de la même famille au même UAI suffit). Ces 55 sont donc des absences sûres, pas une liste complète.
