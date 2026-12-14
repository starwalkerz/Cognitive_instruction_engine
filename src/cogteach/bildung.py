from __future__ import annotations

from dataclasses import dataclass
from .models import AxisState, MasteryRecord
from .mastery import verify_mastery_record
from .cycles import (
    AggregateCycle, AggregateStatus, EvidenceContext, EpisodeCycle, EpisodeResult,
    start_episode, add_episode_result, evaluate_aggregate, close_aggregate,
    AggregateDecision,
)


@dataclass(frozen=True, slots=True)
class InquiryDirective:
    action: str
    axis: AxisState
    learner_id: str
    question: str
    references: tuple[str, ...] = ()
    rubric: None = None
    scripted_steps: None = None


@dataclass(frozen=True, slots=True)
class VoluntaryScaffoldRequest:
    learner_id: str
    objective_id: str
    reason: str


class BildungWorkspace:
    """Outward evidence context using Ausbildung's shared criteria and cycle rules.

    The preferred constructor input is a closed, mastered Ausbildung AggregateCycle.
    A legacy MasteryRecord remains accepted for 0.2.x compatibility, but does not
    initialize the nine-criterion outward-evidence cycle.
    """

    def __init__(
        self,
        source: MasteryRecord | AggregateCycle,
        aggregate_id: str | None = None,
    ):
        self.mastery_record: MasteryRecord | None = None
        self.ausbildung_aggregate: AggregateCycle | None = None
        self.aggregate: AggregateCycle | None = None

        if isinstance(source, AggregateCycle):
            if source.context is not EvidenceContext.AUSBILDUNG:
                raise PermissionError("Bildung must be entered from Ausbildung evidence")
            if source.status is not AggregateStatus.MASTERED:
                raise PermissionError("all nine Ausbildung criteria must pass before Bildung")
            self.ausbildung_aggregate = source
            self.aggregate = AggregateCycle(
                aggregate_id or f"{source.aggregate_id}:bildung",
                source.learner_id,
                source.objective_id,
                context=EvidenceContext.BILDUNG,
            )
            self.learner_id = source.learner_id
            self.objective_id = source.objective_id
        else:
            if not verify_mastery_record(source):
                raise PermissionError("a valid mastery record is required to enter Bildung")
            self.mastery_record = source
            self.learner_id = source.learner_id
            self.objective_id = source.objective_id

        self.axis = AxisState.BILDUNG

    def inquire(self, question: str, references: tuple[str, ...] = ()) -> InquiryDirective:
        if not question.strip():
            raise ValueError("an inquiry question is required")
        return InquiryDirective(
            "open_ended_inquiry", self.axis, self.learner_id,
            question, tuple(references),
        )

    def start_episode(
        self,
        episode_id: str,
        criterion_id: str,
        cycle_number: int = 1,
    ) -> EpisodeCycle:
        if self.aggregate is None:
            raise PermissionError(
                "nine-criterion Bildung evidence requires a mastered Ausbildung aggregate"
            )
        return start_episode(
            episode_id, self.learner_id, self.objective_id, criterion_id,
            cycle_number, EvidenceContext.BILDUNG,
        )

    def add_episode_result(self, result: EpisodeResult) -> AggregateCycle:
        if self.aggregate is None:
            raise PermissionError(
                "nine-criterion Bildung evidence requires a mastered Ausbildung aggregate"
            )
        self.aggregate = add_episode_result(self.aggregate, result)
        return self.aggregate

    def evaluate(self, **policy) -> AggregateDecision:
        if self.aggregate is None:
            raise PermissionError(
                "nine-criterion Bildung evidence requires a mastered Ausbildung aggregate"
            )
        return evaluate_aggregate(self.aggregate, **policy)

    def close(self, decision: AggregateDecision, **policy) -> AggregateCycle:
        if self.aggregate is None:
            raise PermissionError(
                "nine-criterion Bildung evidence requires a mastered Ausbildung aggregate"
            )
        self.aggregate = close_aggregate(self.aggregate, decision, **policy)
        return self.aggregate

    def request_scaffold(self, request: VoluntaryScaffoldRequest) -> dict:
        if request.learner_id != self.learner_id:
            raise PermissionError("only the learner who earned the qualifying Ausbildung evidence may request re-entry")
        if not request.objective_id.strip() or not request.reason.strip():
            raise ValueError("objective and reason are required")
        return {
            "action": "voluntary_ausbildung_reentry",
            "axis": AxisState.AUSBILDUNG.value,
            "learner_id": request.learner_id,
            "objective_id": request.objective_id,
            "reason": request.reason,
        }
