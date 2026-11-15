"""Le corpus de procédures et sa recherche (CONTRAT-etape6, sections 3 et 4 ; décisions de Matteo 10878).

Corpus : `data/procedures/` tel que livré par Jarvis le 27/09 (91 sources, 306 sections, extraits mot pour mot des pages
officielles, copies des pages, licences réutilisables). Rien n'y est réécrit ici : ce module lit, indexe et rend.

Recherche lexicale : SQLite FTS5 en mémoire, classement BM25 (intertitre pondéré 2, texte 1), texte et requête passés
par `outils.normaliser` (minuscules, sans accents, « œ » en « oe »), termes racinisés par une liste courte de suffixes
(« réorienter » et « réorientation » donnent « reorient »), cherchés par préfixe.

Règle de bascule (section 4.2) jouée hors ligne le 27/09 : rappel à 4 de la recherche lexicale sur les 25 questions
« corpus » et « statut » du gate G6, question de l'élève comme requête : 14/25, 15/25 et 16/25 pour les trois variantes
essayées (celle de ce module est la deuxième), sous le seuil de 90 %. D'où le mode mixte : fusion des rangs (RRF,
k = 60) du lexical et de `mistral-embed-2312` (cosinus sur un index pré-calculé,
`data/procedures/embeddings-mistral-embed-2312.npz`, lié à l'empreinte de `sections.jsonl`).

« Rien trouvé » : en lexical, une section n'est gardée que si elle contient au moins 2 termes de la requête (1 si la
requête n'en a qu'un) ; en mixte, seulement si son cosinus atteint `SEUIL_COSINUS` (amendement v1.2, 6 ter.2 : le
lexical classe, il ne décide pas), seuil réglé sur le gate G6 par une règle écrite avant la mesure, jamais sur les
bancs. Tant que ce seuil n'est pas réglé, le mode mixte refuse de chercher. 4 sections au plus par appel.

Section périmée : `date_reverification` dépassée à la date du jour (ou à `aujourdhui`) ; rendue avec « À REVÉRIFIER ».

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_V2 :
- `seuil_ignore` : le seuil de « rien trouvé » n'est plus appliqué ;
- `perime_muet` : une section périmée n'est plus signalée ;
- `embed_coupe` : l'API d'embedding est simulée en panne (l'outil doit rendre un résultat lexical, marqué) ;
- `repli_absent` : le repli lexical est supprimé (une panne d'embedding fait alors échouer l'outil).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import sqlite3
import sys
from dataclasses import dataclass, field
from pathlib import Path

from src.v2.verificateur import chiffres

RACINE = Path(__file__).resolve().parents[2]
CORPUS_DEFAUT = RACINE / "data/procedures"
MODELE_EMBED = "mistral-embed-2312"
# Deux configurations de l'index sémantique (amendement v1.3, 6 ter.4) : « section » = intertitre + texte ;
# « page » = titre de la page + intertitre + texte. Celle qui est servie est `CONFIG_INDEX`, choisie par la règle écrite.
INDEX_EMBED = {"section": f"embeddings-{MODELE_EMBED}.npz", "page": f"embeddings-{MODELE_EMBED}-page.npz"}
# Choix de la règle 6 ter.4 (27/09) : « page » 18/25 contre « section » 17/25 au rappel à 4 des phrases d'élève du G6.
CONFIG_INDEX = "page"
MAX_SECTIONS = 4
RRF_K = 60
CANDIDATS_SEMANTIQUES = 30
# Règle 6 ter.2, recalculée pour la configuration « page » (6 ter.5) : meilleurs cosinus hors corpus du G6 0,8159,
# 0,8142, 0,8088, 0,8058, 0,8117 ; plus petite valeur de la grille de 0,005 strictement au-dessus : 0,82.
# (`docs/cerveau/etape6/mesures/rappel_mixte_page.json`). None ferait refuser le mode mixte.
SEUIL_COSINUS: float | None = 0.82
LICENCES = ("Licence Ouverte", "texte officiel")      # section 2.1 : Etalab 2.0 ou équivalente ; Légifrance, JO, BO
# Lot v2 (Matteo 12275, routeur 3 : « une fiche consultée comme une source ») : nos propres documents, relus par Matteo,
# sont une troisième origine admise. Ils ne portent aucun chiffre public : seulement ce que Clairière dit d'elle-même
# et des renvois vers les pages officielles.
LICENCES = (*LICENCES, "document Clairière, relu par Matteo")
# Une section peut porter un gate (`"gate": "<nom>"`) : elle reste au corpus (l'index sémantique ne change pas) mais
# n'est jamais rendue tant que son nom n'est pas dans ORIENTIA_GATES_LEVES (liste séparée par des virgules). Aucune
# section n'en porte depuis la fiche v2 (B404, Matteo 15414, 14/11) : le seul gate, `mistral_reglage` (ordre
# 2026-10-13-1305), est tombé avec la phrase qu'il gardait. Le mécanisme reste, tenu par
# tests/test_corpus_v2.py::test_le_mecanisme_du_gate_masque_toujours.


# La fiche « Comment je fonctionne » (thème T0) ne concourt que pour une question sur Claire, ses données ou son
# fonctionnement, ou quand l'outil demande le thème T0. Mesure du 13/10 (docs/v2/mesures/rappel_g6_corpus_v2.txt) : sans
# ce filtre, « Qui je suis » (mots génériques : orienter, bac, maths, santé) remontait dans le classement lexical de
# questions de procédure et faisait perdre G6-CES-01 au rappel servi (18/25 -> 17/25) sans même être rendue.
_SUR_CLAIRE = re.compile(
    r"\bclaire\b|clairi[eè]re|\btu es\b|\bt['’]es\b|qui es[- ]tu|es[- ]tu une?|\btoi\b|\bton fonctionnement|comment tu (?:fonctionne|marche)"
    r"|d['’]o[uù] viennent tes|\btes (?:chiffres|sources|donn[ée]es)|\bmes donn[ée]es|donn[ée]es (?:sur|de) moi|sur moi\b"
    r"|tu (?:gardes|retiens|conserves|enregistres|stockes|sais sur moi|te souviens|effaces|oublies)|souviens|m[ée]moire"
    r"|confidentiel|vie priv[ée]e|qui (?:voit|lit) (?:mes|nos) messages|mistral|intelligence artificielle|\bune ia\b"
    r"|\bun robot\b|qui t['’]a cr[ée]{1,2}", re.IGNORECASE)


def demande_sur_claire(question: str) -> bool:
    return bool(_SUR_CLAIRE.search(question or ""))


def gates_leves() -> set[str]:
    return {g.strip() for g in os.environ.get("ORIENTIA_GATES_LEVES", "").split(",") if g.strip()}
THEMES = {"T0": "Claire et Clairière : fonctionnement, données, sources", "T1": "calendrier et règles de Parcoursup", "T2": "MonMaster et droit à la poursuite d'études",
          "T3": "admission et examen des candidatures", "T4": "accès aux études de santé et formations paramédicales",
          "T5": "diplômes, cursus et concours", "T6": "réorientation, passerelles, dispenses",
          "T7": "bourses et aides", "T8": "césure", "T9": "handicap, apprentissage, mobilité internationale"}
STATUTS = {"en_vigueur": "en vigueur", "annonce": "ANNONCÉ, pas encore en vigueur", "abroge": "ABROGÉ"}
SABOTAGES = ("seuil_ignore", "perime_muet", "embed_coupe", "repli_absent", "fiche_au_seuil")
_VIDES = set("""le la les l de du des d un une et ou a au aux en pour par sur dans avec sans chez entre est sont etre
avoir ai as avez ont que qui quoi quand comment combien pourquoi je j tu il elle on nous vous ils elles me m te t se s
mon ma mes ton ta tes son sa ses notre votre leur leurs ce cet cette ces c ca cela y ne n pas plus faut peut peux
pouvoir dois doit devoir si qu quel quelle quels quelles faire fait est-ce bien tout tous toute toutes tres encore
apres avant alors donc mais aussi deja meme autre autres moi toi lui eux oui non comme""".split())
_SUFFIXES = ("ations", "ation", "ements", "ement", "ures", "ure", "ites", "ite", "ees", "ee", "er", "ez", "es", "e",
             "s", "x")


class RechercheIndisponible(RuntimeError):
    pass


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


def normaliser(texte: str) -> str:
    from src.v2.outils import normaliser as n
    return n(texte)


def racine(mot: str) -> str:
    for s in _SUFFIXES:
        if mot.endswith(s) and len(mot) - len(s) >= 5:
            return mot[:-len(s)]
    return mot


def termes_requete(question: str) -> list[str]:
    """Termes pleins de la requête, racinisés, dans l'ordre, sans doublon."""
    out = []
    for mot in normaliser(question).split():
        if mot in _VIDES or len(mot) < 2:
            continue
        mot = racine(mot)
        if mot not in out:
            out.append(mot)
    return out


def _contient(texte_norm: str, terme: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(terme), texte_norm) is not None


@dataclass
class Trouvees:
    question: str
    termes: list[str]
    sections: list[dict]                               # sections rendues, dans l'ordre
    perimees: list[str]                                # ids des sections rendues qui sont à revérifier
    rien_trouve: bool
    mode: str = "lexicale"
    scores: dict = field(default_factory=dict)         # id -> {lexical: rang, termes: n, cosinus: x}


class Corpus:
    def __init__(self, dossier: Path | str = CORPUS_DEFAUT, config_index: str | None = None):
        self.dossier = Path(dossier)
        self.config_index = config_index or CONFIG_INDEX
        self.sources = {s["source_id"]: s for s in json.loads((self.dossier / "sources.json").read_text(encoding="utf-8"))}
        brut = (self.dossier / "sections.jsonl").read_bytes()
        self.sections = [json.loads(x) for x in brut.decode("utf-8").splitlines() if x.strip()]
        self.par_id = {s["id"]: s for s in self.sections}
        self.masquees = {s["id"] for s in self.sections if s.get("gate") and s["gate"] not in gates_leves()}
        self.t0 = {s["id"] for s in self.sections if s["theme"] == "T0"}
        self._norm = {s["id"]: normaliser(s["titre"] + " " + s["texte"]) for s in self.sections}
        self.empreinte = hashlib.sha256(brut).hexdigest()
        self.con = sqlite3.connect(":memory:", check_same_thread=False)
        self.con.execute("CREATE VIRTUAL TABLE s USING fts5(id UNINDEXED, theme UNINDEXED, titre, texte)")
        self.con.executemany("INSERT INTO s VALUES (?, ?, ?, ?)",
                             [(s["id"], s["theme"], normaliser(s["titre"]), normaliser(s["texte"])) for s in self.sections])
        self._vecteurs = None       # chargés à la demande (mode mixte)

    # index sémantique
    def index_semantique(self):
        """(ids, matrice normalisée) de l'index pré-calculé ; refuse un index d'une autre version du corpus."""
        if self._vecteurs is None:
            import numpy as np
            p = self.dossier / INDEX_EMBED[self.config_index]
            if not p.exists():
                raise RechercheIndisponible(f"index sémantique absent : {p} (python -m src.v2.connaissance indexer)")
            z = np.load(p, allow_pickle=False)
            if str(z["empreinte"]) != self.empreinte:
                raise RechercheIndisponible("index sémantique d'une autre version de sections.jsonl")
            m = z["vecteurs"].astype("float32")
            m /= np.linalg.norm(m, axis=1, keepdims=True)
            self._vecteurs = (list(z["ids"]), m)
        return self._vecteurs

    # recherche
    def _lexicale(self, termes: list[str], theme: str | None, filtre: bool = False) -> list[str]:
        """Amendement v1.4 (6 ter.9, 1) : le thème ne filtre plus, il départage à score égal (avant l'identifiant).
        `filtre=True` rejoue l'ancien comportement, pour le rejeu « avant » du passage 1 seulement."""
        if not termes:
            return []
        requete = " OR ".join(f'"{t}"*' for t in termes)
        if filtre and theme:
            sql, args = ("SELECT id FROM s WHERE s MATCH ? AND theme = ? ORDER BY bm25(s, 0.0, 0.0, 2.0, 1.0), id",
                         (requete, theme))
        else:
            sql, args = ("SELECT id FROM s WHERE s MATCH ? ORDER BY bm25(s, 0.0, 0.0, 2.0, 1.0), theme != ?, id",
                         (requete, theme or ""))
        return [r[0] for r in self.con.execute(sql, args)]

    def chercher(self, question: str, theme: str | None = None, aujourdhui: dt.date | None = None,
                 vecteur=None, theme_filtre: bool = False) -> Trouvees:
        """`vecteur` (embedding de la question) : mode mixte ; None : mode lexical. `theme_filtre` : ancien
        comportement (thème = filtre dur), gardé pour le rejeu du passage 1 (6 ter.9, 2) ; jamais servi."""
        termes = termes_requete(question)
        # Lot v2 : sections exclues AVANT tout classement (une section écartée ne décale pas la fusion des rangs).
        sur_claire = theme == "T0" or demande_sur_claire(question)
        exclues = self.masquees | (set() if sur_claire else self.t0)
        lex = [i for i in self._lexicale(termes, theme, theme_filtre) if i not in exclues]
        requis = min(2, len(termes)) if termes else 1
        nb = {i: sum(_contient(self._norm[i], t) for t in termes) for i in lex}
        scores: dict[str, dict] = {i: {"lexical": r + 1, "termes": nb[i]} for r, i in enumerate(lex)}
        seuil_ignore = _sabotage() == "seuil_ignore"
        if vecteur is None:
            mode = "lexicale"
            ordre = [i for i in lex if seuil_ignore or nb[i] >= requis]
        else:
            if SEUIL_COSINUS is None:
                raise RechercheIndisponible("mode mixte : SEUIL_COSINUS non réglé (palier 0, gate G6)")
            import numpy as np
            mode = "mixte"
            ids, m = self.index_semantique()
            v = np.asarray(vecteur, dtype="float32")
            cos = m @ (v / np.linalg.norm(v))
            sem = [ids[k] for k in np.argsort(-cos)
                   if (not (theme_filtre and theme) or self.par_id[ids[k]]["theme"] == theme) and ids[k] not in exclues]
            sem = sem[:CANDIDATS_SEMANTIQUES]
            cos_par = {ids[k]: float(cos[k]) for k in range(len(ids))}
            fusion: dict[str, float] = {}
            for r, i in enumerate(lex):
                fusion[i] = fusion.get(i, 0.0) + 1 / (RRF_K + r + 1)
            for r, i in enumerate(sem):
                fusion[i] = fusion.get(i, 0.0) + 1 / (RRF_K + r + 1)
                scores.setdefault(i, {"lexical": None, "termes": sum(_contient(self._norm[i], t) for t in termes)})
            for i in fusion:
                scores[i]["cosinus"] = round(cos_par[i], 4)
            # Thème demandé : départage à score fusionné égal, avant l'identifiant (6 ter.9, 1).
            candidats = sorted(fusion, key=lambda i: (-fusion[i], self.par_id[i]["theme"] != theme, i))
            # Amendement v1.2 (6 ter.2) : en mixte, le cosinus seul décide de la pertinence ; le lexical classe.
            ordre = [i for i in candidats if seuil_ignore or cos_par[i] >= SEUIL_COSINUS]
            if sur_claire and _sabotage() != "fiche_au_seuil":
                # Lot v2 : une question sur Claire reçoit d'abord les 2 sections de la fiche les plus proches, SANS le
                # seuil. Mesure du 13/10 (docs/v2/mesures/acces_v2_mixte.txt) : pour les 8 sondes sur Claire, la
                # section attendue était la première au cosinus, mais entre 0,72 et 0,80, sous 0,82 (seuil réglé sur des
                # questions de procédure) : 0 sur 8 rendues. Le seuil n'est pas touché ; c'est un routage, décidé par la
                # question (motif `demande_sur_claire`) ou par le thème T0 demandé par le modèle.
                fiche = sorted((i for i in self.t0 if i not in exclues), key=lambda i: -cos_par[i])[:2]
                ordre = fiche + [i for i in ordre if i not in fiche]
        rendues = [self.par_id[i] for i in ordre if i not in exclues][:MAX_SECTIONS]
        jour = aujourdhui or dt.date.today()
        perimees = [s["id"] for s in rendues if _perimee(s, jour)]
        return Trouvees(question, termes, rendues, perimees, not rendues, mode,
                        {s["id"]: scores.get(s["id"], {}) for s in rendues})

    def rendu(self, t: Trouvees, theme: str | None = None) -> str:
        """Texte que voit le modèle."""
        couverts = "; ".join(f"{k} {v}" for k, v in THEMES.items())
        if t.rien_trouve:
            return (f"Aucune section du corpus de procédures ne répond à « {t.question} » (tous thèmes confondus)"
                    f". Thèmes couverts : {couverts}.\n"
                    "N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la "
                    "source officielle.")
        blocs = [f"{len(t.sections)} section(s) trouvée(s) pour « {t.question} ». Cite chaque fait tiré d'une section "
                 "par sa référence entre doubles crochets."]
        for s in t.sections:
            src = self.sources[s["source_id"]]
            etat = STATUTS.get(s["statut"], s["statut"])
            if s["id"] in t.perimees and _sabotage() != "perime_muet":
                etat += (f" ; À REVÉRIFIER : relevé le {src['date_releve'][:10]}, revérification due le "
                         f"{s['date_reverification']}")
            blocs.append(f"[[{s['id']}]] {src['organisme']}, « {src['titre_page']} », relevé le "
                         f"{src['date_releve'][:10]}, {s['campagne']}, {etat}\n{s['titre']}\n{s['texte']}")
        return "\n\n".join(blocs)

    def valeurs(self, sections: list[dict]) -> list[dict]:
        """Chiffres contrôlés par le vérificateur (%, €, places, effectifs) écrits dans les sections rendues : un chiffre
        cité depuis une section est adossé à cette section, comme un chiffre de fiche l'est à sa fiche."""
        out = []
        for s in sections:
            # `numbers.py` (instrument figé) ne lit pas « 105\xa0€ » : l'espace insécable est ramené à une espace pour
            # l'extraction seulement (le texte rendu reste mot pour mot). Mesure du 27/09 : 27 chiffres lus sur le
            # texte brut, voir la docstring de `valeurs` dans CONTRAT-etape6 (section 6 ter.6).
            for c in chiffres(s["texte"].replace("\u00a0", " ").replace("\u202f", " ")):
                out.append({"valeur": c.value, "unite": c.unit, "id": s["id"], "cle": "procedure",
                            "source_id": s["source_id"], "portee": None, "libelle": None})
        return out


def _perimee(section: dict, jour: dt.date) -> bool:
    return dt.date.fromisoformat(section["date_reverification"]) < jour


# Train P1 (ordre 2026-10-27-1915, go de Jarvis du 27/10, B239) : les domaines de la fiche sont les 17 clés d'affichage
# de `perimetre.json` (formes de phrase), et non plus les trois tapées ici. Mesure du 27/10 : sur la base L3
# (d85f7f1d4d0c), 29 649 fiches distinctes rangées en principal dans ces 17 domaines (4 002 dans les trois d'avant,
# 3 345 sur la base v2p).
DOMAINES_FICHE = tuple(sorted(
    json.loads(Path(__file__).with_name("perimetre.json").read_text(encoding="utf-8"))["phrase"]))
FICHE_COMPTE = "clairiere-fonctionnement-02"
NON_PRECISE = "non_precise"      # raison d'inclusion interne d'une fiche sans domaine (src/v2/perimetre.NON_PRECISE)
_COMPTE_FICHE = re.compile(r"Je connais (\d[\d\s\u00a0\u202f]*) formations")


def compte_base(con: sqlite3.Connection) -> int:
    """Fiches DISTINCTES rangées en principal dans les domaines servis (17 depuis P1). Mesure du 13/10 sur la base
    9b47dad5f5e5 : 3 345 ; les 3 408 de `docs/LIMITES-v1.md` (2.1) additionnent les domaines (559 + 1 409 + 1 440), et
    63 masters rangés en principal à la fois en maths et en info y comptent deux fois
    (`docs/v2/mesures/compte_fiche.txt`)."""
    marques = ",".join("?" * len(DOMAINES_FICHE))
    # Train P2 (B261, accord de Jarvis du 28/10) : plus les fiches servies sans domaine (raison interne « non_precise »,
    # B263) ; Claire les sert, la fiche les compte, sans rien dire de leur domaine.
    # Lot Dauphine, v2t (Matteo 13863) : plus les fiches nées du site d'une université (espace univ), comptées
    # normalement ; elles sont hors de rangement_lu (conception B), d'où leur ligne à part. Lues par le préfixe de leur
    # identifiant (espace univ, contrat des identifiants) : les bases miniatures des tests n'ont pas toutes `espace`.
    return con.execute(f"""SELECT count(*) FROM (
        SELECT id FROM rangement_lu WHERE role = 'principal' AND cle IN ({marques})
        UNION SELECT id FROM formation WHERE domaine = ?
        UNION SELECT id FROM formation WHERE id LIKE 'univ:%')""", (*DOMAINES_FICHE, NON_PRECISE)).fetchone()[0]


def ecart_compte_fiche(corpus: Corpus, con: sqlite3.Connection) -> str | None:
    """Matteo 12283 : le nombre de formations que Claire cite dans sa fiche doit être celui de la base servie. Rend la
    phrase de l'écart, ou None."""
    m = _COMPTE_FICHE.search(corpus.par_id[FICHE_COMPTE]["texte"])
    if not m:
        return "la fiche ne cite plus de nombre de formations"
    cite = int(re.sub(r"\D", "", m.group(1)))
    reel = compte_base(con)
    return None if cite == reel else f"la fiche cite {cite} formations, la base en range {reel}"


def perimees(corpus: Corpus, aujourdhui: dt.date) -> list[str]:
    return [s["id"] for s in corpus.sections if _perimee(s, aujourdhui)]


def controler_corpus(dossier: Path | str = CORPUS_DEFAUT) -> list[str]:
    """Contrôles d'intégrité (section 5.4) : au moins une section ; chaque texte mot pour mot dans sa copie ; empreinte
    de chaque copie ; licence de la liste autorisée ; ids uniques au format <source_id>-NN ; statut, thème et date."""
    d = Path(dossier)
    sources = json.loads((d / "sources.json").read_text(encoding="utf-8"))
    sections = [json.loads(x) for x in (d / "sections.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    err = [] if sections and sources else ["corpus vide"]
    par = {s["source_id"]: s for s in sources}
    copies = {}
    for s in sources:
        octets = (d / "copies" / f"{s['source_id']}.txt").read_bytes()
        copies[s["source_id"]] = octets.decode("utf-8")
        if hashlib.sha256(octets).hexdigest() != s["sha256_copie"]:
            err.append(f"{s['source_id']} : empreinte de la copie")
        if not str(s.get("licence", "")).startswith(LICENCES):
            err.append(f"{s['source_id']} : licence {s.get('licence')!r}")
    vus = set()
    for x in sections:
        if x["source_id"] not in par:
            err.append(f"{x['id']} : source inconnue")
            continue
        if x["texte"] not in copies[x["source_id"]]:
            err.append(f"{x['id']} : texte absent de sa copie")
        if not re.fullmatch(re.escape(x["source_id"]) + r"-\d\d", x["id"]) or x["id"] in vus:
            err.append(f"{x['id']} : identifiant")
        if x["statut"] not in STATUTS or x["theme"] not in THEMES:
            err.append(f"{x['id']} : statut ou thème inconnu")
        try:
            dt.date.fromisoformat(x["date_reverification"])
        except (TypeError, ValueError):
            err.append(f"{x['id']} : date de revérification illisible")
        vus.add(x["id"])
    return err


def embedder(client, textes: list[str]) -> list[list[float]]:
    """Embeddings `mistral-embed-2312` (appel payant : 0,1 USD par million de jetons, docs.mistral.ai lu le 27/09)."""
    out = []
    for k in range(0, len(textes), 32):
        r = client.embeddings.create(model=MODELE_EMBED, inputs=textes[k:k + 32])
        out += [d.embedding for d in r.data]
    return out


def texte_indexe(c: "Corpus", s: dict, config: str) -> str:
    if config == "page":
        return f"{c.sources[s['source_id']]['titre_page']}\n{s['titre']}\n{s['texte']}"
    return f"{s['titre']}\n{s['texte']}"


def indexer(client, dossier: Path | str = CORPUS_DEFAUT, config: str = CONFIG_INDEX) -> Path:
    """Calcule et écrit l'index sémantique d'une configuration. PAYANT : sur feu vert seulement."""
    import numpy as np
    c = Corpus(dossier, config)
    vecteurs = embedder(client, [texte_indexe(c, s, config) for s in c.sections])
    p = c.dossier / INDEX_EMBED[config]
    np.savez(p, ids=np.array([s["id"] for s in c.sections]), vecteurs=np.array(vecteurs, dtype="float32"),
             empreinte=np.array(c.empreinte), modele=np.array(MODELE_EMBED))
    return p


if __name__ == "__main__":
    if sys.argv[1:] == ["indexer"]:
        from mistralai.client import Mistral

        from src.eval.multiversion.versions.v2 import _cle_mistral
        from src.v2.pipeline import SERVEUR
        print(indexer(Mistral(api_key=_cle_mistral(), server_url=SERVEUR)))
    elif sys.argv[1:] == ["controler"]:
        e = controler_corpus()
        print(f"{len(e)} erreur(s)", *e[:30], sep="\n  ")
        sys.exit(1 if e else 0)
    else:
        raise SystemExit("usage : python -m src.v2.connaissance indexer|controler")
