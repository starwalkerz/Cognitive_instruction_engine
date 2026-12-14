# Changelog

## 0.2.0

- Replaced calendar-day mastery separation with episode-cycle evidence.
- Added nested learning/questioning episode cycles and aggregate cycles.
- Added the nine-criterion structure: three domains by three criteria.
- Added independent per-criterion mastery gates and aggregate closure.
- Excluded assisted and open-book responses from mastery evidence.
- Prevented question-item reuse from inflating aggregate criterion evidence.
- Documented the structural adaptation from the supplied KAIROS cycle model.
- Retained the existing standalone instructional subsystems and zero runtime dependencies.


## 0.3.0

- Introduced explicit `EvidenceContext` values for Ausbildung and Bildung.
- Reused the same nine-criterion definitions, episode cycle, aggregate cycle,
  independent-evidence filters, and non-compensatory mastery gates in both contexts.
- Added a Bildung evidence workspace opened from a closed, mastered Ausbildung
  nine-criterion aggregate.
- Kept Bildung evidence in a separate aggregate; Ausbildung evidence is not
  copied, pooled, or counted toward outward-expression mastery.
- Retained the 0.2.x `MasteryRecord` Bildung entry path for compatibility.
- Added context-mismatch checks to prevent evidence crossing between axes.
- Added a versioned methodology registry for four operational tenets and ten
  questionings, reconstructed from the supplied toolkit's implemented methods
  with explicit provenance and reconstruction status.
- Hardened aggregate construction against preloaded mixed-context evidence,
  duplicate episode/cycle IDs and reused criterion question items.
- Bound aggregate decisions to their evidence context so a decision from one
  context cannot close an aggregate in the other.
- Added runtime validation for boolean response evidence flags.
