"""Suite de la sonde : Large 4 a rendu des appels d'outils sur une rédaction SANS outils déclarés (3 réglages sur 3,
`sonde_modeles.json`). Le dernier appel du prototype A se fait sans outils : ce texte existe-t-il ? Reste sous le plafond
de 0,15 USD annoncé, dépense de la première sonde comprise. Mesure aussi le premier texte de Large 4, jamais vu."""
import json
import pathlib
import sonde_modeles as s

ICI = pathlib.Path(__file__).resolve().parent
s.depense["usd"] = json.loads((ICI / "sonde_modeles.json").read_text())["depense_usd_tarif_haut"]
s.sortie["depense_avant"] = s.depense["usd"]
from src.un_coup import pipeline as uc

plan, red, cat = s.messages_v_inf_01()
fin = red[:-1] + [{"role": "user", "content": uc.consigne(uc.NOTE_FIN)}]
a = s.appel("redaction_finale_sans_outils", s.LARGE, fin, "high", 4000, 8000)
if a.get("fin") == "tool_calls":
    corps_outils = fin
    orig = s.httpx.Client
    s.appel("redaction_finale_outils_declares_refuses", s.LARGE, fin, "high", 4000, 11000, cat)
    s.sortie["note"] = "le dernier appel a tool_choice auto, voir sonde 3 si besoin"
s.appel("redaction_avec_outils", s.LARGE, red, "high", 4000, 11000, cat)
s.sortie["depense_usd_tarif_haut"] = round(s.depense["usd"], 5)
(ICI / "sonde_modeles_2.json").write_text(json.dumps(s.sortie, ensure_ascii=False, indent=1))
print("dépense cumulée au tarif le plus haut", s.sortie["depense_usd_tarif_haut"])
