## Production backend 0.11.172 · 2026-12-01

- Public API and all five workers run `906acc524b0722bc7bc85ddf23ba26152fb105e7` in slot blue, image `sha256:fb83c2c719bc3592354ec8c3b1f3d82e05c75ae615afb7f4f52dbf35c76f6c06`. CT125 remains at `0195`. The compatible 0.11.171 `d1792f5c25937e832705e69f17cbdc9266e1982f` is available for rollback. Backup restore and watchdog checks passed. [Штатный выпуск 0.11.171](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46658330432) · [Штатный выпуск 0.11.172](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46661908217) · [CI 0.11.171](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46655665851) · [CI 0.11.172](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46659339824)
- Rollback in working DEV preserved the saved plan and authored lesson. The same job completed with five additional Luna 6 calls for the remaining stages. Fresh production acceptance checked one lesson, one assessment, every answer and source quote, and the editor at 1440 and 390 px. Test content was removed. [Generation change history](testing/GENERATION_ENGINE_CHANGE_HISTORY.md)

## Production backend 0.11.170 · 2026-12-01

- Public API and five workers run `59d98bd9270780612d713cf5f599ccf834093f06`. CT125 remains at `0195`. The compatible 0.11.169 is available for rollback. Backup restore and watchdog checks passed. [Protected deployment](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46648979840)
- DEV rollback resumed the same Luna 6 job using the two retained checkpoints, then generated one lesson with four distinct questions. The first retained production plan also compacted correctly. The fresh production control produced two redundant lessons when the two units had different supporting slices. Content acceptance remains open. [Engine change history](testing/GENERATION_ENGINE_CHANGE_HISTORY.md)

## Production backend 0.11.168 · 2026-12-01

- The public API and all five workers run `a502cd6fc7521922899e4969cf13240c46dc5ced` in slot blue, image `sha256:e2ec6b878e0319673b1a77b11b6ec90198a28be899b0c89a8d571c3bbf62f4f2`. CT125 stays on `0195`. The encrypted backup passed an isolated restore and the previous green release `810695692b48b3244a900056938cab9c813b7cdf` remains available for rollback. The release watchdog passed. [Protected deployment](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46637094386) · [Controller upgrade](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46636796011) · [CI](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46635014483)
- A replay on the deployed worker confirmed rejection reasons and peer-question IDs. In the synthetic production tenant, Luna 6 reviewed a source and generated two nearly identical lessons with eight grounded answer keys. Three question pairs test the same decisions. The rejection audit passed and the wider content review recorded a failure in ENG-096. The result and editor opened at 1440 and 390 px. The smoke draft and document were removed and the API confirmed their absence. [Generation change history](testing/GENERATION_ENGINE_CHANGE_HISTORY.md#2026-12-01--приёмка-журнала-редактора-011168)

## Production backend 0.11.167 · 2026-12-01

- Exact release `810695692b48b3244a900056938cab9c813b7cdf` runs on the public API and all five workers in slot green. Image `sha256:3f02621b0ba2582692635318024afc1b1c29fa8799bc86270df34e0a7daeef91`. CT125 remains at `0195`, with verified encrypted restore and cleanup. The previous 0.11.166 backend is available for rollback and the watchdog passed on the new identity. [CI](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46621706719) · [Controller upgrade](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46623647641) · [Protected deployment](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46623868433)
- A synthetic control on the deployed worker rejected the previously accepted short duplicate answer and accepted the distinct decision. The independent production cabinet smoke used Luna 6 to review a source and generate one lesson and four questions. All keys and cited passages were verified. The result and editor opened at 1440 and 390 px. The QA draft and document were deleted, and absence was confirmed. [Generation change history](testing/GENERATION_ENGINE_CHANGE_HISTORY.md)

## Production backend 0.11.166 · 2026-12-01

- Backend release `9b797b7baf576714eeeacb35e4c14868ddfa4293`, public API and five workers, active slot blue. The deployed image is `ghcr.io/kamillalmscrm/kamilya-api@sha256:7d51b226b2be752ed63582df35c0e51c75b65c92f058ce564c37f5f41d10073d`. CT125 remains on Alembic revision `0195`. [Protected release](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46600169969)
- Prior backend 0.11.164 retained for rollback. The encrypted CT125 backup was restored independently into a disposable database, verified, and removed after the drill. The release watchdog passed with the new identity.
- DEV acceptance covered a new seven-section source and all 28 questions of the resulting course. The preserved editor failure was replayed without regenerating the lessons. [Generation change history](testing/GENERATION_ENGINE_CHANGE_HISTORY.md)
- Live production acceptance in the synthetic tenant used Luna 6 for document review and generation. The lesson, four answer keys, and browser result at widths of 1440 and 390 px passed. The disposable document and draft were removed and the API confirmed deletion.

## Public production readback - 2026-11-24

- API health reports 0.11.148 at `0bdeac42198dd82133cb1fc35d8958825ca42bb9`.
- LMS frontend health reports 0.11.147 source `44fab5af5d03748632f9f3936cd1f92b1de739c0`.
- The landing response reports `0c8aa65da163d261fdb71f8604395825e485e2ea` via `X-Kamilya-Landing-Release`.
- These are public revision readbacks. See the dated release records for deployment and acceptance evidence. Earlier entries below are historical.

## Historical - 2026-11-18: learner dialogue122 LOCAL; production121 unchanged

result: Owner second learner-assistant package implemented locally from accepted
master66480213/production121. No generation119/120 or migration added.
changed: Server history filtered by tenant/user/course/current lesson, current full
material once, original teacher role with history as conversational references,
not organizational facts. Same existing recent60 window now newest chronological,
with stable question-before-answer tie order; older rows remain stored. Explicit
history503 before model/save; no new mutable setting, provider/global route change.
verified:9006API+1skip PASS,75focused tests including8new history tests. Real local
SQL70messages/4foreign scopes/same-time exchange ordering PASS; context contains
full11000+chars once, server-only history, current question once, unknown roles
rejected. Python baseline ruff1004/mypy2175 PASS without waiver. New CodeGraph
checkout NOT_READY runtime missing; bounded exact-source fallback.0model calls yet.
blockers: DEV and production122 are not yet accepted/deployed. Existing API/front121,
DEVworker120/f833 and branch8b41 remain. Protected production backend-only122 is
conditional on exact DEV Luna and ordinary learner UI acceptance; accepted frontend121
application source remains compatible and requires no new native frontend build.
next: Freeze candidate/CI, deploy only existing free DEV API, keep stable frontend121
and worker/dev refs unchanged; same existing synthetic lesson dialogue on already-paid
Luna, verify follow-up/switch/isolation/current-source authority, then protected
backend122/no-migration release and ordinary production learner UI. No paid requests,
local Docker, plan/rights/customer data edits or repeated ready generation.
Evidence .worktrees/learner-dialogue122-20261118/.release-evidence/learner122-20261118.
Prior headers below are historical and current121 remains the live accepted release.

## Current - 2026-11-18: learner assistant121 released and live accepted

result: First learner-assistant package is accepted in DEV and production0.11.121,
exact13f35694aa655b33fcc70d20c1c78b411b3fadad. API/all3workers and nativeCT137
frontend coherent; imagec5a49eb8b852e340fec06f36ed06a7038baedea23363304985254bb958a3f1c8.
Protected44301116067, masterCI44299562723, featureCI44297769021, native44299717407
SUCCESS. Current production generation modules/migrations/packages equal accepted118;
no deferred119/120 engine change included. No migration: CT1250188/settings/history
and global DeepSeek->Luna order unchanged; model tests used already-paid Luna only.
changed: Student-only chat/history require concrete assigned-course lesson_id;
lesson/module tenant/course ownership checked; course-description/whole-course
fallback and7000character clip removed. Full same Lesson.content as native player,
no tenant RAG/source/test-key lookup. Histories separated by actor/course/lesson;
legacy rows retained. Optional per-call Luna selection restricts an already enabled
route, never activates it or falls back to paid DeepSeek. Native player renders
public API message errors. Existing teacher instruction now uses explicit current
facts before abstaining; no new critic or source-specific validator.
verified:8998API+1skip/1818web(197files),33focusedAPI/39player, types/lint/quality and
69page build PASS. Exact DEV Renderdep-dbup3iajnfac73du210g and stable Vercel
 dpl_66Bc4nPvGTxNLHRVuyZTn6xH1ddv. New ordinary QA assigned learner/native API:
3fresh Luna replies per DEV and production, all3 independently semantically accepted:
11407char tail37minutes; other-lesson fact excluded; switch reads own fact. Real
student UI desktop390/switch/reload/scoped histories PASS. Invalid missing/null
lesson422, foreign lesson404, assignment-bound other course409, missing history
lesson422 before model. Six accepted calls total plus3failed-A quality control
calls retained; no paid model calls. Actual returned model alias/tokens/invoice NOT
EXPOSED by native DTO; no invented usage. No browser default model POST was sent:
Luna used via ordinary authenticated native HTTP; live UI showed its real history.
blockers: None for first scoped/full-text package. Multi-turn tutor/history prompt
and media support remain separate pending packages; full engine120 course QA was
explicitly postponed by owner and is NOT accepted or released. DEV Git8b41cd91 and
idle workerf8333194/image71159d6c/env56057e49/deferred drafts retained unchanged;
API-only candidate used existing manual exact-source DEV route, no force/ours merge.
next: Follow owner priority for the next assistant/media package; do not repeat
accepted generation, A/B controls or paid calls to recreate metadata. Production
rollback118/6a234b54 retained in backend and native; native116/68fc9109 and299/359
retained too. Fresh encrypted0188 restore/restricted current118 reader/signed report
and independent owned DB/plaintext absence PASS. Real customer source/course/quizzes
hashes unchanged; no customer/old learning result writes. New synthetic courses and
assignments retained in permanent QA tenants. No local Docker, plans, rights,
voice, reserve, reasoning or global provider configuration change. Evidence:
.worktrees/learner-assistant121-20261118/.release-evidence/learner121B-20261118;
final-release121.json and production-acceptance.json. Prior headers below historical.

## Current — 2026-11-18: learner121 isolated LOCAL candidate, no engine120 source

result: Implementing owner-approved first learner-assistant package from accepted production118 code. New branch fix/learner-assistant121-20261118 in .worktrees/learner-assistant121-20261118; version0.11.121. No119/120generation or0189migration code included. Deferred120branch and all saved QA replies/history remain preserved, not merged/discarded.
changed: Student-only learner API; chat/history require lesson_id; lesson/module tenant/course checks; no whole-course/description fallback; full native-player Lesson.content, no7000clip. Explicit optional provider=chatgpt_reserve limits one request to an already enabled Luna, no global route change or paid fallback. Player shows actual API message errors. No schema/data rewrite. Conversation improvements remain second package.
verified:9initial RED saved;33focused PASS, including16new scope/provider/HTTP tests. Full8998API PASS1skip,1818web PASS197files; types/scopedlint and quality1004/2175 PASS. Local production build PASS67pages. Reader audit: native player structure reads current scoped Lesson.content too; no new snapshot substitution or claim of immutable historical reader support. CodeGraph checkout preflight NOT_READY runtime missing; bounded source fallback and actual source/test paths used.
blockers: No commit/push/DEV121 or production121 yet. DEV120B API/web and idle worker remain; full candidate deploy will use exact accepted-source feature commit on existing services, preserve dev branch8b41 and worker/deferred tasks. Production118 remains. Owner allows already-paid Luna only. Need actual normal learner DEV access/long-tail explanation/cross-scope controls, then separate protected production.
next: Finish localbuild, exact featureCI, bounded existing DEV API+stableweb candidate deployment without force-moving dev or merging its unaccepted code; retain current worker120 unchanged for this API-only capability. New synthetic manual test course/assignment via normal APIs, no model generation/email/customer writes. Current root owns exact safeguards/rollback and native frontend/prod release only after acceptance. Evidence .release-evidence/learner121-20261118.

## Current — 2026-11-18: source evidence118 released and live accepted

Production API/three workers/native CT137 and DEV API/frontend/sole worker are
0.11.118, exact `6a234b54520a035a2285cf090b1b046d6e80335e`. DEV image10dd8a7f /
worker65040e8e/env6759aa16, Renderdep-dbuhogojo6nc73a4tpe0,
Verceldpl_GmdtnNYDEd5cmzjwjtdRB5tBXxDn/controller RELEASE_OK. MasterCI44229897186,
DEVCI44229127067/build44230375530, protected44231840661/native44229376951 SUCCESS.
Production image d5fb0600a908cd27addc17aadf812e33fc4bc08da9b8ab2bbe63260019b07fa0,
green slot; blue116/68fc9109 retained. Native current6a234b54, previous116/68fc9109,
additional115/8e7ae2e8 and explicit299/359 retained. Signed0188 restore/restricted
current116 reader and independent owned DB/plaintext cleanup PASS; no migration.

Repeated source evidence is separate from a unique edit anchor. All occurrences
are retained; factual decisions split per source row. Explicit row-only grouped
replacement/history/undo and approved-pin child identities passed. Unknown
inference is never retried. Ordinary DEV390->412 full644776chars/19blocks reused
all47main+6accepted pending replies,0new inference;186.365s,106owner questions,
0machine-unverified,11prior safe auto edits EXACT. Real source conflicts still
require per-item owner facts, never guessed column priority. This is source-review
acceptance, NOT a newly generated full catalogue course or a three-course matrix.

Final C backend bytes equal B7d346d95; only repeated-row UI label/regression and
journal changed. 8982API/1skip and1817web/197files, focused26/type/lint/quality,
69page native build PASS. C coherent DEV re-read412 without dispatch and validated
real saved two-child approved pins. Production permanent QA83552 fixture345a1eea
passed scoped2occurrence save/undo/redo/approve/download,4HTTP409 negatives and
cross-tenant404,0modelcalls; live active-methodologist UI/pinned read-only snapshot
PASS. Fixture retained intentionally; no emails/indexing/course generation.

All9Lombard course metadata/structures exact; two legacy source approvals retain
ALL original/working text, spans, questions, journal and approval identity. Whole
response hash changed solely because new technical fields can_recheck=false and
analysis.question_context_policy=null were added; stripping only these verified
fields restores exact old full-response hashes. Failed coarse check retained.
Furniture original binary00783869/source metadata/course/all quizzes unchanged.
Employee results not separately freshly hashed; no employee/customer writes.

Private evidence `.release-evidence/source-evidence118c-20261118` in linked
`source-evidence118-release-20261118`; failed A388/B/C operational receipts remain.
Bounded standing cleanup removed2old stopped/no-volume DEV copies after all3
candidate16blob recovery checks;82other containers unchanged,6.86GBfree. CT137
v1 staged-pair preflight deleted0. Explicit pending118packetv2 moves optional
113/114 recovery offhost, keeps current116/actual115/299/359 on host; canonical
oldest-first RELEASE-ONLY113 then114 cleanup, all staging unchanged, budget1.36GB
met at1.859GB. Original accepted recovery archives retained. Current release now
adds118. No local Docker, provider/model/reasoning/plan/voice/rights/reserve change.
Current scope complete; full ENG-074 course still awaits genuine source facts.

## Current —2026-11-18: source118B LOCAL accepted; DEV388 semantic NO_GO

DEV118 exact3c1eba22 coherent API/frontend/soleworker8ab0b6d2, imageea51c36e/
env813d24f1; CI44219009564/build44220347805, Renderdep-dbugevkipgvc738rpdog,
Verceldpl_A8Wn9aJcEEKB3DVu8eEKvhxwcBEa/controller RELEASE_OK. Source364->388
completed;107questions/11good auto unchanged,0unverified. One unexpected new
corrective call08c21868IN652OUT caused by nested assistant JSON key order after
JSONB and returned false s6-1; NOT accepted. Main47 and5pending reused. No new
course/source facts/customer edits, original644776chars and selected2parts exact.
LOCALB canonical typed corrective assistant JSON wire/identity, old2messages and
47keys exact, projection7. Actual JSONB-order53reply replay0calls PASS106issues/
0unverified/11auto;8982API/1skip/quality PASS. Frontend unchanged from3c accepted
1817tests/build69. Next exactB CI/image/DEV, equivalent known accepted corrective
receipt restore with provenance, ordinary source388 recheck with0new modelcalls.
Keep bad08c/history; unknown never retried. Production116 unchanged. Signed
production/native116/rollback115 retained, K/116 extraDEV copies retained. Minimum
standing cleanup3oldestno-volume images/16blobs each verified,81others preserved;
currentDEV118 then added one container. Private A owns exact outcomes. No local
Docker/provider/reasoning/billing/rights/voice/resource changes.

## Current —2026-11-17: DEV117L verified; native full Excel357 awaiting factual decisions

DEV API/frontend/sole worker exact718d4f24ac8dcafea5f59a04b1d449544b222ac2,
CI44140916545/build44142297465 SUCCESS; image2b0d9bb0/worker033d49a5/env6aa9ce52.
Renderdep-dbu9c08m7kps73bctrrg,Verceldpl_5ecZKA3SzYF5ADJid6B9ScchhywN,
controller RELEASE_OK. Previous K warmstopped retained; production116 unchanged.
Native ordinary UI ONE start321->322 accepted200; ALL19source blocks completed357
in457.222s. Forty main author/reviewer receipts reused, ONLY7new paid Luna6 HIGH
formatter replies150772IN/10529OUT,0unsettled. Exact final all19 cached replay PASS
0calls/DB writes. Not47fresh calls: native47includes cached/legacy unknown usage.
Seven wrong row refs corrected; same-object/literal readback PASS.112questions
versus116,12unbound versus17,15verification-required versus23. Original644776chars,
both learning+catalogue parts and ALL11cosmetic edits EXACT. ApprovalNULL/no course.
UI357 correct00079199 row/question/citation, approval disabled;102lightGET/1terminal
archive/0extraPOST/0HTTPerrors. Screenshot/private L receipts retained.
Remaining single-span evidence contract cannot represent repeated same-row or
multi-row quotes; escaped/truncated author fallbacks remain unverified. Do not
classify those machine address defects as proved product ambiguities. Continue
on saved357/rejection-cause evidence; no blind repeat of author/review/generation,
new critic or SKU regex. Human confirms actual per-product facts, never arbitrary
column priority. Initial8genuine-discrepancy owner packet private address-1, blank
answers. Full course/all lessons/tests and production117 gates OPEN. Production
original/document/course/quizzes freshly unchanged18:01Z; employee results untouched
but not separately freshly hashed. No local Docker, billing/provider/schema change.
L local8965API/1skip/43focused/666critical/quality PASS; K orphan guard remains exact
and real-PG verified. ENG080/081/082, CHG-SOURCE-LOCK117K/ADDRESS117L are current.

## Current —2026-11-17: DEV117I deployed; J I/O correction LOCAL ready

DEV API/frontend/sole worker exact0655d790 coherent (CI44106279564,
build44108225262, Renderdep-dbu6q449v7es73dj0slg,
Verceldpl_AHEjc4ZAe8c36aSBp9CfYSdKx9PM, worker27fffd87/image4ea8b119).
Ordinary UI recovery295->296 succeeded once; worker admission full-history
SELECT then lost DB connection BEFORE claim/inference.296 queued, active0,
13/19blocks/18known completed replies retained. ENG080: archive30MB with22MB
queued source copies, old4500ms UI full-history polling and repeated worker
claim reads. Heavy poll stopped by leaving source page; no model/task killed.
J local stream/latest-metadata/light-status correction passes8956API/1skip,
1814web/197files/types/lint/build69/69/quality. All model contracts exact I;
no schema, source fact, provider/reasoning/billing/local Docker/customer change.
Actual VM stream295 hash matches immutable snapshot, zero writes/calls.
Next: exact J CI/image/coherent DEV, redispatch SAME296 after no-active proof;
never regenerate13completed parts. Real product ambiguities require per-product
owner facts. Full source/course/all lessons/tests and production117 NOT GO.
Private evidence J=.release-evidence/furniture-source117j-20261117;
ENG079/080, CHG-SOURCE-IO117J. All older current headings below are historical.

## Current gate —2026-11-17T14:40Z: production117 NOT GO

Production116/68fc9109 preserved. DEV117H exact42d587ce is coherent, but native
source is interrupted295 after13/19blocks/18known completions, no unsettled
inference. ENG079 deferred continuation DB disconnect is locally corrected;
recovery-only117I8952API/1skip/65focused/quality1004-2174 and actual295 zero-call
proof PASS. NOT deployed or full-source accepted yet. Preserve H model contracts,
all completed parts, current rollout and rollback. Explicit-reference context
pilot is separately preserved NOT GO (it omitted prior genuine findings).
Full course/all lessons/tests require verified owner product facts. Never
reinterpret source-only or local technical checks as production acceptance.

## Historical DEV117G source checkpoint —superseded by H above

DEV API/frontend/sole VM worker exact44b7210166e5a1e94873093660f81bea25b505e3,
version117 RELEASE_OK; latest actual source234 is F14043 full19blocks,
in_review/121questions/11cosmetic edits/approvalNULL. G literal-reference fix
reprojects all48known receipts0calls/0writes, no native G recheck posted.
LOCAL H subject-scope role and bounded quote handling pass8936API/1skip/31focused/
quality1004-2174; saved14=3real/all bound,18=0false, native H pending.
Human verified product facts remain required. Full native course/all lessons/tests
and production117 are NOT accepted.
Production remains116/68fc9109 with rollback preserved; no schema/provider/billing/
customer changes. CI44077894211/build44078925904 and final exact DEV reconciliation
PASS; current details and ENG078 residual question limitations are in CODEX_HANDOFF
and CHG-SOURCE-CATALOG117. Do not relabel source-only acceptance as a full course
or resume already completed source calls.

## COMPLETE 2026-11-16 — ENG-073 recovery116 accepted and in production

result: ENG-073 CLOSED. Runtime/tag v0.11.116 exact
68fc9109605fa06c195ed318f81a1ef639fcedb9. Production native frontend/API/three
workers and DEV API/frontend/solee57f8ba2 worker independently read back exactsource.
Production blue image0c2ad75ef0a3a754de29bc36394adecdfbad7135a9b05ba30cd48aec26978947;
115green rollback retained. No schema migration, CT125/DEV0188 unchanged.

changed: One existing document-wide JSON recovery helper now serves normal raw
provider and managed completion. Only a fully returned invalid JSON reply may
cause one format-only reissue; current corrective bytes match custody identity.
Timeout/unknown/callback exceptions never trigger that retry. Completed good
parts and original invalid reply/usage remain replayable, no new semantic critic.

verified: Saved actual D/E and real normal run_analysis/custody regression PASS;
993source-file final image and retained replay0freshcalls PASS. API8885pass/1skip,
focused106, quality1004/2174. DEV ordinary Luna6/HIGH two new sources PASS:
3useful corrections/0questions approved16 and intact genuine conflict/1question
retained15;6calls63307IN4154OUT. MasterCI43878299330, protected43879683371,
devCI43875623476, native dev43875686597 SUCCESS. Fresh encrypted backup/signed
0188 restore RPO113s/RTO18s/current115 restricted reader and independent owned
cleanup PASS. Watchdog identity-only/timers/oneshot PASS.9customer course+structure
and2DI approval hashes unchanged;0customer document/course/employee writes.

blockers: None for this bounded recovery fix. Fresh DEV replies were valid JSON;
saved actual failure proves malformed recovery, native DEV proves the ordinary
HTTP/worker/persistence flow. No claim of a fresh non-managed malformed HTTP
incident or fresh production inference. Only existing paid Luna used, no DeepSeek,
local Docker, provider/model/reasoning/plan/global-settings change. Three obsolete
recoverable stopped DEV copies/images removed under standing minimum authority;
no native cleanup, volumes or customer data removed. Traffic rollback not invoked.

next: No duplicate generation/deployment required. Preserve fixtures, old failed
D, exact immutable artifact and115rollback. Metadata-only closeout child must not
move application tag or be represented as deployed. Canonical records:
CHG-SOURCE-JSON116, RUN-SOURCE116-DEV-LUNA/PRODUCTION-20261116 and ENG-073.
Private receipts A=.release-evidence/source-json116-20261116.

## Historical115 controls — JSON gap resolved by116 above

Current runtime remains115/8e7ae2e8, no deployment/config/customer writes. Owner
selected existing paid Luna only. Actual production-code isolated controls made
9fresh Luna5.6 calls:3useful corrections, original referents retained, real source
questions preserved, and a new unsafe writer edit/false conflict rejected by the
native reviewer. One known malformed-JSON D response stopped safely; E required
explicit use of the existing managed JSON helper. Bounded semantic PASS does NOT
prove fully automatic ordinary HTTP source-review: ENG-073 is OPEN and the source
API has no operation-local Luna selection. No DeepSeek fallback/global reorder.
Full truth/usage/proof boundaries: RUN-SOURCE115-PRODUCTION-FRESH-LUNA-20261116 in
GENERATION_ENGINE_CHANGE_HISTORY, GENERATION_ENGINE_ERRORS and TEST_RUN_LEDGER;
private .release-evidence/source-autocorrect115-production-fresh-20261116.
Do not repeat the completed9calls or overwrite D's failed outcome. New work should
unify known-completion JSON recovery, using the saved D reply first; unknown
requests must remain non-retryable. Prior115 release receipts below stay valid.

## COMPLETE 2026-11-16 — source autocorrect115 accepted and released

Runtime/tag v0.11.115 exact8e7ae2e80cb9c719d8b951dafcf31885d463c233;
protected image3b9dd56693186ee93ca5fc95a49ecf027b7552d00f55299ebfd17d3948db7f4f.
MasterCI43836542603, devCI43834192226, protected43837537267 and allowed dev native
build43834202032 SUCCESS. DEV API/frontend/sole85b5d9b7 worker973b7330 exactsource;
production green API+threeworkers3b9, public/private health and native frontend
all exact115 independently read back. No schema migration, CT125/DEV0188.

Known DI corruption is a grammar auto edit, not OCR. Saved actual false reviewer
answers now withheld by guarded-ingressv3/analysisv5 without fresh inference;
two existing author/reviewer stages retained, no added critic. Necessity/head
witness plus conservative dictionary veto; unsure cosmetics retain original and
are not invented human questions. Missing dictionary abstains. Possible excessive
withholding is tested, not represented as universal semantic correctness.

Actual ordinary DEV Luna6/HIGH source-only controls: positive3useful corrections,
DI/contract referents retained,0human questions; real contradiction unchanged,
exactly1human question. Each3calls including existing preparation; total63124IN/
3509OUT, usagecomplete, currency UNKNOWN existing Luna allocation. Positive source
approved revision16/reloaded; conflict retained revision15. Two synthetic fixtures
persist in permanent QA; unrelated index jobs cancelled before any worker claim.
No full course generation, embeddings or fresh production paid-model request.
LOCAL final Luna5.6 controls and exact production-image replay0calls are separate
evidence; native DEV model did not propose the DI corruption, so no claim that
native rejected-proposal count is1 (it is0). Saved false-positive replay proves veto.

Full LOCAL API8876pass/1skip, web197files1806pass, final28admission, quality1004/2174;
exact masterCI passed. Final protected-image993sourcefiles and full source-review
replay0calls PASS. Signed fresh0188 restore RPO74s/RTO19s, current114 restricted
reader/settings-history equality PASS; owned restore DB/plaintext absent separately.
Rollback114blue retained, native114 immediate recovery/113 additional rollback and
extras299/359 retained. Monitoring identity-only update and both timers/oneshot PASS.
Actual traffic rollback not invoked. Nine Lombard course+structure hashes and both
current/historical DI approval hashes identical before/after;0customer/employee writes.
Settings/history92c63625...3ff, provider configuration/plans/voice/reserve unchanged.

Private A=.release-evidence/source-autocorrect115-20261116. final-release115.json,
DEV custody/events, exact CI/attestation, predeployR2 GO, restore/cleanup, native
technical and independent watchdog/runtime/public readback own granular proof.
Temporary source-autocorrect plan removed after this canonical closeout. Do not
retag the application for a later documentation-only commit or replay completed
jobs/deployments. No further release or customer correction remains for this task.

## COMPLETE 2026-11-15 — standalone checks114 accepted in DEV and production

Runtime/tag v0.11.114 exacte3f0296ddd2c50ac5df3bf4545d975282a4eef8f, image922e5ad9.
MasterCI43732232759/dev43732590800/protected43732980566/native43732505736 SUCCESS;
protected plane upgrade43731387573 and independently installed4d85d234 controller
accepted. Exact final DEV controller/API/frontend/sole VMworker5f973b83 and
production four-service/public/private/native readback PASS, both databases0188,
three new FORCE RLS tables/restricted lms_app, original settings/history unchanged.

Ordinary non-demo QA roles tested author creation/publication/employee assignment,
saved answers/reload,0% first attempt/100% retry and retained history. Production
also changed a question and key in currentrev2: old assignedrev1, old question
and grades remained. No course/lesson/enrollment created: DEV125/652/17 and
production35/135/50 unchanged. No customer-course write/model call/new paid tier.
Local8843APIpass1skip before final6role tests; final14focused,187controller/
bundle/workflow,21version/workflow,1806web,7new and33old built browser scenarios,
69-page build, types/lint/quality/real Supabase migration+RLS+concurrency passed.

Fresh postartifact encrypted archive bce3c2fa restored/signed:131tables127FORCE,
18s; current112 restricted reader passed, owned restore DB/temp absent separately.
Production112green retained and reads against0188, native113 recovery/112 rollback
and extras299/359 retained. Watchdog only expected SHA/image updated; independent
configuration/timer/oneshot readback passed. Actual traffic rollback not invoked.

Failures retained: missing epoch and notes caught before production application
dispatch; CI now checks both against real repo. No tag moved. Original live PROD
harness stopped on author-results timeout (cause UNKNOWN); fresh same-record
ordinary author API/UI readback passed. Continuation textarea matcher/UTF8 clone
errors were harness-only, corrected without repeating assignment/attempts; final
R2 continuation PASS. This is not a claim that the original timeout was diagnosed.
Private A=.release-evidence/knowledge-checks114-20261115, final product/structural
gates, ledger and handoff; runtime/tag remain e3 after metadata closeout.

## COMPLETE 2026-11-15 — visual editor113 accepted

Native/frontend0.11.113 exact37cad08cc231bc4d49d26442de2ffe672c85f61a, masterCI43714502503/native43714546786 SUCCESS. Canonical native RELEASE_OK plus independent host/public/provider readback PASS; existing API/workers112b3bc and DEV API bbee/worker108/gitdev preserved. Final196files/1796web,150focused/type/lint/build67;38browser+3finalstyle cases PASS. Actual ordinary QA methodologists each saved/reloaded one new owned lesson in DEV and production, with exact expected Markdown/table/CRLF/ordinals and draft/source state. Three actual protected source images per environment passed picker/caption/reload with0writes; independent evidence/screenshot review accepted bounded V1. No customer/course generation/model/provider/schema change. New image upload, accordions and standalone assessment remain separate.

Native113 current;112 immediate previous recovery,111 distinct rollback and explicit extras299/359 retained. Only110 release/staging pair removed under standing minimal cleanup after exact native budget1360078958B, original success/offhost archive+manifest hashes and independent readback; recovery remains local. Failed preflights retained, no guard relaxed. Runtime/tag/source stay37cad08c; closeout documentation only changes metadata. PrivateA=.release-evidence/visual-editor113-20261115, root final/product receipts and REVIEW.md; canonical handoff and plan own current continuation.

## COMPLETE 2026-11-15 — assistant112 released and live accepted

result: Production API/three workers/native frontend0.11.112 exact b3bc46986e00b1d915b2d60641adc24b8fa4e957, imagefb4b4f2e; CI43704339066/protected43704968063/native43704413627 SUCCESS. Public/private/source/4runtime/readback PASS. Original Lombardb05421bb all8L8quizzes31cards/source113 unchanged. No migration/customer edits/provider or billing changes.
changed: Lossless quote registry and server-owned inventory; explicit whole-course candidate/adjudicator model review, unresolved/rejected observations distinct; optional enabled-Luna-only selection without fallback. Default route/reasoning/confirmation retained. Actual DEVbbee and finalb3bc differ only3documentation files;3694otherGit objects equal.
verified: Ordinary DEVsamecash8L31Q55.296s/2Luna completions, own false multi-answer claim rejected without hints. Ordinary productionsynthetic7cdc5L18Q18.256s/1Luna completion, desktop1440/mobile390, no apply, exact before/after all data. Wrong selectedscope422 before model; routing exact prior111 snapshot; schema0187/settings-history92c636 preserved.36focusedAPI/195files1772web/build67/types/lint/quality1004-2174 plus exactCI PASS. Attested image983Git sources/97deps cold PASS; fresh signed restore131tables127FORCE/current111reader and owned cleanup PASS.
blockers: None for bounded assistant release. Blind discovery still misses minor IIN label typo; not infallible critic/full generation/image-pixel acceptance. Actual native token/invoice/model alias not exposed. All failed metadata/CRLF/precreation-binding attempts retained and reconciled; no unknown mutation/model replay.
next: No further deploy/model call required. Private .release-evidence/assistant-release112-final-20261115/REVIEW.md, root112-live-acceptance.json and final gate own receipts. Native112 current/111previous/110retained/extras299+359; obsolete109 only removed after accepted offhost recovery; backend111blue/de6 retained. Joint rollback frontend111 then backend111. Permanent DEVclonece8537c2 remains unpublished text/source QA projection, never assign or claim fresh ingestion/OCR; DEV API/frontendbbee and VMworker1084247797d retained. Do not apply even confirmed cash proposal: owner keeps course unchanged. Final closeout docs may be feature-only child; master/tag/runtime remain b3bc. Older headers below are historical.

## COMPLETE 2026-11-14T19:54:05.773902+00:00 — assistant111 released and live accepted

result: Production API/three workers and native frontend0.11.111 exact `966ad998995ab28e30a9c0f53e8a34dd6b50f116`; protected43632490804, masterCI43631590264, nativebuild43631701283 SUCCESS. Public/private/four running containers restart0 and watchdog111 independently read back. Backend108dc23/ad450 rollback retained; native previous11044/retained10991/extras299+359 retained. No migration/customer-course edit/model order/billing change.
changed: Full source-first immutable approved source + all lesson/module texts + quizzes/choices/authored keys/explanations through existing assistant. Removed input clipping; no new catalog key/cap or critic. Existing32768 editorial budget and incomplete-output422; source-checked explicit confirmation retained. Native context and existing output/application limits remain. Legacy unpinned editions visibly unavailable, never silently latest.
verified: Actual DEV blind5818char lesson/3cards found tail AND/OR and wrong key in9.292s; sourcechecked model382char correction2.576s explicitly applied to separate unpublishedQA draft, two good cards/accepted template unchanged. One redundant false-positive remark retained advisory. Actual production ordinarymethodologist QA83552ce6/course7cdc46f9: complete pinnedsource1547chars/5lessons/18questions/context39781chars64331bytes; fresh review3.430s, correct source quotations and four question keys independently checked, no false material issue in this case. History restored, 1440/390 UI checked, course metadata/structure byte-equivalent after review. Three fresh modeloperations total, conservative USD0.4109346 reserved under approved0.50; actualtokens/invoice/returnedmodelalias UNKNOWN. Runtime routing5 DeepSeekFlash primary/Luna5.6 reserve unchanged; no tenant override.
blockers: None for this assistant task. Not a full fresh generation or autonomous quiz-edit acceptance. Original cold/cleanup harness failures preserved; no unknown model request or duplicated inference. Existing short output/handoff limits and model false-positive risk documented.
next: No further deploy/model call required. A=.release-evidence/assistant-context111-20261114; root111-live-acceptance.json, prod111-browser-acceptance.json, prod111-independent-acceptance.json, native111-technical-readback.json, prod111-final-readback.executed.json. Retain DEV e39189a4 negative-control draft/wrong key and untouched standards parent. DEV semantic sourcea9 equals all application/scripts/workflow blobs in966; no regeneration for metadata-only child. Current DEV API readback NOT_VERIFIED_AT_CLOSEOUT; DEVworker1084247797d unchanged. Old header blocks below are historical.

## Candidate111 assistant DEV acceptance — 2026-11-15

Bounded complete-context assistant path accepted in real DEV a9b16911: fullsource8642chars, lesson5818,3cards/keys, both blind controls found, sourcechecked model proposal applied after explicit confirmation; good cards and originalsource/template unchanged. Two modelcalls9.292s/2.576s, one nonblocking false-positive review comment preserved. No claim of perfect review, newgeneration acceptance or automatic edits. Full135API/98web/8812backend/initial1770web and exactdevelopCI43626918779 passed. New release-notes-only child must demonstrate identical application/prompt blobs; no semantic re-generation needed for unchanged bytes. Production backend108/frontend110 remain current until final exactCI, protectedartifact/backup/rollback, nativefrontend and livecheck. Schema0187/catalog40/settings/roles/providerplans unchanged. A=.release-evidence/assistant-context111-20261114.

## CURRENT 2026-11-13T08:07:43.005792+00:00 — production 0.11.108 accepted

API/threeworkers/nativeCT137 frontend exact `dc23b69cf5d1b5af4a85a21a064472bec98adfd4`, image`ad45056c84cf5a369c8cd1d437f1d5a5544ae1be9f44593f80549cfd9d594a7d`, activegreen/restart0/schema0187. Actual protected image also accepted in DEV; soleworker4247797d. Production107blue/native86 rollback retained. Same107-generated syntheticcourse7cdc46f9 completed on108 through real methodologist review/publication, QA018 assignment via link/PIN withoutemail,5lessons18answers/5quiz100%,activecertificate/publicverification/PDF/journal30columnCSV. Originalteaching content/source18 unchanged; six Lombard cohorts unchanged. No modelcalls108 or clientwrites. Full details and restore-helper BLOCKED/UNKNOWNfinally + separate bounded readiness reconciliation are preserved in current CODEX_HANDOFF; do not infer executedapplicationrollback or fresh108 generation. Prior current headers below are history, not current topology. Standing recoverable minimum cleanup authority is committed inAGENTS/OPS012; actually removed only obsoletefrontend82 and stoppedDEV104 after preservation/recovery proof. H18/production108-closeout/final-course-proof.json and prod108-closeout-read.executed.json.

## CURRENT 2026-11-13T05:55:35.368558+00:00 — LOCAL108 accepted; production107 content GO, live approval blocked

Production107652393db/image08fd and nativefrontend86 remain active; source107/new5L18Q contentGO but fullflow notaccepted: source review409 due ENG072 serializer manifest defect. LOCAL108 fixes metadata buckets and exactreceipt-only legacy reading without source/course/history rewrite, prompts or newinference. Fullbackend8799PASS1skip, web195files1766PASS, final67pagebuild/type/scopedlint/quality1004-2174/version20PASS; saved3native+newprod manifests recovered0calls. ActualDEV108 and protectedproduction/nativefrontend108 remain pending. Ownernewcourseauthor/dates and recipientfirstassignment UX included. See latestCODEX_HANDOFF and H18/local108-root-review.json; do not use older statusheaders asruntime truth. Standingroutinecleanupauthority inAGENTS/OPS01213Nov preservesalllive/currentrollback/extra recovery/DB/volumes/customer/backups.

# Current 2026-11-13T00:10:18.396331+00:00 — LOCAL106 final integration; DEV105/PDF held; production90 unchanged

Canonical handoff top overrides stale historical headers below. BrowserQA methodologist login/exactheldjob works;0newgenerations. Full8755localtests/quality/contracts/actual38+35+14descriptors0calls passed before final retained-metadata transport completion; final gates pending. Nine existing runtime files, no semantic prompt/source/schema change. Nativecash/DS/protectedprod/live OPEN, sameDSUSD1spent0/cleanupauthority0.

# Current 2026-11-12T23:40:24.108130+00:00 — LOCAL106 fix pending; DEV105 PDF held; production90 unchanged

Read CURRENT CODEX_HANDOFF top: actual Postgres JSONB reordered dynamic evidence keys and rejected stored custody; LOCAL106 primary recognizer fix and exact38request0call proof pass, retention/history fix under independent implementation. No106commit/deploy/nativeacceptance yet. PDF content17L68Q pre-final practicalGO but last metadata response lost; preserve38completed/originalclaim/knownusage, one narrowacknowledgedDEVmetadata retry onlyafter106gates. Cash/DS/prod/live OPEN; samefinalDSUSD1spent0/cleanupauthority0. Older paragraphs below arehistorical.

# Current 2026-11-12T22:35:55.109199+00:00 — DEPLOYED DEV105; production90 retained; full course gates pending

DEV105 is deployed and independently read back at exact66107151bfccbbb4981ffc92407c5bd968f98dca/imagebba2e5f0/soleworker747e91b1/env97b9b3dc. CI43315960959/build43317144400success, cold201files/rollback/restart/RELEASE_OK passed. Native standards1045L19Q accepted with exact105equivalence; SAMEPDF23716495 recoveredcapturedplan105 and currentlyordinarycontinues91722 with14savedstages; cash/DeepSeek/protectedproduction/live pending. This supersedes earlier LOCAL105/no-commit paragraphs below. Production90/API16504/nativefrontend86/schema0187 has not been changed by this work. Use currentCODEX_HANDOFF top and immutableH18/H26 receipts for exact active state and bounds; no source/customer edits, plan changes or cleanup authority.

## CURRENT 2026-11-12T21:59:54.083678+00:00 — LOCAL105 technical recovery PASS; PDF retained, no new model calls

result: Native104standards remainsCONTENT_GO5L19Q/coursecfafbd34/14LunaHIGHcalls268685IN29731OUT; all12oldstages preserved0repeatedHTTP. NativePDF23716495-11a2-40bf-900c-560ab6f86841 interrupted/reconciliation afterONEknowncompleteHTTP200 plan64545IN2804OUT/17units/0authors; original7245bytes SHA5eddf884 retained. No actual newmodelcalls since this knownplan. DoNOTrestart/replanPDF or regenerate acceptedstandards.
changed: LOCAL105 restores earlierprimary-dominates behavior recordedR2PDFhistory: ownedtransportstructure allows sameprimary/support membership, strictcanonicalcompiler unchanged; V11 copies/stripsONLY11redundantsupportrefs beforeformatting AND allocation, separatetrueoriginalraw/normalizedhashreceipt/semanticapprovalfalse. Three runtimefiles only; VERSION/API/web105/releasenotes. OneS76headingstillunassigned, existingmodelallocator handlesit; notdroppedbycode. OldV9/V10strictconsumers/defaults preserved. No newrole/critic/semanticregex/sizeguard/migration/providerresource.
verified:9newpure+mixedpipeline+actualmanaged/claim/finalize/coldretainedtests;145focused/17relevantPASS; full8709PASS1skip7warnings122.38s; quality1004/2174/version105/releasecontract185head0187/388journalPASS. Independentstaticreview no blocker. ExactnativePDF request/schema/wirehash+unchangedrawdecodePASS0calls ->existingallocationONLYS76; actualnative104standards14descriptors/finalcourse4a05a50c unchanged0calls (NOTfresh105). SavedLOCAL3currentcontroller19/41/24/allold35nativeV9/V10descriptors unchanged0calls. GraphREADY3645f90e3ef90fe7a2c77e0644d01dba2c490e2769a74bd46bda319e8f99083e/2676sources,CG2594/GF35529nodes120433edges2632sources/exclusionPASS. Allownedtest/graphhelpersclosed0.
blockers: No105commit/push/CI/image/runtime/recoveryyet. CurrentDEV104b7de/image351fa/soleworkerf943/envf96f/Renderdep-dbr2n5g/VercelD1nw stillcurrent. Production90/API16504/frontend86/schema0187 unchanged; samefinalDeepSeekUSD1spent0/cleanupauthority0. STDcitation771784a3NULLretainedadvisory/factualkeycorrect, automatereviewfalse/sourceholdfalse unchanged. Cashnotstarted. Source/error/testjournalsupdatedENG070, agentQA001; no source/customer edits.
next: Scoped105commit+canonicalprojectpush/remoteaccountSHAreceipts; bind105ops fromSUCCESSFULcorrected104helpers/201paths(no newruntimefiles, doNOTappend4again), env104f96f guard, rollbackb7de/351fa/f943. CI/build-only/attestedimage/cold201/free>=6/soleworker/controller exact105. Recover SAMEPDFcapturedplan viaordinaryresume{} ONLYifretained_response_replay_available=true, no explicitunknownretry ornewplanPOST; outputuniquerecovery105folder undernative-dev104-pdf, preserveoldraw. S76oneallocationthenauthors. Native104stdtransfermustexplicitlybindnewcommithashes/14exactrequests/finalsamecourse; notclaimfresh105. FullPDF+cashnativeQA ->finalDeepSeek existingUSD1 ->protectedprod/fullsyntheticlive. Do notstopatthishandoff.

## CURRENT 2026-11-12T20:55:37.379586+00:00 — LOCAL104 source freeze PASS; preparing commit and DEV delivery

result: Three complete LOCAL logical courses practicalGO: standards7L26Q/396a9dab, PDF18L71Q/51d9ac35, cash9L36Q/c3bedb6b with10originalimages/11placements; root+independent full content/source/matrix/reference QA. Full current V11 exact saved-message/schema replay19/41/24PASS0calls; legacy35actualV9/V10native descriptors/output unchanged0calls. Not fresh native DEV acceptance.
changed: J metadata-only recovery, K opt-in owned-final-field typography, V11 fresh admission/version104 complete locally. Historical defaults/policies remain unchanged. All9bodies/titles/35peerquestions and images retained around actual scoped cash model repair; no manual content changes. No migration/new provider resource/customer-course edit.
verified: Final full unit8698PASS1skip7warnings122.37s; preceding broadAPI9862PASS547SKIP9FAIL were exactly9staleV10 fresh-admission expectations, correctedonlyinthree explicit contract tests then63PASS and full8698PASS. Quality1004/2174PASS, release-contract185revisions/head0187/Celery/40deps/388journalPASS. CG1.6.2 2593files/GF0.9.105 35520nodes120384edges2631sources/exclusionPASS, read-onlyREADY source180c2acc7a424baff376880af9a3e5a90a93f90576deb585dda964c57360a3cc/2675files. Independent final code review no confirmed blocker. Live VM read-onlypreflightPASS103soleworkeridle/queues0/free7.62GiB/mem7.54GiB/productionprojectionunchanged.
blockers: No104commit/push/CI/image/deploy yet; exact source freeze/ops binding in progress. DEV103ef4/imagea6fe/worker307f/env46db remains current, oldnative103contentNO_GO immutable. Production90/API16504/frontend86/schema0187 unchanged; cleanupauthority0/finalDeepSeekUSD1spent0. All owned local tests/graph/helpers COMPLETE; no model calls active.
next: Scoped104commit/projectcredentialpush+independentremoteSHA/account receipts, CI/build-only/attestedimage, env/cold201files/soleworker/controller exactreadback; THREE freshnativeDEV Luna6HIGH fullcourses with independent all-content/media QA, authorized DeepSeek, protectedproduction/live fullsynthetic. Do not restart historical failed experiments, rerun authors for metadata or use LOCAL replay as native proof.

# Current 2026-11-12T20:51:40.279912+00:00 — LOCAL104 three-course content GO; DEV/prod gates remain open

V11 LOCAL complete controls standards7/26, PDF18/71, cash9/36 plus10originalimages/11placements pass root+independent practical source/matrix/reference review. Exact current-controller saved-message/schema revalidation19/41/24stages and legacy35native descriptors PASS0newcalls. Fresh104admission/version local only; full suite41802pending/fresh-admission expectations under investigation, quality1004/2174PASS. DEV103ef4/imagea6fe/soleworker307f/env46db, production90/API16504/frontend86 remain unchanged; current native3/DeepSeek/protectedprod/live NOTaccepted. Canonical handoff/H25 own exact evidence; cleanupauthority0/finalDeepSeekUSD1spent0.

# Current 2026-11-12T18:21:17.547309+00:00 — 2of3 LOCAL contentGO; cash22982 ACTIVE

Standards7L26Q/18calls andPDF18L71Q/41logicalcalls acceptedroot+independent onapprovedsources,0manualcontentedits. PDF original18unitplanreused0POST withoneallocation; V11standardsactual18requests/resulttransferexact0calls. CashfreshV11active22982/10assetsQA pending; no duplicatehelpers. V11fullyregisteredLOCALonly/routerstillV10/version103/DEVef4/imagea6fe/worker307f/env46db; production90/API16504/frontend86 unchanged. CODEX_HANDOFF/CHG104C owngates; no cleanupauthority, finalDeepSeekUSD1spent0.

# Current 2026-11-12T17:46:03.170267+00:00 — V11 LOCAL recovery complete; SAME PDF ACTIVE34226

Full8661unitPASS/123ownedmanaged-cloud/cold/qualityPASS/graphsupdated. V11scope+missing-planmodelallocation fullyregistered butrouterstillV10/no deploy. Acceptedfreshstandards transferredby exact18request/finalcourse replay0calls, notnewgeneration. SameoriginalPDFlogicalrun continuesfromknown18unitplan0repeatplanPOST in34226, newoutputH25/fresh-local-v11-pdf; fullcontentpending/cashnotstarted. DEV103ef4/imagea6fe/worker307f/env46db andproduction90/API16504/frontend86 unchanged. CODEX_HANDOFF/CHG104C ownexactgates.

# Current 2026-11-12T17:26:16.884743+00:00 — LOCAL104 standards1of3GO; PDF plan failure caught LOCAL

One complete freshLOCALstandards7L26Q passesroot+independent practicalQA,18actualLuna6HIGHcalls/650.984s/no manualedits. FreshPDF47378ended afteroneknown18unitplan omitted onlyintroductoryS28; noauthors/course/nativeDEVjob, no retry. ENG068/CODEX_HANDOFF own exactsavedplan continuation requirements. Cashnotstarted. LOCALopt-in prototypedefaultfalse; no104admission/push/deploy; nativeDEV103 contentNO_GO andproduction90unchanged. No active model/helper known; allcleanupauthoritiesconsumed.

# Current 2026-11-12T17:21:02.344985+00:00 — LOCAL104 standards1of3GO; PDF47378 ACTIVE

ActualfreshLOCALstandards7L26Q,18Luna6HIGHcalls319757IN31723OUT650.984s, root+independentPRACTICAL_GO/no manualedits; source/model/stageproofH25. FreshPDF47378active, cashnotstarted; doNOTduplicate. Defaultfalse opt-in prototype only, no104admission/push/deploy. DEV103ef4/imagea6fe/worker307f/env46db healthy butnative103contentNO_GO unchanged; production90/API16504/frontend86 unchanged. ThreefreshLOCALGO required beforefurtherDEVcontenttransfer; nativeworker/RLS/liveUI/media acceptance remains separate. CODEX_HANDOFF/CHG-L104A/B ownexactgates.

# Current 2026-11-12T17:06:49.136964+00:00 — DEV103 healthy; content NO_GO; LOCAL104 fresh check active

DEV runtime remains ef4b9133/version103/imagea6fe/soleworker307f/env46db; production90/API16504/frontend86 unchanged. Native103 standards completed7L27Q/18calls333275IN30826OUT but semantic NO_GO on3omitted-scope cards. LOCAL104 opt-in title-context prototype only, defaultfalse/no routing or deployment change;43focusedtests/qualityPASS, fullregression33072 andnavigation81358 active. ONE complete fresh LOCAL standards pipeline71240 now runs Luna6HIGH on approved8febe470/packet9e09475c with0cachedstages/no errorhints. Pending full source/matrix/reference verdict; threefreshLOCALcourses must precede furtherDEVcontenttransfer. CODEX_HANDOFF andCHG-L104A/B own exact evidence. No more cleanup authority, finalDeepSeekUSD1spent0.

# Current 2026-11-12T15:53:48.902844+00:00 — source103 CI/image PASS, deployedDEV102; cleanup approval pending

Exactef4b9133/version103 CI43249458052/build-only43251114265SUCCESS, attestedimagea6fe. Local8563/539/quality/actualsaved19stage+independentcontentGO done. ImageonVMbut5.54GiB<6GiB stopsworkertransfer; deployedDEV102andprod90unchanged. ExactfourOLDSTOPPEDDEVsnapshot+imagecleanupprepared/registry4of4verified; ownerapprovalPENDING, old8+4authoritiesconsumed. LatestCODEX_HANDOFF/H18cleanup103-review-packet-complete.json ownexactidentity/lease/script/nextgates. Native103threecourses/DeepSeekUSD1spent0/prod/liveOPEN.

# Current 2026-11-12T15:28:21.323486+00:00 — LOCAL103 saved content GO; DEV102 current

LOCALV10 adds measured independent visible-card review and one scoped correction to frozenV9; actualsaved7L26Q root+independentCONTENT_GO finalf104,17native+1bank reused/1freshrepair18951IN1371OUT28.421s, exact19stageoffline0calls. No native103/threecourseGO. DEV102eda/image0b07/soleworker7a81 andprod90 remain; original503cause/costUNKNOWN, samee156 technicalrecoveryCOMPLETE. LatestCODEX_HANDOFF/CHG103B–G ownexactgates; oldcurrentparagraphsbelowhistorical. Localregressionrerun/graphrefresh next; no imagecleanupauthority.

# Current 2026-11-12T14:26:38.916652+00:00 - DEV102 technical recovery PASS; native quality NO_GO, local model correction GO

Samee156 completed7L26Q with13byte-identicalcachedstages/0oldstagePOSTs and4newLuna6HIGHcalls86626IN7243OUT; full17successful302715IN29668OUT,old503cause/costUNKNOWN. ExactDEV102eda/image0b07/soleworker7a81/APIdep-dbqrrcl/VerceldplE8 RELEASE_OK, production90/16504/frontend86/0187 unchanged. FullnativequalityNO_GO onpoint-location/RDownerpositiveinstruction andcard515hiddencontext; bothalreadyinsavedpre102answers(QA-001). Localmodelrepairfinal5537b077 independentlyCONTENT_GO7L26Q, onlyq73targetrepairafterjointregression, no nativeapplicationclaim; registeredthresholdgapstillunresolved. Ordinaryliteral-answerwholebanknegativecontrol99379ACTIVE, V16postbankhypothesisREJECTED(missednewq73). Newcards-onlyleafunconnected/16focusedtestsPASS; no V10/version103 yet. ThreefullnativeLuna/DeepSeekUSD1spent0/prod/livegatesOPEN. LatestCODEX_HANDOFF and CHG-L102C–G/103A own details; no duplicates/deletes/newbudget.

# Current 2026-11-12T13:05:15.330595+00:00 - LOCAL102 recovery candidate; DEV101 held after unknown503

DEV101 exact9482bf7a/image28a0/soleVMworker982/env113a/APIdep-dbqqi6/Verceldpl21J is deployed. Standards job e156803f-03b8-4b80-b00b-33c65899d62e holds reconciliation_required after HTTP50352.394s at author7; 13successfulstages216089IN22425OUT retained, failed usage/cause UNKNOWN. LOCAL102 preserves rejection evidence and implements one explicitly acknowledged QA-only same-job retry with exact completed-stage inventory/frontier. Full8444unit/426critical/quality/legacy33 andactual13savedrequest replaysPASS; native102/threefullcourses remain OPEN. No newmodelcalls or APIrecoverymutation yet. Production90/API16504/nativefrontend86/0187 unchanged; samefinalDeepSeekUSD1spent0. ENG066/CHG102A-B and CODEX_HANDOFF own details.

# Current 2026-11-12T11:35:31.037627+00:00 - candidate101 local, deployedDEV100 held at saved plan

DEV100 exact5c71e89b/image926bc4/soleworker7a7f remains deployed; standards job e156803f-03b8-4b80-b00b-33c65899d62e reconciliation_required before authoring. One complete Luna6HIGH plan response is preserved, no repeat request. Unpublished101 fixes formatting-only accounting and exact owned V9 replay. Full8375unit/370critical/616CI-script/quality/legacy33checksPASS; live101 recovery and three full courses remain OPEN. Production90/API16504/nativefrontend86 unchanged; schema0187, customer data/provider plans/rollback unchanged. Detailed state: docs/CODEX_HANDOFF.md and ENG-065/CHG-L101A. Same final DeepSeekUSD1spent0.

# Candidate100 acceptance boundary — 2026-11-12T10:20:45.646640+00:00

LOCAL saved editor controls standards5L17Q/PDF16L63Q/cash7L23Q with10sourceillustrations are practically accepted after independent source QA. They do not prove fresh native generation, actual image-pixel rendering or deployment. V9 is selected only in the local candidate; deployed DEV99b/c04 and production90/16504 remain current. Three fresh complete native LunaHIGH DEV courses, final complete DeepSeek DEV within approvedUSD1, exact protected release/rollback and live synthetic workflow remain OPEN. Current handoff owns immutable identities; historical GO claims below never apply to this candidate.

# Candidate99 local; deployed DEV98r and production90 unchanged

Newunit-scopedreading/addressededitors V8 locallypassed8203unit/193critical/quality1004-2174 and independentintegrationreview. SavedPDF16L63Q contentGO isLOCALonly. Threefreshfullnative99courses, DeepSeek andproduction/live acceptance remainOPEN. CurrentCODEX_HANDOFF andCHG-L99E ownexactidentities/processes; olderstatusesbelow historical. No migration/provider/plan/customerchanges.

# Candidate96 LOCAL boundary — 2026-11-11T19:33:01.840263+00:00

Production release90 remains the last verified production state; this task has not changed it. DEV95 exact3b958fc5 is deployed but fresh standards quality failed. Candidate96 is LOCAL: semantic source slices with literal hierarchy, per-unit authoring, addressed separated editors and real managed/cloud custody. Retained7L27Q correction by the model is independently practical GO; it does not establish fresh96 generation, native persistence or release readiness. Three full fresh DEV courses, final authorized DeepSeekDEV, exact CI/image/worker/provider identity, current backup/restore/rollback, protected release and synthetic live acceptance remain OPEN. H18 evidence and current handoff separate every failed/retained/fresh boundary.

# Candidate90 local gates; production remains88 — 2026-11-11

DEV89 exacta23 structural rollout passed, but native cashjob75472d90 stopped at author checkpoint JSONB finalization after one complete response28209in7430out. No course saved; original pending/claim/privatebodyddc30f41...4f6e remain. Local90 fixes tuple/list wire custody without relaxing equality and permits narrowly bound V36 finalization replay through existing endpoint. Full7952PASS/1skip/7warnings94.62s plus added V31/V36 wrapper2PASS; quality1004/2174PASS. Actual DEV SELECT-only codec oldFAIL/fixedPASS and isolated90-helper eligibility on the real owned state PASS,0writes/calls. These are NOT deployed90 or course acceptance. Canonical handoff owns the remaining CI/DEV continuation/protected production/live gates. Production88/nativefrontend86, customer data, plans and settings remain unchanged.

# Current sign-off — production88 / native frontend86 — 2026-11-10T14:04 UTC

Protected workflow42819440969 SUCCESS / exact8a2d91b730b96c3f65a23d1290066408fd881140 / no migration / schema0187. Four88containers a77bd173...0b6 healthy/restarts0. Native frontend86 exact44dc1134 separately accepted, actual ordinary auth recovery proven. DEV88 exact source and soleworker accepted. Fresh signed backup after final artifact and isolated0187restore/old85reader passed; disposable target/plaintext absent. Independent r139 validates source5hashes, restricted role/FORCE RLS/settingshistory92c63625...3ff, watchdog88, active timers, rollback85 and reserve/DEV unchanged. Retention oneshot not run; no new cleanup at closeout.

Changed source-review capability proven in actual production: retainedcash source resumes toapproved113 with10images reused; nativecourse8L31Q generated in465.2s/8calls. Publication28827dda...8776 follows independent/root semantic review,2manual scoped edits,8browserquizpreviews100% and ordinary approvals. Both newclientcourses usable; all6oldcohort hashes unchanged,0newclientenrollments/attempts. Earlier synthetic85 fulllearner/PDF/cert/CSV proof is explicitly historical, not relabeled88. Fullsize blob opening not verified by current browser; embedded10images decoded/visually inspected. Exact modelalias UNKNOWN, providerDeepSeek. Totalapproved$1 upper0.7198821; production upper0.5563668. Final structural envelope/refs/verdict in .release-evidence/source-alias-r73/backend-final-r142*. Root verifies all refs; structural GO alone does not authorize operations.

# Current release boundary — 2026-11-10 11:45 UTC

Frontend86 native44dc1134 RELEASE_OK with independent CT137/public proof; backend85
7f062b46/14e811fe image/schema0187 remains. Current85/previous82/protected299+359
recoverable; obsolete78 cleanup verified against exact off-host archive/manifest.
Production85 full ordinary synthetic2L7Q/assignment/completion/PDF/certificate/journal
PASS is recorded separately. New manual client PDF8L32Q published and previewed;
this is not autonomous generation acceptance. Candidate87 source-alias fix is LOCAL
only, with retained-reply compile/7593trackedunit/63packet-focused/quality PASS and
independent review. Exact DEV/image/source continuation and protected backend
production87 gates remain OPEN; no source approval or cashcourse result claimed.

# Historical checkpoint — 2026-11-10 09:46 UTC

- result: Protected backend workflow42785811949 SUCCESS; production API and3green workers run7f062b46d49a8e5ddf81e53d9b3b54bc8ffcfde8/image14e811fe...ca51, DB0187. Native CT137 frontend independently returns exact7f, all4flags true. Release440120463/tagv0.11.85; master/dev exact7f independently read through project account. P1/P2 is actually deployed; earlier pre-deploy records below are historical.
- changed: Installed controller4c96e615...6917 after exactCI and protected master workflow42784079508. Native artifact42780644349/13745592788 deployed via frozen packet619b1dd7...d48. Watchdog85 identity updated, thresholds/other bytes unchanged, timers active; old83image/blueAPI retained and oldworkers stopped by controller. Native immediate rollback82/ae11, additional78 retained; oldest76 only cleaned with off-host recovery proof. Existing client records untouched.
- verified: Public API health7f/0.11.85 and app healthz7f; API+workers running/restarts0. CT125 runtime lms_app no superuser/BYPASSRLS; settings/history FORCE RLS and same combinedSHA92c63625...3ff. Actual post-final-artifact owned restore0187 passed RPO596s/RTO19s/131tables/127FORCE and old83read compatibility; all disposable resources absent. Exact DEV7f independently accepted. Full local frontend1744tests/49browser scenarios and42controller tests passed before shipping.
- verified: One ordinary production synthetic upload01525d29/source575aca0f...b93, approval3fc233a7/revision18, job55a9da8c completed native course d96916cc-4788-403a-b411-a880ab8f19dd in178s:2L7Q28choices. Root and blind Terra reviewer accept all12sourceatoms,7keys/explanations/exactquotes;0manualcontentedits. Source model raised2unnecessary unspecified-form holds; methodologist retained original with explicit grounds,0source edits. Source3calls2776in6896out +native5calls18028in32417out, upper$0.0534168. Owner explicitly reallocated remaining$0.8364 of additional$1 to this production cycle and2newLombardcourses. PreviousDEV$0.1635153; combined$0.2169321, productionremaining$0.7829832. Actual model alias remains UNKNOWN in native metadata, providerDeepSeek; no claim of actual returned alias. Both quizzes/course approved and published through ordinaryUI; one existing QA learner enrolled link+PIN/noemail, both tests passed100%; final course completion/PDF/cert/journal still in progress.
- blockers: Real browser editor after15min had401 on bare-fetch course/structure reads; independent same-actor fresh login GETs200 and normal reload/refresh restored editor. Local GET-only session-fenced helper and tests added; root integrated4readsites, NOT deployed yet. Mutations are not auto-replayed. Generator returning from sourceapproval clears course-intent/audience (existing UX, re-entered identically; no new generation). No new client course created yet. No duplicate inference. Do not label full goal complete.
- next: Complete current synthetic learner/PDF/cert/journal acceptance; create only TWO NEW authorized Lombard PDF/cash courses and review all content/media within remainingcap; preserve old courses/users/history. Finish local/DEV/production GET-expiry follow-up separately, exact release proof and final watchdog/rollback readback. Evidence: .release-evidence/frontend-p1-p2-release-20261110/production-qa, native-usage-r19-executed.json, native-execute-r12.json, ops-finalize-r13-executed.json. Preserve all failed84/r10/reader receipts; do not retag85.

# 0.11.84 preproduction checkpoint — 2026-11-10

Exact DEV e9f47df36f7cdee3d622be55c3da76e9259f2149 has API/web/sole-worker readback,1721web tests/33browser scenarios, and real five-link methodologist/contextual-navigation acceptance. Three native Luna courses completed; standards' independent scope finding was model-corrected. Native DeepSeek4L16Q finished; its two independent premise findings required addressed model repair and native persistence/readback. All original failed reviews remain retained. This supports explicitly reviewed drafts; it does not prove autonomous semantic completeness.

Pinned0186 signed disposable restore131tables/127FORCE/RTO19s passed, actual0187 migration preserved settings/history, actual old83runtime-settings reader passed with restricted READ ONLY lms_app and new four override keys absent. Temporary DB/all owned plaintext absent; production remains0186/83/blue. Fresh release-backup freshness and protected backend/native frontend release/live gates remain OPEN. Binary compatibility is conditional, not authority to erase audited overrides or downgrade schema.


# v0.11.84 — native DEV accepted in part; production gate OPEN, 2026-11-10

Exact4a3ec606 DEV three native Luna HIGH courses completed20L56Q/180choices/10original cash images. PDF/cash content GO with retained advisories. Standards' independent question-scope finding is repaired through addressed model editor+ordinary API and verified in actual DEV quiz preview; the blind checker did not discover it. This is a documented limitation, not three fully autonomous no-finding results. PDF full actual learner/certificate/journal/CSV journey PASS; cash all10live original image byte identities PASS. Existing published production83 and customer data are unchanged.

Local sidebar/reader package still requires exact DEV browser acceptance; final ordinary DeepSeek test, current pinned restore/migration/old83binary compatibility and protected production/native frontend/live gates remain OPEN. The failed extra v2 verifier was not shipped. Runtime settings/history remain authoritative; old binary compatibility is conditional on no new editor override keys. No blanket rollback claim, no billable provider/resource changes.

## Historical local-only checkpoint

# v0.11.84 focused v36 candidate — LOCAL ONLY, 2026-11-10 Almaty

Local full7586PASS and independent saved-four contentGO are separate from release acceptance. Native DEV three-course, final DeepSeek, exact image/API/sole-worker/frontend rollout, current backup/restore/migration0187/rollback and production synthetic journey remain OPEN. Production83/466e0f90 is unchanged. Existing provider tiers and resources are unchanged. See current handoff and test ledger; no authorization is inferred from this status.

## Earlier production state

## Source budget83 and two-original production acceptance — 2026-11-08

API plus three workers exact466e0f902b70283cd3d3375cf216163e8d2b2ea5/v0.11.83,
immutable image62ea4c08c7f5bfa3102d076de283acdc3f54d6474c11287715beaf745477e393,
blue/zero restarts. MasterCI42454725093/protected42455211137 PASS; independent
private/public/four-container/CT1250186/restricted-role/settingsRLS/watchdog83
PASS. Native CT137 remains compatible82/ae11; frontend not redeployed in83.
Prior82/e1c image/config retained for rollback, no executed rollback claim.
Watchdog two identity keys only, byte-identical backupc26f850f, successful oneshot
and both active timers. SMTP and reserve containers unchanged. Final host free
7406366720bytes/available7458592KiB RAM. DEV API/frontend/sole VMworker466 passed
CI42453950739 RELEASE_OK/RECONCILED, workerfa9324cc/imagee1489e49/restart0;
Renderworker stays suspended/free. No migration, resource/tier/rights/voice change.

One audited source_preparation.max_tokens16384→32768 setting, revision3→4;
all other values unchanged. Same cash source continuation after saved failed102
reused all10images and parts, reached110; explicit journal/approval123 retained.
Both owner originals now passed actual production QA: PDF10L39Q/cash8L31Q, all
lesson/option/key/explanation audits, ordinary review/publication/assignment,
real learner18L70Q/100%, both certificatePDF/public verification/journal/CSV.
All10cash original pictures1440/390/fullsize, anonymous/unassigned/wrong-lesson/
unknown404-or-auth denial, completed-learner hashes PASS. Addressed content
edits used0new model calls, source originals/frozen releases preserved. QA data
retained; no customer course edits. First harness failures retained; ordinary
SPA resume preserved existing attempts, two refresh200 and completed successfully.

Explicit limits: owner questions12–15 still open, documentary confirmation
pending, legal currency/actual1C/new three-course matrix not claimed. Native
course token/cost counters unavailable, not zero;4completed stages each.
Signed restore source0185 is mechanism evidence, not a new0186 data RPO claim.
Detailed report: docs/testing/2026-11-08-production-original-documents-acceptance.md.
Evidence: .release-evidence/source-preparation-prod-originals-20261108/.

## Historical: Source preparation 0.11.82 production acceptance — 2026-11-07

Exact API, three workers and native CT137 frontend are
`ae11c4d3a962e35405580d801a01e1e74773a283` / `v0.11.82`.
Master CI42362271762, protected backend42362952404 and native build42359799533
passed. Backend image `ghcr.io/kamillalmscrm/kamilya-api@sha256:e1c35ef07712a8e082ded93903db81e5c741b4e37c259e0438fb653a8c0763f0`;
green API/three workers healthy, zero restarts. Native release controller
`REL-WEB-SOURCE-PREPARATION-AE11C4D3-20261107` returned RELEASE_OK, independently
matching public/native identities. Previous backend0.11.81/f8523cbb image and
native0.11.78/49902a0d retained; additional native0.11.76 and explicit recovery
releases remain. One verified obsolete0.11.75 was removed under the standing
capacity procedure, recoverable original archive/manifest retained off-host.

Protected release-plane upgrade42362418679 installed controller27bab7b0...9330c.
Additive CT125 migration0185→0186 independently verified: existing audited
runtime_settings catalog extended, both catalog/history FORCE RLS, lms_app neither
superuser nor BYPASSRLS. Fresh encrypted backup and signed disposable restore
20261107T100822Z passed (RPO254s/RTO19s/131tables/127FORCE-RLS); temporary database
and plaintext files independently absent. No business rows changed by migration.
Watchdog had stale0.11.74 identity; only its two expected identity keys were
reconciled to82 with byte-identical backup and unchanged other settings. Separate
readback proves successful oneshot, active watchdog/retention timers and SMTP.

Both owner originals accepted in DEV: compound PDF7lessons/20questions and cash
DOCX5lessons/17questions/10original illustrations. Administrative order/register
excluded from teaching selection, useful final instruction page retained.
Full saved-content independent audits, two addressed human QA corrections and
actual assigned learner12L37Q completion passed; source/correction/approval history
retained. Exact source files are unchanged. This is two-file feature acceptance,
not a new claim of three-course/67-family semantic coverage or legal currency.

Changed-capability production journey passed in permanent synthetic tenant83552ce6:
sourceaf9a4e2c→approval9c1b0d94→jobdeded416→course
`8be3d576-bfab-44f8-afb5-31ea2166e139`. Automatic3parts/2learning selections,
one exact native illustration and original byte hash verified. Two genuine
underspecifications in the fictional source were explicitly answered in the journal.
Native job completed2L6Q in101s, three hash-verified completed stage records,
independent full semantic GO without course correction. Ordinary signoff/publication,
personal-link assignment, authenticated unassigned404, real learner2L6Q,1440/390px
image rendering/full-size opening, completion and certificate/evidence IDs PASS.
No email/OTP requested; documentary confirmation remains NOT_CONFIRMED. Synthetic
source/course/completed history intentionally retained, no disposable infrastructure.

Production route unchanged: DeepSeek primary/Luna reserve/revision5, no GLM.
Source review reported5DeepSeek-provider stages/19110tokens; response model names
and monetary cost were not returned. Native course token counters are unavailable;
zero managed-client metadata records are not zero native stages or zero cost.
Native custody separately verifies3complete responses/3claims. DEV course usage:
PDF135301tokens including reused original author32261, cash103470; source-preparation
usage and explicitly unknown failed receipts remain separately recorded in r5.
Native illustration adapters cover DOCX/PDF; other supported formats use the common
recognized-text part planner. Runtime caps remain in audited DB settings, not new env.

Canonical evidence: `.release-evidence/source-preparation-r5/`,
`RUN-20261107-SOURCE-PREPARATION-82-TWO-FILES` and the current handoff.
Customer courses, roles, provider plans, voice and reserve configuration untouched.

## Historical: Source review 0.11.81 production acceptance — 2026-11-07

Exact API and three workers `369f82a16726297ff6fd852aaeaeebc89955806f`,
CI42333787858/protected42334400327 PASS, immutable image
`ghcr.io/kamillalmscrm/kamilya-api@sha256:f8523cbbaf193867a83297adf567097f38fdc7d5401752c673f8d574f035c92d`.
Independent readback before and after acceptance verified four healthy services,
zero restarts, public/private health, SMTP and retained 0.11.80 rollback image.
Native frontend remains compatible 0.11.78 `49902a0d`. No migration.

Nine source formats accepted in the dedicated production synthetic tenant.
Each final PDF/DOC/DOCX/PPTX/TXT/MD/CSV/XLS/XLSX result had one anchored open
deadline conflict, visible browser card and byte-identical original. Initial CSV
automation stopped before terminal readback. Its separate confirmation passed
with one schema correction, original failure receipt preserved. Additional
same-file XLS/XLSX pair passed14s/29s, one question each. All disposable sources
verified absent, permanent tenant retained. 40 focused source-review tests and
full CI passed. 19 completed model stages for nine final format checks plus4
for the separate pair. Production token counters unavailable.

This acceptance covers document intake and source review. Complete course and
learning journeys have separately identified ledger evidence. Canonical current
receipt is RUN-20261107-PROD-SOURCE-SCHEMA-081 and
`.release-evidence/source-schema-v081/format-acceptance-summary.json`.

## P31 three native DEV drafts verified; production NOT accepted — 2026-11-05

Current exact DEV12d33577 RELEASE_OK/RECONCILED, CI42059258101/image42060483400,
sole VM126worker1fdea926/0restarts, c450 predecessor warm rollback. Full design
and real mobile390/desktop→390/drawer/source-review visible readback PASS.
Three actual managed P31 Luna6/HIGH drafts independently reviewed: Standards
5L18Q486.9s94899tokens, Fire6L18Q459.9s106419, Micro11L30Q857.6s263654, total
12calls464972tokens. After1question/1lesson/3lessons+2questions respectively,
saved draft content GO for human review, original snapshots/sources preserved,
source ambiguities and provenance holds active. No automatic clean, approval or
publication claim. Actual retained P24 quarantine verified11original checkpoints
and prior usage/reservation state, CI real PG contention tests PASS.
Fresh ordinary31 local source GO/6755unitPASS; deploy worker before new API
admission. Authorized ordinary synthetic fixture/native DeepSeek inference and
full protected production/live user journey OPEN. No existing customer/roles/
plans/reserve/ASUS change. See current CODEX_HANDOFF/ledger.

## P31 native DEV evidence; production NOT accepted — 2026-11-05

DEVc450f1af exact API/frontend/sole VM126 worker RELEASE_OK/RECONCILED,
CI42043304070/image42044258750 PASS. New full owner design integrated; local mobile
resize transition correction awaits next DEV release. Native31 managed route
proved actual author/editor/optionaledit/blindanswer stages and final API persistence.
Standards5L18Q486.9s4calls94899tokens;Fire6L18Q459.9s4calls106419tokens. Each needed
one human correction; independent post-edit CONTENT GO for human review with source
holds, not automatic clean generation/approval/publication. Micro legacy received-
rejected24 remains held; truthful retained-stage quarantine LOCAL52focused/6746unit/
baseline1005/2174PASS;2real DB concurrency tests await CI. Third native course,
recovery/human-review/business acceptance, fresh normal-route31 promotion, DeepSeek
and protected production/full synthetic live remain OPEN. Ordinarydefault29 and
production66/native70/customer courses unchanged. See current CODEX_HANDOFF/ledger.

## P29 candidate72 LOCAL only — 2026-11-05 02:49UTC

Fresh29 separates source/prose, explanation correctness and representative
assessment in existing phases. Rejected CHILD-assessment/signoff experiment is
archived outside runtime. P28 completed Fire is NO_GO content despite exact
DEV deployment and successful25stage replay. New synthetic semantic5checks PASS,
110old received stages retain6hashes/0calls, baseline1006/2174PASS. Final unit/CI/
image/new DEV/three fullcourses/nativeDS/prod/full syntheticjourney remain open.
Production66/native70 and customers unchanged; no browser acceptance claimed.

## P28 exact DEV runtime accepted; full course gates ACTIVE — 2026-11-04 23:52 UTC

Exact29ece976 DEV API/worker/frontend RELEASE_OK/RECONCILED; CI41935040803,
image41935847752 PASS, immutable351b297b attested,99 image source hashes verified.
Sole VM126 worker6669ce1c, envdd65d331,1CPU/1GiB/restart0/unless-stopped. Warm
rollback8f765bd7 retained. Production66/native70 and all customer data unchanged.
One full Fire74608e00 active on unchanged reviewed source. Standards/Micro,
native DeepSeek and protected184 production/full synthetic live remain OPEN.
No browser acceptance claim: ComputerUse stopped this turn.

## P28 LOCAL gates — DEV acceptance next, 2026-11-05

Fresh unreleased28 adds a source-only curriculum before authoring and closed goal
checks inside the existing blind question-bank review, retaining independent
source/prose audit and materiality arbitration. Plan claims are not source truth
or missing question facts. No-owner coverage remains a noneditable review hold.
6577 API units/7 known warnings PASS; baseline1006/2174 PASS; all85 historical
received stages replayed with five unchanged course hashes and no model calls.
Paired semantic controls preserve missing-amount, invented-actor and conflicting
source ambiguity. They are local bounded evidence, not full-course acceptance.

Actual DEV remains P27/8f765bd7. Its Standards6L25Q content covers16families;
Fire8L28Q retains a central rescue assessment gap. Fresh P28 three-full-course
Luna, native DeepSeek and protected184 production/live gates remain OPEN.
Production66/native70/customer courses remain unchanged.

## Engine71 candidate — release gates remain open, 2026-11-05

Current backend66/0183 is unchanged. Native frontend70/96a76b8f and rollback69/
0f31ffd5 were independently verified; `/healthz` identifies the actual native
release. A single obsolete68 expanded copy was removed only after canonical
archive/manifest recovery verification; current/rollback and staged recovery
remain. CT137 free space after cleanup:1432976KiB.

DEV8f765bd7/imagece40248c is the sole VM worker, Luna6/HIGH; one completed
Standards6L25Q has exact20-stage replay and all persisted API content/quotes
verified,16families covered. It remains a source-held draft with quizzes needing
review; it is not automatic approval. Fire/Micro/native DeepSeek and production
synthetic document-to-confirmation remain gates, not inferred successes.

Preserve the root-only course-approval encryption key and existing SMTP external
network/socket/refresh timer. Current certificate/AUTH/NOOP250 and protected env
identity were checked without email or config writes. Existing signed183 restore
was independently verified (RPO43s/RTO19s,130tables/126FORCE);0184 is additive
`questions.source_quote`, with binary rollback retaining that column.

## Frontend 0.11.68 — 2026-11-02

Frontend exact076dba752432b4d161e0a419660ff277bc4c3e3d deployed by the canonical native controller, RELEASE_OK. Exact master CI41405315520/native41405369846 passed; full local web1502/lint/types. Live DEV changed-field save/revert/reload and production Sandyk custom-plan Save/toast accepted. Current monthly courses50 and financial flagtrue retained; no customer field changes by browser acceptance. API remains7c35, engine separate. Detailed receipts .release-evidence/tenant-settings68/. Frontend previous1c and rollback7c retained, old65 recoverable offhost; only native65 removed under standing exact cleanup rule. SMTP recovery separately preserved.

# Kamilya LMS: готовность первого production-тенанта

**Проверено:** 2026-10-27: backend/native66 exact7c35c798, API+3workers running/restarts0, schema0183/FORCE7. Staff search/list DEV and live read-only Lombard acceptance PASS; hashes unchanged. Watchdog success/exit0, timers active; VM126 df82%, free5.94GB. Model routing/current reserve unchanged.
**Технический P0 baseline:** закрыт
**Режим запуска:** dev/test и контролируемая демонстрация; подключение первого
коммерческого tenant с персональными данными остаётся за отдельным KZ
DB/storage gate и приёмкой клиента
**Назначение:** единственный актуальный реестр production-gates. История изменений
остаётся в Git; отдельные датированные отчёты не используются как источник
текущего состояния.


## Current66 — 2026-10-27, PASS

Exact runtime/tag7c35c798d9ff4e44183a1e499f1b1c1a7cc2fe16/0.11.66:
CI40469278685/40467889903, native40468000163, protected40469647733 SUCCESS.
DEV exact API/worker/frontend accepted on unchanged Free/Free/Hobby. Production
API+3workers/image6af62edb…f3223/restarts0, native exact66, public/private health,
CT1250183/FORCE7/non-BYPASS and unchanged model routing independently verified.
Live Lombard lower/title/upper search1/1/1, branch-empty/widen/reload PASS;
273-student roster and workspace hashes unchanged, no employee/business writes.
Local post-maintenance3296 API/PDF and1345 web tests PASS. Native65/backend65
retained for rollback; extra62/recovery/protected native359+299 retained.
Fresh signed restore/cleanup PASS. Seven verified unused local API copies removed
under standing capacity authority, all16containers unchanged; df82%, free5.94GB.
Watchdog exact66success0/both timers active, thresholds unchanged. First warning-
failed finalizer and reader failures retained. Actual rollback NOT_RUN.
Full evidence/identities/limitations: [staff report](testing/2026-10-27-staff-search.md).
Engine LOCAL129 remains separate and unreleased; no new model calls.

## Historical65 — four blocks deployed and bounded live acceptance complete

Frozen runtime/tag `00e41ca7001564574fb89d2de97f9636d7e5020f`, version0.11.65,
image `479f2235f3a4c8ded2b0e60e19c76334a9ce1843e3394ed6bdf4e0352088de06`.
CI39209823772, native build39209870918 and protected backend39210442155 SUCCESS;
REL-FOUR65-ACTIVATE-20261019 and REL-FOUR65-WEB-20261019 completed. Native archive
SHA256694689f45d98abbf51becd8dc0788d16bfefa21883166222129ae031f46339d3,
public header/body exact65. Exact DEV API/worker/frontend rollout and persistence
passed on unchanged Free/Free/Hobby.65 is a version/docs-only child of accepted64;
all4 feature flags ON, no new migration beyond foundation0183.

Ordinary production QA83552ce6-8058-4561-abe3-cfbda14e030a browser/API journeys:

- Real-model assignment clarification followed by ONLY a date retains course and
  department; read-only preview, explicit confirm, one enrollment/no notification,
  receipt and reload PASS. Plan c9942952-73bb-43a4-b680-518d452b0cf4.
- 31 runtime settings save/reload, controlled in-page Cancel/no-write and explicit
  snapshot revert/reload PASS. All original31 values restored at revision3;
  new audit retained. Unknown/type/stale/snapshot/RBAC negatives422/422/409/404/403.
- Staff schema/roster, employee transfer adds1/preserves1, unit move adds0/
  preserves2, role/access and reload PASS. Empty QA unit controlled Cancel then
  explicit soft archive PASS. No native confirmation or owner intervention needed.
- XLSX corrections persist after reload and commit to the corrected structure.
  Separate fresh import create/update counters and stable identities/immutable
  receipts PASS; qualification restore retains the current linked department.

All original21 QA users/13units/31FULL journal rows unchanged; final24/20/33
includes only legitimate new synthetic fixtures/learning/audit, retained without
purge. Source/isolated CI tenant/race/history negatives are not claimed as live
cross-tenant or managed-retained-loss production tests. Global retained markers0.

Independent final readback07:07UTC: actual API+3workers65/restarts0 and public/
private health exact; previous64/c0d5e958 API healthy/workers stopped, image
c78a29bed522a282b0f209c3237503b3f175feafda0aaa4a7356343e6cbfcca2 retained.
Both actual images contain marker-aware kernel c501082d...0ad5e. Never roll backend
to pre-kernel62 after markers; native previous62 remains UI rollback. Actual
rollback switch NOT_RUN. FORCE7/non-super/non-BYPASS/no DELETE history grants,
legacy ACL/policies/roles3882b298...61b3 and routingc016939b...a736 unchanged.
Fresh encrypted signed head183 restore130tables/126FORCE, RPO43s/RTO19s; owned
restore DB/temp absent, postartifact signature/cleanup reverified.

Finalization: exact owner-approved unused failed63 local image5e2cbc8d...ce3a2
removed only after current GHCR index/amd64/13blob recovery proof and all12
container reference checks. All12 containers/state/config and protected65/64/62
images preserved, exclusive lease released; no force/prune/registry deletion.
Actual free bytes3458838528→3912663040; `df`90→88%. Warning85 remains, critical90
cleared; no threshold waiver. Watchdog two identity keys65 reconciled using its
existing byte-identical backup, success/exit0 and both timers active. Initial
critical-disk failed closeout receipt retained, not relabeled. No extra cleanup.

Bounded GO for these four blocks, not universal all-buttons/customer/legal/
outbound/scaling acceptance. No voice/iSpring/ASUS/1C/model-route/reserve/landing/
DNS/rights/tiers/resources changes. Docs-only closeout does not retag/redeploy65.
Durable details: release65 and append-only TEST_RUN_LEDGER; local evidence
four-blocks65/{business-final,runtime-after}.json and four-blocks63/
{prod-preservation-final,cleanup-failed63,final-ops65,activation65-final-readback}.json.

## Historical64 foundation — deployed before65 activation

Exact backend c0d5e95810ab14757416447449ace4ae052c88eb/image
c78a29bed522a282b0f209c3237503b3f175feafda0aaa4a7356343e6cbfcca2; protected
39208080553 SUCCESS, exact64 CI39207160344 and DEV RELEASE_OK. Independent
06:20UTC readback: all4services/restarts0, staffOFF, public/privatehealth64,
0183/seven FORCE tables, runtime NOSUPER/NOBYPASS, unchanged legacy roles/policies
and routingc016939b..., global retained markers0, backup receipt/timer valid,
old62 API healthy/workers stopped. Ordinary QA21/13/31 unchanged. Native62 remains.
Accepted two-phase contract requires version/docs-only65 no-migration183 with
previous marker-aware64/staffOFF, then native65. Old62 is not backend rollback
after marker creation. No64 native installation or full feature acceptance claim.
Earlier62 section below is a historical accepted baseline, not current backend.

## Earlier62 — separate-test forms live acceptance complete

Exact source/tag/published release1df269394ae6d0a2c7e6924e770c974ce0994651,
v0.11.62. CI39187154582/native39187174163/protected backend39187598456 SUCCESS.
Backend REL-FORMS62-R3-20261019; native REL-FORMS62-WEB-R4-20261019 RELEASE_OK.
API+three BLUE workers use immutable image7fbbd472b5c01ac71e9135d25d9849b497beb697964fcd15d305870cadb7077c,
running/restarts0. Independent final runtime/public readback PASS at02:27UTC.
GREEN61 API healthy/workers stopped; native previous60/4bcc64c0 retained, packet
additional rollback59/b0c612bf and protected359/299 retained. Actual rollback
switch NOT_RUN. Schema0181, runtime non-super/non-BYPASS/FORCE-RLS, controller,
routingc016939b... and owner-enabled reserveON unchanged. Watchdog two identity
keys only, backup retained/thresholds unchanged/checksuccess/both timers active.
Existing signed restore181 report freshly reverified; no new restore DB/drill.
Final VM126 free4773834752bytes; native1054296KiB after installation.

Frozen local3220API/1289web PASS; exact CI includes integration/RLS/security and
dependency checks. Separate ordinary production QA roles in83552ce6... verified
20-field constructor/three required locks, save/reload and real preview PDF.
Synthetic coursece9c04ab.../quiz8c039eba...: browser failed0%, passed100%, then
minimum-template passed100%; immediate/history downloads, reload and fresh-tab
restoration PASS. Fourth attempt disabled at3/3. All three PDF hashes remain
identical after template changes and full normalized settings restoration.
Course remains unfinished: an individual-test result does not assert completion
of the whole course. Prior30full journal rows and2legacy attempts unchanged;
legitimate new course/enrollment/three attempts retained as QA history.

Live negatives403/unknown404/legacy-no-snapshot409/student-admin403 PASS. Foreign-
tenant and assignment-token negatives are CI evidence, not claimed as production
foreign-tenant execution. Public HTML/text guides and contextual help updated;
actual HTML download/visual layout PASS,24embedded screenshots/eight Qwen videos
preserved, not freshly recorded. HR fields are current-at-export, not historical
personnel snapshots; forms are internal records, not electronic signatures.

Only obsolete native56/8a612c19 and exact staging pair removed under standing
digest-bound capacity rule after verified offhost recovery. Independent inventory,
protected-release/public readbacks and capacity reconciliation PASS. Local capture
failed after successful helper exit because its stream contained a staging banner;
mutation NOT retried, original full helper stdout unavailable and not claimed.
No broad prune. Other DEV staff-v3/iSpring/AI/model/voice/ASUS work, landing, DNS,
rights, paid resources and provider plans were not included. Bounded release GO;
not universal all-buttons/legal/outbound/customer/scaling acceptance. Detailed
proof: release62, TEST_RUN_LEDGER and forms62/native-R4 receipts.

## Historical61 — deployed; bounded structure/Excel acceptance complete

Exact source/tag/published release0fe7985bccb8f2464898f4e1fb7904a734f92a3d,
v0.11.61. Final docs-only child of tested3b77aead; application tree7a020fdb6dc8fb6b4bed5604c83865499916b2ce
unchanged. CI39147399472 SUCCESS, protected release39147841351 SUCCESS,
REL-STRUCTURE61-20261018. API+three GREEN workers run immutable
c6120580b23678ed4df2ca70c7d4cbc804a3a0dabf9a537deccfa2a48739ffd5, restarts0.
Independent public/private/container readback PASS. Previous60 BLUE API healthy,
workers stopped; exact rollback image8bf69416316fa74f540fbbbac9b6d0b64dbdededa41310f3cdb29a23d9e48c7d
retained. Actual rollback switch NOT_RUN. Native60/4bcc64c0 unchanged, no CT137
deployment or host cleanup. Schema0181/controller/RLS/runtime role/routingc016/
owner-enabled reserveON preserved; voice/ASUS/rights/DNS/billing/resources unchanged.
Watchdog only two identity keys61, thresholds unchanged, backup retained;
oneshotSUCCESS and both timers active. Signed restore181 reverified postartifact,
no new restore DB. Final readback free5247016960bytes.

Source frozen local3360API PASS/0skips; final exact CI includes full integration,
RLS/security/dependency/version checks. DEV preservingb70dd4eb3... exact controller
execute/reconcile, unchanged Free/Free/Hobby. Actual ordinary DEV/browser initial/
repeat/additive/new-only/omission/duplicate/inactive/stale-approval matrix PASS;
original8 identities and9 full journal rows preserved, expected new QA60 rename
recorded separately. No legacy VPS/Proxmox/access requirement. Initial long browser
analysis recovered its ready proposal after reload; cause NOT_VERIFIED, not a
claimed network/application fix.

Production ordinary QA83552ce6... browser initial creates2staff; additive renames
001/stable ID and creates003/department/position; new-only creates004/newbranch/
department/position. All three review/approve/apply committed. Reload/business
persistence PASS. Ordinary API initial/additive repeats unchanged/0duplicates;
physical refsD/E correct; duplicate PN approval409; stale approved004 commit409
after normal offboarding; fresh inactive preview blocks approval409. Actual browser
inactive warning and disabled approve/apply PASS. All17 prior user business
identities, prior unit identities and30 FULL journal rows unchanged except exact
owned empty44c861bd... soft archive. All4new QA61 staff soft-deactivated after test;
no emails/phone/invitations/training changes/hard purge. Marked import sessions,
units and positions retained as QA fixtures, not falsely reported deleted.

Bounded release GO; not a universal all-buttons/legal OTP/signature/outbound/
human-benchmark claim. ADD_OR_UPDATE preserves omitted rows, FULL_RECONCILIATION
disabled; no automatic hierarchy transfer/reactivation. Pre-existing frontend60
technical English preview explanations remain a nonblocking presentation follow-up,
not part of backend61 and not confused with DEV polished presentation. iSpring
and experimental staff-v3 work remain separate/unpublished. Proof: release61,
append-only TEST_RUN_LEDGER and cabinet-20261018 receipts/screenshots.

## Historical60 — cabinet released; structure follow-up then open

Browser continuation: owner Cancel recovered control. Ordinary DEV actual repeat,
additive001rename/003create/newdepartment and new-only004/newbranch review/approve/
apply show committed; independent four active/stable QA60 identities/omitted rows
and other users/9full journal preservation PASS. Earlier browser interruption is
historical; no legacy VPS/Proxmox required. Release-note marker correction is
documentation-only; final exact CI/tag/artifact/protected61 gates remain required.

Latest61 follow-up, not production released: source/master3b77aead2e5bf34c14878ce43d094c7e28fa5162
and preserving DEVb70dd4eb3... CI39143445565/39143947829 SUCCESS; DEV execute/reconcile
PASS on same tiers. Fresh QA61-XLS ordinary API initial/repeat/additive/new-only,
omitted-row preservation, duplicate conflict, inactive-preview and stale-approved
commit matrix PASS. All10 prior user business identities/existing units/9 full
DEV journal rows unchanged. Full frozen API3360PASS. Actual browser Excel remains
incomplete due native-confirm harness interruption; do not infer UI from API.
Production UI new manual employee create/edit/reopen/terminate/Уволен PASS, all29
old full journal rows unchanged/total30. Fresh protected read-only production60
preflight/rollback57/schema0181/routingc016/reserveON/watchdog/timers PASS, free
5690073088bytes. No production61 tag/dispatch/switch or new frontend/migration.
Detailed evidence/scope limits are in release61 and the combined-release plan.

Exact source/tag/published release4bcc64c0c686c6de0f3ffcf98268382fed42295c,
v0.11.60. MasterCI39135552069/native39135590688/protected backend39137346796
SUCCESS. Native REL-CABINET60-WEB-20261018 RELEASE_OK; API and three BLUE workers
same image8bf69416316fa74f540fbbbac9b6d0b64dbdededa41310f3cdb29a23d9e48c7d,
running/restarts0, independent private/public exact identity. GREEN57 API healthy
rollback/workers stopped; native previous59 and additional56/protected359+299
retained. Actual rollback switch NOT_RUN. Only obsolete55 plus exact staging pair
removed after verified offhost recovery under standing cleanup authority.

DEV05 b54115e6ec07c1029f2d16f26c21d9b107f3469a RELEASE_OK/RECONCILED on unchanged
Free/Free/Hobby; fresh final PDF download/render and eight baseline full journal
projections unchanged PASS. Earlier DEV broker failure recovered on existing
infrastructure: legacy VPS access is NOT a current release prerequisite.
Local frozen API3267PASS, web1277PASS/167files, Pythonquality1006/2192PASS and
contract/version/head0181 PASS. Earlier failed runs remain in evidence.

Production ordinary synthetic QA83552ce6... browser: fresh generation e1c483d8...
15.107s total, course469f316e..., all lesson/options source reviewed, manual edit,
test/course approval, publication, PIN assignment to one existing pupil with no
email, wrong PIN rejection, failed0%/successful100% attempts, explicit course
completion and reload PASS. Actual two-page act and certificate downloaded and
visually accepted; public certificate verification PASS. All29 prior FULL journal
projections (including original26) unchanged; total30. Three operational questions
are not exhaustive assessment or a human-speedup/availability benchmark.

Changed paths passed live: source owner other/self/clear and reload, mandatory
filter reset, reader same-URL/sidebar lesson+quiz synchronization, competency
course-link persistence, exact nested-unit position selection without duplicate
department, WhatsApp unavailable/retry presentation. Fresh RU/KK deadline-only
document answer2vs5 working days, exact trigger/conflict/no precedence/two sources
and reload/original download PASS. This bounded acceptance does not relabel all
historical AI57 cases, all buttons, legal OTP/signing or real notification sends.

Schema0181/two dialogue FORCE-RLS/non-BYPASS runtime/controller unchanged;
routing rowc016939b977c62f1562c32b78566c9076158601bdd13c27545d45ee71c32a736 and
owner-enabled reserve ON preserved. Watchdog identity60 only/thresholds unchanged,
checksuccess0/two timers active; signed restore181 reverified. No migration,
voice/ASUS/rights/DNS/billing/resource change. Post-native free1076288KiB;
post-backend VM126 free5692674048bytes at recorded readback.

Owner-added structure extension is NOT closed: ordinary API manual staff
create/update/terminate and parent-with-active-child409/archive-order checks PASS
only on new QA60 fixtures. Native confirm blocked browser control, so UI execution
is not inferred from API proof. Initial Excel sessione20cfdec... values are correct
but refs wrongly use branchG/departmentD instead of actualD/E; NOT approved or
committed. Repair and initial/repeat/additive/new-structure/omission/conflict matrix
remain required. Source60 does not contain that later-discovered repair.
Detailed receipts: docs/testing/TEST_RUN_LEDGER.md and ignored
.release-evidence/cabinet-20261018; current execution plan records pending work.

## Historical frontend59 — methodologist video guide accepted,2026-10-16

Exact b0c612bfe4bfaf22346ef8763825512ce0de642e; protected frontend-only release
REL-METHODGUIDE59-WEB-20261016 RELEASE_OK, public release header/body exact.
CI38923577547/native38923653398/artifact12055103689 successful. API/workers remain57.
Prominent methodologist-only link below logo opens eight approved male Qwen videos,
69 chapter controls, RU captions/downloads and retained text guide. DEV and production
ordinary-role browser: visible/new-tab/collapsed link,69seeks/8playback-autopause,
real ended playback, visible captions and actual MP4 download hashes PASS.
Separate Test Runner: all32 assets exact,8range206/8VTT/CSP PASS in both contours.
Local web1167/type/lint/build/audit PASS. No new synthesis or API/model/DB change.
DEV is now preserving merge b35d11a2eb215c1468e1f1a090be3fda9d2432ad on existing
Free/Free/Hobby; previous14DEV commits preserved. This static-guide acceptance does
NOT accept earlier AI58 work. Native rollback56 8a612c19… verified; additional55
381692f9…/protected359+299 retained. Old53 only removed with verified offhost copy;
post-release1092360KiB free, actual rollback switch NOT_RUN. See release59 notes.

## Historical candidate58 snapshot — AI acceptance still open, production backend57

Current DEV b73d08a1942f590c0dee1a2f9aeaf12e1da24d9e exact API/worker/frontend on
unchanged Free/Free/Hobby. Earlier3069tests/45isolated checks bind b73. Actual DEV
H03 includes requested retention but erroneously marks conditional deputy
appointment conflict; retain failed browser receipt. New private question-bound
conflict proof and narrowed authority scope passed3076local tests/quality baseline
plus independent real-model H03/H04/D16 semantics. This new source delta remains
local: no HTTP/browser acceptance, production58 tag/release/deploy or finalGO.
Fresh isolated46-check gate is running; publicDEV operations paused in its interval.

One temporary ordinary DEV QA methodologist owner-approved/created without mail,
user86054d41-47e3-44da-ae73-b1db7edd60e9; existing original-actor100task history/limits
preserved. Exact temporary account/history cleanup PENDING. C58-01 original oracle
status mismatch retained; source-based adjudication accepts the explicit deputy
eligibility conflict but excludes it from untouched-oracle metrics. All remaining
fresh DEV matrix/history/download/access/browser, protected release and actual
production gates remain open. No migration/client/route/reserve/voice change.

## Current production57 — deployed, live acceptance PARTIAL, 2026-10-16

Runtime/tag57 exactf6f1bc945e627287f8d5a9cf9040bcae1f73ea4a. MasterCI38827828941,
DEVCI38828641350/protected38831182689 SUCCESS, release414413369. API+three GREEN
workers immutable imageb6d4bfecdd59c384705bc48a0a914780a289da1211938e2a6b7a7104b420674c,
running/restarts0/flags unchanged. Fresh04:59UTC read confirms private/public57,
schema0181/two dialogueFORCE-RLS/runtime non-BYPASS/controller25fa90f7…a3d2e and
entire routing row7834c8c3…5da3f unchanged/reserveOFF. Native56/exact8a612c19
unchanged/compatible/header+body/login200. Healthy BLUE56 rollback image retained,
oldworkers stopped; actual switch/rollback history service read NOT_RUN.
Existing watchdog57/thresholds byte unchanged/two timers active/last checksuccess0;
VM12681%/5953152KiB free. No migration/reindex/native build/Proxmox/billing change.

Balanced multi-source verified windows and stricter requested-fact/condition/
context policies extend the existing private document Q&A contract. Public
answer/history/schema unchanged; at most16windows/24000source characters/8citations,
up to5selected sources. Managed DeepSeek evidence_low request only: low-thinking,
8192output-token ceiling/45seconds; overall document60seconds. Same model/key/saved
route; unrelated defaults/BYOK/fallback caps unchanged. Neither the ceiling nor
the optimistic2-cent admission estimate is a hard provider-invoice guarantee.

Final R25 DEV42/42 independent semantic PASS,95exact citation checks,
Runner280checks/12original downloads/history and exact learning projections
preserved; Root4new actual-browser replies/reload/reopen/DOCX+PDF hashes PASS.
Local3049API/58focused, web1163 hash-linked unchanged, fresh actual isolated
SupabaseDEV44checks/45committed sources/cleanup/guarded public neutrality PASS.

Production12small fictional RU/KK TXT/MD/DOCX-table/text-layerPDF uploaded/indexed.
Independent reviews:41completed answers source-faithful; H57-03 no answer after
two terminal503/provider_unavailable48.151/48.193s. Original failed record and
explicit new-request failure preserved, pending cleared; no blind/automatic retry.
Bounded provider log interval: DeepSeek TimeoutError/GLM ConnectTimeout,
requestIDnotlogged. Separate local60s duration diagnostic returned47.750s but
finish_reason=length/completion8192/content0 → parse502: merely lifting wall-clock
does not establish a valid answer. This diagnostic is not deployed managed-path
proof. No larger production limit, provider change or reserve activation installed.
Frozen compact-policy diagnostic returned37.875s/6187completion/statussupported
but omitted both requested retention periods/categories; independent PARTIAL,
not a fix and not deployed. Root root-partial57.json records completed production
run with an unresolved product gate; no final GO output is created.

Root production browser4new completed Kazakh answers, exacttwo-point follow-up,
hazard actions, distinct retention and real conflict status PASS; actual DOCX/PDF
download hashes match. Fullreload/close/recentreopen/old56visit/return preserves
new4 and old6 article hashes. Runner293recorded checks/12downloads/36tasks:
old55/56histories and11coursekeys7completed rows unchanged; student403threeGET+
onequestionPOST. Status PARTIAL_KNOWN_PROVIDER_FAILURE, not final acceptance.
Bounded20recent jobs include12new ingestion jobs/no new course-generation job.
Auth may update audit fields; no all-column tenant equality claim.

Owner-approved exact54.deb proxy cleanup after all offhost hashes verified removed
447214984bytes; free0→440451072, independent440410112/0deb/Nginx+WireGuardactive.
Lock/partial/nondeb metadata/services/config/packages preserved. Same DOCX then
201/indexed; original two TXT reused, failed upload/BLOCKED receipts retained.
Offhost recovery copies retained, manifest08ed3268…6a08. No broad prune/log removal/
restart or inference of standing proxy cleanup permission. About420MiB is not a
long-term capacity guarantee; monitor proxy bytes/inodes/temp paths.

Final product gate is NOT GO until H57-03 succeeds under an accepted repair and
fresh affected DEV/production verification. No PASS final acceptance/envelope was
created. Source details, limitations and immutable failed candidates:
[release57](releases/v0.11.57.md), [ledger](testing/TEST_RUN_LEDGER.md), ignored
DOCUMENT57 evidence. This bounded consumed174–530word corpus is not unseen/OCR/
long-document/universal accuracy/availability SLA/human-speedup proof. Voice and
reserve remain untouched; real tenants/completed learning were not changed.

## Historical production56 — document-content dialogue accepted, 2026-10-15

Root accepted the bounded DOCUMENT_CONTENT_DIALOGUE_V1 journey, not exhaustive
retrieval, universal factual accuracy or the entire assistant epic. Runtime/tag
v0.11.56 exact8a612c199423bb4839e03cfae3d8ce7f201ca332. Master CI38757324407,
DEV CI38758238172, native38757356879/artifact11983638875 and protected backend
38759477177 SUCCESS. Native REL-DOCUMENT56-WEB-R3-20261015 RELEASE_OK, followed
by independent technical readback and separate actual product acceptance.

API+three blue workers run immutable image
74b95aa942bc668e75b7764e52e24ac0709fb3a5a55de774d7d76a91e77552b3,
exact8a/restarts0/all existing flags unchanged. Public/private API and native
current/marker/public header/body exact56. CT1250181 and both dialogue tables
FORCE-RLS, runtime lms_app non-super/non-BYPASS unchanged. No migration, reindex
or controller update. Entire routing-row SHA
7834c8c373ade40508574aeac2ed69d2592fa63cc41d95196f73ba8f5165da3f unchanged;
saved order/revision3 unchanged, reserveOFF. Voice/connector untouched.

Methodologists choose1–5 ready sources, start a private task without a course
brief, ask factual questions and contextual follow-ups, open verified citations
and excerpts, download the current authorized original, and reopen history after
reload. Questions cannot prepare/confirm a plan or execute an assignment. Course
preparation remains a separate mode/confirmation path. Model selects only bounded
server-owned evidence-window handles; citation text/identity are server-derived.
Up to8 verified chunks/24000 characters become at most16 windows; at most8 public
citations. Missing evidence and conflicts are explicit statuses, not permission
to invent missing facts. Every retained source is rechecked, not only cited ones.
Malformed model output returns generic502 with settled/refunded reservation and
private failed receipt; uncertain POST outcomes require explicit GET recovery.

Final application-equivalent c78 full API3013/web1163 tests and isolated actual
Supabase DEV R7 44/44 passed; frozen34 source hashes match8a. R7 elapsed647.688s,
connection peak2, owned schema cleanup/public catalog and ten guarded public-table
projections unchanged. Fake provider only in isolated SQL/service gate, not semantic
proof. Web report340 suites/160 file-results. Final8a CI independently green.
Only release-note/journal metadata changed c78→8a; tree/hash equivalence and
independent local receipt review passed. Earlier failed receipts remain preserved.

DEV Free/Free/Hobby exact8a: API dep-db8esblg1s2s73a1v7r0, worker
dep-db8et9g473hc739h0tng, Vercel dpl_DkEBKHKJviZVuHYxdazKEj1WfVB4;
REL-DEV-DOCUMENT56-R5-20261015 RELEASE_OK, existing flags unchanged. Six final
actual model questions on identical c78 app passed; fresh8a browser restoration
and111 API assertions passed without unnecessary paid reinference. DEV history
retains24 exchanges including6 historical failed pre-fix/earlier-version exchanges.
The failed raw capture with8996 replacement characters was a Windows PTY harness
encoding artifact, preserved and excluded from semantic acceptance.

Production Root actual browser: uploaded synthetic qa-source56, started task with
empty brief, six real-model replies/zero failed: dispatch facts, two-point contextual
simplification, unresolved2-versus3-day conflict, absent bonus, non-executing action
request, and separate-invoice answer after full reload. Source modal/excerpt,
browser original download/hash, Escape/focus, recent-task close/reopen all passed.
Independent Test Runner43 assertions verified6 exchanges/7 citations/7 excerpts,
immutable sources/private no-store/download headers, ordinary student403 on list,
task, excerpt and download, unchanged old55 dialogue and seven selected completed
enrollment projections, empty brief/planNULL and no new course-generation job.
Recent jobs bounded20 included1 newly observed job; its provenance was not
determined by that readback. Authentication may update login audit fields. No
claim of all-column tenant/database equality, latency SLA or human speedup.

Production QA tenant83552ce6… retains sourceae6b5de0-32ec-46e2-b435-3abd99059ccb,
task81abbe1d-14a6-4a73-9626-3064f3aaa6cc/revision13/six replies. DEV retains source
ee9206b6…/taskd980876d…/revision49. Original file SHA
9ec7fb5eff82c87c206ff8fddf615c3587dc0a56b374d29dc269630e27a3638c verified in
both environments. Old marked QA history/learning remains; no tenant recreation,
publication, assignment, email, learning reset or business-data cleanup in this flow.

Fresh signed0181 restore report3d560730…9581f before rollout:126 public tables/
122FORCE-RLS, RPO43s/RTO19s, old QA private task and3 exchanges restored; independent
signature/readback and owned disposable DB/temp counts0. Production never restored.
Backend immediate rollback55/green image5c3a61ae…57fada healthy, old3workers stopped;
native actual immediate rollback55/381692f9… independently latest-marker/boundary
verified. Retained53/18cc and protected359/299 remain. Actual rollback switch NOT_RUN.
IMPORTANT: old55 app cannot render new56 answered history despite unchanged schema;
retain it and roll forward for that feature, never delete exchanges to downgrade.

Native preflights preserved: superseded read-only download canceled, then capacity
BLOCKED; no transport/config defect was proven. Standing rule removed ONLY obsolete
native51/85933da4… and exact staging pair after original offhost hashes/tree/success
proof. Free1114876→1762856KiB, then native56 installed; final1114716KiB. Recovery
archive3cf20925…3e8 and manifeste1c9ab7e…f0e6 retained offhost. No further cleanup
authorized. Watchdog56/image74b, only2 identity keys changed with backup, thresholds
byte-unchanged, both timersactive/oneshots success0; VM12680%/6412204KiB free.
No API-image prune, Proxmox, DNS, privileges, provider billing/tier/resource changes.
Receipts/screenshots .release-evidence/DOCUMENT56-20261015 and native R3; release56
notes and append-only TEST_RUN_LEDGER. Old55 section below is historical, not current.

## Historical production55 — saved document preparation accepted, 2026-10-15

Bounded DOCUMENT_DIALOGUE_V1 accepted, not general document Q&A or the full
assistant epic. Runtime/tagv0.11.55 exact381692f9c6e8781a795c3542c19d649ffbc28f09;
masterCI38728397645 and DEV CI38729390192 all7SUCCESS, native38729003184/
artifact11968902851, protected38731305223 SUCCESS/deployment7091942947.
API+three green workers exact image5c3a61ae4b76321e6c450f3a358b3180bba070343969cf73356501610957fada,
running/restarts0. Independent public/private API55, CT137 current/marker/public55,
login200 and all3immutable frontend flags PASS. CT125 independent0181/new2tables
FORCE-RLS and non-BYPASS lms_app verified. Saved routing ENTIRE row SHA7834c8c3…5da3f
unchanged, revision3/order unchanged, reserveOFF; voice and connector untouched.

Actor-private source-bound tasks/drafts/exchanges persist server-side; recent-task
reopen and GET resume do not infer or execute. Explicit manual save and separate
preview/confirm retain the existing generation owner. Bounded100tasks/actor,
40exchanges/task/latest4completed instructions recalled. Source change is stale,
same-key replay cannot repeat inference, submitted/unknown outcomes require read
recovery. History retained until normal actor/tenant purge, no new scheduler.
Additive0181 remains compatible with application54 rollback; never drop populated
history to roll back the application. Existing aggregate budget accounting remains
best-effort, not exact provider billing.

Actual isolated Supabase DEV R3:32 SQL/service checks,334.344s, connectionpeak2,
all28frozen source hashes unchanged; owned schema cleanup/public row+catalog
neutrality true. Fake provider/dispatcher only, real isolated budget charge/refund,
concurrency/cancellation/context/RLS/immutable/purge/single-job paths. R1/R2 harness
failures retained. Initial exact master CI d1 failed a unit pending-fixture clock
collected more than2minutes before execution; deterministic RED/GREEN fixture
correction only, no runtime timeout relaxation; corrected381 CI all7SUCCESS.

Existing DEV Free/Free/Hobby exact381: API dep-db8br6psrm7s73e3u7l0, worker
dep-db8bs71srm7s73e4140g, Vercel dpl_3qrXEQsEYZDDeU5m5xsrSuyJ27do, all9flagsON.
Public0181 explicit apply and independent readback before release. Root actual
ordinary methodologist DEV and production:3real-model messages including simplification,
manual parameters, two early full reloads, close/reopen through recent tasks,
preview/oneconfirm, submitted-job reload and same completed draft after reload PASS.
Both draft editors opened:1module/2lessons, unapproved/unpublished; no assignments
or emails created. DEV independent23checks PASS; separate Test Runner actual
production32checks PASS including ordinary student403 history list/detail,
exact source snapshot/draft/3exchanges/same receipt+job, recent job inventory bound20,
new course0enrollments and11old selected enrollment projections/7completed unchanged.
This is not an all-column tenant/database equality snapshot.

Production synthetic task73dc16f3…/plan4e397294…/job435cf687…/course8ef1eb55… retained
in permanent QA83552ce6… for reproducibility; DEV ce007a8b…/c816067d…/655023bc…/
cea56c8a… retained. No tenant recreation, learning reset or test-history deletion.
Production3message UI roundtrips1681/1471/1353ms; job persisted started→final update
45.663322s, created→started0.139657s. Small synthetic sample, not SLA, semantic quality,
capacity, provider comparison or human-efficiency benchmark. DEV first message not
timed; later UI replies1792/1922ms, generation observed upper bound71.823s.

Normal protected controller upgrade38731073421 installed25fa90f7…a3d2e from6dfb51bf…,
backup retained; only0180→0181 product-version validation addition, seven other
bundle payloads unchanged, no new privileges/config/resources. Fresh signed180
restore acb9f782…e156d/124tables/120FORCE-RLS/RPO42/RTO19 before migration; fresh
181 restore b9715cae…e08a62/126tables/122FORCE-RLS/RPO43/RTO20 additionally restored
the exact synthetic private task and3completed exchanges. Both exact temporary
DBs/work dirs absent, production not restored or downgraded, saved reserveOFF.

Initial native preflight blocked on capacity, preserved. Standing rule selected only
successful native50/6d2 older than actual rollback51 after original artifact/hash/
historical-success/live tree checks. Exact release+staging pair removed recoverably;
free1115056→1763020KiB, all unknown staging/protected359/299/current53/rollback51
retained. Cleanup stopped at restored1287606354-byte budget. Fresh native R2
REL-DOCUMENT55-WEB-R2-20261015 RELEASE_OK. Final free1114920KiB; immediate native
rollback53/18cc independently boundary-verified, extra51 retained. Backend immediate
rollback54/6f healthy, old3workers stopped; actual rollback switch NOT_RUN.
Watchdog55/image5c, thresholds byte-unchanged, both timersactive/oneshots success0;
VM12678%/6868164KiB free. No API-image prune, Proxmox/DNS/tier/rights/resource changes.
Exact receipts/screenshots: .release-evidence/DOCUMENT55-20261015 and native R2;
release55 notes and append-only TEST_RUN_LEDGER. Reserve hosted-use/auth-refresh
eligibility gaps from53 remain separate; reserve was not activated or used here.

## Historical production54 — live assignment dialogue accepted, 2026-10-15

Root accepted the bounded text assignment journey, not the whole assistant epic.
Runtime/tagv0.11.54 `af5e9957a165dbdfb36f342afeb17a8f1ed3b15b`; masterCI38712412481
and DEV CI38713165732 all7SUCCESS, protected38714758072 attempt1SUCCESS/deployment
7089185948. API+three blue workers exact immutable image
`6f542e2c23c7cc6d725f86fce1ccf154200e5d8c99b71eda4747efa6cde2cea6`, running/restarts0.
Independent private/public API54 and unchanged public native53/18cc health marker,
login200 readback PASS. CT1250180 unchanged, no migration/controller upgrade.
Native53 and connector53 were not rebuilt/reinstalled. All existing flags unchanged;
DeepSeek/Qwen/GLM saved order/revision3 and ENTIRE row SHA7834c8c3…5da3f unchanged;
ChatGPT OFF. No voice, Proxmox, DNS, permissions, tier or resource change.

Defect SQL-NAME-001: production C locale lower(column) disagreed with Python
Unicode lower(query). Real model had correct fields; preview missed published
Russian course. V1.5 changes only two equality predicates to existing und-x-icu
on both operands, preserving exact tenant/status/duplicate/quoted-name guards.
Unit2RED→focused61PASS, full API unit2960PASS, helper4PASS, baseline1008/2200PASS.
Actual owned C-collated Supabase DEV service checks RU/KK case/space/quotes,
RLS/atomicity/concurrency/notification/retention PASS, cleanup/public neutrality true.
First harness normalization failure retained, not relabelled as product failure.

Existing DEV Free/Hobby resources: API dep-db89rpavcj2c738o6pgg, worker
dep-db89so8u01pc73f297vg, Vercel dpl_3agtJPZ2uiehMf1bsRHWnfUdeF62 exactaf5;
all9flags stillON. Root actual normal-role model clarification→history follow-up→
previous-plan correction→authoritative preview→oneconfirm→GET-only reload→learner
access PASS. Earlier53 DEV fresh assignment created1; postfix54 reused it and
created0/skipped1, preserved original27Oct12:30UTC deadline despite new29Oct plan.

Production ordinary QA methodologist repeated the same journey with real model,
including lowercase course query formerly failing in C locale. Model replies
1345/1246/1019ms; previews53/29ms; confirm66ms (three-call synthetic sample,
not latency SLA/capacity/provider-comparison evidence). Initial25Oct18:00 plan
corrected to27Oct17:30 Asia/Almaty, both plan and receipt restored byte-equal via
GET-only full reload, no model/confirmation replay. Before confirm enrollment0;
after exactly1, plan6bbda146…/enrollmentaadeb68c…/coursee6665da3… in permanent QA
83552ce6…. Normal student dashboard showed due27Oct, 7old completed courses and
new0% course; actual lesson opened through Start. Completion was not submitted.
Independent runtime READ ONLY non-BYPASS policy due27Oct12:30UTC; canonical statuses
adapter outbox0/attempts0. Old selected enrollment projection SHA50a96c32…0fae
unchanged; not an all-column database snapshot. Both exact temporary QA position
departments restored to empty/NULL/course_ids[] through normal API. Retain synthetic
course/department/enrollment/receipt; no tenant recreation, learning reset or emails.

Separate Test & Evidence Runner independently EXECUTED normal-role production API
readback21/21PASS: exact54, both ordinary identities, 11retained selected enrollment
projections/7completed, published course, enrollment1, no attempts, same GET receipt,
restored position and student course access. Inference/assignment/fixture writes0.
Initial local Windows decoding HARNESS_FAILURE before HTTP retained; R2 changed
only explicit UTF-8 input decoding/output artifact name, not checks or runtime.

Fresh encrypted180 backup/disposable restore signed report32df6c94…6da26,
124tables/120FORCE-RLS/RPO43s/RTO19s; separate readback proves signature/revision,
owned DB and temporary directory absent. Original transport timeout retained;
mutation not retried. Exact protected image differed from automatic CI image:
references rebound, time-order NO_GO retained, fresh restore/rollback readchecks
then final-image predeployGO. Root verified references before protected approval.
Immediate backend rollback53/image5771fe19… healthy, old3workers stopped;
actual rollback switch NOT_RUN. Native immediate rollback51 unchanged.
Watchdog two identity keys54/image6f only, thresholds byte unchanged, saved backup;
retention and ops timers active/oneshots success0. Final disk77%/7313624KiB free;
no capacity cleanup required. Detailed immutable receipts/screenshots under
`.release-evidence/ASSIGNMENT54-20261015`, append-only TEST_RUN_LEDGER and release54.
Vendor hosted-use eligibility/forced reserve auth refresh/quota remain NOT VERIFIED
as in53; the reserve remains dormant and was not used to close this journey.

## Historical production53 — dormant manual ChatGPT reserve, 2026-10-15

Accepted scope: installed private official CLI connector and superadmin control,
saved reserve OFF. Immutable runtime/tagv0.11.53 exact18cc41e3a8f9a72be85a0977e82bad11e484f6f3;
CI38699232647/all7SUCCESS, native38699262419, protected38702195538 attempt2SUCCESS,
canonical REL-RESERVE53-WEB-20261015 RELEASE_OK and separate Test Runner product
acceptance/bridge READY FOR ROOT REVIEW accepted by Root. API+3greenworkers exact
image5771fe19…9952e/running/restarts0; public/native/marker exact, schema0180
independent owner readback/routing FORCE-RLS/non-BYPASS runtime PASS. Flags3ON unchanged.

Existing publicDEV exact18cc/Hobby/Free/Free, schema0180 apply/readback PASS.
Isolated actualSupabase14checks genuine upgrade/downgrade/re-upgrade/negative
constraints/FORCE-RLS/runtime-role/owned cleanup/public neutrality PASS. Public
Render intentionally not configured to private relay; UI says OFF/not-configured.
Actual private DB-free DEV proof through Kamilya fallback and final production
image returned synthetic real-model JSON5666ms, zero DB connections/routewrites;
controlled404 primary, wrong bearer403. Not a public Render connectivity proof,
actual DeepSeek outage, sustained capacity or full live activation test.

Production API20/20 independently executed: anon401/methodologist403/exact QA role
and tenant/superadmin ready/configured/OFF/secret-free response/unchanged route.
Root browser normal superadmin new-tab login, OFF→ready, reload/reopen OFF retained,
transient readiness reset→ready again, enable available but never clicked. Original
course tab not navigated/edited/logged out. Full routing row SHA7834c8c3…5da3f,
DeepSeek/Qwen/GLM order and revision3 unchanged. API+3workers each reach private
connector. No business writes, generation calls by the production API packet, or
saved-route writes. Screenshot and exact receipts in release53/TestRunnerledger.

Fresh pre-migration179 backup/signature/disposable restore PASS124tables/120FORCE-RLS,
RPO179s/RTO19s; restored routingOFF; owned DB/plaintext-work absent. Controller
upgrade38700815356 installed6dfb51bf… with cfe727c8… backup; other6payloads/rights
unchanged. Root recreated an empty O_EXCL release lock with an advisory flock
probe: attempt1 stopped before mutation. Exact ownership/inode/noholder/oldruntime
checks preceded single-file cleanup; failed-job-only attempt2 sameimage5771 PASS.
RELEASE-007 recurrence retained, empty/nonempty-existing-lock regression2PASS.

Immediate backend/native rollback previous51/85933, old APIimage7505949a… healthy,
old3workers stopped. Native50/6d2/protected359/299 additional recovery retained.
Actual rollback switch NOT_RUN; application rollback distinct from0180 schema
downgrade (requires savedOFF). Standing bounded cleanup removed only qualified
obsolete native49/3fe/exactstagingpair after offhost SHA/structure proof; no API
images/volumes/DB/backups pruned. Final VM126disk76%/7754832KiB free, CT1371115100KiB.
Watchdog exact53/image5771; thresholds byte unchanged, both timers active and last
oneshots success0. No new paid capacity/plan/API billing/public ingress/DNS/Proxmox.

Connector CLI0.146.1/gpt-5.6-luna pinnedimageed5b65da…4981a9, private edge only;
nonroot/readonly/capdrop/limits/noLMS/DB/Docker mounts/allowlisted TLS egress verified.
Dedicated protected writable persistent managed auth; readiness after restart PASS.
NOT VERIFIED: forced token refresh, remaining subscription quota, vendor commercial
hosted-use eligibility. These remain activation/operational limitations, not reasons
to relabel the authorized dormant installation as absent. No activation performed.
Voice remains deferred. Durable lesson history51 remains included; assignment52
source is packaged, prior failed real-model DEV receipts are not relabelled.

## Historical production51 — private durable lesson dialogue, 2026-10-14

Immutable runtime/tag `v0.11.51` source
`85933da4b2bb48a43da4a380dfd36a73c5b195b7`; masterCI38574563481/all7SUCCESS,
native38574699131/canonical REL-ASSISTANT51-WEB-20261014 RELEASE_OK, protected
backend38575499511 SUCCESS. Public native marker/API and all4 blue services exact51,
image7505949a…71e9/running/restarts0/flags3ON. Schema0179/FORCE-RLS/policies4/guard1,
non-super/non-BYPASS lms_app and denied external roles independently verified.
Separately owner-approved protected controller upgrade38572755549 installed cfe727c8…
with verified e0eaaac4… backup; six other payloads/runner rights/config unchanged.

Final DEV859 on existing Hobby/Free/Free/all9flags: two real replies first tested
on unchanged feature source92a, then exact859 reload/readback; selected-lesson
history and simpler follow-up/RU-KK isolation/unchanged draft PASS. Root production
ordinary synthetic methodologist:2 real replies,2 full reloads, close/reopen and
KK0→RU2 private history PASS. Exact submitted/archive UUIDs and reply bytes equal;
6 history GETs/0 new chat POST on reads, no lesson/correction/publish/assign writes.
Saved488-character QA lesson SHA unchanged, draft/unpublished/zero enrollments.
Fresh DB lms_app checks: owner2/sibling0/foreign0. Correct desktop1270×714/mobile
390×844 JPEGs inspected; initial undersampled mobile attempt explicitly rejected.
Filtered network counts are Root-attested, not a replayable auth-bearing trace.

Fresh encrypted schema179 backup/signature and actual private restore PASS:
124 public/120 FORCE-RLS tables, both new QA dialogue pairs restored, RPO45s/RTO20s;
disposable target/files independently absent. Pre-migration178 proof remains separate.
Native immediate rollback50/6d2, additional49/3fe and protected359/299 present;
backend immediate rollback49/c3c healthy, old3workers stopped; additional image47
retained. Actual rollback switch NOT_RUN; populated179 downgrade is forbidden.
Watchdog expected SHA/image51, both timers active/oneshots success0; thresholds
byte unchanged. Initial VM126 disk85% was WARNING1/CRITICAL0; original failed
Rootextra<85 assertion retained, not relabelled. Later exact owner-approved
CAP-ASSISTANT51-20261014 removed ONLY8 local unused API images after matching
GHCR8parent/index/amd64/71config-layer recovery checks and fresh all-container
references under owned exclusive lease. Current51/rollback49/additional47 and
ALL containers/release-state bytes preserved. Disk85→72%, free4931236→8841632KiB,
actual reclaim3910396KiB; independent8absence/protected3presence/11remaining images
and unchanged QA/schema/service readback PASS. Fresh watchdog0CRITICAL/0WARNING,
both timers active/oneshots success0; original stricter verifier nowPASS72<85.
Capacity warning CLOSED. Native free1115456KiB; recoverable obsolete48/exact staging
cleanup remains separate. Registry/DB/volumes/files/backups/rights/resources intact.

Full web1102/156files, owned isolatedDEV27/cleanup/neutrality, controller94,
types/lint/build67 and exact CI/API/RLS/journey gates PASS. Broader paging/expiry/
lost-POST/action-payload cases are source/isolated tests, not this real browser run.
Two teaching examples retain all factual constraints, but exact short-sentence
format and universal quality are not guaranteed: second reply has3 teaching
sentences plus a service sentence. History is actor-private and owner-cascading,
not execution authority or full command orchestration. Voice remains deferred.
No Proxmox/onhost build/tiers/resources/rights/keys/model/DNS/landing changes.
Current evidence owners: release51 notes/TEST_RUN_LEDGER and ignored ASSISTANT51
receipts. Documentation-only successor does not change immutable runtime/tag859.

## Historical production50 — frontend50, unchanged backend49, 2026-10-14

Immutable source/tag `v0.11.50`:
`6d2a043520044db01dd74f36d89a72ead9fe8d62`. Master CI38554065318/all7SUCCESS;
native38551594406/artifact11887097004, all3 existing build flags unchanged.
Canonical REL-ASSISTANT50-WEB-20261014 RELEASE_OK; Root current/marker/public
identity and actual authenticated synthetic lifecycle passed. API/three workers
remain49/source3fe/imagec3c, running/restarts0/health ok; schema0178/backup/timers
unchanged. Frontend-only delta requires no backend deployment/watchdog change.

Final local1088/155 files, types/changed lint/build67 PASS. Exact DEV6d2 on existing
Hobby/Free/Free passed actual dialogue→plain simpler reply→explicit unverified
handoff with0 writes→source preview/download923B→consent/sealed apply→full reload.
Human source review refined compressed deadline wording; no universal first-pass
quality claim. Actual default1270/mobile380/wide1590 layout checked, mobile/wide
mouse PATCH200 passed; initial wrong-tab emulation attempts were NOT_ACCEPTED.

Production ordinary QA methodologist:2 chat/1 preview/1 apply HTTP200, source file
923B/original SHA equal; exact last reply handed off with0 writes. Four bullets
retained all facts/constraints; source preview removed chat service commentary.
Applied text/receipt persisted after full reload. Later ordinary mouse Save and
second full reload preserved manual text despite historical receipt. Original
488-character lesson bytes restored, course remains unpublished/zero enrollments.
Auth-refresh POST is not business execution. Receipt/audit/usage/review timestamps
remain under normal retention; no all-column/all-table/zero-row cleanup claim.
Root observed actual UI/model; independent Runner reviewed exact receipt/source
hashes and semantic coherence, not a second browser execution.

Only obsolete successful native47/exact staging pair removed under frozen50
capacity rule; offhost recovery retained. Immediate native rollback is former
current49/3fe; preflight48/3609 remains additional recovery, protected359/299 intact.
Backend rollback47 is separate and unchanged. Actual rollback switch NOT_RUN.
Native free1115588KiB after final readback, VM disk83%; no further cleanup needed
for this completed release. No Proxmox/onhost build, billing/resources/flags/roles,
provider/model, DB, landing or DNS changes. Runtime/tag6d2 is distinct from later
documentation-only master child. Durable dialogue/full command integration and
voice are not delivered by this slice; voice remains deferred.

Evidence: release50 notes and TEST_RUN_LEDGER; sanitized raw receipts in
`.release-evidence/ASSISTANT50-20261014` and canonical native release-ID directory.

## Historical production49 — source download and bounded dialogue accepted, 2026-10-14

Runtime/tag49 exact `3fe3c39acbd256d7e4fa65b91a0c22ce429c295f`.
Master CI38524173989/all7SUCCESS, native38523095859/artifact11874571615;
protected backend38527015529/deployment7059236386 SUCCESS, signed source/OCI
provenance verified. Actual imagec3c35fb…bef6b (full digest in release49 notes),
all4 green services running/restarts0/all3flags unchanged. Native canonical
REL-ASSISTANT49-WEB-20261014 RELEASE_OK; Root exact current/marker/public identities
and independent final runtime readback PASS. Schema0178/backup/signed prior restore
unchanged. Healthy backend47 and native48 immediate rollback retained; actual
rollback switch NOT_RUN. No tiers/resources/flags/permissions/DNS/landing changes.

Existing DEV3fe49 on Hobby/Free/Free/all9flags passed actual download and real
model follow-up before production. Root ordinary synthetic production methodologist
then passed actual prepare/manual browser download923bytes/hash equal original,
previous-proposal history and simpler follow-up, precise correction, refusal→normal
question and real RU/KK/EN/reset behavior. Saved488-character lesson unchanged
after reload; no apply/approval/publish/assign/learning or source edits. One prod
and two DEV previews plus ordinary usage accounting intentionally retained;
no fresh all-table/all-column preservation scan or zero-row cleanup claim.

Current library download may differ from the historical cited version. Fragment
hash is not file-version proof. History holds4 session-local completed exchanges,
not durable memory, grounding or an execution receipt. Simplification omitted a
distinct no-auto/publication clause, restored by explicit follow-up; that reply
had no new apply marker. KK exceeded requested sentence count. Review is required;
no universal quality/count/format or human-efficiency guarantee.

Postdeploy watchdog-order failure retained and repaired transactionally: resume
retention before watchdog oneshot, then both timers/checks verified active/success.
Expected release/image only changed, exact backup retained; no threshold bypass.
Only obsolete successful46/exact staging removed under standing capacity rule,
verified original offhost recovery retained. Final VM disk83%/<85%; native free
1119992KiB. Protected359/299 and additional47 retained. No broad prune/Proxmox/
on-host build. Canonical evidence: release49 notes, Test Runner ledger and ignored
ASSISTANT49/REL-ASSISTANT49-WEB receipts. Documentation child does not retag/redeploy.

## Historical production48 frontend — methodologist guide acceptance PASS, 2026-10-13

Native frontend/tag `v0.11.48` source
`3609c8b31a506b1eb244ad62f335b2faf1544424`, GitHub Release411644314.
Master CI38395990168/all7SUCCESS; DEV CI38394885013/all7SUCCESS; native
build38394888733/artifact11811426044 SUCCESS. Canonical bridge
REL-GUIDE48-WEB-20261013 RELEASE_OK. Root independently verifies current/marker,
healthz/header, nginx2/service, public guide body SHA256
`0bdc2abe1064125e18d7e35f3ac2edb8ca277911e0faf529e8b6b163d1023f47`.
Static guide URL has no release header; identity is exact body plus verified
current/healthz, not an invented per-static-file header requirement.

Production API/threeworkers intentionally remain accepted47/source75d61a38,
image9f98e355…d8c8f. Fresh public API47 health verified; this release does not
claim a new private-worker/DB scan. No backend deployment, watchdog update,
migration/schema0178, flag, tenant, landing, DNS, permission, tier or billing change.
Immediate native rollback is now47/75d61a38, independently boundary-ready;
46/f1f65 and protected359/299 retained. Actual rollback NOT_RUN.

Standing-rule cleanup removed only oldest eligible successful42/d415 release
and matching staging pair, after original offhost artifact/digests/success receipt,
fresh shortfall1287437408bytes and guarded cleanup-plan. Free1128756→1772392KiB;
post48 free1124644KiB above512MiB reserve. Offhost42 recovery retained. No broad
prune, additional deletion, Proxmox or on-host build.

DEV exact3609 on existing Vercel Hobby/Render Free/Free: frontend
dpl_DTB3TaxwfubucUqUyGKfxiPdCDZ4, API dep-db71v93l550s73agn45g, worker
dep-db720arl550s73agptp0; all9 flags unchanged. Root provider and ordinary
methodologist guide/menu acceptance PASS, RU/KK/EN labels/mobile390×844.
First428 DEV API provider transition update_failed/public-health mismatch was
retained; one canonical resume reconciled it. Underlying provider cause remains
NOT_VERIFIED; layout3609 execution then passed. Wrong evidence-root/UTF8/selector
attempts retained as harness failures, not provider failures or successful checks.

Public `/guides/methodologist.html`: 24 actual production47 screenshots captured
2026-10-13, 77 numbered hotspots, eight methodologist workflows, no admin procedure.
48 adds guide/menu only; working form contracts unchanged. Root live production
ordinary QA methodologist/admin/student: pinned/collapsed/mobile link, real new
guide tab, all24 decoded images, highlight/progress/zoom/Escape/focus and actual
HTML download PASS; admin/student link absent, seven learner certificates visible.
No generation, save, publication, assignment, mail/PIN or learning-result write.
No fresh full-row DB preservation comparison is claimed.

Actual downloaded and isolated single-file copies verify24 images/8flows/no
companion files/no network requests. Live web-guide interactions with HTTP/HTTPS
blocked PASS. Actual file:// browser visual navigation NOT_VERIFIED: supported
browser policy rejects protocol; no workaround. This limit is not relabelled PASS.
Local151files/974tests plus final focused15/type/lint0warnings/build67pages PASS;
independent Test Runner hash/source review accepted. CodeGraph initial Sidebar
query source-confirmed; final sync excluded-path audit4 rejected, no later graph
queries. Bounded exact-source fallback; no efficiency gain invented.

Canonical evidence: release48 notes and Test Runner ledger; immutable technical/
browser/artifact receipts `.release-evidence/GUIDE48-20261013/` and
`.release-evidence/REL-GUIDE48-WEB-20261013/`. Documentation-only closeout corrects
release-note markers without retag/redeploy or advancing DEV. Acceptance is guide/
menu only, not a new generation/lifecycle or universal whole-product acceptance.

## Historical production47 — contextual-help acceptance PASS, 2026-10-13

Version0.11.47/runtime/tag source `75d61a3857838f420d8ef8f4a7e3eb1bb270fac1`.
Master CI38374146427 and DEV CI38371509134 all7SUCCESS; native build38371583217
SUCCESS. Protected backend38375015813/deployment7034657242 SUCCESS, official
signed provenance binds that exact protected source/run/OCI subject. Current image:
`ghcr.io/kamillalmscrm/kamilya-api@sha256:9f98e355b14e463a3685f25d39eda9ab7614ad48de1bc4113523155b085d8c8f`.
Blue API/worker-ai/worker-documents/worker-ops running/restarts0, all3flags ON.
Fresh public/private47 health, watchdog's two expected identities, successful
oneshot/active timers, no release lock, disk82%/free5801856KiB verified after live
acceptance. Green46 API healthy, old3workers stopped; rollback ready, NOT_SWITCHED.
DB0178, backup timer/last success and existing signed178 restore remain verified.

Native bridge REL-HELP47-WEB-20261013 RELEASE_OK; Root independently reads
current/symlink/marker/public75d, nginx2/service running, exact API parity.
Actual immediate native rollback46/f1f65 passes the rollback boundary; extra
42/d415 and protected359/299 remain. Postrelease1128928KiB exceeds512MiB reserve.
Standing oldest-eligible cleanup removed only installed obsolete38/370f56fb,
then39/e355fdc and its exact staging pair; verified offhost original recovery
archives/manifests and successful receipts remain. No other release deletion,
on-host build, broad prune or Proxmox. Packet42 is an additional fallback, not
the actual immediate rollback46.

DEV Render API/worker and Vercel exact75d on existing Free/Free/Hobby, flags
unchanged. API dep-db6v1jaj9qps73alassg, worker dep-db6v2ic9v7es739u1so0,
frontend dpl_AvBH2PA47Eo8gbv2rWK4siw4QRYS independently reconciled. Real isolated
Supabase DEV proof10 labelled checks/two tenants PASS, random schema removed,
public neutral/non-bypass forced RLS. Synthetic principal seam is not deployed
JWT evidence; ordinary DEV admin lacked saved login and was not created/reset.

Root ordinary browser acceptance: DEV37 unique role-page help views (28methodist,
9student), production50 (13admin,28methodist,9student). Correct URL/topic/three
instruction sections checked. Ordinary production admin metadata/history loads
without requester controls; methodist requester remains available. Browser-only
approval-history failure shows unknown rather than false empty, prevents requester
creation; unblocked explicit refresh recovers both roles. RU matrix plus live KK/EN
quiz-preview/editor wording, Escape/trigger-focus return and settled390×844 help
dialog without horizontal overflow PASS. Survey immediate submission and actual
certificate status wording match source/control semantics. No new generation,
answers, course finalization, request/policy writes, mail or fixture creation.
Template/reviewer instantiated workflows and global superadmin not run live;
their route/locale coverage is static/unit, not substituted for a real user flow.

All215 rows in nine QA tables are identical across every column before/after;
added/removed/changed0. Existing active certificate KML-2026-10963E179AAE and
seven learner certificates retained. Local2817 API units, final964 web tests
(150files/320 nested suites), TypeScript/lint0warnings/build67pages PASS. Exact CI
adds actual PostgreSQL contracts. Test Runner independently reviews source and
Root runtime artifacts; Release Runner executes DEV/native packets. Browser
executor and independent reviewer remain distinct. Initial hard-refresh429,
pre-navigation and unsettled mobile captures retained as harness failures, not
hidden product repairs. No limiter/token bypass or additional paid AI generation.

Durable evidence: release47 notes, ERRORS APPROVAL-002/HELP-001, Test Runner ledger;
raw immutable receipts `.release-evidence/REL-HELP47-20261013/` and native bridge
folder. Documentation-only closeout does not retag/redeploy runtime75d. No migration,
new provider tier/resource/billing/flag/permission/DNS/landing/voice/antivirus change.
Previous quality/certificate lifecycle evidence below remains historical46,
not a new47 generation or universal product acceptance.

## Historical production46 — deployed; bounded multiformat lifecycle PASS, 2026-10-12

Version0.11.46/runtime/tag source `f1f65c3de98ac2a6886a60498a3107c1c22218dc`,
GitHub Release410861519. Master CI38285485208 all7SUCCESS. Protected backend
workflow38286173518/deployment7019877523 SUCCESS; official signed provenance
matches exact protected run/source/OCI subject. Deployed image:
`ghcr.io/kamillalmscrm/kamilya-api@sha256:a668b3a78a750d2ec8dbd00c4dd270ceceb08510b2235cac410e5e84a4fa9406`.
Green API/worker-ai/worker-documents/worker-ops running/restarts0, all3flags ON.
Public/private exact health, lock absence, watchdog expected2keys, both successful
oneshots/active timers, disk81%/free6196696KiB freshly read. Blue45 API healthy,
old3workers stopped; rollback readiness PASS, actual switch NOT_RUN. CT125
revision0178, active backup/last success and existing signed178 restore verified;
no migration/new restore drill. Existing converter/model/resources unchanged.

Native frontend build38284281979/bridge REL-MULTIFORMAT46-WEB-20261012
RELEASE_OK. Root independently verifies current/symlink/marker/public exactf1f65,
running/nginx2, all3 immutable flags. Previous successful42/d415fd39 is retained
and passes rollback-boundary check;39/e355fdc,38/370f56fb and protected359/299
also retained. Conservative pre-staging budget1281353717bytes passed, no deletion;
postrelease622968KiB free, above512MiB reserve. No on-host build or Proxmox.

Four positive selected cases have full ordinary generation/review/publish/assign/
learner/PDF/public-verification cycles: TXT126words1lesson/3questions, medium
MD247words2/4, complexMD513words6/11 on45, repaired same-source PDF2/4 on46.
The rejected first PDF retains its original omission and remains unapproved/
unassigned; negative sources remain held. Source gold is a declared inventory,
not universal quality or complete assessment. Canonical measurements/limits:
[`course-quality benchmark`](testing/2026-10-12-course-quality-benchmark.md).

Current PDF course265a6e45-d3fb-47eb-8d99-7213ca15b29f/job404ccb4c…:
42.428793s created→updated,19/19 enumerated meanings,3/3 complete mappings,
Root2previews/4realforms plus independent source review PASS. Explicit approval/
publication, single existing QAstudent assignment without mail,2x100%tests,
Backanswer/reload2of2/explicit course completion PASS. Actual downloaded active
certificate KML-2026-10963E179AAE:46182bytes/onepage, full visual and public
verification after logout PASS. Student dashboard7courses/7completed/7certs.
Formal OTP/signed confirmation was NOT_SENT/NOT_ASSERTED and remains pending.

All149 original and all204 pre46 nine-table full-row hashes unchanged;215 rows
current =11 additive owned lifecycle rows. All completed fixtures retained,
no production business deletion/reset/customer writes. Current DEV API/worker/
frontend exactf1f65 on existing Free/Free/Hobby with all9flags; same retained
certificate download/publicverify closes the first DEV CSP failure. AI/document/
generation/renderer Git objects unchanged from actual faithful b06 generation;
no extra paid generation for this transport-only revision. Local2796 API unit/
947 fullweb/25 focusedweb/16controller+6subtests PASS; debt1008/2201 unchanged,
not fully clean typing. Test Runner independently reconciles Root artifacts;
Release Runner executes exact DEV/native packets. Initial failures and corrected
clock/packet/harness evidence retained. No billing/tier/resource/flag/permission/
DNS/landing/voice/antivirus changes. Numbered-list and saved-assessment-specific
live branches are not claimed by this PDF matrix; their9/26 regressions pass.

## Historical production45 — full synthetic course lifecycle PASS, 2026-10-12

Release0.11.45/tagv0.11.45/runtime source
`8ad06921d7b21671cd9a23669f3de67864e50290`; GitHub Release410567320.
Exact CI38246998899 all7SUCCESS. Local focused22/full database-free2769 PASS;
ruff1008/mypy2201 baseline unchanged. Actual service/SQL isolation on Supabase
DEV passes ordinary3/3, two exact-assignment1/1 counts, foreign-tenant0/0 and
empty-context0/0; gate-owned schema removed, shared public revision/table
inventory unchanged. Initial invalid duplicate-certificate fixture rejection
and cleanup preserved; corrected legal fixture R2 passes.

Protected workflow38247661972 SUCCESS/deployment7013778300, controller
REL-DASHBOARD45-20261012-6fae293714614e8fbcf99394414a4409 DEPLOYED
2026-10-12T12:19:44.472210Z. Exact attestation subject/source and remote tag
verified before approval. Actual protected image:
`ghcr.io/kamillalmscrm/kamilya-api@sha256:15b16e5bcf2d69b22338f2bea171ece6b0e88964503e95bc15637d0672a78926`.
Root independent public/private runtime readback preceded watchdog updates.
Blue API and all3workers running/restarts0, existing3flags ON; rollback green44
API healthy, old3workers stopped. No actual rollback switch. Watchdog only2
expected-identity keys updated with backup; both maintenance oneshots succeed
and timers active. Disk79%/free6647228KiB, release lock absent. CT125 revision
0178, backup timer/last success and existing signed restore report verified.
Native frontend42/d415fd39 unchanged; no CT137 build, cleanup or Proxmox.

Root executed the following normal human browser stages exclusively in permanent
synthetic QA83552ce6-8058-4561-abe3-cfbda14e030a, without impersonation or grading
API writes. Generation/publication/learning occurred on44; persisted lifecycle
and repaired counter were rechecked through ordinary browser/API on45.

| Stage | Result / evidence |
| --- | --- |
| Source upload and real generation | One866-word synthetic source,8sections/2tables; one job produces10lessons/10quizzes/19questions |
| Source and question review | All10lesson previews/19key forms inspected; independent23/23meaning and27/27labelled-relationship review,19keys/41wrong options grounded |
| Approval and publication | Explicit approval of all10quizzes and course, then publication; immutable content release version1 |
| Assignment | One ordinary QA student, browser-created individual assignment; no email or existing PIN reset |
| Learner behavior | Unanswered submit disabled; intentional0% failure then100% retry; back retains answer; reload retains progress; all10tests pass |
| Completion and certificate | Explicit completion100%,11attempts (10pass/1intentional fail); one active certificate |
| Download and verification | Actual browser PDF download, one-page parse/full visual review and public certificate verification PASS |
| Methodologist journal | Published release and completed learner row100%; all11attempts visible in answer review |
| Defect and production repair | Dashboard certificate count1vs3 reproduced; minimal resume-loop-binding fix preserves exact-assignment authorization;45API/browser/reload now3vs3 |
| Preservation | All previous rows in9QA business tables unchanged; all post-cycle rows identical after45deployment |

Course `1e584948-8530-484a-8f15-817cd07181bd`:
`QA FULL44 2026-10-12 — Управление сложными изменениями`;
enrollment `84a54bc7-87f2-49c1-9a96-933db059ae6f`;
certificate `30981e63-4e75-4027-8dc9-970b106e56a1` / `KML-2026-8F515788F28A`;
content release `2de7c576-c520-4a58-b588-787402505bd7` version1.
Actual one-page PDF SHA256
`a3c77f81e0ff10cf3bc6e58c838d7b1e1b0328f9f1c666c2ebbb5ab8234fcaac`.
Completed evidence is intentionally retained in permanent QA; no production
business deletion or modification of historical learning/customer data.

UI generation elapsed175.659s; backend job created-to-completed-update elapsed
141.876984s. These are different clocks, not provider-only duration, human
review time or a measured human speedup. This one source proves bounded factual
and workflow correctness, not full41assessment-axis coverage, universal
accuracy or same-version generation stability. Separate OTP/signed training
confirmation was not sent or asserted; it is distinct from course completion
and certificate issuance. No new generation was purchased for the45readback.

Sanitized14-stage receipts under `.release-evidence/FULL-CYCLE44-20261012/` and
release provenance/runtime receipts under `.release-evidence/REL-DASHBOARD45-20261012/`;
durable independent review in [`testing/TEST_RUN_LEDGER.md`](testing/TEST_RUN_LEDGER.md).
No migration, model/budget/flags, provider tier/resources/billing, voice,
AV activation, landing, DNS or pricing change. This closes the requested
synthetic course lifecycle and its reproduced defect, not all product features,
commercial personal-data onboarding or generic tenant-purge defects.

## Previous production44 — historical bounded generation acceptance and cleanup PASS, 2026-10-12

Release0.11.44/tagv0.11.44/runtime source
`2f333c414854c7f54be3c4d8c34d78472c652581`; GitHub Release410480273.
Exact CI38235382186 all7SUCCESS:4337PASS/2SKIP, coverage75.81%,
AI-COURSE-01 28PASS, RLS42PASS. Accepted DEV runtime97f4efd retains2766
database-free local passes/27 overlapping journey selectors; these are linked
results, not newly rerun or added to CI counts. Root fresh release-version and
canonical release-contract checks PASS; baseline ruff1008/mypy2201 unchanged.

Protected workflow38236208832 SUCCESS/deployment7011811718; controller
REL-COURSE44-20261012-196f0b24a8a7402990828c103ee4b10b DEPLOYED at
2026-10-12T10:28:54.483960Z. Root independently verified exact artifact,
attestation subject/source, Git tag and remote SHA before protected approval.
Actual immutable deployment image:
`ghcr.io/kamillalmscrm/kamilya-api@sha256:5acc4539cea194cba886cc2e8c7a30816b297e0da23685d5aaeb13d6fd9081d8`.
Do not substitute the separate automatic build's digest. API and all3workers
green/running/restarts0, private/public health44, existing3flags ON; CT1250178
unchanged. Only watchdog EXPECTED_RELEASE/EXPECTED_API_IMAGE changed, with
mode/owner/other keys preserved; both oneshots succeed and timers are active.
Final independent readback: no release lock, disk78%/free7086128KiB, backup timer
active/last success and existing signed0178 restore-report hash matched. No new
restore or actual rollback switch: blue43/c453658/image2ad1133 API healthy,
old3workers stopped. Native frontend42/d415fd39 is retained without CT137 build,
cleanup or Proxmox; actual ordinary-methodologist compatibility PASS below.

One real production generation on the consumed866-word synthetic regression
source: upload/index3.187s, queued generation135.734s, harness total139.937s
(includes polling/network, not human review or publication time).10 lessons,
10 quizzes,18 questions; independent source-first review and Root adjudication
retain23/23 source meanings and27/27 labelled table relationships. All18 keys
and35 wrong options reviewed; no quota padding.18 differs from DEV20 and does
not demonstrate full assessment-axis coverage or same-version stability.
Ordinary methodologist browser: actual source download SHA256 matches uploaded
bytes, all10 rendered lesson previews and18 question/key forms inspected,
all visible fields match API, reload retains10 quizzes, console errors0, logout
returns login. Upload/queue used normal API, not an exclusively UI-only journey.
Same sealed confirmation returns the original job. Draft remained unpublished,
all tests need review; no saved edit, approval, assignment, invitation or attempt.

Disposable87241b8a-6c33-4758-a492-6a677efe71e1: normal draft204/fresh404,
document202/completed cleanup-worker/fresh404, then tenant204/fresh404.
Independent READ ONLY sweep: all116 tenant-scoped tables0rows, tenant absent;
independent local-storage prefix0files. Permanent production QA9 all-column
fingerprints and business counts unchanged. No privileged residual deletion.
Source/generation/UI/cleanup/readback receipts retained sanitized under
`.release-evidence/REL-COURSE44-20261012/`; durable measurements and limitations in
[`testing/2026-10-12-course-quality-benchmark.md`](testing/2026-10-12-course-quality-benchmark.md).
Generic TENANT-PURGE-007/008 remains open, not repaired or globally proved by
successful source-first cleanup. No migration, model/repair budget, provider
tier/resources, billing, voice, AV activation, landing, DNS or pricing changes.
This closes this package's bounded engineering acceptance, not commercial
personal-data onboarding, universal accuracy or measured human speedup.

## DEV course-quality baseline — accepted2026-10-12; historical source for production44

Candidate97f4efd2834c9d6bb0056f848b79cb7ecbf85816 changes conflict repair feedback,
source-owned lesson/table order and public automatic source-capacity wiring.
Exact CI38225806750 all7SUCCESS;2766 local unit/27 overlapping AI-COURSE-01
parametrizations PASS, correction31 focused/baseline/release-contract PASS.
Render Free API/worker and Vercel Hobby DEV deployment accepted, schema0178,
existing9 flags preserved. No provider model, repair budget, resources or tier change.

Actual866-word source generation:10 lessons/10 quizzes/20 questions in135.750s
queue time,13.516s upload/index. Independent source review23/23 meanings,
27/27 labelled table relationships,20/20 grounded keys and all wrong options;
persisted14/14 topics, no unresolved quality signals. Ordinary methodologist
browser source download/all10 lesson previews/all10 quizzes/all20 key forms/
reload PASS. Hybrid normal API upload/queue plus browser acceptance; not UI-only,
publication, assignments or learner completion. Density omits21 of41 axes; no
full-source exam or universal/human-quality claim.

New fixture normal cleanup and old owner-approved exact11-embedding maintenance
both have independent116-table zero readback. Exact old-row rollback proof,
non-bypass runtime DELETE and foreign/security invariance PASS; permanent DEV
QA9-table fingerprints unchanged. First managed SET ROLE42501 failure retained;
direct canonical runtime connection corrected it without rights changes.
Root receipt `.release-evidence/COURSE-BENCH-20261012/release-readiness.json`:
DEV_ACCEPTANCE_CLOSED_RELEASE_CANDIDATE_READY. Details/limits are in
[`testing/2026-10-12-course-quality-benchmark.md`](testing/2026-10-12-course-quality-benchmark.md).

Engineering DEV acceptance and owned cleanup are closed. The production44
version/tag, protected approval and deployment were separately verified above;
the following production43 section is retained as historical acceptance. Generic tenant purge omission
(TENANT-PURGE-007), old storage absence and paired real-methodologist effectiveness
are not resolved by this bounded candidate.

## Previous production43 — historical bounded learner acceptance and DB cleanup PASS, 2026-10-11

Release0.11.43/tagv0.11.43/runtime source
`c453658aa30b1826d9395f976c6355d3bc760de9`; GitHub Release408987262.
Corrected canonical local API suite2687PASS/0FAIL/0SKIP; Python quality baseline
ruff1008/mypy2201 unchanged. Exact CI38056844068 all7SUCCESS; DB-backed
4229PASS/2SKIP, coverage75.66%; AI-COURSE-01 26PASS and PostgreSQL17/pgvector
RLS42PASS. Initial5f4b890b real DEV acceptance REJECT is preserved, not relabeled.
Its positive-action question keyed to a prohibition was reduced to exact
public-seam RED/GREEN and four negative controls before corrected acceptance.

Corrected real DEV: Render API dep-db5442tckfvc738t51b0/worker
dep-db544svavr4c73fd6cqg LIVE on existing free tier; Vercel
dpl_Ag5rtMhiky4XKm55JSdMGqrdPQ23 READY/Hobby. All nine existing DEV flags
preserved, schema0178. One synthetic Orbita generation produced2lessons/2quizzes/
4questions; generation receipt SHA256
`253a43ae10b9ee4ef118c942684a7bc501155cffbb7ab73f3f05854c9e7ffbb1`.
Independent source-first review and Root readback PASS all8 operational clusters,
source-owned keys, meaningful headings, no authoring/QA leakage. Root ordinary
methodologist browser inspected both rendered lessons and corrected prohibition
question. DEV student completion NOT_RUN. Both rejected and corrected disposable
DEV fixtures removed by exact ordinary API204/fresh404; retained DEV QA nine
all-column fingerprints unchanged after corrected cleanup.

Protected production workflow38058235447 SUCCESS, deployment6981963266,
immutable image
`ghcr.io/kamillalmscrm/kamilya-api@sha256:2ad1133e0985b676589937d44e36aa83d7896532a85f5d51f9505946f94396ea`.
Root verified manifest/image/CI/attestation subject and Git commit before approval.
API and all3workers blue/running/restarts0; private/public health exact43 and
three workbench/document/correction flagsON. CT1250178 and safe lms_app unchanged;
3FORCE-RLS tables/4safe-invoker functions/13policies/backup timer intact.
Watchdog rebound only EXPECTED_RELEASE/EXPECTED_API_IMAGE, ownership/mode and
other keys preserved; both watchdog/retention oneshots success and timers active.
Root14:34:29UTC readback: no release lock, bounded error markers0 across all4
containers, disk76%/free7527480KiB. Green rollback42/efed7a7e… API healthy,
all3oldworkers stopped. Actual rollback switch NOT_RUN. Existing signed0178
restore drill revalidated; its RPO43s/RTO19s are historical drill results, not
a new restore during this rollout.

Native frontend remains0.11.42/source
`d415fd39f6bb41524d294b8528589ea337d49118`; no frontend runtime source delta
other than package version. Fresh public /healthz200, body/header exact42 and
actual learner journey prove bounded split compatibility. No CT137 rebuild,
cleanup or Proxmox access.

Production disposable e3d7e9d5-27bc-411d-a8d5-554a469e4160 with exact
DISPOSABLE_LEARNER43_20261010_PRODUCTION_c45365 marker: one synthetic source,
one real generation,2terminal jobs,2users,1published course,1no-email assignment.
Generation receipt SHA256
`97132e18d5ba88b541e1deefce255f5af44cdb6be36d4bfd3915098b3a43968b`.
Independent semantic PASS8/8clusters and4questions; Root same sealed-receipt
replay returns existing job, saved content and job inventory unchanged.
Ordinary Root browser learner: assigned course from dashboard, both lessons,
first test intentional wrong50%/not-passed then retry100%/passed, second test100%,
corrected categorical prohibition visible, final course completion clicked;
2of2/100% persisted and certificate issued. Exactly3owned completed quiz attempts
confirmed through read-only API after UI submissions; no API grading/progress
mutation. Unchanged learner result page does not expose per-answer explanations:
their saved content was source-reviewed, not claimed as visible learner feedback.
Email OTP, signed confirmation upload and confirmation delivery NOT_RUN.

Setup harness failures preserved: wrongly required null apply-rules task ID,
example.invalid fixture rejected by auth EmailStr, optional login tenant metadata
absent. Root reconciled existing student/publication before resuming only missing
steps; no duplicate user, regeneration, old-account/password/PIN reset or email.
Initial cleanup stopped on auth/login429 after repeated stateless helpers.
Root waited for the unchanged normal quota window; fresh count15 permitted the
three ordinary logins. All receipt/identity/inventory/completion guards passed,
but the single exact-slug DELETE returned500. No blind retry. Read-only runtime
log records one IntegrityError; CT125 reconciliation finds exact tenant present,
79owned rows across116tenant_id tables, including4training_evidence_events linked
to the exact completed enrollment. Current application purge removes enrollment
children then enrollments without an evidence purge. Runtime catalog confirms
training_evidence_events_enrollment_id_fkey is RESTRICT. Exact server constraint
not captured; source and catalog establish a blocking evidence dependency, not
a new runtime assertion about which error PostgreSQL emitted first.
Evidence remains append-only and governed by the existing retention function;
no ordinary DELETE grant, owner bypass, retention/policy change or migration.
Fresh owner approval then authorized only four exact synthetic evidence records.
Canonical isolated Supabase DEV rehearsal14PASS: count/marker/hash/legal-hold
negatives rejected atomically, exact-four deletion/foreign preservation and
security invariants PASS; owned schema/NOLOGIN role rolled back, public catalog
unchanged. Production one-shot transaction COMMITTED, owned events now0, foreign
events/security catalog unchanged. Two exact-ID owner policies existed solely
inside that transaction and were dropped before COMMIT; no grants, trigger/
function replacements, lasting RLS/retention changes or migration.
Frozen production script SHA256
`d1dcb90bf2a472aae5f4b8db52a9faf2e44e7ec79b32fae4b6310778ecb67584`;
DEV receipt SHA256
`9917619cef8c124e4ba0c4111aa74229d03f355ab94a6f96ecef3005d5e62fee`.
Subsequent ordinary API DELETE500/rollback preserved separately. Actual deployed
service under lms_app, commit overridden to reject and finally rollback, proves
SQLSTATE23514 at DELETE quiz_attempts / quiz_attempt_evidence_immutable guard.
No permanent mutation in this diagnostic; tenant/enrollment still present.
The prior evidence-FK inventory was a real dependency, not proof of the first
emitted error. At that observation three protected attempts remained outside the
exact-four approval; the116-table inventory still held79rows. Fresh exact-three
approval and the subsequent closeout below supersede that residual inventory,
not the two historical failed operations. Generic purge remains not fixed.
Root15:29UTC runtime snapshot: public API43/native frontend42 healthy, four blue
containers running/restarts0, green42 rollback healthy, both timers active, no
release lock, disk76%/free7526368KiB. Bounded generic error-marker count0 is not
an assertion of no product errors: the separately captured cleanup500 remains.
Independent post-failure CT125 readback confirms all nine permanent production
QA full-row fingerprints equal their before-test values. Fresh after-maintenance/
rollback diagnostics readback repeats nine unchanged fingerprints, exact43/native42
health, all4blue containers running/restarts0, green42 readiness, active timers,
absent release lock, disk76%. Separate cleanup500s remain recorded despite zero
generic bounded error markers. Final snapshots: prod-qa-stopped-final43.json and
prod-runtime-stopped-final43.json in the same ignored evidence packet.

Latest exact-three continuation: DEV one-shot15PASS receipt SHA256
`d6d401e1f1f703447abc3ae2d9f6258734c91d0c2f574aa45df379267b1b70ce`.
Actual public authorization/immutable-trigger definitions cloned into an owned
rolled-back schema; ordinary DELETE/UPDATE, spoofed and wrong-tenant flag controls
23514. Earlier harness failures preserved: polcmd bytes, unavailable SET existing
lms_app, and unqualified pg_get_triggerdef fallback to public. The latter was
caught by immutable-trigger identity guard and corrected to explicit owned binding.
DEV database owner is non-super but BYPASSRLS=true, not production-equivalent;
ordinary controls use a transaction-only NOLOGIN/NOSUPER/NOBYPASS/NOINHERIT role.
Independent production read-only proof verifies existing kamilya_migrator is the
actual database owner, NOSUPER/NOBYPASS, FORCE RLS true, exact3 visible attempts,
no incoming FKs and zero training events. No existing rights are changed.
Production script SHA256
`4a19c04eddff65e9bd229d4b8a1f36743d154be690f33bee3631815ff2cc0f22`:
one SERIALIZABLE transaction COMMITTED/exact3attempts removed/remaining0;
foreign full rows and security catalog unchanged. No trigger/function/policy/
ACL/retention change. Guarded normal tenant DELETE204/fresh404 after three paced
ordinary logins PASS. Cleanup receipt SHA256
`ab236fb4ecc7b59dfb83a635065dce51a152469690059d07b9cbb075bc5c2225`.

Full independent CT125116-table verification then found two document_embeddings
rows only; other115 tables empty, tenant and source document absent. Normal purge
omits this separate derived index. Exact two-row/full-hash inventory frozen in
prod-two-embedding-inventory43.json; no direct additional delete performed under
the exact-three scope. At that historical snapshot cleanup was BLOCKED on two rows.
Fresh prod-qa-after-final-cleanup43.json has all9fingerprints unchanged;
prod-runtime-final43.json public43/native42 healthy, all4blue containers running/
restarts0, rollback42 ready, timers active, no release lock, disk76%/7515468KiB free.
No fresh paid generation or browser grading rerun during maintenance. Existing
bounded generation/ordinary learner evidence remains hash-linked; earlier500s
and failed full-absence assertion retained rather than relabeled PASS.

Final fresh exact-two continuation2026-10-11: owner approved only the frozen two
embedding IDs/full-row hashes, inventory SHA256
`37f669a0368d648cfdf61ea3b544208735b83bf79c9b34c12e5974128690b954`.
Initial maintenance failed before deletion: actual rollback diagnostic54000 at
the foreign-row aggregate; exact rows/hashes unchanged. Replaced only the
fingerprint with SHA256(full row) -> ordered fixed-size digest aggregate -> SHA256,
without weakening any identity, non-bypass, RLS, foreign-data or116-table guard.
Corrected canonical DEV14PASS and actual target rollback-only rehearsal PASS;
owned DEV schema/role/grants rolled back and public table inventory unchanged.
Production corrected script SHA256
`5217cd70c7ac05e816f140a9bf3ef8a846864ea256f4e1ed3c3eb084cbda32c6`;
one SERIALIZABLE transaction COMMITTED/exact2deleted/foreign-security unchanged.
Production receipt SHA256
`14353031e4e63010a8f7a85d6308069db9b5b7a8ac91cbcb7f318991affe7d7a`.
Independent read-only prod-disposable-absence43.json now verifies all116 physical
public tenant_id tables empty, tenant absent, revision0178. Fresh permanentQA
prod-qa-after-two43.json matches all9before-test counts/full-row fingerprints.
Fresh prod-runtime-after-two43.json: immutable API43/3workers matched/running/
restarts0, native42/public43 healthy, rollback42 ready, timers active, no lock,
disk76%/7509208KiB free. Bounded markers0 do not erase historical500s/54000.
cleanup-final-status43.json binds original real-generation/ordinary browser
receipts to the cumulative approved4/3/2 cleanup, normal204/404 and final116zero
readback. Bounded learner presentation acceptance and DB fixture cleanup are
closed; no new paid generation or browser grading rerun during maintenance.
Generic completed-learning purge/index omission remains NOT FIXED, and physical
object-storage absence is NOT VERIFIED; neither is misrepresented as covered by
the exact-two approval. OTP/signature and UI explanation gaps remain outside this
bounded release, as above. No new application release or migration was needed.
Evidence: .release-evidence/REL-LEARNER43-20261010/; canonical release notes
docs/releases/v0.11.43.md. No migration, voice, AV activation, landing, DNS,
provider/model, resource, entitlement or billing change. Bounded synthetic
acceptance is not full-product/500-user capacity GO or a guarantee for all sources.

## Historical production42 — deployed and bounded acceptance PASS, 2026-10-08

Exact release0.11.42/tagv0.11.42/source
`d415fd39f6bb41524d294b8528589ea337d49118`; CI37780905461 all7SUCCESS,
4194PASS/2SKIP, coverage75.61%; fresh actual database-backed course-PIN isolation
and no-materialization regression included. Local full web B942PASS/0FAIL/0SKIP,
types/lint/67-page Next15.5.27 build and Python quality/release-contract PASS.
Full web A941PASS/1FAIL remains historical; cause NOT_PROVEN, no weakened tests.

Protected backend37781702081 SUCCESS, immutable image
`ghcr.io/kamillalmscrm/kamilya-api@sha256:efed7a7e37a7d517ea0bace0441c7070ee745c29d1cdda6e0ffe748197dba4b7`.
API/threeworkers green/running/restarts0, private/public health exact42 and all
three workbench/document/correction flagsON independently verified. CT1250178,
safe lms_app role,3FORCE-RLS tables/4safe-invoker functions/13policies and backup
timer unchanged. Watchdog expectation rebound to exact42/image, only two keys;
watchdog/retention oneshots success and both timers active. Final readback13:39UTC
VM126disk74%, free8364416KiB, no release lock, no business/DB mutation.

Native artifact37780996010 SUCCESS; archive SHA256
`5d0cf98bbbdac12da302beb590ac89bf8be764f395cb26072b638ac1e8baccbb`.
PacketREL-DEMO42-WEB-20261008 SHA256
`4b92f15342e8febb28ff4994a2d1f63c55c655396b1a72b723d36035e122e764`.
The Release Runner's executor stopped at local WinError5 before mutation; Root
used the same canonical digest-bound bridge, without access-policy changes.
PreflightREADY, technicalRELEASE_OK; app health exact42/login200. No cleanup was
required: free1269100KiB before release/625420KiB after. Landing unchanged.

Root actual browser in retained synthetic QA83552ce6… PASS:

- Existing course PIN opens its own two-lesson course. Foreign programme course
  has no broken Start/Review link and explains ordinary-account access; My courses
  opens the authorized course. Programme sequencing and course guards unchanged.
- Quiz manual Finish disabled with1/2answers, enabled with2/2. No final submission,
  existing completed learning unchanged; live timer-expiry wait NOT_RUN.
- My courses390x844 RU/KK: width390, filters within viewport and course visible.
- Fresh synthetic programme789327ce-c07c-466e-a233-768c8b72a04d, one course/one
  no-email learner: list and selected-card audience0->1 without reload, count1 and
  active learner persisted after reload. Fixture retained as release evidence.

Independent Test Runner ordinary-account controls PASS: completed student courses
100%/2of2and5of5 lessons retained, RU/KK completed filters; methodologist programme
list/detail audience1 and active Synthetic Position Modal062 assignment retained
after reload. Prior saved-credential misselection is preserved as partial receipt;
Root prepared the correct ordinary methodologist session, and the runner's new
read-only continuation passed without authentication retries/privilege changes.
Runner390x844 NOT_RUN (backend capability unavailable); Root mobile proof separate.
Both roles logged out. Bridge compact handoff matches exact42 and runner's actual
methodologist acceptance scope. Ledger: docs/testing/TEST_RUN_LEDGER.md.
Release Runner independently reviewed immutable receipts; it did not execute
deployment or browser acceptance. Root observations remain explicitly attributed.
Backend rollback40/exact8e22/imagef371… retained (API healthy, workers stopped);
native previous39/e355… and additional38/370f… retained. Actual rollback switch
NOT_RUN. Signed0178 restore report signature/hash/readiness verified; RPO43s/RTO19s
belongs to the earlier drill, not a new restore created in this release.

Bounded release only: no migration, new tenant, real customer mutation, email,
PIN reset, voice, antivirus activation, landing, DNS, privileges, resource or
billing change. Full-product/500-user capacity GO is not implied.
Canonical release notes: docs/releases/v0.11.42.md; completed phases:
docs/plans/2026-10-08_live-demo-fixes-release.md.
Final no_migration_final structural gate GO11/11evidence,2/2approvals, no blockers;
Root independently accepted references and only the four changed flows. The pure
gate is not deployment authority. Documentation closeout is a docs-only followup;
deployed runtime/tag/artifacts remain d415fd39f6bb41524d294b8528589ea337d49118.

## Historical production40 — fresh pre42 runtime readback, 2026-10-08

Root preflight for the owner-approved four-fix demo release freshly confirms
API/threeworkers0.11.40/8e22e8a76ac76c487e9c4212896a786021c66f4b, immutable
imagef3719099c615c2a34f59aef804761a3b9d67773b7419e2003ca572e4e31771b0,
blue/running/restarts0, public/private health and all three feature flags ON.
CT125 remains0178, safe lms_app role and backup timer active. CT137 current
frontend39/e355fdc6da82b1d276fbf182d37cc7f69ef30335 remains running; fresh
inventory free1269112KiB. This is readback, not a new rollout or full-product GO.

### Historical demo fixes candidate42 — pre-publication evidence

Four bounded corrections: course-PIN programme actions, incomplete manual quiz
submission, mobile My courses filters and programme audience readback count.
Clean baseline master8e22; local focused API64PASS/15DB-skips, web942PASS,
typecheck/lint/67-page build and Python quality baseline PASS. Additive response
only; no migration/activation/AV/voice/landing/billing/resource changes. Exact CI,
DB-backed scope integration, immutable artifacts, rollback/capacity, protected
backend/native publication and changed-flow browser acceptance remain gates.
Plan: docs/plans/2026-10-08_live-demo-fixes-release.md.

Candidate41/7f3c489afb80819a874547999d0f0edacca37e8f is BLOCKED and never
deployed. ExactCI37778910403 failed fresh Next.js SCA and the synthetic test's
wrong self-enrollment route; native37778968881 failed SCA. Immutable tag retained.
Successor42 uses Next.js/eslint-config-next15.5.27 and the manager-assignment
test with exact learner/course assertions. Fresh local frozen install/audit PASS;
remaining exact-SHA CI/artifact/runtime/browser gates are not implied passed.

Final local successor42: frozen install/audit0known vulnerabilities, full web B
942PASS/0FAIL/0SKIP at maxWorkers2, sequential types/lint/67-page build and Python
quality/release-contract PASS. Full A941PASS/1FAIL in unchanged journal test is
retained; cause NOT_PROVEN, no assertions/timeouts changed. Independent API64PASS/
19DB-skips and unchanged-source prior unit2688PASS remain local, not actual DB proof.

## Historical production39 — bounded lesson-correction acceptance PASS

### Capacity hotfix candidate40 — NOT DEPLOYED, 2026-10-07

Production39 remains exact e355fdc6. An owner-approved small capacity fixture
failed inline rule recalculation after CSV commit and left one position after
normal tenant deletion. The original failed load receipt is preserved; no
distinct50/100/500 stage ran. Narrow import-context and purge-order fixes are
isolated in `capacity-hotfix-20261007`; antivirus and all other dirty work remain
outside this candidate. No migration:0178 unchanged; backend-only compatibility
with existing native frontend39, no CT137 release.

Owner-approved maintenance removed only the exact orphan position; independent
25-table zero rows and9unchanged permanentQA hashes passed. Independent focused
35tests PASS; expanded backend-unit regression2656 and gate guards16 PASS.
Actual isolatedDEV import/rules/no-commit/two-tenant RLS/purge-order/absence
proof passes all7checks, schema cleanup and public catalog neutrality. ExactCI/
artifact, protected rollout and replacement-fixture load/cleanup remain gates.
Candidate source e7d048abd6ee097e905467dc110dc01e7ef1ae0d is pushed and remote
master independently matches. ExactCI37630748818 is NO_GO: new maintenance
script mode100644 violates executable policy (root staged100755 correction);
frontend SCA found sharp0.35.4/GHSA-wq5f-xc86-pv6w, patched0.35.5. Its audit was
not bypassed. Owner now approved only the Sharp0.35.5 source override/mechanical
lock update; no frontend publication. Fresh frozen install/audit/typecheck/lint
and legitimate raster/SVG controls PASS. Full web B failed1/935; unchanged journal7
and reduced-contention B2 all148files/935tests plus67-page local build PASS.
The B failure's cause remains unproven; no assertions/timeouts/exclusions changed.
Independent cheap patch review is STATIC ONLY. No tag, immutable release artifact,
production deploy or replacement fixture was made; deployed frontend39 remains
unpatched by this source-only dependency change.
FinalCI backend test also found an obsolete session-double signature; exact
test-only correction passes hierarchy+capacity13 locally, shell gate18PASS.
No corrected all-greenCI or deployment is claimed.
Current API/four-container image and flags, retained rollback38/private health,
signed0178 restore report and active backup/watchdog/retention timers were freshly
read back without mutations. No antivirus or500-user capacity GO is claimed.

2026-10-06: exact runtime `e355fdc6da82b1d276fbf182d37cc7f69ef30335`,
version0.11.39/tagv0.11.39, CI37408581002 all7SUCCESS, native37408601763 SUCCESS,
protected backend37409462508/deployment6875008426 SUCCESS. Image
`sha256:0f741d440fb29a2ad491e5bb803d53397dd2010910d2579b7642b7a51f26f555`.
API and three workers green/running/restarts0, native frontend exact SHA,
schema0178 and all three workbench/document/correction flags independently PASS.
New3 tables FORCE RLS,13policies/4safe-invoker functions; lms_app remains nonBYPASS.
Protected controller/Compose bundle upgrade changed only the two verified files;
helper permissions, providers, resources and runtime.env remain unchanged.

Root actual ordinary-methodologist browser: one source-grounded proposal,
preview without mutation, explicit apply, renewed source/quiz/course review,
same-receipt replays/no extra accounting, later manual edit and reload preservation
PASS. Course stayed draft/unpublished/no enrollments. Root reviewed synthetic
source numbers12/10/2,20min act creation and shift-lead decision; no new rule.
Wrong seal409 and foreign plan/receipt/lesson/source/proposal404 PASS. Retained
QA usage fingerprint unchanged; foreign proposal admitted no plan/accounting.
Independent Test Runner J executed11 ordinary read-only requests200 and bound all
frozen inputs. Release Runner LOCAL_ONLY handoff reconciled unchanged technical/
acceptance hashes; it did not independently execute production or browser actions.

Timers/oneshots and exact watchdog39 PASS. Fresh signed current0178 restore
RPO43s/RTO19s, signature/hash and disposable restore DB/temp absence independently
PASS. Previous38 backend image/API/four containers/effective flags and native38
retained; readiness checked read-only, actual rollback switch NOT_RUN. Additional
native37/359/299 retained. Only obsolete36/exact staging pair were removed under
the standing verified offhost recovery rule; its recoverable copy remains.
VM126 disk69%; frontend free about0.95GiB after release, so the next release must
repeat the capacity/eligible-cleanup gate, not silently broaden deletion.

Root acceptance is frozen at
`REL-CORRECTION39-20261006/live/acceptance.json`, SHA256
`a908e0d2d1de6f9bd37fae874730a7db786314df68832c5d049ba2849145a667`.
Exact final sign-off belongs to the hash-bound final root decision after guarded
fixture cleanup/readback, not this prose or a Runner handoff. Scope is one Russian
synthetic draft lesson correction, not whole-product, voice, all-course quality,
actual provider invoice, autonomous publication or assignment acceptance.

Fixture cleanup completed: normal dedicated operator login, exact guarded
DELETE204/fresh404; fresh read-only DB inventory substituted for a redundant
methodologist login after the unchanged hourly20 tenant-login quota was exhausted.
No limiter reset/token forging/impersonation or network identity change. Local
cleanup helper refuses optimized Python and pins canonical target/evidence/digests.
Independent nineteen-table/workflow/usage absence and all9retained-QA fingerprints
PASS; permanentQA14users/3courses/13enrollments and completed history unchanged.
Browser logged out, no temporary viewport override. Post-cleanup runtime39 PASS.
Evidence root `.release-evidence/REL-CORRECTION39-20261006/` contains immutable
acceptance, `cleanup-inventory39.json`, `qa-after-cleanup.json`, signed restore,
timers, rollback readiness, Runner J and final root decision. All original harness
failures remain retained, not relabeled product failures or green executions.

## Historical correction39 preparation2026-10-06 — superseded by release above

Exact DEV27a682ae API/worker/frontend/public0178/all9flags accepted with one live
source-grounded draft correction. Explicit apply, stable preview/receipt replay,
manual edit preservation/reload, source/quiz review markers and unpublished course
PASS. Independent Runner E artifact reconciliation is not independent runtime
execution. Guarded disposable cleanup204/fresh404 and independent17-table absence/
9retained-QA fingerprints PASS. Runtime historyC27/all38 bound sources/cleanup/
public-neutrality PASS, with synthetic model/source/neighbor-policy limitation.
Frozen bounded browser acceptance hashbad3b4dd...a3e87; no whole-product/voice GO.

Fresh semantic-read-only production preflight C confirms actual38/source370f56fb,
image258acfa0, four blue containers running/restarts0, public/private health,
schema0175/runtime role safe/backup timer active/lock absent/disk68%. Workbench and
document flags ON; old image has no correction setting, effective OFF. Controller
SHA25679d8a058831715077a3d22718b198602cac5bbd6baf0ca20858601995a9fc341.
No production mutation occurred. Local native packet4/build-config3 and backend
manifest2/effective flags contracts preserve legacy paths and existing protected
bundle boundary. Version39 exact CI/tag/image/native artifacts, installed bundle
hashes, backup/restore175->178, rollback compatibility, protected deployment and
bounded production correction/cleanup remain NO_GO until independently proven.
See active methodologist plan/module index; earlier runtime evidence below stays
historical and cannot substitute for this candidate's gates.

Final frozen local Runner F:171PASS/1SKIP backend/native contracts,2624PASS API
units, Ruff1008/Mypy2201 and exact39version PASS; postflight53/53 source bindings
unchanged. Runner did not capture per-file preflight, so that limitation remains
in its append-only receipt; root's prior freeze and current independent hash
readback bind the same source. Installed bundle inventory confirms all five
unchanged upgrader/gate/wrapper/service files match source; only controller and
slot Compose are intended changes. No installed bundle or production mutation
has yet occurred.

## Historical production38 — RELEASED, bounded document-draft acceptance PASS

2026-10-05: exact `370f56fb9e9ce9cdb173b7193e91dbd0f49675f1`, version0.11.38,
tag `v0.11.38`, CI/native/protected workflows successful; protected workflow
`37268909670`, deployment `6852170372`, image
`sha256:258acfa01d7441aacf2afdd67f17f8e2011b393850e60f4c218c9f9700e54685`.
API plus three workers and the native frontend are live on the existing approved
resources. Schema0175, workbench and document-draft flags are ON; blue runtime,
four-service image/SHA parity, restarts0, public/private health and watchdog
identity were independently read back. Technical final readback, timers and
oneshots PASS; signed schema0175 restore PASS with RPO44s/RTO19s and disposable
restore database/temp-file absence. Evidence is in
`.release-evidence/REL-DOCUMENT38-20261005/final-readback38.json`,
`timers38.json`, `restore175.json`, and
`.release-evidence/REL-DOCUMENT38-WEBB-20261005/execute.json`.

Root’s bounded live production flow read back three lessons/five questions,
source-faithful content, replay without a new generation job, three foreign
plan/source requests denied404, draft/unpublished state, and browser editor
review. Independent Runner C readback and full manual semantic review both
PASS; frozen acceptance receipt SHA256 is
`3b2b503ef7e6925440e2ce7a3493de68feac87ca2c779c3186e0c8ccf2c70e09`.
The owned disposable tenant was deleted through the normal guarded API
(204/fresh404); independent DB-after-cleanup confirms all sixteen owned tables
and workflow keys at zero, while retained QA enrollment fingerprint
`d485aa827ca023b97cdecd90c46e495b` and three-course fingerprint
`2453402b13cefa45ec6662eb4a5db976` remain unchanged. Browser session was
logged out and temporary viewport reset. This closes bounded document-draft
acceptance only, not whole-product or voice acceptance. Final exact-release
sign-off is bound to `REL-DOCUMENT38-20261005/final-root-decision.json`, not to
this prose or a Runner handoff. No rights, billing, topology, landing,
customer-data, publication or assignment changes are included.

## Historical production37 — bounded free-text assignment acceptance PASS

2026-10-04: frontend, API and all three workers use exact
`534ce7ef9a881e78a198e071c2cd79a55d39a9e0`, version0.11.37; published tag/release
v0.11.37. CI37182945835 all7SUCCESS, native37183042764 SUCCESS, protected backend
37183317430 SUCCESS/deployment6837793704. Protected image
`sha256:a6c99741d2142228acedceb1fda4bb2bcbfb986bd442553a69ab922c2ae8507e`
and manifestc0a2b7f5 independently verified. Final public/private health,
green API+3workers/running/restarts0/workbenchON, worker ping/queues/tasks,
watchdog exact37/image and retention timers/oneshots PASS. CT125 stays0174 with
safe runtime role/FORCE RLS; no migration. VM126 final disk65%, free11108188KiB.
Fresh signed0174 restore RPO43s/RTO19s, report35be4d18fafa1c135215105ccdf916744f05d2e1431bb07b3936958b2b5d1a3f;
signature and disposable DB/files absence independently verified. Initial30s
transport timeout retained; the completed remote drill was reconciled read-only,
not rerun. Previous backend36/image33b2 and watchdog config backup retained.

Root production ordinary methodologist browser: two bounded interpretation calls,
course/department retained across deadline clarification; real keyboard time edit
invalidated old preview, fresh preview matched exact deadline; explicit confirmation
created1/skipped0/no notifications. Reload restored server receipt; RU/KK/EN help
opened. Persisted policy deadline2026-10-26T13:30Z (18:30 Asia/Almaty) verified
read-only. Same confirmed plan replay returned identical receipt/no second enrollment.
Keyed publish/unpublish/replay and different-course conflict409 HTTP4groups PASS,
persisted publication/release/key/audit state PASS. This closes COURSE-TX-001 for
the declared production scope; historical DEV500 receipt remains preserved.

Independent Test Runner TEST-AI37-PROD-20261004-INDEPENDENT executed GET matrix7/7
once: exact web/API identity, ordinary roles, receipt/enrollment/current release,
cross-tenant course/plan404, student workbench403 and retained completed successor
100%/predecessor history. Report65501228729aac6fdfa1adda845ea64dbeff02a6d84d53bdaae3fbfa057d0824;
browser/DB/worker evidence is separately Root-owned, not Runner execution.
Bridge accepts only scopes free-text-assignment and course-publication-idempotency,
not whole-product/voice/large-source/multilingual AI acceptance.

Owned tenant776e371e normal guarded DELETE204/fresh404; independent ten-table
absence plus workflow keys/module/lesson zero PASS. Permanent QA83552ce6 counts
unchanged (14users/3courses/13enrollments); enrollment/course row fingerprints
unchanged, completed learning preserved. Browser fixture session logged out and
temporary mobile viewport reset. Initial cleanup harness nested-stats KeyError
occurred before DELETE; corrected canonical DTO access, original failure preserved.

Frontend executecf1bcaf4 RELEASE_OK/current-marker-public534. Previous36/ed349 and
configured fallback35/f34 plus extras359/299 retained. Capacity gate required
1278840166bytes versus998604KiB free: only obsolete successful34/b256 and exact
staging archive/manifest removed after fresh plan/hash and offhost recovery proof.
Free1640096KiB before staging;998528KiB after release. Recovery copies retained;
no broad prune or unknown staging deletion. Provider plans/budgets/rights/DNS,
landing, customer data and retained trainings unchanged; no STT runtime added.

Evidence: `.release-evidence/REL-AI37-20261004/`,
`.release-evidence/REL-AI37-WEB-20261004/`,
`.release-evidence/TEST-AI37-PROD-20261004/` and append-only Test Runner ledger.
Documentation-only closeout commits do not change this deployed runtime SHA.

## Historical production36 / DEV37 preparation — superseded by current boundary

2026-10-04 candidate37 packaging: COURSE-TX-001 closed in DEV41e6849f, not yet in
production. Exact CI37181805668 all7SUCCESS; Render APIdep-db0url1srm7s73999bsg,
workerdep-db0uskegekts73bd49gg and Verceldpl_BRCfRCEEj9DjA64gFpFGGERJiCSy match.
Root ordinary publish/unpublish/replay/conflict HTTP4PASS and read-only persisted
release/key/audit/deadline counts PASS; independent Test Runner ordinary GET
acceptance PASS. Browser fresh reload preserved the committed receipt. Temporary
tenant90cc843c normal guarded DELETE204/freshGET404 and10-table absence PASS.
Permanent QA-after PASS (2users/2courses/2assignments, existing failure/exhaustion
history unchanged), schema0174. Protected production version37 packaging/release
and product smoke remain open. Fresh public production health still36/ed349409.

2026-10-04 updated DEV acceptance:9235a588 deployed to the existing free-tier
API/worker/frontend; CI37179516636 all7SUCCESS, exact runtime readback PASS.
Five bounded intent cases PASS (including replay of the original quoted KK
provider candidate without another paid call). Ordinary disposable methodologist
browser flow PASS: editable proposal, fresh preview after correction, explicit
confirmation created exactly1 enrollment without mail; full reload restored the
server receipt. Contextual help was opened in RU/KK/EN. No voice input is enabled.
This does not close production release: initial fixture publication returned500
after commit. COURSE-TX-001 repair is local pending expanded independent tests,
exact DEV HTTP publication/replay acceptance and protected production packaging.
Disposable tenant90cc843c remains owned pending this acceptance and normal guarded
API cleanup; permanent QA and production have not been mutated in this turn.

2026-10-04 candidate note: free-text intent DEV rollout e9f739dd completed on
existing Render Free API/worker and Vercel Hobby, CI37177928705 all7 SUCCESS.
Exact API/worker/frontend identity and public health PASS; retained QA verify
PASS on schema0174 with zero business mutations. Actual RU interpretation PASS;
KK returned a quoted course query and stopped the quality probe after2 requests.
No assignment/mail or temporary tenant was created. The V3 paired-delimiter
repair and truthful localized help are local, pending a new frozen acceptance,
exact-SHA DEV provider/browser proof and later protected production release.
The browser free-description panel is visible; old open-tab RSC error during
alias replacement is retained, fresh-load menu navigation subsequently passed.
This is partial product acceptance, not production GO.

Earlier candidate proof: root local166/quality
passed; two original owned DEV failures are retained. Corrected typed-SQL
candidate passed71 real owned DEV checks, exact cleanup/public neutrality,
plus budget/parser30/UI34 local tests. Independent B/C1/C2 acceptance is
ROOT_ACCEPTED_LOCAL_ONLY:310API/25AI-neighbor/34UI/type/lint/build67/quality/
contracts/version/diff PASS; original SQL/harness/journal failures preserved.
Those original source/owned-DB proofs are not comprehensive live-model/browser
acceptance; production36 records below remain dated evidence. The new candidate
is NO_GO until real DEV/model/browser/independent/release gates pass.

2026-10-03: frontend, API and all three workers use exact
`ed349409d3385abdbceb65097bcc47c82fa27f4d`, version0.11.36. CI37135574141 all7
SUCCESS, native37135758994 SUCCESS, protected backend37137457191 SUCCESS,
deployment6830214509. Protected image
`sha256:33b2082acdc09617d0315839bfef52aa6e45aaf4f864e76fa096bc11a61323b6`
is distinct from automatic build digestb9349f9d; exact source/tag/version,
nonroot/exclusions/provenance and protected manifest independently verified.
Public/private health and all4containers blue/running/restarts0/workbenchON PASS;
worker ping/queues/registered tasks/concurrency2 PASS with no task dispatch.
CT125 stays0174, runtime role safe/FORCE-RLS PASS; no migration.
Fresh signed0174 restore RPO43s/RTO19s, report9ff5f639b14e070e9670eb8b3dc412e5cc65b3498e80fb4f7497fe9d2fd0c062;
independent signature and disposable DB/files absence PASS. Watchdog now expects
36/33b2, config backup retained; watchdog/retention oneshots success0 and timers
active. Final VM126 disk64%, free11500408KiB.

Frontend protected execute receipt
81ba34b9a6242fd458986a99cad73b4286e85da9c04cd70c1fbce014040efc51 RELEASE_OK;
current/marker/public source36 independently read back. Previous35/f34 and
packet rollback34/b256 plus extras359/299 retained; final free995112KiB.
Standing capacity gate required1278808451bytes versus907924KiB free. Only
successful obsolete32/3f0f and its exact staging pair removed after offhost
archive/manifest/buildconfig/bundle/RELEASE_OK proof and fresh tree/envelope;
recovery copies retained. Free grew to1636644KiB before36 staging; no further
cleanup or unknown staging-only deletion.

Independent TestRunner QA36F ordinary methodologist/student GET readback PASS,
reportab29b2b231f3667cac989a3ffad1c55f856e8cde36a542618f331cf508b86d16:
exact roles/tenant, accepted synthetic scan/ready100%, original course/history
UNCHANGED,0businesswrites, prior localZIP integrity. Root actual36 browser
shows invitation controls/help and accepted-copy/100%/certificate/PDFZIP actions;
fresh ZIP download16:58:19Z,236308bytes, byte-identical independently checked
fba7e7bfcea363779ece2c0a7dac506561f842949da6ff6761670be105378a31.
Listener timed out; actual disk file, not listener, proves handoff. No fresh
review mutation claimed; parent refresh behavior is component-tested and deployed.
Root exact retained productionQA idempotentfalse PATCH200 at16:53Z;
flag/plan/settings/counts unchanged, unlike prior29 postcommit500.

Owner accepts rendered-mail simulation in lieu of repeating receipt in this run.
Actual mail/OTP receipt remains NOT_VERIFIED; pending production OTP not consumed.
2026-10-04 owner explicitly withdrew the $1 test-run ceiling and authorized
efficient paid testing. No product/provider budget or tier changed. One short
synthetic ordinary-methodologist generation completed on actual36 in26.14s:
jobf9bf3802-8fb8-4193-b190-187ef630442f, source2674ade7ffef3afbc7463c1e7e182a1c5246dd58e20d0d4fc809f71df59ed00a.
One submission;1module/2lessons/2quizzes/4questions, Russian draft. Durable
EvidenceV2 diagnostics: deepseek-v4-flash,10chat attempts, zero provider and
deterministic fallbacks; these counters are not provider billing receipts.
Root and independent TestRunner I reviewed both full lessons and all4questions:
source-supported facts/explanations, exactly one correct choice each, no P1.
Five authored axes became4retained/1omitted after1model-repair attempt; no claim
that every source rule is assessed. Review report8527c19e675d626f9785e35a2f3deff4a955ba07c2f863acd46f9e4d0da1c3f3.
Root verifies unchanged original course/history and routing; newly owned draft
663904bd-96dc-4f26-80e2-23c3ed05efe0 and uploadd181ffc1-2c2a-4d22-9725-59a223851105
removed by ordinary APIs, cleanup workercompleted and both404; offhost source/
output preserved. Actual cost/token count is not exposed by this readback.
Fresh AI bounded functional/source-quality smoke PASS_WITH_OBSERVATIONS, not
whole-model/large-source/multilingual acceptance. Legal EDS NOT_TESTED; earlier
$1 references below describe superseded historical approval state.
Full feature acceptance remains PARTIAL, not product GO. DEV runtime29 unchanged.
TestRunner H separately corrects the bridge status serialization to PASS only
for the same four F scopes (receipt95eb048b5cbecd04301c52e2fc0525746168f72294c30d01fb7ae86bc6a97f65).
Original F receipt is unchanged; Root worker/DB observations remain linked,
not fresh TestRunner runtime proof. G independently verifies9CLI guard cases,
quality/version36/contracts and actual temporal-NO_GO exit1. Earlier version35
validation belongs to local E before packaging, not production F runtime.

Process defect preserved: replacing automatic image evidence with the protected
manifest left rollback evidence ordered before that build. Pure evaluator returned
TIME_ORDER NO_GO, but Root's command chain approved because evaluator exit0 means
successful evaluation, not GO. No retrospective preapprovalGO is claimed. Direct
rollback/cache/config/runtime readbacks PASS. The fail-closed CLI adapter and
focused regression now distinguish NO_GO exit1 from GO exit0; use it before any
next production action. See DEPLOY-013; healthy runtime does not erase the defect.

## Historical frontend35 — bounded learner presentation and learning readback PASS

Continuation2026-10-03: Root actual Chrome download of learner completion PDF
PASS (50985bytes, SHA2563687a3d888f81485f71d431f65e92eae1b462f116804c7ac7952e6b66e528521),
all3pages rendered/visually checked. A clearly watermarked synthetic QA copy was
uploaded by the ordinary learner and accepted by the ordinary methodologist on
event6d5658f5-4589-4f33-8c72-a91163e77c2f. Actual browser ZIP download236308bytes,
SHA256fba7e7bfcea363779ece2c0a7dac506561f842949da6ff6761670be105378a31;
manifest/artifact hashes, exacttenant/enrollment/event/release/6attempts and
accepted copy SHA25663946e6ba0db74307e7fc9dfb446f3b0528ce598efd611cd5c9d42d067f6bb73
PASS. This closes file handoff and the technical synthetic scan/review/package
flow, not a real legal signature or EDS. Parent export readiness required reload;
the local fix refreshes the parent after review. Independent QA36B local matrix
864web/145files, lint/type/build67pages and2336APIunit/remote-helper tests PASS.
It stopped on a surplus blank line in the new unit test (RuffI001); Root removed
that line, corrected QA36C quality/contracts/local ZIP integrity PASS. No runtime deployment
or complete product acceptance follows from these local results.

Owner requested all-function permanent QA stands. Exact retained production QA
83552ce6-8058-4561-abe3-cfbda14e030a now has is_demo=false; existing enterprise
plan/resources preserved. PATCH returned500 after commit; independent GET false
confirmed persistence, no replay. Local transaction-boundary repair and isolated
DEV ORM/RLS gate PASS/cleanup/public-neutrality; no new runtime release yet.
One exact QA invitation was created and purpose-bound OTP requested. Provider
acceptance is observed, but invitation/OTP receipt is NOT_VERIFIED: exactrecipient
searches in the controlled mailbox INBOX and Spam found neither. Do not retrieve
server-stored OTP and call it email delivery. Fresh paid AI has NOT_RUN: approved
one-course spend ceiling$1 is not yet proven by the current retry/input contract.
Independent Root GET-only readback15:19:28Z confirms acceptedscan/readyrow,
manifest/artifact integrity and unchanged original publishedcourse/enrollments;
OTP remains pending. General full-feature acceptance remains PARTIAL;
frontend35/API29 still current.

Exact permanent DEV QA a7a2c055-fb0b-4f38-b17c-3ee47dd6cfb0 was similarly
changed to is_demo=false15:30:01Z, preserving existingfreeplan/settings/counts;
API29 returned500 after commit, independent GETfalse, no replay. Updated
canonical stand verify15:31:52Z PASS:2users/2courses/2assignments/2failed/
1exhausted,0verificationbusinesswrites, retained history. Helper futurebootstrap
and classification now requirefalse;11focused contract tests PASS. Owner rule
is encoded in AGENTS without disabling role/RLS/OTP/retention/spend gates.
TestRunner QA36C local quality/contracts and independent local ZIP integrity
PASS; report0f78e2da7cf88712908b2c5eecbedde4fa212787a02373b93c31e6eb66746861.
Narrow DEV classification addendum QA36D PASS:13frozen hashes,11contract tests,
quality/version/release-contract/diff gates; report SHA256
dbd4321b9291cb2d9b114f99a3c86bdcfc0b0ef487c0c0e703880142fe930443.
Bulk QA36B/C suites are hash-linked, not rerun in D. These flag changes did not
deploy the local API/UI repairs, create provider resources or raise budgets.

Owner subsequently accepted local simulated mail delivery instead of repeating
mailbox receipt as a critical-path gate. Independent QA36E PASS:3focused tests
plus2380broader database-free tests, Python quality/version/contracts/diff;
report3708cdc3ca5d3edac818f17f80893794ef7bd8f673dd374a4a7742bee319fd2d.
Real public endpoints, OTP generation/consumption and captured rendered mail are
exercised; DB/Redis/transport/session/audit persistence are isolated. Missing,
malformed, wrong and login-scoped codes fail; cooldown, valid exact identity,
secure cookie, single commit, terminal replay and delivery-failure invalidation
PASS. This is not production mail/OTP receipt or DB/session-persistence proof.
Exact QA demo=false removes demo gates, not global switches/missing integrations.
Root subsequently prepared version36 metadata/notes and release validation PASS;
QA36E's version35 check predates this packaging-only delta. CI/runtime36 still
NOT_DEPLOYED. Fresh Root public API health and4container image parity confirmed
32e1331d/API29, running/restarts0, image96a1bc2c; no deployment was performed.

Frontend0.11.35/sourcef34eac00e79fcccbf3926627c23faac672c00edd deployed;
CI37123482507/native37123504506 SUCCESS, tagv0.11.35, protected execute
6f614e4e67eb9f2b0588c74a404f7455a68e63bf022bf0f75d7fedff0eb51ea3 RELEASE_OK.
Fresh local TestRunner35A:862web/145files/lint/type/build67/version/contracts/
quality/Poetry/frozen18 PASS. Independent TestRunner35B plus correctedB2:
new learning record and original retained history100%/oldcertificate/PDF PASS,
0businesswrites. Corrected report3f4d9aa04a7bebe4d985dad83952fd8f51382a6ad52ef37fff0591a1e4e68927,
acceptanceJSONc58aec6a1c2a3417c6d812eac1401d3b7c1ec7d08948ce3a1580fa987a196911.

Root actual production34 fresh ordinary QA learning-write:5lessons/5quizzes,
retained0% failure then100% retry, progress0/20/40/60/80/100, explicit completion,
one certificate/public verification PASS. New completed enrollment
efb3a087-218f-49c6-8efc-e577fc44cf98 retained in permanent synthetic tenant,
no old PIN/progress/course/settings change. API fixture assignment was silent
personal_link mode without credential issue, not a UI assignment-button pass.
Root actual35:completed action RU/KK/EN and click to retained result, quiz help
mobile/desktop, shared-reader methodologist readonly preview oneH1/body/nooverflow
PASS. Active ordinary learner best-score label live check NOT_VERIFIED; source/
locales/exact native verified, no completed-record reassignment for that check.

PDF download start/expected filename/50985bytes observed by CDP, then canceled/
received0:browser file handoff NOT_VERIFIED, cause NOT_CONFIRMED; server PDFs PASS.
No new zero-CSP observation claimed; unchanged34 security evidence is linked.
Old retained QA quiz semantics NOT_ACCEPTED. A post-extraction synthetic replay
returned3malformed questions with deliberately permissive model reviews;
the prohibition control preserved its negative qualifier. This does not prove
normal pipeline reachability or a current provider regression: the real narrative
adapter strips Markdown headings and marks normalized table headers/incomplete
heading fragments confidence0. Legitimate quoted questions and named departments
must remain assessable. Root real-boundary regressions8PASS: structured and
narrative table-header paths, adapter-to-axis exclusions, negative independent
review/bounded repair, valid quoted questions/departments and prohibition qualifier.
This verifies server contracts with mocks, not real-provider semantic judgement.
No generator code, immutable course or production runtime changed by this probe.
Independent TestRunner TEST-ASSESSMENT-SHAPES-20261003-A verified14/14focused
tests/quality/release contracts/frozen test/no app-source delta PASS;
report5aa8daa75190347f0242d4b9ecdb91f445e1052dede294e8c5d14e007be18fd9.
Real-provider judgement and fresh-course semantic acceptance remain separate gates.
UI assignment/newPIN/token, externalmail/AI/voice, OTP/legalconfirmation,
signed-copy/review/package remain NOT_VERIFIED. Full-feature readiness PARTIAL.

Immediate previous34/b25653a2 retained and restricted boundary checked after35;
packetfallback32/3f0f and protected359/299 also retained. Only obsolete31/572f and
exact staging pair removed under standing conditional capacity rule, verified
offhost recovery kept. Cleanup receipt
a6ebd757eca7d8b9e57edbfd9291f2270dbd28972b871c3c3b05424a1a390f8e;
free820800→1549500KiB before release,907984KiB after/907968KiB later boundary.
No further cleanup under this packet. API29/source32e1331d unchanged; DB174/
threeworkers remain2026-10-02 baseline, not freshly proven. Helper/runtime/
rights/keys/landing/DNS/providers/tiers unchanged. Root owns actual network
execution; Release Runner local plan/reconciliation and Test Runner gates are separate.

## Historical frontend34 — technical and bounded PDF/role readback PASS

Production34/sourceb25653a2f30d0afdd3c81d8222ad1a38bf3753d7, CI37111000718 and
native37111030285 SUCCESS, publishedv0.11.34; protected execute
d924734b3fc0a7ba5f4dfdebc9c2936fb6e1689ee7ecc785cb6f0e1cee43258c RELEASE_OK.
Independent Test Runner C report6da3f49c6b1befa9cbfb920c5e869615a120e179d72e1ad85ce464e6faa165f2:
ordinary QA roles/expected403/retained100%/predecessor/PDF/globalCSP/public identity
PASS,0businesswrites. Root actual browser: both PDF routes via menu, certificate
1page+QR and evidence2pages visible, accessible text/help/refresh/mobile390 and
desktop1440/no horizontal overflow/noCSP or loadingfail PASS. Localworker200 and
bytes/hash match exact native artifact. Browser download file handoff NOT_VERIFIED
after15s event timeout; no button defect established. Full fresh learning-write,
token and paid-AI journeys remain PARTIAL, not full-product GO.

Actual immediate previous32/3f0f retained and fresh restricted-boundary verified;
extra31/572f and protected359/299 retained. Only successful obsolete30/d8ab and
exact staging pair removed under standing recovery rule; offhost recovery retained.
Postrelease free820864KiB, no more cleanup permitted under this packet. API29/source
32e1331d unchanged; DB174/threeworkers remain2026-10-02 baseline, not freshly proven
by frontend release. No tenant/progress/PIN/email/helper/access/landing/DNS/tier changes.

## Historical candidate34 packaging continuation — 2026-10-03

33/source4c2f52dc CI37109839905/native37109868895 PASS, published tag;
protected preflight stopped before mutation. Required1574876234bytes versus
733708KiB; even obsolete30 cleanup insufficient. No33 deploy/stage/cleanup.
34 excludes only incompatible optional GNU SWC/Skia .node files, preserving
musl/runtime/metadata/links and extracted smoke. Filtered archive validator PASS;
fresh34 exact gates/live PDF required. Current32/rollback31/30/359/299 unchanged.

## Historical client32 technical release / candidate33 gate — 2026-10-03

Frontend32/source3f0f120f1c5f5cd86af1c1e648272ad49a98e99c technically deployed;
CI37105674665/native37105704341 SUCCESS, protected execute digest
8672a50ac166a5756959701ae30dd5ecb55e0e8e4ce48ce18353b2a3c65f6e07.
Independent Test Runner C ordinary QA roles/403/retained100%/history/PDF and exact
document CSP PASS, report1912445daab780a31ef271f0a813f9dfa2cda881aec36346dcf4371837464086.
Root-only network execution; Release Runner local reconciliation PASS, not executor.
Current32/actualprevious31/extra30/protected359/299 retained; obsolete successful28
and exact staging pair removed with original offhost recovery and fresh plan/readback.
Actual PDF browser rendering remains blank; no new CSP error does not close UI gate.
Candidate33 canvas/Blob/local worker and audited dependencies awaits frozen full
web/CI/native/technical+visible product gates. Fresh learning-write/token/paid-AI
acceptance remains PARTIAL. API29/schema174/workers remain unchanged baseline.

## Historical Client32 candidate gate — 2026-10-03

Production31 remains technically deployed, not a full-feature acceptance PASS.
New ordinary QA admin/student read-only browser coverage completed across their
visible sidebar/help, zero-course state and student /admin denial. PDF preview
confirmed200application/pdf with parent frame-src blob violation. Candidate32
fix is restricted to two exact admin routes, preserves global security directives,
validates PDF MIME/magic bytes and cancels obsolete auto previews. Role-safe
navigation, refreshed student API/retry/stale-result guards and truthful help are
integrated. Focused14PDF/security tests and independent cheap source review PASS.
Required: frozen full regression, exact CI/native/tag/capacity/protected release,
visible production PDF rendering and independent retained-QA API readback.
No API/worker/DB/helper/DNS/key/plan changes; fresh learning-write/token/paid-AI
journeys remain separately unverified. This section is candidate evidence only.

## Daily learning release — 2026-09-30

### Historical workbench compatibility A — deployed OFF, 2026-10-02

Backend0.11.26 is deployed at exact source
`23630036e353b46d9fcf2870fe25cd08f76d5dff`, CI36972605875 all7 SUCCESS
(main3767PASS/2SKIP; unit2208PASS). Protected release36975605117 SUCCESS;
actual immutable image
`ghcr.io/kamillalmscrm/kamilya-api@sha256:5335396f9eb7b4d821d984ff2a94445540d492edd21ad7741d23e2b1298e2440`.
Independent public/private health and all four green API/worker containers match,
running/restarts0/workbench OFF. CT125 is independently0169,
EXPANDED_NOT_FINAL, plan FORCE RLS/four policies, bounded bootstrap definer
owner/EXECUTE controls and non-super/non-bypass runtime verified. Backend25
rollback image retained. Fresh signed restore0168 passed before rollout, disposable
DB/temp files absent. Candidate-retention and watchdog oneshots success/exit0,
timers active; watchdog keys updated to verified26/image, config backup retained.

At compatibility A acceptance, DEV API/worker/Vercel were exact26 on existing
free/hobby tiers; public Supabase DEV0169, QA verification with zero business writes, authenticated disabled404 and
actual Celery control/queues/concurrency checks PASS. This is compatibility A,
not final172/isolation/feature GO. No voice/LLM/STT dispatch or workbench scheduler.

Historical failed native26 attempt preserved:
REL-WORKBENCH-WEB-A-20261002 execute stopped before switching with
`command_failed:python.exe:no_stderr`; canonical status/inventory prove old
current/marker/running and no26 directory. New26 archive+manifest are staged.
Local original-artifact replay proved `sidecar_fields_invalid`: the generated
ninth literal workbench flag was incompatible with helper's exact eight fields.
Initially bounded local backward-compatible helper and pre-staging repair accepted
by root after independent Test Runner37PASS/19UnixSKIP/9subtests, Ruff4 and
artifact-digest checks. NOT INSTALLED; no native Unix/runtime repair claim.
Owner approved only replacement helper SHA256
`5db503fa835a6bbff18796a730c34ed96b8ca3a1836507b335fbc5b64b6e1060`, backup and
rollback, without doas/key changes. Canonical administrative Proxmox access is
BLOCKED at TLS: API SSLError; browser ERR_CERT_AUTHORITY_INVALID. No TLS bypass,
alternate account/route, guest mutation or helper installation attempted.

Owner then rejected the Proxmox path; root stopped it and restored unchanged host
helper source. Superseding frontend-only candidate27 preserves exact eight-field
manifest and requires separate exact six-key build-config evidence bound to
source/version/archive/manifest hashes with literal OFF. Each controller phase
downloads a fresh exact-run artifact rather than trusting a local cache. Root
RED2 then focused57PASS/20UnixSKIP/9subtests and Ruff3 PASS; independent local
Test Runner C1 independently57PASS/20UnixSKIP/9subtests/Ruff/diff/hashes, root
ACCEPTED_LOCAL_ONLY after full managed report/results review (3f7dd667/53cc8371).
Cheap independent correction review has no remaining finding. Exact27
`30693e45e1338772bf09577461e3f7615d38a73b`, CI36980494688 all7 SUCCESS and
native build36980536610 SUCCESS; tag/release v0.11.27 published. Canonical bridge
preflight READY, separately reviewed execute RELEASE_OK. Independent current,
marker and public `/healthz` exact30693, running true/Nginx2; `/login` renders.
Artifact11215307427 archive SHA256
`dd91cd9bac6e511c5988c03154db3ff779eae7f78f801f7978326f3064e9766f`,
strict manifest `180f35b0ac7077f097f230a695bb11e8615c8cfc3ba8133f448d911635563776`,
build-config `4ecada5ee0673508ca11691b47cfddb409bb111daca1c61246a3b3abb5bce62e`
binds literal workbench OFF. Installed helper unchanged; no Proxmox or privilege
change. Actual previous successful frontend/rollback is25/3d127. Backend and DEV
remain compatible26/OFF. Root actual browser compatibility smoke now PASS: normal
existing synthetic methodologist login, retained completed100% occurrence and
active existing certificate persist after full reload; direct OFF workbench route
returns dashboard. No business writes, mail, AI, reset or new attempts. Managed
`artifacts/local_acceptance/workbench-A27-root-live-compatibility.json`
SHA256 `1efe1be557fb8825f587fb4c11d8ff4f173ebde69888d5b77df141f6d5e16e03`;
this is root browser evidence, not independent Test Runner browser execution.
Separate new-workbench activation/preview/confirm acceptance remains required;
no final172/feature GO is claimed by compatibility smoke.

Owner-approved obsolete frontend23/36826 exact tree and staging pair were removed
with verified off-host recovery. Owner explicitly superseded the conditional24
cleanup to successful27 and actual rollback25, then requested a standing rule for
identical bounded frontend cleanup. Exact24/1e10 tree and matching staging pair
removed through fresh digest-bound cleanup; recovery archive/manifest retained
off-host, hashes `a750ec25...` / `6b6fedc1...`. Independent current27/rollback25,
extra359/299 preserved; obsolete24/pair absent; free1463744KiB (was735452KiB).
Managed `artifacts/release_preflight/workbench-A27-cleanup24-readback.json`
SHA256 `8c745bd804985b25393afb384cd10f6bebc19c6d41405b9d518efba70b653df2`.
Historical release packet remains unchanged; newer exact approval governs this
maintenance only. Standing authorization is owned by
[`ct137-native-frontend-deploy.md`](runbooks/ct137-native-frontend-deploy.md), not
API/DB/tenant/landing/DNS/tier maintenance. Full activation and live bounded
workbench acceptance remain incomplete.

### Historical frontend31 — technical release passed, final client acceptance PARTIAL

Immutable31/source572f0d9569dfbdce8dc662d5fc6bcf4a52f234a3;
CI37099443141/native37099447416 SUCCESS; protected REL-CLIENT-WEB31-B-20261003
RELEASE_OK, independent public health body/header exact. Previous30/d8ab25d6,
extra rollback28/64c8bfeb and359d7cda/299481ec retained. Only successful obsolete27
and exact staging pair removed after exact artifact capacity failure; offhost
original archive/manifest/build-config/historical receipt verified and retained.
API29/source32e1331d unchanged, no fresh privateworker/DB proof inferred.
Test Runner831web/9Node/141focusedPython/2244DB-free unit gates PASS with
hash-linked C/D doc-only reuse; original7da failedCI/journal contract preserved.
Root mobile wizard retest: blank/whitespace guards, valid Next without premature
native submit, keyboard containment, Cancel focus and RU/KK/EN titles PASS.
Natural-expiry31 SPA operation refresh PASS at06:01Z after16minutes, visible
summary time advanced/no alert/no reload/login/token manipulation; no operations
mutation. Publication is not full per-screen/all-role acceptance.
Two exact new owner-approved ordinary QA actors
created, random credentials only primary.env; existing11users/course enrollments
unchanged, no mail/PIN reset/plan change. Test Runner E independently verified
ordinary actor IDs/roles/tenant and expected denials, retained100/history/PDF,
public identities,0business writes. Role browser/token/paid-AI gaps remain open.

### Historical frontend30 — technical release passed, live follow-up defects

Source d8ab25d6940eee4d388f3e32c820eb5ee57b169b, tag/Release v0.11.30;
CI37095250011 all7 SUCCESS, native37095272118 SUCCESS, workbench ON.
Frozen Test Runner C825web/139files,9Node,141Python/2platformSKIP/9subtests,
lint/typecheck/67page build, quality-baseline/Poetry/version/diff PASS. Root
protected bridge RELEASE_OK; Release Runner local technical reconciliation only,
external executor unavailable. Public health body/header match at04:34:32Z.
Exact obsolete25 and its two staging duplicates removed under standing rule;
verified offhost original recovery retained. Current30, previous28 and protected
27/359d7cda/299481ec preserved at execution. API public identity29/source32e1331d
unchanged; no fresh private worker/DB readback by this frontend release.

Live acceptance found premature native required-field validation after valid
tenant-wizard Next. No Create/account/POST attempted. Candidate31 cancels default
before changing step and separates Next/Create DOM identity. Fresh full gates
and native live retest required.31 also needs the missed operations rawfetch
consumer repair (31A STOPPED). Overview
recovered same natural-expiry session without reload; revisiting operations then
loaded.31 preserves v1 paths/preview/confirmation bodies through canonical api.
Full all-role/write/token/external-AI acceptance
is NOT complete; exact gaps and per-screen observations are in
plans/2026-10-03_production-client-acceptance.md. No new resources, billing,
access, tenant or voice/LLM execution. Published30 evidence remains immutable.

### Backend baseline — production29/0174 accepted2026-10-02

Immutable29 source/tag/Release: `32e1331d9b24621de71213ba1150375a261b0464`.
MasterCI37029874084 and devCI37030568443 all7SUCCESS; fullCI3804PASS/2SKIP,
PG17 isolation42PASS. Test Runner local2244unit/20schema-routing/QA selector8
accepted; Release Runner local packet review accepted. External execution is
ROOT_EXECUTOR_ONLY, not independently executed by the runners.
Actual public DEV173->174/catalog/RLS/owner-lock and API/worker/Vercel29 PASS:
dep-davtag7lk1mc73cfqvr0, dep-davtbiqjnfac73d391o0,
dpl_9et2FGR1nfrFWwKLWc54ENdU59ep. Existing Free/Hobby unchanged; workercontrol,
permanent QA and browser enabled workbench PASS; no QA recreation.
Managed DEV final proof bf93a2e4a378cfa86aee5cb606b584b24bbf4cf2346437f35b22644c63c92441.

Fresh signed restore173 PASS. Protected37032048857 build SUCCESS, image
`sha256:96a1bc2c312bab8bb7d70c261642678f37ed771bb22cf9b036c9a7cd461292e2`,
not automatic CI digest6d4e4f93. Original attempt stopped safely at900s
dockerpull, before migration/switch; original stop/recovery proof
c9c3eda8952eddf26ccfcf6cab3669bd1f54567376c9ae99bd62c10b19297c46 is preserved.
Root verified Docker29 containerd content store and exact candidate layer, then
aborted only its stale108003328-byte incomplete ingest with no open writer.
Committed98 blobs, current/rollback images and old runtime remained unchanged.
One90s cache pull still timed out; a subsequent in-flight observational pull
resumed the partial and completed in10.006s. All12 layer SHA256 values, immutable
digest, linux/amd64 and embedded29 version verified. Original transfer cause is
NOT_VERIFIED; post-cancellation zero-growth is not proof of an active stall.
No daemon restart/upgrade, broad prune, credential/route bypass or installed
900s timeout increase occurred.

Original protected workflow37032048857 failed-job rerun attempt2 SUCCESS,
job110957703531, deployment6814632272. Same manifest artifact11237274545/hash
2a2976cf376e046c85b1ad533ddd481a9180b3f5f7d87363f5c52cab2402457a reused;
no candidate rebuild. Fresh signed restore173: RPO43s/RTO19s, temporary DB/files
absent. Independent production32/version29/green/96, API+3workers ON/running/
restarts0, public/private health and CT1250174 owner-lock/RLS/ACL/invitation
catalog checks PASS. Actual worker ping/queues/tasks/concurrency2 PASS, no task
dispatch. Rollback28/a395 retained; watchdog verified29/96, backup/retention/
watchdog timers active, release lock absent. Final disk62%, free11977468KiB.
Nativefrontend28/source64 public health and live UI match; intentionally unchanged.

Root live browser normal methodologist login, existing receipt reload,
desktop/mobile390 and normal student course/lesson access PASS. Test Runner
WB174-CLOSEOUT-PACED-20261002 independently executed exact API negatives/replay:
created1/skipped1/no duplicate, foreign GET+confirm404, student403, prior deadline
preserved/no notifications. Two earlier429 attempts preserved; harness corrected
to13s between distinct normal logins, not a limiter or credential change.
Normal API cleanup B then A returned204 and fresh404; independent CT125 read-only
absence across10 related tables PASS. Permanent retained QA before AND after:
completed100%, predecessor history and existing PDF certificate PASS, zero
business mutations. No owner tenant DML, new QA tenant, mail/AI/voice/STT/LLM,
billing/DNS/Proxmox/landing or frontend mutation.

Managed root runtime/cleanup/browser disposition:
artifacts/local_acceptance/workbench174-production-final-root.json SHA256
27de3aed8b41a1d254fe81f76af2fc81f477e10b2d9512fe18353e7e2c58edd4.
Test Runner managed results21f1d4bbe4ed941440bb76a11d70fc372e78c55f0dbbddcd40ead004fc208805
accepted after actual command and both artifact/receipt reviews. Persistent
Release Runner reviewed exact manifest/readback coherence LOCAL_ONLY; root owns
deployment/browser/cleanup. This closes the bounded text-workbench release,
not the future LLM/voice slices or commercial-tenant admission gate.

### Historical workbench28/64 — production0173/ON; cleanup blocked

Actual root execution2026-10-02: source64c8bfebf44a296281d0db3202deaa44bea36e84,
CI37011061920 all7SUCCESS; tagv0.11.28/GitHub Release published. DEV public173,
API dep-davr09jncjis73feauqg/worker dep-davr1eid0e5s73927en0 LIVE;
Vercel dpl_8FP4VEPgak9Zuz3duzgubP5NM5eo READY; normal DEV cleanup/readback PASS,
permanent QA unchanged. Production protected37015602293 SUCCESS, backend28 image
a395295dc4b8d027258bef0b67aac0ced9227bd8fd0b8efad20b4582a6526d0f;
API/3workers exact64/running/zero restarts, schema173 and all flags ON.
Native build37012329022/artifact11228372929 -> bridge RELEASE_OK current/marker64,
ON build-config, public/private health PASS; no frontend cleanup performed.
Timers/watchdog exact64/a395 active; workers actual ping/queues/tasks/concurrency PASS.

Root actual browser desktop/mobile390 preview/reload/explicit-confirm/receipt/
replay/student dashboard/course PASS: created1/skipped1, prior deadline intact,
no duplicate, foreign404/student403, no notification/voice/STT/LLM. Managed
workbench28-production-live-before-cleanup-root.json 7fc74455 preserves the live
proof as PASS_BEFORE_CLEANUP, not final GO. Both owned synthetic tenants retained:
normal B cleanup500/ProgrammingError, first reminder helper rejects correctslug.
Read-only catalog/EXPLAIN proves non-bypass owner SELECT visible1 but FOR UPDATE
constantfalse due missing owner UPDATE policy; no manual tenant DML/retry.

Candidate29/0174 owner-only lock repair prepared; actual isolated non-bypass DEV
10checks PASS, rows unchanged, schema/temporaryrole/membership absent, public
neutral. Exact29 CI/DEV public174/production174/API cleanup/retained-QA-after are
still required. Production acceptance remains NO_GO until cleanup closes.
Frontend28 is retained for this backend-only repair; rollback app28 on174,
without schema downgrade. Details: releases/v0.11.29.md and owner-lock addendum.

### Historical workbench B candidate0.11.28 — DEV0172/ON, cleanup repair pending

Exact DEV source `eb427100a53e96f45888203f6b46e8e9c24801a3`:
master CI36999146155/dev CI36999932574 all7 SUCCESS. Existing API
dep-davp6167bikc73eu4a50/worker dep-davp74favr4c73ctej10 LIVE and frontend
dpl_8iENc75qtgHhRyVQriUYCHQcMCYM READY; literal three flags ON/Free-Hobby.
Root actual browser preview/reload/confirm/reload-receipt PASS, created1/skipped1,
prior enrollment/deadline preserved, repeated confirm exact same receipt/no
duplicate, foreign GET/confirm404 and student403, mobile390 no overflow and
student dashboard assignment/date PASS. No notification/LLM/STT/voice sent.
Owned B tenant API204/fresh404; owned populated A cleanup500 reproduced
fk_enrollments_content_release_id, runtime child DELETE ACL all denied/FORCE RLS.
Original root evidence410deac8 is NOT_READY_CLEANUP_BLOCKED; no production action.

New accepted purge release addendum precedes additive0173 and DEV packetV3.
Migration helper deletes only exact tenant's three enrollment-access children,
requires superadmin/tenant/slug, rejects protected/claimed targets; direct DELETE
remains denied. Service enrollment dependencies precede immutable release purge;
failure rolls back and returns finite tenant_delete_failed. No ad-hoc owner data
recovery, role expansion or weakened immutable guards. Root2231 unit PASS,
97 focused release/admin contracts PASS, quality1010/2200 PASS. Actual isolated
Supabase DEV proof12 PASS at12:22:18Z: helper owner/ACL, negatives, rollback,
sentinel, downgrade/upgrade, exact schema absence and public catalog/ACL neutrality.
Managed root proof5e2ccc9d; full arbitrary tenant lifecycle NOT_VERIFIED.
Public DEV remains0172; A fixture retained pending normal API cleanup after exact
new-source173 release. Independent source review only, local Test Runner/new CI,
permanent QA after cleanup and actual DEV173 acceptance still required.
Persistent Test Runner independently2231unit/67controller/1collect-only/quality/
scopedRuff PASS in187092ms; root full reports+actualcommands accepted LOCAL_ONLY
(07b698a4/041f6be8), ROOT-C1 preserves scope-selection metadata correction.
Production remains API26/169/OFF + frontend27/OFF. Protected B now169->173 with
fresh signed backup/restore, compatible A26/OFF rollback and exact enabled native
artifact plus complete live acceptance; no product/production GO yet.

Candidate08faf8db masterCI37007566259 FAILED populated integration (349PASS/2SKIP,
six otherjobsSUCCESS): normal DELETE204, then cached pre-purge Tenant returned by
the shared test session's GET. Fixture correction expires identity map BEFORE
fresh absence GET, matching existing lifecycle test.1RED->GREEN/focused24PASS;
no runtime helper/service/ACL change. Replacement exactCI PostgreSQL proof required;
public DEV173, new provider rollouts and production remain unmodified.

Replacement6fb87c3b CI37009048414 confirmed DELETE204/freshGET404, then failed
direct lms_app SELECT of protected notification outbox (349PASS/2SKIP/1FAIL,
six otherjobsSUCCESS). TEST-INFRA-007 correction uses existing bounded adapter
pending-before/empty-after; enrollment RESTRICT FK retains physical deletion
proof. Guard1RED->GREEN/focused25PASS. No runtime/ACL/owner-role workaround;
replacement exact PostgreSQL CI still required before DEV173/provider/prod work.

### Historical B preparation0.11.28 — DEV0172/OFF before activation

Root canonical public schema contract gate applied DEV0169->0172 after accepted
immutable A26 compatibility receipt1c40b2ab and isolated tenants20 proof6f887f52.
Fresh exact revision172/project-hash readback PASS. First permanent QA verify
stopped at cold-start GET/health ReadTimeout before login/business reads; canonical
read-only provider reconciliation passed exact26 API/worker/Vercel, CI36973166662,
Free/Hobby and all public health. One QA retry PASS at10:35:03Z, unchanged two
users/two courses/two assignments and zero business mutations; auth audit only.
Fresh authenticated disabled404, all three literalOFF flags PASS at10:40:14Z.
Actual isolated worker control PASS at10:40:41Z: one DB1 consumer, queues
ai/documents/maintenance, concurrency1, registered required tasks, pools3+1/2+0;
no task submitted. Public read-only neighbor catalog metadata PASS: all12 tables
FORCE RLS, non-bypass runtime, no unscoped pending-invitation policy, no business
rows/DDL. This does not prove full neighbor equivalence or an enabled live flow.
Managed `artifacts/release_preflight/workbench-B-dev172-compatibility-readback.json`
SHA256 `3ba51bc43ae36315fc73149b2d4950916d1ec5df13a685f32b8f5af3ba6d0fc4`;
first migration/QA-stop dispositionb18e1547 retained.

Candidate28 adds versioned typed flag binding for native build/packet/controller
and the existing DEV configuration prepare seam; navigation remains frozen at
the previously independently accepted766-tests delta. Root new contract RED6/17
and DEV RED17/18 precede implementation; root integrated129PASS/2UnixSKIP/9subtests,
Ruff6 and unchanged Python baseline1010/2200 PASS. Cheap independent review
corrections (V2 missing flag and configuration provenance; provider-contract gate
before flag inventory) accepted. Persistent Test Runner frozen local acceptance
WB-ACTIVATION-LOCAL-20261002-01 independently149PASS/2UnixSKIP/9subtests,
Ruff6/quality/version-release/diff PASS. Root read full reports and actual execution
turn; C1 adds exact commands/hashes and preserves original failure/result history.
Root accepts LOCAL_ONLY; reportcf4d6e93/resultsbb0cafaa/supplement394f21fb,
managed root decisiond3bd39be. Source/runtime remain separate gates.
Final staging included both new test files and exposed two extra EOF blank lines;
root removed only those lines, preserving the original runner evidence. Updated
two-file49PASS/Ruff/cached-diff PASS; tenant gate335queries/zero violations.
Managed format-only delta receiptc7986c3a binds both before/after hashes.
Graph AST update shrink guard refused22247 vs existing23876 nodes; existing index
preserved, no force/upgrade, new seams checked directly in source/tests.

PRODUCTION UNCHANGED: API26/schema169/OFF and frontend27/OFF. No production
migration/deploy/flag/resource/billing action in this B step. Enabled exact28 DEV,
browser preview/confirm/replay, protected production169->172 with compatible A26
rollback and final live acceptance remain mandatory before feature GO.

### Previous production runtime0.11.25 — accepted mobile/session/completion closeout

Exact source/runtime `3d1276443ad8735a5c0bf3dd029be5768c46ca6a` /0.11.25,
published immutable tag/Release. Narrow native course outline now sits above the
lesson; desktop sidebar retained. AI settings immediate Save/token replacement
race repaired without changing keys or generating AI requests. SESSION_V1 exact
bounded-student reload and remaining TTL unchanged. No migration; schema0168.

Persistent Test & Evidence Runner corrected full web132files/747tests,
lint/typecheck/build/version PASS; first failed744/745 run preserved. Controlled
RED/GREEN lifecycle regressions7/7, isolation27/27 and mobile player11/11 PASS.
API implementation unchanged from accepted24 baseline:2013PASS/15expectedDBskips,
Ruff1010/Mypy2200 and canonical Supabase assignment32/32 evidence retained.
DEV CI36833268224/master36834762406 all7SUCCESS. Native36835180041 exact head/source,
artifact11149190938/archive SHA256
`988a3e3e486016f3afab88bb2c4130dd192dab2c83007704e2f1c7627386f70b`.
Preliminary native run with old workflow-head SHA excluded, not substituted.

DEV controller RELEASE_OK: Vercel `dpl_GdNQ1Aaxn6JCbNVF4UV87ZXtUV8f`
READY/hobby; Render API `dep-dav16k8jo6nc73f1lu20` and worker
`dep-dav17ifpn0mc739kpvng` LIVE/free, exact25. Permanent QA before/after
browser verify PASS, zero business mutations, retained attempts; actual390px
course layout GREEN. Stand was not deleted/recreated. Generic tenant purge
recurrence remains OPEN (TENANT-PURGE-004), exact disposable recovery only.

Protected36835359946 SUCCESS; actual immutable API image
`ghcr.io/kamillalmscrm/kamilya-api@sha256:fcb47c549dcf1e4447652a30059fdfde94815ee936489616ebef270371b2879b`.
Root independent public/private API and3blueworkers exactSHA/image, running,
restarts0, bounded last10min error0. CT137 canonical RELEASE_OK, healthy
public/current/marker/Nginx exact3d127. Actual configured frontend rollback
`1e10d9acda443f57fd2714011e1398d5e2e06e1f` /0.11.24 (not technical
JSON's old preflight368 snapshot); backend rollback318103e6/image24 retained,
additionalcc4646/image23 retained. Fresh encrypted verified CT125 backup,
no migration and no new restore drill.

Root live learner full flow on24: exact retained synthetic tenant/course,
normal reassignment creates9118bc66-7a3e-42c5-ac5b-e78939855856; predecessor
da07381b remains superseded/history0%, notification attempts0. Personal PIN after
methodologist cookie -> student-only -> full reload same learner PASS. Five
lessons/five first quizzes/25answers100%; normal completion07:34:27.903445Z.
On25 reload retains same student/completed100%, no second attempt or reassignment.
Certificate219dfbc5-7f48-4402-8ad7-87e28a02e9ba / KML-2026-CE0901368E29
active/public verification PASS. Actual learner PDF200/50603bytes, three rendered
pages all visually inspected. Certificate PDF200/46687bytes. Browser adapter
download-event timeout is tooling-only; scoped actual PDF response/body verified.
Actual production mobile390px: client/scroll/main390, headings326px, outline above;
desktop requested1280/client1270, scroll1270 and sidebar restored. Overrides reset.
Methodologist preview0/5 is not a reset of the completed learner occurrence.
Training-log focused synthetic card completed100%, active certificate confirmed.

Test Runner final independent25 API reconciliation PASS exactSHA/role/tenant,
completed100%, predecessor retained, notification0, PDF/public certificate valid.
Root browser evidence explicitly reviewed as ROOT_EXECUTOR, not runner execution.
Release Runner local canonical handoff exit0 / READY FOR ROOT REVIEW; root final
reference review accepted technical, product and operational proofs. Its outbound
EXECUTOR_ACCESS limitation is respected;
root executed canonical protected controllers, no alternative path or gate bypass.

Owner-approved CAP-VM126-20261001 removed exactly23 unused local API image copies
after23/23 registry matching-digest recovery checks. Current25/rollback24/extra23
preserved; all containers/release state unchanged; exclusive owned lease released.
Disk90% ->57%, available13,682,664KiB after monitoring. Watchdog expected actual25
SHA/image reconciled with verified existing backup; oneshot success/exit0,
timeractive, thresholds unchanged. Independent bounded observability PASS.
Frontend obsolete0.11.20c239/0.11.22 1af and matching staging pairs already removed
with hash-verified off-host recovery; retained3d/1e/368/359/299. CT137 free888528KiB
exceeds current reserve, not enough for another identical release without preflight.

Bounded release/product acceptance PASS. Primary clean fast-forward sync is required
after the documentation-only closeout commit; runtime/tag remain3d127, not docs HEAD.
OTP/signed-scan legal confirmation, mail/reminder delivery, AI jobs and a fresh
restore drill are not claimed by this acceptance. No customer, billing, DNS or
landing changes. First commercial-tenant/KZ DB-storage gate above remains separate.

### Previous production runtime0.11.23 — accepted quiz guard baseline

Exact source/runtime `36826eda76844188b230d22c57935f51e7a130fd` /0.11.23;
published immutable tag and GitHub Release. Root reproduced RED before repair.
Exhausted or unavailable attempt history now blocks answer selection, navigation,
submit, timed submit and retry; confirmed results survive refresh failure.
Backend attempt limits, deadlines and fixture attempt counts are unchanged.

Persistent Test & Evidence Runner (gpt-5.6-luna/medium) independently verified
9quiz and16assignment cases, lint/typecheck and66-page build. Its interrupted
first full run is NOT accepted as a full-suite pass. After root's exact-count
async wait correction, second full run131files/742tests PASS, lint/typecheck PASS.
Release contract191unique entries and version/Poetry lock PASS. Exact DEV
CI36803962465 and master CI36804107063 all7 SUCCESS; native36804192290 SUCCESS,
artifact11137041709, archive SHA256
`5ed41029460808dd51a1c34c226af1ab8041e4357456250488a7a3ecdd75f89b`.

DEV canonical controller RELEASE_OK: Vercel
`dpl_BEiFJ3R2SU1rdxPCLzEtLqkzFbkE` READY, API
`dep-daus0pp7lnhs739nenn0` and worker `dep-daus1l3ncjis7383s6v0` LIVE,
same exactSHA, existing hobby/free plans unchanged. Test Runner live learner
acceptance PASS: exhausted2/2 alert, controls disabled and safe course return,
desktop/mobile; remaining1/2 client-only selection works, finish never clicked,
reload clears selection without consuming a try. Console0. Root before/after
permanent QA verify PASS at02:11:37Z/02:15:02Z; IDs/attempts unchanged, no
bootstrap/reset/delete. Root independently reloaded and visually verified
`dev-live/root-exhausted-desktop.png` on the new runtime.

Protected production workflow36805040867 SUCCESS. Actual image
`ghcr.io/kamillalmscrm/kamilya-api@sha256:cc4646aad09f09ef951c70f4c818b731f5ff3f61c78e87cd2ecdd3c9d73de5d3`.
Independent public/private API/state/API+3blueworkers exact SHA/image, running,
restarts0. Sole native controller RELEASE_OK: CT137 current/marker/Nginx/public
healthz exactSHA, login/APIhealth200. CT125 revision0168 and fresh encrypted
verified backup PASS; readiness script was rerun unchanged with300s timeout
after the default30s timed out, reusing the already-created backup. No migration
or fresh restore drill. Watchdog exact expectedSHA/image reconciled with backup;
oneshot exit0, timer active. Independent last10m/up to500lines per service:
ERROR/CRITICAL/FATAL/traceback0; rollback image present, release lock absent.

Production Test Runner bounded browser PASS: methodologist exact retained
synthetic tenant, dashboard failed/exhausted0, focus1of5, show-all5/completed2/
in-progress0, actual navigation links; reminder histories accurately show empty
or pre-existing sent state without sending. Console0. Desktop internal table
scroll; mobile390x844 doc/body380, no page overflow, lower forms inside page;
viewport restored. Root independently reloaded the focused production page and
saved/visually inspected desktop/mobile screenshots. Root GET-only API smoke
PASS before02:31:47Z and after02:34:56Z: list/summary/CSV matched, own1/foreign0,
no-auth401/invalid422, notification counters unchanged/business mutations0.

Persistent Release Runner (gpt-5.6-luna/medium) validated prepared packets and
locally reconciled exact technical+separate product acceptance through the bridge:
READY FOR ROOT REVIEW. Its outbound socket restriction is EXECUTOR_ACCESS,
not a token failure. Root executed the same digest-bound canonical controllers
in its authorized network-enabled executor; the worker did not deploy or
independently observe providers. Root accepts this bounded release evidence.

Previous backend0.11.22/imagefdc6 retained; frontend previous1af72b19 and
configured rollbackc239de80, extra359d7cda and unrelated299/staging retained.
Post-release CT137 free888660KiB exceeds current512MiB reserve but is below the
next identical build's conservative1.39GB requirement: fresh exact recoverable
capacity plan is required before another native release. No extra pruning,
billing/DNS change, customer writes, mail or AI. Permanent stands retained.

Owner subsequently approved one access reissue for synthetic enrollment
da07381b-9346-4c34-a28e-376cb2b1c111. Root performed it once and observed normal
PIN entry as student, exact tenant/course and initial lesson,0of5progress. No
quiz/lesson/course completion, mail or AI command. Credentials were not persisted.
Extended learner acceptance is PARTIAL: Test Runner's task-scoped browser could
not see root tab4 (BLOCKED); root full reload restored the old methodologist
refresh context, NOT the assignment learner. ADR0022 defines a memory-only
assignment session without refresh; AUTH-NAV-001 already documents this boundary.
The packet's persistence expectation was a HARNESS_FAILURE/contract mismatch,
not proof of a new quiz-guard or cross-tenant defect. No second rotation, token
storage or auth-policy change. Independent worker browser, mobile learner and
durable reload remain NOT VERIFIED/NOT READY. Root requests a separate decision
before changing restricted assignment-session continuity. Exhausted/nonzero
production assessment, worker business/mail task and fresh restore drill remain
NOT VERIFIED. This is
bounded release GO, not full learner, mail or first-commercial-tenant sign-off.
Evidence: `.release-evidence/REL-QUIZ-ATTEMPT-GUARD-20261001/` and native
`.release-evidence/REL-QUIZ-ATTEMPT-GUARD-PROD-20261001/execute.json`;
append-only Test Runner entries in `docs/testing/TEST_RUN_LEDGER.md`.

### Historical production runtime0.11.22 — bounded API and responsive acceptance GO

Exact production release `0.11.22` / `1af72b19999363885995f5e067fbf05b6b894f14`.
CI36748097801 all7 SUCCESS: backend3499PASS/2SKIP, coverage74.44%, no-DB1946PASS,
RLS42PASS, dependency audit with no known vulnerabilities. Native build36748175697
and artifact11114020032 SUCCESS. Protected backend36749221904 SUCCESS; immutable
image `ghcr.io/kamillalmscrm/kamilya-api@sha256:fdc6cfc63d3b6734adefdf4c7ee43c0396fed4398cbe63ed19800ad2b12ac190`.
The release contract has190unique entries PASS. PyJWT2.15.1 and urllib32.8.0 are
current; focused auth/security suite40PASS and web functional suite738PASS. JWT/auth
policy is unchanged.

Independent VM126 readback confirms public/private API and all3workers on the
exact SHA/image, running with0restarts; previous c239de80/image26e46c7a retained.
Native sole-controller `frontend-execute.json` is RELEASE_OK; CT137 current,
marker and Nginx, plus public healthz body/header, match the same SHA. Rollback
359d7cda retained. CT125 revision0168 and fresh encrypted verified backup PASS;
no migration or fresh restore drill claimed. Watchdog expected release/image
reconciled against the backup; oneshot exit0 and timer active. No pruning occurred
within that release; the separately approved maintenance below supersedes this.

Production GET-only synthetic methodologist smoke PASS for retained tenant
83552ce6-8058-4561-abe3-cfbda14e030a: failed/exhausted0; list, summary and CSV
agree; own enrollment1, foreign0, unauthenticated401, invalid422; notification
counters unchanged and no business writes. At390x844, document/body width380;
visually inspected `prod-assignments-mobile-green.jpg` and
`prod-recurring-mobile-green.jpg` show lower repeat forms and selects within the
viewport and internal table horizontal scrolling. At1440x1000, document/body
width1430, selected course and1of5 focused synthetic row verified. Browser
business click chain PASS: dashboard0exhausted -> matching journal
`assessment_status=exhausted` (0 rows) -> actual return-to-dashboard link ->
0failed -> matching failed journal (0 rows) -> actual first “Open assignment
operations” link -> exact course `67d782f2-0478-4555-9c19-99d4bc071789` and
enrollment `da07381b-9346-4c34-a28e-376cb2b1c111`, selected course and focused
1of5 row. The separate-operations note and synthetic tenant were visible.
Console errors0. No command buttons clicked and no business writes.

Independent post-release last10m/500line API+3greenworker scan found0 ERROR,
CRITICAL, FATAL or traceback events; restarts0. Watchdog actual config SHA/image
matched expected values, retained config backup, oneshot success/exit0 and timer
active. Repeated GET-only API smoke at17:21:08Z PASS; notification counters
unchanged and business writes0. VM126 lock absent and rollback image present.

Status is GO for this bounded API/mobile acceptance. Production nonzero assessment,
learner browser, and real maintenance/mail task remain NOT VERIFIED; worker health
does not prove a business task. QA and production browser viewports reset;
desktop/mobile and lower-form screenshots visually inspected. Evidence:
`.release-evidence/REL-DAILY-MOBILE-PROD-20260930-1AF72B19/`.
CT137 had888784KiB free immediately after that release. The separately approved
maintenance below supersedes that historical capacity snapshot. Every future
native release must still pass its exact artifact-derived capacity gate; no
automatic pruning or plan change is implied.

### Scoped CT137 capacity maintenance — 2026-10-01

Owner explicitly approved removal only of obsolete frontend0.11.18 /
`e15dc8dd8a0d93a451fbf32bc5a453fc28b08687` and its matching staged archive/manifest.
The canonical cleanup wrapper returned `CLEANUP_OK`; independently verified
off-host recovery remains under `.release-evidence/MAINT-CT137-CAPACITY-20261001/`.
Recovery archive SHA256 `f34aabe2b387ec4de3c80e5a107bd22f276fa5f0af64057549fc428a01111b78`;
SHA-scoped manifest `725acb47c245cddef06a354238442c354f31d4b1f9fca3a7f82f8141dd303ad4`.
Current1af72b19, actual previousc239de80, extra rollback359d7cda and unrelated299
were retained. API/workers, database, landing, tenants, DNS and plans did not change.
Free space after cleanup1617028KiB, reclaimed728280KiB. The helper validated its
root-owned cleanup receipt; a separate direct receipt readback is NOT VERIFIED.
No further deletion is authorized by this result.

### Live browser continuation — 2026-10-01: learner acceptance NOT READY

Root executed this continuation; neither persistent Runner owned its ledger.
Production API identity remained `1af72b19999363885995f5e067fbf05b6b894f14` /
0.11.22 / kz-production. Retained synthetic methodologist browser PASS:
dashboard -> exact enrollment journal -> assignment operations, selected course,
focused1of5; show-all5, completed filter2, in-progress empty0; exhausted/failed
dashboard links each reach the matching empty journal. Reminder-history loading
ends in the truthful empty state without sending mail. At390x844, settled body
and document widths380, table scroll remains internal and reaches action buttons;
lower recurring forms were visually inspected. Console errors0. GET-only API
smoke PASS before00:03:49Z and after00:11:36Z: own1/foreign0, no-auth401,
invalid422, list/summary/CSV matched, notification counters unchanged.

The permanent DEV stand independently verified before00:07:21Z and
after00:11:52Z on `de37faba938f0dc660fb7de7010d7710d7e9a160` /0.11.18,
NOT the production0.11.22 runtime. Browser failed2/exhausted1 matched dashboard
and journal; learner normal login,7October deadline, manual assignment reason,
actual course/lesson launch and remaining1of2 attempt display PASS. No answer was
submitted. The exhausted2of2 quiz still allowed selecting an answer and enabled
"Завершить тест": reproducible UI FAIL. The current source computes `canAttempt`
but applies it only to retry after a result, not initial question/submit controls.
Backend source has an attempt-count guard; a third submission was NOT RUN, so no
live backend bypass is claimed. Client-only selection was cleared. All retained
fixture identities and attempt IDs remained unchanged; no bootstrap/reset/delete.

Browser CSV download did not return an observable download event within30s;
file receipt is NOT VERIFIED (harness timeout, not an established product defect).
Production learner login remains NOT VERIFIED pending exact owner approval for
reissuing access on synthetic enrollment `da07381b-9346-4c34-a28e-376cb2b1c111`;
no access was issued. No production commands, mail, AI generation, deployments,
provider changes or customer-data writes occurred. Earlier bounded production GO
is unchanged, but full learner acceptance is NOT READY until the UI defect is
repaired and the original live reproduction is rerun. Evidence remains under
`.release-evidence/REL-DAILY-MOBILE-PROD-20260930-1AF72B19/live-20261001-*`.

### Historical stopped source release 0.11.21 and bounded 0.11.22 repair

0.11.21 `ea1a8ad50bc3a50481e4eab3bee40613a2c921df` was source-published,
NOT deployed: CI36746148434 failed the refreshed PyJWT2.14.0 audit
(CVE-2026-101918, reported fix2.15.0) and the release contract's duplicate journal
ID. Native36746472002 SUCCESS does not override failed CI. The fix pins PyJWT2.15.1
across all three surfaces and uses a generated lock; JWT/auth policy is unchanged.
Malformed signed NumericDate inputs that raised TypeError on2.14 return401 before
DB on2.15.1. Nested payload controls also pass, but already returned401 on2.14 and
are not a reproduction of the original CVE. RELEASE-007 is unique; published
0.11.21 is immutable and must never be retagged.

### Historical production runtime 0.11.20 and prior candidate notes

The following 0.11.20 and earlier sections preserve their historical evidence;
their prior “current” status and pending-release statements are superseded above.

Fresh owner request authorized all bounded release repairs and production rollout.
Exact `c239de80d7f9d292492fde20601381cdbe6a334f` /0.11.20 was production-deployed.
CI36738812896 all7 SUCCESS: backend3488PASS/2SKIP, coverage74.44%, RLS42PASS,
blocking dependency audit no known vulnerabilities. urllib3 was2.8.0 on all three
pin surfaces; focused local16PASS. Native build36738991107 SUCCESS, artifact11109147129.
Protected backend36740593404 attempt2 SUCCESS; first attempt stopped before any
runtime mutation on a task-created empty lock (RELEASE-007), independently
reconciled and narrowly cleaned. Same image/artifact retained; no rebuild/bypass.

Independent public/private API, state and all4 blue services read back exact
c239de80, environment kz-production, running/restarts0, immutable image
`ghcr.io/kamillalmscrm/kamilya-api@sha256:26e46c7a5b12edba3279785bfa6cef7942eea08199208165dcbe2efeda6d976a`.
Native controller RELEASE_OK; CT137 current/marker/Nginx, public healthz body/header
exact c239de80. Previous backend e15dc8dd/image18e39b30 retained; native retained
rollback359d7cda, previous e15dc8dd also present. CT125 revision0168 and fresh
encrypted verified backup PASS; no migration/fresh restore drill claimed.
Actual watchdog EnvironmentFile ops-check.conf had historical identity drift;
only EXPECTED_RELEASE/EXPECTED_API_IMAGE reconciled, backup retained, oneshot
success/exit0 and timer active. No monitoring disable or provider/billing change.

Existing production synthetic tenant83552ce6-8058-4561-abe3-cfbda14e030a only:
normal methodologist login, failed/exhausted0 -> matching journal/summary/CSV;
one exact focused enrollment; foreign DEV enrollment0, no-auth401, invalid
assessment422. Notification counters unchanged, business mutations0, tenant
retained without recreation/reset/deletion. The bounded desktop dashboard/filter
acceptance reached the exact selected course and focused1of5 row; it did not claim
the later complete browser click chain. At mobile390, document/body width725 was a
reproducible RED before the bounded0.11.22 correction. Nonzero failed/
exhausted and learner browser flows were accepted on permanent DEV; production
nonzero/learner browser NOT VERIFIED. Real maintenance queue/mail task remains
NOT VERIFIED. Evidence `.release-evidence/REL-DAILY-LEARNING-PROD-20260930-C239DE80/`.
All subsequent notes are historical; their old release/approval state is superseded.

### Historical blocked production attempt 0.11.19: NO_GO

Owner requested production deployment and final test on 2026-09-30. Release
metadata `0.11.19`, exact `0b69e81ecbad05f0181dfa114bef273cff7d7c45`, was
independently read back on master, feature branch and peeled `v0.11.19` tag.
This is source publication, **not production deployment**. Fresh master CI
`36736107879` failed its blocking production dependency audit: urllib3 `2.7.0`,
three reported IDs `CVE-2026-97687`, `CVE-2026-97688`, `CVE-2026-97689`; the audit
reports fix version `2.8.0`. No ignore or weakened gate was applied. Native
frontend build `36736269388` succeeded, but protected backend run `36736621137`
was skipped and frontend was not switched independently.

Fresh public API and CT137 frontend readback still agree on production
`0.11.18` / `e15dc8dd8a0d93a451fbf32bc5a453fc28b08687`. Independent VM126
read-only execution found all four active green services running with zero
restarts and immutable image
`ghcr.io/kamillalmscrm/kamilya-api@sha256:18e39b30d347cc5124344ff1e40f8864aad8cdd5d016620e52fb2024889cd6f7`.
CT137 restricted-helper boundary and retained rollback
`359d7cda1fba310a4e2e890fbfc48fef89a3f357` passed. No production mutation,
migration, customer-data change, mail, AI call or billing change occurred.
Full web regression was repeated: 131 files / 737 tests PASS. Final production
browser acceptance of the candidate is **NOT VERIFIED**, because it was not
deployed. Next: approve the bounded urllib3 repair, then issue a new exact-SHA
release packet with fresh CI; never rewrite the published release tag.
Sanitized local evidence:
`.release-evidence/production/REL-DAILY-LEARNING-PROD-20260930/`.
The older candidate notes below are historical and do not override this NO_GO.

This is an implementation candidate on `feature/daily-learning-20260930`,
not a production release. It adds assessment drill-down, truthful action-plan
navigation and learner next-step/deadline reads; no migration, provider/billing
change, customer mutation or delivery-engine replacement occurred.

Local evidence: 58 focused API tests; 87 affected web tests; final full web suite
131 files / 737 tests; lint and Next production build PASS (66 pages); Python
quality debt unchanged; 2 synthetic Playwright cases at desktop/mobile widths
with mocked API and no command side effects, plus visual inspection. Local SQL/SQLite adapters are
not Supabase DEV/RLS evidence. Separately, the canonical Supabase DEV at revision
`0168` passed 24 existing reporting regressions and 3 assembled daily-learning
tests under effective non-super/non-bypass `lms_app`, with FORCE RLS assertions,
foreign tenant/user/enrollment negatives, real immutable-release anchors, exact
occurrence continuation and shared reporting/learner deadline checks. Synthetic
fixtures rolled back; zero residue and unchanged public revision verified.
79 focused auth/JWT/deadline/SCA contract tests also passed after a bounded
PyJWT-only update to 2.14.0. Exact-SHA CI run `36709677536` on candidate
`2c038da452e08ec720e6b08c586a381d52b75e92` failed the inherited PyJWT 2.13.0 audit
and a source-location test invalidated by helper extraction; both are remediated
in runtime candidate `a838464adda2cff646e6b55bc381c65f4757da7c`, whose exact-SHA
CI `36713494647` passed all 7 jobs independently: full backend3475PASS/2SKIP,
coverage74%, unit1933PASS, PostgreSQL17/pgvector RLS42PASS, production graph
audit with no known vulnerabilities. Final closeout is documentation-only;
the final PR head CI remains independently required. No audit ignore or workflow
weakening. PR 15 is open; deployed DEV browser and production
user-flow readback remain separate gates. No merge/release approval was given.

Overlapping current grants are displayed, but continuation is disabled unless
the existing canonical player resolver selects that exact enrollment. This also
applies to enrollment-restricted reads. Arbitrary occurrence-aware player
continuation is still a backlog item, not an implemented claim.

## Historical product-state reconciliation — 2026-09-28

- Published source release `v0.11.13` points to exact commit
  `123718aacd9d4d743fdb87cc6b5d70b84cb3501d`.
- Fresh public API readback from `/health` and `/api/v1/health` reports product
  version `0.11.13`, environment `production` and the same exact release SHA.
- Production frontend provider readback reports the same exact release SHA.
  The DEV Vercel deployment does not expose a public `/healthz`; this remains a
  provider-readback limitation rather than evidence of application failure.
- Release evidence records successful exact-SHA CI, protected production
  rollout, synchronized API/worker image and production smoke for `0.11.13`.
- The production synthetic human journey confirmed reassignment after retained
  completed history, including the visible reassignment reason. No database
  migration was part of `0.11.13`, so a fresh CT125 restore drill was not
  required for that release.
- Product state is therefore `ALIGNED`; Corporate Readiness stage 3 is closed.
  Source actuality, change impact and controlled retraining are now a local and
  isolated-Supabase-DEV candidate only: revision `0165`, FORCE RLS, deterministic
  impact, explicit methodologist decisions and draft-only course updates passed
  their gates. This capability is **not production-deployed** and must not be
  presented as available until an exact release packet completes DEV promotion,
  production rollout and synthetic browser acceptance. The Release Runner still lacks Python in its isolated executor,
  so `0.11.13` used the documented deterministic root-controller exception;
  this operational limitation remains open and must not be mistaken for
  application test coverage.

## Release 0.7.7 — deployed production baseline, 2026-09-19

- Frontend-only wording correction: the lightweight pre-generation source
  estimate is now labelled as an approximate guideline. The authoritative
  full-source analysis may legitimately produce a different lesson count after
  parsing all source blocks.
- No generator, API contract, worker behavior, database, DNS, provider,
  model-route, billing or infrastructure change. The API, all three workers and
  native frontend were synchronized to one immutable product-version identity.
- Focused regression passed `22`; the complete frontend suite passed `619`,
  followed by typecheck, lint and production build.
- Exact project-account commit and annotated tag are
  `ce790557ba6a3933b2d4a6a96f5f6de2a5aabec0` / `v0.7.7`. The remote `master`
  SHA and peeled tag were independently read back. GitHub CI run `35457070572`
  and native frontend build `35457497298` passed.
- Protected no-migration release `REL-COURSE-ESTIMATE-077-20260919`, workflow
  `35457965251`, deployed immutable backend image
  `ghcr.io/kamillalmscrm/kamilya-api@sha256:03e2401468e608f6ecff80a025b199cf8f5275d3fce219ec66f49efae8233f14`.
  Independent VM126 readback confirmed API, worker-ai, worker-documents and
  worker-ops running that exact digest with zero restarts. Production smoke
  workflow `35458694727` passed.
- CT137 serves native frontend archive SHA-256
  `4e33b7e124442904df1f815ca28cc5435837bc0359f696ed38803216a08ae48c`.
  Public `/healthz` returned HTTP 200 with the exact release SHA; browser
  acceptance showed the revised Russian wording `Ориентир` and `около`, with no
  console errors. Immutable `v0.7.6` remains the local rollback release.
- The obsolete CT137 `v0.7.5` tree was removed only after its exact off-host
  recovery archive had been verified. The two disposable production-acceptance
  courses were deleted with post-delete HTTP 404 readback; their source
  documents were preserved.
- Generator behavior is unchanged from the accepted `v0.7.6` human-path runs:
  the full Excel source produced 3 lessons and 8 retained questions in 88.653
  seconds; the Lombard PDF produced 15 lessons and 28 retained questions in
  390.280 seconds. Manual review found no unrelated options, unsupported keys,
  duplicates or OCR noise. One PDF lesson had no safe question and remained
  explicitly reviewable instead of being padded.
- **Gate:** production GO for release `v0.7.7`. No database migration was run.
  TypeSafe remained development-only and received no tenant or customer
  document.

## Release 0.7.6 — deployed production baseline, 2026-09-19

- No database migration, DNS, provider, billing, model-route or infrastructure
  change. API and three application workers change; the native frontend only
  synchronizes the product version and has no UI behavior delta.
- Assessment density is now owned by the learner-visible lesson: no more than
  three axes are selected round-robin across semantic blocks. Weak questions
  are explicitly omitted after bounded review/repair and are never regenerated
  merely to meet a count. Provider or contract failures still fail closed.
- Concise categorical answers reject sentence-shaped options from another
  answer domain. Bare numeric options are normalized to one presentation shape
  so the answer is not disclosed by an unmatched unit suffix.
- The production-shaped harness defers authoritative sizing to the worker source
  passport and reports derived axes separately from model-requested axes.
- Complete API unit suite passed `2061`; `AI-COURSE-01` passed `7`; release,
  version and release-plane contracts passed `47`; frontend passed `619` tests,
  typecheck, lint and production build. Ruff, changed-file mypy, diff check and
  the post-change Graphify integrity check passed.
- Final fresh provider-backed synthetic Excel produced 9 lessons and 4 retained
  questions in 169.859 seconds with 4/4 required topics, Voyage embeddings,
  DeepSeek Flash generation, no fallback and `publishable=true`. All four
  retained answer sets passed root manual review; seven weaker candidates were
  omitted rather than padded or exposed to learners.
- Exact source `657946c7b3ec4b97034c38ecc1708ed354e2b814` passed CI
  `35453716126`, native frontend build `35454154644`, protected production
  release `35454157820` and production smoke `35454840303`.
- Public API and native frontend read back product `0.7.6` and the exact release
  SHA. API and all three workers use the synchronized immutable release; CT137
  retains `v0.7.5` as rollback and has no obsolete `v0.7.4` release tree.
- Full synthetic production journeys completed through the human-facing path:
  the Excel source generated 3 lessons and 8 retained questions in 88.653
  seconds; the Lombard PDF generated 15 lessons and 28 retained questions in
  390.280 seconds. Root review found no unrelated options, unsupported keys,
  duplicates or OCR noise. One PDF lesson had no safe retained question and was
  explicitly marked for methodologist review instead of being padded.
- **Gate:** production GO for release `v0.7.6`. TypeSafe remained development-only
  and received no tenant or customer document.

## Release 0.7.5 — local candidate GO; CI/production pending, 2026-09-19

- No migration, database, DNS, provider, billing, model-route or infrastructure
  change. Backend scope is API and all three application workers; native frontend
  changes only its product-version manifest and has no UI behavior delta.
- Each generated assessment is bound to a server-owned source axis. Every
  assessable axis ends as retained, omitted, unassessable or uncovered; an
  incomplete audit or uncovered topic requires methodologist review.
- Unrelated source truths, copied neighboring clauses, unfinished keys, OCR
  unreadability markers and internal placeholder prompts are rejected. Rejected
  questions are not replaced to satisfy a count.
- Complete API unit suite passed `2055`; database-free `AI-COURSE-01` passed `7`;
  release-plane contracts passed `24`; release-contract gate passed with 159
  revisions and head `0161`. Ruff, script compilation, diff check and Graphify
  multigraph diagnostics passed.
- Two production-shaped complete Excel runs each produced 3 lessons and 8
  retained questions with 3/3 source-topic coverage. Production-Docling PDF
  acceptance produced 15 lessons and 29–30 retained questions across the live
  and replayed candidates, always with 13/13 source-topic coverage and 44/44
  assessable axes classified; variation came only from explicit omission of
  weak questions, never padding. Root manually reviewed every retained item
  against its quote.
- TypeSafe was used only on a synthetic development artifact as a report-only
  evaluator. No tenant or customer document was sent to TypeSafe, and it is not
  part of the client generation path.
- **Gate:** local candidate GO. Exact project-account commit/push, remote SHA
  readback, exact-SHA CI/artifact, synchronized VM126 rollout, native frontend
  version synchronization, production synthetic smoke and cleanup remain required
  before production GO. Rollback target is immutable production `0.7.4`.

## Release 0.7.4 — deployed production baseline, 2026-09-19

- Runtime behavior is identical to the accepted `0.7.3` candidate. This patch
  changes only Git executable metadata for two production-equivalent Docling
  verification helpers and advances the immutable product version.
- CI run `35431736647` for `0.7.3` failed closed in the shell-policy gate before
  any image deployment because both new `.sh` files were mode `100644`.
- Exact corrective source `19e55a95a6ead014976168dcbebd7ad20c91f328` passed CI
  `35431973202`, native frontend build `35432193621`, protected KZ release
  `35432455271` and production smoke `35434995585`. Published GitHub release
  `v0.7.4` and remote `master` identify the same source.
- Independent public health readback reports product `0.7.4`, environment
  `kz-production` and exact release SHA `19e55a95a6ead014976168dcbebd7ad20c91f328`.
  This exact release is the rollback baseline for `0.7.5`.

## Release 0.7.3 — local candidate GO; CI/production pending, 2026-09-19

- No migration, database, DNS, provider, billing, model-route or infrastructure
  change. The synchronized scope is API, all three application workers and the
  native frontend; rollback remains immutable release 0.7.2.
- Assessment generation is bound to coherent source blocks and explicit assessed
  axes. Keys, distractors, constraints, practical plausibility, duplicates and
  lesson/topic coverage fail closed; rejected questions are not quota-padded.
- If no safe assessment survives, the generated lessons remain a reviewable
  draft and the frontend opens that draft instead of resuming a terminal job.
- Complete database-free API unit suite passed `2028` tests; final focused
  constraint/practical-quality selection passed `33`; Ruff and diff checks passed.
  Frontend passed `115` files / `619` tests plus TypeScript and lint.
- Production-equivalent local acceptance: complete control Excel produced
  3 lessons, 8/9 accepted questions, 3/3 topic coverage and zero unassessed
  lessons or fallbacks. Complete Lombard PDF converted through production
  Docling (21 pages, 72,525 Markdown characters) and produced 15 lessons,
  30 questions and 13/13 topic coverage without fallback.
- Independent Excel review found no wrong keys, irrelevant options, ambiguity,
  unsupported claims, OCR artifacts, exact duplicates or cross-lesson leakage.
  TypeSafe saw only a synthetic development artifact and remains report-only.
- **Gate:** local candidate GO. Exact project-account commit/push, remote SHA
  readback, CI, immutable backend image, native frontend artifact, synchronized
  production rollout, public/private exact-SHA readback, bounded synthetic smoke
  and cleanup remain required before production GO.

## Release 0.7.2 — local candidate GO; CI/production pending, 2026-09-18

- No migration, database, frontend behavior, DNS, provider, billing, model-route
  or infrastructure change. The deployment scope is the API and all three
  application workers; the native frontend remains on the compatible 0.7.1
  runtime unless a separate frontend release is approved.
- Evidence V2 now classifies large catalogue worksheets as supporting sources,
  preserves real narrative section boundaries, rejects invalid plans before
  provider calls and bounds each narrative lesson by 20 facts and 550 source
  words without imposing a fixed lesson count.
- The complete database-free API unit suite passed `1838` tests. The affected
  selection passed `158` tests after an independent allowed-containment
  regression was added; the 7 database-free `AI-COURSE-01` checks, Ruff,
  release/version contracts and `git diff --check` passed.
- A provider-backed replay of the complete control workbook produced 3 lessons
  and 5 questions in 20.775 seconds with 48/48 fact coverage, no fallback and a
  publishable result. A replay of the complete Lombard regulation produced 24
  section-bound lessons and 10 questions in 157.321 seconds with 314/314 fact
  coverage, no deterministic fallback and a publishable result.
- TypeSafe evaluated only synthetic artifacts as a development-only report. The
  synthetic policy course passed; the synthetic catalogue correctly exposed an
  intentional source contradiction and weak mechanical questions. Its result is
  a quality warning, not a production dependency or a substitute for source and
  human review. Raw tenant documents were not sent to TypeSafe.
- Independent read-only review found no release-blocking defect. Public runtime
  preflight still reports production 0.7.1 at
  `e01dabc18a7a36f56ae3976176e6c53135b2c37c`.
- **Gate:** local candidate GO. Exact project-account push, remote SHA readback,
  CI, immutable image, synchronized API/worker rollout, production readback,
  bounded synthetic smoke and cleanup remain required before production GO.

## Release 0.5.46 — local candidate GO; CI/DEV/production pending, 2026-09-14

- No migration, infrastructure, DNS, provider, billing or model-route change.
  Candidate includes API, workers and the version-identical native frontend.
- Complete API unit suite passed 1694 tests; the assessment/direct-source/rate
  selection passed 357 tests; seven new topic-scope regressions passed,
  including restored-checkpoint rejection.
- Source reuse now permits the expected immediate `409` acknowledgement plus
  one confirmed POST without weakening the existing minute/hour request limits.
- Direct-source quiz admission rejects a grounded fact from a neighboring source
  section unless it is tied to the admitted lesson topic. Invalid questions are
  deleted without count replacement. A broader title-only guard was rejected
  after five pre-existing tests exposed false positives.
- **Gate:** local candidate GO. Exact remote SHA, CI, DEV, immutable deployment,
  production readback and a synthetic reused-source browser smoke are pending.

## Release 0.5.45 — deployed baseline; live PDF/Excel acceptance recorded, 2026-09-14

- Exact deployed source `bfc30307a1fcc1713d4fd270aad34f8da525d361`;
  annotated tag and GitHub Release `v0.5.45`. CI `34835895425`, protected
  production workflow `34836605333` and native frontend workflow `34836633695`
  passed for the exact source.
- API and all three workers share immutable image digest
  `sha256:5c36227c718999b4db139e659c8312665cc84ac47479e0f065ef29e27d2d994b`;
  public API and native frontend health report version 0.5.45 and the exact SHA.
- Complete API unit and contract selection `1714 passed`; local `AI-COURSE-01`
  selection `6 passed`; production frontend build, 589 frontend tests, lint and
  typecheck passed; Python quality baseline passed (`ruff=1065`, `mypy=2333`).
- The complete control workbook now yields three lessons bound to `Феникс`,
  `Чикаго Нео` and `Чикаго Стрит`. The final assessment retained five useful,
  source-grounded questions with no cross-entity question and no uncovered
  lesson or assessment objective. Invalid questions were deleted without count
  replacement.
- Exact progress retains completed/total lesson counts through the saved result;
  final-audit failures retain checkpoints as a typed resumable interruption.
  A failed forced session refresh clears stale in-memory tenant access.
- Supabase DEV application gate `HBR-DEV-APP-20260914T104535Z` returned READY
  against public revision `0158`; PostgreSQL 17/pgvector, isolated lifecycle,
  FORCE RLS, tenant negatives, rollback and exact cleanup passed while shared
  public revision and metadata remained unchanged.
- Production PDF job `c1f76b3b-c2e0-4ee8-a950-d88268e23ee4` completed in
  838.527 seconds and saved course `f5f148a7-ebc8-48cd-9f6a-8cf37d1925ca`
  with 23 lessons and 39 questions. Technical completion passed; content review
  found neighboring-topic questions and seven omitted topics, so PDF content
  acceptance remained NO_GO.
- Production Excel job `6fb6b944-00ce-4082-9d5b-670e13007d4c` completed in
  54.408 seconds and saved course `6bd160d9-abe5-4473-bfd6-8fd323222eb2`:
  three named collection lessons, seven source-grounded questions, no duplicates
  or off-entity questions. The preliminary 33-lesson estimate remained an upper
  proxy; the worker passport correctly resolved the final source-card structure.
- **Gate:** deployed technical baseline. Excel content GO for the no-intent
  source-card path; large PDF content NO_GO pending the bounded 0.5.46 fix and a
  new synthetic acceptance run.

## Release 0.5.44 — deployed baseline, 2026-09-14

- Current public API readback reports product `0.5.44`, production release
  `9ae9656ec031de01db40bb8651ec9bd7c0718883`, environment `kz-production` and
  status `ok`. This is the rollback baseline for 0.5.45.
- Complete API unit suite `1672 passed`; database-free `AI-COURSE-01` selectors
  `6 passed`; release workflow contracts `45 passed`; Python quality baseline
  passed (`ruff=1065`, `mypy=2333`); release-contract gate passed with Alembic
  head `0159` and 157 revisions.
- The saved production Excel defect is rejected by the candidate as
  `source_identity_conflict` plus `unsupported_numeric_fact`. Synthetic
  regressions also reject another row's number and a relevant unresolved
  same-item source conflict, including when generated text omits the item ID.
- A fresh no-DB generation from the complete control workbook produced four
  lessons. Writer `26.671s`, reviewer `9.651s`, initial assessment `37.670s`;
  all four lessons passed deterministic source admission. Source-wide audit
  `6.033s` retained 10/11 questions and removed one semantic duplicate without
  quota replacement; no assessment or content objective gaps were reported.
- Saved complete-source PDF audit finished in `14.654s`, removed two
  cross-course duplicates and one question whose stem allowed all four
  source-supported answers. This is audit replay, not a new end-to-end PDF run.
- Graphify 0.9.23 refused to replace the existing graph because the new
  extraction was smaller by 690 nodes. No `--force` override was used; decisive
  dependencies were verified in current source and tests.
- **Gate:** deployed baseline; the content-quality evidence above remains the
  historical candidate record and does not substitute for 0.5.45 acceptance.

## Release 0.5.43 — deployed; live technical PASS, content NO_GO, 2026-09-14

- Exact deployed source `a09ebed1d9e856346e41d37ca8c324c91dd5119a`, version
  `0.5.43`. CI `34810930623`, native build `34810954933` and protected production
  workflow `34812611163` passed. Annotated tag `v0.5.43`, published GitHub Release
  and independently read remote master resolve to the same source.
- API and all three workers share immutable protected image
  `ghcr.io/kamillalmscrm/kamilya-api@sha256:04dad3c66aff151b314b476ba2421d9d7494bb9b33ab5687f85d7cd1e9aee2d9`
  in blue. Independent private/public API health and native frontend health
  match the exact source. All four containers were running with zero restarts.
  Native archive SHA256 is
  `f7031b32e8ba018235bdccaf0ed17d25dd3ac53585bbc52cf494c1c5a878dfeb`.
- No migration: CT125 remains `0159`; restricted runtime role and encrypted
  backup integrity were verified. Existing signed restore proof covers `0158`,
  not a new `0159` restoration. Docling remains healthy and unchanged from
  `kamilya-docling:ad8eb2a4`. DNS, proxy, model routing and landing were unchanged.
- Watchdog exact release/image expectations were updated with the previous
  configuration preserved. Independent expectation readback and one-shot check
  passed; watchdog and candidate-retention timers are active.
- CT137 capacity was checked before deployment. Obsolete `30df7307` release and
  matching staged archive were removed by the canonical hash-bound helper,
  preserving verified off-host recovery, then-current `ad8eb2a4` and rollback
  `ae81b12a`. Native installation returned `RELEASE_OK`; `ad8eb2a4` is retained
  as the previous release. No console or application build on CT137 was needed.
- Local acceptance: API/persistence suite 1674 passed, critical journey 6 passed,
  focused final tests and CI passed. Isolated Supabase DEV gate returned READY,
  cleanup passed with shared schema unchanged. Source-based local review retained
  15 Excel questions and 42 PDF questions; coverage/OCR advisories remain. These
  local stage probes do not substitute for complete live generation acceptance.
- **Live PDF technical completion: PASS; complete-content acceptance: NO_GO.**
  Job `ce19c590-7d7d-4d98-991b-b36a1e9d684f`, started through the synthetic
  methodologist UI, saved course `892992b0-05c3-445f-9454-0a4aa1158193` after
  942.36 s: 24 lessons, 20 quizzes, 52 questions. Eight planned lessons were
  omitted, four retained lessons have no quiz. Independent review found one
  ambiguous daily-versus-annual-limit MCQ and repeated facts across quizzes;
  structural validity alone is not content acceptance.
- Full Excel job `e6ef81cf-2575-417d-b021-3f93f7c3ce0e` saved course
  `c42c0c48-800a-42f6-8ff2-3f6aa07c70fa` after 278.65 s: all six planned
  lessons, five quizzes, 14 questions. Independent review found no incorrect
  keys, ambiguous choices or semantic duplicates in these 14 questions. Root
  nevertheless confirmed an entity/cardinality error in the hardware lesson
  against the original workbook: a four-door product from one collection was
  presented as a three-door product belonging to another. **Content NO_GO.**
- The PDF source's APR rounding rule is absent from retained lessons. Missing
  standalone lessons or quizzes are not by themselves proof of missing facts:
  some objectives are covered elsewhere. Coverage must be evaluated course-wide.
- Wide editor and rendered headings were visually checked. The editor is still
  Markdown plus preview, not WYSIWYG. Long warning headings, duplicate lesson
  titles, inaccurate initial structure forecasts and impersonation context loss
  remain UX findings. Completed jobs expose null `completed_at`; stage timing
  uses observed transition `updated_at` (approximately two-second observation).
- Exactly one run per source was performed on this release. Existing exact-byte
  source copies were reused; upload/indexing timings are excluded. Both drafts
  remain unmodified/unpublished for owner review. No customer data was changed.
  Further fixes require the owner's review of the next bounded local-first plan;
  no additional production code release was performed during acceptance.

## Release 0.5.42 — historical deployment; live generation acceptance failed, 2026-09-14

- Exact deployed source `ad8eb2a46af22ee08d4373340ce822b59f89fda7`, version
  `0.5.42`. CI `34800624647`, native build `34800691094` and protected production
  workflow `34801129700` passed. GitHub Release `388122941` and annotated tag
  resolve to this source. API and three workers share immutable image
  `ghcr.io/kamillalmscrm/kamilya-api@sha256:0f836a751460a0de98905e82a4e5d9e229dc5dc143d772bb10f7fcebd3a0e247`
  in green. Independent public/private health and native frontend readback match.
- Docling `kamilya-docling:ad8eb2a4` is healthy, source SHA-256
  `dd751597009a24d0085a8feb1e3e2cfcc08d83a00b887d0af3d31aa72797ca44` matches the
  tested original-PDF converter. No migration: production remains `0159`, runtime
  `lms_app` remains non-superuser/non-BYPASSRLS. Existing signed restore report is
  for `0158`, not a newly performed `0159` restore. Encrypted backup integrity,
  active timer and plaintext absence were independently checked.
- Watchdog expectations now match this source/image; independent configuration
  readback passed and timer is active. Previous configuration is retained.
- **Content acceptance: NO_GO.** Exactly one full Lombard PDF and one full Plus
  Excel run were started through the synthetic methodologist UI. PDF job
  `103ac460-5d12-40d4-bfca-b1d04b567c3a` failed after 493.439 s at assessment;
  21 lesson/review checkpoints exist, three planned lessons were omitted,
  no course was created. Excel job `31433d70-23aa-46d0-b5d4-66b8fa5a5299` failed
  after 80.386 s with `direct_source_structure_claim_unverified`; no saved plan
  or course. Passing CI/deployment is not passing user-flow acceptance.
- Root stopped further production repairs/runs. Proposed next gate: local replay
  of saved PDF lessons/assessment and isolated Excel architecture, then review.
  Full private evidence: `.release-evidence/v0.5.42/LIVE_ACCEPTANCE_RU.md` and
  `root-release-record.json` in the release checkout. Customer source content is
  not committed as public fixtures. Existing customer courses were not modified.

## Release 0.5.4 — historical API deployment, 2026-09-12

- Source SHA `b322fa9c212bdbb8912e0b60f2d77d26bccab4fe`, annotated tag
  `v0.5.4`, remote `master` at release time and GitHub Release all resolve to
  the same source. CI run `34676746090` and protected KZ production workflow
  `34678758147` passed.
- VM126 API and all three workers run immutable image
  `ghcr.io/kamillalmscrm/kamilya-api@sha256:56bd1b48b4ef104195b095b0c11bf640dd47ec8eb356abdfe39afc2098ebacbd`
  in the blue slot. Independent public/private health reports version `0.5.4`,
  exact release SHA and `kz-production`; all four containers are running with
  zero restarts and zero bounded fatal-pattern matches in the first 15 minutes.
- This was a no-migration release. CT125 remains on revision `0158`; runtime
  role `lms_app` remains non-superuser and non-`BYPASSRLS`. Fresh signed restore
  report `kz_restore_drill_20260912T063806Z.json` passed for a disposable
  database: 112 public tables, 107 FORCE-RLS tables, measured RPO 223 seconds
  and RTO 41 seconds. Independent cleanup readback proved that the temporary
  database and plaintext restore material are absent.
- The previous immutable production image remains present for rollback. VM126
  retained more than 5.2 GiB free disk and 12.9 GiB available memory after the
  rollout.
- The existing operational watchdog configuration was reconciled to the exact
  `0.5.4` release and image after independent runtime readback. Its one-shot
  check passed; the ops-check and candidate-retention timers are active; the
  previous watchdog configuration remains as a root-owned rollback file.
- A database-free synthetic smoke executed inside the deployed API container.
  It classified an instructional worksheet as primary and an auxiliary catalog
  as supporting, rejected a catalog-driven learning objective, repaired the
  structure, and accepted a primary-grounded result. It made no provider call,
  database write or use of customer data.
- **Release verdict:** `GO` for the bounded source-role validation repair. Large
  or unusual workbooks still require methodologist review of the generated
  draft; this release prevents a known class of source-role mistakes but does
  not claim perfect pedagogical quality for every arbitrary source.

## Release 0.4.4 — previous API deployment, 2026-09-10

- Source/tag/master/GitHub Release: `56f07a4bcbb96a32542a5cadf5243c6f5ad4cb47`;
  annotated `v0.4.4` and remote master peel to the same source. CI run
  `34483636646` and protected release run `34484834552` passed; GitHub
  deployment `6373148718` succeeded.
- API and all three workers run exact image
  `ghcr.io/kamillalmscrm/kamilya-api@sha256:2d0e0552d9c1b16571f4c4eb78e2631b0d6ca708e70b4954249f15a8db278f96`
  with zero restarts. Public health reports production version `0.4.4` and
  exact release SHA. Previous `0.4.3` image remains available for rollback.
- CT125 remains on revision `0157`; no migration was required. A fresh encrypted
  pre-deploy backup was created and the same-day restore evidence was retained.
- The production watchdog now expects the exact `0.4.4` release and image;
  its one-shot check passed and its timer is active. The previous configuration
  is retained as a root-owned rollback file.
- Representative production acceptance used an owned copy of the customer's
  103616-byte Excel source in the synthetic test tenant. Normal API/queue job
  `4acdf88a-f023-47f9-8ec0-43771f8ed4d0` completed in 744.5 seconds and created
  draft course `2f4f20f5-fd2a-4df6-8dd3-cdefd83cf526`: 3 modules, 14 lessons,
  14 quizzes and 54 questions. The first and last tests, source-backed
  explanations and tail-topic coverage were inspected under the methodologist
  role in the production UI.
- **Client technical GO:** upload and course generation from the representative
  large Excel source are operational. The generated course remains a draft and
  its tests require methodologist review before publication. After acceptance,
  the customer's exact pre-existing failed document
  `153cc494-b0c3-4fa2-995f-8372d66eaebe` was reindexed through the normal API:
  job `f413ce89-3535-41ce-bbc0-91d30dddcd7c` completed in 202.6 seconds,
  revision `2` read back `embedding_status=success` and `index_status=ready`.
  Exact source size/hash were verified before the operation and source bytes were
  unchanged. The synthetic draft is retained temporarily as acceptance evidence.

## Release 0.4.3 — previous application deployment, 2026-09-10

- Source/tag/master/GitHub Release: `849b6a28cc9105f5d02cf5602b7bf6b53935f834`.
  CI34473831872/native34473932919/protected34474650006PASS; deployment6371200392.
  Independent Test Runner43focusedPASS reconciled exact committed file hashes;
  root1175unitPASS and unchanged Ruff1088/mypy2345 baseline.
- API/all3workers: exact `sha256:61fb5c0653dc748e330d9702a044137e0f0b802fc92f5deafa23ddf5465d66bf`,
  blue slot, zero restarts; public/private health0.4.3. Independent readback script
  `cbc697e51f6619ace06497915b1dc9702731eca9b51908e212ff3caca70ca3cc` PASS.
- CT1250157 unchanged. Fresh encrypted backup gate8de0ad52PASS; same-day signed
  restore report52cc228f and exact temporary database/plaintext absence independently
  reverified. No additional restore or migration was performed.
- CT137: native RELEASE_OK, independent symlink/marker/service and public text
  `/healthz` body/header exact849b6a28. Archive155408665bytes,
  SHA25648131a0c0dc6639dfa5cff78a98c975e846ef605fe72c272fac7069fae884475.
  First attempt stopped before switching on insufficient_disk_space. Removed only
  the checksum-verified redundant3c051931 incoming archive155423605bytes; identical
  local copy retained. Installed current/rollback directories preserved; no root
  console, provider capacity, proxy compute, service config or landing changes.
- Rollback: prior APIcf719ec9/ed823d10 image and nativecf719ec9 retained.
- **Client GO: NO.** Normal jobf0ef8a9d-be9f-467b-abf9-c99d8da60799 failed after
  about70seconds with source_topic_map_overview_budget_exceeded, before course creation.
  Existing quiz correction is deployed, but the whole-source path remains unstable.
  Exact synthetic daily quota was released once under owner-approved testing limits;
  global limits/is_demo/invitation protection unchanged, one-use Redis marker retained.
- Separate bounded diagnostic (not acceptance): same932chunks/44calls produced504topics,
 27215overview chars in54.69seconds. Its KZ-only diagnostic artifact has1hour TTL.
  Map admission V7 candidate is local; normal full-course/browser/cleanup remain open.
- V7 isolated live probe:932sources/44records/474topics,19499overview chars,
  45calls/56.27s, script5ef9a627. Subsequent cached-map architect probe3eddf4fb
  passed3modules/14lessons/1call/14.42s. Earlier candidate probe exited1 without
  classified failure evidence; only the instrumented replay is PASS. No course
  persisted in either probe; this is not normal queue or final acceptance.
- Next native-release capacity preflight: CT137 free735344KiB, disk90%; installed
  current849b6a28 and verified rollbackcf719ec9 retained. Old e463527c directory
  occupies878868KiB, old3c051931574828KiB; incoming304484KiB. Read-only inventory
  performed without cleanup. Existing helper cannot prune installed releases;
  bounded cleanup mode/privilege installation and exact obsolete directory removal
  require owner approval before proceeding. No0.4.4deployment has been attempted.
- Owner approved the bounded e463527c cleanup and helper update. Local recovery
  archive2049cbe2,194514092bytes,17444entries matches live tree7e3a6e9f (856920443bytes).
  New helperaed6b9a8 staged;31native unprivileged fixture tests PASS.
  Independent review's control-file provenance/race findings fixed and re-reviewed.
  Owner subsequently ran the pinned installer. Independent SSH cleanup-plan and
  approved prune PASS; separate inventory proves e463527c absent, current849b6a28,
  rollbackcf719ec9 and old3c051931 preserved. Restricted root boundary PASS;
  public apphealth exact849b6a28/login200 and landing66518f84/200 unchanged.
  Free space735340 ->1060048KiB (86% used). Unexpectedly lower reclamation than
  old du878868KiB; hidden legacy .pnpm-store700343646logical bytes with23933linked
  files remains untouched. Next frontend capacity gate is still open; do not claim
  the completed cleanup alone unblocks the full native release.

## Release 0.4.2 — preceding deployment evidence, 2026-09-10

This exact application release supersedes earlier application-SHA rows below;
dated infrastructure records remain evidence of their original checks, not a
fresh hosting/security audit. Customer-journey acceptance is blocked on quiz quality.

| Gate | State | Independently verified evidence |
|---|---|---|
| Source/version | PASS | `cf719ec996dcb6389bdb12800924e0a0aae048fa`, product0.4.2; master and annotated `v0.4.2` peel agree; project-account GitHub Release published |
| Tests/DEV | PASS | Backend1208tests; frontend110files/569tests; lint/typecheck and existing Python baseline pass. Supabase isolated application gate `HBR-DEV-APP-20260910T104753Z` passed, public0156 unchanged and temporary schema removed |
| CI/build | PASS | CI34468098651, native34468134014, protected34469207530 |
| Restore | PASS | Signed report `kz_restore_drill_20260910T105840Z.json`, SHA256 `52cc228f42dbb43dd5ba1414fdeae13b2bc90908c041ae24c45eee13ce80d0bc`;110tables/105FORCE-RLS; RPO40s/RTO20s. Independent signature and exact temporary-DB/file absence verified |
| API/workers | PASS | API and all3workers running with zero restarts, release cf719ec9, exact image `ghcr.io/kamillalmscrm/kamilya-api@sha256:ed823d1090feaed21d59c7085e7ebdaafa58303defa83145621da129473678cc`; private/public health0.4.2 |
| Database | PASS | CT1250157 unchanged, no migration in this release |
| Frontend | PASS | CT137 native helper RELEASE_OK; independent current symlink/marker/service and public `/healthz` body/header exact cf719ec9. No Proxmox login, on-host build or proxy compute |
| Frontend artifact | PASS | Archive SHA256 `e974364a9d9089cd1bf10ab78dc6055e0ec09776d155e292e39a806a7fc31712`,155414861bytes; original native manifest retained |
| Rollback readiness | PASS | Previous API image `sha256:317056d226a21a5d8be100ab9162336135e9fdcfb6b0c5ae9e47a3617e319303` retained; previous frontend3c051931 retained. No deliberate production rollback drill claimed |
| Representative Excel | BLOCKED_QUALITY | Normal owned-copy job completed in901.35seconds:3modules/17lessons/17quizzes/61MCQs. Browser plus independent API found one unsupported correct-answer predicate; no client GO. Source refs, draft state, no assignments/progress/attempts and cross-tenant RLS passed; disposable cleanup remains pending |

Assessment correction candidate (not deployed): V6 addendum, exact excerpt and
numeric/punctuation checks, trusted evidence explanation. Independent Terra review
accepted after correction;37focused/1175unit tests pass. One isolated real-provider
probe of the affected owned lesson returned3questions/5calls in20.84seconds; script
SHA256 `04a930b33363c871044e719fb3a8b9161c0d15e337972975a8b9886e0c41ab34`.
No installed runtime code or DB rows changed in that probe. Exact release and a
new normal queued course/browser/cleanup remain mandatory.

## Production frontend cutover — CT137, verified 2026-09-07

| Gate | Состояние | Подтверждение |
|---|---|---|
| Application release | PASS | exact Git SHA `e463527cd8f5e67e987c44d8d769f337714bd25f` |
| Build | PASS | Next.js `15.5.23`, production build завершён; 62 routes; build-time API `https://api.kml.kz/api` |
| Runtime | PASS | CT137 `webkml` на Proxmox node `pve3`, Alpine, native Node.js/OpenRC/Nginx, без Docker; отдельный user `kamilya-web` |
| Ingress | PASS | Cloudflare DNS-only `app.kml.kz -> 92.38.49.167`; public KZ proxy Nginx/TLS -> WireGuard -> CT137 |
| Startup | PASS | WireGuard, `kamilya-web` и Nginx started/enabled после restart; active release и `/etc/kamilya-web-release` совпадают |
| TLS | PASS | hostname verification успешна; renewal переведён на `webroot`; `certbot.timer` enabled/active |
| Public readback | PASS | `/healthz` и `/login` HTTP 200; body/header health содержат exact full SHA |
| Business smoke | PASS | synthetic production methodologist вошёл на `app.kml.kz` и открыл `/dashboard`; page errors и failed requests к app/API отсутствуют |
| Unchanged boundaries | PASS | `api.kml.kz/health` и прежний landing HTTP 200; API, workers, DB, provider plans и billing не менялись в этом app cutover |
| Rollback | PASS | Vercel project/deployment сохранён; предыдущий CNAME и Proxmox snapshot `pre-kml-web-e463527c` зафиксированы |
| Proxmox migration readback | PASS | После переноса CT137 с `pve2` на `pve3` сохранён guest IPv4 `192.168.1.237`; public DNS `92.38.49.167`, frontend exact-SHA health, login, API health и landing вернули HTTP 200 |

**Verdict:** production frontend cutover GO. `app.kml.kz` больше не обслуживается
Vercel. Старые Vercel deployment entries ниже остаются корректным датированным
evidence своих релизов, но не описывают текущий hosting. Release и rollback
процедура: [`PRODUCTION_FRONTEND_RUNBOOK.md`](PRODUCTION_FRONTEND_RUNBOOK.md).

## Current public landing — CT137, 2026-09-07

| Gate | Состояние | Подтверждение |
|---|---|---|
| Source release | PASS | `kamilya-landing` exact SHA `e70534f4814fd743edef16363d7393361fe874c7`; `origin/master` readback совпал перед сборкой |
| Source archive | PASS | SHA-256 `3c96987351c2fb763305e361c476ed24b60d4d6cf50aabf24f64cd8f443698ba` |
| Local release gates | PASS | frozen install; 40 tests; lint; typecheck; Next.js `15.5.23` production build, 22 routes/pages |
| Runtime | PASS | CT137 native Node.js/OpenRC/Nginx, без Docker; separate build/runtime users; service `kamilya-landing` started/enabled |
| Identity | PASS | current symlink и `/etc/kamilya-landing-release` равны exact SHA; `X-Kamilya-Landing-Release` совпадает |
| Ingress | PASS | Next.js `127.0.0.1:3001`; CT Nginx `10.77.77.3:8080`; public KZ proxy только Nginx/TLS/WireGuard/SSH transit |
| DNS | PASS | authoritative Cloudflare и public resolvers `1.1.1.1`/`8.8.8.8`: apex и `www` A `92.38.49.167`, DNS only |
| TLS | PASS | Let's Encrypt certificate содержит `kml.kz` и `www.kml.kz`; HTTP/apex redirect на `https://www.kml.kz`; timer enabled/active |
| Content/API | PASS | RU/KK 200; robots/sitemap 200; `GET /api/leads` 405 + Allow POST; пустой synthetic POST 422 без создания lead |
| Security/browser | PASS | enforced CSP и security headers; external analytics scripts отсутствуют до consent; desktop и 390x844 RU/KK визуально проверены |
| Regression | PASS | `app.kml.kz/healthz` и `api.kml.kz/health` остались 200 |
| Mail boundary | PASS | `mail.kml.kz` сохранил A `144.91.117.51`; MX apex сохранил `mail.kml.kz`, priority 10 |
| Proxy capacity | PASS with watch | journald ограничен 100 MiB/300 MiB reserve; после выпуска доступно около 399 MiB; application runtime на proxy отсутствует |

**Verdict:** public landing cutover GO. `kml.kz` и `www.kml.kz` больше не
обслуживаются Vercel. Проверка Hoster.KZ сразу после cutover показывала старый
timestamp и прежние Amazon IP, поэтому считается stale third-party cache, а не
актуальным DNS evidence; повторить после истечения его cache.

## Staff Sync production release 2026-08-26

| Контур | Состояние | Подтверждение |
|---|---|---|
| Application release | PASS | exact SHA `7718615758a6cdbf25bf9faa2cc8bcf119ffb0a7` |
| CI | PASS | GitHub Actions run `32953790547` |
| Immutable package | PASS | `kamilya-release-7718615758a6.tar.gz`, SHA-256 `f16490ebf80a4cf6f18acc7f4b7cecf58c3b9c222aadc8d116f1a59f2edbe744` |
| CT125 backup | PASS | fresh encrypted archive `kamilya_staging_20260826T101849Z.dump.gpg`; mode and SHA sidecar verified |
| Signed restore drill | PASS | signed report `kz_restore_drill_20260826T102339Z.json`; signature verified; disposable database and temporary plaintext/passfiles absent |
| Database | PASS | Alembic `0132`; three Staff Sync tables, all three with FORCE RLS; zero Staff Sync rows after release |
| API and workers | PASS | API plus `worker-ai`, `worker-documents`, and `worker-ops` use `kamilya-api:7718615758a6`; public/private health return the exact full SHA and `kz-production` |
| Frontend | PASS | Vercel deployment `dpl_CZMyqgFJqBYLM9q5om2EHGgyCAZ3`, project `web`, READY; alias `app.kml.kz` resolves to this exact deployment and commit |
| Retention and watchdog | PASS | retention oneshot succeeded, timer active; watchdog readback `critical:0`, `warning:0` with exact expected release/image |
| Staff Sync auth boundary | PASS | unauthenticated credential GET and event POST both return HTTP 401; no credential, event, employee, or tenant row was created |

**Verdict:** technical production release GO. Enabling Staff Sync for a specific
tenant, issuing a credential, connecting its HR system, and processing real
employee data remain a separate tenant onboarding and data-processing gate.

## Временная доставка публичных заявок оператору 2026-08-13

Application patch `01373b14dad8ce338753956ae161cece8ec902c5` добавляет
вторичный канал уведомления о публичной заявке:

- после commit `TenantLead` и durable CRM outbox полная копия заявки
  отправляется через Resend на адрес из `PUBLIC_LEAD_NOTIFICATION_EMAIL`;
- письмо включает контактные и анкетные поля, UTM/GCLID, ROI-контекст, версию
  согласия, серверное время приёма и ID заявки;
- HTML экранируется, а стабильный provider idempotency key строится из ID
  заявки;
- недоступность почтового провайдера не меняет успешный ответ формы и не
  удаляет сохранённый lead; Google Sheets не используется.

Release evidence:

| Контур | Состояние | Подтверждение |
|---|---|---|
| Application CI | PASS | GitHub Actions `31695562054`; все jobs passed, включая PostgreSQL migrations/tests |
| API | PASS | Render deploy `dep-d9uqlj7qj5pc738931c0`, `live`, exact application patch |
| Database | PASS | Production Alembic `0108 (head)` после pre-deploy |
| Configuration | PASS | Render хранит точный временный Gmail-получатель; значение проверено без вывода секретов |
| API smoke | PASS | health `ok`; пустой публичный lead получил `422` без создания записи |
| Email provider smoke | PASS | синтетическое письмо с явной отметкой «не заявка клиента» принято Resend; получение в Gmail проверяется владельцем адреса |

Этот канал является временным и best-effort. Источниками истины остаются
PostgreSQL и durable CRM outbox; после принятия операторского интерфейса CRM
пересылка отключается пустым значением переменной окружения.

## Platform operator login hardening 2026-08-08

Application patch `472e5fb1e98f5542bc63b1366512d8410138c8a6` закрывает
публичное раскрытие операторского входа:

- `/login/demo` больше не содержит ссылку или текст о superadmin;
- `/superadmin/login` доступен только по прямому служебному URL, получает
  `noindex, nofollow, nocache` и не содержит имени оператора;
- приложение инициализирует email и password пустыми и отключает
  автозаполнение формы. Значения, которые Chrome всё же показывает из
  локального хранилища паролей, не передаются приложением;
- рабочая production-пара из локальных `SUPERADMIN_EMAIL` и
  `SUPERADMIN_PASSWORD` проверена без раскрытия значений: API вернул `200`,
  браузер перешёл на `/admin/super`, после smoke сессия завершена;
- tenant-admin credentials и сохранённая браузером устаревшая пара не являются
  реквизитами платформенного superadmin и закономерно получают `401`.

Штатный вход оператора: открыть прямой URL
`https://app.kml.kz/superadmin/login`, использовать актуальные значения
`SUPERADMIN_EMAIL` и `SUPERADMIN_PASSWORD` из локального `.env`. Эти значения
не коммитятся и не должны появляться в документации, скриншотах или браузерной
консоли.

Release evidence:

| Контур | Состояние | Подтверждение |
|---|---|---|
| Application CI | PASS | GitHub Actions `31233974461` |
| Production smoke | PASS | GitHub Actions `31233974447` |
| Frontend | PASS | Vercel `dpl_3NguzZwuTjvDDjFYfRnmzJSvFso6`, `READY`, alias `app.kml.kz`, exact patch |
| Browser regression | PASS | публичная ссылка отсутствует; operator form пустая и noindex; реальный вход и logout успешны |

## Demo reliability release 2026-08-08

Application patch `09612c270ae620226351c4d0444887c6be19faf4` устраняет
расхождение между фиксированным demo-обучающимся и очищаемыми sandbox-данными:

- `student` demo-login под блокировкой строки идемпотентно проверяет наличие
  назначения на опубликованный курс;
- при отсутствии назначения выбирается established опубликованный курс tenant,
  создаётся immutable release для legacy-курса и одно enrollment;
- если в demo-tenant нет ни одного опубликованного курса, вход закрывается
  явным `503`, а не открывает пустой кабинет;
- публичный экран предлагает только разрешённые production-роли
  `methodologist` и `student`; запрещённая backend роль `admin` больше не ведёт
  пользователя к ожидаемому `404`.

Release evidence:

| Контур | Состояние | Подтверждение |
|---|---|---|
| Application CI | PASS | GitHub Actions `31233221911` |
| Frontend | PASS | Vercel `dpl_Afzc1MtrfNPDuNG5mknmb5AyRjLN`, `READY`, exact patch |
| API | PASS | Render `dep-d9r8k4lbedkc73feri9g`, `live`, exact patch |
| Production data repair | PASS | demo student назначен на «Охрана труда для офисных сотрудников»; повторный dashboard вернул один enrollment и четыре урока |
| Browser smoke | PASS | `/login/demo` не показывает admin, student открывает `/my-courses`, видит курс и первый урок с AI-ассистентом |

Локально прошли 927 backend tests, 249 frontend tests, TypeScript typecheck и
Next.js production build. Исправление не меняет миграции или worker-код.

## Acquisition release 2026-08-07

Application patch `4d5cc7e9c8f9ccc9f196ae08276a5f47d650c1a7` сохраняет
рекламную атрибуцию от публичного лендинга до trial-регистрации и lead:

- `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term` и
  `referrer` проходят через `app.kml.kz/register-tenant`;
- атрибуция регистрации сохраняется в tenant settings, `TenantLead` и audit;
- demo/pricing/ROI lead сохраняет CTA section, plan и контекст оценки;
- backend ограничивает длину каждого публичного поля; production validation
  smoke подтвердил новые `utm_content` и `source_section` без создания данных.

Release evidence:

| Контур | Состояние | Подтверждение |
|---|---|---|
| Application CI | PASS | GitHub Actions `31166627289`: все 7 jobs passed |
| External smoke | PASS | GitHub Actions `31166627743` |
| Frontend | PASS | Vercel `dpl_9gwdhcPPXrgyW5yy3JLzRh98bU3M`, `READY`, alias `app.kml.kz`, exact application patch |
| API | PASS | Render `dep-d9qqi0c9v7es73ffqg60`, `live`, exact application patch; health `ok` |
| Landing | PASS | отдельный repo commit `a7b83855693642186d43ad9b35c79d9b2dd503d6`, Vercel `dpl_8zoX4aLGoDntNFvutwxpTQGLdNpn`, `READY`, aliases `kml.kz`/`www.kml.kz` |
| Landing QA | PASS | RU/KK, privacy, canonical/hreflang, JSON-LD, UTM CTA и отсутствие снятых legal/commercial claims проверены в production |

Для Vercel frontend и Render API commit-hook не создал deployment после push,
хотя Git integrations и auto-deploy включены. Оба deployment были запущены
через официальные API на точный проверенный SHA. Причину пропуска webhook нужно
наблюдать на следующем release; это не изменило содержимое текущего релиза.
Worker-код этим patch не затрагивался и не переразворачивался.

## Текущий production release

P1-контур и bounded document/AI pipeline выпущены в production на application
commit `c4a5eb8bf58989eff4f4338272dc68941bd416bd`:

1. append-only события обучения и проверки знаний, correction, revocation и
   legal hold;
2. purpose-bound email OTP для подтверждения конкретного результата;
3. learner own-read API и возобновление незавершённого подтверждения;
4. индивидуальные и групповые PDF/ZIP из журнала методолога;
5. tenant procedures с activation gates для acknowledgement/attestation/admission;
6. restricted immutable evidence share с expiry/download cap/revoke/rate limit;
7. retention policies, persistent cursor и bounded dry-run/manual purge;
8. bulk invitation Celery delivery с lifecycle/provider id/errors и manual fallback;
9. Telegram Redis Lua one-time atomic consume и production fail-closed.
10. локальный гибридный конвертер документов: MarkItDown 0.1.6 для Office и
    PDF с текстовым слоем, Docling для сканов/OCR и LibreOffice для старого
    `.doc`;
11. изолированные очереди `ai`, `documents`, `notifications`, `maintenance` и
    три Celery worker с AI concurrency 2 и последовательной индексацией.
12. tenant-fair admission для AI-генерации: не более двух `pending/running`
    задач на компанию, атомарная проверка до списания лимитов, tenant-relative
    позиция/ETA в UI и стабильный `429` с `Retry-After`.

Общая dev/test Supabase обновлена до Alembic `0089`. GitHub CI, внешний smoke,
Render API, Vercel frontend и VPS Celery workers проверены на exact application
release.
Telegram webhook защищён отдельным secret token, Telegram API сообщает нулевую
очередь и отсутствие ошибки webhook, а public auth capabilities возвращает
`telegram_login_enabled=true`. Полная прикладная приёмка ломбарда с его
пользователями и документами сознательно отложена до согласованного клиентского
теста; технический release evidence не подменяет эту приёмку.

## Проверенный release manifest

Manifest относится только к указанному SHA. Более новый commit требует новой
сверки каждого контура.

| Контур | Состояние | Подтверждение |
|---|---|---|
| Application release | PASS | `c4a5eb8bf58989eff4f4338272dc68941bd416bd` |
| CI | PASS | GitHub Actions `31092967471`: frontend, backend, mypy, secrets и security gates |
| External smoke | PASS | GitHub Actions `31092967755`; после Render rollout те же API/login endpoints отдельно подтверждены HTTP 200 |
| Frontend | PASS | Vercel production `dpl_AYjE7QGd1n9hRv5tARDfvYx1WUAP`, состояние `READY`, exact application release |
| API | PASS | Render deploy `dep-d9q623bm8hqs73e1r40g`, состояние `live`, exact application release; health `200` |
| Worker | PASS | `/opt/kamilya-worker` на exact application release; `fast`, `documents`, `ai` active/enabled; Celery ping, registration и active queues соответствуют routing |
| Document converter | PASS | `docling.service` active; routing `1.2`, Docling `2.106.0`, MarkItDown `0.1.6`, LibreOffice available; DOCX/XLSX/digital-PDF/OCR smoke и 50-request digital-PDF test passed |
| Telegram | PASS | Webhook `https://kamilya-lms-api.onrender.com/api/v1/telegram/webhook`, secret token настроен, pending updates `0`, ошибок нет |
| Database baseline | PASS (dev) | shared dev/test Supabase, Alembic `0089`; коммерческий KZ PostgreSQL остаётся отдельным release gate |

## Закрытые P0

### Public auth и rate limiting

- OTP и Telegram-коды не выводятся в application logs.
- Ошибки провайдера не возвращаются клиенту.
- Все public auth routes fail closed при недоступности Valkey.
- После краткого сбоя limiter повторно подключается через 5 секунд, поэтому
  login не остаётся заблокированным до рестарта API.
- Login/register/OTP всегда ограничиваются по IP; неподписанный JWT не может
  подменить bucket.
- Invitation, kiosk, assignment-link, candidate и public lead routes также
  fail closed при недоступном Valkey; capability в bucket сохраняется только
  как hash. Authenticated bucket создаётся только из полностью проверенного
  access/kiosk JWT.
- KZ Uvicorn доверяет forwarded headers только от точного WireGuard proxy
  `10.77.77.1`; route-код не читает `X-Forwarded-For` напрямую.
- Реально применяются burst, minute и hour windows.
- Production probe: четвёртый запрос в burst получил `429` и
  `Retry-After: 10`; после cooldown endpoint снова отвечал.
- Refresh credentials выдаются только в `HttpOnly` cookie; JSON-ответы содержат
  только короткоживущий access token. В БД хранится SHA-256 хеш refresh token,
  а не сам credential.
- Каждая refresh-сессия находится в tenant-scoped allowlist. Обновление
  атомарно потребляет старую запись и создаёт новую; повторное использование
  старого token и refresh после logout получают `401`. Платформенный
  superadmin использует отдельный подписанный `platform` claim и RLS-контекст.
- Post-deploy smoke для каждого релиза auth-кода: login -> reload -> refresh ->
  повтор старой cookie (`401`) -> logout -> refresh текущей cookie (`401`).

### Активация приглашения обучающегося

- Публичный view не раскрывает полный email и показывает кадровые ФИО,
  должность и назначенные опубликованные курсы только для чтения.
- Invitation OTP отделён от обычного login OTP, привязан к invitation ID,
  действует пять минут и удаляется после пяти неверных попыток.
- Resend принимает production-запрос отправки кода; при ошибке доставки код
  удаляется, а API возвращает контролируемый `503`.
- После успешной проверки фиксируются `email_verified_at`,
  `verification_method=email_otp`, IP и User-Agent; существующая карточка
  сотрудника активируется без создания дубля и изменения кадровых данных.
- `401` публичных email/invitation OTP не запускает общий session refresh,
  logout или redirect на `/login`; ошибка остаётся в исходной форме.
- Контрактный тест подтверждает выдачу refresh-cookie с `HttpOnly`, `Secure`,
  `SameSite=None`, `Partitioned` и `Path=/api/v1/auth`.
- Production smoke: public view `200`, полный email отсутствует, identity и
  один назначенный курс возвращены, request-code `200` с TTL 300 секунд.

### Trial concurrency

- Проверка и резервирование AI/JD generation выполняются атомарно.
- Лимиты курсов, обучающихся и системных пользователей защищены tenant row lock.
- Первый `TenantUsage` создаётся под тем же lock.
- PostgreSQL concurrency tests покрывают AI, course, learner и staff import.

### Backup и восстановление

- На VPS установлен только PostgreSQL client 17.10; production DB остаётся в
  Supabase.
- `kamilya-backup.timer` active/enabled, ежедневный запуск около 02:15.
- Backup хранится локально только в AES-256-CBC + PBKDF2 виде.
- Passphrase, pgpass и service env имеют режим `0600`; backup directory `0700`.
- Реальный архив `kamilya_20260727T072839Z.dump.enc`: 6 402 000 bytes,
  режим `0600`, внутренний TOC проверен `pg_restore`.
- Plaintext dump после backup не остаётся.
- Реальный restore drill выполнен в одноразовый PostgreSQL 17 + pgvector:
  Alembic `0078`, 56 public tables, агрегаты тестовых данных восстановлены.
- Portable Supabase restore явно исключает platform-owned
  `supabase_vault`/`vault` data и создаёт отсутствующую schema dependency
  `lms_app` как `NOLOGIN`. Runtime password/LOGIN на новом кластере задаётся
  отдельным provisioning-шагом.
- После drill одноразовый контейнер и локальная копия архива удалены.

### Наблюдаемость

- Superadmin console `/admin/super/operations` показывает агрегаты AI queue,
  документов, DB pool и процесса без tenant PII.
- Cleanup synthetic tenants выполняет dry-run по умолчанию и допускает
  удаление только demo tenant с фиксированным test-prefix, возрастом не менее
  24 часов и typed confirmation.
- `kamilya-ops-check.timer` active/enabled, запуск каждые 5 минут.
- Проверяются worker unit, Valkey unit, API, frontend, возраст backup,
  заполнение диска и реальный Celery inspect ping.
- Alert/recovery отправляются через Resend; неуспешная отправка не включает
  cooldown и будет повторена.
- Тестовое monitoring-письмо принято Resend.
- GitHub production smoke работает каждые 15 минут и на каждый push в `master`;
  при сбое открывает или обновляет incident issue, при восстановлении закрывает.
- Legacy `kamilya-trial-expiry.timer` отключён.

### AI-рекомендация аудитории курса

- AI-помощник методолога на экране редактора курса принимает явное действие
  **«Кому подходит этот курс?»** и распознаёт эквивалентный свободный вопрос.
- Backend строит tenant-scoped read-only снимок курса, структуры, групп,
  компетенций, правил и существующих назначений без ФИО и контактов сотрудников.
- Ответ содержит только существующие агрегированные области аудитории,
  численность, основания и ограничения данных.
- Для черновика переход к назначению недоступен. Для опубликованного курса
  помощник возвращает только ссылку на канонический `/assignments`; назначение
  выполняет методолог на этом экране.
- Production smoke на тестовом черновике вернул 47 подходящих сотрудников и
  0 существующих назначений. После запроса в БД осталось 0 `enrollments`,
  `position_courses`, `department_courses` и `organization_course_rules` для
  курса. Render request log подтвердил `POST /api/v1/ai/chat` с HTTP 200.

## Проверки кода и production-flow

- Финальный CI application release passed: GitHub Actions `31092967471`;
  production smoke `31092967755` также passed. После завершения Render rollout
  API health и frontend login отдельно вернули HTTP 200.
- Локально на том же application release прошли 903 backend tests; 36 focused
  AI/document tests отдельно подтвердили границы заголовков и course-wide
  anti-repetition contract.
- Для bounded pipeline локально пройдены 166 unit tests, 196 focused backend
  tests, 237 frontend tests и 3
  реальных document-operation integration tests на dev/test Supabase.
- На общей dev/test Supabase дополнительно пройдены критические DB/RLS suites;
  direct RLS assertion выполняется под runtime-ролью `lms_app`, а фабрики
  создают fixture-данные через владельца миграций.
- Focused backend P0 suites: 26 тестов канонической структуры штата и 17
  тестов invitation/SCORM contracts passed.
- Frontend architecture tests, typecheck и production build passed.
- Tenant/release/shell security gates passed.
- Graphify code graph обновлён после изменений.
- На VPS проверены routing и concurrency трёх Celery worker, authenticated
  converter smoke для DOCX/XLSX/digital PDF/scan, 50-request digital-PDF load,
  embedding batch из 50 фрагментов и две параллельные короткие LLM операции.
  Эти проверки не являются SLA для 50 OCR-сканов или 50 полных генераций.

## Production-приёмка первого пилота

27 июля 2026 года на production пройден удаляемый synthetic tenant journey:

1. регистрацию компании, email OTP, повторный вход и logout;
2. создание и вход `methodologist`;
3. загрузку и индексацию документа;
4. обычную AI-генерацию и генерацию по должностной инструкции;
5. review и публикацию обоих курсов;
6. ручное добавление сотрудника с каноническими `department_id`/`position_id`;
7. XLSX preview/commit;
8. правило должности и ручное назначение с проверкой идемпотентности;
9. приглашение обучающегося, получение OTP на кадровый email и принятие ссылки
   без изменения кадровых данных;
10. прохождение семи уроков и шести тестов;
11. завершение курса, проверку и скачивание сертификата;
12. JSON-журнал и Excel-совместимый CSV с русскими заголовками;
13. enforcement trial-лимитов `1/1` для обычного и должностного AI-курса,
    трёх обучающихся и двух системных пользователей;
14. удаление synthetic tenant и двух storage objects.

Все этапы завершились `PASS`. Это закрывает прикладной P0 для контролируемого
первого пилота; условные gates ниже остаются обязательными только если
соответствующая возможность продаётся клиенту.

### Evidence P0 и реальные документы ломбарда

30 июля 2026 года в production применена миграция `0081` и проверены:

1. неизменяемый `ContentRelease` с SHA-256 полного снимка опубликованного курса;
2. автоматическая привязка нового enrollment к текущему release;
3. полный immutable snapshot тестовой попытки и запрет неполной отправки ответов;
4. tenant ownership, RLS/FORCE RLS и DB-trigger на изменение evidence;
5. Render API, Vercel web и отдельный Celery worker на одном согласованном коде.

На тестовом tenant отдельно прогнаны два реальных источника ломбарда:

- PDF правил микрокредитования: исходник сохранён в object storage, OCR дал 99
  chunks, курс сформирован только по этому документу;
- legacy Word `.doc` должностной инструкции эксперт-оценщика: LibreOffice
  conversion, 17 chunks, курс по каноническому flow должности сформирован как
  3 модуля, 6 уроков и 18 вопросов.

Оба результата оставлены черновиками с `review_status=pending`. Это
подтверждает технический flow, но не заменяет содержательное одобрение
ломбардом и профильным юристом.

6 августа 2026 года на отдельном tenant `ТОО «Ломбард Сандық»` повторно
проверен реальный PDF правил микрокредитования: Docling OCR 2.106.0 обработал
21 страницу без fallback, создал 99/99 chunks и embeddings. Grounded generation
по единственному выбранному PDF создала draft из 4 модулей, 13 уроков,
13 тестов и 65 уникальных single-choice вопросов; у каждого вопроса ровно один
правильный вариант, порог 80%, лимит 3 попытки. Курс оставлен
`review_status=pending` для проверки методистом.

При приёмке обнаружено, что OCR lexical fallback сохранял пустой `chunk_id`,
хотя строки `document_embeddings` имели корректные идентификаторы. Исправлен
`VectorStore.get_all_chunks`, добавлен fail-closed guard для нетрассируемого
фрагмента и регрессионные тесты. Для созданного черновика 130 ссылок
восстановлены только после точного совпадения `doc_id`, текста и вычисленного
идентификатора; все 13 уроков теперь разрешаются до существующих строк индекса.

Повторная содержательная проверка выявила, что число уроков было приемлемым,
но четыре урока пересекали чужие тематические границы: заключительный урок
повторял общие положения, договор и обращения, а уроки о ставках, выплатах,
обеспечении и погашении частично дублировали друг друга. Черновик скорректирован
без публикации: 13 уроков и 65 вопросов сохранены, объём уменьшен с 9 580 до
7 357 слов, максимальное попарное пересечение шестисловных фрагментов снижено
с 18% до 6,9%. Десять затронутых вопросов заменены на вопросы в границах своих
уроков; у всех 65 вопросов осталось четыре варианта и ровно один правильный.
Изменённые уроки имеют `source_validation_status=needs_review`, а курс остаётся
`review_status=pending` до содержательного одобрения клиента.

17 августа 2026 года выполнен отдельный bootstrap реального tenant
`ТОО «Ломбард Сандық»` в KZ staging-базе `kamilya_staging` на Alembic head
`0111`. Импорт прошёл одной транзакцией через runtime-роль `lms_app` и создал:

- 12 сотрудников в двух филиалах по 6 человек, 4 должности;
- 2 исходных документа с совпавшими SHA-256 БД и object storage;
- 2 опубликованных и одобренных native-курса, 2 immutable release, 7 модулей,
  18 уроков, 18 тестов, 78 вопросов и 312 вариантов ответа;
- 6 правил должность–курс и 22 назначения.

Старые попытки, сертификаты, evidence-события, приглашения и временные
учётные данные не переносились; контрольные счётчики для них равны нулю.
Tenant RLS проверен runtime-ролью: при контексте нового tenant видны его 13
учётных записей (12 сотрудников и неактивный служебный импортёр), при чужом
tenant context — 0. API `/health` отвечает `ok`. На этапе bootstrap production
ещё не переключался; последующие methodologist/business smoke и cutover
зафиксированы ниже в отдельном разделе.

17 августа 2026 года создан изолированный Vercel project
`kamilya-lms-dev` (`prj_JN1xM4BMmhoHzDt6joPaCBXvOSLk`) для frontend dev-среды:

- Git repository `KamillaLMSCRM/Kamilya-NEW`, production branch проекта `dev`;
- root directory `apps/web`, framework Next.js;
- `NEXT_PUBLIC_API_URL` сначала был скопирован из действующего проекта, затем
  после закрытия DNS/TLS gate изменён на `https://api.kml.kz/api`;
- ignored-build contract разрешает сборку только для ветки `dev`;
- актуальный deployment `dpl_A3Jbt9fmYfQXowRQopQPsfs2punc` на exact SHA
  `69ef25c3383ddd35443e621618c640d708c867ba` имеет состояние `READY`;
- alias `kamilya-lms-dev.vercel.app` остаётся защищён Vercel Authentication;
  официальный `vercel curl` с автоматически выпущенным protection bypass
  получил `/login` и страницу Kamilya;
- собранный login chunk содержит `https://api.kml.kz/api`, не содержит Render
  hostname и содержит ожидаемый `/v1/auth/login`;
- CORS preflight от стабильного dev-origin через proxy возвращает 204 с одним
  набором allow-origin/credentials headers; `app.kml.kz` и `www.kml.kz`
  разрешены, неизвестный origin возвращает 400; безопасный invalid-login smoke
  дошёл до FastAPI и вернул ожидаемый 401;
- custom domains не добавлялись.

Vercel project `web` оставался привязан к `master`; на этом dev-этапе
`app.kml.kz` ещё не переключался. Dev deployment содержит только указанный Git
SHA и не включает незакоммиченные изменения рабочего дерева. Позднейший
production cutover описан ниже.

17 августа 2026 года подготовлен обратимый HTTPS ingress на proxy VPS для KZ
staging. Nginx virtual host `api.kml.kz` проксирует через подтверждённый
WireGuard peer на VM126 `10.77.77.2:8000`; `nginx -t`, reload, proxy-local и
external Host-header `/health` smoke прошли с HTTP 200. Перед изменением создан
root-only архив прежней Nginx-конфигурации, default site сохранён.

В authoritative Cloudflare создан DNS-only A-record
`api.kml.kz -> 92.38.49.167`; выпущен сертификат Let's Encrypt, активирован
`certbot.timer`, `443` слушает, HTTP перенаправляется на HTTPS, внешний HTTPS
`/health` вернул 200 с валидной проверкой имени сертификата, а
`certbot renew --dry-run` прошёл успешно. На этом ingress-этапе cutover ещё не
выполнялся: proxy-диск был заполнен на 82% (около 866 MiB свободно), а
Vercel production env и customer traffic не переключались. Затем был выдан
контролируемый KZ methodologist-доступ, выполнен business smoke и проведён
обратимый cutover, описанный ниже. Disk monitoring/cleanup proxy остаётся
обязательным операционным follow-up.

### Сертификаты

Baseline содержит версионированный PDF-шаблон, снимок данных выдачи, SHA-256
PDF, статусы срока/отзыва, предпросмотр настроек и публичную проверку по
номеру. Сертификат подтверждает внутренний результат Kamilya, но сам по себе
не является ЭЦП, государственной аттестацией или решением о допуске.

## Условные launch-gates

| Условие продажи | Что требуется |
|---|---|
| Коммерческий клиент загружает персональные данные | Создать отдельные KZ PostgreSQL/object storage, выполнить backup/restore и cutover smoke; общий Supabase оставить dev/test |
| Клиент использует внутреннюю аттестацию или допуск | Утвердить tenant-положение и форму, реализовать отдельный workflow решения комиссии/уполномоченного лица; результат теста не превращать в допуск |
| В пилот продаётся SCORM 1.2 | Пройти реальный пакет iSpring/Articulate: import, launch, resume, commit, completion, журнал |
| В пилот продаётся kiosk | Пройти privacy/auto-logout QA на реальном устройстве |
| Обещается 500 одновременных пользователей | Провести отдельный capacity test с p95, 5xx, DB connections, queue wait, CPU/RAM/disk |
| Нужен автоматический billing | До реализации использовать явно описанную ручную активацию superadmin |

Не заявлять ЭЦП, юридическое соответствие, SCORM, kiosk или локализацию данных как
закрытые свойства без прохождения соответствующего gate.

SCORM ingress must enforce a request-body limit no larger than
`MAX_SCORM_ZIP_BYTES`. Application defaults also cap ZIP file count, total and
per-entry uncompressed bytes, compression ratio, and manifest bytes; see
`apps/api/.env.example`.

## История: KZ backend cutover и прежний Vercel frontend — Lombard Sandyk (2026-08-17)

- Vercel project `web` production env использует
  `NEXT_PUBLIC_API_URL=https://api.kml.kz/api`.
- Production deployment `dpl_5fYKAQhbzgDT3PfpmtvopJq8hre5` имеет состояние
  `READY` и exact frontend SHA
  `69ef25c3383ddd35443e621618c640d708c867ba`; `app.kml.kz/login` отвечает 200,
  compiled login bundle содержит KZ API и не содержит Render hostname.
- Tenant `too-lombard-sandyk` активен в CT125, schema head `0111`; перенесены
  12 сотрудников, структура двух подразделений, 2 курса и назначения.
- Создана контролируемая methodologist-учётная запись. Её credential хранится
  только в локальном ACL-защищённом файле вне Git. Login, `/users/me`, courses,
  documents, training log и staff-structure API smoke прошли успешно.
- `kamilya-pg-backup.timer` active/enabled. После исправления проверки владельца
  временного dump ручной запуск завершился успешно; encrypted backup прошёл
  SHA-256 verification и сохранён с mode `0600`.
- Rollback-снимок прежнего Vercel production env хранится локально вне Git;
  предыдущий production deployment не удалён. Render/Supabase остаются
  dev/demo и rollback-контуром.

### Candidate assessment production verification (2026-08-19)

- Public manager и candidate routes присутствуют в Vercel production release
  `7b44f11a8b1494158609fec20c52c094a341fbc3`.
- KZ API и три Celery worker используют exact image `kamilya-api:db797fd`;
  CT125 остаётся на Alembic head `0111`, новых schema-изменений для исправления
  не потребовалось.
- На двух опубликованных immutable releases tenant `too-lombard-sandyk`
  подтверждён доступный candidate source: один курс содержит 12 тестов и 60
  вопросов, второй — 6 тестов и 18 вопросов.
- Полный удаляемый production journey прошёл: methodologist campaign create и
  activate, protected link/PIN, consent exchange, попытка, детерминированный
  score/pass, manager result и CSV. Candidate identity осталась изолированной
  от staff `users`.
- Найден и исправлен pre-context RLS defect публичного token exchange без
  выдачи `BYPASSRLS`: tenant UUID используется только для маршрутизации, а
  авторизация выполняется по полному token hash, PIN, expiry и revoke state уже
  внутри tenant context.
- После smoke campaign/candidate/credential/attempt удалены; residual state
  отсутствует. `kamilya-candidate-retention.timer` включён и активен, последний
  recovery service завершён с `success`.

Этот результат подтверждает production-работоспособность текущего candidate
assessment flow. Он не превращает score/pass в решение о найме: решение по
кандидату остаётся за клиентом.

Остаются эксплуатационные follow-up, не блокирующие вход методолога:
настроить штатный SSH/WireGuard admin path к CT125 вместо встроенной console,
проверить следующий автоматический backup по timer и добавить внешний alert на
возраст backup/health API.

## Открытые P1 release gates

### Юридические поверхности и согласия

Публичный минимум Document.KZ состоит из единого RU/KZ-уведомления о
конфиденциальности и обработке персональных данных, условий сайта и пробного
доступа, реквизитов в нижнем колонтитуле и контекстного согласия в формах.
Публичная оферта, отдельная cookie-policy, маркетинговое согласие и внутренний
приказ в этот пакет не входят. Коммерческая поставка оформляется только
индивидуальным B2B-договором и DPA из `docs/legal/`.

Миграция `0104` хранит неизменяемые версии и серверное время принятия
уведомления и условий при публичной регистрации; tenant/user ownership
проверяется триггером, RLS/FORCE RLS обязательны, а удаление связанного tenant
или пользователя ограничено до утверждённого архивирования. Публичная заявка
также принимает только каноническую версию согласия, а время фиксирует API.

Для текущего tenant основная БД, файловый runtime и резервные копии размещены в
KZ-контуре. Открытым договорным gate остаётся заполнение фактического реестра
внешних обработчиков и описание минимизированных внешних потоков (email и
выбранные AI/LLM функции; Vercel — только если фактически активирован rollback);
нельзя заменять это утверждением, что вообще
все виды обработки происходят только в Казахстане.

Durable LMS→CRM lead outbox подготовлен миграцией `0094`: публичный lead и
outbox фиксируются одной транзакцией, payload подписывается по exact bytes,
retry ограничен, а superadmin видит только агрегаты. До production release
обязательны: применённая `0094`, одинаковый webhook secret в LMS/CRM,
зарегистрированные `crm.deliver_lead_outbox`/`crm.recover_lead_outbox`,
active/enabled минутный recovery timer и smoke
`landing submit -> CRM company/contact/deal/task` с повторной доставкой того же
`event_id` без дубля. До этой проверки рабочий код нельзя описывать как live.

AI course generation uses a durable, tenant-scoped execution claim. Duplicate
broker deliveries are skipped; a failed generation is terminal and is not
automatically replayed because a replay after provider work could duplicate
cost or draft content. Operations must use the existing job diagnostics and
an explicit user/superadmin recovery action after the root cause is resolved.

Код поддерживает опциональный бесплатный LLM-пул
`ThinkingCap -> Qwen NVFP4 -> существующий Qwen AWQ -> DeepSeek`, но это не
является доказательством его production-активации. Render сохраняет
`FREE_LLM_POOL_ENABLED=false`, потому что маршрут к приватным WireGuard
endpoint-ам с фактического Render runtime не подтверждён. Перед включением на
новом API/worker VPS обязательны `/v1/models`, неперсональный completion,
timeout/failover smoke и проверка журналов без prompt/response/tenant PII.

Автоматическая bulk delivery invitation link уже реализована в коде через
Celery. Invitation сохраняется до queue dispatch; lifecycle/provider id/errors
наблюдаемы, а copyable link остаётся manual fallback. До фактического deploy
не подтверждены worker registration/parity, broker/provider behavior и
end-to-end delivery smoke.

Также остаются открытыми scheduled purge, backup retention, отдельные
commission/authorized-decision workflows и согласованная клиентская приёмка.
KZ PostgreSQL и файловый runtime уже являются частью действующего production
контура, но каждый следующий release сохраняет отдельные DB/storage gates.
OTP не ЭЦП; generic correction, completion
и quiz не создают training/knowledge/attestation/admission вне своих trusted
workflows. Остальной backlog ведётся в [`PRODUCT_BACKLOG.md`](PRODUCT_BACKLOG.md).
## KZ security release acceptance — 2026-08-22

Formal release and security verdict: **GO** for exact release
`c8381617bb510909f5a97e9de244744eee31db30`.

- `GIT-DERIVED`, `PROVIDER-CONFIRMED`: GitHub CI run `32564167526` passed,
  including full backend coverage, frontend gates, secrets detection, Alembic
  contract and disposable PostgreSQL 17 + pgvector RLS checks.
- `RUNTIME-DERIVED`: VM126 API and three workers run
  `kamilya-api:c8381617bb5`; public health returns `kz-production` and the exact
  release SHA; three Celery nodes answer ping; live Alembic is `0122`.
- `PROVIDER-CONFIRMED`: Vercel production deployment
  `dpl_9gp9F3vNmN1cxnSa5JSjnWQTKv6e` and dev deployment
  `dpl_CERmDcyPPCULfTrasWdiJHyx9wX5` are `READY` on the exact SHA.
- `RUNTIME-DERIVED`: CT125 uses PostgreSQL 17.11 and pgvector 0.8.6; runtime
  role `lms_app` is not superuser and has no `BYPASSRLS`; 77 of 77 RLS tables
  have FORCE RLS.
- `RUNTIME-DERIVED`: signed restore report
  `kz_restore_drill_20260820T170343Z.json` passed and its detached signature is
  valid. The offsite encrypted archive hash matches the signed report and
  sidecar, the proxy copy is immutable, and no restore database remains.
- `RUNTIME-DERIVED`: bounded disposable three-tenant security acceptance passed
  17 tests on synthetic data. Cleanup left zero pentest databases, containers,
  derived images and temporary files.

GitHub monitor issue `#3`, created by the pre-deployment SHA mismatch, was
automatically closed after scheduled production smoke `32565715719` passed on
the exact deployed SHA. The failed pre-deployment run remains preserved as
historical evidence.

## KZ document-upload release acceptance — 2026-08-24

Release verdict: **GO** for backend release
`d17a9206086d8557f797a13563353c406d0ce9f4`; the first authenticated production
document/course journey remains a separate owner-controlled synthetic rehearsal.

- `GIT-DERIVED`: GitHub CI run `32743293275` passed all jobs for the exact SHA,
  including 1,555 backend tests with two skipped, coverage above the required
  threshold, unit tests, PostgreSQL 17 + pgvector RLS gates, Alembic/Celery and
  tenant-security contracts, frontend checks, Python quality and secrets scan.
- `RUNTIME-DERIVED`: VM126 API and all three Celery workers run immutable image
  `kamilya-api:d17a9206086d`; exact public and private health identify
  `kz-production` and the full SHA. Application restart counts and bounded
  post-deploy error-pattern counts are zero.
- `RUNTIME-DERIVED`: production Alembic remains `0131 (head)`. No migration,
  tenant, database, blob, Valkey, Docling or frontend mutation was part of this
  deployment.
- `RUNTIME-DERIVED`: the public endpoint verifier passed. A no-credential,
  no-file request to `/api/v1/documents/upload` returned HTTP 401, proving the
  route is reachable without recreating the former edge HTTP 503 or creating a
  document. An authenticated production upload was deliberately not submitted.
- `RUNTIME-DERIVED`: rollback SHA
  `760eeb72cac972a9ff2b2763d770f9cfc31d15eb`, its image and release directory
  remain present. Timestamped backups of `compose.yml`, `runtime.env` and the
  watchdog configuration were retained. Transit archives were removed from the
  workstation, proxy and VM126.
- `RUNTIME-DERIVED`: VM126 had about 14 GiB available RAM and 8.8 GiB free disk
  after deployment. The watchdog expects the new release/image and reports a
  successful service with its timer enabled and active.
- `BLOCKED`: the current push-capable GitHub PAT receives HTTP 403 for Actions
  Variables, so an exact provider variable/readback and manual dispatch were not
  performed. The scheduled smoke workflow does not use that variable; the exact
  SHA was independently verified from the workstation and VM126.

# Trial-registration operator notifications - 2026-08-26

- `GIT-DERIVED`: commits `82f29284245acd0f2ab5cdb46741a3164c0fbb3d` and
  `80205985c43483d341d41c8be74bbf8640dc6e04` add best-effort operator
  notifications for successful public tenant registrations, independently fan
  out the complete stored application to every configured recipient, and use a
  recipient-specific provider idempotency key. GitHub CI run `32925288220`
  passed all unit, database, PostgreSQL 17 + pgvector/RLS, frontend, quality,
  release-security and secret-detection jobs.
- `RUNTIME-DERIVED`: VM126 API and all three application workers run immutable
  image `kamilya-api:80205985c434`; public and private health identify exact
  release `80205985c43483d341d41c8be74bbf8640dc6e04` and `kz-production`.
  All four application containers were running with zero restart count after
  deployment. No database migration, tenant mutation, Valkey, Docling, blob,
  frontend or CT125 configuration change was part of this release.
- `RUNTIME-DERIVED`: production `runtime.env` contains one
  `PUBLIC_LEAD_NOTIFICATION_EMAIL` setting with two deduplicated operator
  recipients. Recipient values remain runtime-only and are not stored in Git or
  command output. The post-deploy operational watchdog completed with
  `Result=success` and `ExecMainStatus=0`.
- `RUNTIME-DERIVED`: the first guarded deployment attempt automatically restored
  the previous image/configuration because the watchdog's separate expected
  image field had not yet been reconciled. The corrected guarded attempt updated
  both expected release and expected image, passed health/watchdog gates, removed
  its temporary release source and retained the prior image plus a root-only
  rollback backup.
- `NOT VERIFIED`: no retrospective Coffee Nation notification is claimed. A
  read-only production query found no current lead under the supplied historical
  slug or company-name match, so no contact fields were reconstructed from a
  screenshot and no backfill email was sent. Future successful public tenant
  registrations are covered by the deployed path. No synthetic registration was
  submitted for this verification.
- `GIT-DERIVED`: ops commit `f0ffc0abd9daceff68f552763eb65cc9406988a6`
  tracks the fail-closed KZ remote executor, reconciles VM126's exact runtime
  hostname, and records recurrence prevention. GitHub CI run `32926482727`
  passed all jobs.

## Team onboarding email and contextual-help release - 2026-08-26

- `GIT-DERIVED`: release `7bc11a9873cc0a3b136db46d1ac1e1732e205685`
  makes team-member passwords optional, keeps email-code login as the primary
  path, reports welcome-email delivery status, exposes an authorized resend
  endpoint, supports authenticated SMTP as well as Resend, and adds role/path
  contextual help for the main methodologist and team-management sections.
  GitHub Actions run `32935612145` passed secrets, quality, frontend, migration,
  PostgreSQL 17 + pgvector/RLS, DB-backed and release-security gates.
- `PROVIDER-CONFIRMED`: the exact release is READY in the Vercel production
  deployment associated with `app.kml.kz` and branch `master`; the public login
  route returned HTTP 200. The same exact SHA was independently verified in the
  dev Vercel and Render deployments before production promotion.
- `RUNTIME-DERIVED`: public and private API health identify exact release
  `7bc11a9873cc0a3b136db46d1ac1e1732e205685` and `kz-production`. VM126 API,
  worker-ai, worker-documents and worker-ops run image
  `kamilya-api:7bc11a9873cc`, are `running`, and have zero restarts. No migration,
  CT125, PostgreSQL, tenant content or blob mutation was part of the release.
- `RUNTIME-DERIVED`: the VM126 operational watchdog expected release/image now
  match the deployed identity and its timer remains active. Runtime email
  transport uses authenticated SMTP through the configured Kamilya mailbox;
  credentials remain runtime-only. API and worker-ops were the only services
  recreated for this transport reconciliation.
- `RUNTIME-DERIVED`: the existing Lombard Sandyq methodologist account received
  a code-first welcome (`sent`) and a login-code request was accepted. No
  duplicate correct-address account was created. One malformed account produced
  solely by a hidden-PTY test-input defect was deactivated through the standard
  user-management API; the valid account remains active and unchanged apart from
  the intended delivery verification.
- `INFERRED`: delivery-provider acceptance and SMTP envelope acceptance prove
  that the messages left Kamilya's application path, but recipient inbox display
  remains owner/client observable rather than independently read back by this
  release process.

## Document-grounded AI generation correction - 2026-08-27

- `GIT-DERIVED`: exact release `4de6358851dc22fadcb0a41320e4d52bad9c8069`
  aligns document-ingestion source revisions with the original uploaded blob SHA.
  Exact release `b4cca57bded652c1c4b825c2cdcb6fff4ddb27a5` deterministically
  deduplicates adjacent context-window overlap while preserving tenant, document,
  revision and embedding-space fail-closed checks. Both exact releases passed dev
  and master CI; the final release passed Python quality, unit, integration,
  PostgreSQL 17 + pgvector/RLS, frontend, coverage and secrets gates.
- `RUNTIME-DERIVED`: production Alembic is `0133`; the runtime role has
  `SELECT, INSERT, UPDATE` and no `DELETE` on the three embedding lifecycle tables.
  The previously failing verified-embedding SELECT completed under the runtime role.
- `RUNTIME-DERIVED`: VM126 API and all three workers run image
  `kamilya-api:b4cca57bded6`, are `running`, and have zero restarts. Public health
  reports `ok`, `kz-production` and exact release
  `b4cca57bded652c1c4b825c2cdcb6fff4ddb27a5`. No database migration was part of
  this final application release.
- `RUNTIME-DERIVED`: three existing production documents completed canonical
  reindexing. A disposable production AI smoke then completed architect, content,
  review, assessment and save stages and produced 2 modules, 5 lessons and 25
  Russian-language questions. The disposable course was deleted and zero invitations
  were sent.
- `RUNTIME-DERIVED`: the candidate-retention timer and operational watchdog remain
  active, with watchdog expected release/image reconciled to the deployed identity.
- **Verdict:** document-grounded automatic course and assessment generation is GO for
  controlled tenant use. Human methodologist review before publication remains
  mandatory; this verification does not authorize automatic publication or learner
  assignment.

## Protected release plane and persistent synthetic smoke — 2026-08-31

- `GIT-DERIVED`: commits `c930749b894708c8fcf9db964054c75278a2dd9d` and `1d876a0c8f19fa3c1a340c2a42d4ae4b768e95c7` add a protected, signed-bundle release-plane upgrader and preserve executable/systemd file types. CI runs `33394763365` and `33396134759` passed. The first protected upgrade stopped safely during validation because a systemd unit suffix had been stripped; no install occurred.
- `PROVIDER-CONFIRMED`: protected workflow run `33396493124` completed successfully for upgrade `RPLANE-20260831-KAMILYA-0002`. Bundle SHA-256 was `174a77f2c5e890bf9576a533eb3d0b685884be68401bc531ce12e16f5d860299`. Independent VM126 readback confirmed exact root-owned hashes, valid sudoers syntax, active release runner, absent locks and unchanged application runtime.
- `GIT-DERIVED`: smoke-provisioner correction `e650b76e16c75e87f81aa747789a9386200b33d7` respects the admin/methodologist role boundary. CI run `33397466187` and the no-op-safe KZ release run `33397802150` completed successfully.
- `RUNTIME-DERIVED`: public health returned HTTP 200, `production`, `kz-production` and exact application SHA `be35e60c2b1af1465f770375ba9ff15e8bed4d0b`. The ops-only changes did not replace the application release.
- `RUNTIME-DERIVED`: the persistent synthetic smoke tenant completed normal document upload/indexing, one AI generation, course review/publication, employee edit, group save, program/group assignment, personal link/PIN entry, 5/5 lessons, five lesson tests, terminal completion, training-log readback and certificate readback. No email, customer data, unrelated tenant, direct DB edit or fabricated evidence artifact was used.
- `RUNTIME-DERIVED`: contextual-help dialogs sampled across dashboard, candidates, journal, confirmation and retention fit a 1280x720 viewport with internal scrolling. The superadmin add-member dialog remained open on backdrop click and closed explicitly without saving.
- `FAIL / PRODUCT_DEFECT`: production assessment generation is not ready for unattended publication. The 25-question synthetic set included semantically incorrect/incomplete answer keys, missing negation/context, fragment answers, raw Markdown and a severe correct-answer verbosity cue. Human methodologist review remains a hard gate; deterministic per-question validation and regeneration are required before changing this verdict.
- `OPEN`: some methodologist links lose the bounded superadmin impersonation context; program/AI usage counters can disagree with persisted assignments/jobs; learner confirmation wording does not yet match the clearer certificate-versus-evidence contract in the journal.
- **Verdict:** release-plane self-upgrade is `GO`; the synthetic production operating flow is `GO WITH FOLLOW-UP`; automatically generated assessments are `NO-GO` without human review and quality gating.

## AI provider chain and real-document acceptance — 2026-09-07

- `GIT-DERIVED`: release `9b2fad9056e2e6f64728b99a4c31a14bfb271d7d`
  fixes the user-facing generation order as DeepSeek `deepseek-v4-flash`,
  `custom:qwen38-flash-next` / `qwen3.8-flash-next`, then
  `glm53-flash-asus` / `LibertAIDAI/GLM-5.3-Flash-NVFP4`. The legacy public
  Qwen is absent from generation routing; embedding routing is unchanged. CI run
  `34093460886` passed all jobs, including the full backend, tenant/RLS/security,
  dependency, quality, secrets and frontend gates.
- `PROVIDER-CONFIRMED`: protected no-migration release
  `REL-AI-PROVIDER-CHAIN-20260907-R3`, workflow `34093847075`, completed
  successfully. Production runs immutable image
  `ghcr.io/kamillalmscrm/kamilya-api@sha256:cf4e011f7d6f530641a1c15b666c632cbf32e0504aace6535113dd3e10b71b09`.
- `RUNTIME-DERIVED`: public and private health identify exact release
  `9b2fad9056e2e6f64728b99a4c31a14bfb271d7d` and `kz-production`. API,
  worker-ai, worker-documents and worker-ops are running with zero restarts.
  Worker-ai readback returned the exact three-provider order above and no legacy
  Qwen. A no-PII synthetic completion succeeded through DeepSeek with zero
  failovers.
- `RUNTIME-DERIVED`: a 281,596-byte Plus PDF generated a draft with six lessons
  and 19 valid questions in about 293 seconds. A 51,712-byte Lombard DOC generated
  six lessons and 21 valid questions in about five minutes. Disposable courses,
  copied documents and jobs were removed; the synthetic tenant returned to its
  exact base state.
- `PASS` (2026-09-12): VM126 reaches Qwen 3.8 through the private KZ WireGuard
  hub at `10.77.77.1:18002`; the ASUS connector relays only to
  `10.66.66.30:8888`. Model discovery returned `qwen3.8-flash-next`, and a real
  chat completion succeeded with thinking disabled. The old public Qwen is not
  part of the production provider chain. GLM remains third and requires its own
  production-route acceptance before it is treated as a proven fallback.
- `BLOCKED`: the 12,430,921-byte scanned Lombard PDF consistently returns
  `ocr_required`; the remote Docling service is healthy but the deployed source
  differs from the repository and returned HTTP 422 without a useful converter
  exception. This is an OCR integration defect, not an LLM model-selection
  failure.
- **Verdict:** DeepSeek primary and the provider-order release are `GO`. The new
  Qwen and GLM fallbacks are `NO-GO` for availability until VM126 connectivity is
  proven. Human methodologist review remains mandatory for generated courses and
  assessments.

2026-11-17 ENG078 local117F candidate: source-only two-block QA and complete local suites PASS, full native source/course/prod not accepted. Deployed DEV70e/117D and production68fc/116 unchanged until exact child rollout. No plan/schema/provider changes. CODEX_HANDOFF latest entry and CHG-SOURCE-QUESTIONS118 own current pending work.
