
"""Suggestopedia-inspired instructional planning.

This module provides a small, dependency-free planner for structuring
Suggestopedia-inspired learning sessions.

It distinguishes the classical method's concert-reading sequence from
broader instructional practices often associated with Suggestopedia:
psychological safety, positive and non-coercive suggestion, an inviting
learning environment, elaboration, role-play, and active use of material.

The module creates plans. It does not play music, assess psychological
states, diagnose learners, or claim that a particular method guarantees
improved learning outcomes.

The implementation is deliberately independent of the cogteach package.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Final


class SessionPhase(str, Enum):
    """The stages used by this Suggestopedia-inspired session planner."""

    PREPARATION = "preparation"
    INTRODUCTION = "introduction"
    ACTIVE_CONCERT = "active_concert"
    PASSIVE_CONCERT = "passive_concert"
    ELABORATION = "elaboration"
    ACTIVATION = "activation"
    REFLECTION = "reflection"


@dataclass(frozen=True, slots=True)
class SuggestopediaMaterial:
    """The learning material from which a session plan is constructed.

    Attributes:
        title:
            A short name for the learning session.
        objective:
            The capability or understanding the session should support.
        content_blocks:
            Ordered passages, explanations, dialogues, or other material
            to introduce during the session.
        target_vocabulary:
            Optional words or expressions that learners should encounter.
        role_play_scenarios:
            Optional situations in which learners can use the material.
    """

    title: str
    objective: str
    content_blocks: tuple[str, ...]
    target_vocabulary: tuple[str, ...] = ()
    role_play_scenarios: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("title must not be empty")
        if not self.objective.strip():
            raise ValueError("objective must not be empty")
        if not self.content_blocks:
            raise ValueError("at least one content block is required")

        for index, block in enumerate(self.content_blocks):
            if not block.strip():
                raise ValueError(
                    f"content block at index {index} must not be empty"
                )

        for index, item in enumerate(self.target_vocabulary):
            if not item.strip():
                raise ValueError(
                    f"target vocabulary item at index {index} must not be empty"
                )

        for index, scenario in enumerate(self.role_play_scenarios):
            if not scenario.strip():
                raise ValueError(
                    f"role-play scenario at index {index} must not be empty"
                )


@dataclass(frozen=True, slots=True)
class SessionStep:
    """One instructional action within a session."""

    phase: SessionPhase
    purpose: str
    instructor_actions: tuple[str, ...]
    learner_actions: tuple[str, ...]
    material_indices: tuple[int, ...] = ()


@dataclass(frozen=True, slots=True)
class SuggestopediaPlan:
    """An ordered, inspectable plan for one instructional session."""

    title: str
    objective: str
    steps: tuple[SessionStep, ...]
    music_enabled: bool
    methodological_notes: tuple[str, ...]
    limitations: tuple[str, ...]


DEFAULT_METHODOLOGICAL_NOTES: Final[tuple[str, ...]] = (
    "Create a calm, welcoming and non-threatening learning environment.",
    "Use positive, respectful language without coercion or exaggerated promises.",
    "Present meaningful material in context rather than as disconnected fragments.",
    "Use the concert-reading stages to give learners repeated exposure to the material.",
    "Allow elaboration and active use after the initial presentation.",
    "Treat participation, performance and role-play as opportunities rather than tests of personality.",
)

DEFAULT_LIMITATIONS: Final[tuple[str, ...]] = (
    "This planner structures instructional activities; it does not measure learning.",
    "The presence of music does not establish that learning has improved.",
    "Music is optional in this implementation and must not obstruct access, attention or comprehension.",
    "Learner preferences, accessibility requirements and sensory needs should guide environmental choices.",
    "The plan does not reproduce every historical or theoretical claim associated with Lozanov's original method.",
    "Learning outcomes must be evaluated using independent evidence appropriate to the learning objective.",
)


class SuggestopediaPlanner:
    """Build a structured session plan without external dependencies.

    The planner represents a practical instructional sequence. It does not
    prescribe a particular musical genre, tempo, recording, room design,
    learner response, or psychological condition.
    """

    def build_plan(
        self,
        material: SuggestopediaMaterial,
        *,
        music_enabled: bool = True,
    ) -> SuggestopediaPlan:
        """Construct a session plan from the supplied learning material.

        Args:
            material:
                Validated instructional material.
            music_enabled:
                Whether the plan should include optional musical accompaniment
                during the concert-reading stages. This setting does not cause
                audio playback or require an audio dependency.

        Returns:
            An immutable SuggestopediaPlan.
        """

        material_indices = tuple(range(len(material.content_blocks)))
        steps: list[SessionStep] = []

        steps.append(
            SessionStep(
                phase=SessionPhase.PREPARATION,
                purpose=(
                    "Establish a welcoming environment and make the session "
                    "purpose clear."
                ),
                instructor_actions=(
                    "Arrange the learning environment to support comfort, "
                    "attention and accessibility.",
                    "Explain the session objective and the activities that "
                    "learners may encounter.",
                    "Invite learners to raise practical needs or concerns.",
                ),
                learner_actions=(
                    "Become familiar with the session structure.",
                    "Identify any environmental or accessibility needs.",
                ),
            )
        )

        introduction_actions = [
            "Introduce the topic and connect it to relevant prior knowledge.",
            "Explain the context in which the material will be used.",
        ]

        if material.target_vocabulary:
            vocabulary = ", ".join(material.target_vocabulary)
            introduction_actions.append(
                f"Introduce the target vocabulary in context: {vocabulary}."
            )

        steps.append(
            SessionStep(
                phase=SessionPhase.INTRODUCTION,
                purpose=(
                    "Give learners an understandable context for the material "
                    "before the concert-reading stages."
                ),
                instructor_actions=tuple(introduction_actions),
                learner_actions=(
                    "Listen, observe and ask clarifying questions.",
                    "Relate the topic to existing knowledge or experience.",
                ),
                material_indices=material_indices,
            )
        )

        active_concert_actions = [
            "Read or present the material in a clear, expressive and "
            "meaningful manner.",
            "Preserve the natural structure and meaning of the material.",
            "Allow learners to follow the text or other supplied material.",
        ]

        passive_concert_actions = [
            "Present the same material again at a measured, comfortable pace.",
            "Allow learners to listen and follow without requiring immediate "
            "verbal responses.",
            "Avoid turning the listening stage into a test.",
        ]

        if music_enabled:
            active_concert_actions.append(
                "If appropriate, use unobtrusive musical accompaniment that "
                "does not compete with the spoken material."
            )
            passive_concert_actions.append(
                "Optional background music may accompany the reading, provided "
                "it remains accessible and does not interfere with comprehension."
            )
        else:
            active_concert_actions.append(
                "Present the material without musical accompaniment."
            )
            passive_concert_actions.append(
                "Repeat the material without musical accompaniment."
            )

        steps.append(
            SessionStep(
                phase=SessionPhase.ACTIVE_CONCERT,
                purpose=(
                    "Provide an expressive first presentation of the material."
                ),
                instructor_actions=tuple(active_concert_actions),
                learner_actions=(
                    "Follow the material.",
                    "Attend to its meaning, structure and expression.",
                ),
                material_indices=material_indices,
            )
        )

        steps.append(
            SessionStep(
                phase=SessionPhase.PASSIVE_CONCERT,
                purpose=(
                    "Provide a second, less demanding opportunity to encounter "
                    "the same material."
                ),
                instructor_actions=tuple(passive_concert_actions),
                learner_actions=(
                    "Listen or follow the material at a comfortable pace.",
                    "Use the opportunity for further exposure without pressure "
                    "to perform.",
                ),
                material_indices=material_indices,
            )
        )

        elaboration_actions = [
            "Revisit important ideas and expressions through varied, low-pressure "
            "activities.",
            "Invite learners to identify patterns, meanings and relationships.",
            "Use games, dialogue, questions or creative exercises where they "
            "serve the objective.",
        ]

        if material.target_vocabulary:
            elaboration_actions.append(
                "Revisit target vocabulary through meaningful examples and "
                "contextual use."
            )

        steps.append(
            SessionStep(
                phase=SessionPhase.ELABORATION,
                purpose=(
                    "Develop familiarity with the material through varied "
                    "engagement and contextual reinforcement."
                ),
                instructor_actions=tuple(elaboration_actions),
                learner_actions=(
                    "Explore the material through discussion or structured "
                    "activities.",
                    "Ask questions and make connections.",
                    "Participate at an appropriate level of challenge.",
                ),
                material_indices=material_indices,
            )
        )

        activation_actions = [
            "Invite learners to use the material in meaningful situations.",
            "Offer structured activities before expecting independent use.",
            "Provide feedback that is specific, respectful and connected to "
            "the learning objective.",
        ]

        if material.role_play_scenarios:
            activation_actions.append(
                "Use the supplied role-play scenarios as optional opportunities "
                "for contextual practice."
            )

        learner_activation_actions = [
            "Use the material in dialogue, explanation, problem-solving or "
            "another relevant activity.",
            "Choose an appropriate way to demonstrate understanding.",
        ]

        if material.role_play_scenarios:
            learner_activation_actions.append(
                "Try a role-play scenario, adapt it or propose an alternative."
            )

        steps.append(
            SessionStep(
                phase=SessionPhase.ACTIVATION,
                purpose=(
                    "Move from exposure and elaboration to meaningful use."
                ),
                instructor_actions=tuple(activation_actions),
                learner_actions=tuple(learner_activation_actions),
                material_indices=material_indices,
            )
        )

        steps.append(
            SessionStep(
                phase=SessionPhase.REFLECTION,
                purpose=(
                    "Make learning, remaining questions and possible next steps "
                    "explicit."
                ),
                instructor_actions=(
                    "Invite learners to identify what became clearer and what "
                    "remains difficult.",
                    "Record questions or areas that may need further instruction.",
                    "Use objective-related evidence rather than subjective "
                    "impressions of confidence as the basis for mastery claims.",
                ),
                learner_actions=(
                    "Describe something understood or used during the session.",
                    "Identify an unresolved question or a useful next step.",
                ),
            )
        )

        return SuggestopediaPlan(
            title=material.title,
            objective=material.objective,
            steps=tuple(steps),
            music_enabled=music_enabled,
            methodological_notes=DEFAULT_METHODOLOGICAL_NOTES,
            limitations=DEFAULT_LIMITATIONS,
        )


def build_suggestopedia_plan(
    material: SuggestopediaMaterial,
    *,
    music_enabled: bool = True,
) -> SuggestopediaPlan:
    """Convenience function for creating a Suggestopedia session plan."""

    return SuggestopediaPlanner().build_plan(
        material,
        music_enabled=music_enabled,
    )


__all__ = [
    "SessionPhase",
    "SuggestopediaMaterial",
    "SessionStep",
    "SuggestopediaPlan",
    "SuggestopediaPlanner",
    "build_suggestopedia_plan",
]
