# SWI Security Maze — Prototype Preview

**Status:** Local simulation prototype; verification in progress.

The current prototype evaluates sandbox admission conditions including
source authority, identity, runtime, integrity, admission, replay, scope,
evidence sufficiency, human authority, authorization, receiving authority,
and human agreement.

A successful evaluation reports `ADMISSION_VALIDATED` only.

The sandbox evaluator does not release or qualify execution tokens, transfer
accountability, execute consequential actions, or authorize production.

The current local test suite checks the evaluator's state transitions,
fail-closed handling, cancellation, decision-record serialization, and
selected static source-boundary properties.

## Evidence limitations

Passing local tests is not independent proof of security, isolation,
production readiness, standards conformity, or deployment suitability.

Static import inspection does not establish complete runtime non-interference.
No claim is made that the governing core or external pipeline has been
independently verified by this prototype.

**Trust is not a green status. It is evidence that can be examined.**
