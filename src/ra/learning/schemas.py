"""Schemas for authored content (content/*.yaml), validated with Pydantic.

Field names follow the Swedish content files (ASCII spelling): a lesson has
the four mandatory fields vad, varfor, hur and nar. Every model is frozen and
rejects unknown fields, so a misspelt key in a content file is an error.
"""

import datetime as dt
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Status = Literal["utkast", "publicerad"]
ExerciseType = Literal[
    "kontering", "berakning", "klassificering", "hitta_felet", "avstamning", "resonemang",
    "kedja",
]
Difficulty = Literal["grund", "medel", "avancerad"]
NormType = Literal["lag", "förordning", "allmänt råd", "vägledning", "myndighetsinformation"]
DocumentKind = Literal[
    "kundfaktura", "kreditfaktura", "leverantorsfaktura", "kvitto", "kontoutdrag",
    "lonespecifikation", "hyresavi", "internt_underlag", "resultatrakning", "balansrakning",
]

NonEmpty = Annotated[str, Field(min_length=1)]
MIN_EXERCISES_PER_LESSON = 3


class _Content(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class RangeSpec(_Content):
    """A sampled integer parameter: min, max and step (öre for amounts)."""

    min: int
    max: int
    steg: int = Field(default=1, gt=0)

    @model_validator(mode="after")
    def _ordered(self) -> "RangeSpec":
        if self.min > self.max:
            raise ValueError("min must not exceed max")
        return self


ParamSpec = RangeSpec | tuple[str | int, ...]


class Skill(_Content):
    """Kompetens, for example B2 Leverantörsfakturor. A skill with status utkast is hidden
    with the draft lessons that train it."""

    id: NonEmpty
    namn: NonEmpty
    modul: NonEmpty
    status: Status = "publicerad"


class RoleTarget(_Content):
    """Rollmål: the skills a role needs at Kompetent."""

    id: NonEmpty
    namn: NonEmpty
    kompetenser: tuple[NonEmpty, ...] = Field(min_length=1)
    status: Status = "publicerad"


class SkillCatalogue(_Content):
    kompetenser: tuple[Skill, ...] = Field(min_length=1)
    roller: tuple[RoleTarget, ...] = ()


class Module(_Content):
    """Modul, for example M3 Löpande bokföring; lessons refer to it by id."""

    id: NonEmpty
    titel: NonEmpty
    beskrivning: NonEmpty
    status: Status = "publicerad"


class ModuleFile(_Content):
    moduler: tuple[Module, ...] = Field(min_length=1)


class ClassificationItem(_Content):
    """One item to place in a category in a klassificering exercise."""

    text: NonEmpty
    kategori: NonEmpty
    konto: int | None = None


class ChainStep(_Content):
    """One transaction in a kedja: its recipe, narrowed parameters, parameters taken from
    the step before (``koppling``: parameter name to that step's figure or parameter) and
    its date as days after the first step."""

    recept: NonEmpty
    parametrar: dict[str, ParamSpec] = Field(default_factory=dict)
    koppling: dict[str, NonEmpty] = Field(default_factory=dict)
    dagar: int = Field(default=0, ge=0)


class Exercise(_Content):
    """One exercise. Figures come from the recipe; content never holds a key amount.

    kontering, berakning and hitta_felet name a recipe; avstamning builds its own
    month from the payment recipes.
    berakning names the recipe figure to compute in ``svar``.
    klassificering lists ``poster`` and ``kategorier``.
    resonemang lists ``alternativ`` and the index of the right one in ``ratt``, and
    in ``forklaringar`` why each wrong alternative is wrong, by its index.
    kedja lists two or more ``steg``, each booked as its own verifikation.
    """

    id: NonEmpty
    typ: ExerciseType
    kompetens: NonEmpty
    niva: Difficulty
    regel: NonEmpty
    tips: NonEmpty
    uppgift: str | None = None
    recept: str | None = None
    dokument: str | None = None
    parametrar: dict[str, ParamSpec] = Field(default_factory=dict)
    svar: str | None = None
    fraga: str | None = None
    kategorier: tuple[NonEmpty, ...] = ()
    poster: tuple[ClassificationItem, ...] = ()
    alternativ: tuple[NonEmpty, ...] = ()
    ratt: int | None = None
    forklaringar: dict[int, NonEmpty] = Field(default_factory=dict)
    steg: tuple[ChainStep, ...] = ()

    @model_validator(mode="after")
    def _fields_for_type(self) -> "Exercise":
        needs_recipe = self.typ in ("kontering", "berakning", "hitta_felet")
        if needs_recipe and not self.recept:
            raise ValueError(f"{self.typ} needs a recept")
        if self.typ == "kedja" and (len(self.steg) < 2 or self.recept):
            raise ValueError("kedja needs at least two steg and no recept of its own")
        if self.steg and self.typ != "kedja":
            raise ValueError("only kedja has steg")
        if self.steg and self.steg[0].koppling:
            raise ValueError("the first steg has no step before it to take values from")
        if self.typ == "berakning" and not self.svar:
            raise ValueError("berakning needs svar (the recipe figure to compute)")
        if self.typ == "klassificering":
            if not self.poster or not self.kategorier:
                raise ValueError("klassificering needs poster and kategorier")
            unknown = {p.kategori for p in self.poster} - set(self.kategorier)
            if unknown:
                raise ValueError(f"poster use unknown kategorier: {sorted(unknown)}")
        if self.typ == "resonemang":
            if not self.fraga or len(self.alternativ) < 2 or self.ratt is None:
                raise ValueError("resonemang needs fraga, at least two alternativ and ratt")
            if not 0 <= self.ratt < len(self.alternativ):
                raise ValueError("ratt must point at one of the alternativ")
            wrong = set(range(len(self.alternativ))) - {self.ratt}
            if set(self.forklaringar) - wrong:
                raise ValueError("forklaringar must explain wrong alternativ, by index")
        return self


class WorkedExample(_Content):
    """Visa: a worked example computed by a recipe with fixed parameters.

    ``motivering`` gives, per account in the example, one line on why the row is on its
    side; the validator checks it names exactly the example's accounts and holds no amount.
    """

    text: NonEmpty
    recept: NonEmpty
    datum: dt.date
    parametrar: dict[str, str | int] = Field(default_factory=dict)
    motivering: dict[int, NonEmpty] = Field(default_factory=dict)


class Lesson(_Content):
    """Lektion with the four mandatory fields, an example, exercises and a check.

    ``forenkling`` states what the lesson simplifies; it is shown in a box headed
    "Förenklat exempel".
    """

    id: NonEmpty
    modul: NonEmpty
    titel: NonEmpty
    status: Status
    kompetenser: tuple[NonEmpty, ...] = Field(min_length=1)
    vad: NonEmpty
    varfor: NonEmpty
    hur: NonEmpty
    nar: NonEmpty
    regler: tuple[NonEmpty, ...] = Field(min_length=1)
    forenkling: str | None = None
    sammanfattning: tuple[NonEmpty, ...] = ()
    exempel: WorkedExample
    ovningar: tuple[Exercise, ...] = Field(min_length=MIN_EXERCISES_PER_LESSON)
    kontroll: tuple[Exercise, ...] = Field(min_length=1)


class Rule(_Content):
    """Regel in the Regelbibliotek: a law, norm or guidance with its official source."""

    id: NonEmpty
    namn: NonEmpty
    lagrum: NonEmpty
    normtyp: NormType
    titel: NonEmpty
    forklaring: NonEmpty
    exempel: NonEmpty
    i_praktiken: NonEmpty
    kalla: NonEmpty
    kontrollerad: dt.date
    status: Status


class RuleFile(_Content):
    regler: tuple[Rule, ...] = Field(min_length=1)


class TemplateRow(_Content):
    """A document row: text (may hold {placeholders} from recipe figures) and a figure key."""

    text: NonEmpty
    belopp: NonEmpty


class DocumentTemplate(_Content):
    """Underlag for a recipe: how its figures are shown as a document."""

    id: NonEmpty
    dokument: DocumentKind
    titel: NonEmpty
    motpart: NonEmpty
    text: str = ""
    rader: tuple[TemplateRow, ...] = Field(min_length=1)
    summor: tuple[TemplateRow, ...] = ()


class TemplateFile(_Content):
    mallar: tuple[DocumentTemplate, ...] = Field(min_length=1)


class GlossaryTerm(_Content):
    """Term in ordlista.yaml with a one sentence definition and the English term."""

    term: NonEmpty
    definition: NonEmpty
    engelska: NonEmpty


class Glossary(_Content):
    termer: tuple[GlossaryTerm, ...] = Field(min_length=1)


class GuideEntry(_Content):
    """Konteringsguide entry: a common transaction, its lesson and rule, and the recipe that
    computes the example verifikation from fixed parameters."""

    id: NonEmpty
    grupp: NonEmpty
    titel: NonEmpty
    text: NonEmpty
    lektion: NonEmpty
    regel: NonEmpty
    recept: NonEmpty
    datum: dt.date
    parametrar: dict[str, str | int] = Field(default_factory=dict)


class Guide(_Content):
    poster: tuple[GuideEntry, ...] = Field(min_length=1)


class Placement(_Content):
    """Placeringstest: exercises in the order of the course, one for each larger step."""

    ovningar: tuple[NonEmpty, ...] = Field(min_length=1)


class Exam(_Content):
    """Prov: ``antal`` items drawn by seed from a pool, graded at submission.

    The pool is the named exercises plus every exercise of the named skills;
    the loader checks that it holds at least ``antal`` exercises.
    """

    id: NonEmpty
    titel: NonEmpty
    modul: str | None = None
    antal: int = Field(gt=0)
    godkant_procent: int = Field(ge=0, le=100)
    ovningar: tuple[NonEmpty, ...] = ()
    kompetenser: tuple[NonEmpty, ...] = ()
    status: Status

    @model_validator(mode="after")
    def _has_pool(self) -> "Exam":
        if not self.ovningar and not self.kompetenser:
            raise ValueError("an exam needs ovningar or kompetenser to draw from")
        return self


BadgeRuleType = Literal["ratt_kontering", "ratt_svar", "manaden_avslutad", "godkant_prov"]


class BadgeRule(_Content):
    """When a märke is earned; see the comment in marken.yaml for each typ."""

    typ: BadgeRuleType
    kompetenser: tuple[NonEmpty, ...] = ()
    prov: str | None = None

    @model_validator(mode="after")
    def _complete(self) -> "BadgeRule":
        if self.typ == "ratt_svar" and not self.kompetenser:
            raise ValueError("ratt_svar needs kompetenser")
        if self.typ == "godkant_prov" and not self.prov:
            raise ValueError("godkant_prov needs prov")
        return self


class Badge(_Content):
    """Märke (methodology section 2.6), derived from the learner's history, never stored."""

    id: NonEmpty
    namn: NonEmpty
    beskrivning: NonEmpty
    villkor: BadgeRule


class BadgeFile(_Content):
    marken: tuple[Badge, ...] = Field(min_length=1)


class FeedbackCode(_Content):
    """Texts for one error code: a short heading, what was wrong and why."""

    rubrik: NonEmpty
    vad: NonEmpty
    varfor: NonEmpty


class FeedbackPhrases(_Content):
    """Fixed phrases of the feedback panel; {name} marks a value filled in by the app."""

    ratt: NonEmpty
    ratt_kontering: NonEmpty
    ratt_belopp: NonEmpty
    ratt_val: NonEmpty
    ratt_klassificering: NonEmpty
    alternativt_konto: NonEmpty
    fler_fel: NonEmpty
    ratt_rattelse: NonEmpty
    ratt_avstamning: NonEmpty
    rakna_sa: NonEmpty
    steg_procent: NonEmpty
    steg_moms_i_brutto: NonEmpty
    steg_manader: NonEmpty
    steg_manader_avrundat: NonEmpty
    steg_minus: NonEmpty
    steg_plus: NonEmpty
    steg_ganger: NonEmpty
    steg_tiotal: NonEmpty
    steg_dagar: NonEmpty
    klass_antal: NonEmpty
    klass_ratt: NonEmpty
    klass_fel: NonEmpty
    klass_ingen: NonEmpty
    ratt_kedja: NonEmpty
    kedja_steg: NonEmpty
    kedja_ratt: NonEmpty
    kedja_fel: NonEmpty


class FeedbackTexts(_Content):
    """content/feedback.yaml: texts per error code, a general text, fixed phrases and the
    names of the figures in a calculation step."""

    koder: dict[str, FeedbackCode]
    allmant: FeedbackCode
    texter: FeedbackPhrases
    berakningssteg: dict[str, NonEmpty]
