# Shared methodology specification — 0.3.0

## One methodology, two evidence contexts

Ausbildung and Bildung are not separate curricula. They are two contexts in
which the same developmental methodology is expressed and evidenced.

- **Ausbildung** records internal acquisition, understanding, execution and mastery.
- **Bildung** records outward expression: independent application, judgement,
  communication, adaptation, creation and contribution.

The contexts share the same four tenets, nine dragons, ten questionings,
episode mechanics, aggregate mechanics and evaluation gates. Evidence is never
pooled between contexts. Ausbildung mastery is a prerequisite for Bildung,
not a substitute for Bildung evidence.

## Four tenets

The supplied toolkit and engine contain the operational foundations below.
The labels and concise formulations are an evidence-grounded reconstruction
for this release; they are not presented as verbatim quotations from a missing
canonical source document.

1. **Cognitive economy.** Manage cognitive load so attention is spent on the
   intended learning: activate prior knowledge, segment instruction, reduce
   split attention, use worked examples and fade support.
2. **Explicit and sequenced instruction.** State objectives and build capability
   through modelling, guided practice and verified independent performance
   (`I do / We do / You do`); remediate a prerequisite before advancing.
3. **Active participation and retrieval.** Require active articulation and
   unaided retrieval, supported by equitable cold calling, No Opt Out scaffolds,
   closed-book practice and cumulative review.
4. **Evidence, correction and earned autonomy.** Use observable evidence,
   non-punitive error analysis and criterion-specific mastery gates. Open-ended
   Bildung follows demonstrated Ausbildung mastery, while re-entry to
   structured instruction remains voluntary and available.

## Nine dragons: three domains, three independent criteria each

| Domain | Criterion | Operational question |
|---|---|---|
| Understanding | Recall | Can the learner retrieve the relevant knowledge unaided? |
| Understanding | Explanation | Can the learner explain the idea or mechanism? |
| Understanding | Conceptual discrimination | Can the learner distinguish it from nearby or invalid alternatives? |
| Execution | Correct procedure | Can the learner identify and follow the correct procedure? |
| Execution | Independent execution | Can the learner perform without instructional assistance? |
| Execution | Error detection and correction | Can the learner detect, explain and correct an error? |
| Transfer | Application | Can the learner use the capability in a relevant known context? |
| Transfer | Novel application | Can the learner adapt it to a changed or unfamiliar context? |
| Transfer | Synthesis | Can the learner combine capabilities into a new result or contribution? |

Each criterion is an independent gate. Strength in one criterion cannot
compensate for weakness in another.

## Ten questionings

The ten questionings provide a common questioning vocabulary across both
evidence contexts. Q1–Q9 map directly to the nine dragons; Q10 is a
cross-cutting reflective judgement that examines assumptions, evidence,
limitations and next steps.

1. **Recall:** What do you know or remember?
2. **Explanation:** Can you explain how or why it works?
3. **Discrimination:** What is it, and what is it not?
4. **Procedure:** What is the correct sequence, and why that sequence?
5. **Independent performance:** Can you do it without assistance?
6. **Diagnosis and correction:** What is wrong, how do you know, and how would you correct it?
7. **Application:** Where and how does this apply?
8. **Novel transfer:** What changes when the context or constraints change?
9. **Synthesis:** What can you combine, derive or create from this?
10. **Reflection and judgement:** What assumptions did you make, how did you test them, and what remains uncertain?

These formulations are an evidence-grounded working reconstruction from the
provided toolkit's direct instruction, retrieval, cold-call, No Opt Out,
Show Call, mastery and open-inquiry mechanisms. They are now explicit,
versioned registry entries so that the implementation is complete and
inspectable; they remain replaceable by exact canonical wording if a primary
source is later recovered. The underlying criteria and evidence gates do not
change when wording is refined.

## Two nested cycles

1. **Episode cycle:** one criterion-specific learning episode followed by a
   questioning episode. Learning evidence must be recorded before questioning
   begins. Only independent, closed-book answers count toward the episode
   result. An episode must meet its minimum item count and accuracy threshold
   to produce a completed result. If it does not pass, repeat it as a new
   episode cycle.
2. **Aggregate cycle:** collects completed episode results across the nine
   criteria. Each criterion is assessed independently. The aggregate closes
   only when all nine criteria pass.

Default episode gate: at least five independent items and 80% accuracy.

Default aggregate gate per criterion: at least two distinct episode cycles,
ten unique independent item IDs and 90% accuracy.

These are configurable policy defaults, not universal scientific constants.

## Evidence separation and Bildung entry

Every episode result, aggregate and aggregate decision is tagged with
`EvidenceContext`:

- `ausbildung`
- `bildung`

An aggregate accepts results only from its own context. Constructor-level
validation also checks preloaded results, preventing callers from bypassing
context isolation by directly constructing an aggregate.

A Bildung workspace requires a closed, mastered Ausbildung aggregate. It then
starts a new, empty Bildung aggregate with the same learner, objective and
criterion structure. Bildung must independently demonstrate all nine criteria
through outward evidence. An Ausbildung result or score cannot be copied,
pooled or counted toward Bildung mastery.

## KAIROS adaptation boundary

The cycle architecture borrows only suitable structural ideas from KAIROS:
explicit cycle identity, repeatable progression and aggregation of completed
cycle outputs. It does not import KAIROS's temporal signal model, Gaussian
envelopes, anomaly detection or numerical dependencies. Instructional cycles
are event-driven; calendar days and elapsed time are not mastery evidence.

## Source and reconstruction status

The implementation is grounded in the supplied Ausbildung-Bildung toolkit
and cognitive-instruction-engine sources: Cognitive Load Theory, explicit
instruction, I Do / We Do / You Do, step verification, cold calling, No Opt
Out, Show Call/error analysis, closed-book retrieval, mastery gating and
open-ended Bildung inquiry. The tenet and questioning names above are
reconstructed from those operational mechanisms, rather than copied from an
unavailable canonical wording document. Their provenance is recorded in
`cogteach.methodology`; the registry makes the reconstruction visible rather
than disguising it as a verbatim source.
