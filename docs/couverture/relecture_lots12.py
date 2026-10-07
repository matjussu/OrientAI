"""Liste de relecture des lots 1 et 2 pour Matteo (ordre 2026-10-07-1611, point 4) : lecture seule, 0 appel.

    PYTHONPATH=. .venv/bin/python docs/couverture/relecture_lots12.py [--base data/processed/base_etape_c.sqlite]

Écrit `docs/couverture/RELECTURE-lots-1-2.md` et `docs/couverture/relecture/*.csv`. Tout vient de la base construite, des
fichiers de référence et du brut Idéo-Actions : aucun libellé, identifiant ni chiffre tapé. La base est refusée si un
fichier de référence a changé depuis sa construction (même contrôle que scripts/metiers/generer_revue.py).

Critères écrits avant la liste :
- « à trancher », diplômes de santé : le nom du métier ne reprend aucun mot du diplôme (mots normés de 4 lettres et plus,
  comparés sur leurs 6 premières lettres : « diététicien » reprend « diététique », « assistant médical » ne reprend rien
  de « infirmier ») ; un diplôme de santé prépare à une profession nommée, un écart de nom s'y voit ;
- licences et masters : la règle R1 de Matteo (11546, 05/10) : un métier dont le niveau d'accès Onisep est inférieur à
  bac + 2 est marqué « reco : retirer ». Le critère de nom n'y est pas appliqué : une mention ouvre des métiers de noms
  variés (mesuré sur la première version de cette liste : il marquait la plupart des métiers des masters) ;
- insertion des masters info : échantillon de 30 sur les rattachements `propose`, au moins un par mention, graine
  20261007, tirage dans l'ordre des identifiants (même procédé que docs/debouches/fil_maths/echantillons.py, 11360) ;
- motif probable d'un écart du témoin UAI : une action Idéo de la même FOR dans la commune de la fiche, dont le nom
  partage un mot avec celui de la fiche (même établissement probable, autre UAI ou UAI absent chez l'Onisep) ou non
  (un autre établissement de la commune porte la FOR : fiche à lire) ; sinon dans son département ; sinon aucune.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sqlite3
from collections import defaultdict
from pathlib import Path

from scripts.metiers.generer_revue import URL_FOR, verifier_references
from src.collect.correspondance_sante import norme

RACINE = Path(__file__).resolve().parents[2]
ICI = Path(__file__).parent
SORTIE = ICI / "RELECTURE-lots-1-2.md"
CSV = ICI / "relecture"
TABLE = RACINE / "data/reference/metiers/correspondance_for_sante.csv"
ALIAS = RACINE / "data/reference/metiers/alias_mention_metier.csv"
ACTIONS = RACINE / "data/raw/onisep/ideo_actions_es.csv"
PAIRES = RACINE / "data/reference/debouches/sources/compat_licence_master_2026.csv"
GRAINE = 20261007
TAILLE = 30
ENS_LIBELLE = "Lieu d'enseignement (ENS) libellé"
VIDES = {"DIPLOME", "ETAT", "CERTIFICAT", "CAPACITE", "MASTER", "LICENCE", "MENTION", "AVEC", "POUR", "DANS"}


def lire_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def ecrire_csv(nom: str, lignes: list[dict]) -> None:
    CSV.mkdir(exist_ok=True)
    with (CSV / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def racines(texte: str) -> set[str]:
    return {m[:6] for m in norme(texte).split() if len(m) >= 4 and m not in VIDES}


def tableau(lignes: list[dict], colonnes: list[str]) -> str:
    t = ["| " + " | ".join(colonnes) + " |", "|" + "---|" * len(colonnes)]
    t += ["| " + " | ".join(str(x.get(c) if x.get(c) is not None else "").replace("|", "/") for c in colonnes) + " |"
          for x in lignes]
    return "\n".join(t)


class Base:
    def __init__(self, con: sqlite3.Connection):
        self.con = con
        q = lambda sql, *a: con.execute(sql, a).fetchall()  # noqa: E731
        self.q = q
        self.niveau = {p: v for p, v in q("SELECT portee, valeur_texte FROM fait WHERE indicateur = 'niveau_acces_metier'")}
        self.libelle = {n: lib for n, lib in q("SELECT noeud_id, libelle FROM noeud")}
        self.url = {n: u for n, u in q("SELECT noeud_id, json_extract(attributs_json, '$.url_onisep') FROM noeud "
                                       "WHERE type_noeud = 'metier'")}
        self.fors = defaultdict(list)
        for n, v in q("SELECT noeud_id, valeur FROM identifiant WHERE systeme = 'onisep_for'"):
            self.fors[n].append(v)

    def metiers(self, noeud: str) -> list[dict]:
        out = []
        for met, statut, preuve in self.q("SELECT vers, statut, preuve FROM lien WHERE de = ? AND nature = "
                                          "'accessible_avec' ORDER BY vers", noeud):
            out.append({"metier": self.libelle[met], "id": met.removeprefix("met:"), "acces": self.niveau.get(met, ""),
                        "url": self.url.get(met) or "", "statut": statut, "preuve": preuve})
        return out

    def fiches(self, noeud: str) -> list[str]:
        return [r[0] for r in self.q("SELECT DISTINCT de FROM lien WHERE vers = ? AND nature = 'releve_de' AND de NOT "
                                     "LIKE 'dn:%' ORDER BY de", noeud)]


def sous_bac2(acces: str) -> bool:
    """Règle R1 (11546) : niveau d'accès Onisep inférieur à bac + 2 (« bac ou équivalent », « CAP ou équivalent »)."""
    m = re.match(r"bac \+ (\d+)", acces or "")
    return bool(acces) and (m is None or int(m.group(1)) < 2)


def ligne_metier(m: dict, diplome: str, sante: bool) -> tuple[str, bool]:
    if sante:
        a_trancher = not (racines(m["metier"]) & racines(diplome))
        marque = " **(à trancher : nom sans mot du diplôme)**" if a_trancher else ""
    else:
        a_trancher = sous_bac2(m["acces"])
        marque = " **(reco : retirer, accès inférieur à bac + 2, règle R1 du 05/10)**" if a_trancher else ""
    lien = f"[fiche Onisep]({m['url']})" if m["url"] else "fiche Onisep sans lien"
    deja = "" if m["statut"] == "propose" else f" (déjà {m['statut']})"
    return f"- {m['metier']} ({m['id']}), accès Onisep {m['acces'] or 'non renseigné'}, {lien}{deja}{marque}", a_trancher


def motif_uai(fiche: dict, fo: str, actions: list[dict]) -> str:
    de_for = [a for a in actions if re.search(rf"\b{re.escape(fo)}\b", a["FOR URL et ID Onisep"])]
    commune, dep = norme(fiche["commune"] or ""), norme(fiche["departement"] or "")
    meme_commune = [a for a in de_for if commune and norme(a["ENS commune"]) == commune]
    if meme_commune:
        proches = [a for a in meme_commune if racines(a[ENS_LIBELLE]) & racines(fiche["etablissement"])]
        a = (proches or meme_commune)[0]
        uai = f"UAI {a['ENS code UAI']}" if a["ENS code UAI"] else "sans UAI chez l'Onisep"
        if proches:
            return f"même établissement probable, {uai} : « {a[ENS_LIBELLE]} »"
        return f"autre établissement de la commune porte la FOR (« {a[ENS_LIBELLE]} », {uai}) : fiche à lire"
    meme_dep = [a for a in de_for if dep and norme(a["ENS département"]) == dep]
    if meme_dep:
        return f"action de cette FOR dans le département ({len(meme_dep)}), pas dans la commune : fiche à lire"
    return "aucune action Idéo de cette FOR dans le département : fiche à lire"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=RACINE / "data/processed/base_etape_c.sqlite")
    a = ap.parse_args(argv)
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    empreinte_refs = verifier_references(con)
    manifeste = a.base.with_name(a.base.name.replace(".sqlite", ".manifest.json"))
    canonique = json.loads(manifeste.read_text(encoding="utf-8"))["sortie"]["empreinte_canonique"][:12]
    b = Base(con)
    table = lire_csv(TABLE)
    a_trancher: list[str] = []
    md = ["# Relecture des lots 1 et 2 (informatique et santé), pour Matteo", "",
          f"Liste générée par `docs/couverture/relecture_lots12.py` depuis la base construite (canonique {canonique}, "
          f"références {empreinte_refs}). Rien de ce qui suit n'est montré à un élève avant ta réponse : tout est "
          "« proposé ». Source des métiers : Onisep, Idéo-Fiches métiers du 15/09/2026, licence ODbL ; le sens est "
          "« l'Onisep cite ce diplôme comme formation minimale pour exercer le métier ».", "",
          "**Comment répondre.** Pour chaque diplôme ou mention : « ok » (tous ses métiers peuvent être montrés), « non » "
          "(aucun), ou la liste des métiers à retirer. Pour les sections 3 et 4 : « ok » ou les lignes fausses. Ta réponse "
          "est recopiée dans les fichiers de relecture avec ton message ; un agent ne valide jamais une ligne.", ""]

    # 1. Santé.
    md += [f"## 1. Santé : {len(table)} diplômes, {sum(int(x['fiches']) for x in table)} formations Parcoursup", "",
           "Chaque filière Parcoursup est reliée à UNE formation Onisep (même type de diplôme, mêmes mots). Le témoin UAI "
           "compte les formations dont l'établissement porte cette formation chez l'Onisep (écarts en annexe).", ""]
    for x in sorted(table, key=lambda x: (x["niveau"] != "diplome_etat", x["filiere"])):
        ms = b.metiers(x["noeud"])
        md += [f"### {x['filiere']} : {x['libelle_for']}", "",
               f"{x['fiches']} formations ; [{x['FOR']}]({URL_FOR.format(x['FOR'])}) ; témoin UAI {x['temoin_uai']}. "
               f"Sources : {x['note']}.", ""]
        for m in ms:
            texte, t = ligne_metier(m, x["libelle_for"], True)
            md.append(texte)
            if t:
                a_trancher.append(f"- {m['metier']} ({m['id']}) par « {x['libelle_for']} » ({x['FOR']}), accès Onisep "
                                  f"{m['acces'] or 'non renseigné'}")
        md += ["", "Réponse : ok / non / métiers à retirer.", ""]

    # 2. Informatique.
    alias = {x["mention_noeud"]: x for x in lire_csv(ALIAS)}
    mentions = [r[0] for r in b.q("SELECT DISTINCT de FROM lien WHERE nature = 'accessible_avec' AND statut = "
                                  "'propose' AND (de LIKE 'dn:master:%' OR de LIKE 'dn:licence:%') ORDER BY de")]
    md += [f"## 2. Informatique : {len(mentions)} mentions dont les métiers sont à relire", "",
           "Les masters et licences du périmètre info sont reliés à leur mention nationale par la même règle que les "
           "maths (filière dans l'arrêté du 29/06/2026). La licence Informatique était déjà relue (11546).", ""]
    for n in mentions:
        ms = b.metiers(n)
        fos = ", ".join(f"[{f}]({URL_FOR.format(f)})" for f in sorted(set(b.fors[n]))) or "aucune"
        fiches = b.fiches(n)
        md += [f"### {n.split(':')[1]} {b.libelle[n]}", "",
               f"{len(fiches)} formation{'s' if len(fiches) > 1 else ''} de la base ; formation Onisep {fos}."
               + (f" Par l'alias de nom (à relire aussi) : notre mention « {b.libelle[n]} », chez l'Onisep "
                  f"« {alias[n]['libelle_onisep']} » ({alias[n]['FOR']}), statut {alias[n]['statut']}." if n in alias else "")
               + (f" Atteinte seulement par la double licence {', '.join(fiches)}." if len(fiches) == 1 else ""), ""]
        for m in ms:
            texte, t = ligne_metier(m, b.libelle[n], False)
            md.append(texte)
            if t:
                a_trancher.append(f"- {m['metier']} ({m['id']}) par {n.split(':')[1]} {b.libelle[n]}, accès Onisep "
                                  f"{m['acces']} : reco retirer (R1)")
        md += ["", "Réponse : ok / non / métiers à retirer.", ""]

    # 3. Secondes mentions des doubles info.
    paires = lire_csv(PAIRES)
    pages = defaultdict(set)
    for p in paires:
        pages[norme(p["licence"])].add(int(p["page"]))
    doubles = []
    for de, vers, lic in b.q("SELECT l.de, l.vers, (SELECT n.libelle FROM lien p JOIN noeud n ON n.noeud_id = p.vers "
                             "WHERE p.de = l.de AND p.regle_id = 'mention_licence_annexe_2026') FROM lien l WHERE "
                             "l.regle_id = 'seconde_mention_double_licence' AND l.statut = 'propose' ORDER BY l.de, l.vers"):
        f = dict(zip(("intitule", "etablissement", "lien"), b.q("SELECT intitule, etablissement, lien_officiel FROM "
                                                                 "formation WHERE id = ?", de)[0]))
        composee = "," in (lic or "")
        doubles.append({"fiche": de, "formation": f["intitule"], "etablissement": f["etablissement"],
                        "mention_de_la_fiche": lic, "seconde_mention": b.libelle[vers],
                        "reco": ("rejeter : mention déjà composée dans l'annexe (p. "
                                 + ", ".join(str(x) for x in sorted(pages[norme(lic)])) + "), comme les 6 liens retirés "
                                 "par 11360") if composee else "valider : deux licences simples dans l'intitulé"})
    ecrire_csv("3_secondes_mentions_info.csv", doubles)
    md += [f"## 3. Doubles licences info, seconde mention : {len(doubles)} liens (tous, pas un tirage)", "",
           "La règle a été validée sur les doubles des maths (11360) ; elle n'est pas étendue à l'info sans toi. Une fiche "
           "reste reliée à la mention de sa filière dans tous les cas (ses masters compatibles ne changent pas).", "",
           tableau(doubles, ["fiche", "etablissement", "mention_de_la_fiche", "seconde_mention", "reco"]), "",
           "Réponse : ok pour les recos, ou les lignes à changer.", ""]

    # 4. Insertion des masters info.
    masters = [dict(zip(("fiche", "intitule", "etablissement", "mention", "ligne_insersup", "promotion", "sortants",
                         "taux_emploi_12_mois", "motif"), r)) for r in b.q("""
        SELECT l.de, f.intitule, f.etablissement, f.filiere, n.libelle,
               (SELECT max(millesime) FROM fait WHERE portee = l.vers),
               (SELECT valeur_num FROM fait WHERE portee = l.vers AND indicateur = 'effectif_sortants' AND courant = 1),
               (SELECT CASE WHEN non_diffuse = 1 THEN 'non diffusé' ELSE valeur_num END FROM fait WHERE portee = l.vers
                   AND indicateur = 'taux_emploi_salarie_fr' AND horizon_mois = 12 AND courant = 1),
               l.motif
        FROM lien l JOIN formation f ON f.id = l.de JOIN noeud n ON n.noeud_id = l.vers
        WHERE l.regle_id = 'paysage_mention_master' AND l.statut = 'propose' ORDER BY l.de""")]
    rng = random.Random(GRAINE)
    par_mention = defaultdict(list)
    for m in masters:
        par_mention[m["mention"]].append(m)
    tires = [rng.choice(v) for _, v in sorted(par_mention.items())]
    reste = [m for m in masters if m not in tires]
    tires += rng.sample(reste, max(0, TAILLE - len(tires)))
    tires.sort(key=lambda x: (x["mention"], x["fiche"]))
    for m in tires:
        m["uai_different"] = "oui" if "UAI différent" in (m["motif"] or "") else ""
    ecrire_csv("4_insertion_masters_info.csv", tires)
    md += [f"## 4. Insertion des masters info : {len(tires)} sur {len(masters)} ({len(par_mention)} mentions, au moins "
           f"une par mention, graine {GRAINE})", "",
           "Même règle que pour les masters des maths (ligne InserSup du même établissement et de la même mention), validée "
           "sur leur échantillon (11360). À vérifier : la ligne InserSup est bien celle du master ; le chiffre concerne "
           "toute la mention dans l'établissement.", "",
           tableau(tires, ["fiche", "etablissement", "mention", "ligne_insersup", "promotion", "sortants",
                           "taux_emploi_12_mois", "uai_different"]), "",
           "Réponse : ok (la règle passe aussi pour l'info) ou les lignes fausses.", ""]

    # 5. À trancher, regroupé.
    md += ["## 5. À trancher (repris des sections 1 et 2)", "",
           "Santé : métiers dont le nom ne reprend aucun mot du diplôme, le lien peut ne pas être évident pour un lycéen. "
           "Licences et masters : métiers sous bac + 2, retirés par ta règle R1 du 05/10. Critères mécaniques, écrits "
           "avant la liste ; ils ne disent pas que le lien est faux.", "", *a_trancher, ""]

    # 6. Pour information.
    capes = b.q("SELECT count(DISTINCT l.de) FROM lien_lu l JOIN etape_lue e ON e.de = l.vers WHERE l.nature = "
                "'releve_de' AND l.de NOT IN (SELECT id FROM rangement_lu WHERE role = 'principal' AND cle = 'maths')")[0][0]
    sans_for = [b.libelle[n] for (n,) in b.q("SELECT DISTINCT l.vers FROM lien l JOIN noeud n ON n.noeud_id = l.vers "
                                             "WHERE l.regle_id = 'mention_licence_annexe_2026' AND n.libelle LIKE '%,%' "
                                             "ORDER BY 1") if n not in b.fors]
    md += ["## 6. Pour information (rien à décider)", "",
           f"- {capes} formations hors maths (licences Informatique, double Économie-Informatique) voient désormais l'étape "
           "« CAPES de mathématiques » : le lien part des licences du fil (ligne L1, relue par toi, 11546 ; « toutes les "
           "licences permettent de s'inscrire », extrait F2) ; "
           "le lien est inchangé, ce sont les formations qui l'atteignent qui sont nouvelles.",
           f"- Mentions composées sans formation Onisep, donc sans métier (seulement leurs masters compatibles) : "
           f"{'; '.join(sans_for)}.",
           "- Insertion : aucun dispositif officiel pour les diplômes de santé (diplômes d'État, certificats, DTS) ; "
           "les BTS de santé relèvent d'InserJeunes, lot insertion.",
           "- PASS et LAS (800 formations) : hors de ces lots.", ""]

    # Annexe : écarts du témoin UAI.
    actions = lire_csv(ACTIONS)
    par_filiere = {(x["type"], x["filiere"]): x for x in table}
    ecarts = []
    uai_for = defaultdict(set)
    for r in actions:
        m = re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"])
        if m:
            uai_for[m.group(0)].add(r["ENS code UAI"])
    for fid, typ, fil, uai, etab, commune, dep in b.q("""
            SELECT f.id, f.type, f.filiere, f.uai, f.etablissement, l.commune, l.departement FROM formation f
            JOIN lien r ON r.de = f.id AND r.regle_id = 'correspondance_for_sante_2026'
            LEFT JOIN lieu l ON l.id = f.id AND l.rang = 1 ORDER BY f.id"""):
        x = par_filiere[(typ, fil)]
        if uai in uai_for[x["FOR"]]:
            continue
        ecarts.append({"fiche": fid, "filiere": fil, "etablissement": etab, "uai": uai, "commune": commune,
                       "FOR": x["FOR"], "motif_probable": motif_uai({"commune": commune, "departement": dep,
                                                                    "etablissement": etab},
                                                                    x["FOR"], actions)})
    ecrire_csv("annexe_ecarts_uai.csv", ecarts)
    md += [f"## Annexe : {len(ecarts)} formations de santé dont l'UAI ne porte pas la formation Onisep", "",
           "Témoin seul (décision de Jarvis du 07/10) : ces formations gardent leur lien. Motif probable calculé, pas lu.",
           "", tableau(ecarts, ["fiche", "filiere", "etablissement", "commune", "FOR", "motif_probable"]), ""]
    SORTIE.write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"sante": len(table), "mentions_info": len(mentions), "secondes": len(doubles),
                      "insertion": [len(tires), len(masters), len(par_mention)], "a_trancher": len(a_trancher),
                      "ecarts_uai": len(ecarts)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
