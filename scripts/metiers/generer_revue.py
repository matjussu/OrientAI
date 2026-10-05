"""Page de revue des métiers pour Matteo (contrat Métiers v0.2, section 8 ; ordre 2026-10-05-1505).

    .venv/bin/python -m scripts.metiers.generer_revue --base <base métiers> --sortie <dossier>

Lecture seule : la base est ouverte en `mode=ro`. La page est refusée si la base n'a pas été construite avec les
fichiers de référence métiers présents dans ce dépôt (sha de chaque fichier contre `meta.entrees.references_metiers`) :
elle montrerait autre chose que ce qui sera relu. Aucun chiffre écrit à la main : tout vient de la base, des fichiers de
référence relus, et des pages archivées. Sortie : `revue-metiers.html` (page autonome, hors git), publiée en artifact
privé par Jarvis.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
REFERENCES = RACINE / "data/reference/metiers"
URL_FOR = "https://www.onisep.fr/http/redirection/formation/slug/{}"
URL_RNCP = "https://www.francecompetences.fr/recherche/rncp/{}/"
e = html.escape


def lire_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def verifier_references(con: sqlite3.Connection) -> str:
    entrees = json.loads(dict(con.execute("SELECT cle, valeur FROM meta").fetchall())["entrees"])
    attendus = entrees.get("references_metiers") or {}
    if not attendus:
        raise SystemExit("base sans couche métiers (meta.entrees.references_metiers absent)")
    for nom, sha in attendus.items():
        p = REFERENCES / nom if (REFERENCES / nom).exists() else REFERENCES / "sources" / nom
        if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            raise SystemExit(f"{nom} a changé depuis la construction de cette base : reconstruire avant la revue")
    return hashlib.sha256(json.dumps(attendus, sort_keys=True).encode()).hexdigest()[:12]


def donnees(con: sqlite3.Connection) -> dict:
    q = lambda sql, *a: con.execute(sql, a).fetchall()  # noqa: E731
    ident = defaultdict(lambda: defaultdict(list))
    for n, s, v in q("SELECT noeud_id, systeme, valeur FROM identifiant WHERE systeme IN ('onisep_for', 'rncp', "
                     "'rome_v3', 'mention_officielle_norme')"):
        ident[n][s].append(v)
    faits = defaultdict(dict)
    for p, ind, val in q("SELECT portee, indicateur, valeur_texte FROM fait WHERE indicateur IN "
                         "('niveau_acces_metier', 'competences_metier')"):
        faits[p][ind] = val
    rncp_vise = {(d, v) for d, v in q("SELECT de, vers FROM lien WHERE nature = 'rncp_vise'")}
    relecture = {x["mention_noeud"]: x for x in lire_csv(REFERENCES / "relecture_mentions.csv")}
    alias = {x["mention_noeud"]: x for x in lire_csv(REFERENCES / "alias_mention_metier.csv")}
    mentions = []
    for noeud, x in relecture.items():
        lib, niveau = x["libelle"], x["niveau"]
        nb = q("SELECT count(DISTINCT de) FROM lien WHERE vers = ? AND nature = 'releve_de' AND statut IN "
               "('exact_code', 'valide')", noeud)[0][0]
        metiers = []
        for met, libm, attr, preuve, statut in q(
                "SELECT l.vers, n.libelle, n.attributs_json, l.preuve, l.statut FROM lien l JOIN noeud n ON "
                "n.noeud_id = l.vers WHERE l.de = ? AND l.nature = 'accessible_avec' ORDER BY n.libelle", noeud):
            a = json.loads(attr or "{}")
            metiers.append({"noeud": met, "libelle": libm, "url": a.get("url_onisep"), "statut": statut,
                            "niveau": faits[met].get("niveau_acces_metier"), "rome": ident[met]["rome_v3"],
                            "competences": (faits[met].get("competences_metier") or "").split(" ; ")[:3],
                            "rncp_aussi": (noeud, met) in rncp_vise})
        mentions.append({"noeud": noeud, "libelle": lib, "niveau": niveau, "fiches": nb,
                         "for": ident[noeud]["onisep_for"], "rncp": ident[noeud]["rncp"], "metiers": metiers,
                         "alias": alias.get(noeud), "statut": x["statut"], "relu_par": x["relu_par"]})
    mentions.sort(key=lambda m: (m["niveau"] != "licence", -m["fiches"], m["libelle"]))
    releves = json.loads((REFERENCES / "sources/releves.json").read_text(encoding="utf-8"))
    etapes = [{**x, "url": (releves.get(x["page"]) or {}).get("url")} for x in lire_csv(REFERENCES / "etapes_relevees.csv")]
    libelles = dict(q("SELECT noeud_id, libelle FROM noeud WHERE noeud_id IN (SELECT de FROM lien WHERE nature = "
                      "'poursuite_possible' UNION SELECT vers FROM lien WHERE nature IN ('poursuite_possible', "
                      "'accessible_avec'))"))
    return {"mentions": mentions, "etapes": etapes, "libelles": libelles}


CSS = """
:root{--fond:#f6f5f2;--carte:#fff;--texte:#1d1d1b;--doux:#5f5e5a;--trait:#e2e0da;--accent:#2f5d8a;--accent-doux:#e8eff6;
--alerte:#8a4b10;--alerte-doux:#fbf0e3;--ok:#2d6a3e;--ok-doux:#e6f2e9}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--fond:#161615;--carte:#20201e;--texte:#ecebe7;
--doux:#a8a6a0;--trait:#34332f;--accent:#8fb6dc;--accent-doux:#1f2a35;--alerte:#e8b27a;--alerte-doux:#33271a;
--ok:#8fcf9f;--ok-doux:#1d2c21}}
:root[data-theme="dark"]{--fond:#161615;--carte:#20201e;--texte:#ecebe7;--doux:#a8a6a0;--trait:#34332f;--accent:#8fb6dc;
--accent-doux:#1f2a35;--alerte:#e8b27a;--alerte-doux:#33271a;--ok:#8fcf9f;--ok-doux:#1d2c21}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--fond);color:var(--texte);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:760px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:1.6rem;line-height:1.25;margin:0 0 8px}h2{font-size:1.2rem;margin:40px 0 12px}
h3{font-size:1.05rem;margin:0;overflow-wrap:anywhere}p{margin:8px 0}a{color:var(--accent);overflow-wrap:anywhere}
.doux{color:var(--doux);font-size:.92rem}.carte{background:var(--carte);border:1px solid var(--trait);border-radius:10px;
padding:16px;margin:12px 0}.tete{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline;justify-content:space-between}
.pastille{display:inline-block;font-size:.8rem;padding:2px 8px;border-radius:99px;background:var(--accent-doux);color:var(--accent);white-space:nowrap}
.pastille.alerte{background:var(--alerte-doux);color:var(--alerte)}.pastille.ok{background:var(--ok-doux);color:var(--ok)}
ul.metiers{list-style:none;padding:0;margin:12px 0 0}ul.metiers li{border-top:1px solid var(--trait);padding:10px 0}
.nom{font-weight:600}.question{margin-top:12px;padding:10px 12px;border-radius:8px;background:var(--accent-doux)}
blockquote{margin:8px 0;padding:8px 12px;border-left:3px solid var(--accent);background:var(--fond);overflow-wrap:anywhere}
code{font-size:.85em;overflow-wrap:anywhere}nav a{display:inline-block;margin:4px 8px 4px 0}
"""


def page(d: dict, empreinte: str, base_sha: str) -> str:
    m, nb_metiers = d["mentions"], len({x["noeud"] for y in d["mentions"] for x in y["metiers"]})
    a_relire = [y["libelle"] for y in m if y["statut"] != "valide"] + [x["ligne_id"] for x in d["etapes"]
                                                                       if x["statut"] != "valide"]
    etat_relecture = ("Tout est relu par Matteo." if not a_relire
                      else "Reste à relire : " + ", ".join(e(x) for x in a_relire) + ".")
    parts = [f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Revue des métiers</title>
<style>{CSS}</style></head><body><main>
<h1>Revue des métiers du fil des maths</h1>
<p>Ce que l'Onisep cite comme métiers accessibles avec chaque diplôme du fil, et les étapes vers le professorat et le
doctorat. {etat_relecture} Seul ce qui est validé est montré aux élèves.</p>
<p class="doux">{len(m)} mentions, {nb_metiers} métiers distincts, {len(d['etapes'])} extraits d'étapes. Base
<code>{e(base_sha)}</code>, références <code>{e(empreinte)}</code>. Source des métiers : Onisep, Idéo-Fiches métiers
(15/09/2026), licence ODbL. Le sens est « l'Onisep cite ce diplôme comme formation minimale pour exercer le métier »,
jamais « ce que font les diplômés ».</p>
<div class="carte"><p><strong>Comment répondre.</strong> Pour chaque mention : « ok » (tous ses métiers peuvent être
montrés), « non » (aucun), ou la liste des métiers à retirer. Même chose pour les deux alias et pour chaque extrait
d'étape (numéro de ligne, ex. L1, F3). Ta réponse est recopiée dans les fichiers de relecture avec ton message ; un agent
ne valide jamais une ligne.</p></div>
<nav><a href="#licences">Licences</a><a href="#masters">Masters</a><a href="#etapes">Étapes</a></nav>"""]
    for niveau, titre in (("licence", "Licences"), ("master", "Masters")):
        parts.append(f'<h2 id="{niveau}s">{titre}</h2>')
        for x in (y for y in m if y["niveau"] == niveau):
            statut = (f'<span class="pastille ok">validée ({e(x["relu_par"])})</span>' if x["statut"] == "valide"
                      else '<span class="pastille alerte">à relire</span>')
            ids = []
            if x["for"]:
                ids.append(f'formation Onisep <a href="{URL_FOR.format(x["for"][0])}">{e(x["for"][0])}</a>')
            if x["rncp"]:
                ids.append(f'fiche <a href="{URL_RNCP.format(x["rncp"][0])}">RNCP{e(x["rncp"][0])}</a>')
            jointure = ""
            if x["alias"]:
                a = x["alias"]
                etat = "validé par " + a["relu_par"] if a["statut"] == "valide" else "à relire"
                jointure = (f'<p class="doux">Rapproché par un alias ({e(etat)}) : « {e(a["libelle_onisep"])} » '
                            f'({e(a["FOR"])}). {e(a["note"])}</p>')
            corps = ""
            if x["metiers"]:
                corps = '<ul class="metiers">' + "".join(
                    f'<li><span class="nom">{e(t["libelle"])}</span>'
                    + (f' <span class="pastille">{e(t["niveau"])}</span>' if t["niveau"] else "")
                    + (f' <span class="pastille ok">le RNCP cite aussi ce code ROME</span>' if t["rncp_aussi"] else "")
                    + (' <span class="pastille alerte">retiré par Matteo</span>' if t["statut"] == "rejete" else "")
                    + f'<br><span class="doux">ROME {e(", ".join(t["rome"]) or "aucun")}'
                    + (f' ; compétences ROME, non montrées à l\'élève (R2) : {e(" ; ".join(t["competences"]))}'
                       if t["competences"] and t["competences"][0] else "")
                    + "</span>" + (f'<br><a href="{e(t["url"])}">fiche Onisep</a>' if t["url"] else "") + "</li>"
                    for t in x["metiers"]) + "</ul>"
                question = "Ces métiers peuvent-ils être montrés pour cette mention ?"
            elif x["for"]:
                corps = "<p>L'Onisep ne cite cette formation pour aucun métier : rien de direct, seulement par les suites.</p>"
                question = "Rien à valider (décision 11541 : seulement par les suites)."
            else:
                corps = "<p>Aucune formation Onisep de ce libellé : pas de métier pour cette mention.</p>"
                question = "Rien à valider."
            parts.append(f"""<section class="carte"><div class="tete"><h3>{niveau.capitalize()} {e(x['libelle'])}</h3>
{statut}</div><p class="doux">{x['fiches']} formation{'s' if x['fiches'] > 1 else ''} de la base ;
{' ; '.join(ids) or 'aucun identifiant Onisep'}</p>{jointure}{corps}<p class="question">{question}</p></section>""")
    parts.append('<h2 id="etapes">Étapes vers le professorat et le doctorat</h2><p class="doux">Extraits copiés tels '
                 "quels des pages officielles (texte de la page archivée), avec le lien vers la page.</p>")
    for x in d["etapes"]:
        de = d["libelles"].get(x["de"], {"*licences_fil": "les licences du fil", "*masters_fil": "les masters du fil"}
                               .get(x["de"], x["de"]))
        vers = d["libelles"].get(x["vers"], x["vers"]) if x["objet"] == "lien" else x["vers"]
        quoi = f"{e(de)} vers {e(vers)}" if x["objet"] == "lien" else f"{e(de)} : {e(vers)}"
        periode = f" (période {e(x['periode_debut'])} à {e(x['periode_fin'])})" if x["periode_fin"] else ""
        statut = (f'<span class="pastille ok">validée ({e(x["relu_par"])})</span>' if x["statut"] == "valide"
                  else '<span class="pastille alerte">à relire</span>')
        lien = (f'<a href="{e(x["url"])}">page source</a>' if x["url"]
                else f'brut Onisep : <code>{e(x["page"])}</code>')
        parts.append(f"""<section class="carte"><div class="tete"><h3>{e(x['ligne_id'])}. {quoi}{periode}</h3>{statut}</div>
<blockquote>{e(x['extrait'])}</blockquote><p class="doux">{lien}</p></section>""")
    parts.append("</main></body></html>")
    return "\n".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--sortie", type=Path, required=True)
    args = ap.parse_args()
    base_sha = hashlib.sha256(args.base.read_bytes()).hexdigest()[:12]
    with sqlite3.connect(f"file:{args.base}?mode=ro", uri=True) as con:
        empreinte = verifier_references(con)
        d = donnees(con)
    args.sortie.mkdir(parents=True, exist_ok=True)
    cible = args.sortie / "revue-metiers.html"
    cible.write_text(page(d, empreinte, base_sha), encoding="utf-8")
    if hashlib.sha256(args.base.read_bytes()).hexdigest()[:12] != base_sha:
        raise SystemExit("la base a changé pendant la génération")
    print(f"écrit {cible} : {len(d['mentions'])} mentions, {len(d['etapes'])} étapes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
