"""Shared Ausbildung/Bildung methodology registry.

The tenet and questioning names below are an evidence-grounded reconstruction
from the supplied toolkit and engine implementation. They are intentionally
versioned as a working reconstruction rather than represented as verbatim
canonical wording from an unavailable source document.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from .cycles import ALL_CRITERIA, NINE_DRAGONS, EvidenceContext


@dataclass(frozen=True, slots=True)
class Tenet:
    id: str
    name: str
    principle: str
    operational_expression: tuple[str, ...]
    source_basis: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Questioning:
    id: str
    name: str
    central_question: str
    evidence_targets: tuple[str, ...]
    outward_expression: str


# Reconstructed from concrete mechanisms already present in the supplied
# Ausbildung-Bildung toolkit and cognitive-instruction-engine.
FOUR_TENETS: Final[tuple[Tenet, ...]] = (
    Tenet(
        "T1", "Cognitive economy",
        "Instruction should manage cognitive load so that attention is spent on the intended learning rather than avoidable complexity.",
        ("activate prior knowledge", "segment instruction", "reduce split attention", "use worked examples and fade support"),
        ("Cognitive Load Theory subsystem", "worked-example fading", "load-aware quiz planning"),
    ),
    Tenet(
        "T2", "Explicit and sequenced instruction",
        "New capability is built through clear objectives, explicit modelling, guided practice and verified independent performance.",
        ("state the objective", "I do / We do / You do", "verify each prerequisite step", "remediate before advancing"),
        ("DirectInstructionSequencer", "DirectInstructionPlanner", "Rosenshine step verification"),
    ),
    Tenet(
        "T3", "Active participation and retrieval",
        "Learners must actively retrieve, articulate and use knowledge; participation is supported rather than bypassed.",
        ("equitable cold calling", "No Opt Out scaffold and return", "closed-book retrieval", "spaced cumulative practice"),
        ("ColdCallSelector", "NoOptOutLoop", "RetrievalScheduler", "retrieval_quality"),
    ),
    Tenet(
        "T4", "Evidence, correction and earned autonomy",
        "Progression is governed by observable evidence, non-punitive error correction and demonstrated mastery before open-ended autonomy.",
        ("Show Call and error analysis", "independent evidence", "non-compensatory criterion gates", "mastery-gated Bildung with voluntary re-entry"),
        ("ShowCallAuditor", "MasteryGate", "nine-criterion aggregate", "BildungWorkspace"),
    ),
)


TEN_QUESTIONINGS: Final[tuple[Questioning, ...]] = (
    Questioning("Q1", "Recall", "What do you know or remember?", ("understanding.recall",), "What can you retrieve and communicate without prompts?"),
    Questioning("Q2", "Explanation", "Can you explain how or why it works?", ("understanding.explanation",), "Can you explain the principle to another person or make the reasoning intelligible?"),
    Questioning("Q3", "Discrimination", "What is it, and what is it not?", ("understanding.conceptual_discrimination",), "Can you distinguish valid cases, boundaries and nearby alternatives?"),
    Questioning("Q4", "Procedure", "What is the correct sequence, and why that sequence?", ("execution.correct_procedure",), "Can you select and communicate a sound procedure in a real setting?"),
    Questioning("Q5", "Independent performance", "Can you do it without assistance?", ("execution.independent_execution",), "Can you perform reliably without the instructional scaffold?"),
    Questioning("Q6", "Diagnosis and correction", "What is wrong, how do you know, and how would you correct it?", ("execution.error_detection_and_correction",), "Can you identify and repair errors in your own work or in a shared artefact?"),
    Questioning("Q7", "Application", "Where and how does this apply?", ("transfer.application",), "Can you use the capability in an authentic and relevant context?"),
    Questioning("Q8", "Novel transfer", "What changes when the context or constraints change?", ("transfer.novel_application",), "Can you adapt the capability to an unfamiliar situation without being given the solution?"),
    Questioning("Q9", "Synthesis", "What can you combine, derive or create from this?", ("transfer.synthesis",), "Can you integrate capabilities into a new explanation, method, artefact or contribution?"),
    Questioning("Q10", "Reflection and judgement", "What assumptions did you make, how did you test them, and what remains uncertain?", ALL_CRITERIA, "Can you make your reasoning, limitations and next steps explicit to others?"),
)


METHODOLOGY_REGISTRY: Final[dict[str, object]] = {
    "version": "0.3.0",
    "status": "evidence_grounded_reconstruction",
    "status_note": (
        "Operational definitions are reconstructed from the supplied toolkit and engine. "
        "They are not claimed to be verbatim canonical wording from a missing source text."
    ),
    "contexts": (EvidenceContext.AUSBILDUNG, EvidenceContext.BILDUNG),
    "tenets": FOUR_TENETS,
    "dragons": NINE_DRAGONS,
    "criteria": ALL_CRITERIA,
    "questionings": TEN_QUESTIONINGS,
    "evidence_separation": True,
}


def validate_registry() -> bool:
    """Check registry cardinality and criterion references at import/test time."""
    if len(FOUR_TENETS) != 4 or len(TEN_QUESTIONINGS) != 10:
        return False
    if len(ALL_CRITERIA) != 9 or len(NINE_DRAGONS) != 3:
        return False
    if tuple(t.id for t in FOUR_TENETS) != ("T1", "T2", "T3", "T4"):
        return False
    if tuple(q.id for q in TEN_QUESTIONINGS) != tuple(f"Q{i}" for i in range(1, 11)):
        return False
    return all(target in ALL_CRITERIA for q in TEN_QUESTIONINGS for target in q.evidence_targets)
