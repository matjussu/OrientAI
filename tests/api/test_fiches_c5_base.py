"""C5 sur la vraie base : garanties G-C5-1 à G-C5-4 du contrat C5-fiche du site (section 6), chacune avec son levier.

Vecteurs : copie de `docs/refonte-clairiere/contrats/vecteurs/C5-fiche.json` (OrientAI_Platform), épinglée ici par son
empreinte et par `empreintes-C5.json` ; changer un vecteur demande les deux PR. Ils ont été produits sur la base de prod
8f1827b322de : les tests de cette page lisent `C5_BASE` (défaut : la base de prod du volume, copiée dans
`data/embeddings/base_c_20261013_v2j/`) et sont sautés, avec la raison, si cette base manque ou en est une autre (la CI
n'a pas la base ; les tests de règle sur la miniature, eux, tournent partout : `test_fiches_route.py`).

G-C5-1 compare la route à celle du code d'avant C5 (`REF`), rejouée dans un processus à part sur une copie extraite du
commit (jamais l'arbre de travail), sur toutes les formations de la base.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
VECTEURS = RACINE / "docs/clairiere/vecteurs"
EMPREINTE_C5 = "c78984f385e13e6391d98944fd2e8cb090bf8d411454eec06358deb90cdf110e"
REF = "fb5bf25d"            # main avant C5 : fiches.py, forme.py et base_c identiques à 094f628f (contrat, section 5)
FIN_C5 = "e1ecab20"         # merge de la PR #277 (C5) dans main
BASE = Path(os.environ.get("C5_BASE", RACINE / "data/embeddings/base_c_20261013_v2j/base_etape_c.sqlite"))
CLES_FICHE = ("selectivite", "prepa_integree", "lieu", "insertion")
CLES_RUBRIQUES = ("taux_acces_serie", "boursiers", "academie")

V = json.loads((VECTEURS / "C5-fiche.json").read_text(encoding="utf-8"))


def _base_des_vecteurs() -> str | None:
    if not BASE.exists():
        return f"base absente ({BASE}) : poser C5_BASE"
    sha = hashlib.sha256(BASE.read_bytes()).hexdigest()
    attendu = V["sources"]["base_sha256"]
    return None if sha == attendu else f"base {sha[:12]} au lieu de {attendu[:12]} (celle des vecteurs)"


RAISON = _base_des_vecteurs()
sur_la_base = pytest.mark.skipif(RAISON is not None, reason=RAISON or "")


def test_vecteurs_epingles():
    assert hashlib.sha256((VECTEURS / "C5-fiche.json").read_bytes()).hexdigest() == EMPREINTE_C5
    assert json.loads((VECTEURS / "empreintes-C5.json").read_text(encoding="utf-8")) == {"C5-fiche.json": EMPREINTE_C5}


@pytest.fixture(scope="module")
def con():
    c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True, check_same_thread=False)
    yield c
    c.close()


def _forme_vecteur(fiche: dict) -> dict:
    """Les vecteurs gardent `source_id` des chiffres de C5 ; la route rend la source entière (forme des chiffres
    existants, contrat section 2)."""
    f = json.loads(json.dumps(fiche))
    rub = f.get("rubriques", {})
    for c in rub.get("taux_acces_serie", []):
        c["source_id"] = c.pop("source")["id"]
    for k in ("boursiers", "academie"):
        if k in rub:
            rub[k]["source_id"] = rub[k].pop("source")["id"]
    return f


def ecarts_vecteurs(con) -> list[str]:
    from src.api import fiches, forme
    out, n = [], 0
    for v in V["vecteurs"]:
        if not v.get("entree"):
            continue
        n += 1
        i = v["entree"]["id"]
        lu = fiches.lire(con, [i])["fiches"]
        if not lu or _forme_vecteur(lu[0]) != v["fiche"]:
            out.append(f"{v['id']} ({i}) : fiche différente du vecteur")
        fo = forme.formations({"designees": [i], "valeurs_designees": []}, con)["blocs"][0]["formations"][0]
        aj = {k: fo[k] for k in ("selectivite", "prepa_integree", "cout") if k in fo}
        if "cout" in aj:
            aj["cout"] = [{k: c[k] for k in ("champ", "session", "valeur", "unite")} | {"source_id": c["source"]["id"]}
                          for c in aj["cout"]]
        if aj != v["trame"]["formation_ajouts"]:
            out.append(f"{v['id']} ({i}) : ajouts de la trame {aj} contre {v['trame']['formation_ajouts']}")
    return out + ([] if n else ["aucun vecteur rejoué"])


@sur_la_base
def test_gc5_3_vecteurs_rejoues(con, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    assert ecarts_vecteurs(con) == []


@sur_la_base
def test_gc5_3_levier_chiffre_invente_fait_rougir(con, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiche_chiffre_invente")
    assert ecarts_vecteurs(con) != []


# ───────────────────────────── G-C5-1 : champs existants inchangés ─────────────────────────────

SCRIPT_ANCIEN = """
import json, sqlite3, sys
sys.path.insert(0, sys.argv[1])
from src.api import fiches
con = sqlite3.connect(f"file:{sys.argv[2]}?mode=ro", uri=True)
ids = json.loads(open(sys.argv[3]).read())
out = {}
for k in range(0, len(ids), 50):
    for f in fiches.lire(con, ids[k:k + 50])["fiches"]:
        out[f["id"]] = f
print(json.dumps(out, ensure_ascii=False, sort_keys=True))
"""


def _sans_c5(f: dict) -> dict:
    f = {k: v for k, v in f.items() if k not in CLES_FICHE}
    f["rubriques"] = {k: v for k, v in f["rubriques"].items() if k not in CLES_RUBRIQUES}
    return f


@pytest.fixture(scope="module")
def route_avant_c5(con):
    ids = [r[0] for r in con.execute("SELECT id FROM formation ORDER BY id")]
    with tempfile.TemporaryDirectory() as tmp:
        archive = subprocess.run(["git", "-C", str(RACINE), "archive", REF, "src"], check=True, capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", tmp], input=archive, check=True)
        (Path(tmp) / "ids.json").write_text(json.dumps(ids))
        env = {k: v for k, v in os.environ.items() if k != "ORIENTIA_SABOTAGE_PROD"}
        r = subprocess.run([sys.executable, "-B", "-I", "-c", SCRIPT_ANCIEN, tmp, str(BASE), str(Path(tmp) / "ids.json")],
                           check=True, capture_output=True, text=True, cwd=tmp, env=env)
    return ids, json.loads(r.stdout)


def ecarts_existants(con, ids: list[str], avant: dict) -> list[str]:
    from src.api import fiches
    out = []
    apres = {}
    for k in range(0, len(ids), 50):
        for f in fiches.lire(con, ids[k:k + 50])["fiches"]:
            apres[f["id"]] = f
    if set(apres) != set(avant):
        out.append(f"formations rendues : {len(apres)} contre {len(avant)}")
    for i in avant:
        if i in apres and _sans_c5(json.loads(json.dumps(apres[i]))) != avant[i]:
            out.append(f"{i} : un champ existant a changé")
    return out + ([] if avant else ["aucune fiche comparée"])


@sur_la_base
def test_gc5_1_route_identique_hors_ajouts(con, route_avant_c5, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    ids, avant = route_avant_c5
    assert len(avant) == len(ids) > 3900
    assert ecarts_existants(con, ids, avant) == []


@sur_la_base
def test_gc5_1_levier_modifie_existant_fait_rougir(con, route_avant_c5, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiches_c5_modifie_existant")
    ids, avant = route_avant_c5
    echantillon = ids[:50]
    assert ecarts_existants(con, echantillon, {i: avant[i] for i in echantillon}) != []


# ───────────────────────────── G-C5-2 : jamais le national ─────────────────────────────

def ecarts_national(con, ids: list[str]) -> list[str]:
    from src.api import fiches
    out, n = [], 0
    for k in range(0, len(ids), 50):
        for f in fiches.lire(con, ids[k:k + 50])["fiches"]:
            n += "insertion" in f
            if "insertion_nationale" in json.dumps(f):
                out.append(f"{f['id']} : chiffre national rendu")
    return out + ([] if n else ["aucune insertion rendue"])


@sur_la_base
def test_gc5_2_jamais_le_national(con, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    # Témoin : la base porte bien des chiffres nationaux, sinon leur absence ne prouverait rien.
    assert con.execute("SELECT count(*) FROM valeur_lue WHERE champ LIKE 'insertion_nationale%'").fetchone()[0] > 0
    ids = [r[0] for r in con.execute("SELECT id FROM formation ORDER BY id")]
    assert ecarts_national(con, ids) == []


@sur_la_base
def test_gc5_2_levier_insertion_nationale_fait_rougir(con, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiches_insertion_nationale")
    ids = [r[0] for r in con.execute("SELECT DISTINCT id FROM valeur_lue WHERE champ LIKE 'insertion_nationale%' "
                                     "AND id IN (SELECT id FROM insertion_lue) LIMIT 50")]
    assert ecarts_national(con, ids) != []


# ───────────────────────────── G-C5-4 : src/v2 intact (structurelle) ─────────────────────────────

def _src_v2_sha() -> str:
    """Même calcul que l'empreinte servie par /health (src/eval/multiversion/versions/v2.py, `empreinte`) : fichiers
    .py et .json de src/v2 à plat, nom puis contenu, dans l'ordre des noms."""
    paquet = hashlib.sha256()
    for p in sorted((RACINE / "src/v2").glob("*")):
        if p.is_file() and p.suffix in (".py", ".json"):
            paquet.update(p.name.encode() + p.read_bytes())
    return paquet.hexdigest()[:12]


def test_gc5_4_src_v2_intact():
    """Structurelle : C5 ne touche que src/api. Le src_v2_sha de ce code est celui que la prod sert et que le canary
    exige (docs/prod/empreintes_attendues.json) ; aucun clone superficiel ne l'empêche (la CI n'a pas l'historique)."""
    attendu = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))["v2"]["src_v2_sha"]
    assert _src_v2_sha() == attendu


def test_gc5_4_aucun_fichier_de_src_v2_ne_change():
    """Plus large que l'empreinte, qui ne voit que src/v2 à plat : le diff de tout src/v2 contre `REF`, quand
    l'historique est là (sauté en clone superficiel, avec la raison : il ne dit jamais « changé » pour un commit absent)."""
    if subprocess.run(["git", "-C", str(RACINE), "cat-file", "-e", f"{REF}^{{commit}}"], capture_output=True).returncode:
        pytest.skip(f"{REF} absent de l'historique (clone superficiel)")
    # Bornée à l'intervalle du lot C5 (fusionné en e1ecab20) : un lot suivant peut toucher src/v2 (lot 1 éco-gestion et lot vitesse, v2p).
    if subprocess.run(["git", "-C", str(RACINE), "cat-file", "-e", f"{FIN_C5}^{{commit}}"], capture_output=True).returncode:
        pytest.skip(f"{FIN_C5} absent de l'historique (clone superficiel)")
    r = subprocess.run(["git", "-C", str(RACINE), "diff", "--quiet", REF, FIN_C5, "--", "src/v2"], capture_output=True)
    assert r.returncode == 0, r.stderr.decode() or "src/v2 a changé depuis la base de C5"
