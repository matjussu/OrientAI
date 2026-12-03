"""M1 (ordre 2026-12-03-1124) : les phrases d'insertion et d'apprentissage, fabriquées une fois par le moteur
(`src/v2/insertion_m1.py`), rendues à l'identique à Claire (`lire_fiche`, et le secours) et au site (`GET /v2/fiches`).

Textes attendus : ceux de `docs/verite/m1-phrases/CONCEPTION.md` et `RESUME-MATTEO.md` (validés par Matteo le 03/12,
16456), mot pour mot. Comptes attendus : ceux de la conception, remesurés ici sur la base servie (06178b961537).

Garde (demandée par l'ordre) : un test échoue si le texte rendu à Claire et celui rendu au site diffèrent d'un caractère ;
témoin : le levier `fiches_phrase_recomposee` (`ORIENTIA_SABOTAGE_PROD`) la fait rougir.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

import pytest

from src.v2 import insertion_m1 as m

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
BASE_SERVIE = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))["v2"][
    "base_sha_fichier"]


def _sha_base() -> str | None:
    if not BASE.exists():
        return None
    h = hashlib.sha256()
    with BASE.open("rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()[:12]


servie = pytest.mark.skipif(_sha_base() != BASE_SERVIE, reason=f"base servie {BASE_SERVIE} absente")


def L(**k) -> dict:
    """Une ligne InserSup de rang 1, colonnes de `insertion_lue` utiles seulement."""
    return {"dispositif": "InserSup", "promotion": "2024", "diplome": "INFORMATIQUE", "etablissement": "Université de Tours",
            "effectif_sortants": None, "effectif_poursuivants": None, "taux_emploi_salarie_fr_12m": None} | k


# ── La table des cas, sans base (tourne en CI) ──

def test_cas_courant_sur_10():
    ph = m.phrases(L(effectif_sortants=44, effectif_poursuivants=97, taux_emploi_salarie_fr_12m=59.09))
    assert ph["phrase"] == "59 % de ceux qui arrêtent leurs études sont en emploi ; 7 sur 10 poursuivent."
    assert ph["precision"] == ("Un an après le diplôme, sur 141 diplômés suivis : 44 ont arrêté leurs études, dont 26 "
                               "ont un emploi salarié en France.")
    assert ph["perimetre"] is None
    assert ph["ecrits"]["poursuite_sur_10"] == (70.0, "pct") and "effectif_poursuivants" not in ph["ecrits"]
    assert ph["ecrits"]["taux_emploi_salarie_fr_12m"] == (59.0, "pct")      # la valeur écrite, pas 59,09


def test_cas_courant_moins_de_10_poursuivants_et_accords():
    ph = m.phrases(L(effectif_sortants=31, effectif_poursuivants=1, taux_emploi_salarie_fr_12m=40.0))
    assert ph["phrase"] == "40 % de ceux qui arrêtent leurs études sont en emploi ; 1 sur 32 poursuit."
    ph = m.phrases(L(effectif_sortants=30, effectif_poursuivants=2, taux_emploi_salarie_fr_12m=40.0))
    assert ph["phrase"].endswith("; 2 sur 32 poursuivent.") and ph["ecrits"]["effectif_poursuivants"] == (2, "effectif")


def test_extremes_10_sur_10_et_0_sur_10_dits_en_nombre():
    """Écart 3 (Jarvis, 03/12) : « 10 sur 10 » quand 1 n'a pas poursuivi, « 0 sur 10 » quand 12 ont poursuivi, sont faux
    à lire ; on écrit « p sur N »."""
    assert m.phrases(L(effectif_sortants=1, effectif_poursuivants=40, taux_emploi_salarie_fr_12m=100.0))[
        "phrase"].endswith("; 40 sur 41 poursuivent.")
    assert m.phrases(L(effectif_sortants=300, effectif_poursuivants=12, taux_emploi_salarie_fr_12m=80.0))[
        "phrase"].endswith("; 12 sur 312 poursuivent.")


def test_personne_ne_poursuit():
    ph = m.phrases(L(effectif_sortants=28, effectif_poursuivants=0, taux_emploi_salarie_fr_12m=75.0))
    assert ph["phrase"] == "75 % des diplômés sont en emploi ; aucun ne poursuit ses études."
    assert ph["precision"] == ("Un an après le diplôme, sur 28 diplômés suivis : tous ont arrêté leurs études, dont 21 "
                               "ont un emploi salarié en France.")


def test_tous_poursuivent_et_sous_le_seuil():
    assert m.phrases(L(effectif_sortants=0))["phrase"] == ("Tous les diplômés suivis poursuivent leurs études : il n'y a "
                                                           "donc pas de taux d'emploi.")
    ph = m.phrases(L(effectif_sortants=13))
    assert ph["phrase"] == "Taux d'emploi non publié : seuls 13 diplômés ont arrêté leurs études." and ph["precision"] is None
    assert m.phrases(L(effectif_sortants=1))["phrase"] == "Taux d'emploi non publié : seul 1 diplômé a arrêté ses études."


def test_emploi_nul_et_un_sorti():
    ph = m.phrases(L(effectif_sortants=1, effectif_poursuivants=30, taux_emploi_salarie_fr_12m=0.0))
    assert ph["precision"] == ("Un an après le diplôme, sur 31 diplômés suivis : 1 a arrêté ses études, dont aucun n'a "
                               "d'emploi salarié en France.")


def test_hors_table():
    assert m.phrases(L(dispositif="InserJeunes", effectif_sortants=20, taux_emploi_salarie_fr_12m=50.0)) is None
    assert m.phrases(L()) is None                                 # ligne de salaire seul (rang 2)
    assert m.phrases(L(effectif_sortants=30, taux_emploi_salarie_fr_12m=50.0)) is None   # taux sans poursuivants


def test_perimetre_master_sites_promotions():
    master = L(diplome="MARKETING, VENTE", effectif_sortants=13)
    assert m.perimetre(master, "master", False) == ("Chiffres du master Marketing, vente de l'université de Tours, "
                                                    "toutes spécialités confondues.")
    assert m.perimetre(L(diplome="ZZZ INCONNU"), "master", False).startswith("Chiffres du master ZZZ INCONNU de")
    assert m.perimetre(L(etablissement="Université Claude Bernard - Lyon 1"), "but", True) == (
        "Chiffres de toute l'université Claude Bernard - Lyon 1, tous sites confondus.")
    assert m.perimetre(L(etablissement="Sorbonne Université"), "licence", True) == (
        "Chiffres de l'ensemble de Sorbonne Université, tous sites confondus.")
    assert m.perimetre(L(promotion="2023,2024"), "but", False) == "Chiffres des promotions 2023 et 2024 réunies."
    assert m.perimetre(L(promotion="2023,2024"), "but", True).endswith(
        "tous sites confondus, promotions 2023 et 2024 réunies.")
    assert m.perimetre(L(), "licence", False) is None


@pytest.mark.parametrize("nom,attendu", [
    ("Le Mans Université", "du Mans Université"), ("Aix-Marseille Université", "d'Aix-Marseille Université"),
    ("Institut catholique de Lille", "de l'Institut catholique de Lille"), ("École normale supérieure",
                                                                           "de l'École normale supérieure"),
    ("Facultés libres de l'Ouest", "des Facultés libres de l'Ouest"), ("CY Cergy Paris Université",
                                                                        "de CY Cergy Paris Université"),
    ("Muséum national d'histoire naturelle", "du Muséum national d'histoire naturelle")])
def test_article(nom, attendu):
    assert m._de(nom) == attendu


def test_apprentissage():
    a = m.apprentissage(94, 0, "2025")
    assert a == {"phrase": "94 candidats en recherche d'entreprise : en apprentissage, on n'est admis qu'une fois le "
                           "contrat signé.",
                 "note": "0 proposition d'admission enregistrée sur Parcoursup en 2025 : le contrat signé doit y être "
                         "saisi, et cette saisie est parfois incomplète."}
    assert m.apprentissage(1, 3, "2025") == {"phrase": "1 candidat en recherche d'entreprise : en apprentissage, on n'est "
                                                       "admis qu'une fois le contrat signé.", "note": None}
    assert m.apprentissage(0, 0, "2025") is None


# ── Base servie : cas réels du 01/12 et cas limites ──

@pytest.fixture(scope="module")
def con():
    c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    yield c
    c.close()


@pytest.fixture(scope="module")
def o():
    from src.v2.outils import Outils
    o = Outils(conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_licence_pro()
    o.activer_perimetre()
    return o


def _corps(o, id_: str) -> str:
    ligne = next(lg for lg in o.executer("lire_fiche", {"id": id_}).texte.splitlines()
                 if lg.startswith("- Insertion (InserSup"))
    return ligne.split(") : ", 1)[1]


def _site(con, id_: str) -> dict:
    from src.api import fiches
    return next(f for f in fiches.lire(con, [id_])["fiches"] if f["id"] == id_)


REELS = {
    "psup:2032": ("59 % de ceux qui arrêtent leurs études sont en emploi ; 7 sur 10 poursuivent. Un an après le diplôme, "
                  "sur 141 diplômés suivis : 44 ont arrêté leurs études, dont 26 ont un emploi salarié en France. "
                  "Chiffres de toute l'université Claude Bernard - Lyon 1, tous sites confondus."),          # Théo
    "mm:1801081AVB4N": ("40 % de ceux qui arrêtent leurs études sont en emploi ; 2 sur 32 poursuivent. Un an après le "
                        "diplôme, sur 32 diplômés suivis : 30 ont arrêté leurs études, dont 12 ont un emploi salarié en "
                        "France. Chiffres du master Marketing, vente de l'université de Tours, toutes spécialités "
                        "confondues."),                                                                         # Sarah
    "mm:1201125WYBIH": ("75 % des diplômés sont en emploi ; aucun ne poursuit ses études. Un an après le diplôme, sur 28 "
                        "diplômés suivis : tous ont arrêté leurs études, dont 21 ont un emploi salarié en France. "
                        "Chiffres du master Économie de l'entreprise et des marchés de l'université de Tours, toutes "
                        "spécialités confondues, promotions 2023 et 2024 réunies."),
    "mm:1005301NRFK4": ("Taux d'emploi non publié : seuls 13 diplômés ont arrêté leurs études. Chiffres du master "
                        "Philosophie de l'École des hautes études en sciences sociales, toutes spécialités confondues, "
                        "promotions 2023 et 2024 réunies."),
    "mm:1402045MUZX6": ("Tous les diplômés suivis poursuivent leurs études : il n'y a donc pas de taux d'emploi. Chiffres "
                        "du master Études politiques de l'université Paris Nanterre, toutes spécialités confondues."),
}


@servie
@pytest.mark.parametrize("id_", list(REELS))
def test_cas_reels_mot_pour_mot(o, id_):
    assert _corps(o, id_) == REELS[id_]


@servie
def test_yanis_apprentissage(o, con):
    texte = o.executer("lire_fiche", {"id": "psup_app:46220", "detail": True}).texte
    attendu = ("94 candidats en recherche d'entreprise : en apprentissage, on n'est admis qu'une fois le contrat signé. "
               "0 proposition d'admission enregistrée sur Parcoursup en 2025 : le contrat signé doit y être saisi, et "
               "cette saisie est parfois incomplète.")
    assert attendu in texte and "Candidats en recherche de contrat (données Parcoursup" not in texte
    ap = _site(con, "psup_app:46220")["apprentissage_phrases"]
    assert f"{ap['phrase']} {ap['note']}" == attendu


@servie
def test_hugo_concours_voies_d_ecole(o):
    t = o.executer("suites", {"id": "psup:8974"}).texte
    assert "Concours Commun MINES-PONTS (12 voies d'école ; 579 places pour la MP" in t
    assert "écoles ou voies" not in t and "école ou voie" not in t
    ligne = next(lg for lg in t.splitlines() if lg.startswith("- Regroupements de la page SCEI de la MP"))
    assert ligne.count("une même école peut en avoir plusieurs : options, campus") == 1


# ── Garde : le même texte, à l'octet, pour Claire et pour le site ──

def _ids_par_cas(con) -> list[str]:
    """Un id par cas et par forme de périmètre, tiré de la base (jamais tapé), plus les cas réels."""
    vus, ids = set(), list(REELS)
    for r in con.execute("SELECT i.*, f.type AS type_f FROM insertion_lue i JOIN formation f ON f.id = i.id "
                         "WHERE i.rang = 1 AND i.dispositif = 'InserSup' ORDER BY i.id"):
        lg = dict(r)
        ph = m.pour_ligne(con, lg, lg["type_f"])
        cle = (ph["cas"], lg["type_f"], bool(ph["perimetre"]), "," in str(lg["promotion"]))
        if cle not in vus:
            vus.add(cle)
            ids.append(lg["id"])
    return ids


def egalite_claire_site(o, con, ids) -> list[str]:
    """Les ids dont le texte de Claire et celui du site diffèrent ; liste vide exigée."""
    ecarts = []
    for id_ in ids:
        p = (_site(con, id_).get("insertion") or {}).get("phrases")
        p = p or {}
        site = " ".join(x for x in (p.get("phrase"), p.get("precision"), p.get("perimetre")) if x)
        corps = _corps(o, id_)
        if not site or not (corps == site or corps.startswith(site + " En plus : ")):
            ecarts.append(id_)
    return ecarts


@servie
def test_garde_claire_et_site_meme_texte(o, con):
    ids = _ids_par_cas(con)
    assert len(ids) >= 20                           # une preuve sur zéro élément ne prouve rien (règle 9)
    assert egalite_claire_site(o, con, ids) == []


@servie
def test_garde_levier_phrase_recomposee_fait_rougir(o, con, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiches_phrase_recomposee")
    assert "psup:2032" in egalite_claire_site(o, con, ["psup:2032"])


@servie
def test_garde_levier_avant_fait_rougir(o, con, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "insertion_m1_avant")
    assert egalite_claire_site(o, con, ["psup:2032"]) == ["psup:2032"]
    assert "Que deviennent les 141 diplômés suivis" in o.executer("lire_fiche", {"id": "psup:2032"}).texte


@servie
def test_levier_apprentissage_absent_fait_rougir(o, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "apprentissage_m1_absent")
    assert "en recherche d'entreprise" not in o.executer("lire_fiche", {"id": "psup_app:46220", "detail": True}).texte


# ── Toute la base servie : chaque ligne a sa phrase, comptes de la conception ──

@servie
def test_toute_la_base_comptes_de_la_conception(con):
    """Comptes de CONCEPTION.md (section 2) remesurés le 03/12 sur 06178b961537 : 9 370 lignes InserSup de rang 1, chacune
    dans un cas de la table ; 2 772 « p sur N » = 2 757 lignes à moins de 10 poursuivants (hors p = 0) + 15 extrêmes."""
    cas, formes, perim = {}, {"sur_10": 0, "p_sur_n": 0}, {}
    for r in con.execute("SELECT i.*, f.type AS type_f FROM insertion_lue i JOIN formation f ON f.id = i.id "
                         "WHERE i.rang = 1 AND i.dispositif = 'InserSup'"):
        lg = dict(r)
        ph = m.pour_ligne(con, lg, lg["type_f"])
        assert ph is not None, lg["id"]
        cas[ph["cas"]] = cas.get(ph["cas"], 0) + 1
        if ph["cas"] == "courant":
            formes["sur_10" if " sur 10 poursui" in ph["phrase"] else "p_sur_n"] += 1
        p = ph["perimetre"] or ""
        for k, ok in (("master", "du master" in p), (f"sites_{lg['type_f']}", "tous sites" in p),
                      ("promotions", "réunies" in p),
                      ("promotions_avec_taux", "réunies" in p and lg["taux_emploi_salarie_fr_12m"] is not None)):
            if ok:
                perim[k] = perim.get(k, 0) + 1
    assert cas == {"courant": 8004, "personne_ne_poursuit": 159, "tous_poursuivent": 13, "sous_le_seuil": 1194}
    assert formes == {"sur_10": 5232, "p_sur_n": 2772}
    assert perim == {"master": 6506, "sites_licence": 269, "sites_but": 158, "sites_ecole_ingenieur": 74,
                     "promotions": 3208, "promotions_avec_taux": 2111}


@servie
def test_apprentissage_comptes_de_la_conception(con):
    """4 241 formations à 0 proposition avec des candidats en recherche de contrat (cas_apprentissage.json)."""
    notes = phrases = 0
    for (id_,) in con.execute("SELECT id FROM formation WHERE espace = 'psup_app'"):
        ap = m.apprentissage_de(con, id_)
        phrases += bool(ap)
        notes += bool(ap and ap["note"])
    assert (phrases, notes) == (9493, 4241)


# ── Vérificateur, contrôle « emploi », secours ──

@servie
@pytest.mark.parametrize("id_", list(REELS))
def test_chiffres_ecrits_adosses(o, id_):
    from src.v2 import verificateur as vf
    r = o.executer("lire_fiche", {"id": id_})
    assert vf.verifier(_corps(o, id_), r.valeurs)["non_adosses"] == []


@servie
def test_chiffres_non_declares_rougissent(o):
    """Témoin : sans les valeurs déclarées par M1, les effectifs écrits ne sont plus adossés."""
    from src.v2 import verificateur as vf
    r = o.executer("lire_fiche", {"id": "psup:2032"})
    reste = [v for v in r.valeurs if v["cle"] not in {f"insertion.{k}" for k in
                                                      ("diplomes_suivis", "en_emploi_salarie_fr", "effectif_sortants")}]
    assert vf.verifier(_corps(o, "psup:2032"), reste)["non_adosses"] != []


@servie
def test_controle_emploi_accepte_la_phrase(o):
    from src.v2 import sorties_v3b as S
    assert S.emploi(o.executer("lire_fiche", {"id": "mm:1201125WYBIH"}).texte) == []


@servie
def test_secours_ecrit_la_ligne_m1(o):
    from src.v2.pipeline import _chiffres_du_secours
    r = o.executer("lire_fiche", {"id": "psup:2032"})
    lignes = [lg for lg in _chiffres_du_secours(r.valeurs) if lg.startswith("Insertion")]
    assert lignes == ["Insertion (InserSup, promotion 2024, INFORMATIQUE) : " + REELS["psup:2032"]]


# ── Mesure du choix 10 (docs/verite/m1-phrases/mesure_choix10.py) : distinguer reprise et exemple de la consigne ──

def _mesure():
    import importlib.util
    spec = importlib.util.spec_from_file_location("mesure_choix10", RACINE / "docs/verite/m1-phrases/mesure_choix10.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


THEO = m.phrases(L(effectif_sortants=44, effectif_poursuivants=97, taux_emploi_salarie_fr_12m=59.09))


@pytest.mark.parametrize("texte,attendu", [
    ("Pour ce BUT : **59 % de ceux qui arrêtent leurs études sont en emploi ; 7 sur 10 poursuivent.**",
     {"m1_mot_pour_mot"}),
    ("Parmi ceux qui arrêtent leurs études, 59 % de ceux qui arrêtent leurs études trouvent un emploi, et 7 sur 10 "
     "poursuivent.", {"m1_reprise"}),
    ("6 diplômés sur 10 ont un emploi salarié un an après.", {"consigne_l7"}),
    ("Part des diplômés en emploi salarié en France 12 mois après (promotion 2024) : 59 %", {"consigne_l8"}),
    ("Que deviennent les 141 diplômés : 18 % ont un emploi salarié en France ; 69 % continuent leurs études.",
     {"ancienne", "taux_seul"}),
    ("Le BUT est en alternance, sans chiffre.", set()),
])
def test_mesure_choix10_classe(texte, attendu):
    assert set(_mesure().classer(texte, {"psup:2032": THEO})) == attendu


def test_mesure_choix10_sans_phrase_lue_pas_de_reprise():
    """Une phrase non lue par Claire (absente de la trace) ne compte pas comme reprise : la preuve porte sur la trace."""
    c = _mesure().classer(THEO["phrase"], {})
    assert "m1_mot_pour_mot" not in c and "m1_reprise" not in c


# ── Bloc national de la mention (Jarvis 03/12 : la même fabrique, « partout ») ──

def test_effectif_milliers_espace_ordinaire():
    """« 2 411 » (Jarvis 03/12), espace ordinaire : le vérificateur lit 2 411 ; avec une espace insécable ou fine, il lit
    411 (mesure du 03/12). Témoin : la même phrase avec U+00A0 n'est plus lue comme 2 411."""
    from src.v2 import verificateur as vf
    assert m.effectif(2411) == "2 411" and m.effectif(141) == "141" and m.effectif(1000000) == "1 000 000"
    t = "Un an après le diplôme, sur 2 411 diplômés suivis : 676 ont arrêté leurs études."
    assert 2411.0 in [c.value for c in vf.chiffres(t)]
    assert 2411.0 not in [c.value for c in vf.chiffres(t.replace("2 411", "2 411"))]


NATIONAL_THEO = ("- Chiffre national de la mention, pas celui de cette formation (InserSup, promotion 2024, S2) : 59 % de "
                 "ceux qui arrêtent leurs études sont en emploi ; 7 sur 10 poursuivent. Un an après le diplôme, sur "
                 "2 411 diplômés suivis : 676 ont arrêté leurs études, dont 397 ont un emploi salarié en France. "
                 "Chiffres du BUT INFORMATIQUE, France entière (37 établissements).")


def _ligne_nationale(o, id_: str, detail: bool = False) -> str:
    return next(lg for lg in o.executer("lire_fiche", {"id": id_, "detail": detail}).texte.splitlines()
                if lg.startswith("- Chiffre national de la mention"))


@servie
def test_national_theo_mot_pour_mot(o):
    assert _ligne_nationale(o, "psup:2032") == NATIONAL_THEO
    assert "de cette mention en France" not in o.executer("lire_fiche", {"id": "psup:2032"}).texte


@servie
def test_national_levier_avant_fait_rougir(o, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "national_m1_avant")
    assert "Que deviennent les 2411 diplômés suivis de cette mention en France" in _ligne_nationale(o, "psup:2032")


@servie
def test_national_libelles_de_mention(o):
    assert _ligne_nationale(o, "mm:1801081AVB4N").endswith(
        "Chiffres du master Marketing, vente, France entière (37 établissements).")


def _nationaux(con) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in con.execute("SELECT id, champ, valeur_num, millesime FROM valeur_lue WHERE statut = 'disponible' AND "
                         "champ IN (?, ?, ?)", m.NATIONAL):
        out.setdefault(r["id"], {})[r["champ"]] = (r["valeur_num"], r["millesime"])
    return out


@servie
def test_national_toute_la_base(con):
    """Mesure du 03/12 sur 06178b961537 : 9 594 fiches portent les trois valeurs nationales, toutes dans le cas courant ;
    libellé Onisep pour 6 133 masters sur 6 632 et 2 005 licences sur 2 005, nom de la source pour les 957 BUT."""
    nat = _nationaux(con)
    cas, perim = {}, {"master_propre": 0, "master_source": 0, "licence_propre": 0, "but": 0}
    for id_, v in nat.items():
        ph = m.national(con, id_, v)
        assert ph is not None and ph["perimetre"].startswith("Chiffres ") and "France entière" in ph["perimetre"], id_
        cas[ph["cas"]] = cas.get(ph["cas"], 0) + 1
        p = ph["perimetre"]
        if p.startswith("Chiffres du BUT "):
            perim["but"] += 1
        elif p.startswith("Chiffres de la licence "):
            perim["licence_propre"] += not p.split("licence ", 1)[1][:2].isupper()
        elif p.startswith("Chiffres du master "):
            perim["master_propre" if not p.split("master ", 1)[1][:2].isupper() else "master_source"] += 1
    assert len(nat) == 9594 and cas == {"courant": 9594}
    assert perim == {"master_propre": 6133, "master_source": 499, "licence_propre": 2005, "but": 957}


@servie
def test_national_identique_a_l_etablissement_reste_distinguable(o, con):
    """78 fiches (mesure du 03/12) : la phrase nationale et celle de l'établissement sont identiques, arrondis compris
    (Théo : 58,73 % contre 59,09 %, 1 735 sur 2 411 contre 97 sur 141). Les deux lignes restent distinguables : en-tête
    « pas celui de cette formation », précision et périmètre différents."""
    nat, memes = _nationaux(con), []
    for r in con.execute("SELECT i.*, f.type AS type_f FROM insertion_lue i JOIN formation f ON f.id = i.id "
                         "WHERE i.rang = 1 AND i.dispositif = 'InserSup' ORDER BY i.id"):
        if r["id"] in nat:
            pe, pn = m.pour_ligne(con, dict(r), r["type_f"]), m.national(con, r["id"], nat[r["id"]])
            if pe and pn and pe["phrase"] == pn["phrase"]:
                memes.append(r["id"])
                assert pe["precision"] != pn["precision"] and pe["perimetre"] != pn["perimetre"], r["id"]
                assert "France entière" in pn["perimetre"] and "France entière" not in (pe["perimetre"] or "")
    assert len(memes) == 78 and "psup:2032" in memes
    lignes = o.executer("lire_fiche", {"id": "psup:2032"}).texte.splitlines()
    nationale = next(lg for lg in lignes if lg.startswith("- Chiffre national"))
    etab = next(lg for lg in lignes if lg.startswith("- Insertion (InserSup"))
    assert "pas celui de cette formation" in nationale and "France entière" in nationale and "France entière" not in etab


@servie
def test_national_chiffres_adosses_et_secours(o):
    from src.v2 import verificateur as vf
    from src.v2.pipeline import _chiffres_du_secours
    r = o.executer("lire_fiche", {"id": "psup:2032"})
    corps = NATIONAL_THEO.split(") : ", 1)[1]
    assert vf.verifier(corps, r.valeurs)["non_adosses"] == []
    assert all(v["portee"] == "nationale" for v in r.valeurs if v["cle"].startswith("insertion_nationale"))
    secours = [lg for lg in _chiffres_du_secours(r.valeurs) if "national" in lg.lower()]
    assert secours == ["Chiffre national de la mention, pas celui de cette formation (InserSup, promotion 2024) : " + corps]
