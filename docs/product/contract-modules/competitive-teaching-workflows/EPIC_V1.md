# Competitive teaching workflows

Version 1. Accepted scope from the owner request on 2026-12-03. Baseline 0.11.178 at 5a6ded94f61d4db24c51cff3376b25a26d3a6ff2. Product owner is the LMS owner. Root owns shared schema, ownership and navigation seams, integrated acceptance and exposure. Each module has a separate worker worktree. Root independently reviews each worker’s artifact. Any root implementation receives independent read-only review.

| Module | State owner and interface | Required observable behavior |
| --- | --- | --- |
| Question review | Learning insights/actions and existing draft editor | In a course’s weak questions, open exact published question, first verified attempts distribution and count, lesson and approved excerpt when available. Continue to matching draft question without touching published learning or older attempts. |
| Source update | Source actuality and existing publication | Preview approved-source changes, affected lessons/tests and counts by enrollment state. Normal publication preserves historical completion and existing assignments by default. Explicit separate changed-only draft retains exact affected material and that draft follows normal review/assignment. |
| Assignment templates | Existing training rules and learning cycles | Configure onboarding by position and recurring training lead time, preview recipients and dates, explicitly apply once, explain rule and occurrence in assignment/card. Skip already satisfied/duplicate matches with visible reason. |
| Practice observation | Native practical evidence linked to an exact enrollment | Methodologist assigns an approved checklist to an existing staff member as observer. Observer sees only assigned observation and records each criterion and note on mobile. Card/journal display submitter, date and outcome separately from quizzes or any formal authorization. |
| Test variants | Existing versioned question engine and attempt banks | Optional topic quotas and mandatory questions. The server pins chosen question identities to each attempt, draws a different eligible set on retake when possible, preserves results and languages, validates feasible templates before publishing. Works in course tests and standalone checks. |

## Shared boundaries

The respective API verifies tenant, role and linked identities on each request. Customer records are immutable where required by existing contracts. Unavailable data has an explicit state. An exact public release SHA and progress/attempt histories are preserved. New permissions are restricted to the operation and intended role. A migration, if needed, is additive and separately verified for current rollback.

## Critical journeys

- A methodologist completes the correction path without entering IDs and confirms previous test statistics remain attached to their original revision.
- A source update displays impact, opens affected items, preserves active progress through ordinary publication and yields an explicitly assigned short draft for the approved change.
- A position rule and a recurrent training rule preview the intended audience, apply idempotently, preserve historical assignments and explain their origin.
- An observer completes a bilingual checklist on width 390 with a persisted result. Other observers and tenants cannot open or change that result.
- Course and standalone attempts keep their selected questions and order on reload and language switch, use a new valid selection where possible, and grade against the attempt’s published revision.

Focused module tests precede assembled tests. Run local contract tests, DEV desktop/mobile and server-path negative checks, then release all five together. Only root can send provider/deploy operations, using the existing contour and release runner.
