"""Nested instructional cycles: repeatable episodes inside a nine-criterion set.

The cycle model borrows KAIROS's structural ideas (declared cycles, phase-local
progression, repeated wrapping, and aggregation of a cycle stack), not its
time-series or anomaly-detection mathematics.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable


class EpisodePhase(str, Enum):
    LEARNING = "learning"
    QUESTIONING = "questioning"


class AggregateStatus(str, Enum):
    OPEN = "open"
    MASTERED = "mastered"


class EvidenceContext(str, Enum):
    """Where evidence is produced; methodology and gates remain shared."""
    AUSBILDUNG = "ausbildung"
    BILDUNG = "bildung"


# Three domains, with three observable criteria in each.
NINE_DRAGONS: dict[str, tuple[str, ...]] = {
    "understanding": (
        "recall",
        "explanation",
        "conceptual_discrimination",
    ),
    "execution": (
        "correct_procedure",
        "independent_execution",
        "error_detection_and_correction",
    ),
    "transfer": (
        "application",
        "novel_application",
        "synthesis",
    ),
}
ALL_CRITERIA = tuple(
    f"{domain}.{criterion}"
    for domain, criteria in NINE_DRAGONS.items()
    for criterion in criteria
)


@dataclass(frozen=True, slots=True)
class CriterionResponse:
    """One question response within a criterion-specific questioning episode."""
    item_id: str
    correct: bool
    hint_used: bool = False
    open_book: bool = False
    confidence: float = 0.5

    def __post_init__(self) -> None:
        if not isinstance(self.item_id, str) or not self.item_id.strip():
            raise ValueError("item_id is required")
        if not isinstance(self.correct, bool):
            raise TypeError("correct must be a bool")
        if not isinstance(self.hint_used, bool) or not isinstance(self.open_book, bool):
            raise TypeError("hint_used and open_book must be bool values")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be in [0, 1]")


@dataclass(frozen=True, slots=True)
class EpisodeCycle:
    """One repeatable learning -> questioning episode for one criterion."""
    episode_id: str
    learner_id: str
    objective_id: str
    criterion_id: str
    cycle_number: int = 1
    phase: EpisodePhase = EpisodePhase.LEARNING
    learning_evidence: tuple[str, ...] = ()
    responses: tuple[CriterionResponse, ...] = ()
    context: EvidenceContext = EvidenceContext.AUSBILDUNG

    def __post_init__(self) -> None:
        object.__setattr__(self, "learning_evidence", tuple(self.learning_evidence))
        object.__setattr__(self, "responses", tuple(self.responses))
        for name in ("episode_id", "learner_id", "objective_id", "criterion_id"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} is required")
        if self.criterion_id not in ALL_CRITERIA:
            raise ValueError(f"unknown criterion: {self.criterion_id}")
        if self.cycle_number < 1:
            raise ValueError("cycle_number must be >= 1")
        if not isinstance(self.context, EvidenceContext):
            raise TypeError("context must be an EvidenceContext")
        if not isinstance(self.phase, EpisodePhase):
            raise TypeError("phase must be an EpisodePhase")
        if any(not isinstance(item, str) or not item.strip() for item in self.learning_evidence):
            raise ValueError("learning evidence entries must be non-empty strings")
        if any(not isinstance(response, CriterionResponse) for response in self.responses):
            raise TypeError("responses must contain CriterionResponse instances")
        response_ids = [response.item_id for response in self.responses]
        if len(response_ids) != len(set(response_ids)):
            raise ValueError("question item IDs must be unique within an episode")


@dataclass(frozen=True, slots=True)
class EpisodeResult:
    episode_id: str
    learner_id: str
    objective_id: str
    criterion_id: str
    cycle_number: int
    item_ids: tuple[str, ...]
    correct_count: int
    evidence_count: int
    score: float
    threshold: float
    context: EvidenceContext = EvidenceContext.AUSBILDUNG

    def __post_init__(self) -> None:
        object.__setattr__(self, "item_ids", tuple(self.item_ids))
        if self.criterion_id not in ALL_CRITERIA:
            raise ValueError(f"unknown criterion: {self.criterion_id}")
        if not self.episode_id.strip() or not self.learner_id.strip() or not self.objective_id.strip():
            raise ValueError("episode, learner and objective IDs are required")
        if not isinstance(self.context, EvidenceContext):
            raise TypeError("context must be an EvidenceContext")
        if self.cycle_number < 1 or self.evidence_count < 1:
            raise ValueError("cycle_number and evidence_count must be positive")
        if isinstance(self.correct_count, bool) or isinstance(self.evidence_count, bool):
            raise TypeError("correct_count and evidence_count must be integers")
        if not isinstance(self.correct_count, int) or not isinstance(self.evidence_count, int):
            raise TypeError("correct_count and evidence_count must be integers")
        if len(self.item_ids) != self.evidence_count or len(set(self.item_ids)) != len(self.item_ids):
            raise ValueError("item_ids must be unique and match evidence_count")
        if not 0 <= self.correct_count <= self.evidence_count:
            raise ValueError("correct_count must be between zero and evidence_count")
        if not 0.0 < self.threshold <= 1.0:
            raise ValueError("threshold must be in (0, 1]")
        if not 0.0 <= self.score <= 1.0:
            raise ValueError("score must be in [0, 1]")
        if abs(self.score - self.correct_count / self.evidence_count) > 1e-9:
            raise ValueError("score must match correct_count / evidence_count")
        if self.score < self.threshold:
            raise ValueError("an EpisodeResult must satisfy its episode threshold")


@dataclass(frozen=True, slots=True)
class CriterionStatus:
    criterion_id: str
    mastered: bool
    completed_episode_cycles: int
    independent_item_count: int
    score: float
    required_episode_cycles: int
    required_independent_items: int
    threshold: float


@dataclass(frozen=True, slots=True)
class AggregateDecision:
    learner_id: str
    objective_id: str
    mastered: bool
    criteria: tuple[CriterionStatus, ...]
    incomplete_criteria: tuple[str, ...]
    rationale: str
    context: EvidenceContext = EvidenceContext.AUSBILDUNG


@dataclass(frozen=True, slots=True)
class AggregateCycle:
    """A higher-level set which aggregates completed episode cycles.

    Each criterion is a separate gate. Evidence is not pooled across domains,
    and strength in one criterion cannot compensate for weakness in another.
    """
    aggregate_id: str
    learner_id: str
    objective_id: str
    set_number: int = 1
    results: tuple[EpisodeResult, ...] = ()
    status: AggregateStatus = AggregateStatus.OPEN
    context: EvidenceContext = EvidenceContext.AUSBILDUNG
    required_episode_cycles: int = 2
    required_independent_items: int = 10
    threshold: float = 0.90

    def __post_init__(self) -> None:
        object.__setattr__(self, "results", tuple(self.results))
        for name in ("aggregate_id", "learner_id", "objective_id"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} is required")
        if self.set_number < 1:
            raise ValueError("set_number must be >= 1")
        if not isinstance(self.context, EvidenceContext):
            raise TypeError("context must be an EvidenceContext")
        if not isinstance(self.status, AggregateStatus):
            raise TypeError("status must be an AggregateStatus")
        if self.required_episode_cycles < 1 or self.required_independent_items < 1:
            raise ValueError("aggregate evidence requirements must be positive")
        if not 0.0 < self.threshold <= 1.0:
            raise ValueError("aggregate threshold must be in (0, 1]")
        episode_ids: set[str] = set()
        criterion_cycles: set[tuple[str, int]] = set()
        criterion_items: dict[str, set[str]] = {}
        for result in self.results:
            if not isinstance(result, EpisodeResult):
                raise TypeError("aggregate results must be EpisodeResult instances")
            if (result.learner_id, result.objective_id) != (self.learner_id, self.objective_id):
                raise ValueError("aggregate contains evidence for a different learner or objective")
            if result.context is not self.context:
                raise ValueError("aggregate contains evidence from a different context")
            if result.episode_id in episode_ids:
                raise ValueError("aggregate contains a duplicate episode_id")
            episode_ids.add(result.episode_id)
            cycle_key = (result.criterion_id, result.cycle_number)
            if cycle_key in criterion_cycles:
                raise ValueError("aggregate contains a duplicate criterion cycle_number")
            criterion_cycles.add(cycle_key)
            used = criterion_items.setdefault(result.criterion_id, set())
            if used.intersection(result.item_ids):
                raise ValueError("aggregate contains reused question items within a criterion")
            used.update(result.item_ids)
        if self.status is AggregateStatus.MASTERED:
            for criterion in ALL_CRITERIA:
                criterion_results = tuple(r for r in self.results if r.criterion_id == criterion)
                cycles = {r.cycle_number for r in criterion_results}
                items = {item for r in criterion_results for item in r.item_ids}
                count = sum(r.evidence_count for r in criterion_results)
                correct = sum(r.correct_count for r in criterion_results)
                score = correct / count if count else 0.0
                if (
                    len(cycles) < self.required_episode_cycles
                    or len(items) < self.required_independent_items
                    or score < self.threshold
                ):
                    raise PermissionError(
                        "a mastered aggregate must contain qualifying evidence for all nine criteria"
                    )


def start_episode(
    episode_id: str,
    learner_id: str,
    objective_id: str,
    criterion_id: str,
    cycle_number: int = 1,
    context: EvidenceContext = EvidenceContext.AUSBILDUNG,
) -> EpisodeCycle:
    return EpisodeCycle(
        episode_id, learner_id, objective_id, criterion_id,
        cycle_number, context=context,
    )


def record_learning_evidence(episode: EpisodeCycle, evidence: str) -> EpisodeCycle:
    if episode.phase is not EpisodePhase.LEARNING:
        raise PermissionError("learning evidence can only be added during the learning phase")
    if not evidence.strip():
        raise ValueError("learning evidence cannot be empty")
    return EpisodeCycle(
        episode.episode_id, episode.learner_id, episode.objective_id,
        episode.criterion_id, episode.cycle_number, episode.phase,
        episode.learning_evidence + (evidence,), episode.responses, episode.context,
    )


def begin_questioning(episode: EpisodeCycle) -> EpisodeCycle:
    if episode.phase is not EpisodePhase.LEARNING:
        raise PermissionError("episode is not in the learning phase")
    if not episode.learning_evidence:
        raise PermissionError("at least one learning-evidence record is required")
    return EpisodeCycle(
        episode.episode_id, episode.learner_id, episode.objective_id,
        episode.criterion_id, episode.cycle_number, EpisodePhase.QUESTIONING,
        episode.learning_evidence, episode.responses, episode.context,
    )


def record_question_response(
    episode: EpisodeCycle, response: CriterionResponse
) -> EpisodeCycle:
    if episode.phase is not EpisodePhase.QUESTIONING:
        raise PermissionError("question responses can only be added during questioning")
    if any(r.item_id == response.item_id for r in episode.responses):
        raise ValueError("item_id must be unique within an episode cycle")
    return EpisodeCycle(
        episode.episode_id, episode.learner_id, episode.objective_id,
        episode.criterion_id, episode.cycle_number, episode.phase,
        episode.learning_evidence, episode.responses + (response,), episode.context,
    )


def evaluate_episode(
    episode: EpisodeCycle,
    *,
    min_independent_items: int = 5,
    threshold: float = 0.80,
) -> EpisodeResult | None:
    """Return a completed result only when the episode passes.

    Assisted/open-book attempts remain formative and do not enter the score.
    A failed episode remains repeatable; it cannot be added to the aggregate.
    """
    if episode.phase is not EpisodePhase.QUESTIONING:
        raise PermissionError("only a questioning-phase episode can be evaluated")
    if min_independent_items < 1:
        raise ValueError("min_independent_items must be >= 1")
    if not 0.0 < threshold <= 1.0:
        raise ValueError("threshold must be in (0, 1]")
    independent = tuple(
        r for r in episode.responses if not r.hint_used and not r.open_book
    )
    n = len(independent)
    correct = sum(r.correct for r in independent)
    score = correct / n if n else 0.0
    if n < min_independent_items or score < threshold:
        return None
    return EpisodeResult(
        episode.episode_id, episode.learner_id, episode.objective_id,
        episode.criterion_id, episode.cycle_number,
        tuple(r.item_id for r in independent), correct, n, score, threshold,
        episode.context,
    )


def repeat_episode(
    previous: EpisodeCycle, new_episode_id: str
) -> EpisodeCycle:
    """Start a fresh cycle after a failed or completed episode."""
    if previous.phase is not EpisodePhase.QUESTIONING:
        raise PermissionError("an episode can only be repeated after questioning")
    return start_episode(
        new_episode_id, previous.learner_id, previous.objective_id,
        previous.criterion_id, previous.cycle_number + 1, previous.context,
    )


def add_episode_result(
    aggregate: AggregateCycle, result: EpisodeResult
) -> AggregateCycle:
    if aggregate.status is AggregateStatus.MASTERED:
        raise PermissionError("a mastered aggregate cycle is closed")
    if (result.learner_id, result.objective_id) != (
        aggregate.learner_id, aggregate.objective_id
    ):
        raise ValueError("episode result belongs to a different learner or objective")
    if result.context is not aggregate.context:
        raise ValueError("episode result belongs to a different evidence context")
    if any(r.episode_id == result.episode_id for r in aggregate.results):
        raise ValueError("episode result already exists in this aggregate cycle")
    if any(
        r.criterion_id == result.criterion_id and r.cycle_number == result.cycle_number
        for r in aggregate.results
    ):
        raise ValueError("cycle_number must be unique within each criterion")
    if any(
        item in prior.item_ids
        for item in result.item_ids
        for prior in aggregate.results
        if prior.criterion_id == result.criterion_id
    ):
        raise ValueError("question items cannot be reused to inflate criterion evidence")
    return AggregateCycle(
        aggregate.aggregate_id, aggregate.learner_id, aggregate.objective_id,
        aggregate.set_number, aggregate.results + (result,), aggregate.status,
        aggregate.context, aggregate.required_episode_cycles,
        aggregate.required_independent_items, aggregate.threshold,
    )


def evaluate_aggregate(
    aggregate: AggregateCycle,
    *,
    required_episode_cycles: int | None = None,
    required_independent_items: int | None = None,
    threshold: float | None = None,
) -> AggregateDecision:
    required_episode_cycles = (aggregate.required_episode_cycles if required_episode_cycles is None else required_episode_cycles)
    required_independent_items = (aggregate.required_independent_items if required_independent_items is None else required_independent_items)
    threshold = aggregate.threshold if threshold is None else threshold
    if required_episode_cycles < 1 or required_independent_items < 1:
        raise ValueError("evidence requirements must be positive")
    if not 0.0 < threshold <= 1.0:
        raise ValueError("threshold must be in (0, 1]")
    statuses = []
    for criterion in ALL_CRITERIA:
        results = tuple(r for r in aggregate.results if r.criterion_id == criterion)
        # Unique episode cycles and unique item IDs only; no calendar-day logic.
        cycles = {r.cycle_number for r in results}
        items = {item for r in results for item in r.item_ids}
        n = sum(r.evidence_count for r in results)
        correct = sum(r.correct_count for r in results)
        score = correct / n if n else 0.0
        passed = (
            len(cycles) >= required_episode_cycles
            and len(items) >= required_independent_items
            and score >= threshold
        )
        statuses.append(CriterionStatus(
            criterion, passed, len(cycles), len(items), score,
            required_episode_cycles, required_independent_items, threshold,
        ))
    incomplete = tuple(s.criterion_id for s in statuses if not s.mastered)
    mastered = not incomplete
    return AggregateDecision(
        aggregate.learner_id, aggregate.objective_id, mastered,
        tuple(statuses), incomplete,
        ("All nine criteria independently satisfy the cycle and evidence gates."
         if mastered else
         "The aggregate remains open; each incomplete criterion needs further qualifying episode-cycle evidence."),
        aggregate.context,
    )


def close_aggregate(
    aggregate: AggregateCycle,
    decision: AggregateDecision,
    *,
    required_episode_cycles: int | None = None,
    required_independent_items: int | None = None,
    threshold: float | None = None,
) -> AggregateCycle:
    required_episode_cycles = (aggregate.required_episode_cycles if required_episode_cycles is None else required_episode_cycles)
    required_independent_items = (aggregate.required_independent_items if required_independent_items is None else required_independent_items)
    threshold = aggregate.threshold if threshold is None else threshold
    if not decision.mastered:
        raise PermissionError("cannot close an aggregate cycle before all nine criteria pass")
    if (aggregate.learner_id, aggregate.objective_id) != (
        decision.learner_id, decision.objective_id
    ):
        raise ValueError("decision belongs to a different learner or objective")
    if decision.context is not aggregate.context:
        raise PermissionError("decision belongs to a different evidence context")
    fresh = evaluate_aggregate(
        aggregate,
        required_episode_cycles=required_episode_cycles,
        required_independent_items=required_independent_items,
        threshold=threshold,
    )
    if not fresh.mastered or fresh.criteria != decision.criteria:
        raise PermissionError("aggregate evidence does not reproduce the passing decision")
    return AggregateCycle(
        aggregate.aggregate_id, aggregate.learner_id, aggregate.objective_id,
        aggregate.set_number, aggregate.results, AggregateStatus.MASTERED,
        aggregate.context, required_episode_cycles, required_independent_items,
        threshold,
    )
