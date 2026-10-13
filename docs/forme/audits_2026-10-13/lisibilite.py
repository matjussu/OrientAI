"""Audit 2 (ordre 2026-10-13-1018) : lisibilité des réponses par profil (lycéen, étudiant, parent). Lecture seule, aucun
modèle. Rejouable :

    python3 docs/forme/audits_2026-10-13/lisibilite.py

Méthode, écrite avant la mesure :
- corpus : banc de recette v2i du 12-13/10 (`results/multiversion/2026-10-12_recette_v2i/`), réponse archivée `answer`
  (le texte que le back envoie, avant le rendu du front : voir l'audit 4) ; v2i = 79 tours, chatgpt_web = 34 tours ;
  profil = champ `persona` du banc ;
- texte mesuré : le corps de la réponse, bloc final « Sources » retiré et compté à part ; liens markdown réduits à leur
  libellé, liens dont le libellé est un nom de domaine (« (uca.fr) », ChatGPT) retirés, URL nues retirées, marques de
  gras et de titre retirées, apostrophe typographique ramenée à l'apostrophe droite (correctifs du 13/10 après contrôle
  de l'instrument : sans eux, le jargon de ChatGPT était sous-compté et ses phrases raccourcies) ;
- unités : mot = suite de lettres ou de chiffres ; phrase = segment clos par . ! ? ou par une fin de ligne (une puce est
  une phrase) ; phrase longue = plus de 30 mots ;
- structure : titres (ligne qui commence par # ou ligne entière en gras), puces, lignes de tableau ;
- densité de chiffres : nombres (dont pourcentages) pour 100 mots ;
- jargon, deux listes fermées écrites avant la mesure : MÉTA (l'outil parle de lui-même) et STAT (vocabulaire des
  statistiques Parcoursup, MonMaster, InserSup) ; occurrences pour 1 000 mots ;
- adresse : marques de tutoiement contre vouvoiement ;
- note « expression » du juge et commentaires du juge qui parlent de longueur ou de jargon (motifs fermés ci-dessous) ;
- ton : les deux premiers mots de la réponse (ouverture), et les tirets longs pour 1 000 mots.
"""
from __future__ import annotations

import json
import re
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
RECETTE = ICI.parents[2] / "results/multiversion/2026-10-12_recette_v2i"

META = [r"\bma base\b", r"\bmes fiches\b", r"\bla fiche\b", r"\bles fiches\b", r"\bje n'ai pas (?:trouvé|vérifié|en base)",
        r"\bpas (?:publié|relié)s? dans ma\b", r"\bma recherche\b", r"\bma liste\b", r"\bje n'ai pas (?:de|d')\b"]
STAT = [r"\btaux d'accès\b", r"\bnéo-?bacheliers?\b", r"\bphase principale\b", r"\bcandidats? ayant postulé\b",
        r"\bpropositions?\b", r"\bInserSup\b", r"\bInserJeunes\b", r"\bpromotion 20\d\d\b", r"\bsession 20\d\d\b",
        r"\bmillésime\b", r"\brang du dernier appelé\b", r"\bemploi salarié\b", r"\bCVEC\b", r"\bmention (?:assez bien|bien|très bien)\b"]
TU = r"\b(?:tu|toi|ton|ta|tes|t')\b"
VOUS = r"\b(?:vous|votre|vos)\b"
JUGE_LONG = r"long|dense|chargé|lourd|alourdi|encombré"
JUGE_JARGON = r"jargon|ma base|interne|méta|technique"


def corps(texte: str) -> tuple[str, int]:
    """Retire le bloc final « Sources » (compté en lignes) et le balisage, garde le texte lisible."""
    lignes = texte.splitlines()
    sources = 0
    for k in range(len(lignes) - 1, -1, -1):
        if re.match(r"^\s*(?:\*\*|#+\s*)?sources?\b", lignes[k], re.I):
            sources = len([x for x in lignes[k + 1:] if x.strip()])
            lignes = lignes[:k]
            break
    t = "\n".join(lignes).replace("’", "'")          # apostrophe typographique (ChatGPT) : sinon les motifs la ratent
    t = re.sub(r"\(?\s*\[[^\]\s]*\.[a-z]{2,}[^\]\s]*\]\([^)]*\)\s*\)?", "", t)   # lien dont le libellé est un domaine
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\(\s*\)", "", t)
    t = re.sub(r"https?://\S+", "", t)
    return t, sources


def mesurer(texte: str) -> dict:
    brut, sources = corps(texte)
    lignes = [l for l in brut.splitlines() if l.strip()]
    titres = sum(bool(re.match(r"^\s*#", l) or re.fullmatch(r"\s*\*\*[^*]+\*\*\s*:?\s*", l)) for l in lignes)
    puces = sum(bool(re.match(r"^\s*(?:[-*•]|\d+[.)])\s+", l)) for l in lignes)
    tableau = sum(l.strip().startswith("|") for l in lignes)
    plat = re.sub(r"[*#_`>|]", " ", brut)
    mots = re.findall(r"[A-Za-zÀ-ÿ0-9]+(?:['’-][A-Za-zÀ-ÿ0-9]+)*", plat)
    phrases = [p for l in plat.splitlines() for p in re.split(r"(?<=[.!?])\s+", l) if re.search(r"[A-Za-zÀ-ÿ]", p)]
    longueurs = [len(re.findall(r"[A-Za-zÀ-ÿ0-9]+", p)) for p in phrases]
    n = max(len(mots), 1)
    return {"mots": len(mots), "phrases": len(phrases), "mots_par_phrase": st.mean(longueurs) if longueurs else 0,
            "p90_phrase": sorted(longueurs)[int(0.9 * (len(longueurs) - 1))] if longueurs else 0,
            "part_phrases_longues": sum(x > 30 for x in longueurs) / max(len(longueurs), 1),
            "titres": titres, "puces": puces, "lignes_tableau": tableau, "lignes_sources": sources,
            "chiffres_pour_100_mots": 100 * len(re.findall(r"\d+(?:[.,]\d+)?\s?%?", plat)) / n,
            "meta_pour_1000": 1000 * sum(len(re.findall(m, plat, re.I)) for m in META) / n,
            "stat_pour_1000": 1000 * sum(len(re.findall(s, plat, re.I)) for s in STAT) / n,
            "tu": len(re.findall(TU, plat, re.I)), "vous": len(re.findall(VOUS, plat, re.I)),
            "ouverture": " ".join(re.findall(r"[A-Za-zÀ-ÿ']+", plat)[:2]).lower(),
            "tirets_longs_pour_1000": 1000 * plat.count("—") / n}


def main() -> int:
    juge = {}
    for l in (RECETTE / "judge_v2/verdicts.jsonl").read_text(encoding="utf-8").splitlines():
        x = json.loads(l)
        juge[(x["version"], x["id"], x["turn"])] = x
    tours = defaultdict(list)
    for version in ("v2i", "chatgpt_web"):
        for l in (RECETTE / f"{version}__vertical.jsonl").read_text(encoding="utf-8").splitlines():
            if not l.strip():
                continue
            r = json.loads(l)
            j = juge[(version, r["id"], r["turn"])]
            tours[version].append({"tour": f"{r['id']}.{r['turn']}", "persona": r.get("persona"),
                                   "question_vous": bool(re.search(VOUS, r["question"], re.I)),
                                   "expression": j["expression"], "juge_long": bool(re.search(JUGE_LONG, j["commentaire"], re.I)),
                                   "juge_jargon": bool(re.search(JUGE_JARGON, j["commentaire"], re.I)), **mesurer(r["answer"])})
    communs = {t["tour"] for t in tours["chatgpt_web"]}

    def resume(lot: list[dict]) -> dict:
        if not lot:
            return {}
        cles = ["mots", "mots_par_phrase", "p90_phrase", "part_phrases_longues", "titres", "puces", "lignes_tableau",
                "lignes_sources", "chiffres_pour_100_mots", "meta_pour_1000", "stat_pour_1000", "expression"]
        out = {"n": len(lot), **{k: round(st.median(t[k] for t in lot), 2) for k in cles}}
        out["mots_moyenne"] = round(st.mean(t["mots"] for t in lot))
        out["expression_moyenne"] = round(st.mean(t["expression"] for t in lot), 2)
        out["ouvertures"] = Counter(t["ouverture"] for t in lot).most_common(6)
        out["tirets_longs_pour_1000"] = round(st.median(t["tirets_longs_pour_1000"] for t in lot), 2)
        out["mots_max"] = max(t["mots"] for t in lot)
        out["tours_vouvoiement"] = sum(t["vous"] > t["tu"] for t in lot)
        out["juge_parle_de_longueur"] = sum(t["juge_long"] for t in lot)
        out["juge_parle_de_jargon"] = sum(t["juge_jargon"] for t in lot)
        return out

    res = {"methode": __doc__, "mediane_sauf_mention": True, "par_profil": {}, "communs_34": {}}
    for version, lot in tours.items():
        res["par_profil"][version] = {p: resume([t for t in lot if t["persona"] == p]) for p in ("lyceen", "etudiant", "parent")}
        res["par_profil"][version]["tous"] = resume(lot)
        res["communs_34"][version] = resume([t for t in lot if t["tour"] in communs])
    res["parents_v2i"] = [{k: t[k] for k in ("tour", "question_vous", "tu", "vous", "mots", "expression")}
                          for t in tours["v2i"] if t["persona"] == "parent"]
    res["plus_longues_v2i"] = sorted(({"tour": t["tour"], "persona": t["persona"], "mots": t["mots"]} for t in tours["v2i"]),
                                     key=lambda x: -x["mots"])[:5]
    (ICI / "lisibilite.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for version in tours:
        for p, r in res["par_profil"][version].items():
            print(version, p, r)
        print(version, "communs_34", res["communs_34"][version])
    print("parents", res["parents_v2i"])
    print("plus longues", res["plus_longues_v2i"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
