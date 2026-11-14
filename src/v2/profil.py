"""Le profil de l'élève (contrat du cerveau, section 4 ; CONTRAT-etape3, section 3).

Retenu le temps de la conversation, côté serveur, réinjecté au modèle à chaque message. Pas de nom, pas d'e-mail,
pas de lycée nominatif : `extra="forbid"` refuse tout champ hors liste.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Statut = Literal["lyceen", "etudiant", "parent", "reorientation"]
Niveau = Literal["premiere", "terminale", "bac_obtenu", "bac+1", "bac+2", "bac+3", "bac+4", "bac+5"]
VoieBac = Literal["generale", "sti2d", "st2s", "stmg", "stl", "std2a", "stav", "sthr", "s2tmd", "professionnelle"]
# Enseignements de spécialité de la voie générale et les deux options de maths. Liste écrite de mémoire le 25/09,
# non relue contre eduscol : supposée. Une spécialité absente est refusée avec les valeurs proches.
Specialite = Literal["mathematiques", "physique_chimie", "svt", "nsi", "ses", "hggsp", "hlp", "llcer", "llca",
                     "sciences_ingenieur", "biologie_ecologie", "arts", "eppcs", "maths_complementaires",
                     "maths_expertes"]


class _Champs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    statut: Statut | None = None
    niveau_actuel: Niveau | None = None
    voie_bac: VoieBac | None = None
    specialite_bac_pro: str | None = Field(None, max_length=80, description="spécialité d'un bac pro, ex. CIEL, ASSP")
    specialites: list[Specialite] | None = Field(None, max_length=4)
    moyenne: float | None = Field(None, ge=0, le=20)
    moyenne_detail: str | None = Field(None, max_length=80, description="ex. « 16 en maths »")
    commune: str | None = Field(None, max_length=80, description="nom de la commune de l'élève")
    mobilite_km: int | None = Field(None, ge=0, le=300, description="distance maximale acceptée, en km")
    pret_a_partir: bool | None = None
    budget: Literal["serre", "moyen", "indifferent"] | None = None
    alternance: Literal["souhaitee", "indifferente", "exclue"] | None = None
    interets: list[str] | None = Field(None, max_length=10)
    a_eviter: list[str] | None = Field(None, max_length=10, description="ce que l'élève exclut (jamais une inclusion)")

    @field_validator("interets", "a_eviter")
    @classmethod
    def _courts(cls, v: list[str] | None) -> list[str] | None:
        if v is not None and any(len(x) > 60 for x in v):
            raise ValueError("chaque entrée fait au plus 60 caractères")
        return v


class MettreAJourProfil(_Champs):
    """Enregistre ce que l'élève a dit de lui. Ne renseigner que ce qu'il a dit ; un champ absent reste inchangé."""


# Étape 5 (docs/cerveau/etape5/CONTRAT-etape5.md, choix E5-2 à E5-4 de Matteo, 10922) : le schéma envoyé au modèle par
# la version v2e5 seulement. Les versions antérieures gardent `MettreAJourProfil`, à l'identique (section 13.5).
NiveauE5 = Literal["seconde", "premiere", "terminale", "bac_obtenu", "bac+1", "bac+2", "bac+3", "bac+4", "bac+5"]
SANS_NOM = "jamais un nom de personne ni le nom d'un établissement que l'élève fréquente"


class MettreAJourProfilE5(_Champs):
    """Enregistre ce que l'élève a dit de lui. Ne renseigner que ce qu'il a dit ; un champ absent reste inchangé. Une
    valeur refusée n'empêche pas d'enregistrer les autres : l'outil dit laquelle, avec les valeurs admises."""

    niveau_actuel: NiveauE5 | None = None
    commune: str | None = Field(None, max_length=80, description="commune où l'élève vit ou étudie aujourd'hui "
                                "(« je suis en L1 à Lyon 3 » : Lyon)")
    pret_a_partir: bool | None = Field(None, description="false si l'élève veut rester près de chez lui (« pas loin », "
                                       "« rester dans ma région ») ; true s'il accepte de partir loin")
    zone_visee: list[str] | None = Field(None, max_length=10, description="lieux où l'élève veut étudier quand ils "
                                         "diffèrent de sa commune : régions, départements (leur numéro, ex. 23) ou "
                                         "communes (« rester en Bretagne », « je vise Toulouse »)")
    interets: list[str] | None = Field(None, max_length=10, description=SANS_NOM)
    a_eviter: list[str] | None = Field(None, max_length=10, description="ce que l'élève exclut (jamais une inclusion) ; "
                                       + SANS_NOM)

    @field_validator("zone_visee")
    @classmethod
    def _zones_courtes(cls, v: list[str] | None) -> list[str] | None:
        if v is not None and any(len(x) > 80 for x in v):
            raise ValueError("chaque lieu fait au plus 80 caractères")
        return v


class Profil(_Champs):
    niveau_actuel: NiveauE5 | None = None
    code_insee: str | None = None
    # Lieux visés résolus par l'outil : {"region": nom} | {"departement": code} | {"commune": nom, "code_insee": code}.
    zone_visee: list[dict] | None = None
    formations_citees: list[str] = Field(default_factory=list)
    # Mémoire de l'élève, décision 1 (CONTRAT-memoire v1.4, section 4) : écrits seulement par l'outil de la v2w, lus par
    # la reprise et la mémoire ; vides pour les versions d'avant, qui ne les rendent jamais au modèle.
    projet: str | None = Field(None, max_length=120)
    voeux: list[str] | None = Field(None, max_length=10)

    @field_validator("voeux")
    @classmethod
    def _voeux_courts(cls, v: list[str] | None) -> list[str] | None:
        if v is not None and any(len(x) > 120 for x in v):
            raise ValueError("chaque vœu fait au plus 120 caractères")
        return v

    def fusionner(self, maj: _Champs, code_insee: str | None = None, zone_visee: list[dict] | None = None) -> "Profil":
        donnees = self.model_dump()
        donnees.update({k: v for k, v in maj.model_dump().items() if v is not None and k != "zone_visee"})
        if maj.commune is not None:
            donnees["code_insee"] = code_insee
        if zone_visee is not None:
            donnees["zone_visee"] = zone_visee
        return Profil(**donnees)

    def citer(self, ids: list[str]) -> None:
        for i in ids:
            if i not in self.formations_citees:
                self.formations_citees.append(i)

    def pour_le_modele(self) -> dict:
        return {k: v for k, v in self.model_dump().items() if v not in (None, [], "")}


# v2w, mémoire de l'élève (CONTRAT-memoire v1.4, 4 et 5.5 ; PLAN-MOTEUR v1.1, 2.2 et 2.4) : le schéma envoyé au modèle par
# la v2w seulement ; les versions d'avant gardent `MettreAJourProfilE5` à l'octet. La phrase sur la santé suit `SANS_NOM`.
SANS_SANTE = "jamais la santé de l'élève ou d'un proche (handicap, trouble, maladie, suivi, aménagement)"


class MettreAJourMemoire(MettreAJourProfilE5):
    """Enregistre ce que l'élève a dit de lui. Ne renseigner que ce qu'il a dit ; un champ absent reste inchangé. Une
    valeur refusée n'empêche pas d'enregistrer les autres : l'outil dit laquelle, avec les valeurs admises. Une liste
    ajoute ses éléments nouveaux et n'en retire aucun. Jamais la santé de l'élève ou d'un proche."""

    interets: list[str] | None = Field(None, max_length=10, description=SANS_NOM + " ; " + SANS_SANTE)
    a_eviter: list[str] | None = Field(None, max_length=10, description="ce que l'élève exclut (jamais une inclusion) ; "
                                       + SANS_NOM + " ; " + SANS_SANTE)
    projet: str | None = Field(None, max_length=120, description="le métier ou le projet que l'élève vise ; " + SANS_SANTE)
    voeux: list[str] | None = Field(None, max_length=10, description="formations qu'il a demandées ou compte demander ; "
                                    + SANS_SANTE)
    oublier: list[str] | None = Field(None, max_length=5, description="ce que l'élève dit ne plus être vrai : un champ "
                                      "(« commune ») ou un champ et une valeur (« interets:médecine »)")

    @field_validator("voeux")
    @classmethod
    def _voeux_courts(cls, v: list[str] | None) -> list[str] | None:
        if v is not None and any(len(x) > 120 for x in v):
            raise ValueError("chaque vœu fait au plus 120 caractères")
        return v


class MaListe(BaseModel):
    """Ajoute à Ma liste de l'élève une formation qu'il demande d'ajouter ou qui l'intéresse nettement, ou en retire une,
    seulement quand il le demande. Seulement des identifiants de fiche déjà rendus par un outil dans cette conversation."""

    model_config = ConfigDict(extra="forbid")

    action: Literal["ajouter", "retirer"]
    ids: list[str] = Field(min_length=1, max_length=3, description="identifiants de fiche, ex. psup:8343")
