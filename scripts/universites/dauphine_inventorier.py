"""Étape 2 : inventaire page par page et champ par champ de dauphine.psl.eu, lu dans le cache (aucune requête).

Ordre 2026-10-22-1435. Usage (après dauphine_collecter.py) :
    python scripts/universites/dauphine_inventorier.py

Lit docs/universites/dauphine/collecte.json et le cache, écrit docs/universites/dauphine/inventaire_pages.json :
- une entrée par fiche de formation (fiche + ses onglets), chaque champ avec sa valeur, l'URL exacte de la page qui le
  porte et sa date de consultation ;
- les fiches métier et leurs liens vers les formations ;
- les identifiants nationaux lus dans le HTML (Parcoursup g_ta_cod, RNCP) ;
- le taux de présence de chaque champ, par type de fiche.

Les chiffres publiés par l'université (insertion, salaires) portent portee = « selon l'université ». Aucun champ n'est
interprété par un modèle : on ne garde que ce qui se lit dans la structure (bloc de caractéristiques, titres de
section, liens).
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).parent))
from page_html import PageLue, lire_page, propre  # noqa: E402

DOSSIER = Path("docs/universites/dauphine")
INDEX_CACHE = Path.home() / ".cache/orientia-universites/dauphine/index.jsonl"
BASE = "https://dauphine.psl.eu"
SELON = "selon l'université"

RUBRIQUES_FORMATION = {"licences", "masters", "magisteres", "certificats", "diplomes-universite",
                       "programmes-gradues", "preparation-aux-concours"}
ONGLETS = {
    "programme": "programme", "programme-classique": "programme", "programme-alternance": "programme",
    "admissions": "admissions", "carrieres": "carrieres", "vie-du-master": "vie",
    "poursuite-etudes": "poursuite", "poursuite-detudes": "poursuite",
    "mobilite-internationale": "international", "international": "international",
    "bourses-dexcellence": "bourses",
}
MOIS = r"(?:janv|févr|fevr|mars|avr|mai|juin|juil|août|aout|sept|oct|nov|déc|dec)"


def chemin(url: str) -> list[str]:
    return [s for s in urlsplit(url).path.split("/") if s]


def entier(t: str) -> int | None:
    m = re.search(r"\d[\d\s ]*", t or "")
    return int(re.sub(r"\D", "", m.group())) if m else None


# Fiches servies en anglais : 73 URL françaises redirigent, dont une partie vers /en/training/ (M2 enseignés en
# anglais, mesuré le 22/10) ; même bloc, libellés anglais.
ANGLAIS = {"Types of education": "Régime(s) d'études", "ECTS Credits": "Crédits ECTS", "Capacity": "Capacité d'accueil",
           "Academic Year": "Année universitaire", "Language(s)": "Langue(s)", "Internship": "Stage",
           "Type of Diploma": "Type de diplôme"}


def caracteristiques(p: PageLue) -> dict[str, list[str]]:
    """Bloc h5/dd des fiches ; sur les pages de mention, les mêmes libellés sont des titres h2 (mesuré le 22/10)."""
    if p.caracteristiques:
        return {ANGLAIS.get(k, k): v for k, v in p.caracteristiques.items()}
    libelles = ("Régime(s) d'études", "Crédits ECTS", "Capacité d'accueil", "Année universitaire", "Langue(s)",
                "Stage", "Type de diplôme", "Niveau de sortie", "Durée des études", "Niveau d'entrée")
    out = {}
    for s in p.sections:
        if s.titre in libelles and s.texte:
            out[s.titre] = s.texte
    return out


COURRIEL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}")
TELEPHONE = re.compile(r"(?:\+33\s?|0)[1-9](?:[\s.-]?\d{2}){4}")


def caviarder(v):
    """Aucune donnée personnelle versionnée (CLAUDE.md du dépôt, section 9) : les textes de fiche citent parfois
    l'adresse ou le téléphone d'un membre du personnel (mesuré le 22/10 : une adresse nominative dans les admissions).
    Les adresses et numéros sont remplacés dans tout champ texte ; les noms des responsables ne sont jamais lus (la
    section Contacts n'est pas un champ de l'inventaire)."""
    if isinstance(v, str):
        return TELEPHONE.sub("[téléphone retiré]", COURRIEL.sub("[adresse retirée]", v))
    if isinstance(v, list):
        return [caviarder(x) for x in v]
    if isinstance(v, dict):
        return {k: caviarder(x) for k, x in v.items()}
    return v


def champ(valeur, page: dict, portee: str | None = None) -> dict:
    valeur = caviarder(valeur)
    c = {"valeur": valeur, "url": page["url"], "consulte_le": page["consulte_le"]}
    if portee:
        c["portee"] = portee
    return c


def indicateurs_insertion(p: PageLue) -> list[dict]:
    """« 76,5 % Taux d'insertion professionnelle » : valeur puis libellé, dans la section des indicateurs."""
    s = p.section(r"indicateurs d.employabilit|situation des jeunes dipl|insertion|employability")
    if not s:
        return []
    out = []
    for puce in s.puces or s.texte:
        m = re.match(r"^([\d\s ,.]+)\s*(%|€|k€|mois|Mois|jours?)?\s*(.+)$", puce)
        if m and re.search(r"\d", m.group(1)):
            out.append({"valeur": propre(m.group(1)), "unite": m.group(2) or "", "libelle": propre(m.group(3))})
    return out


def source_enquete(p: PageLue) -> str | None:
    t = p.texte_complet()
    m = re.search(r"Enquête[^.]{0,120}(Conférence des Grandes Ecoles|CGE)", t, re.I)
    return propre(m.group(0)) if m else None


def lire_tout() -> tuple[dict[str, dict], dict[str, PageLue]]:
    collecte = json.loads((DOSSIER / "collecte.json").read_text(encoding="utf-8"))
    cache = {}
    for ligne in INDEX_CACHE.read_text(encoding="utf-8").splitlines():
        e = json.loads(ligne)
        cache[e["url"]] = e
    pages, lues = {}, {}
    for e in collecte["pages"]:
        pages[e["url"]] = e
        if e["statut"] == 200:
            html = Path(cache[e["url"]]["chemin"]).read_text(encoding="utf-8", errors="replace")
            lues[e["url"]] = lire_page(html, e["url"])
            lues[e["url"]].html = html  # type: ignore[attr-defined]
    return pages, lues


def g_ta_cods(html: str) -> list[str]:
    return sorted(set(re.findall(r"g_ta_cod=(\d+)", html)))


def rncps(html: str) -> list[str]:
    return sorted(set(re.findall(r"rncp/(\d{4,6})", html, re.I)) | set(re.findall(r"RNCP\s*n?°?\s*(\d{4,6})", html)))


ALIAS: dict[str, str] = {}  # rempli par main() : URL qui redirige -> page française servie


def liens_formation(p: PageLue, connues: set[str]) -> list[dict]:
    out, vus = [], set()
    for href, texte in p.liens:
        s = urlsplit(href)
        if s.netloc != urlsplit(BASE).netloc:
            continue
        u = f"{BASE}{s.path.rstrip('/')}"
        segs = chemin(u)
        if len(segs) < 3 or segs[1] not in RUBRIQUES_FORMATION or u in vus:
            continue
        if segs[-1] in ONGLETS:
            u = u.rsplit("/", 1)[0]
        u = ALIAS.get(u, u)
        if u == p.url.rsplit("/", 1)[0] or u == p.url or u in vus:
            continue
        vus.add(u)
        out.append({"vers": u, "texte": texte, "cible_collectee": u in connues})
    return out


def main() -> None:
    pages, lues = lire_tout()
    connues = set(lues)
    fiches: dict[str, dict] = {}
    onglets_de: dict[str, dict[str, str]] = defaultdict(dict)
    autres: list[str] = []
    alias: dict[str, str] = {}
    for url, p in lues.items():
        segs = chemin(url)
        fin = pages[url]["url_finale"].split("#")[0].rstrip("/").replace("http://", "https://")
        if fin != url and "/en/" not in fin:
            # Redirection vers une autre page française (souvent la mention) : alias, pas une formation de plus.
            alias[url] = fin
            ALIAS[url] = fin
            continue
        if len(segs) < 2 or segs[0] != "formations":
            continue
        rub = segs[1]
        if rub in RUBRIQUES_FORMATION and len(segs) >= 3 and segs[-1] in ONGLETS:
            parent = url.rsplit("/", 1)[0]
            onglets_de[parent].setdefault(ONGLETS[segs[-1]], url)
            onglets_de[parent]["_" + segs[-1]] = url
            continue
        if rub in RUBRIQUES_FORMATION and len(segs) >= 3 and caracteristiques(p):
            fiches[url] = {"rubrique": rub}
        else:
            autres.append(url)

    inventaire = []
    presence: dict[str, Counter] = defaultdict(Counter)
    effectifs: Counter = Counter()
    for url in sorted(fiches):
        p = lues[url]
        pg = pages[url]
        segs = chemin(url)
        ong = onglets_de.get(url, {})
        carac = caracteristiques(p)
        enfants = sorted(u for u in fiches if u.startswith(url + "/") and len(chemin(u)) == len(segs) + 1)
        # Une mention regroupe des fiches enfants ; une page sans enfant est une formation, même quand ses
        # caractéristiques sont écrites en titres h2 (magistères, mentions à parcours unique : mesuré le 22/10).
        # Une page qui porte son propre bloc h5 de caractéristiques est une formation même avec des sous-pages (L1
        # Sciences des organisations et ses cursus, mesuré le 22/10).
        sorte = "mention" if enfants and not p.caracteristiques else "fiche"
        cle_type = f"{fiches[url]['rubrique']}:{sorte}"
        effectifs[cle_type] += 1
        f: dict = {
            "url": url, "rubrique": fiches[url]["rubrique"], "sorte": sorte, "intitule": p.titre,
            "consulte_le": pg["consulte_le"], "sha256": pg["sha256"], "parent": None,
            "langue_page": "en" if "/en/" in pg["url_finale"] else "fr", "url_servie": pg["url_finale"],
            "onglets": {k: v for k, v in ong.items() if not k.startswith("_")},
            "champs": {},
        }
        parent = url.rsplit("/", 1)[0]
        if parent in fiches:
            f["parent"] = parent
        ch = f["champs"]
        for lib, cle in (("Régime(s) d'études", "regime"), ("Crédits ECTS", "ects"),
                         ("Capacité d'accueil", "capacite"), ("Année universitaire", "annee_universitaire"),
                         ("Langue(s)", "langue"), ("Stage", "stage"), ("Type de diplôme", "type_diplome"),
                         ("Niveau de sortie", "niveau_sortie"), ("Durée des études", "duree")):
            if lib in carac:
                v = carac[lib]
                if cle == "capacite":
                    v = {"texte": " ".join(v), "nombre": entier(" ".join(v))}
                ch[cle] = champ(v, pg)
        obj = p.section(r"objectif|objective")
        if obj:
            ch["objectifs"] = champ(propre(obj.plein_texte() + " " + " ".join(obj.puces))[:4000], pg)
        if enfants:
            ch["parcours_enfants"] = champ([{"url": u, "intitule": lues[u].titre} for u in enfants], pg)

        textes_formation = p.texte_complet()
        html_tout = getattr(p, "html", "")
        sources_lues = [url]

        def page_onglet(nom):
            u = ong.get(nom)
            return (u, lues.get(u), pages.get(u)) if u else (None, None, None)

        u, po, pgo = page_onglet("programme")
        if po:
            sources_lues.append(u)
            html_tout += getattr(po, "html", "")
            ues = [t for h, t in po.liens if "/formations/detail-de-lue/" in h and t]
            if ues:
                ch["programme_ue"] = champ({"nombre": len(ues), "intitules": ues,
                                            "detail_collecte": False,
                                            "raison": "robots.txt interdit /formations/detail-de-lue/*"}, pgo)
            mp = po.section(r"modalit.s p.dagogiques|organisation|teaching methods")
            if mp:
                txt = propre(mp.plein_texte() + " " + " ".join(mp.puces))
                ch["modalites_pedagogiques"] = champ(txt[:3000], pgo)
                h = re.search(r"(\d[\d\s ]{1,6})\s*heures", txt)
                if h:
                    ch["volume_horaire"] = champ({"heures": entier(h.group(1)), "texte": propre(h.group(0))}, pgo)
            textes_formation += " " + po.texte_complet()

        u, pa, pga = page_onglet("admissions")
        if pa:
            sources_lues.append(u)
            html_tout += getattr(pa, "html", "")
            s = pa.section(r"qui peut postuler|pr.requis|conditions d.acc|public|profil|who can apply|requirement|prerequisite")
            if s:
                ch["admission_prerequis"] = champ(propre(s.plein_texte() + " " + " ".join(s.puces))[:3000], pga)
            s = pa.section(r"comment.*postuler|proc.dure|modalit.s d.admission|s.lection|how to apply|application process")
            if s:
                ch["admission_procedure"] = champ(propre(s.plein_texte() + " " + " ".join(s.puces))[:3000], pga)
            dates = re.findall(rf"\b\d{{1,2}}\s+{MOIS}\w*\.?", pa.texte_complet(), re.I)
            if dates:
                ch["calendrier_dates"] = champ(sorted(set(propre(d) for d in dates)), pga)
            t = pa.texte_complet() + " " + " ".join(h for h, _ in pa.liens)
            plateformes = [n for n, rx in (("MyCandidature", r"mycandidature"), ("Parcoursup", r"parcoursup"),
                                           ("MonMaster", r"monmaster"), ("Campus France", r"campusfrance|campus france"),
                                           ("eCandidat", r"ecandidat")) if re.search(rx, t, re.I)]
            if plateformes:
                ch["plateforme_candidature"] = champ(plateformes, pga)
            s = pa.section(r"frais|droits|tarif|co.t|fees|tuition")
            if s:
                montants = re.findall(r"\d[\d\s ]*(?:,\d+)?\s*€", s.plein_texte() + " " + " ".join(s.puces))
                ch["frais"] = champ({"montants_sur_la_fiche": [propre(m) for m in montants],
                                     "renvoi": [h for h, _ in s.liens if "droits-et-tarifs" in h or "scolarite" in h]},
                                    pga)
            textes_formation += " " + pa.texte_complet()

        u, pc, pgc = page_onglet("carrieres")
        if pc:
            sources_lues.append(u)
            html_tout += getattr(pc, "html", "")
            s = pc.section(r"m.tiers|d.bouch|careers|jobs|job opportunities")
            if s and s.puces:
                # « Data scientist Voir la fiche métier » : le texte du lien vers la fiche métier colle au nom.
                noms = [re.sub(r"\s*Voir la fiche m[ée]tier\s*$", "", x).strip() for x in s.puces]
                ch["debouches_metiers"] = champ([n for n in noms if n], pgc, SELON)
            ind = indicateurs_insertion(pc)
            if ind:
                ch["insertion_chiffres"] = champ({"indicateurs": ind, "enquete": source_enquete(pc)}, pgc, SELON)
            liens_met = [{"vers": h.rstrip("/"), "texte": t} for h, t in pc.liens
                         if "/formations/metiers/" in h]
            if liens_met:
                ch["liens_fiches_metier"] = champ(liens_met, pgc)
            textes_formation += " " + pc.texte_complet()

        u, pp, pgp = page_onglet("poursuite")
        if pp:
            sources_lues.append(u)
            lf = liens_formation(pp, connues)
            if lf:
                ch["poursuite_liens_internes"] = champ(lf, pgp)
            textes_formation += " " + pp.texte_complet()

        alt = [x for x in carac.get("Régime(s) d'études", []) if re.search(r"apprentissage|alternance", x, re.I)]
        if alt or "_programme-alternance" in ong:
            ch["alternance"] = champ({"regimes": alt, "onglet_alternance": "_programme-alternance" in ong}, pg)
        lieux = sorted(set(re.findall(r"\b(Londres|Madrid|Tunis|Francfort|Pologne|Varsovie|Abidjan|Casablanca|"
                                      r"Campus de [A-ZÉ][\w-]+|Paris 16|Porte Dauphine)\b", textes_formation)))
        if lieux:
            # Bruité : une ville citée pour la mobilité internationale y compte aussi. Le lieu fiable est celui de
            # l'intitulé ou de l'URL (champ suivant).
            ch["lieux_cites_dans_le_texte"] = champ(lieux, pg)
        campus = re.findall(r"(londres|madrid|tunis|francfort|casablanca|abidjan)", (url + " " + p.titre).lower())
        if campus:
            ch["campus_dans_intitule"] = champ(sorted(set(c.capitalize() for c in campus)), pg)
        g = g_ta_cods(html_tout)
        if g:
            ch["parcoursup_g_ta_cod"] = champ(g, pg)
        r = rncps(html_tout)
        if r:
            ch["rncp"] = champ(r, pages[ong["carrieres"]] if "carrieres" in ong else pg)
        f["pages_lues"] = sources_lues
        for k in ch:
            presence[cle_type][k] += 1
        inventaire.append(f)

    metiers = []
    for url, p in sorted(lues.items()):
        segs = chemin(url)
        if len(segs) == 3 and segs[1] == "metiers":
            pg = pages[url]
            lf = liens_formation(p, connues)
            sal = re.findall(r"[^.]{0,80}\d[\d\s ]*\s*(?:000\s*)?€[^.]{0,60}", p.texte_complet())
            metiers.append({"url": url, "intitule": p.titre, "consulte_le": pg["consulte_le"], "sha256": pg["sha256"],
                            "formations_liees": lf,
                            "salaires_cites": {"valeur": [propre(s) for s in sal][:5], "portee": SELON} if sal else None})

    # Identifiants Parcoursup sur les pages de liste et de mention (hors fiches) : rattachés à la page et au texte du
    # lien qui les porte.
    psup_pages = []
    for url, p in lues.items():
        for href, texte in p.liens:
            m = re.search(r"g_ta_cod=(\d+)", href)
            if m:
                psup_pages.append({"g_ta_cod": m.group(1), "page": url, "texte_du_lien": texte})

    taux = {t: {k: {"n": v, "sur": effectifs[t], "taux": round(v / effectifs[t], 3)}
                for k, v in sorted(presence[t].items(), key=lambda kv: -kv[1])} for t in sorted(effectifs)}
    sortie = {
        "site": BASE,
        "ordre": "2026-10-22-1435-claudette-orientai-cartographie-dauphine",
        "effectifs_par_type": dict(effectifs),
        "taux_de_presence": taux,
        "fiches": inventaire,
        "metiers": metiers,
        "parcoursup_liens": psup_pages,
        "pages_hors_fiche": sorted(autres),
        "alias_redirigees": alias,
    }
    (DOSSIER / "inventaire_pages.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"effectifs": dict(effectifs), "metiers": len(metiers), "hors_fiche": len(autres),
                      "alias": len(alias), "fiches_en_anglais": sum(1 for f in inventaire if f["langue_page"] == "en")},
                     ensure_ascii=False))
    for t in taux:
        print(t, {k: v["taux"] for k, v in taux[t].items()})


if __name__ == "__main__":
    main()
