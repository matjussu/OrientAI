"""Page HTML autonome : la règle de forme rendue sur des réponses réelles (ordre 2026-10-01-1630).

Aucun appel. Lit `regle_forme.json` (produit par `regle_forme.py`), les réponses de results/multiversion/ et la base C.
Tout ce que la page affiche vient de ces fichiers : texte du modèle tel que servi, étapes tracées, noms officiels,
chiffres, sources et liens de la base. Usage :

    python docs/forme/mesures/regle_forme.py && python docs/forme/mesures/page_rendu.py
    # écrit docs/forme/rendu/rendu-forme.html
"""
from __future__ import annotations

import html
import json
import os
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import regle_forme as rf  # noqa: E402

SORTIE = ICI.parent / "rendu/rendu-forme.html"
URL_MM = "https://monmaster.gouv.fr/formation/{uai}/{ifc}/detail"   # vérifié au navigateur le 01/10 (FAISABILITE, 4)

# (cas, corpus, id, tour, note) : choisis dans regle_forme.json, classe stable entre bornes sauf mention.
EXEMPLES = [
    ("texte", "v2e5", "F-QSAN-18", 0, "Aucune formation chiffrée : texte seul, sources de procédure regroupées en bas."),
    ("texte", "v2e5", "L12", 0, "Question de bourse : aucune formation citée."),
    ("liste", "v2e5", "F-R16", 0, "3 formations : liste compacte."),
    ("liste", "v2e5", "F-NINF-07", 0, "3 formations, dont une prépa nommée par l'élève."),
    ("liste", "v2e5", "F-R09", 0, "4 IFSI : liste compacte, colonnes prises dans les chiffres que la réponse cite."),
    ("tableau", "v2e5", "G5-08", 1, "14 formations : tableau triable."),
    ("tableau", "v2e5", "F-R08", 0, "PASS et LAS à Rennes : le nom distinctif vient de formation.specialite."),
    ("fiche", "v2e5", "F-HSAN-21", 0, "Une seule formation visée : une fiche."),
    ("tableau_modele", "v2e5", "F-HSAN-02", 0, "Le modèle a écrit son propre tableau : le bloc du code le remplacerait."),
    ("melange", "v2e5", "V-INF-01", 0, "Parcoursup et MonMaster dans la même réponse : deux blocs."),
    ("longue", "v2e6", "E02", 0, "27 formations (v2e6, aucun cas de 20+ en v2e5) : regroupées par établissement, puis « voir plus »."),
    ("absence", "v2e5", "G5-09", 2, "Absence affirmée (« Aucune formation ne ressort de ces trois recherches »), puis 4 BTS nommés sans chiffre : la ligne « Vérifié » s'ouvre d'office."),
]
# Deux traces réelles pour les étapes (livrable « flux v2 ») : un tour à 6 outils et un tour santé avec procédure.
TRACES_ETAPES = [("v2e5", "F-R10", 0), ("v2e5", "G5-06", 0)]
TITRES = {
    "texte": "Texte seul", "liste": "Liste compacte (1 à 5)", "tableau": "Tableau triable (6 et plus)",
    "fiche": "Trou : formation unique", "tableau_modele": "Trou : tableau écrit par le modèle",
    "melange": "Trou : Parcoursup et MonMaster mêlés", "longue": "Trou : très longue liste",
    "absence": "Trou : absence affirmée",
}
SOURCES_COURTES = {
    "parcoursup_2025": "Parcoursup 2025 (MESR)", "parcoursup_2024": "Parcoursup 2024 (MESR)",
    "parcoursup_2023": "Parcoursup 2023 (MESR)", "page_publique_parcoursup": "fiche Parcoursup",
    "page_publique_monmaster": "fiche MonMaster", "monmaster_2025": "MonMaster 2025 (MESR)",
    "parcoursup_apprentissage_2025": "Parcoursup apprentissage 2025 (MESR)", "insersup": "InserSup (MESR)",
    "inserjeunes_bts": "InserJeunes", "onisep_ideo_actions_es": "Onisep",
}
DEFAUT = {"psup": ["places", "taux_acces"], "psup_app": ["places"], "mm": ["capacite_accueil", "taux_acces"]}


def lien(f: dict) -> str | None:
    if f["espace"] == "mm":
        return URL_MM.format(uai=f["uai"], ifc=f["identifiant_source"]) if f.get("uai") else None
    return f.get("lien")


def nom_affiche(f: dict) -> str:
    """Intitulé officiel ; les intitulés MonMaster sont en capitales dans la base, mis en casse de phrase."""
    t = re.sub(r"\s*-\s*$", "", f["intitule"].strip())       # « Double licence - Maths / Info - » dans la base
    return t[:1] + t[1:].lower() if f["espace"] == "mm" and t.isupper() else t


def valeur(c: sqlite3.Connection, id_: str, champ: str, session: str | None) -> dict | None:
    q = "select session, valeur_num, valeur_texte, unite, source_id from valeur where id = ? and champ = ? " \
        "and statut = 'disponible'"
    lignes = c.execute(q + (" and session = ?" if session else "") + " order by session desc",
                       (id_, champ, session) if session else (id_, champ)).fetchall()
    if not lignes:
        return None
    s, n, t, u, src = lignes[0]
    if n is None and not t:
        return None
    return {"session": s, "valeur": n if n is not None else t, "unite": u, "source_id": src}


def fmt(v: dict) -> str:
    x = v["valeur"]
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    if isinstance(x, (int, float)):
        s = f"{x:,}".replace(",", " ").replace(".", ",")
        return s + (" %" if v["unite"] == "%" else "")
    return str(x)


def colonnes(c: sqlite3.Connection, d: dict, ids: list[str], espace: str) -> list[tuple[str, str | None]]:
    """Les champs que la réponse a chiffrés pour ces formations (au plus 3), sinon les champs par défaut."""
    compte: Counter = Counter()
    sessions: dict[str, Counter] = {}
    for a in (d["trace"].get("verification_finale") or {}).get("adosses") or []:
        for p in a["porteurs"]:
            if p["id"] in ids and rf.portee(c, p["id"], p["cle"]) == "formation":
                champ, _, sess = p["cle"].partition("@")
                compte[champ] += 1
                sessions.setdefault(champ, Counter())[sess] += 1
    choisis = [ch for ch, _ in compte.most_common(3)]
    if not choisis:
        choisis = DEFAUT.get(espace, ["places"])
    # Un chiffre identique sur plusieurs millésimes les porte tous (26 places en 2023, 2024 et 2025 pour F-HSAN-21) :
    # à égalité, le plus récent. Sans ça, l'ordre d'insertion affichait 2023 (relevé par Jarvis le 01/10).
    return [(ch, max(sessions[ch].items(), key=lambda kv: (kv[1], kv[0]))[0] if ch in sessions else None)
            for ch in choisis]


def libelle_champ(c: sqlite3.Connection, champ: str) -> str:
    r = c.execute("select libelle from champ where champ = ?", (champ,)).fetchone()
    return r[0] if r else champ


def source_info(c: sqlite3.Connection, source_id: str, f: dict) -> dict:
    r = c.execute("select libelle, url from source where source_id = ?", (source_id,)).fetchone()
    url = lien(f) if source_id.startswith("page_publique") else (r[1] if r else None)
    return {"court": SOURCES_COURTES.get(source_id, (r[0] if r else source_id)[:40]), "url": url}


# ─────────── étapes : ce que le code afficherait (dérivé des arguments tracés, rien d'autre) ───────────

TYPES_LISIBLES = {"but": "BUT", "bts": "BTS", "licence": "licences", "cpge": "prépas", "master": "masters",
                  "pass": "PASS", "las": "LAS", "ifsi": "IFSI", "diplome_sante": "diplômes de santé",
                  "ecole_ingenieur": "écoles d'ingénieurs", "cupge": "CUPGE"}


def etape_lisible(o: dict, fiches: dict) -> str:
    """Proposition : la phrase d'étape construite par le code depuis l'outil et ses arguments (aucun nom inventé :
    un code de département reste un code, faute de nom dans la base)."""
    a = o.get("arguments") if isinstance(o.get("arguments"), dict) else {}
    lieu = ""
    if isinstance(a.get("pres_de"), dict):
        lieu = f" à moins de {a['pres_de'].get('rayon_km')} km de {a['pres_de'].get('commune')}"
    elif a.get("communes"):
        lieu = " à " + ", ".join(map(str, a["communes"]))
    elif a.get("departements"):
        lieu = " dans le département " + ", ".join(map(str, a["departements"]))
    n = len(o.get("ids_rendus") or [])
    trouve = (" : recherche refusée, je la reformule" if o.get("erreur")   # F-R10 : filtre_invalide, pas un vide
              else f" : {n} trouvée{'s' if n > 1 else ''}" if n else " : aucune trouvée") \
        if o["nom"] in ("chercher_formations", "chercher_masters") else ""
    nom = o["nom"]
    if nom == "chercher_formations":
        types = [TYPES_LISIBLES.get(t, t) for t in a.get("types") or []]
        quoi = " ".join(filter(None, [" ou ".join(types), " ".join(a.get("filieres") or []), a.get("intitule_contient")]))
        if types:
            return f"Je cherche les {quoi}{lieu}{trouve}"
        return f"Je cherche les formations « {quoi} »{lieu}{trouve}" if quoi else f"Je cherche des formations{lieu}{trouve}"
    if nom == "chercher_masters":
        return f"Je cherche les masters {a.get('mention_contient') or ''}{lieu}{trouve}".replace("  ", " ")
    if nom in ("lire_fiche", "comparer"):
        ids = a.get("ids") or ([a["id"]] if a.get("id") else [])
        noms = list(dict.fromkeys(fiches[i]["etablissement"] or nom_affiche(fiches[i]) for i in map(str, ids) if i in fiches))
        verbe = "Je compare" if nom == "comparer" else "Je lis"
        return f"{verbe} {len(ids)} fiche{'s' if len(ids) > 1 else ''} officielle{'s' if len(ids) > 1 else ''}" + \
            (f" ({', '.join(noms[:3])}{'…' if len(noms) > 3 else ''})" if noms else "")
    if nom == "trouver_formation":
        return f"Je retrouve « {a.get('texte', '')} »"
    if nom == "trouver_commune":
        return f"Je situe {a.get('nom', '')}"
    if nom == "mettre_a_jour_profil":
        return "Je note ton profil"
    if nom == "chercher_connaissance":
        return "Je lis les textes officiels (procédures)"
    if nom == "lister_valeurs":
        return "Je vérifie les filtres possibles"
    return f"J'utilise {nom}"


# ───────────────────────────── Texte du modèle ─────────────────────────────

def inline(t: str) -> str:
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"(https?://[^\s<)]+)", r'<a href="\1" target="_blank" rel="noopener">lien</a>', t)


def markdown(t: str, sans_tableau: bool = False) -> str:
    out, liste, tab = [], False, []

    def vider_tab():
        nonlocal tab
        if not tab:
            return
        if sans_tableau:
            out.append('<p class="remplace">Tableau écrit par le modèle, remplacé par le bloc du code ci-dessous.</p>')
        else:
            lignes = [[inline(x.strip()) for x in l.strip().strip("|").split("|")] for l in tab
                      if not rf._SEPARATEUR.match(l)]
            corps = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in lignes[1:])
            out.append('<div class="defile"><table class="md"><thead><tr>' +
                       "".join(f"<th>{x}</th>" for x in lignes[0]) + f"</tr></thead><tbody>{corps}</tbody></table></div>")
        tab = []

    for l in t.split("\n"):
        if rf._TABLEAU_MD.match(l):
            tab.append(l)
            continue
        vider_tab()
        m = re.match(r"^\s*(?:[-*•]|\d+[.)])\s+(.*)", l)
        if m:
            if not liste:
                out.append("<ul>")
                liste = True
            out.append(f"<li>{inline(m.group(1))}</li>")
            continue
        if liste:
            out.append("</ul>")
            liste = False
        if l.strip().startswith("#"):
            out.append(f"<p><strong>{inline(l.strip('# '))}</strong></p>")
        elif l.strip():
            out.append(f"<p>{inline(l)}</p>")
    vider_tab()
    if liste:
        out.append("</ul>")
    return "".join(out)


# ───────────────────────────── Un exemple ─────────────────────────────

def bloc_formations(c, d, ids, fiches, cas) -> dict:
    groupes = []
    for esp_nom, esp in (("Parcoursup", ("psup", "psup_app")), ("MonMaster", ("mm",))):
        mes = [i for i in ids if i in fiches and fiches[i]["espace"] in esp]
        if not mes:
            continue
        espace = "mm" if esp == ("mm",) else ("psup" if any(fiches[i]["espace"] == "psup" for i in mes) else "psup_app")
        cols = colonnes(c, d, mes, espace)
        lignes = []
        for i in mes:
            f = fiches[i]
            vals = []
            for ch, sess in cols:
                v = valeur(c, i, ch, sess) or valeur(c, i, ch, None)
                if v and os.environ.get("FORME_SABOTAGE") == "chiffre_invente" and isinstance(v["valeur"], (int, float)):
                    v = {**v, "valeur": v["valeur"] + 1}     # levier de falsification de controle_page.py, jamais publié
                vals.append(None if not v else {"champ": ch, "brut": v["valeur"], "texte": fmt(v), "tri": v["valeur"] if isinstance(v["valeur"], (int, float)) else None,
                                                "session": v["session"], **source_info(c, v["source_id"], f)})
            lignes.append({"id": i, "nom": nom_affiche(f), "distinctif": f.get("specialite"),
                           "etablissement": f.get("etablissement"), "commune": f.get("commune"), "lien": lien(f),
                           "apprentissage": f["espace"] == "psup_app", "valeurs": vals})
        groupes.append({"plateforme": esp_nom, "colonnes": [libelle_champ(c, ch) + (f" ({s})" if s else "")
                                                            for ch, s in cols], "lignes": lignes})
    return {"groupes": groupes}


def exemple(c, cas, corpus, id_, tour, note, mesures) -> dict:
    d = next(x for x in rf.charger(corpus) if x["id"] == id_ and x.get("turn") == tour)
    m = next(x for x in mesures[corpus]["reponses"] if x["id"] == id_ and x["turn"] == tour)
    fiches = rf.charger_fiches(rf.ids_utiles(d))
    t = d["trace"]
    ids = m["ids_b"] + m["ids_en_passant"]
    adosses = (t.get("verification_finale") or {}).get("adosses") or []
    return {
        "cas": cas, "titre_cas": TITRES[cas], "note": note, "corpus": corpus, "id": id_, "tour": tour,
        "banc": d.get("banc"), "question": d["question"], "historique": [h["content"] for h in d.get("history") or []
                                                                         if h.get("role") == "user"][-2:],
        "latence_s": d.get("latency_s"), "secours": m["secours"],
        "texte_html": markdown(d["answer"], sans_tableau=m["tableau_markdown"] and bool(ids)),
        "texte_original_html": markdown(d["answer"]) if m["tableau_markdown"] else None,
        "etapes_actuelles": t.get("etapes") or [],
        "etapes_proposees": [etape_lisible(o, fiches) for o in t.get("outils") or [] if o.get("execute", True)],
        "verifie": {"chiffres": len(adosses), "fiches": m["n_b"], "consultees": m["fiches_rendues_tour"],
                    "garantie": t.get("garantie_adosses")},
        "classe": m["classe_c"], "n": m["n_c"], "n_b": m["n_b"], "n_b_max": m["n_b_max"],
        "stable": m["classe_b_stable"], "en_passant": len(m["ids_en_passant"]),
        "absence": m["absence"], "ouvrir_verifie": bool(m["absence"]),
        "bloc": bloc_formations(c, d, ids, fiches, cas) if ids else None,
    }


def main() -> None:
    mesures = json.loads((ICI / "regle_forme.json").read_text(encoding="utf-8"))["corpus"]
    c = sqlite3.connect(rf.BASE)
    traces = []
    for corpus, id_, tour in TRACES_ETAPES:
        d = next(x for x in rf.charger(corpus) if x["id"] == id_ and x.get("turn") == tour)
        fi = rf.charger_fiches(rf.ids_utiles(d))
        outils = [o for o in d["trace"].get("outils") or [] if o.get("execute", True)]
        traces.append({"id": id_, "tour": tour, "question": d["question"], "latence_s": d.get("latency_s"),
                       "etapes": [{"outil": o["nom"], "actuelle": a, "proposee": etape_lisible(o, fi)}
                                  for o, a in zip(outils, d["trace"].get("etapes") or [])]})
    donnees = {"traces": traces, "exemples": [exemple(c, *e, mesures) for e in EXEMPLES],
               "comptes": {k: mesures[k]["comptes"] for k in mesures}}
    gabarit = (ICI / "page_rendu.gabarit.html").read_text(encoding="utf-8")
    page = gabarit.replace("/*DONNEES*/null", json.dumps(donnees, ensure_ascii=False).replace("</", "<\\/"))
    sortie = Path(os.environ.get("FORME_SORTIE", SORTIE))
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(page, encoding="utf-8")
    # Aperçu local : la même page dans le squelette que l'outil de publication ajoute (doctype, charset, viewport).
    sortie.with_name("apercu.html").write_text(
        '<!doctype html><html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"></head><body>'
        + page + "</body></html>", encoding="utf-8")
    print("écrit", sortie, f"({len(page) // 1024} Ko, {len(donnees['exemples'])} exemples)")


if __name__ == "__main__":
    main()
