"""V3b couche 1 : lien entre chaque ligne de places 2026 (`places_2026_lignes.json`) et les diplômes du périmètre
(codes RNCP de `../mesures/m7_detail.json`), proposé puis relu (`relire_places.py`). Lecture seule, gratuit.

Une ligne de places nomme une école et un programme, avec son niveau « (Bac+N) » ; elle ne donne ni code RNCP ni campus
(B508). Deux étapes :
1. **École** : table de correspondance ECOLES, écrite à la main le 18/11 en lisant les 135 noms d'école des lignes de
   places et les 113 noms de lieux du périmètre (contrôle T-V3B-PLACES : l'école de la ligne est l'école de la fiche).
   Un lieu partenaire (Sports Management School pour l'EDC, l'UTC pour l'EDHEC, le lycée des Minimes pour GEM, l'EFREI
   pour l'ISIT, l'École Fauchon pour NEOMA, CentraleSupélec pour l'ESCP) n'y est jamais : décision D5, les places d'une
   école ne sont pas prêtées à un autre lieu.
2. **Programme** dans l'école : tous les mots pleins du titre RNCP dans le texte de la ligne (`titre_inclus`), ou
   « programme grande école » des deux côtés, au même niveau ; sinon le seul diplôme de l'école à ce niveau
   (`seul_du_niveau`). Plusieurs diplômes possibles : `non_departage`.
Sortie : `proposition_places.json`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from proposer_rattachements import mots_pleins  # noqa: E402

# (motif sur le début de la ligne de places, motif sur le nom du lieu Onisep, motif facultatif sur la commune)
ECOLES = [
    (r"^3iS", r"^Institut international de l'image et du son", None),
    (r"^Ascencia", r"^ASCENCIA", None),
    (r"^Audencia", r"^Audencia", None),
    (r"^BSB", r"^Burgundy School of Business", None),
    (r"^Brest Business School", r"^Brest Business School", None),
    (r"^CFJ", r"^Centre de formation des journalistes", None),
    (r"^(CLERMONT|Clermont) School", r"^Clermont School of Business", None),
    (r"^EBS\b", r"^European Business School", None),
    (r"^ECE Paris", r"^INSEEC - École de Commerce Européenne", None),
    (r"^EDC\b", r"^EDC Paris Business School", None),
    (r"^EDHEC", r"^EDHEC", None),
    (r"^EGC Brive", r"^EGC Business School INISUP Brive", None),
    (r"^EGC Centre Est", r"^EGC Business School Centre Est", None),
    (r"^EGC Guadeloupe", r"^EGC Business School Guadeloupe", None),
    (r"^EGC Guyane", r"^EGC Business School Guyane", None),
    (r"^EGC La Réunion", r"^EGC Business School La Réunion", None),
    (r"^EGC Le Mans", r"^EGC Business School Le Mans", None),
    (r"^EGC Lille", r"^EGC Business School Lille", None),
    (r"^EGC Martinique", r"^EGC Business School Martinique", None),
    (r"^EGC Normandie", r"^EGC Business School Normandie", None),
    (r"^EGC Occitanie", r"^EGC Business School Occitanie", None),
    (r"^EGC Sens", r"^EGC Business School Sens", None),
    (r"^EGC Valence", r"^EGC Business School Valence", None),
    (r"^EGC Nord Isère", r"^EGC Business School Villefontaine", None),
    (r"^EGC Sud Management", r"^Sud Management", None),
    (r"^EGC SUP de V - Paris", r"^Sup de V", r"^Paris"),
    (r"^EGC SUP de V - St Germain", r"^Sup de V", r"^Saint-Germain"),
    (r"^EGC Business School de Nouvelle", r"^EGC Business School Pacifique Sud", None),
    (r"^EIML", r"^École internationale de marketing du luxe", None),
    (r"^(EM Lyon|emlyon)", r"^EM Lyon Business School", None),
    (r"^EM Normandie", r"^EM Normandie", None),
    (r"^EM Strasbourg", r"^EM Strasbourg", None),
    (r"^EMLV", r"^École de management Léonard de Vinci", None),
    (r"^ESC Amiens", r"^ESC Amiens", None),
    (r"^ESCE", r"^ESCE", None),
    (r"^ESCP", r"^ESCP", None),
    (r"^ESD Troyes", r"^École Supérieure de Design - Y SCHOOLS", None),
    (r"^ESDES", r"^(École supérieure pour le développement économique|Institut catholique de Lyon)", None),
    (r"^ESG Finance", r"^École supérieure de gestion et finance", None),
    (r"^ESJ Lille", r"^École supérieure de journalisme de Lille", None),
    (r"^ESLSCA", r"^ESLSCA", None),
    (r"^ESMOD", r"^ESMOD", None),
    (r"^ESPI", r"^École supérieure des professions immobilières", None),
    (r"^ESRA Bretagne", r"^École supérieure de réalisation audiovisuelle", r"^Rennes"),
    (r"^ESRA Côte", r"^École supérieure de réalisation audiovisuelle", r"^Nice"),
    (r"^ESRA Paris", r"^École supérieure de réalisation audiovisuelle", r"^Paris"),
    (r"^ESSCA", r"^ESSCA", None),
    (r"^ESSEC", r"^ESSEC", None),
    (r"^EST - Ecole supérieure de Tourisme", r"^École Supérieure de Tourisme", None),
    (r"^ESTA Belfort", r"^École supérieure des technologies et des affa", None),
    (r"^(EXCELIA|Excelia)", r"^Excelia", None),
    (r"^Ecole Camondo", r"Camondo", None),
    (r"^Ecole Emile Cohl", r"Émile Cohl", None),
    (r"^Ecole MOPA", r"MoPA", None),
    (r"^Eklore", r"^Éklore", None),
    (r"^Ferrandi", r"(FERRANDI|Ferrandi)", None),
    (r"^GEM\b", r"^GEM Alpine", None),
    (r"^GOBELINS", r"^Gobelins", None),
    (r"^HEC\b", r"^École des Hautes Études Commerciales", None),
    (r"^ICD", r"^ICD", None),
    (r"^ICN", r"^ICN", None),
    (r"^IDRAC", r"^IDRAC", None),
    (r"^IFM\b", r"^Institut Français de la Mode", None),
    (r"^INSEEC", r"^INSEEC", None),
    (r"^IPAG", r"^IPAG", None),
    (r"^ISC Paris", r"^Institut Supérieur de Commerce", None),
    (r"^ISG Paris", r"^Institut Supérieur de Gestion", None),
    (r"^ISIT", r"^ISIT", None),
    (r"^ISTEC", r"^Institut Supérieur des Sciences, Techniques", None),
    (r"^Institut Lyfe", r"^Institut Lyfe", None),
    (r"^(Institut Mines|Télécom école de management)", r"^Institut Mines-Télécom", None),
    (r"^IÉSEG", r"^IESEG", None),
    (r"^(KEDGE|Kedge)", r"^Kedge", None),
    (r"^L’Ecole de design Nantes", r"^L'École de design Nantes", None),
    (r"^Montpellier Business School", r"^Montpellier Business School", None),
    (r"^(NEOMA|Neoma)", r"^NEOMA", None),
    (r"^PPA", r"^PPA", None),
    (r"^PSB", r"^Paris School of Business", None),
    (r"^RUBIKA", r"^Établissement d'enseignement supérieur techni", None),
    (r"^Rennes School", r"^Rennes School", None),
    (r"^SCBS", r"^South Champagne", None),
    (r"^(SKEMA|SkEMA|Skema)", r"^SKEMA", None),
    (r"^SUP de V", r"^Sup de V", None),
    (r"^Strate", r"^Strate", None),
    (r"^Toulouse Business School", r"^TBS Education", None),
]


def niveau(t: str) -> int | None:
    m = re.search(r"Bac\s*\+\s*(\d)", t, re.I)
    return int(m.group(1)) if m else (5 if re.search(r"grande [ée]cole|grade master", t, re.I) else None)


def main() -> None:
    places = json.loads((ICI / "places_2026_lignes.json").read_text(encoding="utf-8"))["lignes"]
    m7 = json.loads((ICI.parent / "mesures/m7_detail.json").read_text(encoding="utf-8"))
    sortie = []
    for r in places:
        tete = r["ecole_programme"]
        regles = [e for e in ECOLES if re.match(e[0], tete)]
        if len(regles) > 1:
            raise SystemExit(f"ligne {r['n']} : plusieurs écoles possibles {regles}")
        n = niveau(tete)
        base = {"n": r["n"], "annexe": r["annexe"], "pages": r["pages"], "rubrique": r["rubrique"],
                "ecole_programme": tete, "niveau": n, "portes": r["portes"]}
        if not regles:
            sortie.append({**base, "ecole": None, "proposition": "hors_perimetre", "candidats": []})
            continue
        _, lieu_re, commune_re = regles[0]
        diplomes = {}
        for a in m7:
            if re.search(lieu_re, a["lieu"]) and (commune_re is None or re.match(commune_re, a["commune"])):
                x = diplomes.setdefault(a["rncp"], {"rncp": a["rncp"], "titre": a["rncp_intitule"],
                                                   "type": a["rncp_type"], "sorties": set(), "actions": []})
                x["sorties"].add(a["sortie"])
                x["actions"].append(f"{a['AF']}|{a['uai']}")
        if not diplomes:
            raise SystemExit(f"ligne {r['n']} : école {lieu_re} sans lieu au périmètre")
        cands = []
        for x in diplomes.values():
            titre = mots_pleins(x["titre"]) - {"diplome"}
            inclus = bool(titre) and titre <= mots_pleins(tete)
            pge = bool(re.search(r"grande [ée]cole", tete, re.I)) and bool(re.search(r"grande [ée]cole", x["titre"], re.I))
            niv = n is None or n in x["sorties"]
            cands.append({"rncp": x["rncp"], "titre": x["titre"], "type": x["type"], "sorties": sorted(x["sorties"]),
                          "titre_inclus": inclus, "pge": pge, "meme_niveau": niv, "actions": x["actions"]})
        forts = [c for c in cands if (c["titre_inclus"] or c["pge"]) and c["meme_niveau"]]
        niveau_seul = [c for c in cands if c["meme_niveau"]]
        if len(forts) == 1:
            prop, ret = "nomme", [forts[0]["rncp"]]
        elif len(forts) > 1:
            prop, ret = "non_departage", []
        elif len(niveau_seul) == 1:
            prop, ret = "seul_du_niveau", [niveau_seul[0]["rncp"]]
        else:
            prop, ret = "non_departage" if niveau_seul else "aucun_diplome_du_niveau", []
        sortie.append({**base, "ecole": lieu_re, "proposition": prop, "rncp_proposes": ret, "candidats": cands})
    from collections import Counter
    bilan = {"lignes": len(sortie), "propositions": dict(Counter(s["proposition"] for s in sortie))}
    (ICI / "proposition_places.json").write_text(json.dumps({"bilan": bilan, "lignes": sortie}, ensure_ascii=False,
                                                            indent=1) + "\n", encoding="utf-8")
    print(json.dumps(bilan, ensure_ascii=False))


if __name__ == "__main__":
    main()
