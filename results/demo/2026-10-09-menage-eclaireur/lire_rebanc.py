"""Lecture du grand rebanc C15 (docs/couverture/menage/CRITERE-menage.md, R1 à R5). Aucun modèle.

    python -I lire_rebanc.py appels   <dossier> <appels.json>
    python -I lire_rebanc.py rejouer  <racine_code> <appels.json> <base.sqlite> <sortie.json>
    python -I lire_rebanc.py lire     <dossier> <prod.json> <lot.json> <lecture.txt> <synthese.json>

`appels` relève chaque appel d'outil des tours du rebanc ; `rejouer` le rejoue sur un code (git archive), outils de
la v2i, sans levier ; `lire` marque « touché par le lot » un tour dont au moins une sortie d'outil diffère entre le code
de prod (2d580ad92793) et celui du lot (R5), relève les repères (garanties, absences, comptes) et écrit chaque tour en
entier. Les repères ne tranchent rien seuls : la lecture les confirme.
"""
import glob, json, os, re, sys

COMPTE = re.compile(r"(?i)(?:plus de|au moins|près de|environ)?\s*\b(\d{1,3}(?:[  ]\d{3})*|\d+)\s+"
                    r"(formations?|BTS|BUT|prépas?|lycées?|établissements?|licences?|masters?|fiches?|CS|certificats?)\b")
REPERES = {
    "fausse absence ?": r"(?i)pas dans ma base|pas (encore )?reli|je n'ai pas (sa|de) fiche|n'existe pas|il n'y a pas de",
    "plus de / au moins N": r"(?i)\b(plus de|au moins|près de)\s+\d+",
    "50 ?": r"\b50\b",
    "SNO = SIO ?": r"(?i)services (numériques|informatiques) aux organisations[^.\n]{0,120}(nom exact|renomm|ancien nom|nouveau nom)",
}


def passes(dossier):
    return sorted(glob.glob(f"{dossier}/reponses_rebanc_menage_v2i_passe*.json"))


def appels(dossier, sortie):
    out = []
    for f in passes(dossier):
        p = re.search(r"passe(\d)", f).group(1)
        for c in json.load(open(f, encoding="utf-8"))["conversations"]:
            for t in c["tours"]:
                for i, o in enumerate(t.get("outils") or []):
                    if o["nom"] != "mettre_a_jour_profil" and isinstance(o.get("arguments"), dict):
                        out.append({"cle": f"p{p}.{c['id']}.{t['message']}.{i}", "nom": o["nom"], "arguments": o["arguments"]})
    json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(out), "appels")


def rejouer(racine, entree, base, sortie):
    assert not os.environ.get("ORIENTIA_SABOTAGE_V2")
    sys.path.insert(0, racine)
    from src.v2 import outils as mod
    from src.v2.outils import Outils
    from src.v2.pipeline import EtatConversation
    assert mod.__file__.startswith(racine)
    o = Outils(chemin_base=base, conversation=True, fil=True)
    o.activer_metiers(v06=True)
    res = {}
    for a in json.load(open(entree, encoding="utf-8")):
        try:
            res[a["cle"]] = o.executer(a["nom"], json.dumps(a["arguments"], ensure_ascii=False), EtatConversation()).texte
        except Exception as e:  # noqa: BLE001
            res[a["cle"]] = f"EXC {type(e).__name__}: {e}"
    json.dump(res, open(sortie, "w", encoding="utf-8"), ensure_ascii=False)


def lire(dossier, prod, lot, lecture, synthese):
    av, ap = json.load(open(prod, encoding="utf-8")), json.load(open(lot, encoding="utf-8"))
    # Une exception des deux côtés n'est pas une sortie comparable : les exports `git archive` ne portent pas
    # data/procedures, et chercher_connaissance y lève FileNotFoundError avec deux chemins différents (constat de la
    # première lecture, 09/10). Le lot ne touche ni src/v2/connaissance.py ni le corpus (git diff 7cc887c3..fbbf1fa0).
    diff = lambda k: av[k] != ap.get(k) and not (av[k].startswith("EXC ") and str(ap.get(k)).startswith("EXC "))
    touches = {k.rsplit(".", 1)[0] for k in av if diff(k)}
    lignes, syn, tot = [], {"tours": 0, "touches": [], "garanties_fausses": [], "erreurs": [], "reperes": []}, 0.0
    for f in passes(dossier):
        d = json.load(open(f, encoding="utf-8"))
        p = re.search(r"passe(\d)", f).group(1)
        tot += d.get("cout_total_facture_usd") or 0
        lignes.append(f"\n######## passe {p} : {d['empreinte']['src_v2_sha']} / {d['empreinte']['base_sha_fichier']}, "
                      f"facturé {d.get('cout_total_facture_usd')}, arrêt {d.get('arret')}")
        for c in d["conversations"]:
            for t in c["tours"]:
                cle = f"p{p}.{c['id']}.{t['message']}"
                syn["tours"] += 1
                r = t.get("reponse_rendue") or t.get("reponse") or ""
                g = {k: t[k] for k in t if k.startswith("garantie")}
                if not all(g.values()):
                    syn["garanties_fausses"].append({"tour": cle, **g})
                if t.get("erreur"):
                    syn["erreurs"].append({"tour": cle, "erreur": t["erreur"]})
                touche = cle in touches
                if touche:
                    syn["touches"].append(cle)
                lignes.append(f"\n=== {cle}{' [TOUCHÉ PAR LE LOT]' if touche else ''} : {t['question']}")
                lignes.append(f"   garanties {g} erreur={t.get('erreur')} retirées={t.get('phrases_retirees')}")
                for i, o in enumerate(t.get("outils") or []):
                    k = f"{cle}.{i}"
                    marque = " [SORTIE CHANGÉE]" if k in av and diff(k) else ""
                    lignes.append(f"   -> {o['nom']} {json.dumps(o.get('arguments'), ensure_ascii=False)[:160]}{marque}")
                    m = re.search(r"(\d+) formation\(s\) trouvée\(s\)", o.get("texte") or "")
                    if m:
                        lignes.append(f"      compte rendu : {m.group(1)}")
                for nom, motif in REPERES.items():
                    for m in re.finditer(motif, r):
                        ctx = r[max(0, m.start() - 90):m.end() + 60].replace("\n", " ")
                        lignes.append(f"   !! {nom} : …{ctx}…")
                        syn["reperes"].append({"tour": cle, "repere": nom, "contexte": ctx})
                for m in COMPTE.finditer(r):
                    lignes.append(f"   # compte dit : {m.group(0).strip()}")
                lignes.append("   ---\n" + "\n".join("   " + x for x in r.splitlines()))
    syn["facture_usd"] = round(tot, 4)
    open(lecture, "w", encoding="utf-8").write("\n".join(lignes))
    json.dump(syn, open(synthese, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: (len(v) if isinstance(v, list) else v) for k, v in syn.items()})


if __name__ == "__main__":
    {"appels": appels, "rejouer": rejouer, "lire": lire}[sys.argv[1]](*sys.argv[2:])
