"""Assemble RAPPORT.md à partir de reponses.json (passe sur la prod) et inventaire.json (base). Aucun appel.

    .venv/bin/python results/demo/2026-10-03/rapport.py
"""
from __future__ import annotations

import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
NOMS_INDIC = {"taux_emploi": "taux d'emploi (InserJeunes)", "taux_emploi_salarie_fr": "taux d'emploi salarié en France (InserSup)",
              "taux_emploi_stable": "taux d'emploi stable", "taux_poursuite_etudes": "taux de poursuite d'études",
              "salaire_median_net": "salaire net médian", "passage_mmopk_1_an_national": "passage en santé en 1 an (national)",
              "passage_mmopk_1_ou_2_ans_national": "passage en santé en 1 ou 2 ans (national)"}


def nb(x) -> str:
    return f"{x:,}".replace(",", " ") if isinstance(x, int) else str(x)


def tour_md(t: dict) -> list[str]:
    ev = t.get("evenements") or []
    par_type = {}
    for e in ev:
        par_type.setdefault(e.get("type"), []).append(e)
    fin = (par_type.get("done") or [{}])[-1]
    texte = next((e["content"] for e in par_type.get("token", [])), None)
    out = [f"**Message {t['message']}** : « {t['question']} »", ""]
    if t.get("statut") != 200 or "error" in par_type:
        err = (par_type.get("error") or [{}])[-1]
        out += [f"Échec : HTTP {t.get('statut')} {err.get('code', '')} {err.get('error', '')} {t.get('corps_erreur') or ''}", ""]
        return out
    lat_srv = fin.get("latency_ms")
    out += [f"- Latence : {t.get('latence_client_s')} s côté client, {round(lat_srv / 1000, 1) if lat_srv else '?'} s côté serveur ; "
            f"coût {t.get('cout_usd')} USD ; secours {fin.get('secours')} ; court-circuit {fin.get('court_circuit')}",
            f"- Garanties : {fin.get('garanties')} ; profil rempli : {', '.join(fin.get('profil_champs') or []) or 'rien'}"]
    v = fin.get("verification") or {}
    out.append(f"- Vérification (trame done) : {v.get('chiffres_verifies')} chiffres vérifiés, {v.get('fiches')} fiches, "
               f"{v.get('pages_procedure')} pages de procédure, ouvrir={v.get('ouvrir')}")
    etapes = v.get("etapes") or []
    out += ["", f"Appels d'outils ({len(etapes)}) : nom, phrase d'étape (les arguments mis en mots par le serveur), nombre trouvé, phrase de résultat. "
            "Les arguments et résultats bruts ne sortent pas du flux de prod.", ""]
    if etapes:
        out += ["| n | outil | étape | trouvé | résultat |", "|---|---|---|---|---|"]
        out += [f"| {e.get('n')} | `{e.get('outil')}` | {e.get('texte')} | {e.get('trouve')}{' ERREUR ' + str(e['erreur']) if e.get('erreur') else ''} | {e.get('texte_fin')} |"
                for e in etapes]
    else:
        out.append("Aucun appel d'outil.")
    blocs = (par_type.get("formations") or [{}])[-1].get("blocs") or []
    fs = [f for b in blocs for f in b.get("formations", [])]
    out += ["", f"Formations désignées ({len(fs)}) :", ""]
    for f in fs:
        doms = ", ".join(d.get("libelle", "") for d in (f.get("domaines") or {}).get("principaux", [])) if isinstance(f.get("domaines"), dict) else ""
        out.append(f"- `{f['id']}` {f.get('nom')} ; {f.get('etablissement')} ({f.get('commune')}) ; {f.get('type_libelle') or f.get('type')}"
                   f"{' ; domaines : ' + doms if doms else ''} ; {len(f.get('chiffres') or [])} chiffres affichés")
    if not fs:
        out.append("- aucune")
    sources = (par_type.get("sources") or [{}])[-1].get("sources") or []
    out += ["", f"Sources ({len(sources)}) :", ""]
    for s in sources:
        if s.get("source") == "procedure":
            out.append(f"- procédure : {s.get('nom')} ; {s.get('titre', '')} {s.get('provenance', '')}")
        else:
            out.append(f"- fiche `{s.get('id')}` {s.get('nom')} : {', '.join(s.get('sources_ids') or [])}")
    if not sources:
        out.append("- aucune")
    out += ["", "Réponse complète :", ""]
    out += ["> " + ligne if ligne.strip() else ">" for ligne in (texte or "(vide)").split("\n")]
    out.append("")
    return out


def inventaire_md(q: dict) -> list[str]:
    out = ["| ensemble (cadrage écrit avant le passage) | formations | par type | chiffres d'après (base) | liens releve_de |",
           "|---|---|---|---|---|"]
    for nom, e in q["ensembles"].items():
        if not e.get("formations"):
            out.append(f"| {nom} | 0 | | non 0/0 | |")
            continue
        ap = e["apres_chiffres"]
        liens = ", ".join(f"{l['statut']} {nb(l['liens'])} ({nb(l['formations'])} fiches)" for l in e["liens_releve_de"]) or "aucun"
        types = ", ".join(f"{k} {v}" for k, v in e["par_type"].items())
        out.append(f"| {nom} | {nb(e['formations'])} | {types} | **{ap['verdict']}** {ap['formations_avec']}/{ap['sur']} | {liens} |")
    out.append("")
    for nom, e in q["ensembles"].items():
        if not e.get("formations"):
            continue
        details = []
        for f in e["faits_apres"]:
            details.append(f"{NOMS_INDIC.get(f['indicateur'], f['indicateur'])}"
                           f"{' ' + str(f['horizon_mois']) + ' mois' if f['horizon_mois'] else ''} (portée {f['portee']}) : {f['formations']} fiches")
        vals = ", ".join(f"{k} {v['disponible']} dispo / {v['non_disponible']} non" for k, v in e["valeurs"].items())
        out.append(f"- {nom} : " + ("; ".join(details) if details else "aucun chiffre d'après exposé") + f". Admission : {vals or 'sans objet'}.")
        if e.get("insertion_non_disponible"):
            out.append("  Insertion non disponible : " + "; ".join(f"{r['raison']} ({r['n']})" for r in e["insertion_non_disponible"]))
    return out


import sys

sys.path.insert(0, str(ICI.parents[2]))
from src.v2.outils import SCHEMAS  # noqa: E402  (liste des outils lue dans le code, pas recopiée)

# Outils qui lisent la base C : tous ceux de SCHEMAS, sauf la mise à jour du profil (chercher_connaissance, qui lit
# les procédures officielles, est dans SCHEMAS_ETAPE6 et n'y figure pas).
OUTILS_BASE = set(SCHEMAS) - {"mettre_a_jour_profil"}


def lecture(rep: dict, inv: dict) -> list[str]:
    """Constats tirés des deux fichiers, sans jugement de qualité (pas de juge dans cet ordre)."""
    tours = [(c["id"], t) for c in rep["conversations"] for t in c["tours"]]
    def fin(t):
        return next((e for e in reversed(t.get("evenements") or []) if e.get("type") == "done"), {})
    def etapes(t):
        return (fin(t).get("verification") or {}).get("etapes") or []
    def designees(t):
        blocs = next((e for e in reversed(t.get("evenements") or []) if e.get("type") == "formations"), {}).get("blocs") or []
        return sum(len(b.get("formations", [])) for b in blocs)
    nom = lambda q, t: f"{q}.{t['message']}"
    avec_fiches = [nom(q, t) for q, t in tours if designees(t)]
    sans_base = [nom(q, t) for q, t in tours if not any(e["outil"] in OUTILS_BASE for e in etapes(t))]
    verifies = [f"{nom(q, t)} ({(fin(t).get('verification') or {}).get('chiffres_verifies')})" for q, t in tours
                if (fin(t).get("verification") or {}).get("chiffres_verifies")]
    erreurs = [f"{nom(q, t)} : {e['outil']} {e['erreur']}" for q, t in tours for e in etapes(t) if e.get("erreur")]
    ecarts = [round(fin(t)["latency_ms"] / 1000 / t["latence_client_s"], 3) for _, t in tours
              if fin(t).get("latency_ms") and t.get("latence_client_s")]
    return ["## Constats (mesurés dans les deux fichiers)", "",
            f"- Tours qui désignent au moins une formation : {len(avec_fiches)} sur {len(tours)} ({', '.join(avec_fiches) or 'aucun'}).",
            f"- Tours sans aucun outil qui lit les fiches de la base ({', '.join(sorted(OUTILS_BASE))}) : {len(sans_base)} sur {len(tours)} "
            f"({', '.join(sans_base)}). Leur réponse vient des procédures officielles (chercher_connaissance) ou du modèle seul.",
            f"- Tours avec des chiffres vérifiés contre la base : {', '.join(verifies) or 'aucun'}.",
            f"- Appels d'outil en erreur : {'; '.join(erreurs) or 'aucun'}.",
            f"- Base : {inv['commun']['liens_vers_la_suite']} lien d'une formation vers une formation suivante ou vers un métier ; "
            "les seuls « après » sont des chiffres (insertion, poursuite, réussite en santé), voir la dernière colonne.",
            f"- Latence : sur les {len(ecarts)} tours, la latence du serveur (trame done) dépasse celle mesurée par le client "
            f"(rapport de {min(ecarts)} à {max(ecarts)}), ce qui ne devrait pas arriver ; cause non cherchée (horloges supposées), "
            "les deux sont données.", ""]


def main():
    rep = json.loads((ICI / "reponses.json").read_text(encoding="utf-8"))
    inv = json.loads((ICI / "inventaire.json").read_text(encoding="utf-8"))
    out = ["# Banc démo, 10 questions posées à la prod (03/10/2026)", "",
           "Ordre 2026-10-03-2132 (questions validées par Matteo, 11339). Une passe sur la prod, sans reformulation, sans juge, "
           "par la même requête que le front. Réponses brutes : `reponses.json` ; inventaire de la base : `inventaire.json` "
           "(écrit et commité avant le passage : commit 46b72498, daté avant le premier tour).", "",
           f"- Prod avant : {json.dumps(rep.get('health_avant'), ensure_ascii=False)}",
           f"- Prod après : {json.dumps(rep.get('health_apres'), ensure_ascii=False)}",
           f"- Passe : {rep.get('debut')} à {rep.get('fin')} ; coût total {rep.get('cout_total_usd')} USD (garde {rep.get('arret_usd')}) ; arrêt : {rep.get('arret') or 'aucun'}",
           f"- Base inventoriée : {inv['base_sha'][:12]} ; {inv['commun']['lecture']} (natures de lien : {', '.join(inv['commun']['natures_de_lien'])} ; "
           f"types de noeud : {', '.join(inv['commun']['types_de_noeud'])} ; champs métier : {len(inv['commun']['champs_metier'])})", "",
           "## Vue d'ensemble", "",
           "| Q | latence client (s) | coût (USD) | outils | formations désignées | sources | « après » dans la base (chiffres) |",
           "|---|---|---|---|---|---|---|"]
    for conv in rep["conversations"]:
        q = inv["questions"].get(conv["id"], {})
        apres = " ; ".join(f"{e['apres_chiffres']['verdict']} {e['apres_chiffres']['formations_avec']}/{e['apres_chiffres']['sur']}"
                           for e in q.get("ensembles", {}).values() if e.get("formations"))
        for t in conv["tours"]:
            ev = t.get("evenements") or []
            fin = next((e for e in reversed(ev) if e.get("type") == "done"), {})
            etapes = (fin.get("verification") or {}).get("etapes") or []
            blocs = next((e for e in reversed(ev) if e.get("type") == "formations"), {}).get("blocs") or []
            nf = sum(len(b.get("formations", [])) for b in blocs)
            ns = len(next((e for e in reversed(ev) if e.get("type") == "sources"), {}).get("sources") or [])
            out.append(f"| {conv['id']}.{t['message']} | {t.get('latence_client_s')} | {t.get('cout_usd')} | {len(etapes)} | {nf} | {ns} | {apres if t['message'] == 1 else ''} |")
    out += ["", "Lecture de la dernière colonne : nombre de fiches concernées qui ont au moins un chiffre d'après (emploi, poursuite, "
            "salaire, réussite en santé) exposé par la vue `fait_expose`, sur le nombre de fiches de l'ensemble. La base n'a, en plus, "
            f"{inv['commun']['liens_vers_la_suite']} lien d'une formation vers une formation suivante ou un métier.", ""]
    out += lecture(rep, inv)
    for conv in rep["conversations"]:
        q = inv["questions"].get(conv["id"], {})
        out += [f"## {conv['id']}", "", "### Réponse de la prod", ""]
        for t in conv["tours"]:
            out += tour_md(t)
        out += ["### Ce que la base contient", ""] + inventaire_md(q) + [""]
    (ICI / "RAPPORT.md").write_text("\n".join(out), encoding="utf-8")
    print(ICI / "RAPPORT.md")


if __name__ == "__main__":
    main()
