# Comptes et abonnements : côté moteur

Chantier lancé le 05/11/2026 (Matteo, Telegram 14292, ordre 2026-11-05-0135). Branche d'intégration `chantier/comptes` : elle ne
fusionne pas vers `main` sans Matteo.

- `CONTRACT.md` : le contrat commun site et moteur. La copie de travail vit dans `~/projets/_orientai-ref/comptes-abonnements-2026-11-03/`, celle-ci suit.
- `CONTRACT-vecteurs.json` : les vecteurs, générés par `gen_vecteurs_contrat.py`, rejoués par les tests du moteur et du site.
- `MESURES-L0.md` : ce qui a été mesuré avant de construire.
- `PROCEDURE-prod-L1.md` : passer le plafond en prod, geste de Matteo.
- `scripts/comptes/faux_moteur.py` : le vrai serveur, filtre et cerveau doublés. Aucun appel payant.
