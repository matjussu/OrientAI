"""Le cerveau v2 des métiers (contrat docs/metiers/CONTRAT-metiers.md v0.2, ordre 2026-10-05-1505, go de Matteo 11541) :
la v2g, plus l'outil `metiers` (métiers accessibles avec un diplôme selon l'Onisep, et chemin d'un métier vers les
diplômes et les étapes) et le contrôle C5 du vérificateur (un métier nommé doit sortir d'un résultat d'outil ; aucune
formulation de devenir observé). Le prompt reste le v4 à l'octet. La v2h lit la base métiers (vues metier_lu,
etape_lue, fait_metier_lu) ; sans elles, activer_metiers refuse de démarrer. Aucun banc payant sans go de Matteo."""
from __future__ import annotations

from src.eval.multiversion.versions.v2g import V2G


class V2H(V2G):
    nom = "v2h"
    METIERS = True

    def __init__(self):
        super().__init__()
        self.outils.activer_metiers()

    def empreinte(self) -> dict:
        return super().empreinte() | {"metiers": True}

    @staticmethod
    def arret(tours: list[dict]) -> str | None:
        """Arrêts de la v2g, plus un métier non adossé ou une formulation interdite restés dans une réponse (C5)."""
        raison = V2G.arret(tours)
        if raison:
            return raison
        rouges = [f"{t['id']}.{t['turn']}" for t in tours if (t.get("trace") or {}).get("garantie_metiers") is False]
        return f"garantie « métiers adossés » rouge : {', '.join(rouges[:5])}" if rouges else None


VERSION = V2H
