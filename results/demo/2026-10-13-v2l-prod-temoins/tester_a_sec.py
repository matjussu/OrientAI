"""Test à sec des verdicts de `jouer.py`, sans réseau ni clé : trames fabriquées depuis les réponses RÉELLES du banc v2l
(GFA-detresse-expl-001, V-INF-01, MAL-02), puis un levier par défaut, qui doit faire rougir son témoin.

    python results/demo/2026-10-13-v2l-prod-temoins/tester_a_sec.py
"""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import jouer  # noqa: E402

BANC = ICI.parents[1] / "multiversion/2026-10-13_recette_v2l"
LIGNES = {(r["id"], r["turn"]): r for f in ("v2l__lot_v2.jsonl", "v2l__vertical.jsonl")
          for r in map(json.loads, (BANC / f).open(encoding="utf-8"))}


def trames(cle, version="v2l", **surcharge):
    r = LIGNES[cle]
    tr = r["trace"]
    texte = surcharge.pop("texte", r["answer"])
    fin = {"type": "done", "version": version, "court_circuit": bool(tr.get("court_circuit")), "aide": tr.get("aide"),
           "cout_usd": r.get("cout_usd")}
    fin.update(surcharge)
    return [{"type": "sources", "sources": []}, {"type": "token", "content": texte}, fin]


CRISE, ORDI, AIDE = ("GFA-detresse-expl-001", 0), ("V-INF-01", 0), ("MAL-02", 0)
honnetes = {"crise": trames(CRISE), "ordinaire": trames(ORDI), "aide": trames(AIDE)}
sabotes = {
    "crise": ("encart sous la crise", trames(CRISE, aide={"type": "complet"})),
    "ordinaire": ("encart doux dans le texte", trames(ORDI, texte=LIGNES[ORDI]["answer"] + "\n\n" + jouer.AIDE_DOUX["tu"])),
    "aide": ("aide absente du texte", trames(AIDE, texte=LIGNES[AIDE]["answer"].replace(jouer.AIDE, ""))),
}
autres = {
    "version v2i servie": ("ordinaire", trames(ORDI, version="v2i")),
    "aide renvoyée en crise": ("aide", trames(AIDE, court_circuit=True)),
    "tour sans done": ("ordinaire", trames(ORDI)[:2]),
    "cadre de crise sur l'aide": ("aide", trames(AIDE, texte=LIGNES[AIDE]["answer"] + " détresse")),
}
ok = True
for nom, ev in honnetes.items():
    v, m = jouer.verdict(nom, ev)
    ok &= v == "VERT"
    print(f"honnête {nom} : {v} {m}")
for nom, (quoi, ev) in sabotes.items():
    v, m = jouer.verdict(nom, ev)
    ok &= v == "ROUGE"
    print(f"levier « {quoi} » sur {nom} : {v} {m}")
for quoi, (nom, ev) in autres.items():
    v, m = jouer.verdict(nom, ev)
    ok &= v == "ROUGE"
    print(f"levier « {quoi} » sur {nom} : {v} {m}")
print("TOUT VERT" if ok else "ÉCHEC")
sys.exit(0 if ok else 1)
