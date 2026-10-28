"""B194 (train P1, ordre 2026-10-27-1915, voie (a) décidée par Jarvis le 27/10) : sigles des BTS et des BUT écrits dans
`src/v2/sigles.json`, la table relue à la main, à relire par Matteo avant la recette.

Mesure qui fonde la voie : les intitulés BTS et BUT de la base L3 (d85f7f1d4d0c) n'écrivent aucun sigle entre
parenthèses (0 sur 15 814 fiches), et ni l'export RNCP du 04/10 ni nos fichiers Onisep ne portent les sigles de
spécialité ; `sigles_base.json` ne peut pas les tirer de la base.

Chaque sigle porte sa source : « onisep » (écrit « forme longue (SIGLE) » dans les fiches métiers Onisep Idéo du
15/09/2026, `data/raw/metiers/onisep_ideo_fiches_metiers.zip`, extrait par script), « rncp » (intitulé de la fiche RNCP,
export du 04/10), ou « usage » (sigle d'usage, NON SOURCÉ dans nos données : c'est la relecture de Matteo qui l'établit).
La lecture est la filière de la base, normalisée ; le script refuse d'écrire si une lecture n'est pas écrite d'un seul
tenant dans l'intitulé ou la spécialité d'au moins une fiche du type, ou si un sigle est déjà une clé de la table.
Écartés par construction : un sigle qui désigne aussi un autre diplôme (« MP » : la prépa), un sigle qui se coupe en
plusieurs mots à la normalisation (« SP3S », « MT2E », « R&T » donne « r t »).

    python docs/couverture/p1/sigles_bts_but.py <base.sqlite> [--ecrire]
"""
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2.outils import normaliser  # noqa: E402

# sigle -> (type, lecture de la filière, source)
TABLE = {
    # BTS
    "mco": ("bts", "management commercial operationnel", "usage"),
    "ndrc": ("bts", "negociation et digitalisation de la relation client", "onisep"),
    "gpme": ("bts", "gestion de la pme", "usage"),
    "cg": ("bts", "comptabilite et gestion", "usage"),
    "sam": ("bts", "support a l action manageriale", "usage"),
    "mhr": ("bts", "management en hotellerie restauration", "usage"),
    "gtla": ("bts", "gestion des transports et logistique associee", "onisep"),
    "mos": ("bts", "management operationnel de la securite", "onisep"),
    "esf": ("bts", "economie sociale familiale", "usage"),
    "cpi": ("bts", "conception de produits industriels", "usage"),
    "crsa": ("bts", "conception et realisation de systemes automatiques", "onisep"),
    "cira": ("bts", "controle industriel et regulation automatique", "usage"),
    "mec": ("bts", "management economique de la construction", "usage"),
    "fed": ("bts", "fluide energie domotique", "usage"),
    "ati": ("bts", "assistance technique d ingenieur", "usage"),
    "cprp": ("bts", "conception des processus de realisation de produits", "usage"),
    "crci": ("bts", "conception et realisation en chaudronnerie industrielle", "usage"),
    "acse": ("bts", "analyse conduite et strategie de l entreprise agricole", "usage"),
    "tsma": ("bts", "techniques et services en materiels agricoles", "onisep"),
    "gpn": ("bts", "gestion et protection de la nature", "usage"),
    "gemeau": ("bts", "gestion et maitrise de l eau", "usage"),
    "anabiotec": ("bts", "analyses biologiques biotechnologiques agricoles et environnementales", "rncp"),
    "erpc": ("bts", "etudes de realisation d un projet de communication", "onisep"),
    # BUT
    "geii": ("but", "genie electrique et informatique industrielle", "usage"),
    "gmp": ("but", "genie mecanique et productique", "usage"),
    "gim": ("but", "genie industriel et maintenance", "usage"),
    "rt": ("but", "reseaux et telecommunications", "usage"),
    "gccd": ("but", "genie civil construction durable", "usage"),
    "mmi": ("but", "metiers du multimedia et de l internet", "onisep"),
    "mlt": ("but", "management de la logistique et des transports", "onisep"),
    "qlio": ("but", "qualite logistique industrielle et organisation", "usage"),
    "hse": ("but", "hygiene securite environnement", "usage"),
    "cj": ("but", "carrieres juridiques", "usage"),
    "sgm": ("but", "science et genie des materiaux", "usage"),
    "gcgp": ("but", "genie chimique genie des procedes", "usage"),
    "pec": ("but", "packaging emballage et conditionnement", "usage"),
    "gb": ("but", "genie biologique", "usage"),
}
# Sigle d'une licence que la régénération de sigles_base.json retirait (règle d'écart : « STAPS » seul dans 222 fiches,
# dont 172 masters, la forme longue dans 157). Mesure du 27/10 sur la base L3 : sans lui, « licence STAPS » perd les 93
# licences et 41 LAS qui n'écrivent que la forme longue ; il était dans la table de la v2p (sigles_base, base 2e84c02478c2).
STAPS = ("licence", "sciences et techniques des activites physiques et sportives", "sigles_base de la v2p")


def avant_p1() -> dict:
    """La table relue telle qu'avant ce script : les clés écrites avant « _sources_p1 » (ce script écrit après)."""
    d = json.loads((RACINE / "src/v2/sigles.json").read_text(encoding="utf-8"))
    cles = list(d)
    return {k: d[k] for k in cles[:cles.index("_sources_p1")]} if "_sources_p1" in d else d


def lectures_de_la_base(base: str) -> dict[str, list[str]]:
    """Lectures que `sigles_base` tire de la base pour ces sigles, la table relue étant celle d'avant ce script : un
    sigle ambigu garde toutes ses lectures (règle de sigles.json). Mesure du 27/10 sur la base L3 : HSE est aussi
    « hydrogéologie, sol et environnement » (un master), ESF aussi « économie sociale et familiale » (un master)."""
    from src.collect import sigles_base as sb
    from src.v2 import outils
    garde = outils.SIGLES
    outils.SIGLES = {k: v for k, v in avant_p1().items() if not k.startswith("_")}
    try:
        tirees = sb.construire(base)["sigles"]
    finally:
        outils.SIGLES = garde
    return {k: v["lectures"] for k, v in tirees.items() if k in TABLE or k == "staps"}


def verifier(base: str) -> list[str]:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    textes: dict[str, list[str]] = {}
    for typ, i, s in con.execute("SELECT type, intitule, specialite FROM formation"):
        textes.setdefault(typ, []).append(f" {normaliser(i)} {normaliser(s or '')} ")
    existants = avant_p1()
    erreurs = []
    for sigle, (typ, lecture, _) in {**TABLE, "staps": STAPS}.items():
        n = sum(f" {lecture} " in t for t in textes.get(typ, []))
        if n == 0:
            erreurs.append(f"{sigle} : « {lecture} » absente des fiches {typ}")
        if sigle in existants:
            erreurs.append(f"{sigle} : déjà dans sigles.json")
        if normaliser(sigle) != sigle or " " in sigle:
            erreurs.append(f"{sigle} : se coupe à la normalisation")
        print(f"{sigle:10} {typ:8} {n:5}  {lecture}")
    return erreurs


def main(base: str, ecrire: bool) -> int:
    erreurs = verifier(base)
    if erreurs:
        print("\n".join(erreurs))
        return 1
    if ecrire:
        p = RACINE / "src/v2/sigles.json"
        base_lectures = lectures_de_la_base(base)
        d = avant_p1()
        d["_sources_p1"] = ("B194, train P1 (ordre 2026-10-27-1915) : sigles des BTS et des BUT et « staps », écrits par "
                            "docs/couverture/p1/sigles_bts_but.py, source par sigle dans ce script ; brouillon à relire par "
                            "Matteo (relecture P1).")
        for sigle, (_, lecture, _) in {**TABLE, "staps": STAPS}.items():
            d[sigle] = [sigle, lecture] + [x for x in base_lectures.get(sigle, []) if x != lecture]
        # une ligne par clé, comme le fichier relu à la main (le diff ne montre que les ajouts)
        lignes = [f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in d.items()]
        p.write_text("{\n" + ",\n".join(lignes) + "\n}\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], "--ecrire" in sys.argv[2:]))
