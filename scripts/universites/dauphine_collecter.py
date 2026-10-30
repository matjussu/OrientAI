"""Étape 1 : collecter les pages de formation de dauphine.psl.eu dans le cache local.

Ordre 2026-10-22-1435. Usage :
    python scripts/universites/dauphine_collecter.py [--hors-ligne | --a-blanc]

--a-blanc : aucune requête ; liste les URL que la collecte demanderait (absentes du cache), chacune repassée à
l'analyseur robots.txt, dans docs/universites/dauphine/a_blanc.json. Exigé avant toute relance depuis l'incident du
22/10 (Jarvis).

Périmètre, tiré du sitemap (exhaustif : 22 sous-sitemaps, 5 211 URL le 22/10) : toutes les URL sous /formations/ sauf
/formations/doctorat/ (349 pages de thèses et d'écoles doctorales, hors du sujet de l'orientation post-bac et master).
On y ajoute les pages /formations/ trouvées en lien dans les pages collectées et absentes du sitemap, pour mesurer ce que
le sitemap oublie. Toute URL interdite par robots.txt est comptée, jamais demandée.

Sortie : docs/universites/dauphine/collecte.json (liste des URL, origine sitemap/lien, statut, date, empreinte).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit

sys.path.insert(0, str(Path(__file__).parent))
from collecte import BudgetDepasse, Collecteur, RobotsInterdit  # noqa: E402

BASE = "https://dauphine.psl.eu"
SITEMAP = f"{BASE}/sitemap/sitemap-dauphine.xml"
EXCLUS = ("/formations/doctorat",)
SORTIE = Path("docs/universites/dauphine/collecte.json")


def dans_perimetre(url: str) -> bool:
    chemin = urlsplit(url).path
    return chemin.startswith("/formations/") and not chemin.startswith(EXCLUS)


def normaliser(url: str) -> str:
    """Schéma forcé en https : des pages du site portent des liens absolus en http:// vers les mêmes pages. Sans ce
    forçage, la reprise du 22/10 a redemandé 589 pages déjà en cache sous leur adresse http (12:57 à 13:08 UTC)."""
    s = urlsplit(url)
    return urlunsplit(("https", s.netloc.lower(), s.path.rstrip("/"), "", ""))


def urls_sitemap(c: Collecteur) -> list[str]:
    index = c.lire(SITEMAP).texte()
    urls: list[str] = []
    for sous in re.findall(r"<loc>([^<]+)</loc>", index):
        urls += re.findall(r"<loc>([^<]+)</loc>", c.lire(sous).texte())
    return urls


def liens(html: str, page_url: str) -> set[str]:
    out = set()
    for href in re.findall(r'href="([^"#]+)', html):
        u = normaliser(urljoin(page_url, href.replace("&amp;", "&")))
        if urlsplit(u).netloc == urlsplit(BASE).netloc:
            out.add(u)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hors-ligne", action="store_true")
    ap.add_argument("--a-blanc", action="store_true")
    args = ap.parse_args()
    t0 = time.monotonic()
    c = Collecteur("dauphine", BASE, hors_ligne=args.hors_ligne or args.a_blanc)
    a_demander: list[str] = []
    tout = urls_sitemap(c)
    a_lire = {normaliser(u): "sitemap" for u in tout if dans_perimetre(u)}
    # Budget de la passe (garde de Jarvis, 22/10) : 1,2 fois les URL du sitemap dans le périmètre, en plus des requêtes
    # déjà faites pour lire le sitemap. Les liens interdits ne coûtent rien : ils ne sont jamais demandés.
    c.budget = c.requetes + math.ceil(1.2 * len(a_lire))
    exclus_doctorat = sum(1 for u in tout if urlsplit(u).path.startswith(EXCLUS))
    vus: dict[str, dict] = {}
    interdits: dict[str, str] = {}
    file = list(a_lire)
    while file:
        url = file.pop(0)
        if url in vus or url in interdits:
            continue
        try:
            p = c.lire(url)
        except BudgetDepasse as err:
            print(f"ARRÊT : {err}", file=sys.stderr)
            break
        except RobotsInterdit:
            interdits[url] = a_lire[url]
            continue
        except FileNotFoundError:
            if args.a_blanc:
                a_demander.append(url)
                continue
            raise
        vus[url] = {
            "url": url,
            "origine": a_lire[url],
            "statut": p.statut,
            "url_finale": p.url_finale,
            "consulte_le": p.consulte_le,
            "sha256": p.sha256,
        }
        if p.statut == 200:
            for lien in liens(p.texte(), url):
                if dans_perimetre(lien) and lien not in a_lire:
                    a_lire[lien] = "lien"
                    file.append(lien)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    if args.a_blanc:
        refusees = [u for u in a_demander if not c.autorise(u)]
        rapport = {"a_demander": len(a_demander), "dont_interdites": len(refusees),
                   "evitees_par_robots": len(interdits), "urls": a_demander}
        (SORTIE.parent / "a_blanc.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({k: v for k, v in rapport.items() if k != "urls"}, ensure_ascii=False))
        sys.exit(1 if refusees else 0)
    resume = {
        "site": BASE,
        "sitemap_urls": len(tout),
        "sitemap_formations_hors_doctorat": sum(1 for v in a_lire.values() if v == "sitemap"),
        "exclus_doctorat": exclus_doctorat,
        "trouvees_par_lien_hors_sitemap": sum(1 for v in a_lire.values() if v == "lien"),
        "interdites_par_robots": len(interdits),
        "lues": len(vus),
        "requetes_cette_execution": c.requetes,
        "budget": c.budget,
        "duree_s": round(time.monotonic() - t0, 1),
    }
    SORTIE.write_text(json.dumps({"resume": resume, "interdites": sorted(interdits), "pages": list(vus.values())},
                                 ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(resume, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
