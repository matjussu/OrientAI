# Carte v1 : lignes proposées au backlog, famille « donnée manquante »

Ordre 2026-11-30-1825, Claudette 1, 30/11. **Propositions seulement** : `docs/couverture/BACKLOG.md` n'est pas touché
(Claudette 2 le restructure). Numéros provisoires L1 à L5, à renuméroter à l'intégration. Mesures : `RAPPORT.md`,
section 5, base servie `9956b97769a3`.

| # | Sujet | Mesure | Proposition |
|---|---|---|---|
| L1 | Aucun salaire après un BTS | 14 625 BTS en base, 0 avec un salaire (`mesures/mesure_base_9956b97769a3.json`, 30/11) ; aucun salaire dans les jeux InserJeunes lus le 12/10 (B59) ; le site InserJeunes n'a pas été relu | Relever si une source ouverte publie un salaire par spécialité de BTS (national au moins) ; sinon, raison écrite à l'affichage (« aucune source publique ») |
| L2 | Rythme de l'alternance inconnu | 11 235 formations en apprentissage (`mesures/mesure_publics_9956b97769a3.json`), aucun champ de rythme (banc à sec Q22, `banc_a_sec/resultats_9956b97769a3.json`) | Chercher une source (catalogue de l'apprentissage, pages Parcoursup en cache) ; source non identifiée au 30/11 |
| L3 | MonMaster : session 2025 servie | 8 167 masters, `derniere_session` = 2025 (relevé du 30/11 sur la base servie) | Relever la date de parution du jeu MonMaster 2026 (le plan note « l'an dernier : 04/12 », non vérifié) et l'ajouter au train qui suit sa parution |
| L4 | Réussite en licence par université absente | 3 172 licences en base ; aucun indicateur de réussite hors santé (banc Q05) | Vérifier la source supposée (indicateurs de réussite en licence publiés par le ministère : grain, licence, millésime) avant tout lot |
| L5 | « Mastère spécialisé » : Claire ne sait pas le définir | 415 MS et MSc chez l'Onisep, 0 en base ; aucun concept sur les labels CGE (banc Q20) | Un concept relu (label de la CGE, pas un diplôme d'État, différence avec le master), sans les formations ; dépend de la décision 4 de la v0 seulement pour les formations |

Lignes existantes que la carte v1 met à jour (pour l'intégration, sans les modifier ici) :

- **Fermées ou en grande partie** : B423 (licences pro : 1 091 fiches, 653 des 810 de l'Onisep), B425 (poursuites
  nommées : 14 118 fiches, au niveau du diplôme national), B426 (licence professorat des écoles : 149 fiches de
  licence), B430 (9 filières SCEI, 38 écoles de commerce après prépa avec places), B432 (1 124 métiers ; 787 métiers
  « devenir X »), B433 pour sa part salaire (885 métiers).
- **En partie** : B424 (181 M2 neufs, aucune condition d'entrée), B428 (couche 1 : visa et grade ; titres RNCP 0 sur
  2 821), B429 (114 entrées en école de commerce après prépa ou bac+2/3 ; 0 en école d'ingénieurs).
- **Ouvertes, inchangées** : B420 (catalogue 2027, 17/12), B422 (L2, L3 : décision 15573), B431 (architecture), B448
  (DARES), B532 (464 vœux 2026).
