"""Tests Sprint 10 chantier A-1 — extension AnalystAgent avec champ `intent`.

Couvre :
- Schema PROFILE_UPDATE_TOOL_PARAMS contient bien `intent` avec type
  ['string', 'null']
- ANALYST_SYSTEM_PROMPT mentionne l'extraction intent
- _profile_update_tool_func gère le champ intent (None default + valeur)
- Backward compat : les autres champs préservés (regression sur PR #100)
"""
from __future__ import annotations

import pytest

from src.agents.hierarchical.analyst_agent import (
    ANALYST_SYSTEM_PROMPT,
    PROFILE_UPDATE_TOOL,
    PROFILE_UPDATE_TOOL_PARAMS,
    _profile_update_tool_func,
)


class TestSchemaContainsIntent:
    def test_intent_field_present(self):
        properties = PROFILE_UPDATE_TOOL_PARAMS["properties"]
        assert "intent" in properties

    def test_intent_type_is_nullable_string(self):
        intent_field = PROFILE_UPDATE_TOOL_PARAMS["properties"]["intent"]
        assert intent_field["type"] == ["string", "null"]

    def test_intent_description_references_taxonomy(self):
        """La description doit référencer la taxonomie + des exemples canonical names."""
        desc = PROFILE_UPDATE_TOOL_PARAMS["properties"]["intent"]["description"]
        assert "taxonomie" in desc.lower()
        assert "intent_taxonomy" in desc
        # Au moins un exemple canonical name (snake_case avec underscores)
        snake_examples = [
            "choix_post_bac_scientifique",
            "reorientation_l1_droit",
            "reconversion_dev_apres_emploi_non_tech",
        ]
        assert any(ex in desc for ex in snake_examples), (
            "Description doit donner des exemples canonical names snake_case"
        )

    def test_intent_not_in_required(self):
        """intent est optionnel (peut être null si ambigü)."""
        required = PROFILE_UPDATE_TOOL_PARAMS["required"]
        assert "intent" not in required


class TestSystemPromptMentionsIntent:
    def test_prompt_explains_intent_extraction(self):
        assert "intent" in ANALYST_SYSTEM_PROMPT.lower()
        assert "taxonomie" in ANALYST_SYSTEM_PROMPT.lower()

    def test_prompt_gives_canonical_examples(self):
        """Le prompt doit donner au moins 2-3 exemples canonical names."""
        # Au moins 1 exemple snake_case présent dans le prompt
        snake_case_examples = [
            "reorientation_l1_droit",
            "choix_post_bac_scientifique",
        ]
        assert any(ex in ANALYST_SYSTEM_PROMPT for ex in snake_case_examples)


class TestProfileUpdateToolFunc:
    def test_intent_passed_through(self):
        result = _profile_update_tool_func(
            niveau_scolaire="l1_droit",
            interets_detectes=[],
            contraintes=[],
            valeurs=[],
            questions_ouvertes=[],
            confidence=0.8,
            intent="reorientation_l1_droit",
        )
        assert result["intent"] == "reorientation_l1_droit"

    def test_intent_default_none(self):
        result = _profile_update_tool_func(
            interets_detectes=[],
            contraintes=[],
            valeurs=[],
            questions_ouvertes=[],
            confidence=0.5,
        )
        assert "intent" in result
        assert result["intent"] is None

    def test_intent_explicit_null_passed(self):
        result = _profile_update_tool_func(
            interets_detectes=[],
            contraintes=[],
            valeurs=[],
            questions_ouvertes=[],
            confidence=0.5,
            intent=None,
        )
        assert result["intent"] is None

    def test_other_fields_preserved_regression(self):
        """Régression PR #100 : tous les autres champs continuent de fonctionner."""
        result = _profile_update_tool_func(
            niveau_scolaire="terminale",
            age_estime=17,
            region="Occitanie",
            interets_detectes=["informatique"],
            contraintes=["alternance:true"],
            valeurs=["impact_societal"],
            questions_ouvertes=["quelle école"],
            confidence=0.9,
            intent="choix_post_bac_scientifique",
        )
        assert result["niveau_scolaire"] == "terminale"
        assert result["age_estime"] == 17
        assert result["region"] == "Occitanie"
        assert result["interets_detectes"] == ["informatique"]
        assert result["contraintes"] == ["alternance:true"]
        assert result["valeurs"] == ["impact_societal"]
        assert result["questions_ouvertes"] == ["quelle école"]
        assert result["confidence"] == 0.9
        assert result["intent"] == "choix_post_bac_scientifique"


class TestToolSchemaToolUsable:
    def test_tool_object_consistent(self):
        """PROFILE_UPDATE_TOOL doit avoir le même schema que les params."""
        assert PROFILE_UPDATE_TOOL.parameters == PROFILE_UPDATE_TOOL_PARAMS
