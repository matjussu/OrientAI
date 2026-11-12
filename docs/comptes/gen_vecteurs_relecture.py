#!/usr/bin/env python3
"""Génère CONTRACT-vecteurs-relecture.json : les vecteurs du contrat v2 (comptage et conversations gardées).

Amendement au contrat des comptes v1 (CONTRACT.md, sections 2 et 4), conçu le 12/11/2026
(`_orientai-ref/recuperation-conversations-2026-11-12/CONTRACT.md`, ordre 2026-11-12-1319). Le fichier v1
(`CONTRACT-vecteurs.json`) n'est pas touché : les deux dépôts le gardent à l'octet.

Aucun vecteur n'est tapé à la main : billets, corps, signatures et tables de décision sortent de ce script. Les textes
des copies sont fictifs et écrits à la main ; aucune donnée réelle.

Secrets de test seulement. Jamais de secret réel ici.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from gen_vecteurs_contrat import CID, MAINTENANT, SECRET_AVIS, SECRET_BILLET, SUJET, TOUR, canonique, charge, signer_avis, signer_billet

SECRET_COPIE = "secret-de-test-copie-jamais-en-prod"

THEMES = ("claire", "parcoursup", "monmaster", "admission", "etudes_sante", "diplomes", "reorientation", "bourses", "cesure",
          "alternance", "international", "choisir", "chances", "comparer", "vie_etudiante", "hors_sujet")
# Étiquettes posées dans le texte. Les trois dernières sont proposées par C2 (CONCEPTION 4.2 les retire sans étiquette).
ETIQUETTES = {"prenom": "[prénom]", "nom": "[nom]", "email": "[e-mail]", "telephone": "[téléphone]", "numero": "[numéro]",
              "etablissement": "[son établissement]", "adresse": "[adresse]", "date_naissance": "[date de naissance]",
              "employeur": "[employeur]", "lien": "[lien]"}
# Outils du catalogue servi (v2s, `src/v2/outils.py` sur 758e27c7) ; tout autre nom rendu par le modèle part en `inconnu`.
OUTILS = ("chercher_formations", "chercher_masters", "trouver_formation", "lire_fiche", "comparer", "trouver_commune",
          "lister_valeurs", "mettre_a_jour_profil", "chercher_connaissance", "suites", "metiers", "inconnu")
RECHERCHES = ("chercher_formations", "chercher_masters", "trouver_formation", "chercher_connaissance", "suites", "metiers")
COPIE_MAX_OCTETS = 65_536


# ── A. Billet : `relecture`, champ facultatif d'un billet qui reste en v1 ──────────────────────────────────────────

def billets() -> list[dict]:
    def b(id_, cas, valide, effective=None, motif=None, anomalie=None, **surcharge):
        c = charge(**surcharge)
        d = {"id": id_, "cas": cas, "billet": signer_billet(c), "charge": c, "valide": valide}
        if valide:
            d["relecture_effective"] = effective
            d["anomalie"] = anomalie
        else:
            d["motif"] = motif
        return d

    return [
        b("BR1", "gratuit, case effective", True, True, relecture=True),
        b("BR2", "premium, case effective", True, True, classe="premium", relecture=True),
        b("BR3", "compte, case non effective", True, False, relecture=False),
        b("BR4", "champ absent : site d'avant le lot 0, aucune copie", True, False),
        b("BR5", "visiteur avec le bit levé : servi, jamais copié", True, False, anomalie="relecture_sans_compte",
          classe="sans_compte", mode="quota", relecture=True),
        b("BR6", "classe témoin avec le bit levé : servi, jamais copié", True, False, anomalie="relecture_temoin",
          classe="temoin", relecture=True),
        b("BR7", "en pause : le bit est porté tel quel (le tour peut finir en aide seule)", True, True, classe="premium",
          mode="pause", motif_pause="quarante", relecture=True),
        b("BR8", "bit en chaîne", False, motif="forme", relecture="true"),
        b("BR9", "bit en entier", False, motif="forme", relecture=1),
        b("BR10", "bit nul", False, motif="forme", relecture=None) | {"billet": signer_billet({**charge(), "relecture": None}),
                                                                    "charge": {**charge(), "relecture": None}},
        b("BR11", "charge en v 2 : le billet reste en v1, un moteur 758e27c7 refuse tout billet v 2", False, motif="forme",
          v=2, relecture=True),
    ]


# ── B. Avis de fin de tour v2 ──────────────────────────────────────────────────────────────────────────────────

def corps_v2(**surcharge) -> dict:
    base = {"v": 2, "tour_id": TOUR, "sujet": SUJET, "fin": "normale", "court_circuit": False, "erreur": None,
            "secours": "aucun", "sensible": False, "texte_envoye": True, "cout_usd": 0.1834, "version": "v2v",
            "latence_s": 21.4, "theme": "choisir", "sante_ecartee": False,
            "outils": ["trouver_formation", "lire_fiche"], "fiches_lues": 1, "rien_trouve": False, "reformulation": False}
    base.update(surcharge)
    return base


VIDE = {"outils": [], "fiches_lues": 0, "rien_trouve": False}


def avis_v2() -> list[dict]:
    """`site` : ce que le site fait. `solde` : le tour est soldé comme en v1. `comptage` : une ligne de comptage est écrite.
    Proposé par C2 : les champs v2 ne décident jamais du solde (un thème illisible ne doit pas casser la facturation)."""
    def a(id_, cas, corps, site="200", solde=True, comptage=True, secret=SECRET_AVIS, t=MAINTENANT, brut=None):
        texte = brut if brut is not None else canonique(corps)
        return {"id": id_, "cas": cas, "corps": texte, "signature": signer_avis(texte, t, secret), "site": site,
                "solde": solde, "comptage": comptage}

    return [
        a("AV1", "question répondue, deux outils, une fiche", corps_v2()),
        a("AV2", "hors sujet court-circuité", corps_v2(court_circuit=True, theme="hors_sujet", cout_usd=0.0004, latence_s=0.9, **VIDE)),
        a("AV3", "salutation court-circuitée : classée (thème claire)", corps_v2(court_circuit=True, theme="claire", cout_usd=0.0004, latence_s=0.8, **VIDE)),
        a("AV4", "E3 : crise seule (court-circuit et sensible) : thème hors_sujet, jamais classée par un modèle",
          corps_v2(court_circuit=True, sensible=True, theme="hors_sujet", cout_usd=0.0, latence_s=0.1, **VIDE)),
        a("AV5", "détresse avec question : classée normalement, sensible vrai",
          corps_v2(sensible=True, theme="reorientation", outils=["chercher_formations"], fiches_lues=0)),
        a("AV6", "santé de l'élève vue : sante_ecartee vrai, le tour reste compté",
          corps_v2(theme="choisir", sante_ecartee=True, outils=["chercher_formations", "lire_fiche", "lire_fiche"], fiches_lues=2)),
        a("AV7", "études de santé (pas la santé de l'élève) : sante_ecartee faux",
          corps_v2(theme="etudes_sante", outils=["chercher_formations", "lire_fiche"], fiches_lues=1)),
        a("AV8", "rien trouvé : toutes les recherches du tour sont vides",
          corps_v2(theme="vie_etudiante", outils=["chercher_connaissance", "chercher_connaissance"], fiches_lues=0, rien_trouve=True)),
        a("AV9", "une recherche vide puis une pleine : rien_trouve faux (définition C2)",
          corps_v2(outils=["chercher_formations", "chercher_formations", "lire_fiche"], fiches_lues=1)),
        a("AV10", "reformulation du tour précédent", corps_v2(theme="admission", reformulation=True)),
        a("AV11", "mur après le filtre : classé, aucun outil", corps_v2(fin="mur", texte_envoye=False, theme="parcoursup", cout_usd=0.0004, latence_s=0.7, **VIDE)),
        a("AV12", "E3 : aide seule (pause, détresse) : thème hors_sujet",
          corps_v2(fin="aide_seule", sensible=True, theme="hors_sujet", cout_usd=0.0, latence_s=0.1, **VIDE)),
        a("AV13", "panne du modèle après deux outils", corps_v2(fin="erreur", erreur="MODELE_EN_PANNE", texte_envoye=False, theme="bourses",
                                                                outils=["chercher_connaissance", "lire_fiche"], fiches_lues=1)),
        a("AV14", "outil inconnu rendu par le modèle : noté inconnu", corps_v2(outils=["inconnu", "chercher_formations"], fiches_lues=0)),
        a("AV15", "élève parti après le texte", corps_v2(fin="quitte", theme="comparer", outils=["comparer"], fiches_lues=3)),
        # Champs v2 illisibles : soldé comme en v1, pas de ligne de comptage, anomalie au journal du site.
        a("AV-R1", "thème hors de la liste", corps_v2(theme="sante"), solde=True, comptage=False),
        a("AV-R2", "champ v2 manquant (outils)", {k: v for k, v in corps_v2().items() if k != "outils"}, solde=True, comptage=False),
        a("AV-R3", "fiches_lues négatif", corps_v2(fiches_lues=-1), solde=True, comptage=False),
        a("AV-R4", "nom d'outil hors de la forme ^[a-z_]{1,40}$", corps_v2(outils=["Lire Fiche"]), solde=True, comptage=False),
        a("AV-R5", "plus de 40 outils", corps_v2(outils=["lire_fiche"] * 41, fiches_lues=1), solde=True, comptage=False),
        a("AV-R6", "sante_ecartee en chaîne", corps_v2(sante_ecartee="non"), solde=True, comptage=False),
        # Champs v1 illisibles : refus comme en v1.
        a("AV-R7", "fin inconnue (champ v1)", corps_v2(fin="interrompue"), site="400", solde=False, comptage=False),
        a("AV-R8", "v 3", corps_v2(v=3), site="400", solde=False, comptage=False),
        a("AV-R9", "signé avec le secret des copies", corps_v2(), site="401", solde=False, comptage=False, secret=SECRET_COPIE),
        a("AV-R10", "horodatage trop ancien (301 s)", corps_v2(), site="401", solde=False, comptage=False, t=MAINTENANT - 301),
    ]


# ── C. Copie d'un tour ─────────────────────────────────────────────────────────────────────────────────────────

def retraits(**n) -> dict:
    return {k: n.get(k, 0) for k in ETIQUETTES}


QUESTION_AVANT = ("Bonjour, je m'appelle Léa Martin, je suis en terminale au lycée Jean-Jaurès à Montreuil. Mon mail c'est "
                  "lea.martin93@exemple.fr. La licence de psycho à Nanterre, c'est accessible avec 12 de moyenne ?")
REPONSE_AVANT = ("Léa, la licence de psychologie de l'université Paris Nanterre est une formation non sélective : avec 12 de "
                 "moyenne, ton dossier entre dans ce qu'elle reçoit habituellement. Depuis Montreuil, Nanterre se rejoint en RER A.")


def copie(**surcharge) -> dict:
    base = {"v": 1, "tour_id": TOUR,
            "question": ("Bonjour, je m'appelle [prénom] [nom], je suis en terminale au [son établissement] à Montreuil. Mon mail "
                         "c'est [e-mail]. La licence de psycho à Nanterre, c'est accessible avec 12 de moyenne ?"),
            "reponse": ("[prénom], la licence de psychologie de l'université Paris Nanterre est une formation non sélective : avec 12 "
                        "de moyenne, ton dossier entre dans ce qu'elle reçoit habituellement. Depuis Montreuil, Nanterre se rejoint en RER A."),
            "retraits": retraits(prenom=2, nom=1, email=1, etablissement=1),
            # Pas de `outils` dans la copie (validation de C1, 12/11) : une seule source, `etapes[].outil`.
            "theme": "chances", "fiches": ["fiche-0001"],
            "rien_trouve": False, "reformulation": False,
            "etapes": [{"outil": "trouver_formation", "args": {"q": "licence psychologie Nanterre"}, "n": 3},
                       {"outil": "lire_fiche", "args": {"ids": ["fiche-0001"]}, "n": 1}],
            "cout_usd": 0.1834, "latence_s": 21.4, "version": "v2v",
            # Amendement H (12/11) : 12 caractères hexadécimaux chacun. Valeurs DE TEST ; en prod, celles de /health.
            "consigne_classement_sha": "aaaaaaaaaaaa", "caviardage_sha": "bbbbbbbbbbbb"}
    base.update(surcharge)
    return base


def copies() -> list[dict]:
    """`site` : 204 écrit, 204 refusé (le moteur ne sait pas pourquoi), 400 forme, 401 signature, 413 trop gros.
    `ecrit` : la copie entre dans la table chiffrée, conditions de CONCEPTION 4.1 tenues en base."""
    def c(id_, cas, corps, site="204", ecrit=True, secret=SECRET_COPIE, t=MAINTENANT, brut=None):
        texte = brut if brut is not None else canonique(corps)
        return {"id": id_, "cas": cas, "corps": texte, "signature": signer_avis(texte, t, secret), "entete": "x-clairiere-copie",
                "site": site, "ecrit": ecrit}

    long_ = "x" * (COPIE_MAX_OCTETS + 1)
    return [
        c("CP1", "copie valide, la réponse suit la question (prénom retiré des deux côtés)", copie()),
        c("CP2", "hors sujet court-circuité : texte figé gardé, aucun outil",
          copie(question="Tu peux me donner une recette de crêpes ?", reponse="Je suis là pour l'orientation : formations, "
                "admissions, métiers. Pour une recette, je ne suis pas la bonne adresse.", retraits=retraits(), theme="hors_sujet",
                fiches=[], etapes=[], cout_usd=0.0004, latence_s=0.9)),
        c("CP3", "rien trouvé : la trace dit ce que Claire a cherché",
          copie(question="Il y a des résidences étudiantes pas chères à Albi ?", reponse="Je n'ai pas de données sur les "
                "résidences d'Albi. Le Crous de Toulouse gère celles du Tarn : c'est là qu'il faut regarder.", retraits=retraits(),
                theme="vie_etudiante", fiches=[], rien_trouve=True,
                etapes=[{"outil": "chercher_connaissance", "args": {"q": "résidence étudiante Albi Crous"}, "n": 0}])),
        c("CP4", "numéros retirés : INE et téléphone",
          copie(question="Mon INE c'est [numéro] et mon numéro [téléphone], vous pouvez vérifier mon dossier Parcoursup ?",
                reponse="Je n'ai pas accès aux dossiers Parcoursup : seule la plateforme, avec tes identifiants, te le montre.",
                retraits=retraits(numero=1, telephone=1), theme="parcoursup", fiches=[], etapes=[])),
        c("CP-R1", "signée avec le secret des avis", copie(), site="401", ecrit=False, secret=SECRET_AVIS),
        c("CP-R2", "horodatage trop ancien (301 s)", copie(), site="401", ecrit=False, t=MAINTENANT - 301),
        c("CP-R3", "clé en trop (compte_id) : forme stricte, aucune clé inconnue", {**copie(), "compte_id": "7f3a9c10"}, site="400", ecrit=False),
        c("CP-R4", "étiquette de retrait inconnue", copie(retraits={**retraits(prenom=2, nom=1, email=1, etablissement=1), "ville": 1}),
          site="400", ecrit=False),
        c("CP-R5", "thème hors de la liste", copie(theme="sante"), site="400", ecrit=False),
        c("CP-R6", "corps au-delà de 64 Kio : le moteur ne l'envoie jamais", copie(reponse=long_), site="413", ecrit=False),
        c("CP-R7", "filet du site : une adresse e-mail restée dans le texte, refusée sans le dire",
          copie(question=QUESTION_AVANT.replace("Léa Martin", "[prénom] [nom]").replace("lycée Jean-Jaurès", "[son établissement]")),
          site="204", ecrit=False),
        c("CP-R9", "amendement H : empreinte absente", {k: v for k, v in copie().items() if k != "caviardage_sha"}, site="400", ecrit=False),
        c("CP-R10", "amendement H : empreinte qui n'est pas de l'hexadécimal sur 12", copie(consigne_classement_sha="v8"), site="400", ecrit=False),
        c("CP-R8", "filet du site : un numéro de téléphone resté dans la réponse",
          copie(reponse="Appelle le 06 12 34 56 78 pour en parler."), site="204", ecrit=False),
    ]


def exemple_caviardage() -> dict:
    """Illustration pour les relecteurs : ce que le moteur avait avant de retirer (CP1). Jamais dans un corps envoyé."""
    return {"question_avant": QUESTION_AVANT, "reponse_avant": REPONSE_AVANT, "copie": "CP1",
            "garde": ["Montreuil (ville de résidence, décision 5)", "Nanterre, université Paris Nanterre (formation demandée)",
                      "terminale (classe)", "12 de moyenne (note)"]}


# ── Décision d'envoi d'une copie (moteur) ──────────────────────────────────────────────────────────────────────

def doit_copier(variable: str, secret: bool, relecture: bool, classe: str, fin: str, court_circuit: bool, sensible: bool,
                sante: bool, souillee_avant: bool, erreur: str | None, avis: int | None) -> bool:
    """Toutes les conditions, sans exception. `souillee_avant` : santé ou détresse vue plus tôt dans la conversation, dans la
    mémoire du moteur (2 h). `avis` : statut HTTP rendu à l'avis du même tour (None : pas de réponse)."""
    return (variable == "copie" and secret and relecture and classe not in ("sans_compte", "temoin")
            and fin == "normale" and erreur is None and not sensible and not sante and not souillee_avant and avis == 200)


def envois() -> list[dict]:
    ok = dict(variable="copie", secret=True, relecture=True, classe="gratuit", fin="normale", court_circuit=False,
              sensible=False, sante=False, souillee_avant=False, erreur=None, avis=200)
    cas = [("tout tient", {}),
           ("hors sujet court-circuité", {"court_circuit": True}),
           ("réponse de secours (échéance) : l'élève l'a lue", {}),
           ("variable absente", {"variable": "off"}),
           ("variable en comptage seul", {"variable": "comptage"}),
           ("variable inconnue (faute de frappe) : lue comme off", {"variable": "copy"}),
           ("secret des copies absent", {"secret": False}),
           ("bit relecture faux", {"relecture": False}),
           ("visiteur (bit levé par erreur)", {"classe": "sans_compte"}),
           ("classe témoin", {"classe": "temoin"}),
           ("crise seule", {"court_circuit": True, "sensible": True}),
           ("détresse avec question", {"sensible": True}),
           ("santé de l'élève dans ce tour", {"sante": True}),
           ("santé ou détresse plus tôt dans la conversation", {"souillee_avant": True}),
           ("panne du modèle", {"fin": "erreur", "erreur": "MODELE_EN_PANNE"}),
           ("élève parti", {"fin": "quitte"}),
           ("mur", {"fin": "mur"}),
           ("aide seule", {"fin": "aide_seule", "sensible": True}),
           ("avis refusé (400)", {"avis": 400}),
           ("avis tour inconnu (404)", {"avis": 404}),
           ("avis sans réponse", {"avis": None})]
    return [{"cas": nom, **ok, **s, "copie": doit_copier(**{**ok, **s})} for nom, s in cas]


# ── E1. Signalement : le moteur rend le thème du tour (décision du 12/11, proposition de C1) ─────────────────────

MEMOIRE_THEME_S = 7200   # la mémoire des conversations du moteur : 2 h (politique, section 4)


def signalements() -> list[dict]:
    """Réponse de `POST /v2/signalements` : `id` comme avant, plus `theme`. « inconnu » est une valeur de CETTE réponse
    seulement (le tour a quitté la mémoire du moteur, ou il n'y est jamais passé) ; l'avis n'en porte jamais."""
    return [
        {"cas": "tour classé, signalé 10 minutes après", "tour_id": TOUR, "theme_au_tour": "chances", "age_s": 600,
         "statut": 201, "reponse": {"id": "<uuid>", "theme": "chances"}},
        {"cas": "tour de crise court-circuité (E3)", "tour_id": TOUR, "theme_au_tour": "hors_sujet", "age_s": 60,
         "statut": 201, "reponse": {"id": "<uuid>", "theme": "hors_sujet"}},
        {"cas": "même tour signalé deux fois : même id, même thème", "tour_id": TOUR, "theme_au_tour": "chances", "age_s": 900,
         "statut": 200, "reponse": {"id": "<uuid du premier>", "theme": "chances"}},
        {"cas": "signalé après la fin de la mémoire (2 h et 1 s)", "tour_id": TOUR, "theme_au_tour": "chances",
         "age_s": MEMOIRE_THEME_S + 1, "statut": 201, "reponse": {"id": "<uuid>", "theme": "inconnu"}},
        {"cas": "tour jamais vu (redémarrage du moteur entre le tour et le signalement)", "tour_id": "tourZZZZZZZZZZZZZZZZZZZZZZZZZZZZ",
         "theme_au_tour": None, "age_s": 30, "statut": 201, "reponse": {"id": "<uuid>", "theme": "inconnu"}},
        {"cas": "ORIENTIA_RELECTURE=off : la réponse du contrat C3, sans la clé theme (fusion neutre)", "tour_id": TOUR,
         "theme_au_tour": None, "age_s": 30, "statut": 201, "reponse": {"id": "<uuid>"}},
    ]


# ── D. Effacements (site seul) ─────────────────────────────────────────────────────────────────────────────────

def effacements() -> list[dict]:
    return [
        {"cas": "avis sensible sur une conversation qui a des copies", "efface": "conversation", "marque": True},
        {"cas": "avis sante_ecartee sur une conversation qui a des copies", "efface": "conversation", "marque": True},
        {"cas": "copie qui arrive pour une conversation marquée (santé ou détresse)", "efface": None, "ecrit": False},
        {"cas": "tour soldé en panne sans avis (10 min) : proposé C2, on ne sait pas s'il était sensible", "efface": "conversation", "marque": True},
        {"cas": "l'élève décoche la case", "efface": "eleve", "meme_transaction": True},
        {"cas": "suppression du compte ou effacement pour inactivité", "efface": "eleve", "meme_transaction": True},
        {"cas": "copie de plus de 12 mois", "efface": "copie", "tache": "quotidienne"},
    ]


def main() -> None:
    sortie = {"_": "Généré par gen_vecteurs_relecture.py. Ne pas éditer à la main.",
              "secrets_de_test": {"billet": SECRET_BILLET, "avis": SECRET_AVIS, "copie": SECRET_COPIE},
              "maintenant": MAINTENANT, "cid": CID, "themes": list(THEMES), "etiquettes": ETIQUETTES, "outils": list(OUTILS),
              "recherches": list(RECHERCHES), "copie_max_octets": COPIE_MAX_OCTETS,
              "billets": billets(), "avis": avis_v2(), "copies": copies(), "exemple_caviardage": exemple_caviardage(),
              "envois": envois(), "effacements": effacements(),
              "signalements": signalements(), "themes_signalement": list(THEMES) + ["inconnu"]}
    chemin = Path(__file__).with_name("CONTRACT-vecteurs-relecture.json")
    chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(chemin, hashlib.sha256(chemin.read_bytes()).hexdigest()[:12], len(sortie["billets"]), len(sortie["avis"]),
          len(sortie["copies"]), len(sortie["envois"]))


if __name__ == "__main__":
    main()
