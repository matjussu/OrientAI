"""Rejeu hors ligne des chiffres désignés sur les archives d'octobre (ordre 2026-10-28-0840, conception section 6). 0 USD.

Critère écrit avant le run (CONCEPTION-chiffres-designes.md, section 6) :
(A) [les deux formes : jeton de nom `[[id|libellé]]` et jeton de valeur `[[id#libellé]]`, ajouté le 28/10 sur
    l'exigence de Matteo 13716] chaque chiffre d'archive dont la paire est juste et lisible (marqueur de la formation dans sa phrase, qui porte la
    valeur ; `etat_des_lieux.paires`, statut `juste`) est converti en jeton `[[id|libellé visible]]`, puis rendu par
    `src/v2/chiffres.py` : 100 % des jetons se résolvent, et la valeur écrite est égale à l'original aux règles d'arrondi
    près (même valeur structurée ; nombre affiché à 1 près pour un %, à la centaine pour un effectif d'au moins 1 000 et
    un salaire, exact sinon) ;
(B) les phrases fautives des bancs ne sont pas reproductibles : écrites telles quelles, elles portent un chiffre libre ;
    réécrites avec le jeton de la formation qui porte la valeur, le contrôle du lieu concurrent les relève, ou le jeton
    de la formation nommée écrit la bonne valeur.
Mesures jointes (sans seuil, pour l'éclaireur) : fausses alertes du lieu concurrent sur les paires justes (marqueur de la
formation remplacé par son jeton, le reste de la phrase inchangé), jetons ambigus, valeurs de formation non exprimables.

Usage : .venv/bin/python docs/chiffres/mesures/rejeu_jetons.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_des_lieux as edl  # noqa: E402
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.outils import Outils  # noqa: E402

VERSIONS = ("v2l", "v2n", "v2o", "v2p", "v2q", "v2r")
SORTIE = Path(__file__).resolve().parent / "rejeu_jetons"


def libelle_visible(v: dict) -> str:
    """Le libellé tel que la sortie d'outil l'écrit devant la valeur : entier (« Accès des terminales (general) »), sauf
    l'insertion, écrite « Insertion (source, promotion...) : taux d'emploi ... » (relevé dans les traces du 28/10)."""
    lib = v.get("libelle") or ""
    if lib.startswith("Insertion, "):
        # Indépendant du code (un témoin qui reprend le motif du code ne voit pas son défaut : éclaireur du 28/10,
        # parenthèses imbriquées) : la sortie d'outil écrit « Insertion (source, ...) : <libellé> <valeur> », le libellé
        # visible est donc le texte entre « Insertion, » et la première parenthèse.
        return lib[len("Insertion, "):].split(" (")[0]
    return lib


def nombres_affiches(texte: str) -> list[float]:
    """Nombres écrits dans le rendu, années et durées de la notion (« à 12 mois ») exclues."""
    t = re.sub(r"\b(?:19|20)\d\d\b|\b\d+ (?:mois|ans?)\b", " ", texte)
    return [vf._to_float(m.group(1), m.group(2)) for m in re.finditer(r"(\d{1,3}(?:[  ]\d{3})+|\d+)(?:,(\d))?", t)]


def attendu(valeur: float, unite: str, notion: str) -> float:
    """La valeur que la règle d'arrondi doit afficher."""
    if unite == "pct":
        return ch.arrondi(valeur)
    if (unite == "effectif" and valeur >= 1000) or "salaire" in notion:
        return ch.arrondi(valeur, 100)
    return valeur


def main() -> int:
    par_id = Outils().par_id
    convs = edl.corpus()
    vus: set[str] = set()
    n = Counter()
    longueurs: list[int] = []
    longueurs_b253: list[int] = []
    exemples = {"non_resolus": [], "ecarts": [], "fausses_alertes_lieu": []}
    for (fichier, cid), tours in sorted(convs.items()):
        valeurs: list = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            b = [y for y in (t.get("brouillons") or []) if y]
            if not b or x.get("version") not in VERSIONS or b[0] in vus:
                continue
            vus.add(b[0])
            ids_rendus = list(dict.fromkeys(v["id"] for v in valeurs))
            eleve = vf.chiffres_eleve(edl.messages_eleve(x))
            for p in edl.paires(b[-1], valeurs, eleve):
                if p["statut"] != "juste":
                    continue
                u = "pct" if p["unite"].startswith("frac") else p["unite"]
                id_, cands = None, []
                for i in p["candidats"]:
                    cands = [v for v in valeurs if v["id"] == i and v["unite"] == u and (
                        vf._fraction_adossee(p["unite"], p["valeur"], v["valeur"]) if p["unite"].startswith("frac")
                        else abs(v["valeur"] - p["valeur"]) <= vf.TOLERANCE.get(u, 0.5))]
                    if cands:
                        id_ = i
                        break
                if not cands:
                    continue
                v = cands[0]
                annee = v["cle"].partition("@")[2]
                jeton = f"[[{id_}|{libelle_visible(v)}{'@' + annee if annee else ''}{'~' if p['unite'].startswith('frac') else ''}]]"
                n["A_jetons"] += 1
                texte, ecrites, invalides = ch.rendre(jeton, valeurs, ids_rendus, par_id)
                if invalides or not ecrites:
                    n["A_non_resolus"] += 1
                    n["A_motif_" + (invalides[0]["motif"].split("(")[-1].rstrip(")") if invalides else "vide")] += 1
                    if len(exemples["non_resolus"]) < 30:
                        exemples["non_resolus"].append({"jeton": jeton, "motif": invalides, "fichier": fichier,
                                                        "conv": cid})
                    continue
                valeur_ecrite = ecrites[0]["valeur"]
                corps = texte.rsplit("(", 1)[-1]
                notion = v["cle"].partition("@")[0]
                frac = re.search(r"(\d+) \w+ sur (\d+)", corps)
                if frac:
                    ok = abs(100 * int(frac.group(1)) / int(frac.group(2)) - v["valeur"]) <= ch.TOLERANCE_FRACTION
                else:
                    exp = attendu(v["valeur"], v["unite"], notion)
                    ecart_admis = 1 if u == "pct" else (50 if exp != v["valeur"] else 0.5)
                    ok = exp in nombres_affiches(corps) and (
                        p["unite"].startswith("frac") or abs(exp - p["valeur"]) <= ecart_admis)
                ok = ok and valeur_ecrite == v["valeur"]
                n["A_egaux" if ok else "A_ecarts"] += 1
                # (A) bis : la forme de valeur dans la phrase, sur le même chiffre.
                n["A2_jetons"] += 1
                jv = f"[[{id_}#{libelle_visible(v)}{'@' + annee if annee else ''}{'~' if p['unite'].startswith('frac') else ''}]]"
                tv, ev, iv = ch.rendre(f"La formation [[{id_}]] : {jv}.", valeurs, ids_rendus, par_id)
                seule = tv[len(f"La formation [[{id_}]] : "):-1]
                fr2 = re.search(r"^(\d+) sur (\d+)$", seule)
                if iv or not ev:
                    n["A2_non_resolus"] += 1
                elif fr2:
                    n["A2_egaux" if abs(100 * int(fr2.group(1)) / int(fr2.group(2)) - v["valeur"])
                      <= ch.TOLERANCE_FRACTION else "A2_ecarts"] += 1
                else:
                    exp = attendu(v["valeur"], v["unite"], notion)
                    n["A2_egaux" if exp in nombres_affiches(seule) and ev[0]["valeur"] == v["valeur"]
                      else "A2_ecarts"] += 1
                    if exp not in nombres_affiches(seule) and len(exemples.setdefault("ecarts_valeur", [])) < 20:
                        exemples["ecarts_valeur"].append({"jeton": jv, "rendu": seule, "valeur": v["valeur"]})
                # B253 : longueur du nom écrit, avec la règle du nom court (contexte : la ligne d'archive avant le
                # marqueur, et l'intertitre de son bloc).
                lignes_b = b[-1].split("\n")
                k = next((i for i, lg in enumerate(lignes_b) if lg.strip() == p["ligne"]), None)
                f = par_id.get(id_)
                court = False
                if k is not None and f is not None:
                    pos = lignes_b[k].find(f"[[{id_}]]")
                    designes = set(ch.MARQUEUR_SIMPLE_ID.findall(b[-1]))
                    homonymes = [i for i in designes if i in par_id and ch.norme(ch.nom_court(par_id[i]))
                                 == ch.norme(ch.nom_court(f))]
                    court = len(homonymes) <= 1 and ch._type_dit(f, ch._contexte(lignes_b, k, max(pos, 0)))
                longueurs.append(len(ch.nom(id_, par_id)))
                longueurs_b253.append(len(ch.nom_court(f)) if court else len(ch.nom(id_, par_id)))
                n["B253_noms_courts"] += court
                if not ok and len(exemples["ecarts"]) < 30:
                    exemples["ecarts"].append({"orig": p["valeur"], "unite": p["unite"], "valeur": v["valeur"],
                                               "rendu": corps, "jeton": jeton})
                # Fausse alerte du lieu concurrent : le marqueur de la formation devient son jeton, rien d'autre.
                phrase = next((ph for ph in vf._PHRASE.split(p["ligne"]) if f"[[{id_}]]" in ph), p["ligne"])
                avec_jeton = phrase.replace(f"[[{id_}]]", jeton, 1)
                n["L_phrases"] += 1
                if ch.lieux_concurrents(avec_jeton, ids_rendus, par_id):
                    n["L_fausses_alertes"] += 1
                    if len(exemples["fausses_alertes_lieu"]) < 30:
                        exemples["fausses_alertes_lieu"].append({"phrase": avec_jeton[:300], "fichier": fichier,
                                                                 "conv": cid})
            # Exprimabilité : toute valeur de formation lue a-t-elle un jeton non ambigu ?
            for v in {(v["id"], v["cle"]): v for v in valeurs
                      if (v["id"] or "").split(":")[0] in ch.ESPACES_FORMATION}.values():
                annee = v["cle"].partition("@")[2]
                d = {"libelle": libelle_visible(v), "annee": annee or None, "fraction": False}
                _, motif, _ = ch.resoudre(v["id"], d, valeurs)
                n["E_valeurs"] += 1
                n["E_" + (motif or "ok")] += 1

    # (B) Phrases fautives des bancs (ETAT-DES-LIEUX, section 3), extraites des traces par leurs marques (règle 13,
    # iii : jamais recopiées à la main) : la ligne du dernier brouillon qui porte les deux marques.
    b = {}
    cas = (("saint_charles_v2p", "results/multiversion/2026-10-26_recette_v2p/v2p__vertical.jsonl", "V-INF-11", 0,
            ("Saint-Charles", "47 %")),
           ("beaune_v2l", "results/multiversion/2026-10-13_recette_v2l/v2l__vertical.jsonl", "V-SAN-19", 1,
            ("Beaune", "sur 3")),
           ("fourchette_v2r", "results/multiversion/2026-10-28_recette_v2r/v2r__vertical.jsonl", "V-SAN-20", 0,
            ("175", "publiques")))
    for nom_cas, fichier, cid, tour, marques in cas:
        valeurs, phrase = [], None
        for _, _, x in sorted(convs[(fichier, cid)], key=lambda z: (z[0], z[1])):
            valeurs += [v for o in x["trace"]["outils"] for v in (o.get("valeurs") or [])]
            if x.get("turn") == tour:
                textes = [y for y in x["trace"]["brouillons"] if y][::-1] + [x.get("answer") or ""]
                phrase = next((ph for t_ in textes for ligne in t_.split("\n")
                               for ph in vf._PHRASE.split(ligne) if all(m in ph for m in marques)), None)
                break
        ids = list(dict.fromkeys(v["id"] for v in valeurs))
        libres = ch.libres(phrase or "", valeurs, None)
        b[nom_cas] = {"phrase": phrase, "chiffres_libres_tel_quel": [(c["valeur"], c["unite"]) for c in libres]}
        if nom_cas == "saint_charles_v2p" and phrase:
            # Le modèle aurait désigné la valeur 47 % par le jeton de la fiche qui la porte (Aix), sans retoucher le nom.
            fausse = re.sub(r"\[\[psup:39214\]\][^—]*?47 %", "[[psup:39213|Places|Taux d'accès]]", phrase)
            b[nom_cas]["phrase_avec_jeton_d_aix"] = fausse
            b[nom_cas]["lieu_concurrent_jeton_d_aix"] = bool(ch.lieux_concurrents(fausse, ids, par_id))
            b[nom_cas]["rendu_jeton_saint_charles"] = ch.rendre("[[psup:39214|Places|Taux d'accès]]", valeurs, ids,
                                                                par_id)[0]

    SORTIE.mkdir(exist_ok=True)
    longueurs.sort()
    longueurs_b253.sort()
    resume = {"compteurs": dict(sorted(n.items())), "phrases_fautives": b,
              "longueur_du_nom_ecrit_par_le_code": {"mediane": longueurs[len(longueurs) // 2],
                                                    "p90": longueurs[int(len(longueurs) * 0.9)],
                                                    "max": longueurs[-1]} if longueurs else {},
              "longueur_du_nom_avec_B253": {"mediane": longueurs_b253[len(longueurs_b253) // 2],
                                            "p90": longueurs_b253[int(len(longueurs_b253) * 0.9)],
                                            "max": longueurs_b253[-1]} if longueurs_b253 else {}}
    (SORTIE / "resume.json").write_text(json.dumps(resume, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIE / "exemples.json").write_text(json.dumps(exemples, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(resume, ensure_ascii=False, indent=1))
    ok_a = (n["A_non_resolus"] == 0 and n["A_ecarts"] == 0 and n["A2_non_resolus"] == 0 and n["A2_ecarts"] == 0
            and n["A2_jetons"] == n["A_jetons"])
    ok_b = all(x["chiffres_libres_tel_quel"] for x in b.values()) and b["saint_charles_v2p"]["lieu_concurrent_jeton_d_aix"]
    print(f"critère A {'TENU' if ok_a else 'NON TENU'} ; critère B {'TENU' if ok_b else 'NON TENU'}")
    return 0 if ok_a and ok_b else 1


if __name__ == "__main__":
    raise SystemExit(main())
