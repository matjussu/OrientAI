"""Le cerveau v2 du fil des maths, marche F2 (ordre 2026-10-04-1548, choix A de Matteo, 04/10) : la v2f, plus le
filtre `domaines` de chercher_formations et chercher_masters (domaine principal de la vue rangement_lu), l'outil
`suites` (mentions de master compatibles d'une licence, lues dans la vue lien_lu) et le contrôle C4 du vérificateur
(une suite nommée doit sortir d'un résultat d'outil). Le prompt reste le v4 à l'octet. La v2g lit la base F1 (vues
lien_lu et rangement_lu) ; sans elles, Outils(fil=True) refuse de démarrer."""
from __future__ import annotations

from src.eval.multiversion.versions.v2f import V2F


class V2G(V2F):
    nom = "v2g"
    FIL = True

    def __init__(self):
        super().__init__()
        self.outils.activer_fil()

    def empreinte(self) -> dict:
        return super().empreinte() | {"fil": True}

    @staticmethod
    def arret(tours: list[dict]) -> str | None:
        """Arrêts de la v2f, plus une suite nommée sans résultat d'outil restée dans une réponse (C4, garantie rouge),
        comme une citation non rendue arrête le palier à l'étape 6."""
        raison = V2F.arret(tours)
        if raison:
            return raison
        rouges = [f"{t['id']}.{t['turn']}" for t in tours if (t.get("trace") or {}).get("garantie_suites") is False]
        return f"garantie « suites adossées » rouge : {', '.join(rouges[:5])}" if rouges else None


VERSION = V2G
