"""Preuves de l'éclaireur du train complet (copie de celle du banc vérité) : pour chaque tour de `tours.json`, les sorties
d'outil rejouées hors ligne sur la base neuve du train (ECLAIREUR_BASE_SHA, relue au départ), depuis la copie du train
où ce fichier est lancé (RACINE = trois niveaux au-dessus). Lancement : `unshare -rn` (réseau coupé).

Pour chaque tour : `lire_fiche` detail=true sur les fiches lues (`verification.fiches_lues`) et rendues (événement
`formations`), par paquets de 5 ; `suites` et `metiers` sur les fiches lues si le tour a appelé ces outils (les arguments
exacts ne sont pas dans le flux : on rejoue l'appel le plus probable, et on le dit dans l'en-tête du fichier).
Usage : preuves.py tours.json dossier_sortie
"""
from __future__ import annotations

import hashlib
import os
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
BASE = RACINE / "data/processed/base_etape_c.sqlite"
SHA_ATTENDU = os.environ["ECLAIREUR_BASE_SHA"]   # base neuve du train, donnée au lancement
SECTIONS = [json.loads(l) for l in (RACINE / "data/procedures/sections.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()]


def ids_du_tour(ev: list[dict]) -> tuple[list[str], set[str]]:
    fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
    ver = fin.get("verification") or {}
    lues = [f.get("id") for f in ver.get("fiches_lues") or [] if f.get("id")]
    rendues = []
    for e in ev:
        if e.get("type") == "formations":
            for b in e.get("blocs") or []:
                rendues += [f.get("id") for f in b.get("formations") or [] if f.get("id")]
    outils = {x.get("outil") for x in ver.get("etapes") or []} | {e.get("outil") for e in ev if e.get("type") == "etape"}
    vus, ordre = set(), []
    for i in lues + rendues:
        if i not in vus:
            vus.add(i)
            ordre.append(i)
    return ordre, {o for o in outils if o}


def main(tours_json: str, sortie: str) -> int:
    sha = hashlib.sha256(BASE.read_bytes()).hexdigest()[:12]
    if sha != SHA_ATTENDU:
        print(f"base {sha}, attendu {SHA_ATTENDU}")
        return 1
    from src.eval.couverture.acces import outils_servis
    from src.v2.pipeline import EtatConversation
    o = outils_servis(str(BASE))
    d = json.loads(Path(tours_json).read_text(encoding="utf-8"))
    dossier = Path(sortie)
    dossier.mkdir(parents=True, exist_ok=True)

    def jouer(outil: str, args: dict) -> str:
        try:
            return o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte
        except Exception as e:  # noqa: BLE001 - l'erreur est une sortie de la preuve
            return f"EXCEPTION {type(e).__name__}: {e}"

    for conv in d["conversations"]:
        for t in conv["tours"]:
            nom = f"{conv['id']}__t{t['n']}"
            ids, outils = ids_du_tour(t.get("evenements") or [])
            morceaux = [f"# Preuves de {nom} (base {sha}) ; outils appelés au tour : {sorted(outils)} ; fiches : {ids}"]
            for k in range(0, len(ids), 5):
                paquet = ids[k:k + 5]
                morceaux.append(f"\n## lire_fiche detail=true {paquet}\n" + jouer("lire_fiche", {"ids": paquet, "detail": True}))
            ev = t.get("evenements") or []
            etapes = [(e.get("outil"), e.get("texte") or "") for e in ev if e.get("type") == "etape"]
            faits = set()
            for outil, texte in etapes:
                # Les arguments ne sont pas dans le flux : on les lit dans le texte de l'étape, et on le dit.
                if outil == "suites" and "suites officielles de la licence " in texte:
                    args = {"mention": texte.split("suites officielles de la licence ", 1)[1].strip()}
                elif outil == "metiers" and "le métier " in texte:
                    args = {"metier": texte.split("le métier ", 1)[1].strip()}
                elif outil in ("suites", "metiers"):
                    for i in ids[:5]:
                        if (outil, i) not in faits:
                            faits.add((outil, i))
                            morceaux.append(f"\n## {outil} id={i} (rejoué : arguments lus nulle part, fiche du tour)\n"
                                            + jouer(outil, {"id": i}))
                    continue
                else:
                    continue
                cle = (outil, json.dumps(args, ensure_ascii=False))
                if cle not in faits:
                    faits.add(cle)
                    morceaux.append(f"\n## {outil} {cle[1]} (arguments lus dans l'étape « {texte} »)\n"
                                    + jouer(outil, args))
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            for appel in (fin.get("metiers") or {}).get("appels") or []:
                # Rejeu du 30/11 au soir : `done.metiers.appels` porte les arguments exacts de chaque appel de metiers.
                args = appel.get("arguments") or {}
                cle = ("metiers", json.dumps(args, ensure_ascii=False))
                if cle not in faits:
                    faits.add(cle)
                    morceaux.append(f"\n## metiers {cle[1]} (arguments exacts, done.metiers.appels)\n"
                                    + jouer("metiers", args))
            cites = [s.get("id") for e in ev if e.get("type") == "sources" for s in e.get("sources") or []
                     if s.get("source") == "procedure"]
            for sid in dict.fromkeys(cites):
                txt = [s for s in SECTIONS if s.get("source_id") == sid or s.get("id") == sid]
                morceaux.append(f"\n## sections de procédure citées : {sid} ({len(txt)} section(s) dans sections.jsonl)\n"
                                + "\n".join(f"[{s['id']}] {s.get('titre', '')}\n{s.get('texte', '')}" for s in txt)[:20000])
            (dossier / f"{nom}.txt").write_text("\n".join(morceaux), encoding="utf-8")
            print(nom, len(ids), "fiches", sorted(outils))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
