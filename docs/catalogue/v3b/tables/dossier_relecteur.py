"""V3b couche 1 : dossier FERMÉ pour le relecteur indépendant des tables (ordre 2026-11-16-1340, étape 2 ; méthode
validée par Jarvis le 18/11).

Écrit hors dépôt, dans `~/projets/_orientai-ref/v3b-relecture-tables-2026-11-18/` : un fichier par ligne de
l'échantillon, avec les SOURCES seules (action Onisep, fiche RNCP, fiches Parcoursup candidates, lignes InserSup
candidates, page du PDF des places), jamais le verdict de Claudette 2 ; un INDEX.md (consigne, format de réponse).
Les verdicts de Claudette 2 pour les mêmes lignes vont dans un dossier à part (`...-verdicts-claudette2/`), que le
relecteur ne reçoit pas.

Échantillon, graine 20261119 (écrite avant le tirage) :
- rattachements : 10 lignes D1, 10 D2, 6 lignes de couples (lieu, niveau) à plusieurs diplômes, 4 N1 ou N2, tirées
  parmi les 198, plus deux lignes témoins choisies, non signalées (Excelia Orléans et Tours, « communication
  multimédia », dont le rattachement par le lieu et le niveau seuls est faux : RELECTURE-doublons-couche1.md) ; l'ordre
  des fichiers est mélangé avec la même graine ;
- places : 15 lignes de places liées à un diplôme ;
- tiers : les 9 lignes « partenaire » (SIREN du lieu partenaire habilité de la fiche RNCP).
"""
from __future__ import annotations

import csv
import json
import random
import re
import sqlite3
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(ICI.parent / "mesures"))
from communs import BRUTS, lire_csv  # noqa: E402

GRAINE = 20261119
SORTIE = Path.home() / "projets/_orientai-ref/v3b-relecture-tables-2026-11-18"
VERDICTS = Path.home() / "projets/_orientai-ref/v3b-relecture-tables-2026-11-18-verdicts-claudette2"
BASE = Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"
PDF = BRUTS.parent / "textes/annexes/places_concours_2026.pdf"
TEMOINS = ["AF.142613|0451493D", "AF.116808|0371790V"]


def ecrire(chemin: Path, lignes: list[str]) -> None:
    chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8")


def main() -> None:
    import sys
    # `--refaire R-03` : réécrit seulement ces fichiers R (même tirage, même numérotation), jamais REPONSES.md, les
    # fichiers P et T ni les verdicts. Défaut du 18/11 : les fiches candidates étaient coupées à 12 et la fiche retenue
    # de R-03 (psup:30793) était cachée ; plus aucune coupe.
    refaire = set(sys.argv[sys.argv.index("--refaire") + 1].split(",")) if "--refaire" in sys.argv else None
    if refaire is None and SORTIE.exists() and any(SORTIE.iterdir()):
        raise SystemExit(f"{SORTIE} existe déjà et n'est pas vide : rien n'est écrasé")
    SORTIE.mkdir(parents=True, exist_ok=True)
    VERDICTS.mkdir(parents=True, exist_ok=True)
    rng = random.Random(GRAINE)
    prop = {f"{l['AF']}|{l['uai']}": l for l in
            json.loads((ICI / "proposition_rattachements.json").read_text(encoding="utf-8"))["lignes"]}
    with open(DEPOT / "data/reference/v3b_rattachements.csv", encoding="utf-8") as f:
        rat = {r["cle"]: r for r in csv.DictReader(f, delimiter=";")}
    actions = {(r["Action de Formation (AF) identifiant Onisep"], r["ENS code UAI"].strip()): r for r in lire_csv("actions")}
    # Autres sources écrites (Jarvis, 18/11 : chaque preuve qui fonde une décision est dans le dossier) : catalogue
    # Parcoursup 2026 (UAI, coordonnées), lignes du document des places de l'école du lieu, autres lieux d'une action.
    import math
    with open(DEPOT / "data/raw/cartographie_parcoursup_2026.csv", encoding="utf-8-sig", newline="") as fh:
        catalogue = {r["gta"]: r for r in csv.DictReader(fh, delimiter=";")}
    with open(DEPOT / "data/reference/v3b_places_2026.csv", encoding="utf-8") as fh:
        lignes_places = {}
        for r in csv.DictReader(fh, delimiter=";"):
            lignes_places.setdefault(r["n"], r)
    sys.path.insert(0, str(ICI))
    from proposer_places import ECOLES

    def distance(la, lo, gps):
        try:
            b_la, b_lo = (float(x) for x in gps.split(","))
        except (ValueError, AttributeError):
            return None
        p1, p2 = math.radians(la), math.radians(b_la)
        h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b_lo - lo) / 2) ** 2
        return round(2 * 6371000 * math.asin(math.sqrt(h)))
    std = {r["Numero_Fiche"]: r for r in lire_csv("rncp_standard")}
    cert, part = defaultdict(list), defaultdict(list)
    for r in lire_csv("rncp_certificateurs"):
        cert[r["Numero_Fiche"]].append(f"{r['Nom_Certificateur']} (SIRET {r['Siret_Certificateur']})")
    for r in lire_csv("rncp_partenaires"):
        part[r["Numero_Fiche"]].append(f"{r['Nom_Partenaire']} (SIRET {r['Siret_Partenaire']}, "
                                       f"{r['Habilitation_Partenaire']})")
    siret_uai = {s["code UAI"].strip(): s["n° SIRET"].strip() for s in lire_csv("structures") if s["code UAI"].strip()}
    con = sqlite3.connect(f"file:{BASE}?immutable=1", uri=True)
    en_base = {r[0] for r in con.execute("SELECT id FROM formation")}

    # ── Tirage des rattachements ──
    cles = sorted(prop)
    par_classe = defaultdict(list)
    for k in cles:
        par_classe[prop[k]["classe"]].append(k)
    groupes = defaultdict(list)
    for k in cles:
        groupes[(prop[k]["uai"], prop[k]["sortie"])].append(k)
    multi = sorted(k for g in groupes.values() if len(g) > 1 for k in g)
    pris: list[str] = []

    def tirer(pool: list[str], n: int) -> None:
        reste = [k for k in pool if k not in pris and k not in TEMOINS]
        pris.extend(rng.sample(reste, min(n, len(reste))))
    tirer(par_classe["D1"], 10)
    tirer(par_classe["D2"], 10)
    tirer(multi, 6)
    tirer(par_classe["N1"] + par_classe["N2"], 4)
    echantillon = pris + TEMOINS
    rng.shuffle(echantillon)

    index = ["# Relecture indépendante des tables de la V3b couche 1 (18/11/2026)", "",
             "Tu relis, à partir des seules sources de chaque fichier, trois sortes de décisions. Tu n'as pas accès au "
             "dépôt OrientIA ni aux tables déjà écrites : ne les cherche pas. Chaque fichier donne les sources et pose "
             "une question. Réponds dans `REPONSES.md`, un bloc par fichier : identifiant, réponse, sources citées (quel "
             "champ de quelle source te fait conclure), et « non départagé » si les sources ne permettent pas de "
             "conclure. Ne devine pas : une réponse sans preuve écrite dans les sources est « non départagé ».", "",
             "## 1. Rattachements (fichiers `R-*.md`)", "",
             "Une action Onisep (un diplôme d'école dans un lieu) doit-elle être reliée à une ou plusieurs fiches "
             "Parcoursup (vœux) de la base ? Règles : une fiche ne reçoit jamais deux diplômes ; une fiche qui ne nomme "
             "pas le programme n'est reliée que si aucun autre diplôme du même lieu et du même niveau ne peut la "
             "réclamer ; sinon « non départagé ». Dis aussi quelle ligne InserSup (insertion des diplômés) porte ce "
             "diplôme, ou aucune, et si elle porte sur ce lieu ou sur l'école certificatrice en général.", "",
             "## 2. Places 2026 (fichiers `P-*.md` et images `P-*.png`)", "",
             "Une ligne du document du ministère des places 2026 (image de la page jointe). Recopie, depuis l'image, "
             "chaque porte d'entrée et son nombre de places (colonne, libellé, nombre), puis dis à quel diplôme de la "
             "liste fournie elle correspond, ou aucun.", "",
             "## 3. Diplôme délivré par un tiers (fichiers `T-*.md`)", "",
             "Le lieu d'enseignement n'est pas le certificateur de la fiche RNCP. Dis si le certificateur est la même "
             "école (autre structure juridique, réseau, campus) ou une autre école, et laquelle. Si les sources ne "
             "le disent pas : « non établi ».", "", "## Fichiers", ""]
    verdicts = ["# Verdicts de Claudette 2 sur l'échantillon (à ne PAS donner au relecteur)", "",
                f"Graine {GRAINE}. Témoins glissés : {', '.join(TEMOINS)} (rattachement par lieu et niveau seuls faux).", ""]

    for i, k in enumerate(echantillon, 1):
        l, a = prop[k], actions[(prop[k]["AF"], prop[k]["uai"])]
        lieu = a["Lieu d'enseignement (ENS) libellé"]
        s = std.get(l["rncp"], {})
        lignes = [f"# R-{i:02d}", "", "## Action Onisep (Idéo-Actions, version du 20/10/2026)", "",
                  f"- identifiant : {l['AF']}", f"- formation : {a['Formation (FOR) libellé']}",
                  f"- lieu : {lieu}",
                  f"- UAI du lieu : {a['ENS code UAI']} ; SIRET du lieu (Onisep structures) : "
                  f"{siret_uai.get(a['ENS code UAI'].strip(), 'inconnu')}",
                  f"- commune : {a['ENS commune']} ; statut : {a['ENS statut']}",
                  f"- niveau de sortie : {a['FOR niveau de sortie']} ; durée : {a['AF durée cycle standard']}",
                  f"- coût : {' '.join((a['AF coût scolarité'] or '').split())}",
                  f"- page Onisep : {a['FOR URL et ID Onisep']}", "",
                  "## Fiche RNCP (export du 17/11/2026)", "",
                  f"- {l['rncp']} : {s.get('Intitule')} ; type : {s.get('Abrege_Intitule')} ; fin : "
                  f"{s.get('Date_Fin_Enregistrement')}",
                  f"- certificateurs : {'; '.join(cert.get(l['rncp'], [])) or 'aucun'}",
                  f"- partenaires : {'; '.join(part.get(l['rncp'], [])) or 'aucun'}", "",
                  "## Autres diplômes du même lieu et du même niveau dans le lot", ""]
        autres = [x for x in groupes[(l["uai"], l["sortie"])] if x != k]
        lignes += [f"- {prop[x]['intitule_onisep']} ({prop[x]['rncp']})" for x in autres] or ["- aucun"]
        lignes += ["", "## Fiches Parcoursup candidates (même UAI et même niveau, ou même commune et nom d'école "
                       "proche ; base servie, catalogue Parcoursup 2026, open data 2025)", ""]
        for c in l["candidates"]:
            cat, od = c.get("catalogue_2026") or {}, c.get("open_data_2025") or {}
            lignes += [f"### {c['id']} ({'dans la base' if c['id'] in en_base else 'absente de la base'})",
                       f"- intitulé (base) : {c['intitule_base']} ; établissement : {c['etablissement_base']} ; UAI "
                       f"{c['uai']} ; commune {c['commune']}",
                       f"- catalogue 2026 : établissement « {cat.get('etab_nom')} » ; formation « {cat.get('nm')} »",
                       f"- open data 2025 : « {od.get('lib_comp_voe_ins')} » ; détail « {od.get('detail_forma')} » ; "
                       f"capacité {od.get('capa_fin')}", f"- fiche officielle : {c['fiche_officielle']}", ""]
        lignes.append(f"({len(l['candidates'])} fiches candidates, toutes listées)")
        lignes += ["", "## Lignes InserSup candidates (export du 18/11/2026, couples établissement et diplôme)", ""]
        lignes += [f"- UAI {x['uai']} ({x['uo_lib']}), code {x['diplome']} : « {x['libelle']} » ; types "
                   f"{', '.join(x['types'])} ; promotions {', '.join(x['promos'])}" for x in l["insersup"]] or ["- aucune"]
        # ── Autres sources écrites ──
        la, lo = float(a["ENS latitude"]), float(a["ENS longitude"])
        lignes += ["", "## Autres sources écrites", "",
                   f"- page web de l'action dans l'export Onisep (champ « AF page web ») : {a['AF page web'] or 'vide'}",
                   f"- adresse et coordonnées du lieu (Onisep) : {a['ENS adresse']}, {a['ENS code postal']} {a['ENS commune']} ; "
                   f"{la}, {lo}"]
        for c in l["candidates"]:
            cat = catalogue.get(c["id"].split(":", 1)[1], {})
            dist = distance(la, lo, cat.get("etab_gps"))
            lignes.append(f"- {c['id']} au catalogue Parcoursup 2026 : UAI {cat.get('etab_uai') or '?'} ; coordonnées "
                          f"{cat.get('etab_gps') or '?'} ; distance au lieu Onisep : {dist if dist is not None else '?'} m")
        absents = [g for g, r in catalogue.items() if r["etab_uai"] == l["uai"] and f"psup:{g}" not in en_base]
        lignes += [f"- vœux du catalogue Parcoursup 2026 au même UAI, ABSENTS de la base : "
                   + ("; ".join(f"{g} « {catalogue[g]['etab_nom'][:60]} » « {catalogue[g]['nm'][:80]} »" for g in absents)
                      or "aucun")]
        autres_lieux = [(x, r["Lieu d'enseignement (ENS) libellé"]) for (af, x), r in actions.items()
                        if af == l["AF"] and x != l["uai"]]
        lignes.append("- la même action Onisep est aussi listée à : " + ("; ".join(f"{n} (UAI {x})" for x, n in autres_lieux)
                                                                       or "aucun autre lieu"))
        ecoles_lieu = [e for e in ECOLES if re.search(e[1], lieu)
                       and (e[2] is None or re.match(e[2], a["ENS commune"]))]
        lp = [r for r in lignes_places.values() if any(re.match(e[0], r["ecole_programme"]) for e in ecoles_lieu)]
        lignes.append("- lignes du document du ministère des places 2026 dont l'école est celle du lieu : "
                      + ("; ".join(f"annexe {r['annexe']}, page {r['pages']} : « {r['ecole_programme'][:90]} »" for r in lp)
                         or "aucune"))
        lignes += ["", "## Question", "", "Quelles fiches Parcoursup portent ce diplôme (aucune, une, plusieurs, ou non "
                   "départagé) ? Quelle ligne InserSup (aucune ou laquelle, et sa portée) ? Preuves écrites."]
        if refaire is None or f"R-{i:02d}" in refaire:
            texte = "\n".join(lignes)
            # Le générateur échoue si une réponse retenue n'est pas visible dans le fichier (leçon du 18/11, B527).
            manque = [f for f in rat[k]["fiches"].split() if f"### {f} " not in texte]
            if rat[k]["insersup_diplome"] and f"code {rat[k]['insersup_diplome']}" not in texte:
                manque.append(rat[k]["insersup_diplome"])
            if manque:
                raise SystemExit(f"R-{i:02d} : réponse retenue invisible dans le fichier : {manque}")
            ecrire(SORTIE / f"R-{i:02d}.md", lignes)
        index.append(f"- `R-{i:02d}.md`")
        v = rat[k]
        verdicts.append(f"- R-{i:02d} = {k} ({l['classe']}) : {v['statut']} {v['fiches'] or '-'} ; InserSup "
                        f"{v['insersup_portee']} {v['insersup_uai']} {v['insersup_diplome']} ; motif : {v['motif']}")

    if refaire is not None:
        print(json.dumps({"refaits": sorted(refaire)}, ensure_ascii=False))
        return
    # ── Places ──
    with open(DEPOT / "data/reference/v3b_places_2026.csv", encoding="utf-8") as f:
        pl = list(csv.DictReader(f, delimiter=";"))
    lies = sorted({int(r["n"]) for r in pl if r["statut"] == "lie"})
    tire = sorted(rng.sample(lies, 15))
    propp = {r["n"]: r for r in json.loads((ICI / "proposition_places.json").read_text(encoding="utf-8"))["lignes"]}
    for j, n in enumerate(tire, 1):
        r = propp[n]
        for pg in r["pages"]:
            subprocess.run(["pdftoppm", "-f", str(pg), "-l", str(pg), "-r", "110", "-png", "-singlefile", str(PDF),
                            str(SORTIE / f"P-{j:02d}-page{pg}")], check=True)
        lignes = [f"# P-{j:02d}", "", f"Document : {PDF.name} (ministère, places 2026), annexe {r['annexe']}, page(s) "
                  f"{', '.join(map(str, r['pages']))} : image(s) `P-{j:02d}-page*.png`.",
                  f"Ligne à relire : celle dont la première colonne commence par « {r['ecole_programme'][:60]} »."
                  + (f" Rubrique : {r['rubrique']}." if r["rubrique"] else ""), "",
                  "## Diplômes du lot pour cette école (code RNCP, titre, niveau de sortie)", ""]
        lignes += [f"- {c['rncp']} : {c['titre']} (bac+{', '.join(map(str, c['sorties']))})" for c in r["candidats"]]
        lignes += ["", "## Question", "", "Recopie depuis l'image chaque porte (colonne, libellé, nombre). Quel diplôme "
                   "de la liste cette ligne porte-t-elle (ou aucun, ou non départagé) ?"]
        ecrire(SORTIE / f"P-{j:02d}.md", lignes)
        index.append(f"- `P-{j:02d}.md`")
        mes = [x for x in pl if int(x["n"]) == n]
        verdicts.append(f"- P-{j:02d} = ligne {n} : {mes[0]['statut']} {mes[0]['rncp']} ; portes : "
                        + " | ".join(f"{x['porte_colonne']} {x['porte_libelle']} {x['nombre']}" for x in mes))

    # ── Tiers ──
    with open(DEPOT / "data/reference/v3b_tiers.csv", encoding="utf-8") as f:
        ti = [r for r in csv.DictReader(f, delimiter=";") if r["siren"] == "partenaire"]
    if len(ti) != 9:
        raise SystemExit(f"tiers partenaires attendus 9, lus {len(ti)}")
    for j, r in enumerate(ti, 1):
        af, uai = r["cle"].split("|")
        a = actions[(af, uai)]
        lignes = [f"# T-{j:02d}", "", f"- lieu (Onisep) : {r['lieu']} ; UAI {uai} ; SIRET du lieu (Onisep structures) "
                  f": {siret_uai.get(uai, 'inconnu')} ; commune {a['ENS commune']}",
                  f"- formation (Onisep) : {r['intitule_onisep']}",
                  f"- fiche RNCP {r['rncp']} : {std.get(r['rncp'], {}).get('Intitule')}",
                  f"- certificateurs RNCP : {'; '.join(cert.get(r['rncp'], []))}",
                  f"- partenaires RNCP : {'; '.join(part.get(r['rncp'], [])) or 'aucun'}", "",
                  "## Question", "", "Le certificateur est-il la même école que le lieu, ou une autre école (laquelle) ? "
                  "Sinon « non établi »."]
        ecrire(SORTIE / f"T-{j:02d}.md", lignes)
        index.append(f"- `T-{j:02d}.md`")
        verdicts.append(f"- T-{j:02d} = {r['cle']} : {r['verdict']} {r['delivre_par']} ; motif : {r['motif']}")

    ecrire(SORTIE / "INDEX.md", index)
    ecrire(VERDICTS / "VERDICTS-claudette2.md", verdicts)
    print(json.dumps({"rattachements": len(echantillon), "places": len(tire), "tiers": len(ti),
                      "dossier": str(SORTIE), "verdicts": str(VERDICTS)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
