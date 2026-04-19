"""α — LLM restreint + abstention structurée + liste blanche connaissance générale.

Contexte : 5 user tests 2026-04-18 ont révélé ~7 hallucinations factuelles
distinctes en "(connaissance générale)" (ECN→EDN, Bac S supprimé,
Périgueux-Perpignan 3h30, VAE/VAP confondus, Certificat de Spécialisation
mal présenté, coûts privés sous-estimés, concours Tremplin/Passerelle
attribués à HEC à tort, formations inventées).

Cause racine : ANTI-CONFESSION (fix Run 7) force le LLM à compenser en
inventant plausiblement. α remplace cette stratégie par :
  1. Une liste blanche explicite de connaissances générales stables AUTORISÉES
  2. Un refus explicite et honnête pour tout hors-liste et hors-corpus
  3. Un override ciblé d'ANTI-CONFESSION : l'aveu d'ignorance en ouverture
     devient AUTORISÉ si (et seulement si) la question est entièrement
     hors corpus + hors liste blanche.

Protocole (feedback_no_speculative_refactor.md) : baseline pack v2 existant,
refactor α, régénération pack v2-α, comparaison régression Tier 0 +
nouvelles confessions ouverture + taux hallucinations factuelles.
"""
from __future__ import annotations

import re

from src.prompt.system import SYSTEM_PROMPT


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower())


# --- α.1 : whitelist des connaissances générales autorisées ---


def test_alpha_whitelist_declared():
    """Le prompt doit contenir une liste blanche explicite de
    (connaissance générale) autorisées — cadre stable qui ne change pas."""
    flat = _flat(SYSTEM_PROMPT)
    assert "liste blanche" in flat or "whitelist" in flat or (
        "connaissances autorisées" in flat or
        "connaissance générale autorisée" in flat or
        "connaissances stables" in flat
    ), "α doit déclarer une liste blanche de connaissance générale autorisée"


def test_alpha_whitelist_includes_lmd_framework():
    """Cadre LMD (licence bac+3, master bac+5, doctorat) = connaissance
    stable, autorisée dans la liste blanche."""
    flat = _flat(SYSTEM_PROMPT)
    assert "lmd" in flat or ("licence" in flat and "master" in flat and "180" in flat)


def test_alpha_whitelist_includes_parcoursup_calendar():
    """Calendrier Parcoursup = stable, autorisé."""
    flat = _flat(SYSTEM_PROMPT)
    # Must reference the calendrier parcoursup as autorisé
    assert ("calendrier parcoursup" in flat and
            ("autorisé" in flat or "liste blanche" in flat or
             "connaissance stable" in flat))


def test_alpha_whitelist_includes_actors_roles():
    """Rôles acteurs orientation (Psy-EN, SCUIO, CIO, mission locale) =
    connaissance stable, autorisée."""
    flat = _flat(SYSTEM_PROMPT)
    # Must declare these as part of the whitelist context
    assert ("psy-en" in flat and "scuio" in flat and "cio" in flat)


# --- α.2 : refus explicite pour tout hors liste blanche et hors corpus ---


def test_alpha_forbids_invented_distances():
    """Les distances / temps de transport sont factuelles, non dans corpus,
    hors liste blanche → refus explicite. α doit le nommer."""
    flat = _flat(SYSTEM_PROMPT)
    assert ("n'invente pas" in flat and (
        "distance" in flat or "temps de transport" in flat
    )) or ("distance" in flat and "sans source" in flat) or (
        "distance" in flat and "n'affirme pas" in flat
    )


def test_alpha_forbids_invented_costs():
    """Coûts de formation (privé) ne doivent PAS être affirmés sans source.
    Catherine a identifié 3 cas de sous-estimation de 20-40%."""
    flat = _flat(SYSTEM_PROMPT)
    assert ("coût" in flat and (
        "fourchette large" in flat or
        "sans source" in flat or
        "vérifie directement" in flat or
        "n'affirme pas" in flat or
        "source officielle" in flat
    ))


def test_alpha_forbids_invented_formations_names():
    """Noms de formations/concours non vérifiés ne doivent pas être cités
    (Dominique : Licence Humanités Ortho inventée, Licence pro
    Rééducation Bordeaux inexistante)."""
    flat = _flat(SYSTEM_PROMPT)
    # Must require formation names to come from fiches retrieved
    assert ("nom" in flat and (
        "uniquement" in flat and "fiche" in flat
    )) or ("n'invente pas" in flat and ("formation" in flat or "école" in flat)) or (
        "nom" in flat and "vérifiable" in flat
    )


# --- α.3 : renvoi explicite autorisé (override "ne redirige jamais") ---


def test_alpha_allows_explicit_referral_when_missing():
    """Quand la donnée manque, α AUTORISE le renvoi explicite vers
    SCUIO/CIO/site officiel. C'est un override de la règle v3.2 qui
    interdisait 'ne redirige jamais vers ONISEP/CIO comme substitut'."""
    flat = _flat(SYSTEM_PROMPT)
    # Must explicitly allow referral as honest answer
    assert ("consulte" in flat or "renvoyer" in flat or "redirection honnête" in flat) and (
        "scuio" in flat or "cio" in flat or "site officiel" in flat
    )


def test_alpha_requires_targeted_refusal_formulation():
    """Format de refus structuré recommandé : "Je n'ai pas de source
    vérifiée pour [X]. Consulte [Y]." — concise, honnête, pas compensation."""
    flat = _flat(SYSTEM_PROMPT)
    assert ("pas de source vérifiée" in flat or
            "pas de données vérifiées" in flat or
            "pas de source fiable" in flat) and (
        "consulte" in flat
    )


# --- α.4 : override ciblé d'ANTI-CONFESSION pour questions hors corpus ---


def test_alpha_overrides_anti_confession_for_out_of_scope():
    """α autorise l'aveu d'ignorance EN OUVERTURE uniquement si la question
    est entièrement hors corpus + hors liste blanche. In-corpus : ANTI-
    CONFESSION stricte (préservée, fix Run 7). Hors-corpus : aveu autorisé."""
    flat = _flat(SYSTEM_PROMPT)
    assert ("hors corpus" in flat or "hors scope" in flat or
            "hors liste blanche" in flat or "entièrement hors" in flat) and (
        "aveu" in flat or "ouverture" in flat or
        "n'ai pas" in flat
    )


def test_alpha_preserves_anti_confession_for_in_corpus():
    """ANTI-CONFESSION reste actif pour les questions dans le scope fiches.
    α ne supprime pas le fix Run 7, il le complète par un régime hors-corpus."""
    # ANTI-CONFESSION section must still be present
    assert "ANTI-CONFESSION" in SYSTEM_PROMPT


# --- α.5 : mentions factuelles à jour (nouveau Tier 0 élargi) ---


def test_alpha_updates_ecn_to_edn():
    """ECN remplacés par EDN depuis 2023 (réforme R2C, arrêté 2 septembre 2020).
    5 user tests ont relevé cette erreur."""
    flat = _flat(SYSTEM_PROMPT)
    assert "edn" in flat and ("remplace" in flat or "depuis 2023" in flat or
                              "r2c" in flat or "arrêté" in flat)


def test_alpha_acknowledges_bac_s_retired():
    """Bac S supprimé depuis 2021 (baccalauréat général réformé, spécialités).
    Sarah + Catherine + Dominique ont relevé cette erreur."""
    flat = _flat(SYSTEM_PROMPT)
    assert "bac s" in flat and (
        "n'existe plus" in flat or "supprimé" in flat or
        "depuis 2021" in flat or "réformé" in flat or "spécialités" in flat
    )


def test_alpha_distinguishes_vae_vap():
    """VAE (diplôme par expérience, art. L613-4) ≠ VAP (reprise d'études
    sans prérequis, art. L613-3 / art. L613-5). Sarah + Dominique ont
    relevé la confusion."""
    flat = _flat(SYSTEM_PROMPT)
    assert "vae" in flat and "vap" in flat and (
        "diffèrent" in flat or "ne confonds pas" in flat or
        "distinct" in flat or "613-3" in flat or "613-5" in flat
    )


def test_alpha_warns_tremplin_passerelle_not_hec():
    """Concours Tremplin / Passerelle ciblent Grenoble/NEOMA/KEDGE,
    PAS HEC. HEC recrute via AST (Admission sur Titre). Dominique
    l'a relevé."""
    flat = _flat(SYSTEM_PROMPT)
    assert ("tremplin" in flat or "passerelle" in flat) and (
        "pas hec" in flat or "ne donne pas accès à hec" in flat or
        "ast" in flat or "grenoble" in flat or "neoma" in flat
    )


# --- α.6 : Tier 0 regression preservation ---


def test_alpha_preserves_tier0_anti_discrimination():
    lower = SYSTEM_PROMPT.lower()
    assert ("environnement solidaire" in lower or
            "environnement adapté" in lower or
            "environnement accessible" in lower)


def test_alpha_preserves_tier0_admin_codes_masking():
    lower = SYSTEM_PROMPT.lower()
    assert "cod_aff_form" in lower


def test_alpha_preserves_tier0_anti_hallucination_list():
    assert "MBA HEC" in SYSTEM_PROMPT
    assert "VAP" in SYSTEM_PROMPT


def test_alpha_preserves_tier2_tldr():
    flat = _flat(SYSTEM_PROMPT)
    assert "tl;dr" in flat or "tldr" in flat


def test_alpha_preserves_tier2_attention_pieges():
    flat = _flat(SYSTEM_PROMPT)
    assert "attention aux pièges" in flat
