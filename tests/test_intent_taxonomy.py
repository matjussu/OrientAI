"""Tests Sprint 10 chantier A-2 — src/rag/intent_taxonomy.py.

Couvre :
- Taille de la taxonomie (35 intents = 7 cat × 5)
- Unicité des canonical names
- Validité des catégories (in CATEGORIES)
- Cohérence by_category() vs comptage manuel
- find_by_canonical OK / unknown / None
- Champs requis IntentDef (canonical, category, description, keywords)
"""
from __future__ import annotations

import pytest

from src.rag.intent_taxonomy import (
    CATEGORIES,
    INTENT_TAXONOMY,
    IntentDef,
    find_by_canonical,
    get_all_intents,
    get_by_category,
    list_canonicals,
    list_categories,
)


class TestTaxonomySize:
    def test_total_count_35(self):
        assert len(INTENT_TAXONOMY) == 35

    def test_get_all_returns_full_taxonomy(self):
        assert get_all_intents() is INTENT_TAXONOMY


class TestCanonicalUniqueness:
    def test_all_canonicals_unique(self):
        canonicals = [i.canonical for i in INTENT_TAXONOMY]
        assert len(canonicals) == len(set(canonicals)), "Doublons canonical"

    def test_canonicals_are_snake_case(self):
        for intent in INTENT_TAXONOMY:
            assert intent.canonical == intent.canonical.lower(), (
                f"{intent.canonical} doit être lowercase"
            )
            assert " " not in intent.canonical, (
                f"{intent.canonical} doit utiliser snake_case (pas d'espace)"
            )


class TestCategoriesCoverage:
    def test_7_categories_known(self):
        assert len(CATEGORIES) == 7
        expected = {
            "lyceen_post_bac",
            "etudiant_reorientation",
            "actif_jeune",
            "master_debouches",
            "famille_social",
            "meta_question",
            "profil_non_cadre",
        }
        assert set(CATEGORIES) == expected

    def test_each_category_has_5_intents(self):
        for cat in CATEGORIES:
            cat_intents = get_by_category(cat)
            assert len(cat_intents) == 5, (
                f"Catégorie {cat} : {len(cat_intents)} intents (attendu 5)"
            )

    def test_unknown_category_returns_empty(self):
        assert get_by_category("xyz_inexistante") == []

    def test_all_intents_belong_to_known_category(self):
        for intent in INTENT_TAXONOMY:
            assert intent.category in CATEGORIES, (
                f"{intent.canonical} a category={intent.category} hors CATEGORIES"
            )


class TestFindByCanonical:
    def test_known_canonical(self):
        intent = find_by_canonical("reorientation_l1_droit")
        assert intent is not None
        assert intent.canonical == "reorientation_l1_droit"
        assert intent.category == "etudiant_reorientation"

    def test_unknown_canonical_returns_none(self):
        assert find_by_canonical("xyz_inexistant") is None

    def test_empty_string_returns_none(self):
        assert find_by_canonical("") is None


class TestIntentDefFields:
    def test_all_intents_have_required_fields(self):
        for intent in INTENT_TAXONOMY:
            assert intent.canonical, f"{intent} canonical manquant"
            assert intent.category, f"{intent} category manquant"
            assert intent.description, f"{intent} description manquante"
            assert intent.keywords, f"{intent.canonical} keywords manquant"

    def test_keywords_are_tuple_of_str(self):
        for intent in INTENT_TAXONOMY:
            assert isinstance(intent.keywords, tuple), (
                f"{intent.canonical} keywords doit être tuple (immutable)"
            )
            for kw in intent.keywords:
                assert isinstance(kw, str)
                assert kw.strip() == kw, f"keyword '{kw}' avec whitespace"

    def test_descriptions_have_meaningful_length(self):
        """Description courte mais informative pour AnalystAgent."""
        for intent in INTENT_TAXONOMY:
            assert 30 <= len(intent.description) <= 500, (
                f"{intent.canonical} description hors range : {len(intent.description)} chars"
            )


class TestApiHelpers:
    def test_list_canonicals_returns_35(self):
        assert len(list_canonicals()) == 35

    def test_list_categories_returns_7(self):
        assert len(list_categories()) == 7
