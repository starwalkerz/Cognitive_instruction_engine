# Cognitive Instruction Engine

**Version 0.3.0** — a standalone, standard-library-first instructional design and learner-evidence package.

The package implements operational tools informed by Cognitive Load Theory, explicit/direct instruction, equitable cold calling, retrieval practice, Show Call/error analysis, criterion-referenced mastery and open inquiry after mastery. It runs independently. No host engine, LLM, database, network service, cloud account or third-party runtime dependency is required.

## 0.3.0: one methodology, two evidence contexts

Ausbildung and Bildung share one methodology: four tenets, nine dragons, ten questionings and two nested cycle types. Bildung is the outward expression of Ausbildung, but its evidence is independently collected and assessed. The four-tenet and ten-questioning registry is reconstructed from the supplied toolkit's implemented mechanisms and records its provenance; it is not misrepresented as verbatim canonical source wording. See `METHODOLOGY.md`.

Mastery progression uses two nested cycle levels. Calendar days are not mastery evidence.

1. **Episode cycle:** one criterion-specific learning episode followed by a questioning episode. Learning evidence must be recorded before questioning begins. Only independent, closed-book answers count toward the episode result. An episode must meet its minimum item count and accuracy threshold to produce a completed result. If it does not pass, repeat it as a new episode cycle.
2. **Aggregate cycle:** collects completed episode results across the nine criteria. Each criterion is assessed independently. The aggregate closes only when all nine criteria pass.

The nine criteria (the “nine dragons”) are grouped into three domains:

| Domain | Criterion 1 | Criterion 2 | Criterion 3 |
|---|---|---|---|
| Understanding | Recall | Explanation | Conceptual discrimination |
| Execution | Correct procedure | Independent execution | Error detection and correction |
| Transfer | Application | Novel application | Synthesis |

Default aggregate gate per criterion:
- at least **2 distinct completed episode cycles**;
- at least **10 unique independent question items**;
- at least **90% accuracy** across those items.

Default episode gate:
- at least **5 independent, closed-book question items**;
- at least **80% accuracy**.

These are configurable policy defaults, not universal scientific constants. Reusing the same question item within a criterion cannot inflate evidence. Assisted and open-book responses remain formative and do not count toward mastery.

## Relationship to KAIROS

The cycle structure is adapted from the supplied `starwalkerz/kairos` source, but the domain mathematics is not copied. KAIROS declares cycles with a period and phase offset, maps observations into cycle-local time, wraps cycles repeatedly, and combines multiple cycles into a stack before evaluating the aggregate residual.

This package translates those structural ideas into an instructional domain:
- a repeatable, criterion-specific episode is the local cycle;
- a nine-criterion aggregate is the higher-level cycle stack;
- completed episode results are the aggregate inputs;
- each criterion retains its own evidence gate.

Pedagogical episodes are event-driven, not clock-driven. There is no artificial time period, timestamp phase, or elapsed-day mastery requirement. The KAIROS Gaussian envelopes, Bayes threshold, residual analysis, QAE, NumPy/SciPy dependencies and anomaly-reporting API are not relevant to this instructional model and are not imported.

## Install and run

```bash
python -m pip install .
cogteach clt-estimate --learner learner-01 --prior-knowledge 0.2 --elements 6 --interactivity 0.8 --segments 3
```

Or use directly from source with `PYTHONPATH=src`.

## Cycle API example

```python
from cogteach import (
    start_episode, record_learning_evidence, begin_questioning,
    record_question_response, CriterionResponse, evaluate_episode,
    AggregateCycle, add_episode_result, evaluate_aggregate,
)

criterion = "understanding.recall"
episode = start_episode("ep-1", "learner-1", "fractions", criterion)
episode = record_learning_evidence(episode, "Learner explains numerator and denominator.")
episode = begin_questioning(episode)

for n in range(5):
    episode = record_question_response(
        episode, CriterionResponse(f"q-{n}", correct=True)
    )

result = evaluate_episode(episode)
assert result is not None

aggregate = AggregateCycle("set-1", "learner-1", "fractions")
aggregate = add_episode_result(aggregate, result)
decision = evaluate_aggregate(aggregate)
print(decision.incomplete_criteria)  # remaining eight criteria, plus another cycle for recall
```

To finish a criterion, run a second episode with a new episode ID and new question item IDs. Continue until all nine criterion gates pass.

## Existing instructional subsystems

- `clt`: intrinsic/extraneous load heuristics, capacity adjustment, design recommendations, worked-example fading.
- `direct_instruction`: objective activation, I Do / We Do / You Do progression, step-level independent verification and remediation.
- `quiz`: short checks after instructional segments, load-aware quiz length, cumulative review and due-item selection.
- `classroom`: equitable cold-call rotation, wait-time floor, support adjustment, No Opt Out scaffold/model/restate loop, anonymized Show Call and error-pattern analysis.
- `retrieval`: closed-book unaided retrieval filtering, conservative spaced scheduling, confidence calibration.
- `mastery`: objective-level compatibility gate now uses distinct episode cycle IDs, not calendar days. The nine-criterion `cycles` API is the preferred 0.2.0 mastery path.
- `bildung`: open inquiry after mastery, voluntary return to Ausbildung, and (0.3.0) a separate outward-evidence aggregate using the shared nine-criterion method.
- `methodology`: inspectable registry for the four tenets, nine dragons, ten questionings and two evidence contexts, including source/provenance status.

## Design limits

The engine does not diagnose learners, infer intelligence, measure working-memory capacity, guarantee learning, or replace professional instructional judgment. Cognitive-load values are normalized heuristics, not physiological measurements. The Wilson interval is an uncertainty diagnostic, not a guarantee of generalization.

The engine is stateless between calls. A host may persist JSON-serializable records in any store; the package does not own learner data or require a service.

- `METHODOLOGY.md` — shared methodology, evidence contexts, four tenets, nine dragons, ten questionings and the reconstruction boundary.

## License

MIT.


## Bildung evidence API (0.3.0)

```python
from cogteach import (
    EvidenceContext, AggregateCycle, AggregateStatus, BildungWorkspace,
    start_episode, record_learning_evidence, begin_questioning,
    record_question_response, CriterionResponse, evaluate_episode,
)

# `ausbildung_mastered` must be a closed AggregateCycle with all nine gates passed.
workspace = BildungWorkspace(ausbildung_mastered)
episode = workspace.start_episode(
    "bildung-episode-1", "transfer.novel_application", cycle_number=1
)
episode = record_learning_evidence(
    episode, "Independent outward application and its supporting artefact."
)
episode = begin_questioning(episode)
for index in range(5):
    episode = record_question_response(
        episode, CriterionResponse(f"bildung-q-{index}", correct=True)
    )
result = evaluate_episode(episode)
assert result is not None
assert result.context is EvidenceContext.BILDUNG
workspace.add_episode_result(result)

# The same aggregate gate is applied to Bildung's separate evidence stream.
decision = workspace.evaluate()
```

The example illustrates the API shape; one passing episode is not enough to
close a criterion or the Bildung aggregate.

### Optional Suggestopedia module

The repository includes an independent, standard-library-only Suggestopedia-inspired session planner at `src/methods/suggestopedia.py`.

The module is intentionally separate from the `cogteach` package. It can be used without importing or modifying the Cognitive Instruction Engine's core instructional subsystems.

#### Scope

The planner provides a structured instructional sequence:

1. **Preparation** — establish a welcoming, accessible learning environment.
2. **Introduction** — introduce the topic, context and relevant vocabulary.
3. **Active concert** — present the material expressively.
4. **Passive concert** — provide a second, less demanding presentation of the same material.
5. **Elaboration** — revisit the material through varied activities.
6. **Activation** — encourage meaningful use, dialogue and optional role-play.
7. **Reflection** — identify learning, remaining questions and next steps.

Musical accompaniment is optional. The module does not play audio or require audio dependencies.

#### Usage

```python
from methods.suggestopedia import (
    SuggestopediaMaterial,
    build_suggestopedia_plan,
)

material = SuggestopediaMaterial(
    title="Introducing a new language",
    objective="Use basic expressions in a simple conversation.",
    content_blocks=(
        "Good morning. How are you?",
        "I am well, thank you. And you?",
    ),
    target_vocabulary=("good morning", "how are you", "thank you"),
    role_play_scenarios=(
        "Greet someone and introduce yourself.",
    ),
)

plan = build_suggestopedia_plan(
    material,
    music_enabled=True,
)

for step in plan.steps:
    print(step.phase.value)
    print(step.purpose)
```

Run directly from the repository with `PYTHONPATH=src`, or import the installed module when the package has been installed.

#### Architectural boundary

Suggestopedia is an instructional methodology, not a transformation primitive or a new mastery criterion. This module therefore remains outside the core `cogteach` implementation.

It does not:
- modify the existing Ausbildung/Bildung methodology;
- bypass the nine-criterion mastery requirements;
- infer psychological states or learner receptiveness;
- claim guaranteed learning improvements;
- require an LLM, database, network connection or third-party runtime dependency.

The planner produces an instructional structure. Learning outcomes must still be evaluated through appropriate, independent evidence.

The implementation is Suggestopedia-inspired and does not claim to reproduce every historical practice or theoretical assertion associated with Lozanov's original method.
