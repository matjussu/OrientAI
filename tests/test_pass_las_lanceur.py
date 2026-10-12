"""Lot PASS/LAS, garde de plafond du lanceur (condition 3 de Jarvis, 10/10) : la marge réservée avant chaque tour vaut au
moins le plus cher des tours mesurés des questions du plan. Mesure : S1.1 de l'éclaireur, 0,164514 USD facturés, contre
une marge commune de 0,06. Levier `ORIENTIA_SABOTAGE_LANCEUR=marge_figee` : la marge commune reste, ce test rougit."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

RACINE = Path(__file__).resolve().parents[1]
ICI = RACINE / "results/demo/2026-10-10-pass-las-eclaireur"


def _lanceur():
    spec = importlib.util.spec_from_file_location("jouer_pass_las_test", ICI / "jouer.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _marge() -> float:
    return _lanceur().J.MARGE_TOUR_USD


def test_marge_au_moins_le_tour_le_plus_cher_mesure():
    couts = json.loads((ICI / "couts_tours_mesures.json").read_text(encoding="utf-8"))
    tours = couts["tours"]
    # Le plan `pass_las` a 24 conversations ; seul S1.2 n'a pas de mesure (éclaireur, RAPPORT.md, section 1).
    assert len({t["tour"] for t in tours}) == 24
    plus_cher = max(t["cout_facture_usd"] for t in tours)
    assert plus_cher >= 0.16
    assert _marge() >= plus_cher


def test_la_garde_reelle_arrete_avant_un_tour_qui_depasserait(tmp_path, monkeypatch):
    """La garde réelle du lanceur commun (`_passe` de jouer.py v06, l. 99), sur le plan `pass_las`, avec un modèle
    simulé dont chaque tour coûte le plus cher mesuré (0,164514) : à 0,907182 déjà facturés sous 1,20, un tour passe
    (1,0717), le second est arrêté avant d'être joué. Avec la marge commune (0,06), il serait joué et finirait à 1,2362."""
    m = _lanceur()
    J = m.J
    monkeypatch.setattr(J, "ICI", tmp_path)                       # le rapport du tour simulé s'écrit hors du dépôt
    plus_cher = max(t["cout_facture_usd"] for t in json.loads((ICI / "couts_tours_mesures.json").read_text())["tours"])

    class Releve:
        def par_modele(self):
            return {}

    class Client:
        def nouveau_releve(self):
            return Releve()

    class Pipeline:
        def repondre(self, question, etat):
            return {"reponse": "", "trace": {}}

    service = SimpleNamespace(memoire=SimpleNamespace(etat=lambda cid: {}), fil=lambda: (Client(), Pipeline()),
                              outils=SimpleNamespace(corpus=SimpleNamespace(sources={})), empreinte={})
    sv2 = SimpleNamespace(VERSION="v2i", cout_usd=lambda par_modele: 0.0)
    forme = SimpleNamespace(sources=lambda r, x, s: [])
    a = SimpleNamespace(plan="pass_las", questions=None, plafond=1.20, plafond_passe=None, prefixe="garde_test",
                        version="v2i", pause_apres_premier=None, deja_facture=0.907182,
                        passes=[1])
    total, joues, arret = J._passe(a, 1, service, sv2, forme, lambda releve: plus_cher, 0.907182, 0)
    assert joues == 1, (joues, total)
    assert arret and arret.startswith("garde avant passe 1"), arret
    assert total <= 1.20


def test_levier_marge_figee_rougit():
    code = ("import importlib.util,sys;from pathlib import Path;p=Path(sys.argv[1]);"
            "s=importlib.util.spec_from_file_location('j',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);"
            "print(m.J.MARGE_TOUR_USD)")
    out = subprocess.run([sys.executable, "-c", code, str(ICI / "jouer.py")], capture_output=True, text=True, check=True,
                         cwd=RACINE, env={"PATH": "/usr/bin:/bin", "ORIENTIA_SABOTAGE_LANCEUR": "marge_figee",
                                          "PYTHONPATH": str(RACINE)})
    assert float(out.stdout.strip()) < 0.16             # sous levier, la marge redevient trop petite : le test 1 rougirait
