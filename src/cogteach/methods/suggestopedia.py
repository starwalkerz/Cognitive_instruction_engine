
"""Suggestopedia-inspired multi-view learning protocol.

This module adapts selected structural ideas associated with Suggestopedia
to machine learning through explicit mathematical objectives and deterministic
training schedules.

It does not reproduce human instructional procedures.

The computational interpretation is:

    structured exposure
        -> representation-aware training
        -> consistency optimization
        -> mixed-view integration
        -> independent evaluation

The module is model-agnostic. It does not implement a neural network,
optimizer, automatic differentiation, dataset loader or evaluation model.

It provides:

- immutable descriptions of examples and their representations;
- deterministic, staged training schedules;
- explicit target-preservation declarations;
- a composite supervised and consistency objective;
- validation of objective inputs.

Only the Python standard library is required.
"""

from __future__ import annotations

import math

from dataclasses import dataclass
from enum import Enum
from typing import Final, Mapping


class TrainingPhase(str, Enum):
    """Stages in the multi-view training schedule."""

    FOUNDATION = "foundation"
    INVARIANCE = "invariance"
    INTEGRATION = "integration"


@dataclass(frozen=True, slots=True)
class TrainingView:
    """One representation of a training example.

    Attributes:
        view_id:
            Unique identifier within its parent example.
        representation:
            Description of the representation type.
        target_preserving:
            Whether this representation is declared to preserve the
            example's target.

    A target-preserving declaration is a dataset or domain assumption.
    This module cannot establish its semantic correctness.
    """

    view_id: str
    representation: str
    target_preserving: bool = True

    def __post_init__(self) -> None:
        if not self.view_id.strip():
            raise ValueError("view_id must not be empty")

        if not self.representation.strip():
            raise ValueError("representation must not be empty")


@dataclass(frozen=True, slots=True)
class TrainingExample:
    """A training example with one or more available representations."""

    example_id: str
    difficulty: float
    views: tuple[TrainingView, ...]
    canonical_view_id: str

    def __post_init__(self) -> None:
        if not self.example_id.strip():
            raise ValueError("example_id must not be empty")

        if not math.isfinite(self.difficulty):
            raise ValueError("difficulty must be finite")

        if not 0.0 <= self.difficulty <= 1.0:
            raise ValueError("difficulty must be between 0 and 1")

        if not self.views:
            raise ValueError("at least one view is required")

        view_ids = [view.view_id for view in self.views]

        if len(view_ids) != len(set(view_ids)):
            raise ValueError("view identifiers must be unique")

        if self.canonical_view_id not in view_ids:
            raise ValueError(
                "canonical_view_id must identify an available view"
            )

        canonical = next(
            view
            for view in self.views
            if view.view_id == self.canonical_view_id
        )

        if not canonical.target_preserving:
            raise ValueError(
                "the canonical view must be target-preserving"
            )

    @property
    def target_preserving_views(self) -> tuple[TrainingView, ...]:
        """Return only representations declared to preserve the target."""

        return tuple(
            view
            for view in self.views
            if view.target_preserving
        )


@dataclass(frozen=True, slots=True)
class TrainingTask:
    """A scheduled operation over one example and selected views."""

    example_id: str
    view_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class TrainingStage:
    """One stage and its ordered training batches."""

    phase: TrainingPhase
    batches: tuple[tuple[TrainingTask, ...], ...]

    @property
    def task_count(self) -> int:
        return sum(len(batch) for batch in self.batches)


@dataclass(frozen=True, slots=True)
class TrainingPlan:
    """Complete deterministic training schedule."""

    stages: tuple[TrainingStage, ...]
    batch_size: int
    example_count: int

    @property
    def task_count(self) -> int:
        return sum(stage.task_count for stage in self.stages)


@dataclass(frozen=True, slots=True)
class LearningObjective:
    """Coefficients of the composite optimization objective.

    The objective is:

        L = alpha * L_supervised
          + beta * L_consistency
          + gamma * R

    Coefficients are non-negative. They need not sum to one.
    """

    supervised_weight: float = 1.0
    consistency_weight: float = 0.1
    regularization_weight: float = 0.0

    def __post_init__(self) -> None:
        coefficients = (
            self.supervised_weight,
            self.consistency_weight,
            self.regularization_weight,
        )

        for coefficient in coefficients:
            if not math.isfinite(coefficient):
                raise ValueError("objective coefficients must be finite")

            if coefficient < 0.0:
                raise ValueError(
                    "objective coefficients must not be negative"
                )

        if not any(coefficient > 0.0 for coefficient in coefficients):
            raise ValueError(
                "at least one objective coefficient must be positive"
            )


@dataclass(frozen=True, slots=True)
class ConsistencyTerm:
    """Squared disagreement between two target-preserving representations.

    squared_distance is expected to be computed by the model or training
    framework, for example as a squared Euclidean distance between latent
    representations or model outputs.

    The two views must belong to the same underlying example.
    """

    example_id: str
    first_view_id: str
    second_view_id: str
    squared_distance: float

    def __post_init__(self) -> None:
        if not self.example_id.strip():
            raise ValueError("example_id must not be empty")

        if not self.first_view_id.strip():
            raise ValueError("first_view_id must not be empty")

        if not self.second_view_id.strip():
            raise ValueError("second_view_id must not be empty")

        if self.first_view_id == self.second_view_id:
            raise ValueError("consistency views must be distinct")

        if not math.isfinite(self.squared_distance):
            raise ValueError("squared_distance must be finite")

        if self.squared_distance < 0.0:
            raise ValueError("squared_distance must not be negative")


@dataclass(frozen=True, slots=True)
class ObjectiveBreakdown:
    """Inspectable components of the evaluated objective."""

    supervised_loss: float
    consistency_loss: float
    regularization_penalty: float
    weighted_supervised_loss: float
    weighted_consistency_loss: float
    weighted_regularization: float
    total_loss: float


def _make_batches(
    tasks: tuple[TrainingTask, ...],
    batch_size: int,
) -> tuple[tuple[TrainingTask, ...], ...]:
    """Partition ordered tasks into deterministic batches."""

    return tuple(
        tasks[start:start + batch_size]
        for start in range(0, len(tasks), batch_size)
    )


class SuggestopediaPlanner:
    """Construct a staged multi-view training schedule.

    Difficulty is treated as an externally supplied ordering variable,
    not as an objectively measured property of an example.

    The planner does not modify model parameters. Training and optimization
    are performed by the calling machine-learning system.
    """

    def build_plan(
        self,
        examples: tuple[TrainingExample, ...],
        *,
        batch_size: int = 16,
    ) -> TrainingPlan:
        """Create a deterministic three-stage training schedule.

        Foundation:
            Uses one canonical representation per example, ordered by
            increasing declared difficulty.

        Invariance:
            Groups multiple target-preserving representations of the
            same example into a single task.

        Integration:
            Uses all target-preserving representations in stable
            example-identifier order.

        The schedule does not include validation or test data.
        """

        if batch_size < 1:
            raise ValueError("batch_size must be positive")

        if not examples:
            raise ValueError("at least one training example is required")

        example_ids = [example.example_id for example in examples]

        if len(example_ids) != len(set(example_ids)):
            raise ValueError("example identifiers must be unique")

        stages: list[TrainingStage] = []

        # Stage 1: structured foundational exposure.
        #
        # A canonical representation is selected for each example.
        # Difficulty is used only to establish a declared curriculum order.

        foundation_examples = sorted(
            examples,
            key=lambda example: (
                example.difficulty,
                example.example_id,
            ),
        )

        foundation_tasks = tuple(
            TrainingTask(
                example_id=example.example_id,
                view_ids=(example.canonical_view_id,),
            )
            for example in foundation_examples
        )

        stages.append(
            TrainingStage(
                phase=TrainingPhase.FOUNDATION,
                batches=_make_batches(
                    foundation_tasks,
                    batch_size,
                ),
            )
        )

        # Stage 2: target-preserving multi-view consistency.
        #
        # Only examples with at least two target-preserving views
        # can contribute a consistency comparison.

        invariance_tasks = []

        for example in sorted(
            examples,
            key=lambda item: item.example_id,
        ):
            views = example.target_preserving_views

            if len(views) < 2:
                continue

            invariance_tasks.append(
                TrainingTask(
                    example_id=example.example_id,
                    view_ids=tuple(
                        view.view_id
                        for view in views
                    ),
                )
            )

        stages.append(
            TrainingStage(
                phase=TrainingPhase.INVARIANCE,
                batches=_make_batches(
                    tuple(invariance_tasks),
                    batch_size,
                ),
            )
        )

        # Stage 3: integrated representation exposure.
        #
        # Examples are ordered by identifier rather than difficulty.
        # This removes the initial curriculum ordering from this stage.

        integration_tasks = tuple(
            TrainingTask(
                example_id=example.example_id,
                view_ids=tuple(
                    view.view_id
                    for view in example.target_preserving_views
                ),
            )
            for example in sorted(
                examples,
                key=lambda item: item.example_id,
            )
        )

        stages.append(
            TrainingStage(
                phase=TrainingPhase.INTEGRATION,
                batches=_make_batches(
                    integration_tasks,
                    batch_size,
                ),
            )
        )

        return TrainingPlan(
            stages=tuple(stages),
            batch_size=batch_size,
            example_count=len(examples),
        )


def evaluate_objective(
    supervised_losses: Mapping[str, float],
    *,
    consistency_terms: tuple[ConsistencyTerm, ...] = (),
    regularization_penalty: float = 0.0,
    supervised_weights: Mapping[str, float] | None = None,
    objective: LearningObjective = LearningObjective(),
) -> ObjectiveBreakdown:
    """Evaluate the scalar composite objective from supplied model losses.

    The caller supplies supervised losses and consistency distances
    calculated by its model or training framework.

    Weighted supervised empirical risk:

        L_supervised =
            sum(w_i * loss_i) / sum(w_i)

    Consistency penalty:

        L_consistency =
            mean(squared_distance_j)

    Composite objective:

        L =
            alpha * L_supervised
            + beta * L_consistency
            + gamma * regularization_penalty

    The function evaluates the objective only. It does not calculate
    gradients or update model parameters.
    """

    if not supervised_losses:
        raise ValueError("at least one supervised loss is required")

    if not math.isfinite(regularization_penalty):
        raise ValueError("regularization penalty must be finite")

    if regularization_penalty < 0.0:
        raise ValueError("regularization penalty must not be negative")

    weights = supervised_weights or {}

    unknown_weight_ids = set(weights) - set(supervised_losses)

    if unknown_weight_ids:
        raise ValueError(
            "supervised weights contain unknown example identifiers"
        )

    weighted_loss_sum = 0.0
    total_weight = 0.0

    for example_id, loss in supervised_losses.items():
        if not example_id.strip():
            raise ValueError("supervised loss identifiers must not be empty")

        if not math.isfinite(loss):
            raise ValueError("supervised losses must be finite")

        weight = weights.get(example_id, 1.0)

        if not math.isfinite(weight):
            raise ValueError("supervised weights must be finite")

        if weight < 0.0:
            raise ValueError("supervised weights must not be negative")

        weighted_loss_sum += weight * loss
        total_weight += weight

    if total_weight <= 0.0:
        raise ValueError("total supervised weight must be positive")

    supervised_loss = weighted_loss_sum / total_weight

    if consistency_terms:
        consistency_loss = sum(
            term.squared_distance
            for term in consistency_terms
        ) / len(consistency_terms)
    else:
        consistency_loss = 0.0

    weighted_supervised = (
        objective.supervised_weight * supervised_loss
    )

    weighted_consistency = (
        objective.consistency_weight * consistency_loss
    )

    weighted_regularization = (
        objective.regularization_weight * regularization_penalty
    )

    total_loss = (
        weighted_supervised
        + weighted_consistency
        + weighted_regularization
    )

    return ObjectiveBreakdown(
        supervised_loss=supervised_loss,
        consistency_loss=consistency_loss,
        regularization_penalty=regularization_penalty,
        weighted_supervised_loss=weighted_supervised,
        weighted_consistency_loss=weighted_consistency,
        weighted_regularization=weighted_regularization,
        total_loss=total_loss,
    )


__all__: Final[tuple[str, ...]] = (
    "TrainingPhase",
    "TrainingView",
    "TrainingExample",
    "TrainingTask",
    "TrainingStage",
    "TrainingPlan",
    "LearningObjective",
    "ConsistencyTerm",
    "ObjectiveBreakdown",
    "SuggestopediaPlanner",
    "evaluate_objective",
)
