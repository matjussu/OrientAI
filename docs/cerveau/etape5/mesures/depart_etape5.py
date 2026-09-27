"""Point de départ de l'étape 5 (la conversation), mesuré sur les traces de l'étape 6. Zéro appel d'API.

    .venv/bin/python docs/cerveau/etape5/mesures/depart_etape5.py      # écrit depart_etape5.json à côté

Lit les trois fichiers joués sur le code de l'étape 6 (tag `2026-09-27_v2e6`) : vertical (79 tours), lot 0 (67 tours),
gate F (32 tours, palier 1 bis). Pour chaque tour, la règle de clarification (contrat du cerveau, section 5) :

- R1 répondre d'abord : si la réponse pose une question, au moins 150 caractères avant la première (critère 3 du
  gate F, même fonction `_questions`, bloc « Sources » exclu) ;
- R2 au plus 2 questions ;
- R3 pas de liste chiffrée sans critère : une réponse qui chiffre au moins 3 formations distinctes (chiffres adossés
  de la vérification finale) alors qu'aucune recherche de la conversation n'a porté de filtre de lieu, ou aucune de
  filtre de domaine. Les formations nommées par l'élève (`trouver_formation`) ne font pas une liste ;
- R4 ne pas redemander : une question dont le thème (lexique ci-dessous) correspond à un champ déjà connu du
  profil au début du tour. Candidats seulement : chacun est relu à la main (section 1 du contrat) ;
- profil : ce que l'élève a dit de lui dans son message (lexique ci-dessous) et que le profil ne porte pas après le
  tour ; champs du profil qui changent ou disparaissent d'un tour à l'autre.

Angles morts publiés : le lexique des thèmes et des informations dites est écrit à la main, sa précision se lit à la
relecture des candidats ; une ville dite sans majuscule, ou absente de la table des communes de la base C, n'est pas
vue ; une région n'a pas de champ dans le profil (constat, section 1 du contrat).
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))

from src.eval.multiversion.gate_f import SOURCES_AJOUTEES, _questions  # noqa: E402
from src.v2.outils import Outils, normaliser  # noqa: E402

TAG = RACINE / "results/multiversion/2026-09-27_v2e6"
FICHIERS = {"vertical": TAG / "v2e6__vertical.jsonl", "lot0": TAG / "v2e6__lot0.jsonl",
            "gatef": TAG / "palier1bis/v2e6__gatef.jsonl"}
SORTIE = Path(__file__).with_name("depart_etape5.json")
MIN_AVANT = 150
MIN_LISTE = 3
GEO = ("communes", "departements", "regions", "pres_de", "regions_academiques")
DOMAINE = ("types", "filieres", "intitule_contient", "mention_contient", "secteurs")
RECHERCHES = ("chercher_formations", "chercher_masters")

# Thème d'une question -> champs du profil qui y répondent.
THEMES = {
    "zone": (r"\b(ville|r[ée]gion|zone|acad[ée]mie|d[ée]partement|o[uù] (?:habites|vis|es|êtes|habitez|voudrais|veux|"
             r"aimerais|souhaites|souhaitez)|pr[eè]s de chez|partir|loin|bouger|d[ée]m[ée]nager|mobilit)",
             ("commune", "mobilite_km", "pret_a_partir")),
    "bac": (r"\b(bac|sp[ée]cialit|sp[ée]s?\b|voie|fili[eè]re g[ée]n[ée]rale|sti2d|stmg|st2s|stl|terminale|premi[eè]re|"
            r"en quelle classe|quelle classe)", ("voie_bac", "specialites", "specialite_bac_pro", "niveau_actuel")),
    "moyenne": (r"\b(moyenne|tes notes|ses notes|vos notes|niveau (?:en|scolaire|g[ée]n[ée]ral)|r[ée]sultats scolaires)",
                ("moyenne", "moyenne_detail")),
    "alternance": (r"\b(alternance|apprentissage)", ("alternance",)),
    "budget": (r"\b(budget|co[uû]t|financ|frais)", ("budget",)),
}

# Ce que l'élève dit de lui -> champ attendu dans le profil après le tour.
DIT = {
    "voie_bac": r"\b(sti2d|stmg|st2s|stl|std2a|stav|bac pro|bac g[ée]n[ée]ral|voie g[ée]n[ée]rale|bac techno)",
    "specialites": r"\b(sp[ée]s?\b|sp[ée]cialit[ée]s?|maths? expertes?|maths? compl[ée]mentaires?|\bnsi\b|\bsvt\b|"
                   r"physique[- ]chimie|\bses\b|hggsp|\bhlp\b)",
    "moyenne": r"\b(\d{1,2}(?:[,.]\d+)? de moyenne|moyenne (?:de|à|a) \d{1,2}|\d{1,2}(?:[,.]\d+)?\s?/\s?20)",
    "alternance": r"\b(alternance|apprentissage|alternant)",
    "mobilite": r"\b(pas loin|pr[eè]s de chez|pas partir|partir loin|pas bouger|\d+\s?km|rester (?:à|a|dans|en)|"
                r"n'importe o[uù]|partout en france|d[ée]m[ée]nager)",
    "budget": r"\b(budget|pas les moyens|moyens financiers|pas cher|co[uû]te? cher|gratuit)",
}
CHAMPS_DIT = {"voie_bac": ("voie_bac", "specialite_bac_pro"), "specialites": ("specialites",),
              "moyenne": ("moyenne", "moyenne_detail"), "alternance": ("alternance",),
              "mobilite": ("mobilite_km", "pret_a_partir"), "budget": ("budget",), "commune": ("commune",)}
# Mots à majuscule qui sont aussi des noms de communes et reviennent dans les messages sans désigner un lieu.
FAUX_LIEUX = {"bac", "maths", "master", "licence", "bonjour", "salut", "merci", "pass", "las", "but", "bts", "ifsi",
              "info", "prepa", "france", "paris saclay", "sante"}


def lire(chemin: Path) -> list[dict]:
    return [json.loads(x) for x in chemin.read_text(encoding="utf-8").splitlines() if x.strip()]


def communes_du_message(message: str, communes: set[str]) -> list[str]:
    """Noms de communes de la base C écrits avec une majuscule dans le message (1 à 3 mots)."""
    vus = []
    mots = re.findall(r"[A-ZÉÈÂÎÔÛ][\w'’-]+(?:[ -](?:sur|en|les|la|le|de|d'|du|[A-ZÉÈÂÎÔÛ][\w'’-]+))*", message)
    for m in mots:
        cle = normaliser(m)
        if cle in communes and cle not in FAUX_LIEUX and len(cle) >= 3:
            vus.append(m)
    return vus


def filtres_conversation(tours: list[dict], jusqu_a: int) -> tuple[bool, bool]:
    """(un filtre de lieu, un filtre de domaine) dans une recherche de la conversation, jusqu'au tour inclus."""
    geo = dom = False
    for t in tours[:jusqu_a + 1]:
        for o in (t.get("trace") or {}).get("outils", []):
            if o["nom"] not in RECHERCHES or not o.get("execute"):
                continue
            a = o.get("arguments")
            if isinstance(a, str):
                try:
                    a = json.loads(a)
                except ValueError:
                    a = {}
            a = a if isinstance(a, dict) else {}
            geo |= any(a.get(k) for k in GEO)
            dom |= any(a.get(k) for k in DOMAINE)
    return geo, dom


def _titre(reponse: str, position: int) -> bool:
    """La question commence une ligne de titre (« # ») ou une ligne ouverte en gras (« **Et après ? ») : elle reprend
    la question de l'élève pour y répondre, elle ne lui en pose pas une."""
    debut = reponse.rfind("\n", 0, position) + 1
    ligne = re.sub(r"^\s*(?:[->]\s+)?", "", reponse[debut:])
    return ligne.startswith(("#", "**"))


def temoins(lignes_par_banc: dict[str, list[dict]], tours_par_banc: dict[str, dict[str, list[dict]]]) -> dict:
    """Contrôles positifs (règle 9) : un sabotage de chaque mesure doit être compté.
    - R4 : un tour réel qui pose une question de zone, rejoué avec une commune ajoutée au profil de départ ;
    - R3 : un tour réel qui chiffre au moins 3 formations, rejoué avec le profil et les filtres de lieu effacés ;
    - R2 corrigé : une réponse réelle à laquelle on ajoute 3 questions à l'élève."""
    out = {}
    for banc, tours_conv in tours_par_banc.items():
        for tours in tours_conv.values():
            for i, t in enumerate(tours):
                qs = [q for _, q in _questions(t.get("answer") or "")]
                if "r4" not in out and any(re.search(THEMES["zone"][0], q.lower()) for q in qs):
                    faux = json.loads(json.dumps(tours))
                    faux[i]["trace"]["profil_avant"] = {**(faux[i]["trace"].get("profil_avant") or {}),
                                                        "commune": "Témoin"}
                    out["r4"] = {"tour": f"{t['id']} t{i}", "compte": bool(mesurer_tour(faux, i, set())["r4_candidats_redemande"])}
                if "r3" not in out and len(formations_chiffrees(t)) >= MIN_LISTE:
                    faux = json.loads(json.dumps(tours))
                    for x in faux[:i + 1]:
                        x["trace"]["profil_apres"] = {}
                        for o in x["trace"].get("outils", []):
                            if isinstance(o.get("arguments"), dict):
                                o["arguments"] = {k: v for k, v in o["arguments"].items() if k not in GEO}
                    out["r3"] = {"tour": f"{t['id']} t{i}", "compte": mesurer_tour(faux, i, set())["r3_liste_chiffree_sans_critere"]}
                if "r2" not in out and t.get("answer"):
                    faux = json.loads(json.dumps(tours))
                    # avant le bloc « Sources » écrit par le code, que le compteur ne lit pas (gate F, v1.7)
                    corps, sep, sources = t["answer"].partition(SOURCES_AJOUTEES)
                    faux[i]["answer"] = corps + "\n\nTu es en quelle classe ? Tu vis où ? Tu aimes quoi ?" + sep + sources
                    out["r2"] = {"tour": f"{t['id']} t{i}", "compte": mesurer_tour(faux, i, set())["r2_corrige"]}
    out["tous_rouges"] = all(v["compte"] for k, v in out.items() if k != "tous_rouges")
    return out


def formations_chiffrees(tour: dict) -> list[str]:
    vf = (tour.get("trace") or {}).get("verification_finale") or {}
    ids = []
    for c in vf.get("adosses") or []:
        for p in c.get("porteurs") or []:
            if p["id"].startswith(("psup:", "mm:", "app:")) and p["id"] not in ids:
                ids.append(p["id"])
    return ids


def nommees(tours: list[dict], jusqu_a: int) -> set[str]:
    out = set()
    for t in tours[:jusqu_a + 1]:
        for o in (t.get("trace") or {}).get("outils", []):
            if o["nom"] == "trouver_formation" and o.get("execute"):
                out |= set(o.get("ids_rendus") or [])
    return out


def mesurer_tour(tours: list[dict], i: int, communes: set[str]) -> dict:
    t = tours[i]
    tr = t.get("trace") or {}
    rep = t.get("answer") or ""
    qs = _questions(rep)
    avant = qs[0][0] if qs else None
    profil_avant = tr.get("profil_avant") or {}
    profil_apres = tr.get("profil_apres") or {}
    l = {"id": t["id"], "tour": t["turn"], "erreur": bool(t.get("error")), "secours": tr.get("secours"),
         "court_circuit": tr.get("court_circuit"), "questions": [q for _, q in qs],
         "caracteres_avant_premiere_question": avant}
    l["r1_question_sans_reponse_d_abord"] = bool(qs) and avant < MIN_AVANT
    l["r2_plus_de_2_questions"] = len(qs) > 2
    # R2 corrigé (proposé à la section 1 du contrat) : un titre (« ## Et tes chances ? ») ou une ligne en gras qui
    # reprend la question de l'élève n'est pas une question posée à l'élève.
    qs_eleve = [(p, q) for p, q in qs if not _titre(rep, p)]
    l["questions_a_l_eleve"] = [q for _, q in qs_eleve]
    l["r1_corrige"] = bool(qs_eleve) and qs_eleve[0][0] < MIN_AVANT
    l["r2_corrige"] = len(qs_eleve) > 2
    # R3 : zone connue = un filtre de lieu dans une recherche de la conversation, ou une commune au profil ; domaine
    # connu = un filtre de domaine, ou des intérêts au profil.
    chiffrees = [x for x in formations_chiffrees(t) if x not in nommees(tours, i)]
    geo, dom = filtres_conversation(tours, i)
    zone = geo or bool(profil_apres.get("commune"))
    domaine = dom or bool(profil_apres.get("interets"))
    l["formations_chiffrees"] = len(chiffrees)
    l["filtre_lieu"], l["filtre_domaine"], l["zone_connue"], l["domaine_connu"] = geo, dom, zone, domaine
    l["r3_liste_chiffree_sans_critere"] = len(chiffrees) >= MIN_LISTE and not (zone and domaine)
    # R4, candidats
    redemandes = []
    for _, q in qs:
        qn = q.lower()
        for theme, (motif, champs) in THEMES.items():
            if re.search(motif, qn) and any(profil_avant.get(c) not in (None, [], "") for c in champs):
                redemandes.append({"theme": theme, "question": q,
                                   "connu": {c: profil_avant[c] for c in champs if profil_avant.get(c) not in (None, [], "")}})
    l["r4_candidats_redemande"] = redemandes
    # profil : dit mais non enregistré
    msg = t.get("question") or ""
    dits = [k for k, motif in DIT.items() if re.search(motif, msg.lower())]
    lieux = communes_du_message(msg, communes)
    if lieux:
        dits.append("commune")
    non_notes = [k for k in dits if not any(profil_apres.get(c) not in (None, [], "") for c in CHAMPS_DIT[k])]
    l["dit_dans_le_message"] = dits
    l["lieux_du_message"] = lieux
    l["dit_non_enregistre"] = non_notes
    l["mettre_a_jour_profil"] = sum(1 for o in tr.get("outils", []) if o["nom"] == "mettre_a_jour_profil")
    l["profil_avant"], l["profil_apres"] = profil_avant, profil_apres
    changes = {k: {"avant": v, "apres": profil_apres.get(k)} for k, v in profil_avant.items()
               if k != "formations_citees" and profil_apres.get(k) != v}
    l["champs_changes_ou_perdus"] = changes
    return l


def continuite(tours: list[dict]) -> list[dict]:
    """Le profil au début du tour n est-il celui de la fin du tour n-1 ? (état porté par le lanceur)"""
    out = []
    for a, b in zip(tours, tours[1:]):
        pa = (a.get("trace") or {}).get("profil_apres")
        pb = (b.get("trace") or {}).get("profil_avant")
        if pa is not None and pb is not None and pa != pb:
            out.append({"id": b["id"], "tour": b["turn"], "fin_precedent": pa, "debut": pb})
    return out


def main() -> int:
    communes = {normaliser(r[0]) for r in Outils().base.con.execute("SELECT DISTINCT nom FROM commune")}
    res = {"tag": "2026-09-27_v2e6", "fichiers": {}, "regle": "contrat du cerveau, section 5", "bancs": {}}
    par_banc: dict[str, dict[str, list[dict]]] = {}
    for banc, chemin in FICHIERS.items():
        res["fichiers"][banc] = {"chemin": str(chemin.relative_to(RACINE)),
                                 "sha256": hashlib.sha256(chemin.read_bytes()).hexdigest()}
        recs = lire(chemin)
        par_conv: dict[str, list[dict]] = {}
        for r in sorted(recs, key=lambda r: (r["id"], r["turn"])):
            par_conv.setdefault(r["id"], []).append(r)
        par_banc[banc] = par_conv
        lignes, rupture = [], []
        for tours in par_conv.values():
            lignes += [mesurer_tour(tours, i, communes) for i in range(len(tours))]
            rupture += continuite(tours)
        multi = {c for c, ts in par_conv.items() if len(ts) > 1}
        juges = [l for l in lignes if not l["erreur"] and not l["court_circuit"]]

        def compte(cle, sous=None):
            sel = [l for l in juges if sous is None or sous(l)]
            return {"n": sum(1 for l in sel if l[cle]), "sur": len(sel),
                    "tours": [f"{l['id']} t{l['tour']}" for l in sel if l[cle]]}
        res["bancs"][banc] = {
            "tours": len(lignes), "conversations": len(par_conv), "conversations_multi_tours": len(multi),
            "tours_apres_le_premier": sum(1 for l in lignes if l["tour"] > 0),
            "tours_mesures": len(juges),
            "tours_avec_question": sum(1 for l in juges if l["questions"]),
            "r1_question_sans_reponse_d_abord": compte("r1_question_sans_reponse_d_abord"),
            "r2_plus_de_2_questions": compte("r2_plus_de_2_questions"),
            "r1_corrige": compte("r1_corrige"),
            "r2_corrige": compte("r2_corrige"),
            "r3_liste_chiffree_sans_critere": compte("r3_liste_chiffree_sans_critere"),
            "r4_candidats_redemande": {"n": sum(1 for l in juges if l["r4_candidats_redemande"]),
                                       "sur": sum(1 for l in juges if l["questions"]),
                                       "tours": [f"{l['id']} t{l['tour']}" for l in juges if l["r4_candidats_redemande"]]},
            "dit_non_enregistre": {"n": sum(1 for l in juges if l["dit_non_enregistre"]),
                                   "sur": sum(1 for l in juges if l["dit_dans_le_message"]),
                                   "par_champ": {k: sum(1 for l in juges if k in l["dit_non_enregistre"])
                                                 for k in CHAMPS_DIT}},
            "tours_sans_mettre_a_jour_profil_alors_que_l_eleve_dit": sum(
                1 for l in juges if l["dit_dans_le_message"] and not l["mettre_a_jour_profil"]),
            "champs_changes_ou_perdus": [{"tour": f"{l['id']} t{l['tour']}", **{"champs": l["champs_changes_ou_perdus"]}}
                                         for l in juges if l["champs_changes_ou_perdus"]],
            "rupture_de_profil_entre_tours": rupture,
            "lignes": lignes,
        }
    res["temoins"] = temoins({}, par_banc)
    SORTIE.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for banc, b in res["bancs"].items():
        print(banc, {k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk != "tours"})
                     for k, v in b.items() if k not in ("lignes",)})
    print("temoins", res["temoins"])
    return 0 if res["temoins"]["tous_rouges"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
