# Test results — Cognitive Instruction Engine 0.3.0

Executed locally with Python 3.13.

```text
26 passed
```

Verification performed:

- Full test suite: **26 passed**.
- Python compilation (`compileall`): passed.
- Standalone example: passed.
- Registry validation: four tenets, nine criteria and ten questionings present;
  all questioning criterion references resolve.
- Evidence-context isolation: Ausbildung and Bildung evidence cannot be mixed,
  including through direct aggregate construction; aggregate decisions are
  context-bound.
- Mastery integrity: a mastered aggregate cannot be constructed without
  qualifying evidence for all nine criteria.
- Duplicate episode IDs, criterion cycle numbers and criterion question items
  are rejected.
- Configurable aggregate policy is retained through evidence addition and
  closure.
- Bildung begins with an empty outward-evidence aggregate and must independently
  pass the same nine gates.
- Wheel built successfully with the environment's installed setuptools using
  `--no-build-isolation`; the resulting wheel installed into an isolated target
  and passed an import/registry smoke test.

The four tenets and ten questionings are an evidence-grounded reconstruction
from the supplied toolkit's implemented mechanisms. Their registry status and
provenance are explicit; the wording is not claimed to be a verbatim quotation
from an unavailable canonical source document.

The test suite verifies software behaviour. It does not establish that the
chosen evidence thresholds are universally optimal pedagogical constants.
