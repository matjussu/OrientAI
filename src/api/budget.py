"""Budget de dépense par jour, tenu par le moteur (contrat comptes, section 5 ; D8 : 30 USD pour commencer).

Le moteur est le dernier point avant les fournisseurs et le seul à connaître le coût réel. Avant ce module, rien ne plafonnait
la dépense : `budget` dans `server.py` et `v2.py` désignait un temps (grep du 03/11, étude section 2.2).

- Jour civil de Paris. Écrit sur le volume à chaque solde : un redéploiement ne remet pas le compteur à zéro.
- Chaque tour en vol réserve 0,50 USD, rendu au solde : sans ça, les tours partis ensemble dépassent d'autant.
  Maximum mesuré sur 3 témoins prod du 02/11 : 0,23 USD (results/demo/2026-11-02-v2v-prod-temoins/) ; 0,50 reste supposé.
- Une classe passe en pause à sa part du budget, sans compte d'abord, et la crise jamais : la pause arrête après le filtre
  (`src/api/garde_filtre.py`), elle ne coupe pas le filtre.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_PROD`, jamais posés en prod :
- `budget_inerte` : aucune classe ne passe jamais en pause ;
- `cout_ignore` : le solde n'ajoute rien à la dépense ;
- `budget_oublie` : l'état écrit n'est pas relu au démarrage.
"""
from __future__ import annotations

import json
import logging
import math
import os
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

logger = logging.getLogger("orientia.api.budget")

PLAFOND_DEFAUT_USD = 30.0
PARTS_DEFAUT = {"sans_compte": 0.5, "gratuit": 0.8, "premium": 1.0, "temoin": 1.0}
TOURS_MAX_DEFAUT = 20
RESERVE_TOUR_USD = 0.50
RESERVE_FILTRE_USD = 0.01     # étude du 03/11, section 6.3 : le filtre coûte moins d'un dixième de centime
SEUILS = (0.5, 0.8, 1.0)
VOLUME = Path("/app/data/embeddings")
FICHIER = "budget.json"


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in ("budget_inerte", "cout_ignore", "budget_oublie") else None


def dossier_etat() -> Path:
    brut = os.environ.get("ORIENTIA_ETAT_DIR")
    if brut:
        return Path(brut)
    return VOLUME / "etat" if VOLUME.exists() else Path(__file__).resolve().parents[2] / "data" / "etat"


def lire_plafond() -> tuple[float, str | None]:
    brut = os.environ.get("ORIENTIA_BUDGET_JOUR_USD")
    if brut is None or not brut.strip():
        return PLAFOND_DEFAUT_USD, None
    try:
        valeur = float(brut)
    except ValueError:
        return PLAFOND_DEFAUT_USD, f"ORIENTIA_BUDGET_JOUR_USD={brut!r} illisible : {PLAFOND_DEFAUT_USD} USD appliqués"
    # `nan <= 0` est faux, et `depense >= nan` aussi : sans `isfinite`, le budget serait inerte sans une ligne au journal.
    if not math.isfinite(valeur) or valeur <= 0:
        return PLAFOND_DEFAUT_USD, f"ORIENTIA_BUDGET_JOUR_USD={brut!r} refusée : {PLAFOND_DEFAUT_USD} USD appliqués"
    return valeur, None


def lire_parts() -> tuple[dict, str | None]:
    brut = os.environ.get("ORIENTIA_BUDGET_PARTS")
    parts = dict(PARTS_DEFAUT)
    if not brut:
        return parts, None
    try:
        for morceau in brut.split(","):
            cle, valeur = morceau.split("=")
            if cle.strip() not in parts or not 0 < float(valeur) <= 1:
                raise ValueError(morceau)
            parts[cle.strip()] = float(valeur)
    except ValueError:
        return dict(PARTS_DEFAUT), f"ORIENTIA_BUDGET_PARTS illisible : parts par défaut appliquées ({brut!r})"
    return parts, None


def lire_tours_max() -> int:
    try:
        return max(1, int(os.environ.get("ORIENTIA_TOURS_MAX") or TOURS_MAX_DEFAUT))
    except ValueError:
        return TOURS_MAX_DEFAUT


@dataclass
class Reservation:
    classe: str
    mode: str
    motif: str | None
    reserve_usd: float
    soldee: bool = False


class Budget:
    def __init__(self, dossier: Path | None = None, horloge: Callable[[], datetime] | None = None,
                 alerter: Callable[[str, str], None] | None = None):
        self.dossier = dossier
        self.horloge = horloge or (lambda: datetime.now(timezone.utc))
        if alerter is None:
            from src.api.alertes import alerter as defaut
            alerter = defaut
        self.alerter = alerter
        self.plafond, anomalie_plafond = lire_plafond()
        self.parts, anomalie_parts = lire_parts()
        self.tours_max = lire_tours_max()
        self.anomalies = [a for a in (anomalie_plafond, anomalie_parts) if a]
        self.anomalie_ecriture: str | None = None
        self._verrou = threading.Lock()
        self.en_vol_usd = 0.0
        self.tours_en_vol = 0
        self.jour = self._jour_courant()
        self.depense = 0.0
        self.alertes: list[str] = []
        self._charger()

    def _chemin(self) -> Path:
        return (self.dossier or dossier_etat()) / FICHIER

    def _jour_courant(self) -> str:
        return self.horloge().astimezone(ZoneInfo("Europe/Paris")).date().isoformat()

    def _charger(self) -> None:
        if _sabotage() == "budget_oublie":
            return
        try:
            etat = json.loads(self._chemin().read_text(encoding="utf-8"))
        except FileNotFoundError:
            return
        except (OSError, ValueError) as exc:
            self.anomalies.append(f"état du budget illisible : {type(exc).__name__}")
            return
        # `Budget()` se construit à l'import de `server.py` : une exception ici, et le moteur ne démarrerait plus.
        try:
            if etat.get("jour") == self.jour:
                self.depense, self.alertes = float(etat.get("depense_usd", 0.0)), list(etat.get("alertes", []))
        except (AttributeError, TypeError, ValueError) as exc:
            self.anomalies.append(f"état du budget illisible : {type(exc).__name__}")

    def _ecrire(self) -> None:
        chemin = self._chemin()
        try:
            chemin.parent.mkdir(parents=True, exist_ok=True)
            temporaire = chemin.with_suffix(".tmp")
            temporaire.write_text(json.dumps({"jour": self.jour, "depense_usd": round(self.depense, 6), "alertes": self.alertes}), encoding="utf-8")
            os.replace(temporaire, chemin)
            self.anomalie_ecriture = None
        except OSError as exc:
            # Le budget reste tenu en mémoire ; /health le dit, un redéploiement perdrait le compte du jour.
            self.anomalie_ecriture = f"état du budget non écrit : {type(exc).__name__}"
            logger.error(self.anomalie_ecriture)

    def _tourner(self) -> None:
        jour = self._jour_courant()
        if jour != self.jour:
            self.jour, self.depense, self.alertes = jour, 0.0, []
            self._ecrire()

    def _alerter_une_fois(self, cle: str, texte: str) -> None:
        if cle not in self.alertes:
            self.alertes.append(cle)
            self._ecrire()
            self.alerter(cle, texte)

    def _classe_en_pause(self, classe: str, avec_vol: bool = False) -> bool:
        """`avec_vol` : seule l'ouverture d'un tour compte ce qui est déjà parti. Ailleurs, la réservation d'un tour en cours passerait pour une
        dépense : son propre titre serait refusé près du plafond (témoin navigateur du 05/11), et `/health` clignoterait."""
        if _sabotage() == "budget_inerte":
            return False
        return self.depense + (self.en_vol_usd if avec_vol else 0.0) >= self.parts.get(classe, 1.0) * self.plafond

    def ouvrir(self, classe: str, mode: str, motif: str | None = None) -> Reservation | None:
        """Le mode réellement servi. None si trop de tours sont en vol. Le budget atteint pour la classe vaut `pause`, motif
        `budget` ; `pause` du billet garde son motif."""
        with self._verrou:
            self._tourner()
            if self.tours_en_vol >= self.tours_max:
                return None
            if mode != "pause" and self._classe_en_pause(classe, avec_vol=True):
                mode, motif = "pause", "budget"
                self._alerter_une_fois(f"pause:{classe}", f"Clairière : classe {classe} en pause, budget du jour atteint ({self.depense:.2f} USD sur {self.plafond:.2f}).")
            elif mode == "pause":
                motif = motif or "budget"
            reserve = RESERVE_FILTRE_USD if mode == "pause" else RESERVE_TOUR_USD
            self.en_vol_usd += reserve
            self.tours_en_vol += 1
            return Reservation(classe, mode, motif, reserve)

    def solder(self, reservation: Reservation, cout_usd: float | None) -> None:
        """Rend la réservation, ajoute le coût réel. Coût inconnu (un tarif manque) : la réservation complète, jamais zéro."""
        with self._verrou:
            if reservation.soldee:
                return
            reservation.soldee = True
            self.tours_en_vol = max(0, self.tours_en_vol - 1)
            # À zéro tour, zéro réservé : les soustractions de flottants ne doivent pas laisser de résidu s'accumuler.
            self.en_vol_usd = max(0.0, self.en_vol_usd - reservation.reserve_usd) if self.tours_en_vol else 0.0
            self._ajouter(RESERVE_TOUR_USD if cout_usd is None else cout_usd)

    def compter(self, cout_usd: float | None) -> None:
        """Une dépense hors tour : titre, résumé."""
        with self._verrou:
            self._ajouter(RESERVE_FILTRE_USD if cout_usd is None else cout_usd)

    def _ajouter(self, cout: float) -> None:
        self._tourner()
        if _sabotage() != "cout_ignore":
            self.depense += max(0.0, cout)
        self._ecrire()
        for s in SEUILS:
            if self.depense >= s * self.plafond:
                self._alerter_une_fois(f"seuil:{int(s * 100)}", f"Clairière : {int(s * 100)} % du budget du jour ({self.depense:.2f} USD sur {self.plafond:.2f}).")

    def permet(self, classe: str) -> bool:
        with self._verrou:
            self._tourner()
            return not self._classe_en_pause(classe)

    def sante(self) -> dict:
        from src.api.alertes import canal
        with self._verrou:
            self._tourner()
            return {"jour": self.jour, "plafond_usd": self.plafond, "depense_usd": round(self.depense, 4),
                    "en_vol_usd": round(self.en_vol_usd, 2), "tours_en_vol": self.tours_en_vol, "tours_max": self.tours_max,
                    "parts": self.parts, "classes_en_pause": [c for c in self.parts if self._classe_en_pause(c)],
                    "alertes": canal(), "anomalie": "; ".join([*self.anomalies, *([self.anomalie_ecriture] if self.anomalie_ecriture else [])]) or None,
                    "sabotage": _sabotage()}
