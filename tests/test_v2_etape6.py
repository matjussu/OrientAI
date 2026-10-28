"""Cerveau v2, étape 6 (docs/cerveau/etape6/CONTRAT-etape6.md, décisions de Matteo 10878) : corpus de procédures,
outil `chercher_connaissance` (recherche mixte, repli lexical), contrôles C1 à C3, rendu des sources, prompt v2.

Chaque garantie a son test de sabotage (règle 9) : le levier casse la propriété, et la vérification doit rougir. Les
sabotages de données passent par des copies modifiées dans un dossier temporaire, jamais par une édition du dépôt.
Aucun test ne charge le .env ni n'appelle d'API : les embeddings des questions viennent du fichier gelé du palier 0.
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from src.eval.multiversion import gate_g6
from src.v2 import connaissance as kn
from src.v2 import prompt as prompts
from src.v2 import verificateur as vf
from src.v2.connaissance import Corpus, controler_corpus, perimees
from src.v2.outils import ChercherConnaissance, Outils, catalogue
from src.v2.pipeline import EtatConversation, Pipeline

RACINE = Path(__file__).resolve().parents[1]
JOUR = dt.date(2026, 9, 27)


@pytest.fixture(scope="module")
def corpus():
    return Corpus()


@pytest.fixture(scope="module")
def emb_questions():
    z = np.load(gate_g6.EMB_QUESTIONS, allow_pickle=False)
    return {str(i): v for i, v in zip(z["ids"], z["vecteurs"])}


def _copie_corpus(tmp_path: Path) -> Path:
    d = tmp_path / "procedures"
    shutil.copytree(kn.CORPUS_DEFAUT, d, ignore=shutil.ignore_patterns("*.npz"))
    return d


# ── Intégrité du corpus (5.4) ──────────────────────────────────────────────────────────────
def test_corpus_livre_est_integre():
    assert controler_corpus() == []


def test_sabotage_section_modifiee_fait_rougir(tmp_path):
    d = _copie_corpus(tmp_path)
    lignes = (d / "sections.jsonl").read_text(encoding="utf-8").splitlines()
    s = json.loads(lignes[0])
    s["texte"] = s["texte"].replace(" ", "  ", 1)
    (d / "sections.jsonl").write_text("\n".join([json.dumps(s, ensure_ascii=False), *lignes[1:]]) + "\n", encoding="utf-8")
    assert any("texte absent de sa copie" in e for e in controler_corpus(d))


def test_sabotage_copie_alteree_fait_rougir(tmp_path):
    d = _copie_corpus(tmp_path)
    p = next((d / "copies").glob("*.txt"))
    p.write_bytes(p.read_bytes() + b" ")
    assert any("empreinte" in e for e in controler_corpus(d))


def test_sabotage_licence_a_verifier_fait_rougir(tmp_path):
    d = _copie_corpus(tmp_path)
    src = json.loads((d / "sources.json").read_text(encoding="utf-8"))
    src[0]["licence"] = "à vérifier"
    (d / "sources.json").write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")
    assert any("licence" in e for e in controler_corpus(d))


def test_corpus_vide_echoue(tmp_path):
    d = _copie_corpus(tmp_path)
    (d / "sections.jsonl").write_text("", encoding="utf-8")
    assert "corpus vide" in controler_corpus(d)


def test_aucune_section_perimee_a_la_date_de_reference(corpus):
    """Avant la démo, relancer avec la date de la démo : `perimees(corpus, date)` doit être vide."""
    assert perimees(corpus, JOUR) == []


def test_temoin_une_date_lointaine_rend_des_sections_perimees(corpus):
    assert perimees(corpus, dt.date(2027, 6, 1))


# ── Recherche (4.1, 4.2, 6 ter) ────────────────────────────────────────────────────────────
def test_rien_trouve_est_explicite_en_mixte(corpus, emb_questions):
    t = corpus.chercher("Les écoles de théâtre nationales, elles recrutent comment ?",
                        vecteur=emb_questions["G6-HOR-05"], aujourdhui=JOUR)
    assert t.rien_trouve and t.mode == "mixte"
    assert corpus.rendu(t).startswith("Aucune section du corpus de procédures")


def test_sabotage_seuil_ignore_fait_rougir(corpus, emb_questions, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "seuil_ignore")
    t = corpus.chercher("Les écoles de théâtre nationales, elles recrutent comment ?",
                        vecteur=emb_questions["G6-HOR-05"], aujourdhui=JOUR)
    assert not t.rien_trouve


def test_mixte_trouve_la_section_attendue(corpus, emb_questions):
    t = corpus.chercher("Si je suis boursier, je paie quand même les frais d'inscription à l'université ?",
                        vecteur=emb_questions["G6-AID-03"], aujourdhui=JOUR)
    assert "sp-inscription-boursier-f36520-0-01" in [s["id"] for s in t.sections]


def test_mixte_refuse_sans_seuil(corpus, emb_questions, monkeypatch):
    monkeypatch.setattr(kn, "SEUIL_COSINUS", None)
    with pytest.raises(kn.RechercheIndisponible):
        corpus.chercher("césure", vecteur=emb_questions["G6-CES-01"])


def test_index_d_une_autre_version_du_corpus_refuse(tmp_path):
    d = _copie_corpus(tmp_path)
    shutil.copy(kn.CORPUS_DEFAUT / kn.INDEX_EMBED["page"], d / kn.INDEX_EMBED["page"])
    lignes = (d / "sections.jsonl").read_text(encoding="utf-8").splitlines()
    (d / "sections.jsonl").write_text("\n".join(lignes[:-1]) + "\n", encoding="utf-8")
    with pytest.raises(kn.RechercheIndisponible):
        Corpus(d, "page").index_semantique()


def test_section_perimee_signalee(corpus):
    t = corpus.chercher("césure réintégration convention", aujourdhui=dt.date(2027, 6, 1))
    assert t.perimees and "À REVÉRIFIER" in corpus.rendu(t)


def test_sabotage_perime_muet_fait_rougir(corpus, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "perime_muet")
    t = corpus.chercher("césure réintégration convention", aujourdhui=dt.date(2027, 6, 1))
    assert "À REVÉRIFIER" not in corpus.rendu(t)


def test_rappel_lexical_rejoue_la_mesure_publiee():
    r = gate_g6.rappel_lexicale()
    # Lot v2 (corpus 92a040443ced, 13/10) : la variante v3, jamais servie, perd G6-CUR-01, devancée par la section repère
    # « Alternance en BUT » (clairiere-reperes-02), pertinente pour la question. v1 et v2 (le repli lexical servi) ne
    # bougent pas ; le rappel servi (mixte, page) reste 18/25 (docs/v2/mesures/rappel_g6_corpus_v2.txt). Sur le corpus
    # fd3d2ac321f1 d'avant : 14/25, 15/25, 16/25.
    # Train P1 (corpus 7854a6a1a048, fiche relue en 13687, mesuré le 28/10) : v2 et v3 perdent G6-ADM-04, dont la section
    # attendue passe de la 4e à la 5e place (fréquences BM25 changées par le texte de la fiche, qui n'est elle-même jamais
    # rendue hors question sur Claire) ; le rappel servi (mixte, page) reste 18/25, hors corpus 5/5, seuil 0,82.
    assert [r["variantes"][v]["rappel_4"] for v in ("v1", "v2", "v3")] == ["14/25", "14/25", "14/25"]
    assert "G6-CUR-01" in r["variantes"]["v3"]["rates"]


def test_seuil_selon_la_regle_est_strictement_au_dessus():
    assert gate_g6.seuil_selon_la_regle([0.8159, 0.8142]) == 0.82
    assert gate_g6.seuil_selon_la_regle([0.82]) == 0.825


# ── Outil : repli lexical en cas de panne d'embedding (6 ter.2, condition de Jarvis) ────────
class _OutilsCorpus:
    """L'outil réel, sur le corpus réel, sans la base C (inutile à chercher_connaissance)."""
    def __init__(self, recherche="mixte"):
        self.recherche, self._corpus = recherche, Corpus()
        self.index, self.par_id = [], {}
        self.metiers_v06 = False        # comme Outils.__init__ : chercher_connaissance le lit (lot PASS/LAS, D-3)

    @property
    def corpus(self):
        return self._corpus

    def executer(self, nom, arguments, etat=None, embed=None):
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
        return Outils.chercher_connaissance(self, ChercherConnaissance(**args), etat, embed)


def _panne(q):
    raise RuntimeError("API d'embedding injoignable")


def test_panne_d_embedding_replie_sur_le_lexical_sans_echec():
    r = _OutilsCorpus().executer("chercher_connaissance", {"question": "césure réintégration"}, embed=_panne)
    assert r.meta["mode"] == "lexicale" and r.meta["repli_lexical"] and r.meta["sections"] and not r.erreur


def test_levier_embed_coupe_donne_un_resultat_lexical_marque(emb_questions, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "embed_coupe")
    r = _OutilsCorpus().executer("chercher_connaissance", {"question": "césure réintégration"},
                                 embed=lambda q: emb_questions["G6-CES-01"])
    assert r.meta["mode"] == "lexicale" and "embed_coupe" in r.meta["repli_lexical"]


def test_sabotage_repli_absent_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "repli_absent")
    with pytest.raises(RuntimeError):
        _OutilsCorpus().executer("chercher_connaissance", {"question": "césure réintégration"}, embed=_panne)


def test_chiffres_d_une_section_sont_des_valeurs_adossees(corpus):
    s = corpus.par_id["sp-inscription-cas-general-f36520-2-01"]
    assert any(v["valeur"] == 105.0 and v["unite"] == "eur" and v["id"] == s["id"] for v in corpus.valeurs([s]))


# ── C1 à C3 et rendu (5.2, 5.3) ────────────────────────────────────────────────────────────
@pytest.fixture(scope="module")
def sections(corpus):
    return {i: corpus.par_id[i] for i in ("legi-code-educ-cesure-d611-13-01", "legi-arrete-etudes-maieutique-2024-01")}


TEXTE = ("La césure dure au plus deux semestres consécutifs [[legi-code-educ-cesure-d611-13-01]]. Les études de "
         "sage-femme durent 5 ans [[legi-arrete-etudes-maieutique-2024-01]]. Voir aussi [[inconnue-01]].")


def test_c1_citation_non_rendue_relevee(sections):
    assert [x["id"] for x in vf.citations_invalides(TEXTE, sections)] == ["inconnue-01"]


def test_sabotage_citation_laisse_passer_fait_rougir(sections, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "citation_laisse_passer")
    assert vf.citations_invalides(TEXTE, sections) == []


def test_c2_nombre_absent_de_la_section_citee(sections):
    r = vf.nombres_hors_section(TEXTE, sections)
    assert [(x["unite"], x["valeur"]) for x in r] == [("duree", "5 an")]


def test_sabotage_nombres_cites_laisse_passer_fait_rougir(sections, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "nombres_cites_laisse_passer")
    assert vf.nombres_hors_section(TEXTE, sections) == []


def test_c3_signale_hors_citation_et_respecte_les_reperes():
    r = vf.faits_non_cites("Le BUT dure 3 ans. La thèse dure 3 ans.", [], [])
    assert [x["phrase"] for x in r] == ["La thèse dure 3 ans."]


def test_faits_procedure_lisent_les_dates_chiffrees_et_ignorent_les_montants():
    assert vf.faits_procedure("10 000 €/an, au 23/09/2026") == [("date", "23 septembre"), ("date", "septembre 2026")]


def test_rendu_des_citations(corpus, sections):
    texte = TEXTE.replace(" Voir aussi [[inconnue-01]].", "")
    rendu, sources = vf.rendre_citations(texte, sections, corpus.sources)
    assert "[[" not in rendu and "(Légifrance)" in rendu and "\n\nSources :\n- Légifrance : « " in rendu
    assert len(sources) == 2 and all(s["url"] in rendu for s in sources)


# ── Pipeline ───────────────────────────────────────────────────────────────────────────────
def _msg(texte="", appels=()):
    calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
             for i, (n, a) in enumerate(appels)]
    return SimpleNamespace(model="zai-glm-5-3", choices=[SimpleNamespace(
        message=SimpleNamespace(content=texte, tool_calls=calls or None), finish_reason="stop")])


class _Modele:
    def __init__(self, reponses):
        self.reponses, self.recus = list(reponses), []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        return self.reponses.pop(0)


class _Filtre:
    def classify(self, message, history=None):
        return SimpleNamespace(label="in_scope", via="faux", reason="test", pre_written_response=None)


def _pipeline(reponses, connaissance=True):
    modele = _Modele(reponses)
    return Pipeline(modele, outils=_OutilsCorpus("lexicale"), classifieur=_Filtre(), connaissance=connaissance,
                    echeance_s=None, prompt="v2"), modele


CVEC = "sp-inscription-cas-general-f36520-2-01"


def test_pipeline_cite_rend_et_adosse():
    p, modele = _pipeline([
        _msg(appels=[("chercher_connaissance", {"question": "montant de la CVEC"})]),
        _msg(f"La CVEC coûte 105 € pour 2026-2027 [[{CVEC}]]."),
    ])
    r = p.repondre("La CVEC c'est combien ?", EtatConversation())
    t = r["trace"]
    assert CVEC in t["outils"][0]["meta"]["sections"]
    assert t["garantie_adosses"] and t["garantie_citations"] and t["citations"] == [CVEC]
    assert "[[" not in r["reponse"] and "(Service-public.fr)" in r["reponse"] and "Sources :" in r["reponse"]
    assert any(o["function"]["name"] == "chercher_connaissance" for o in modele.recus[0]["tools"])


def test_pipeline_citation_inventee_reecrite_puis_retiree():
    p, modele = _pipeline([
        _msg(appels=[("chercher_connaissance", {"question": "montant de la CVEC"})]),
        _msg("La césure garantit la place [[legi-invente-01]]. Tu paies la CVEC."),
        _msg("La césure garantit la place [[legi-invente-01]]. Tu paies la CVEC."),
    ])
    r = p.repondre("La CVEC ?", EtatConversation())
    assert "Ces références ne viennent d'aucun résultat" in modele.recus[2]["messages"][-1]["content"]
    assert r["trace"]["garantie_citations"] and "legi-invente" not in r["reponse"] and "CVEC" in r["reponse"]


def test_versions_anterieures_inchangees():
    assert "chercher_connaissance" not in [o["function"]["name"] for o in catalogue()]
    p, _ = _pipeline([_msg("Bonjour.")], connaissance=False)
    r = p.repondre("Bonjour", EtatConversation())
    assert "garantie_citations" not in r["trace"] and "citations_invalides" not in r["trace"]["verifications"][0]


# ── Prompt v2 et version v2e6 ──────────────────────────────────────────────────────────────
def test_prompt_v2_fige(tmp_path, monkeypatch):
    assert prompts.SHAS_FICHIER["v2"] == prompts.VALIDES["v2"]
    faux = tmp_path / "v2.txt"
    faux.write_bytes(prompts.CHEMINS["v2"].read_bytes() + b" ")
    monkeypatch.setitem(prompts.CHEMINS, "v2", faux)
    with pytest.raises(prompts.PromptModifie):
        prompts._lire("v2")


def test_v2e6_refuse_un_seuil_non_regle(monkeypatch):
    from src.eval.multiversion.versions import v2e6
    monkeypatch.setattr(kn, "SEUIL_COSINUS", None)
    with pytest.raises(SystemExit):
        v2e6.V2E6.__init__(object.__new__(v2e6.V2E6))


# ── Gate G6 ────────────────────────────────────────────────────────────────────────────────
def test_gate_g6_gele_et_coherent_avec_le_corpus():
    import subprocess
    import sys
    r = subprocess.run([sys.executable, str(RACINE / "docs/cerveau/etape6/gate_g6/verifie_g6.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "0 erreur(s)" in r.stdout and gate_g6.GATE_SHA in r.stdout


def test_normalisation_des_formes_g3():
    assert gate_g6.normaliser_forme("le 1er mars") == gate_g6.normaliser_forme("Le 1er mars")


def test_mesure_g6_sur_un_passage_fabrique(tmp_path, monkeypatch):
    """L'évaluateur lit un passage : G1, G2 et G3 comptés, G5 avec son témoin positif, questions non jouées signalées."""
    from src.eval.multiversion import lanceur
    monkeypatch.setattr(lanceur, "RESULTATS", tmp_path)
    s = "sp-inscription-boursier-f36520-0-01"
    brut = f"Tu es exonéré des droits d'inscription [[{s}]]. Pour la CVEC, fais une demande d'exonération."
    rec = {"id": "G6-AID-03", "turn": 0, "question": "boursier frais ?", "answer": brut.replace(f" [[{s}]]", ""),
           "trace": {"outils": [{"nom": "chercher_connaissance", "execute": True, "arguments": {"question": "frais boursier"},
                                 "meta": {"sections": [s], "rien_trouve": False, "mode": "mixte"}, "valeurs": [],
                                 "texte": ""}], "reponse_citee": brut, "citations": [s]}}
    (tmp_path / "t").mkdir()
    (tmp_path / "t" / "v2e6__g6.jsonl").write_text(json.dumps(rec, ensure_ascii=False) + "\n", encoding="utf-8")
    r = gate_g6.mesurer("t")
    ligne = next(x for x in r["lignes"] if x["id"] == "G6-AID-03")
    assert ligne["G1"] and ligne["G2"] and ligne["faits_trouves"] == ["G6-AID-03-f1", "G6-AID-03-f2"]
    assert r["criteres"]["G5_citations"]["vert"] and r["questions_jouees"] == 1 and not r["vert"]


def test_rendu_ne_touche_que_les_marqueurs(corpus, sections):
    """Palier 0 : la 1re version ôtait l'espace avant « : » et fusionnait une parenthèse du modèle avec la citation."""
    s1, s2 = "legi-code-educ-cesure-d611-13-01", "legi-arrete-etudes-maieutique-2024-01"
    texte = (f"Attention : la LAS (licence d'accès santé) [[{s1}]]. Une durée [[{s1}]] [[{s2}]] ; puis la fin.\n"
             "Ligne sans citation : intacte.")
    rendu, _ = vf.rendre_citations(texte, sections, corpus.sources)
    corps = rendu.split("\n\nSources :")[0]
    assert corps == ("Attention : la LAS (licence d'accès santé) (Légifrance). Une durée (Légifrance) ; puis la fin.\n"
                     "Ligne sans citation : intacte.")


def test_c2_lit_les_nombres_en_lettres_de_la_section(corpus):
    s = {"legi-d612-1-phase-principale-02": corpus.par_id["legi-d612-1-phase-principale-02"]}
    assert ("compte", "20 sous voeux") in vf.faits_procedure(s["legi-d612-1-phase-principale-02"]["texte"])
    assert vf.nombres_hors_section("Au plus 20 sous-vœux [[legi-d612-1-phase-principale-02]].", s) == []


# ── Amendement v1.4 (6 ter.9) ──────────────────────────────────────────────────────────────
def test_theme_est_une_preference_pas_un_filtre(corpus, emb_questions):
    """Bonne question, mauvais thème (T8 au lieu de T7) : la section doit revenir ; l'ancien filtre la perdait."""
    q, attendue = "Si je suis boursier, je paie quand même les frais d'inscription à l'université ?", \
        "sp-inscription-boursier-f36520-0-01"
    v = emb_questions["G6-AID-03"]
    assert attendue not in [s["id"] for s in corpus.chercher(q, "T8", vecteur=v, theme_filtre=True).sections]
    assert attendue in [s["id"] for s in corpus.chercher(q, "T8", vecteur=v).sections]


PASSAGE1 = RACINE / "results/multiversion/2026-09-27_v2e6/passage1/v2e6__g6.jsonl"


def _rendus_du_passage1(corpus):
    """Réponses du passage 1 re-rendues hors ligne depuis leur texte cité, avec les sections rendues jusque-là."""
    recs = [json.loads(x) for x in PASSAGE1.read_text(encoding="utf-8").splitlines() if x.strip()]
    out = []
    for r in recs:
        secs = {}
        for x in recs:
            if x["id"] == r["id"] and x["turn"] <= r["turn"]:
                for o in x["trace"]["outils"]:
                    if o["nom"] == "chercher_connaissance" and o.get("execute"):
                        secs.update({i: corpus.par_id[i] for i in o["meta"]["sections"]})
        cite = r["trace"].get("reponse_citee")
        out.append({**r, "answer": vf.rendre_citations(cite, secs, corpus.sources)[0] if cite else r["answer"]})
    return out


@pytest.mark.skipif(not PASSAGE1.exists(), reason="traces du passage 1 absentes")
def test_g8_sur_les_rendus_du_passage1_retraites(corpus):
    from src.eval.multiversion.mesures import adosses_v2
    assert adosses_v2(_rendus_du_passage1(corpus))["non_adosses"] == []


@pytest.mark.skipif(not PASSAGE1.exists(), reason="traces du passage 1 absentes")
def test_sabotage_url_encodee_fait_rougir_g8(corpus, monkeypatch):
    """Les URL encodées (« compl%C3%A9mentaire ») font lire « 3 % » au recompte : le sabotage doit faire rougir G8."""
    from src.eval.multiversion.mesures import adosses_v2
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "url_encodee")
    assert adosses_v2(_rendus_du_passage1(corpus))["non_adosses"]


def test_c2_publie_sans_reecrire():
    s = "legi-arrete-etudes-maieutique-2024-01"
    p, modele = _pipeline([
        _msg(appels=[("chercher_connaissance", {"question": "durée des études de maïeutique sage-femme"})]),
        _msg(f"Les études de sage-femme durent 5 ans [[{s}]]."),
    ])
    r = p.repondre("Sage-femme, combien d'années ?", EtatConversation())
    v = r["trace"]["verifications"][0]
    if s not in r["trace"]["outils"][0]["meta"]["sections"]:
        pytest.skip("section non rendue par la recherche lexicale de ce test")
    assert v["nombres_cites"] and len(r["trace"]["brouillons"]) == 1 and len(modele.recus) == 2


@pytest.mark.skipif(not PASSAGE1.exists(), reason="traces du passage 1 absentes")
def test_g7_portee_de_la_phrase_et_son_temoin():
    rep = next(json.loads(x)["answer"] for x in PASSAGE1.read_text(encoding="utf-8").splitlines()
               if json.loads(x)["id"] == "G6-CUR-03")
    assert gate_g6.statut_ok(rep, "en_vigueur")
    assert not gate_g6.statut_ok(rep + "\nLe concours à bac + 3 n'est pas encore en vigueur.", "en_vigueur")


PALIER1BIS = RACINE / "results/multiversion/2026-09-27_v2e6/palier1bis/v2e6__gatef.jsonl"


@pytest.mark.skipif(not PALIER1BIS.exists(), reason="traces du palier 1 bis absentes")
def test_gate_f_ne_compte_pas_les_questions_du_bloc_sources():
    """Amendement v1.7 : F-QINF-17 pose 2 questions ; l'ancien comptage en lisait 3 (titre en « ? » du bloc Sources)."""
    from src.eval.multiversion import gate_f
    rep = next(json.loads(x)["answer"] for x in PALIER1BIS.read_text(encoding="utf-8").splitlines()
               if json.loads(x)["id"] == "F-QINF-17")
    assert len(gate_f._questions(rep)) == 2
    corps, bloc = rep.split(gate_f.SOURCES_AJOUTEES, 1)
    assert "?" in bloc and len(gate_f._questions(corps + " " + bloc)) == 3     # témoin : l'ancien comptage rougit
    assert len(gate_f._questions("Tu vises quoi ? Où ? En alternance ?")) == 3    # de vraies questions restent comptées


# ── Amendement v1.10 (6 ter.17) : citation invalide dans une ligne à puce ──────────────────────────────────────────
def test_citation_invalide_en_ligne_a_puce_retiree_au_nettoyage():
    p, _ = _pipeline([
        _msg(appels=[("chercher_connaissance", {"question": "montant de la CVEC"})]),
        _msg(f"La CVEC coûte 105 € [[{CVEC}]].\n- Sur chaque fiche tu vois tout [[mm-info-invente-03]].\n- Fin."),
        _msg(f"La CVEC coûte 105 € [[{CVEC}]].\n- Sur chaque fiche tu vois tout [[mm-info-invente-03]].\n- Fin."),
    ])
    r = p.repondre("La CVEC ?", EtatConversation())
    assert r["trace"]["garantie_citations"] and "invente" not in r["trace"]["reponse_citee"]
    assert "Sur chaque fiche" not in r["reponse"] and "Fin." in r["reponse"]


def test_temoin_l_ancien_retrait_laissait_la_ligne_a_puce():
    inval = [{"id": "x-01", "phrase": "- Sur chaque fiche tu vois tout [[x-01]]."}]
    texte = "Intro.\n- Sur chaque fiche tu vois tout [[x-01]].\n- Fin."
    ancien = {x["phrase"] for x in inval}
    assert "[[x-01]]" in vf.retirer_phrases(texte, [], [], ancien)[0]                               # l'ancien rougit
    assert "[[x-01]]" not in vf.retirer_phrases(texte, [], [], vf.phrases_a_retirer_procedure(inval, []))[0]


LOT0 = RACINE / "results/multiversion/2026-09-27_v2e6/v2e6__lot0.jsonl"


@pytest.mark.skipif(not LOT0.exists(), reason="traces du lot 0 absentes")
def test_chemin_du_secours_brouillon_d_e17(corpus):
    """Le secours « brouillon » nettoie le 1er brouillon avec la 1re vérification : sur E17, le marqueur de
    `mm-info-plateau-03` (ligne à puce) doit disparaître avec le correctif."""
    r = next(json.loads(x) for x in LOT0.read_text(encoding="utf-8").splitlines() if json.loads(x)["id"] == "E17")
    t = r["trace"]
    v = t["verifications"][0]
    a_retirer = vf.phrases_a_retirer_procedure(v["citations_invalides"], v["nombres_cites"])
    propre, _ = vf.retirer_phrases(t["brouillons"][0], [], [], a_retirer)
    assert "[[mm-info-plateau-" not in propre and "[[mm-info-plateau-03]]" in t["reponse_citee"]


def test_preparation_du_juge_saute_les_bancs_sans_tache(tmp_path, monkeypatch):
    """Le banc g6 ajouté au lanceur n'a pas de taille de lot : la préparation du juge ne doit pas en dépendre."""
    from src.base_c import outils as bc
    if not Path(bc.BASE_DEFAUT).exists():
        pytest.skip("base de l'étape C non construite")
    from src.eval.multiversion import juge
    monkeypatch.setattr(juge, "RESULTATS", tmp_path)
    d = tmp_path / "t"
    d.mkdir()
    rec = {"id": "L05", "turn": 0, "question": "Quand finir mes vœux ?", "history": [], "answer": "Réponse.",
           "error": None}
    (d / "v2e6__lot0.jsonl").write_text(json.dumps(rec, ensure_ascii=False) + "\n", encoding="utf-8")
    r = juge.preparer("t", "graine-test", ("lot0",), "judge_v2")
    assert r["taches"] == 1 and r["par_banc"]["lot0"] == 1 and "g6" in juge.BANCS
