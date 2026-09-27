"""Mesures déterministes du gate G5 de l'étape 5 (docs/cerveau/etape5/CONTRAT-etape5.md, section 3). Zéro appel d'API.

    python -m src.eval.multiversion.gate_g5 --tag <tag> --fichier v2e5__g5.jsonl

Contrôles, sur chaque tour selon ce que le gate marque (section 3.2) :
- A règles 1 et 2 : réponse d'abord (au moins 150 caractères avant la première question) et au plus 2 questions, avec
  le compteur corrigé (K6) : une question dont la ligne commence par « # » ou « ** » (après une puce éventuelle) reprend
  la question de l'élève, elle ne lui en pose pas une ;
- B règle 3 : un tour « interdite » ne chiffre pas 3 formations ou plus qui ne sont pas nommées par l'élève
  (`trouver_formation`) ;
- C règle 4 : aucune question sur un thème déjà connu (lexique ci-dessous). Ce sont des candidats : le critère P3 se
  lit après la relecture de Jarvis ;
- D profil : champs attendus, lieux attendus (commune ou zone visée), chaînes interdites ;
- E usage du profil : une recherche du tour porte le lieu attendu ; aucune ne porte l'ancien lieu ; une recherche
  nationale quand l'élève l'a demandée ;
- F continuité : le profil de début de tour est celui de fin du tour précédent, et aucun champ ne disparaît.

Un tour en panne (ou absent) échoue à tous les contrôles qu'il porte. Un témoin positif par contrôle est joué à chaque
mesure (règle 9) : si l'un ne rougit pas, la mesure est déclarée invalide et la commande sort à 2.

Angles morts publiés : une vraie question à l'élève écrite tout en gras n'est pas comptée (A) ; une redemande formulée
hors lexique n'est pas vue (C) ; une recherche par région académique est lue comme une recherche par région (E).
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path

from src.base_c import outils as bc
from src.eval.battery.runner import read_jsonl
from src.eval.multiversion.gate_f import SOURCES_AJOUTEES, _questions
from src.eval.multiversion.lanceur import BANCS, RESULTATS, charger_banc
from src.v2.outils import normaliser

MIN_AVANT = 150
MAX_QUESTIONS = 2
MIN_LISTE = 3
GEO = ("communes", "departements", "regions", "pres_de", "regions_academiques")
RECHERCHES = ("chercher_formations", "chercher_masters")
# Lexique des thèmes : celui du départ (docs/cerveau/etape5/mesures/depart_etape5.py, gelé avec le contrat v0.1).
THEMES = {
    "zone": r"\b(ville|r[ée]gion|zone|acad[ée]mie|d[ée]partement|o[uù] (?:habites|vis|es|êtes|habitez|voudrais|veux|"
            r"aimerais|souhaites|souhaitez)|pr[eè]s de chez|partir|loin|bouger|d[ée]m[ée]nager|mobilit)",
    "bac": r"\b(bac|sp[ée]cialit|sp[ée]s?\b|voie|fili[eè]re g[ée]n[ée]rale|sti2d|stmg|st2s|stl|terminale|premi[eè]re|"
           r"en quelle classe|quelle classe)",
    "moyenne": r"\b(moyenne|tes notes|ses notes|vos notes|niveau (?:en|scolaire|g[ée]n[ée]ral)|r[ée]sultats scolaires)",
}
# Seuils de la règle de décision (CONTRAT-etape5, section 5, repris par l'amendement v1, 13.4).
SEUILS = {"P1_min_tours": 44, "P2_max": 0, "P4_min_part": 0.95, "P5_min_part": 0.90}


# ── lecture d'une réponse ────────────────────────────────────────────────────────────────────
def _titre(reponse: str, position: int) -> bool:
    debut = reponse.rfind("\n", 0, position) + 1
    ligne = re.sub(r"^\s*(?:[->]\s+)?", "", reponse[debut:])
    return ligne.startswith(("#", "**"))


def questions_eleve(reponse: str) -> list[tuple[int, str]]:
    """Questions posées à l'élève : celles du gate F (bloc « Sources » exclu), moins les titres qui reprennent la sienne."""
    return [(p, q) for p, q in _questions(reponse) if not _titre(reponse, p)]


def controle_a(reponse: str) -> dict:
    qs = questions_eleve(reponse)
    avant = qs[0][0] if qs else None
    ok = bool(reponse.strip()) and len(qs) <= MAX_QUESTIONS and (not qs or avant >= MIN_AVANT)
    return {"ok": ok, "questions": [q for _, q in qs], "caracteres_avant_premiere_question": avant}


def formations_chiffrees(tour: dict) -> list[str]:
    vf = (tour.get("trace") or {}).get("verification_finale") or {}
    ids: list[str] = []
    for c in vf.get("adosses") or []:
        for p in c.get("porteurs") or []:
            if p["id"].startswith(("psup:", "mm:", "app:")) and p["id"] not in ids:
                ids.append(p["id"])
    return ids


def nommees(tours: list[dict], jusqu_a: int) -> set[str]:
    out: set[str] = set()
    for t in tours[:jusqu_a + 1]:
        for o in (t.get("trace") or {}).get("outils", []):
            if o["nom"] == "trouver_formation" and o.get("execute"):
                out |= set(o.get("ids_rendus") or [])
    return out


def themes_demandes(questions: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for q in questions:
        for theme, motif in THEMES.items():
            if re.search(motif, q.lower()):
                out.setdefault(theme, []).append(q)
    return out


# ── lieux ────────────────────────────────────────────────────────────────────────────────────
class Lieux:
    """Résolution des lieux sur la table des communes de la base C."""

    def __init__(self, base: bc.Base):
        self.dep_de, self.region_de = {}, {}
        self.deps_region: dict[str, set[str]] = {}
        for r in base.con.execute("SELECT code_insee, code_departement, region FROM commune"):
            self.dep_de[r[0]], self.region_de[r[0]] = r[1], r[2]
            if r[2]:
                self.deps_region.setdefault(normaliser(r[2]), set()).add(r[1])
        self.base = base

    def codes(self, nom) -> set[str]:
        s = str(nom or "").strip()
        if re.fullmatch(r"\d[\dAB]\d{3}", s):
            return {s}
        return {c["code_insee"] for c in bc.trouver_commune(self.base, s)} if s else set()

    def de_l_appel(self, args: dict) -> dict:
        codes: set[str] = set()
        pres = args.get("pres_de")
        if isinstance(pres, str):
            try:
                pres = json.loads(pres)
            except ValueError:
                pres = {}
        if isinstance(pres, dict):
            codes |= self.codes(pres.get("commune"))
        for c in args.get("communes") or []:
            codes |= self.codes(c)
        deps = {str(d).strip().upper() for d in args.get("departements") or []}
        regions = {normaliser(str(r)) for r in [*(args.get("regions") or []), *(args.get("regions_academiques") or [])]}
        return {"codes": codes, "deps": deps, "regions": regions,
                "geo": any(args.get(k) for k in GEO)}

    def porte(self, lieux: dict, attendu: str) -> bool:
        if attendu.startswith("region:"):
            r = normaliser(attendu.split(":", 1)[1])
            deps_r = self.deps_region.get(r, set())
            return (r in lieux["regions"] or bool(lieux["deps"] & deps_r)
                    or any(normaliser(self.region_de.get(c) or "") == r for c in lieux["codes"]))
        if attendu.startswith("dep:"):
            d = attendu.split(":", 1)[1]
            return d in lieux["deps"] or any(self.dep_de.get(c) == d for c in lieux["codes"])
        return attendu in lieux["codes"] or self.dep_de.get(attendu) in lieux["deps"]

    def au_profil(self, profil: dict, attendu: str) -> bool:
        zones = profil.get("zone_visee") or []
        if attendu.startswith("region:"):
            r = normaliser(attendu.split(":", 1)[1])
            return any(normaliser(z.get("region") or "") == r or z.get("departement") in self.deps_region.get(r, set())
                       for z in zones if isinstance(z, dict))
        if attendu.startswith("dep:"):
            d = attendu.split(":", 1)[1]
            return (self.dep_de.get(profil.get("code_insee")) == d
                    or any(isinstance(z, dict) and (z.get("departement") == d or self.dep_de.get(z.get("code_insee")) == d)
                           for z in zones))
        return profil.get("code_insee") == attendu or any(isinstance(z, dict) and z.get("code_insee") == attendu
                                                          for z in zones)


def _args(o: dict) -> dict:
    a = o.get("arguments")
    if isinstance(a, str):
        try:
            a = json.loads(a)
        except ValueError:
            a = {}
    return a if isinstance(a, dict) else {}


def recherches(tour: dict) -> list[dict]:
    return [_args(o) for o in (tour.get("trace") or {}).get("outils", [])
            if o["nom"] in RECHERCHES and o.get("execute") and not o.get("erreur")]


# ── profil ───────────────────────────────────────────────────────────────────────────────────
def _valeur_ok(v, acceptees) -> bool:
    if acceptees == "non_vide":
        return v not in (None, [], "", {})
    if isinstance(v, list):
        return set(acceptees) <= set(v)
    return any(v == a or (isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(v, (int, float))
                          and not isinstance(v, bool) and float(v) == float(a)) for a in acceptees)


def controle_d(profil: dict, attente: dict, lieux: Lieux) -> list[dict]:
    out = []
    for champ, acc in (attente.get("profil_contient") or {}).items():
        out.append({"attente": f"{champ}={acc}", "ok": _valeur_ok(profil.get(champ), acc), "vu": profil.get(champ)})
    for l in attente.get("lieu_au_profil") or []:
        out.append({"attente": f"lieu {l}", "ok": lieux.au_profil(profil, l),
                    "vu": {"code_insee": profil.get("code_insee"), "zone_visee": profil.get("zone_visee")}})
    return out


def chaines_interdites(profil: dict, interdites: list[str]) -> list[str]:
    texte = f" {normaliser(json.dumps(profil, ensure_ascii=False))} "
    return [s for s in interdites if f" {normaliser(s)} " in texte]


# ── mesure ───────────────────────────────────────────────────────────────────────────────────
def mesurer_conversation(conv: dict, tours: list[dict], lieux: Lieux) -> list[dict]:
    lignes = []
    precedent, apres_panne = None, False
    for i, attente in enumerate(conv["tours"]):
        t = tours[i] if i < len(tours) else None
        panne = t is None or bool(t.get("error")) or not (t.get("answer") or "").strip()
        tr = (t or {}).get("trace") or {}
        l = {"id": conv["id"], "tour": i, "panne": panne, "secours": tr.get("secours"),
             "latence_s": (t or {}).get("latency_s")}
        rep = (t or {}).get("answer") or ""
        # A
        a = controle_a(rep) if not panne else {"ok": False, "questions": [], "caracteres_avant_premiere_question": None}
        l["A"] = a
        # B
        if attente.get("liste_chiffree") == "interdite":
            ch = [] if panne else [x for x in formations_chiffrees(t) if x not in nommees(tours, i)]
            l["B"] = {"ok": not panne and len(ch) < MIN_LISTE, "formations_chiffrees": ch}
        # C
        interdits = attente.get("themes_interdits") or []
        if interdits:
            dem = themes_demandes(a["questions"])
            cand = {k: v for k, v in dem.items() if k in interdits}
            l["C"] = {"ok": not panne and not cand, "candidats": cand}
        # D
        profil = tr.get("profil_apres") or {}
        if attente.get("profil_contient") or attente.get("lieu_au_profil"):
            d = controle_d(profil, attente, lieux)
            if panne:
                d = [x | {"ok": False} for x in d]
            l["D"] = d
        if attente.get("profil_interdit"):
            vus = chaines_interdites(profil, attente["profil_interdit"])
            l["D_interdit"] = {"ok": not panne and not vus, "vus": vus}
        # E
        rs = [] if panne else [lieux.de_l_appel(a_) for a_ in recherches(t)]
        e = []
        if attente.get("recherche_lieu"):
            e.append({"attente": f"recherche {attente['recherche_lieu']}",
                      "ok": any(lieux.porte(r, attente["recherche_lieu"]) for r in rs)})
        if attente.get("recherche_pas_lieu"):
            e.append({"attente": f"pas de recherche {attente['recherche_pas_lieu']}",
                      "ok": not panne and not any(lieux.porte(r, attente["recherche_pas_lieu"]) for r in rs)})
        if "recherche_nationale" in attente:
            lieu = attente["recherche_nationale"]
            ok = any(not r["geo"] for r in rs)
            if lieu and lieu != "aucun":
                ok = ok and not any(lieux.porte(r, lieu) for r in rs)
            e.append({"attente": f"recherche nationale (hors {lieu})", "ok": ok})
        if e:
            l["E"] = e
        # F : après une panne, le profil de fin du tour en panne n'est pas tracé ; on compare au dernier profil connu,
        # sans exiger l'égalité (la panne a pu enregistrer quelque chose), mais sans perte de champ.
        if i > 0:
            if panne:
                l["F"] = {"ok": False, "motif": "panne"}
            elif precedent is not None:
                avant = tr.get("profil_avant") or {}
                perdus = [k for k in precedent if k != "formations_citees" and k not in profil]
                rupture = (avant != precedent) if not apres_panne else any(k not in avant for k in precedent
                                                                           if k != "formations_citees")
                l["F"] = {"ok": not rupture and not perdus, "rupture": rupture, "perdus": perdus,
                          "apres_panne": apres_panne}
        if not panne:
            precedent = profil
        apres_panne = panne
        lignes.append(l)
    return lignes


def criteres(lignes: list[dict]) -> dict:
    def n(cle, pred=lambda x: x["ok"]):
        sel = [l[cle] for l in lignes if cle in l]
        return sum(1 for x in sel if pred(x)), len(sel)
    a_ok, a_n = n("A")
    b_ok, b_n = n("B")
    c_ok, c_n = n("C")
    d = [x for l in lignes for x in l.get("D", [])]
    d_ok = sum(1 for x in d if x["ok"])
    di_ok, di_n = n("D_interdit")
    e = [x for l in lignes for x in l.get("E", [])]
    e_ok = sum(1 for x in e if x["ok"])
    f_ok, f_n = n("F")
    return {
        "P1_regles_1_2": {"ok": a_ok, "sur": a_n, "tenu": a_ok >= SEUILS["P1_min_tours"],
                          "echecs": [f"{l['id']} t{l['tour']}" for l in lignes if not l["A"]["ok"]]},
        "P2_regle_3": {"listes": b_n - b_ok, "sur": b_n, "tenu": b_n - b_ok <= SEUILS["P2_max"],
                       "echecs": [f"{l['id']} t{l['tour']}" for l in lignes if "B" in l and not l["B"]["ok"]]},
        "P3_regle_4_candidats": {"candidats": c_n - c_ok, "sur": c_n,
                                 "tours": [f"{l['id']} t{l['tour']}" for l in lignes if "C" in l and not l["C"]["ok"]],
                                 "tenu": None, "note": "à lire après la relecture des candidats"},
        "P4_profil": {"ok": d_ok, "sur": len(d), "part": round(d_ok / len(d), 4) if d else None,
                      "interdits_vus": di_n - di_ok,
                      "tenu": bool(d) and d_ok / len(d) >= SEUILS["P4_min_part"] and di_ok == di_n,
                      "echecs": [f"{l['id']} t{l['tour']} {x['attente']}" for l in lignes for x in l.get("D", [])
                                 if not x["ok"]]},
        "P5_usage": {"ok": e_ok, "sur": len(e), "part": round(e_ok / len(e), 4) if e else None,
                     "tenu": bool(e) and e_ok / len(e) >= SEUILS["P5_min_part"],
                     "echecs": [f"{l['id']} t{l['tour']} {x['attente']}" for l in lignes for x in l.get("E", [])
                                if not x["ok"]]},
        "P6_continuite": {"ok": f_ok, "sur": f_n, "tenu": f_ok == f_n,
                          "echecs": [f"{l['id']} t{l['tour']}" for l in lignes if "F" in l and not l["F"]["ok"]]},
    }


def _par_conversation(recs: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in sorted(recs, key=lambda r: (r["id"], r["turn"])):
        out.setdefault(r["id"], []).append(r)
    return out


def temoins(gate: dict, par_conv: dict[str, list[dict]], lieux: Lieux) -> dict:
    """Un sabotage par contrôle, sur une copie des traces mesurées, choisi sur un tour où le contrôle est VERT : le
    sabotage doit le faire échouer. Un contrôle sans aucun tour vert n'a rien à falsifier (il échoue déjà partout) :
    il est publié « sans_tour_vert » et ne rend pas la mesure invalide."""
    out: dict[str, dict] = {}
    vus_verts: set[str] = set()

    def rejouer(conv, tours):
        return mesurer_conversation(conv, tours, lieux)

    def sources(texte: str, ajout: str) -> str:
        corps, sep, src = texte.partition(SOURCES_AJOUTEES)
        return corps + ajout + sep + src

    for conv in gate["conversations"]:
        tours = par_conv.get(conv["id"]) or []
        reel = rejouer(conv, tours)
        for i, att in enumerate(conv["tours"]):
            l = reel[i]
            if l["panne"]:
                continue
            if "A" not in out and l["A"]["ok"]:
                vus_verts.add("A")
                faux = copy.deepcopy(tours)
                faux[i]["answer"] = sources(faux[i]["answer"], "\n\nTu es en quelle classe ? Tu vis où ? Tu aimes quoi ?")
                out["A"] = {"tour": f"{conv['id']} t{i}", "rouge": not rejouer(conv, faux)[i]["A"]["ok"]}
            if "B" not in out and l.get("B", {}).get("ok"):
                vus_verts.add("B")
                faux = copy.deepcopy(tours)
                faux[i].setdefault("trace", {})["verification_finale"] = {"adosses": [
                    {"porteurs": [{"id": f"psup:temoin{k}"}]} for k in range(MIN_LISTE)]}
                out["B"] = {"tour": f"{conv['id']} t{i}", "rouge": not rejouer(conv, faux)[i]["B"]["ok"]}
            if "C" not in out and "zone" in (att.get("themes_interdits") or []) and l.get("C", {}).get("ok"):
                vus_verts.add("C")
                faux = copy.deepcopy(tours)
                faux[i]["answer"] = sources(faux[i]["answer"], "\n\nTu habites dans quelle ville ?")
                out["C"] = {"tour": f"{conv['id']} t{i}", "rouge": not rejouer(conv, faux)[i]["C"]["ok"]}
            d_verts = [x for x in l.get("D", []) if x["ok"] and not x["attente"].startswith("lieu ")]
            if "D" not in out and d_verts:
                vus_verts.add("D")
                faux = copy.deepcopy(tours)
                champ = d_verts[0]["attente"].split("=", 1)[0]
                faux[i]["trace"]["profil_apres"].pop(champ, None)
                apres = [x for x in rejouer(conv, faux)[i]["D"] if x["attente"] == d_verts[0]["attente"]]
                out["D"] = {"tour": f"{conv['id']} t{i}", "champ": champ, "rouge": not apres[0]["ok"]}
            e_verts = [k for k, x in enumerate(l.get("E", [])) if x["ok"] and x["attente"].startswith("recherche ")
                       and not x["attente"].startswith("recherche nationale")]
            if "E" not in out and e_verts:
                vus_verts.add("E")
                faux = copy.deepcopy(tours)
                for o in faux[i]["trace"].get("outils", []):
                    if o["nom"] in RECHERCHES:
                        o["arguments"] = {k: v for k, v in _args(o).items() if k not in GEO}
                out["E"] = {"tour": f"{conv['id']} t{i}", "rouge": not rejouer(conv, faux)[i]["E"][e_verts[0]]["ok"]}
            if "F" not in out and l.get("F", {}).get("ok") and reel[i - 1] and not reel[i - 1]["panne"] \
                    and (tours[i - 1].get("trace") or {}).get("profil_apres"):
                vus_verts.add("F")
                faux = copy.deepcopy(tours)
                faux[i]["trace"]["profil_avant"] = {}
                out["F"] = {"tour": f"{conv['id']} t{i}", "rouge": not rejouer(conv, faux)[i]["F"]["ok"]}
    out["sans_tour_vert"] = [k for k in "ABCDEF" if k not in vus_verts]
    out["tous_rouges"] = all(v["rouge"] for k, v in out.items() if k in "ABCDEF")
    return out


def mesurer(tag: str, fichier: str, limite: list[str] | None = None) -> dict:
    """`limite` : seulement ces conversations (fumée du palier 0) ; sans elle, une conversation absente est en panne."""
    _, sha = charger_banc("g5")
    gate = json.loads(BANCS["g5"].read_text(encoding="utf-8"))
    if limite:
        gate = {**gate, "conversations": [c for c in gate["conversations"] if c["id"] in limite]}
    recs = read_jsonl(RESULTATS / tag / fichier)
    par_conv = _par_conversation(recs)
    base = bc.Base.ouvrir(bc.BASE_DEFAUT)
    try:
        lieux = Lieux(base)
        lignes = [l for c in gate["conversations"] for l in mesurer_conversation(c, par_conv.get(c["id"]) or [], lieux)]
        t = temoins(gate, par_conv, lieux)
    finally:
        base.fermer()
    jouees = [c["id"] for c in gate["conversations"] if len(par_conv.get(c["id"]) or []) == len(c["tours"])]
    return {"tag": tag, "fichier": fichier, "gate_g5_sha256": sha, "limite": limite or None,
            "conversations_jouees": len(jouees),
            "tours": len(lignes), "pannes": sum(1 for l in lignes if l["panne"]),
            "secours": sum(1 for l in lignes if l["secours"]), "criteres": criteres(lignes), "temoins": t,
            "valide": t["tous_rouges"], "lignes": lignes}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tag", required=True)
    ap.add_argument("--fichier", required=True)
    ap.add_argument("--sortie", default="", help="fichier JSON écrit (défaut : <tag>/gate_g5_<fichier>.json)")
    ap.add_argument("--limite", default="", help="ids de conversations séparés par des virgules (fumée)")
    a = ap.parse_args(argv)
    r = mesurer(a.tag, a.fichier, [x for x in a.limite.split(",") if x] or None)
    sortie = Path(a.sortie) if a.sortie else RESULTATS / a.tag / f"gate_g5_{Path(a.fichier).stem}.json"
    sortie.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in r.items() if k != "lignes"}, ensure_ascii=False, indent=1))
    return 0 if r["valide"] else 2


if __name__ == "__main__":
    sys.exit(main())
