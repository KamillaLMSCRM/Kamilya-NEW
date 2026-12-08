## Рабочий DEV — 2026-12-08

Канонический маршрут новых DEV-выпусков описан в [runbook VPS DEV](runbooks/vps-dev.md).
Прежние облачные записи в этом файле описывают результаты прошлых выпусков.
Идентичность новой ветки сверяется с текущими API, кабинетом, worker и БД на VM126.

## Current - 2026-11-18: learner dialogue122 LOCAL; production121 unchanged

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

## Current — 2026-11-18: owner deferred course QA; client media/learner readiness checked

result: Current priority is incoming video/YouTube/presentation and learner-assistant scope; diagnosis completed, not a new release. Existing engine course QA is explicitly deferred by owner.
changed: No app/provider/billing/customer mutation. Stopped only local auto-admission waiter61384 (exact helper processes20660/23420); no furniture120B admission intent/job exists. Existing native jobs were not killed or re-created. Production118/6a234b54 unchanged; DEV120B/8b41 coherent.
verified: Production ordinary student200own history,404actual unassigned published/foreign-tenant/wrong-course lesson and nonexistent controls; MP4 MIME400. YouTube enabled=true.73API/38player PASS. Exact handler + standard client on already-paid Luna3fresh synthetic calls: explanation, cross-course refusal, no direct test-letter response PASS;29928IN145OUT17.063s. NOT native production /chat, global DeepSeek-first untouched. Private client-media-assistant-20261118/READINESS.md owns proof boundaries.
blockers: Direct video ingestion absent; PPTX images not recognized; actual incoming YouTube link not tested. Learner API permits missing lesson_id→selected-course summary, silently clips lesson7000chars. No claim of all-tenant material retrieval. Engine cash70473c0d completed draftaf67d519 with11L41Q/26ready;22old exact +4fresh. Standardsab221594 FAILED after15ready;12old exact +3fresh, cause UNKNOWN/deferred, no retry. A furniture remains NO_GO. None of these is semantic acceptance or production readiness.
next: Receive three actual client materials; first assess captions/text/visual dependence. Lesson-only/full-context gaps recorded in PRODUCT_BACKLOG; no unrequested provider/routing change. On returning to engine inspect saved standards failure before any inference; preserve15ready and approved source. Full course quality checks and conditional production remain outstanding, not abandoned.

## Historical — 2026-11-18: CONTEXT120B coherent DEV, resumed native acceptance

Exact8b41cd91c28182955c9c79ce616c62e1dc18a0be/version0.11.120 is live on DEV
API/web/soleworker f8333194, image71159d6c3b3b4c0131a9f26bb3efa07fb581d155f163e5808c66d807fa8230ad.
Controller RELEASE_OK; CI44283299795/build44281942741 SUCCESS; Renderdep-dbunphsipgvc739g6dp0,
Verceldpl_EZT2qWccRKQs7kFqxC3HjvVsw3qY READY. No extra Vercel deployment needed.
Cash70473c0d and standardsab221594 ordinary same-job resumes accepted202 on B;
22/12 ready reply hashes bound in private catalog-context120B resume intents,
no new source checks, no regenerated ready responses. Full result QA pending.
Existing paid Luna6HIGH only, production118/currentrollback116 unchanged.
Local B retained-draft model control PASS:4fresh/246472IN7697OUT155.608s, first8
replies only LOCAL fixtures. Body corrections and one compatibility card applied,
other11cards exact, no source ambiguity/review finding. Added-lesson seam proven
by owned synthetic tests; real local control integrated teaching into existing lesson.
Full native A furniture remains NO_GO; no hand edits or publication of its draft.

## Historical — 2026-11-18: CONTEXT120B local correction, no new rollout

Live DEV remains120A/07550a26; completed furniture draft9c6fba84 is NOT accepted.
ENG083 saved replay proves an added-lesson min1-schema/min3-application mismatch.
Local B aligns only the V12 emitted editor format (legacy unchanged),9033units/
38focused/quality PASS; pending fresh retained-draft Luna/editor/DEV acceptance.
Cash70473c0d22ready safely interrupted, standardsab221594 running. No paid DeepSeek
tests authorized; owner selected existing paid Luna only. Production118/6a234b54
and rollback116 remain unchanged. Current handoff owns receipts/next actions.

## Historical — 2026-11-18: CONTEXT120 coherent DEV; acceptance in progress

DEV API/web/soleworker is0.11.120/07550a263749d3177fdbd6b90ebe85096198d57a,
image73e16ed2f56a57459f4293d7ba925c77c13aa8d78c4365cc49de73baa36c9856;
controller RELEASE_OK, PRCI44267394061/DEVCI44268978534/build44268928427 SUCCESS.
Renderdep-dbumhhqfngtc73d8cstg/Verceldpl_Ggatvy7BVRk9LskFyyaX8UjL2r4A live exactSHA.
DEV public0189/settings+history unchanged, worker26f5fd7a/env edaf66e8; previous119
warm-stopped rollback retained. Existing Luna6HIGH8MiB receiver untouched.
Furniture06339b6f resumed once at safe preclaim after8ready responses, cash70473c0d
running; standards not admitted until active<2. Full semantic acceptance pending.
Current CODEX_HANDOFF and private catalog-context120-20261118 own exact progress.
Production118/6a234b54/schema0188/DeepSeek→Luna unchanged, previous116 retained.

## Historical — 2026-11-18: CONTEXT120 LOCAL PASS, DEV rollout pending

V12 candidate0.11.120 reduces same15stage furniture message bytes85.46% while all
291approved literal catalogue rows stay accessible. Fresh Luna6HIGH local blind
review and model correction PASS:4calls/303823IN12239OUT236.125s, all5lesson bodies
andother19cards exact. This reused earlier14replies only as LOCAL fixtures, not
native acceptance. Isolated Supabase0189 settings-constraint expansion PASS,
cleanup/public-schema neutrality; no public migration or provider change yet.
DEV119/224f and production118/6a234b54 unchanged; approved521 and QA621b retained.
Next: same-SHA CI/image, publicDEV schema gate, coherentDEV API/web/worker, actual
complete course timing/token/lookup and every lesson/card QA; protected production
only after acceptance. No paid API fallback, local Docker or customer-source edit.
Details: CHG-CONTEXT120 and private catalog-context120-20261118 receipts.

## Current — 2026-11-18: DEV119 furniture human-approval acceptance

DEV API/frontend/soleworker is0.11.119/exact224f51294045148d919a08ff88c470486637ee92,
image180463e28f20e67404be0972fa8883302c785392c00ef9355df4bd4e27078e44,
worker9c65c49f/envc82490e6; controller RELEASE_OK. Existing free Render service
and hobby Vercel only, no plan/resource/routing/reasoning changes. Previous118
worker retained stopped. Production stays118/6a234b54 with previous116 rollback.

Permanent DEV QA tenanta7a2c055, ordinary methodologist5187fa5f: real Excel copy
ad336f44 approved521/be228b72, working95ee5166/originalbinary00783869. Root106
human test assumptions/89products/130edits,11auto preserved; customer153cc494
and existinge445720e course remain unchanged. Source53completed replies reused,
0fresh source reanalysis. Full native Luna6HIGH course621b267a is approved and
published:5lessons20questions, release147ab54d/version1/SHA958d629e. Every body,
choice,key,explanation reviewed; one explicit HUMAN card improvement, not model
discovery.15successful responses3593279IN40860OUT/30.86min, one safe resume with
all9ready answers exact.2extra LOCAL503no text/usageUNKNOWN, no paid fallback.
All5preview tests100PASS/75FAIL,0learner attempts; published snapshot parity PASS
under restricted lms_app. No current inference/job pending. Full current handoff
and private furniture-human-course-20261118 evidence own details/limits.119 not
released to production by this task. Closeout docs are local, runtime224f exact.

## Historical — earlier 2026-11-18: source evidence118 released and live accepted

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

## Current —2026-11-18: source evidence118 LOCAL accepted; DEV rollout pending

Scoped118 fixes repeated evidence, row-only grouped replacement/history/undo and pending-only review. All53saved replies replayed with0newcalls;11safe prior edits retained,0unverified. Actual product facts remain human-owned. 8980API/1skip,1817web/197files,676critical,type/lint/build69/quality PASS. Production116 and DEV117L remain unchanged until exact118deployment/readback. No catalogue generation policy,transport cap,Codex runner,billing,provider or customer-data change is included. Current private evidence source-evidence118-20261118 in linked source-evidence118-release-20261118; prototype remains preserved in methodologist-guide-refresh-20261113.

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

## Current DEV117H / local recovery117I —2026-11-17T14:40Z

DEV API/frontend/sole VM worker exact42d587ce34d38fab073749e4c20cba958a9308b2,
117 RELEASE_OK (CI44087095015/build44088165646, Renderdep-dbu5d53l550s73a06kn0,
Verceldpl_483PTDzqsuFZhRLhtsCxorcfBvnA, worker0d8b4273/env21f9cf1d).
Native QA source235->295 is interrupted:13/19blocks,18completed requests,
0unsettled intents, original/both selected parts intact. Worker idle/restarts0.
ENG079 traceback: deferred handoff history SELECT lost DB connection outside
failure catch. Local recovery117I passes8952API/1skip/65focused/quality1004-2174;
actual295 stale/same-actor/terminal-custody/preparation proof PASS0calls0writes.
Not deployed yet. It preserves ALL H model contracts and13processed blocks.
Explicit-reference input experiment is preserved separately, NOT accepted or
included. Production116/68fc9109 unchanged; full source/course/prod117 NOT GO.
Next: exact recovery-only DEV rollout, ordinary start once on295, continue cached
work; no source re-selection, forged events, unknown retries or factual guesses.
Current detail: ENG079/CHG-SOURCE-CONTINUATION117I, I private recovery receipts.

## Historical DEV117G source checkpoint —superseded by H above

DEV API/frontend/sole VM worker exact44b7210166e5a1e94873093660f81bea25b505e3,
version117, CI44077894211/build44078925904 RELEASE_OK. Full original Excel
source recheck on F14043 completed at234: in_review/121questions/11cosmetic edits/
approvalNULL. Both selected parts/immutable original retained. G cache-only
reprojection corrects3row references with0freshcalls; no ordinary G recheck posted.
LOCAL H subject/property/scope role passes saved14(3real)/18(0false), full8936API/
1skip/31focused/quality1004-2174; requestpolicy3/projection4 are not deployed yet.
Human verified product facts remain required. Full native H source/course/all
lessons/tests and production117 are NOT accepted.
Production remains116/68fc9109 with rollback preserved; no schema/provider/billing/
customer changes. G exact DEV reconciliation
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

## Historical pre-release116 — superseded by complete116 above

Candidate116/68fc9109605fa06c195ed318f81a1ef639fcedb9 unifies known-completion
JSON recovery for normal and managed source review. Saved actual D/E replay and
the real run_analysis normal-provider custody seam pass; one format-only reissue
per document, never unknown/timeout retries. Existing completed parts replay.
Full API8885pass/1skip; focused106; quality1004/2174. DEV API/frontend/solee57f8ba2
worker exactcandidate: CI43875623476, Renderdep-dbtgcoutlv9c73fa6v2g,
Verceldpl_8QqxDec5EFet1R65bWUq9G63KiEK. Fresh ordinary-role Luna6/HIGH source
checks PASS:3useful corrections/0questions approved16; real conflicting deadlines
unchanged/1human question retained15.6calls63307IN4154OUT, usagecomplete.
Fresh DEV did not produce malformed JSON: saved replay proves that path separately.
Production remains115/8e7; masterCI43878299330/protected rollout pending. Do not
declare production GO or repeat completed calls. No customer documents/courses,
models/reasoning/plans/settings migration, DeepSeek calls or local Docker.
Private A=.release-evidence/source-json116-20261116; canonical change CHG-SOURCE-JSON116.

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

Canonical operational/current acceptance is CODEX_HANDOFF and CHG-SOURCE-AUTOCORRECT115.
Current production source-review uses guarded ingressv3/analysisv5; old approved
source histories remain readable. No customer source/course/history migration.

## Current production standalone checks114 — 2026-11-15

Production native frontend/API/three workers and DEV frontend/API/VMworker are
sourcee3f0296ddd2c50ac5df3bf4545d975282a4eef8f, version0.11.114. API/worker
image922e5ad98959487fcd55910e690b61694261096439942aae0ac8141fc745dd19;
CT125/Supabase DEV0188. Three new tables FORCE RLS, runtime lms_app no BYPASS.
Exact CI43732232759/dev43732590800/protected43732980566/native43732505736 and
canonical rollout plus independent readback passed. DEV worker5f973b83 sole/
env e71d832e...; legacy Render worker remains suspended Free, Vercel Hobby and
Render API Free retained. No provider/model/voice/reserve/billing change.

New ordinary-role standalone QA completed in permanent non-demo DEV a7a2 and
production83552 tenants: create/publish/assign/save/reload/fail/retry/pass and
version-preserving results. Production check58f9c042, assignmentb8ad6137,
attempts f3f25359=0/ac2a0575=100; currentrev2 changed question/key while employee
kept rev1 and original score. Fixtures retained. QA course/lesson/enrollment
counts unchanged (DEV125/652/17, production35/135/50); customer courses untouched,
zero model calls. Methodologist entry Courses→Knowledge checks; student entry
My tests→Standalone knowledge checks. Old course quizzes/generation remain.

Production active blue114; green112/fb4b API and stopped three workers retained
for rollback. Native114 current,113 previous/112 rollback/extras299+359 retained.
Controller4d85d234... supports0187→0188. Fresh signed restore/owned cleanup and
watchdog e3/922/oneshot/timers verified. Metadata-only closeout must preserve
immutable runtime/tag e3. Current handoff, ledger and A=.release-evidence/
knowledge-checks114-20261115 own exact receipts and retained harness failures.
Older current headers below are historical.

## Current production visual editor113 — 2026-11-15

Native CT137 frontend0.11.113 exact `37cad08cc231bc4d49d26442de2ffe672c85f61a`, masterCI43714502503/native43714546786 and canonical RELEASE_OK/independent actual QA UI acceptance PASS. Public API112b3bc independently read back; API/worker rollout, DB migration and routing/settings/billing changes were not performed. Prior schema0187/VM worker identities are preserved context, not a fresh DB/worker probe in this frontend-only task. DEV stable frontend37/dpl_WDqaS3yUrSkQPowtC5WVN4nmS4SP; DEV API bbee112, legacy Render-worker deployment and Gitdev bbee read back unchanged. VMworker108 was not touched or freshly probed. Permanent synthetic actors/tenants used ordinary methodologist roles; no customer writes/model calls. New retained unpublished QA courses: productionb24ea804, DEV6d291be5. Existing image QA courses unchanged after local picker/caption/reload.

Native113 retains112/111 and explicit299/359.110 only minimally removed with exact budget/success/recovery/independent proof; off-host recovery retained. Postdeploy free702124032B is a dated observation, not a future capacity promise. Runtime/tag stay37cad08c; final docs are metadata-only child. Updated authoring plan docs/plans/2026-10-16_ispring-functional-comparison.md and A=.release-evidence/visual-editor113-20261115/REVIEW.md. Earlier current headings below are historical.

## Current production assistant112 — 2026-11-15

API/threeworkers/nativeCT137frontend:0.11.112 exact `b3bc46986e00b1d915b2d60641adc24b8fa4e957`, imagefb4b4f2e. Protected43704968063, CI43704339066, native43704413627 and ordinary-role live tests PASS. Lossless full source/citation context and explicit whole-course model adjudication; optional existingLuna selection without fallback or global order changes. Production routing DeepSeek thenLuna remains exact previous111 snapshot; schema0187/runtime-settings-history92c636 preserved. No customer-course writes.

DEV API/stablefrontend bbee0eb6/112 accepted samecash8L31Q with nativeLuna self-rejection; all3694non-documentation Git objects equal finalrelease. VMDEVworker1084247797d unchanged. Retained QAclonece8537c2 is unpublished approved-text projection, not an ingestion/OCR acceptance. Current native112 retains111/110/explicit299+359; backend111blue/de6 rollback ready. Nativeobsolete109 alone removed with offhost accepted recovery and capacity proof. Full source/receipts/limits at current CODEX_HANDOFF and .release-evidence/assistant-release112-final-20261115/REVIEW.md. Older current-state headings below are historical.

## COMPLETE 2026-11-14T19:54:05.773902+00:00 — assistant111 released and live accepted

result: Production API/three workers and native frontend0.11.111 exact `966ad998995ab28e30a9c0f53e8a34dd6b50f116`; protected43632490804, masterCI43631590264, nativebuild43631701283 SUCCESS. Public/private/four running containers restart0 and watchdog111 independently read back. Backend108dc23/ad450 rollback retained; native previous11044/retained10991/extras299+359 retained. No migration/customer-course edit/model order/billing change.
changed: Full source-first immutable approved source + all lesson/module texts + quizzes/choices/authored keys/explanations through existing assistant. Removed input clipping; no new catalog key/cap or critic. Existing32768 editorial budget and incomplete-output422; source-checked explicit confirmation retained. Native context and existing output/application limits remain. Legacy unpinned editions visibly unavailable, never silently latest.
verified: Actual DEV blind5818char lesson/3cards found tail AND/OR and wrong key in9.292s; sourcechecked model382char correction2.576s explicitly applied to separate unpublishedQA draft, two good cards/accepted template unchanged. One redundant false-positive remark retained advisory. Actual production ordinarymethodologist QA83552ce6/course7cdc46f9: complete pinnedsource1547chars/5lessons/18questions/context39781chars64331bytes; fresh review3.430s, correct source quotations and four question keys independently checked, no false material issue in this case. History restored, 1440/390 UI checked, course metadata/structure byte-equivalent after review. Three fresh modeloperations total, conservative USD0.4109346 reserved under approved0.50; actualtokens/invoice/returnedmodelalias UNKNOWN. Runtime routing5 DeepSeekFlash primary/Luna5.6 reserve unchanged; no tenant override.
blockers: None for this assistant task. Not a full fresh generation or autonomous quiz-edit acceptance. Original cold/cleanup harness failures preserved; no unknown model request or duplicated inference. Existing short output/handoff limits and model false-positive risk documented.
next: No further deploy/model call required. A=.release-evidence/assistant-context111-20261114; root111-live-acceptance.json, prod111-browser-acceptance.json, prod111-independent-acceptance.json, native111-technical-readback.json, prod111-final-readback.executed.json. Retain DEV e39189a4 negative-control draft/wrong key and untouched standards parent. DEV semantic sourcea9 equals all application/scripts/workflow blobs in966; no regeneration for metadata-only child. Current DEV API readback NOT_VERIFIED_AT_CLOSEOUT; DEVworker1084247797d unchanged. Old header blocks below are historical.

## Current assistant111 DEV capability — 2026-11-15

DEV API and stablefrontend exacta9b16911/0.11.111; APIdep-dbsaploae00c73d2gbp0/frontenddpl_53sqHsCMzUxihqEnT9QdFSF6e7gf. Production API/workers108dc23/ad450 and nativefrontend11044 unchanged; DEVworker1084247797d unchanged. Assistant source-first full pinnedcontext, tests/keys/explanations; no schema/config/provider/resource change. Actual blind DEVerrors detected and sourcecheckedmodel correction explicitly applied to separateQA draft; source template untouched. Full evidence/budget/remainingrelease gates at CODEX_HANDOFF top and A=.release-evidence/assistant-context111-20261114.

Canonical DEVmethodologist: fixed documented methodologist@kamilya-dev-qa.example.com with primary.env DEV_QA_METHODOLOGIST_PASSWORD, exactactor5187fa5f-c046-4e35-945e-5c95f469a886/tenanta7a2c055-fb0b-4f38-b17c-3ee47dd6cfb0. Do not infer identity from DEV_QA_METHODOLOGIST_EMAIL: currentvalue belongs to another fixture. Verify role+tenant+actor before requests/mutations; login TokenResponse.user.user_id and users/me.id are different DTO fields. No credentials or account settings were changed to resolve this QA harness mismatch.

## Current guide navigation frontend110 — 2026-11-14T07:05:12.325146+00:00

Native production frontend, stableDEV and reserve: `44a4e203be72eaa57ae0e1511933d453c0a23317`, version0.11.110. API/workers remain0.11.108/dc23; Gitdev remainsdc23. DEVdeployment `dpl_FhPjvHoEzJGdrMgrqKwkBaNFP72K`, reserve `dpl_EWoTcQsHmyf75CHKFzr49G5BPyMz`; previous109deployments READYretained. Native immediate rollback109/91f and older108/dc23 plus explicit299/359 recovery retained. Only obsolete86andmatchingstagepair removed under standingminimalrecoverablecleanup after finalartifactbudget proof; offhost recovery retained, no furthercleanup.

Guide step times now use actualencodedMP4 clip boundaries, roundedup to ms; originalnominalWAV offsets could land in the previous scene. RuntimeHTMLonlytimestamps/labels changed, all32media/audio/captions/textguide andJS/CSP unchanged. ActualLOCAL/DEV/production33steps/8chapters/42pixelchecks andnormalPlay/paused/390px accepted. SourceSCA nowpinsdnspython2.9.2; noAPIdeployment in this frontendfix. Exactreceipts andtruefailedattempts in CODEX_HANDOFF/TEST_RUN_LEDGER and .release-evidence/guide-step-seek-20261114/root110-final-readback.json. IAB became unavailable afterdesktopupdate; actualdeployedQA used installedChrome157 withfreshisolatedprofiles, not the user's signed-in session. No browserplugin/globalconfig change.

## Current methodologist instruction/help frontend109 — 2026-11-13T17:04:48.037324+00:00

Native production frontend and stable DEV frontend: `91f359cd36ca2ea9a1cce6bd2e53e068003bb612`, product0.11.109. Production API/workers remain0.11.108; this was frontend-only, no database or business-data changes. DEV project existingHobby `kamilya-lms-dev`, current `dpl_FAXBhSJhnVfFNN4EvhnGSZPDyPJN`; original108deployment retained. Gitdev remainsdc23; API/worker unchanged. Reserveprojectweb also exact91f/READY. Actual ordinary synthetic methodologist help/media accepted.

Eight new Qwen syntheticmale videos/33source screenshots and six localized help topics were authored by ASUS DeepSeek. Isolated Qwen TTS on `gx10-4` is an offline media-production tool, not an LMS runtime dependency; see [ASUS guide TTS runbook](runbooks/asus-guide-tts.md). Native109 retains108/86/explicitextras; only recoverableobsolete85 removed under standingcapacity authority. Full evidence/currentadvisory in CODEX_HANDOFF and TEST_RUN_LEDGER. Unknown Vercel preview origins remain forbidden by CORS; do not interpret a generic login message as password failure or expand origins for QA. StableDEV origin login works with the canonical documented QA identity.

## Auxiliary narration tool, 2026-11-13

Owner-authorized Qwen3-TTS installed in an isolated CPU-only venv on existing
GX10-4 (`gx10-a721`, pinned SSH alias `gx10-4`, `10.66.66.7`). Task prefix:
`/home/gx10-4/.local/share/kamilya-guide-tts-20261113`. No public service or LMS
runtime dependency; production/DEV providers unchanged. One synthetic male voice
sample synthesized and transcribed successfully; full tutorial media is not yet
accepted or deployed. Exact versions, limits, usage and recovery:
[`runbooks/asus-guide-tts.md`](runbooks/asus-guide-tts.md). Existing GX10-7 DeepSeek
remains the owner-selected content writer; root only reviews/integrates/releases.

## CURRENT 2026-11-13T08:07:43.005792+00:00 — production 0.11.108 accepted

API/threeworkers/nativeCT137 frontend exact `dc23b69cf5d1b5af4a85a21a064472bec98adfd4`, image`ad45056c84cf5a369c8cd1d437f1d5a5544ae1be9f44593f80549cfd9d594a7d`, activegreen/restart0/schema0187. Actual protected image also accepted in DEV; soleworker4247797d. Production107blue/native86 rollback retained. Same107-generated syntheticcourse7cdc46f9 completed on108 through real methodologist review/publication, QA018 assignment via link/PIN withoutemail,5lessons18answers/5quiz100%,activecertificate/publicverification/PDF/journal30columnCSV. Originalteaching content/source18 unchanged; six Lombard cohorts unchanged. No modelcalls108 or clientwrites. Full details and restore-helper BLOCKED/UNKNOWNfinally + separate bounded readiness reconciliation are preserved in current CODEX_HANDOFF; do not infer executedapplicationrollback or fresh108 generation. Prior current headers below are history, not current topology. Standing recoverable minimum cleanup authority is committed inAGENTS/OPS012; actually removed only obsoletefrontend82 and stoppedDEV104 after preservation/recovery proof. H18/production108-closeout/final-course-proof.json and prod108-closeout-read.executed.json.

## CURRENT 2026-11-13T05:55:35.368558+00:00 — LOCAL108 accepted; production107 content GO, live approval blocked

Production107652393db/image08fd and nativefrontend86 remain active; source107/new5L18Q contentGO but fullflow notaccepted: source review409 due ENG072 serializer manifest defect. LOCAL108 fixes metadata buckets and exactreceipt-only legacy reading without source/course/history rewrite, prompts or newinference. Fullbackend8799PASS1skip, web195files1766PASS, final67pagebuild/type/scopedlint/quality1004-2174/version20PASS; saved3native+newprod manifests recovered0calls. ActualDEV108 and protectedproduction/nativefrontend108 remain pending. Ownernewcourseauthor/dates and recipientfirstassignment UX included. See latestCODEX_HANDOFF and H18/local108-root-review.json; do not use older statusheaders asruntime truth. Standingroutinecleanupauthority inAGENTS/OPS01213Nov preservesalllive/currentrollback/extra recovery/DB/volumes/customer/backups.

## CURRENT cleanup authority — 2026-11-13T05:54:23.583420+00:00

Owner13Nov explicitly authorizes routine needed VM126 cleanup without waiting for each new manifest. Follow AGENTS.md section «Плановая очистка места» and OPS-012: stopped obsolete no-volume DEV copies and unreferenced local images with exact registry recovery proof; preserve live production/DEV, current rollback+extra recovery, all DB/volumes/customer files/backups/evidence. No force/prune, billing, threshold or running-service changes. Historical per-batch confirmation requirements below are superseded only within this bounded scope.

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

# Local candidate100; deployed DEV99b and production90 unchanged — 2026-11-12T10:20:45.646640+00:00

V9 candidate100 passed retained three-document editor controls, not fresh full native acceptance. New admissions selected locally; deployed DEV still c04/version99 and production16504/version90. Current exact state/source hashes/processes/gates at CODEX_HANDOFF top and CHG-L100K–O; ENG064 owns finding-custody defect. Pending model evidence is unverified, never human approval. No external model process now. Three fresh LunaHIGH DEV courses then same approved finalDeepSeekUSD1spent0 and protected production/live remain mandatory. Old paragraphs below historical.

# Current DEV99b deployed; editor investigation local — 12 November 2026

DEV 0.11.99 (`c04c536dd890815fe648110271f9ac437301f6e3`) is deployed with the sole VM worker and attested image. CI and deployment passed; content acceptance did not. The first fresh full standards course is preserved as NO_GO. No fresh PDF/cash99b acceptance or DeepSeek/prod release is claimed. Production remains0.11.90/16504ca0 with prior frontend86. Current exact identities, active processes and next gates are at the top of CODEX_HANDOFF.md. Editor-only saved controls and rejected attempts are in CHG-L100A–G and .release-evidence/independent-editors100-20261112. Historical statuses below do not override this state.

# Candidate99 local; deployed DEV98r and production90 unchanged

Newunit-scopedreading/addressededitors V8 locallypassed8203unit/193critical/quality1004-2174 and independentintegrationreview. SavedPDF16L63Q contentGO isLOCALonly. Threefreshfullnative99courses, DeepSeek andproduction/live acceptance remainOPEN. CurrentCODEX_HANDOFF andCHG-L99E ownexactidentities/processes; olderstatusesbelow historical. No migration/provider/plan/customerchanges.

# Candidate94 local GO; deployed DEV remains93 — 2026-11-11

NewV5 has sourceplan/author/teachingdelta/carddelta, actualinputisolation plusimmutableexactspanedits. Same native93 retainedstandards3L11Q independentlyLOCALGOafter2LunaHIGHcalls38463IN1651OUT37.532s. Full8088/critical96/baseline1004-2174PASS, graphrefreshcomplete. DEV93 exact87f5/15cc remainsrunning, production90/nativefrontend86 unchanged; fresh94threecourses/provider/prod gatesOPEN. Noactivejobs. Currenthandoff/H11 own exactreceipts; ownerauthorizedadditional$1finalDeepSeekcycleunspent.

# Current DEV93 deployed — 2026-11-11

Exact87f5e500/version93 API/web/soleVMworker15cc/image85b42e65 passedcanonicalRELEASE_OK. Old92/ad816retainedstopped;production90/nativefrontend86 unchanged. Exact8cachedimagecleanup authorized andpassed/all94preexistingcontainerspreserved;8.92GiBfree/81%. Native standards job3f2745cc running; fullthree-course/provider/prod/live acceptance OPEN. Currenthandoff/H10 own exactprocess/receipt pointers; previouscontour paragraphs historical. Separate newDeepSeek93$1authority recorded/spent0.

# Current 93 local acceptance and rollout boundary — 2026-11-11

Candidate93 uses three owned source-unit plan/batch-author/ordinary-editor stages, full approved literal source and typed original-body/image provenance. The retained cash result is independently LOCAL content GO10L30Q/10images,1fresh Luna6HIGH editor44038IN7712OUT142.562s. Prior failures and rejected extra critic remain recorded. Fresh three native DEV93 courses and production are not accepted. Current handoff owns exact runtime/process/rollback identities; historical sections below do not override it.

# Журнал изменений движка — обязательный маршрут

Currentcandidate93LOCAL:3owned stages plan→batch author→ordinary editor;
full approved literal source once, plan navigation not semantic access/count
boundary, source before draft; oldV1/V2 frozen. Current source-first retained
cash control runs H10/retained-course03/b/session1998; do not duplicate. Prior
editor restored10L30Q but still NO_GO on accountant example/action and misplaced
duplicate image. DEV remains92/20a5, production90 unchanged; no93commit/deploy.
Current details and exact next gates in top CODEX_HANDOFF and CHG-L93D–G.
Older statuses below are historical, not current acceptance.

Current13:18UTC11.11: LOCAL93C one literal standards II-category unit +exact
dependencies passed author→ordinary editor independent content QA,2Luna6HIGH
calls26603input3666output/74.406s modeltime. Four questions had no established
key error already after author. No hints supplied to editor; no additional critic
cascade. Exact outputs/initial reviews/withdrawals in H9 unit-controls-04/05,
history CHG-L93C and10-record per-model control inventory. Manual selection is
NOT automatic segmentation/full3courses/nativeworker acceptance. DeployedDEV92
and production90 unchanged by local controls. Older12:30 status below is history.

Перед изменением кода, правил, промптов, ролей, условий или policy движка читать
[GENERATION_ENGINE_CHANGE_HISTORY.md](testing/GENERATION_ENGINE_CHANGE_HISTORY.md)
и сверять соответствующие записи с текущим dispatch/worker-путём. Правило и
обязательные поля закреплены в `AGENTS.md`, раздел «История доработок движка».
Каждая доработка имеет отдельную запись, включая локальные/отклонённые варианты;
с11.11 там также ведётся реестр каждой обработки документа по модели/версии:
input revision/hash, engine/policy/snapshot, actual model/reasoning, run/stage IDs,
fresh/cache usage, time, output hashes, semantic verdict и сравнение с предыдущим
run на той же редакции. UNKNOWN и неудачи сохраняются, extraction/edit/review/full
generation различаются. Правило intent-before-call/result-after-QA закреплено в AGENTS.
старый модуль, оставшийся в Git, может не вызываться новым путём. Журнал дефектов
`GENERATION_ENGINE_ERRORS.md` и журнал прогонов `TEST_RUN_LEDGER.md` сохраняют свои
отдельные назначения. История не заменяет текущую runtime/release-проверку.

# Current restoration candidate — 2026-11-11

Update12:30UTC: DEV92/20a5d281 is live/soleworkerad8161e5/imagecee38266, but its
two fresh courses FAILED full semantic review. Cash was not submitted after the
shared failure; no jobs/models/controller remain active. LOCAL93A thin adapter
restores old v16 DEPENDS/counterexample logic, not yet worker-selected. One saved
standards whole-bank control found missing scope without target hints; positive
and cross-document controls still needed. Per-document/model/version run registry
is now mandatory in same canonical history (18recoveredruns/50stage records plus
new controls); exact native92 expense is logged and not mislabeled improvement.

Canonical progress: `docs/testing/2026-11-11-engine-restoration.md`, CHG-L92C/D/E/F
and current handoff. LOCAL92 restores actual scoped edit, unresolved finding
retention, current approved-source projection and key-blind option reading with
separate explanation review (5roles). Failed worksheet and failed example guide
are explicitly rejected; do not repeat them. Saved PDF blind repair and cash
addressed repair passed independent content review. H8standards changed only
missing location in one stem; detector attribution is separate explanation review,
not the blind option reader. Three fresh native DEV92 courses/release still open.
Production90 and DEV91 remain as below; old pending-worksheet text is historical.

# Previous verified contour and local candidate — 2026-11-11

Production remains accepted90 exact16504ca0/native frontend86 exact44dc1134. DEV91 exactb71b89f6 has healthy API/web/sole VM126worker and three completed native courses (20lessons67questions/10originalcashimages), with source/custody/API/assets readback. It is NOT semantically accepted: source conditions, a compound duty and obsolete history contamination remain documented in ENG-058. LOCAL dirty92 separates lesson bodies from visible question cards and removes replaced historical quotes from model context while preserving all approved interpretation reasons and the audit record. Retained standards correction passed independent review; the first PDF correction did not. A source-to-lesson worksheet is being added inside the same content-audit call. Follow current CODEX_HANDOFF for exact IDs, active work, evidence and unresolved gates. No production/provider/customer mutation or new paid DeepSeek call in this phase.

# Current local experiment — 2026-11-11

Production90 acceptance belongs to exact16504ca0/backend image7d5ff388 and native frontend86/44dc1134; see the accepted report in `C:/Kamilya New/Kamilya-NEW/.worktrees/engine-author-transport-20261110/docs/testing/2026-11-11-engine90-production-acceptance.md`. The new isolated `simple-course-editor-20261111` worktree starts from that source and is LOCAL ONLY. Its three meaningful model stages (direct-source author, source-to-course reviewer, addressed editor) replace the experimental semantic cascade. The lossy model-outline prototype was rejected. Ordinary persistence/lease/source approval have local integration tests, but deployed DEV is not yet tested. `docs/CODEX_HANDOFF.md` owns live process/evidence pointers. Older contour paragraphs are historical, not current provider truth.

# Historical: Candidate90 and held DEV89 response — 2026-11-11

DEV89 API dep-dbps7m8u01pc7392gl6g, web dpl_7jZ7KNPZYkVeq8w8L3FebU7hfgeL and soleVMworker203533a0 are exacta23/live/ready. One native cashjob75472d90-ee35-4768-9377-779365a13fca holds a complete author reply after JSONB tuple/list custody comparison failure; no duplicate generation or manual marker clear. Candidate90 fixes that deterministic representation and controlled owned replay; local tests/realDB SELECT-only codec and isolated helper eligibility PASS. It is not yet deployed. Production88/frontend86/client courses unchanged. Cache7 exact copies removed safely/all88then-currentcontainers preserved; disk82%/9.18GB. Follow current CODEX_HANDOFF for the exact continuation.

# Engine89 rollout continuation, 2026-11-10

Candidate a23b4f30/version89 on dev has exactCI42855930375 and attested build42857271379/image7ed30c54...9d0a. Protected DEV env staged; production88/frontend86 and all client data unchanged. Sole VM DEV worker88 remainsrunning, Render API provider source88; current89 native acceptance not started. Pulled candidate image passed component/source checks, then final capacity gate stopped at free6292652032bytes/87% used. Exact7 recoverable unreferenced-image cleanup is prepared, independently reviewed and awaiting owner approval; no cache removal or worker handoff occurred. Canonical handoff owns exact script/receipts and next steps. No active inference.

# Current contour — 2026-11-10T14:04 UTC

Production88 exact8a2d91b730b96c3f65a23d1290066408fd881140/API+3blue workers a77bd173...0b6/schema0187; native frontend86/44dc1134. DEV88 exactsame source, one VM126worker dd74dcca...f243/597aabf8...acea, RenderFree/VercelHobby unchanged. Signed backup/isolated restore and independent r139 identity/settings/RLS/watchdog/rollback/reserve checks PASS. Both NEW Lombard PDF2493476d8L32Q and cashb05421bb8L31Q/10images are published after disclosed manual review; oldsixcohort hashes unchanged. All cash8previewtests100%,0new employeeenrollments/attempts. Productioncostupper0.5563668, remaining0.2800332; no owned active inference. Exact IDs/evidence/limits in current CODEX_HANDOFF. No autonomous-perfect or100page claim. Untracked author-null prototype is excluded from deployed88.

# Current contour — 2026-11-10 12:45 UTC

DEV exactde6234d0/version87 accepted: Render dep-dbpgus5bedkc738nf8eg/live, Vercel dpl_ARao96jK9kUJzPXmGsNExAaJFygp/READY, sole VM126worker f75701ec...44fe/imagef45a1bd...953c/restarts0/unless-stopped. Old8c retained stopped for rollback; no new paid model calls. Production API+3workers85/7f/schema0187 and native frontend86/44dc remain. Actual production ordinary editor expiry/recovery passed without business writes. Protected87 failed before build/deploy because release notes were missing; preserve tag/release and prepare new88 package, application runtime unchanged. Canonical handoff owns exact evidence and active-process details.

# Historical contour — 2026-11-10 11:45 UTC

Production API+3workers85/7f062b46/schema0187 remain unchanged. Native frontend86
exact44dc1134 is independently deployed/read back; current85 and previous82 plus
protected recovery retained. NEW client manual PDF course2493476d is published8L32Q,
all8previewtests100%, old281users/23enrollments/8courses/71lessons hashes unchanged.
This worktree candidate87 repairs a source-editor opaque Unicode alias; its local
compile/tests pass, DEV/protected backend production and cash continuation remain
open. No active inference; cashfailed102 retains10images/12completedcalls. See current
handoff and generation error journalENG-054 for custody/cost/exact evidence pointers.

# Historical contour — 2026-11-10 09:46 UTC

- result: Protected backend workflow42785811949 SUCCESS; production API and3green workers run7f062b46d49a8e5ddf81e53d9b3b54bc8ffcfde8/image14e811fe...ca51, DB0187. Native CT137 frontend independently returns exact7f, all4flags true. Release440120463/tagv0.11.85; master/dev exact7f independently read through project account. P1/P2 is actually deployed; earlier pre-deploy records below are historical.
- changed: Installed controller4c96e615...6917 after exactCI and protected master workflow42784079508. Native artifact42780644349/13745592788 deployed via frozen packet619b1dd7...d48. Watchdog85 identity updated, thresholds/other bytes unchanged, timers active; old83image/blueAPI retained and oldworkers stopped by controller. Native immediate rollback82/ae11, additional78 retained; oldest76 only cleaned with off-host recovery proof. Existing client records untouched.
- verified: Public API health7f/0.11.85 and app healthz7f; API+workers running/restarts0. CT125 runtime lms_app no superuser/BYPASSRLS; settings/history FORCE RLS and same combinedSHA92c63625...3ff. Actual post-final-artifact owned restore0187 passed RPO596s/RTO19s/131tables/127FORCE and old83read compatibility; all disposable resources absent. Exact DEV7f independently accepted. Full local frontend1744tests/49browser scenarios and42controller tests passed before shipping.
- verified: One ordinary production synthetic upload01525d29/source575aca0f...b93, approval3fc233a7/revision18, job55a9da8c completed native course d96916cc-4788-403a-b411-a880ab8f19dd in178s:2L7Q28choices. Root and blind Terra reviewer accept all12sourceatoms,7keys/explanations/exactquotes;0manualcontentedits. Source model raised2unnecessary unspecified-form holds; methodologist retained original with explicit grounds,0source edits. Source3calls2776in6896out +native5calls18028in32417out, upper$0.0534168. Owner explicitly reallocated remaining$0.8364 of additional$1 to this production cycle and2newLombardcourses. PreviousDEV$0.1635153; combined$0.2169321, productionremaining$0.7829832. Actual model alias remains UNKNOWN in native metadata, providerDeepSeek; no claim of actual returned alias. Both quizzes/course approved and published through ordinaryUI; one existing QA learner enrolled link+PIN/noemail, both tests passed100%; final course completion/PDF/cert/journal still in progress.
- blockers: Real browser editor after15min had401 on bare-fetch course/structure reads; independent same-actor fresh login GETs200 and normal reload/refresh restored editor. Local GET-only session-fenced helper and tests added; root integrated4readsites, NOT deployed yet. Mutations are not auto-replayed. Generator returning from sourceapproval clears course-intent/audience (existing UX, re-entered identically; no new generation). No new client course created yet. No duplicate inference. Do not label full goal complete.
- next: Complete current synthetic learner/PDF/cert/journal acceptance; create only TWO NEW authorized Lombard PDF/cash courses and review all content/media within remainingcap; preserve old courses/users/history. Finish local/DEV/production GET-expiry follow-up separately, exact release proof and final watchdog/rollback readback. Evidence: .release-evidence/frontend-p1-p2-release-20261110/production-qa, native-usage-r19-executed.json, native-execute-r12.json, ops-finalize-r13-executed.json. Preserve all failed84/r10/reader receipts; do not retag85.

# Current integration — 2026-11-10

Isolated frontend-p1-p2-release-20261110 candidate85 combines accepted engine source with P1/P2 frontend and the exact release-controller0186-to-0187 epoch. Local1744frontend/42controller testsPASS; built-browser/DEV/prod gates tracked in current handoff. Protected84run42778231944 failed manifest validation before deployment; published84tag is immutable. Fresh privileged read-only installed controller27bab7b074b1e75f0dbe6f8b98e6f075353595ff475c02c1fb1b57624ef9330c; production83/466e0f90/blue/schema0186 and frontend82/ae11 remain unchanged. Original user's frontend worktree preserved. No active inference.

# Verified current contour — 2026-11-10 07:30 UTC

DEV exact e9f47df36f7cdee3d622be55c3da76e9259f2149: API dep-dbpbijnf3r2c73fmdjc0/live, web dpl_37UkYqm9oqrBs27FT6ouNGUkJh8R/READY, sole isolated VM126worker8ca48b3e...12be5/image0109b876...94f8f/schema0187. Native DeepSeek course4L16Q completed; two independent QA scope findings corrected by addressed model proposals and native API readback, not autonomous discovery. New additional$1 budget spent no more than$0.1635153 across11completed calls; prior experiments excluded. No active inference. Production remains83/466e0f90/blue/schema0186; native frontend82/ae11c4d3 unchanged. Actual signed restore/isolated0187/old83reader proof passed, all owned temporary data absent. Release backup freshness, protected backend/native frontend deployment and live acceptance still open. Current handoff owns exact process/receipt details; older contour paragraphs below are historical.

# Current DEV context — 2026-11-10

DEV exact4a3ec606: API dep-dbp5mobm8hqs73cu6j3g/live, frontend dpl_CaivSDYvfGzMqR64DWqkcJ5sSLxj/READY, sole VM126 worker214863e098932ca241d16d066e356a83fff3b540b33a5b42f9c1f0e8caba702f/imagebda41f4326faed255be939431d1627ed0d29939c96cd92886be3808cb8812dcd/schema0187. Three fresh QA courses complete; see current handoff for content and independent-review boundaries. After Codex restart the ordinary existing IAB DEV session reads correctly. Local sidebar/reader follow-up is not yet deployed. Production remains0.11.83/466e0f90/schema0186. No new provider resources/plans or customer-course edits.

## Superseded local candidate context

# Focused v36 candidate context — 2026-11-10 Almaty

Local candidate: C:/Kamilya New/Kamilya-NEW/.worktrees/engine-focused-v36-20261110, base cbb294d8, unreleased0.11.84. Four saved-content GO does not establish three fresh DEV courses. Local full7586PASS/quality1004-2174; v36 source/course review separation preserves real source holds. Existing settings catalog/history and PendingStageJournal remain authoritative; no new environment knobs or provider resources.

Fresh read-only2026-11-09T22:48UTC: existing DEV Free API on dev, unused Render Free worker suspended/auto-deployoff, VercelHobby dev; SupabaseDEV0187 with FORCE RLS; sole VM126worker imagec836bf4d... running/restarts0. Canonical Git account KamillaLMSCRM independently read remote dev=cbb294d8 and master=466e0f90. No push/deploy yet. Current task/source/raw evidence owner is the candidate handoff; older records below are historical.

## Previous environment records

# R11 raw approved-fidelity bridge fixed LOCALLY — 2026-11-09 09:40 UTC

- result: No inference active. R10 native PDF6bb0cb20 completed/saved682d37c2:
  8L21Q,5calls203175in20742out;0manualcontent/sourceedits. All8bodies/21stems/
  84choices/keys/explanations read, exact saved projection; keys5/6/4/6, all21quotes
  literal. Whole editor passed; blind3overcomplete-answer claims autonomously
  closed by current model as verifiedNOT_MATERIAL. Three non-core advisories kept.
- changed: Engine content accepted but native automatic save acceptance FAILED:
  raw prepared-source fidelity was loaded as dataclass state, defaulting both
  verification flagsfalse. Actual approved source metadata is clean/no warnings/
  nofallback; no ambiguous source defect. R11 now validates raw metadata through
  ConversionFidelity.from_metadata. Captured historical flags retain old behavior.
- verified: Red2/6PASS→8PASS; adjacent139PASS4.83s; baseline1004/2174PASS. Actual
  immutable approval reloaded via READONLYlms_app, exact5savedmodelrequests replayed
  unchanged: cleanfidelity/verifiedquality/nohold/automaticmanifesteligible;
  0newmodelcalls/DBwrites/manualedits. No old course hold/receipt rewritten.
- blockers: DEVd58b9040/R10 and production83 unchanged. R10PDF contentGO is not
  nativeautomaticGO. Fullsuite7459PASS/1skip/7warnings88.96s; nav79774DONE/exclusionsPASS; no generation.
  Source witness/replay: native-dev-r10-pdf/source-fidelity-readonly.json,
  actual-approved-source-for-replay.json,r11-fidelity-five-response-replay.json.
- next: Finish tests/nav/docs, scopedR11commit/CI/attestedimage/exactDEV. Fresh
  three native courses (PDF again to prove actual atomic receipt; cash/standards
  not started). Do not regenerate source or manually clear old R10holds. Then
  DeepSeek within reconciled cap, protectedprod/live, TWO NEW usable Lombardcourses.

## R10 coherent literal-source candidate — 2026-11-09

Fresh admission now selects v35. Native service uses the literal approved source,
one whole-course keyed editor and physically blind option judgments; only actual
material findings authorize owned model repairs followed by current verification.
Derived source interpretation maps are not substituted for the original. Genuine
source questions, current evidence, unknown-transport fences and publication
consent remain. v33/v34 keep their exact historical path and checkpoints.

Local real-model control: 8L28Q, 112 independent judgments, three calls,
108830 input /19282 output tokens, 369.390s, no manual course/source changes.
Whole editor found zero material findings/wrong keys; blind accepted. Price UNKNOWN.
Minor administrative completeness advisory is retained, not a fabricated source
ambiguity. This is not native DEV acceptance. R9 failed scope diagnostic is separate.

Local full7451PASS/1skip/7warnings95.67s; final focused19PASS1.85s;
quality1004/2174PASS. Real stage journal preclaim interruption/cold replay preserves
completed author; unknown outcome never silently retries. Exact three retained
requests match the new driver; all22old R9request hashes still match. Graphs are
navigation-only. DEV still947afed9/R9; production83unchanged. No inference active.
Next: exact R10 commit/CI/DEV sole-worker rollout, three complete native courses,
DeepSeek, protected production/live, then TWO NEW Lombard client courses with
bounded client-only manual edits if needed. Do not overwrite old client courses.
Artifacts: .release-evidence/autonomous-editorial-review-20261108/
r10-coherent-final-three-response-replay.json and native-dev-r9-pdf/
offline-current-20261109T075955-r10-final-legacy/receipt.json.

## R9 current-editorial reconciliation candidate — 2026-11-09

DEV remains exact7bc6/R8; production83 unchanged. Native PDF completed8L23Q,
full saved content independently read; no manual edits. Old false review/source
holds retained as failed acceptance evidence. R9 local current-model reconciliation
and quote preservation pass positive/negative saved-data controls. Fresh native
assessment ordering preserves its already reviewed shuffle; legacy snapshots keep
the old projection. Current processes/gates and client follow-up authority are in
CODEX_HANDOFF. Three fresh courses/DeepSeek/protected production still OPEN.

## R8 gated local recovery candidate — 2026-11-09 04:37 UTC

No inference/test remains active. R8 full7357PASS/baseline1004/2174; canonical
isolated Supabase replay gate12checksPASS/cleanuptrue/public0187unchanged.
Known partial modelreply is retained,25of28decisions; exact23request replay
requests only missing3 without source/course edits. DEV stilldf91/R7; production83.
Current CODEX_HANDOFF controls exactR8 rollout then SAMEjob retainedbody replay.
No model query may be blindly repeated. Freshcash/standards/DeepSeek/prod GO open.

## Current R8 local recovery boundary — 2026-11-09

DEV runtime stilldf91/R7; original PDFjobc44d9fbc held, no inference active.
Complete model reply privately retained but omitted3of28decisions. LocalR8
preserves25decisions and requests only3missing, plus exact owned v34joint
retained-body replay. No manual course/source fix or unknown request replay.
Fullunit73166/isolatedSupabasegate68872/nav96050 active; source-hashed gate means
no source edits until done. See current CODEX_HANDOFF and ENG-044. Cash/standards/
DeepSeek/prod GO open; production83 and customer/accepted QA data unchanged.

## Current exact DEV R7 — 2026-11-09 03:16 UTC

Canonical controller RELEASE_OKdf91ad9e: API/web/sole VM126worker exact; image
7a76cd64, env96745f9a, CI42553953923PASS. Previousc460worker retained rollback.
Fresh native PDFc44d9fbc is active/session82058. No other inference or model replay.
Runtime prompts must remain fixed; no midjob docs push/API redeploy. Production83
unchanged. Fullcourses/DeepSeek/prod GO remain open; current CODEX_HANDOFF controls.

## Current R7 saved-model repair boundary — 2026-11-09 02:59 UTC

DEV remainsc460 R6; production83 and all accepted/client data unchanged. Local
R7 existing model-only scoped editor repaired4lessons, current8L24Q retained.
Literal current-target projection eliminated the repeated false absence claim
in this matched control;23/23 historical observations resolved by model,0material
findings after existing evidence-only model correction. Original source and
all prompts/choices/keys unchanged. This is saved-data mechanism evidence;
fresh native fullcourses/DEV/DeepSeek/production GO still OPEN. No active inference.
See current CODEX_HANDOFF, ENG-042 and autonomous-editorial-review report.

## Current DEV c460 / local R7 boundary — 2026-11-09

Exact DEV API/web/sole VM126 worker c4604a379442cb79ccb11dd489325b1126501adf,
CI42542283011 SUCCESS, attested4ef0c987…5afe, worker c019b550/rest0/1CPU/1GiB/
read-only/unless-stopped. Canonical REL-DEV-SOURCE-MEANING-C460-R6-20261109
RECONCILED after one clean-cache Render rebuild; earlier metadata/live-health
mismatch receipts retained. New R7 operational-list contract is LOCAL/UNCOMMITTED,
not deployed. Native PDF418653b8 known preclaim-interrupted/all23responses retained,
no pending/unknown; no native quality GO or DB course. Source-only R7 saved model
control PASS; course proof/edit and three full courses still OPEN. Current active
process/evidence details: CODEX_HANDOFF.md and autonomous-editorial-review-20261108.
Production remains the accepted83/runtime below; client/accepted QA data untouched.

## Current runtime83 and original-file production acceptance — 2026-11-08

Production API/three workers466e0f90/v0.11.83 image62ea4c08...7e393, blue/zero
restarts; native frontend remains82/ae11. Protected42455211137/master42454725093
PASS; independent public/private/container/CT125186/RLS/watchdog83 readbacks.
DEV API/frontend/sole VMworker466 RELEASE_OK/RECONCILED, CI42453950739,
imagee1489e49/environment9c8c19b0/workerfa9324cc/restart0; Renderworker remains
suspended/free. Production DeepSeek first/Luna reserve/routing5, noGLM, no plan
or route change. Audited source ceiling32768 revision4 only; other settings
unchanged. API rollback82/e1c retained; no migration or native frontend rollout.

Both exact owner originals completed permanent production QA tenant83552ce6:
PDF33905f00 10L39Q/certificateKML-2026-804DC4A7ECC6; cashde618fe7 8L31Q/
certificateKML-2026-8535836B40A2. All10original cash illustrations/authorization/
1440/390/fullsize, full audits,18L70Q/100%, PDFs/public verification/journal/CSV
PASS. Frozen sources/releases/original bytes unchanged; client courses untouched.
QA documents, courses, assignments and completed history retained. No active QA
jobs or local acceptance process. Limits: documentary confirmation pending,
owner questions12–15 open, native usage/cost unknown, no new three-course claim.
Full result and evidence links: CODEX_HANDOFF.md, PRODUCTION_READINESS.md and
docs/testing/2026-11-08-production-original-documents-acceptance.md.

## Historical: Current source preparation82 runtime — 2026-11-07

Production API/three workers/native CT137 and DEV API/frontend/sole VMworker
are exact `ae11c4d3a962e35405580d801a01e1e74773a283` /0.11.82. Production
backend imagee1c35ef0...763f0, green slot, CT1250186; DEV image00eb38d3...e0860,
worker7ff0fca3 with1CPU/1GiB/zero restarts. Native and backend public identities
were independently read back. Protected release42362952404 and masterCI42362271762
passed. Production DeepSeek/Luna routingrev5 unchanged; no GLM, roles/plans/voice
or reserve changes. Authoritative detail and rollback: PRODUCTION_READINESS.md.

Both requested owner files passed DEV full content/learner acceptance (12L37Q,
10native lesson images). Bounded production synthetic source→parts/image→journal
approval→native2L6Q→assignment→learner completion passed. Synthetic tenant83552ce6,
course8be3d576-bfab-44f8-afb5-31ea2166e139 is retained. Confirmation of evidence
remains separate/NOT_CONFIRMED. No full three-course independent matrix claim.
Fresh signed0185 restore, independent0186/restricted-role/RLS proof and watchdog82
identity closeout passed. API81/native78 recovery retained; obsolete native75 only
was standing-authorized capacity cleanup. Sources and customer courses preserved.

## Historical: DEV P31 retained-stage and mobile readback — 2026-11-05

Current exact DEV12d335771a29f23e16d17733271a8b805eeb9b9b API/frontend/soleVM126
worker RELEASE_OK/RECONCILED, REL-DEV-P31-RETAINED-12D33577-20261105. CI42059258101,
build42060483400 SUCCESS; attested7fafb4d00fd9, worker1fdea926 ready0restarts/
1CPU/1GiB/unless-stopped. Warm predecessor fec762b1 retained rollbackc450f1af;
all six production containers unchanged. Actual DEV browser ordinary methodologist
shows source-review draft, one approval control,390px full width/no overflow in
fresh and resized states, drawer opens/closes. No business writes in browser.
Normal oldMicroP24f0692f27 terminal quarantine verified with pending/result,
11checkpoints, known rejected response and prior reservation unchanged. Current
newMicroP31b41487fe completed11L30Q/4calls/857.6s/263654tokens and saved/read back;
after three lesson/two question human fixes, draft/pending/source holds preserved.
No oldcall replay. Native factory current rev9
still DeepSeek first/thinking enabled/low/120s; balance read only, no native
inference yet. Use existing approved QA only; no role/account/tier changes.
Ordinary fresh P31 route pending local candidate, not live. PROD66/native70,
customer courses and provider settings unchanged. Evidence/handoff as below.

## DEV P31 + design actual state — 2026-11-05

DEV exact API/frontend/sole VM126 worker c450f1af16c3887185a84bddf3d8d410007e2d6e,
REL-DEV-P31-MANAGED-C450F1AF-20261105 RELEASE_OK/RECONCILED;
CI42043304070/image42044258750 PASS. Image digest306d28634b33edaf15d3d9f5a7b68eeb15978855209072c31cc31377f5b902eb;
workerfec762b19507a021896e1a41164e20b7bc8bf22690be857b219f42bfc4f21122,
1CPU/1GiB/0restarts, oldd60 retainedrollback0a95. Full owner design96a76b8f..5fb9dcff
is integrated, source-review/recovery safeguards retained. Real native managedP31
Standards5L18Q saved in486.9s/4calls/94899tokens; one human QA correction, real browser
and API readback. Source holds remain; no approval/publication. Mobile resize layout
is under investigation, not accepted. Three-course content/DeepSeek/production not
closed; ordinary default29 unchanged. Production/client/billing/ASUS unaffected.
Canonical current detail: docs/CODEX_HANDOFF.md and task evidence
.release-evidence/p31-managed-route-20261105/. Existing credentials/tiers unchanged.

## Журнал дефектов движка — 2026-11-05

По прямому указанию владельца: [GENERATION_ENGINE_ERRORS.md](testing/GENERATION_ENGINE_ERRORS.md)
содержит дефекты генерации/обработки, сохранённые воспроизведения, причины,
исправления и проверку. `ERRORS.md` — ошибки работы агента и их профилактика.
Маршрут закреплён также в `AGENTS.md`; новый агент сначала проверяет существующие
записи. Не создавать очередной параллельный реестр.

Каждое отклонение от принятого стандарты26 относится к одному из классов:
воспроизводимый дефект кода; концептуальное ограничение архитектуры/контракта;
контекстная ошибка автора/редактора/критика модели. Класс — проверяемый вывод,
не оправдание. Устранение известного дефекта подтверждать сохранённым ответом
и регрессией, а не обещанием отсутствия любой будущей смысловой ошибки.

### GX10-7 DEV access verified 2026-11-05 (no worker route yet)

Owner-provided SSH: `gx10-7@10.66.66.20:22`, key file
`C:\Users\user\.ssh\kamilya_dev_worker_20261105_ed25519` (never print content).
Strict known-host/IdentitiesOnly/BatchMode workstation login succeeded as gx10-7,
actual hostname gx10-791e; Windows ACL user+SYSTEM only. Public fingerprint
`SHA256:U3SJrg/t96H4Uj3foSiSmuJAYb/rexneJpfuS1zxj+8`.
Actual VM126 host and exact DEV container6669 TCP22/8888 timed out. Key was not
copied to worker and no network/SSH service setting changed. This is verified
workstation access, not worker-to-GX10 readiness. Current DEV managed Luna route
remains unchanged. Existing task-owned Windows bridge is a separate bounded
procedure; do not infer permanent infrastructure readiness from a PC API200.

# Kamilya LMS: текущий контекст проекта

> Living document. Значения секретов здесь не хранятся.
> Обновлено: 2026-10-27.

## Current independently checked runtime — 2026-11-05

Backend remains exact66 `7c35c798d9ff4e44183a1e499f1b1c1a7cc2fe16`,
API plus three workers/image `6af62edb…f3223`, revision0183. Native frontend
is independently exact70 `96a76b8fedae0fcfef437f1eb636480cbad4a405`; rollback69
`0f31ffd5812f1751fc0f1c98f716e65580b1b2ae` remains. These are separate releases.
V3 candidate71/29ece976 is exact DEV only, not production acceptance.
Sole VM126 worker6669ce1c/image351b297b is Luna6/HIGH; CI41935040803 and
attested image41935847752 passed. API/worker/Vercel exact SHA reconciled.
Fire74608e00 completed7L38Q/25Luna replies and is NO_GO content; no DEVjob active.
Local candidate72/fresh29 is not deployed; three fullcourses/native/prod/live remain open.

Production mail uses the preserved private SMTP egress route, not the historical
Resend description below: [SMTP preservation runbook](runbooks/smtp-private-egress-recovery.md).
The existing root-only runtime environment contains the course-approval encryption
key; preserve it and the external `kamilya-runtime_default` network. Current
SMTP certificate/AUTH/NOOP250 and socket/refresh-timer checks pass without sending
mail. Source receipts and health alone do not prove a new live course journey.

## Historical production66 acceptance

Exact7c35c798/API+3workers/native66 and DEV/live read-only staff search accepted.
No migration0183, roles/routing/reserve unchanged. Rollback65 retained; VM126df82%,
free5.94GB; watchdog exact66success0/timers active. Canonical evidence and limits:
[readiness](PRODUCTION_READINESS.md), [staff report](testing/2026-10-27-staff-search.md).

## Источники правды

| Область | Документ |
|---|---|
| Продукт и функциональные границы | [`PROJECT.md`](../PROJECT.md) |
| Текущий production и release-gates | [`PRODUCTION_READINESS.md`](PRODUCTION_READINESS.md) |
| Открытый backlog | [`PRODUCT_BACKLOG.md`](PRODUCT_BACKLOG.md) |
| Роли admin/methodologist | [`ADR-0012`](adr/0012-rbac-admin-vs-methodologist.md) |
| Auth/session/active role | [`ADR-0008`](adr/0008-auth-strategy.md) |
| Пользовательские сценарии | [`USER_DOCUMENTATION_RU.md`](USER_DOCUMENTATION_RU.md) |
| Внутренняя архитектура | [`PROJECT_INTERNAL_DOCUMENTATION.md`](PROJECT_INTERNAL_DOCUMENTATION.md) |
| Эксплуатация worker | [`INFRA_CELERY_WORKER.md`](INFRA_CELERY_WORKER.md) |
| Доступ и сервисы VPS | [`VPS_CONNECTION_GUIDE.md`](VPS_CONNECTION_GUIDE.md) |
| Production frontend и rollback | [`PRODUCTION_FRONTEND_RUNBOOK.md`](PRODUCTION_FRONTEND_RUNBOOK.md) |
| Backup и restore | [`BACKUP_RESTORE_RUNBOOK.md`](BACKUP_RESTORE_RUNBOOK.md) |
| OCR и KZ infrastructure migration | [`INFRA_KZ_OCR_MIGRATION_ANALYSIS.md`](INFRA_KZ_OCR_MIGRATION_ANALYSIS.md) |
| Подтверждённые ошибки и профилактика | [`ERRORS.md`](../ERRORS.md) |
| Правила для агентов | [`AGENTS.md`](../AGENTS.md) |

Старые планы, аудиты, отчёты веток и ТЗ не являются источниками текущего
поведения.

## Current delivery checkpoint — production65 accepted,2026-10-19

### DEV broker operational correction — 2026-10-27

Current provider inspection, not the historical prose below, confirms DEV API and
worker still use the existing legacy Kamilya TLS Redis at173.249.51.164:6380,
isolated database1. Production Valkey is separate. Its expired IP certificate
caused auth503 despite health200. The existing supported Certbot5.4 renewed it via
the existing Nginx IP-vhost webroot; the existing renewal service now invokes that
installed client. No new service/ports/resources/billing or TLS weakening. External
TLS/auth/empty queues verified; certificate currently valid to2026-11-02.
See DEV-BROKER-TLS-001. Do not again claim this actual DEV runtime has no legacy
broker dependency; removing that dependency is separate architecture work.

Backend/native frozen00e41ca7001564574fb89d2de97f9636d7e5020f/v0.11.65;
image479f2235...8de06, CI39209823772/native39209870918/protected39210442155 SUCCESS.
Independent final07:07UTC actual API+3workers/restarts0/all4flagsON/public-private
health PASS. Foundation64 already applied0183;65 adds no migration. FORCE7,
legacy role/policy/ACL hash3882b298...61b3, runtime non-super/non-BYPASS and model
routingc016939b...a736/current owner-enabled reserveON unchanged. Previous64/c0d5e958
imagec78a29bed...fcca2 is marker-aware backend rollback/staffOFF; native previous62
is UI rollback only. Actual rollback NOT_RUN; do not use pre-kernel62 backend
after retained markers. Fresh signed183restore130tables/126FORCE/RPO43s/RTO19s,
owned DB/temp absent. Exact DEV65 API/worker/frontend and persistence PASS on
unchanged Free/Free/Hobby. New DEV packet execute owns worker rollout; reconcile
is only for existing/unknown operation and does not trigger auto_deploy=no.

First4 live synthetic production QA blocks PASS: actual-model date-only assignment
preview/confirm/receipt-reload;31runtime settings save/reload/controlled Cancel and
revert with all original values restored/revision3/audit retained; schema/roster/
employee+unit transfers preserve training and roles; corrected XLSX reload/commit,
accurate create/update counters/stable IDs and qualification-placement restore.
Prior21users/13units/31full journal rows unchanged, final24/20/33 includes retained
legitimate QA fixtures/history. Global retained markers0; live cross-tenant and
managed-retained-loss tests not claimed beyond isolated/CI evidence.

Only explicitly approved unused local failed63 image5e2cbc8d...ce3a2 removed after
GHCR index/amd64/13blobs and all12container reference proof. Protected65/64/62,
all containers/state/config preserved; lease released, no force/prune. Disk90→88%,
free3912663040bytes immediately after cleanup; warning85 remains/critical90 cleared.
Watchdog expected65 two keys only, byte-identical old backup retained, unchanged
thresholds, oneshot success0/timers2active. No voice/iSpring/ASUS/1C/model/reserve/
landing/DNS/rights/tier/resource changes. Full bounded scope/readiness: release65,
PRODUCTION_READINESS and TEST_RUN_LEDGER. Docs-only closeout is not a new runtime.

## Historical delivery checkpoint — foundation64,2026-10-19

Production backend foundation64/c0d5e95810ab14757416447449ace4ae052c88eb deployed
by39208080553; independently verified06:20UTC, imagec78a29bed...fcca2, API+3workers
staffOFF, schema183, FORCE7, global marker0, unchanged legacy roles/policies/model
route and prior QA21/13/31. Native remains62. DEV64 exact CI/rollout/persistence and
controlled Cancel/no-write PASS on existing Free/Free/Hobby. Activation65 is a
version/docs-only no-migration child, previous64 marker-aware backend rollback,
native62 UI rollback. Independent65 gates/live acceptance remain pending.
The following candidate/runtime62 sections are historical baselines, superseded
by this checkpoint; no voice/iSpring/ASUS/1C/routing/reserve change is authorized.

## Earlier DEV four-block candidate,2026-10-19

DEV ce95010ac4a24c9815bd57856a9c4908581cb720, CI39197219609 SUCCESS,
REL-FOUR-BLOCKS-DEV-R3-20261019 RELEASE_OK with exact API/worker/frontend parity.
Assignment date-only dialogue,31 audited runtime parameters, optional staff
schema/roster/safe transfers, import corrections and linked qualification restore
are accepted in the selected DEV journeys. Fresh tab12 runtime acceptance passed
save31/reload revision8, controlled Cancel/no-write, explicit target7 revert and
reload revision9; all31 originals/history suffix/routing remained unchanged.
Assignment plan ccc5ba46-04df-42fb-8616-7abfb2cc2a1e created one enrollment with
no notification and replayed identically; employee transfer plan6402f3e2 affected
one employee with added0/preserved1; empty-unit plan67bd2a8c affected0. Corrected
XLSX names/reload/approval/commit passed, and completed-wizard reload clears the
wizard by design. Do not infer production readiness from DEV proof: production
remains62/schema0181 and unchanged. New63 source delivery protocols were reviewed,
and exact1df25458 CI/DEV passed. Protected39204193182 failed0183 precondition
before commit/switch: non-BYPASS owner sees202users/0positions/0departments,
causing38false anti-join matches; privileged actual bad references0. Native63
preflightREADY was not executed. Superseding64 repair/gates pending; production
remains62/schema0181. No voice/iSpring/ASUS/1C/
model-route activation change is in this package.

## Historical runtime62 snapshot,2026-10-19

Production API/three BLUE workers/native frontend62 exact
1df269394ae6d0a2c7e6924e770c974ce0994651, tagv0.11.62; backend image
7fbbd472b5c01ac71e9135d25d9849b497beb697964fcd15d305870cadb7077c.
CI39187154582/native39187174163/protected39187598456 SUCCESS; nativeR4
REL-FORMS62-WEB-R4-20261019 RELEASE_OK. Final02:27UTC independent exact public/
private/container readback PASS/restarts0. GREEN61 API healthy/workers stopped;
native previous60/4bcc and additional59/protected359+299 retained. Actual rollback
switch NOT_RUN. Schema0181, FORCE-RLS/non-BYPASS role/controller/routingc016...
and current owner-enabled reserveON unchanged. Watchdog identity62 only, backup/
thresholds/checksuccess/timers preserved; existing signed restore181 reverified.
VM126 free4773834752bytes, native1054296KiB after install. Only obsolete native56
and exact staging pair cleaned under standing rule with verified offhost recovery;
no broad prune. Local capture-parser error reconciled independently, not retried.

Forms62 selectively integrated from accepted DEVd334e331, with narrow reviewed
projection/PDF-title/guide fixes. DEV contour untouched in this release. Ordinary
production QA admin/methodologist/student full forms scenario PASS; three actual
browser attempts and immediate/history/reload/template-change/restoration PDFs,
all prior30full journal rows/two legacy attempts preserved. Settings restored,
new legitimate QA history retained. Public instructions/help updated, existing
media preserved. Other DEV/iSpring/staff-v3/AI/model changes, voice/ASUS, landing,
DNS/rights/resources/tiers excluded. See readiness/release62/ledger for exact scope.

## Historical runtime61 snapshot,2026-10-18

Production API/three GREEN workers61 exact0fe7985bccb8f2464898f4e1fb7904a734f92a3d,
immutable imagec6120580b23678ed4df2ca70c7d4cbc804a3a0dabf9a537deccfa2a48739ffd5;
CI39147399472/protected39147841351 SUCCESS and independent public/private/container
readback PASS/restarts0. BLUE60 API healthy rollback/workers stopped. Native60/
4bcc64c0 remains unchanged; no frontend build/cleanup. Schema0181, FORCE-RLS,
runtime non-BYPASS, controller, routingc016939b... and owner-enabled reserveON
unchanged. Watchdog61 two keys only, backup retained/thresholds unchanged/check
success/timers active; signed restore181 verified. Final free5247016960bytes.
No voice/ASUS/rights/DNS/provider resources or billing changes.

DEV preservingb70dd4eb3 CI39143947829 and execute/reconcile PASS on Free/Free/Hobby.
Exact final release is docs-only child of tested3b77, application trees equal.
Actual DEV and production staff-import review/approval/commit/reload PASS on
synthetic records; repeated/additive/new-only/omission/duplicate/inactive/stale
approval verified. Production old17user identities/30full journal rows unchanged;
four new students soft inactive, only owned empty44c861bd... soft archived. Marked
QA units/positions/import sessions retained, no hard purge or notifications.
ADD_OR_UPDATE is not full replacement; omitted rows preserved, automatic hierarchy
transfer/reactivation not enabled. Bounded acceptance complete, not all-button/
legal/outbound claim. See readiness/current release61/ledger for exact proof.
Pre-existing production preview English technical labels are a UI follow-up;
experimental DEV staff-v3/iSpring/polished UI are not promoted wholesale.

## Historical runtime60 snapshot,2026-10-18

Production API/three workers/native frontend0.11.60 exact
4bcc64c0c686c6de0f3ffcf98268382fed42295c; protected39137346796/native bridge
REL-CABINET60-WEB-20261018 successful, independent exact public/private identity.
BLUE image8bf69416...e48c7d, GREEN57 API rollback healthy/workers stopped.
Native previous59 b0c612bf..., additional56/protected359+299 retained; obsolete55
and exact staging pair removed only after verified offhost recovery. No migration:
schema0181, runtime/RLS/controller unchanged. Current routing c016939b.../owner-
enabled reserve ON is authoritative; older OFF snapshots below are historical.
Voice/ASUS/DNS/rights/provider plans/resources unchanged. Watchdog identity60 only,
unchanged thresholds/two timers active/checksuccess0; signed restore181 reverified.

DEV preserving integration b54115e6ec07c1029f2d16f26c21d9b107f3469a accepted:
APIdep-dbadbojbc2fs73av5u30/workerdep-dbadcmdg1s2s73bm9lfg,
Verceldpl_2rGrDYe8GWdQSVwyjqerD4MByhq6, Free/Free/Hobby unchanged. Prior transient
broker/login outage recovered; old VPS is not a current prerequisite. For permanent
DEV QA use exact access-map methodologist identity and validate tenant a7a2c055...
before writes; current env email may name an older synthetic tenant. Never infer
tenant from password success alone.

Production bounded course generation-to-certificate and changed cabinet paths
passed with all29 prior journal projections unchanged/total30. Extended structure
acceptance remains open: manual new QA API CRUD/soft archive PASS, Excel preview
has wrong physical-cell refs and is not applied. Readiness/ledger own proof and
remaining gates; this snapshot does not claim all buttons or all historical cases.

## Historical guide59 snapshot,2026-10-16

Production frontend59 b0c612bfe4bfaf22346ef8763825512ce0de642e is deployed and live
guide/menu acceptance PASS; API/three workers remain57/schema0181 unchanged.
Visible methodologist link below logo: /guides/methodologist.html; eight approved
male Qwen MP4s/69steps/captions/downloads, old text guide retained. DEV and production
ordinary-role browser and independent32asset hash/range/VTT checks passed.
DEV now b35d11a2eb215c1468e1f1a090be3fda9d2432ad, preserving all14 prior DEV commits;
Vercel dpl_EpXhjs8iw7kYDF5Lca9DfknsFHry and existing Render API/worker live,
Free/Free/Hobby unchanged. AI58 semantics remain unaccepted; guide release did not
change production model settings/reserve/voice. Immediate frontend rollback56
8a612c19…; additional55/protected359+299 retained. Release59 notes/readiness own proof.

## Historical DEV candidate58 snapshot — production backend remains57,2026-10-16

DEV58 b73d08a1942f590c0dee1a2f9aeaf12e1da24d9e is deployed/reconciled:
Render APIdep-db8rndui0phs738pki9g, workerdep-db8roi6q1p3s7395j5vg,
Verceldpl_9MFrvXEpH5Y6pUT6mAHGHGdYjdiF, unchanged Free/Free/Hobby. It is NOT
accepted: actual multipart browser answer restores retention but misclassifies
an unrequested conditional authority difference. Further private conflict-proof
source delta is local only, not the current DEV or production runtime.

Owner-approved temporary ordinary methodologist for this DEV QA run only:
tenant a7a2c055-fb0b-4f38-b17c-3ee47dd6cfb0, user86054d41-47e3-44da-ae73-b1db7edd60e9.
Canonical no-mail superadmin creation/reset and ordinary login/me passed. Secret
only main.env DEV_DOCUMENT58_METHODOLOGIST_EMAIL/PASSWORD; do not print values.
Exact account/own-history cleanup remains PENDING after acceptance. Permanent
original methodologist has100tasks; do not raise cap/delete its history. Normal
DELETE only deactivates, so cleanup needs exact parent-row/cascade inventory and
independent absence; no blanket tenant cleanup or customer data. Voice/reserveOFF,
schema0181/native56/provider configuration unchanged. Active plan/CODEX_HANDOFF own
the candidate's still-open checks; production57 below has not been replaced.

## Current production — backend57, compatible native56,2026-10-16

Runtime/tag57 exactf6f1bc945e627287f8d5a9cf9040bcae1f73ea4a;
masterCI38827828941/DEVCI38828641350/protected38831182689 SUCCESS.
API+three GREEN workers imageb6d4bfec…674c/running/restarts0/flags unchanged;
native56/exact8a612c19 intentionally unchanged/compatible. BLUE56 API remains
healthy rollback, oldworkers stopped; actual switch/history service read NOT_RUN.
Fresh04:59UTC private/public/native checks passed. Schema0181/two dialogue
FORCE-RLS/runtime non-BYPASS/controller25fa90f7…a3d2e/routing-row7834c8c3…5da3f
unchanged, revision3/reserveOFF/voice unchanged. Existing ops57 identity/threshold
bytes/two timers active/checksuccess0; VM12681%/5953152KiBfree.

Historical DEV57 accepted42/42 actual-model semantic cases,95exact citations,280ordinary
audit checks/12downloads and Root4new browser replies/download/reload/reopen.
Existing free contours only: Render APIdep-db8msjmq1p3s738l2jh0,
workerdep-db8mtp2vcj2c73b1sp2g; Verceldpl_64D8gMPwgJ8fmJ7fuddWvHGNiFZgReady
(Free/Free/Hobby). Local3049API/58focused/web1163hash-linked unchanged; fresh
actual isolatedDEV44checks/45sources/cleanup/public-neutrality PASS.

Production acceptance PARTIAL:41/42 API questions source-faithful, H57-03 twice
terminal503/provider_unavailable. Root browser4completed KK replies/source DOCX+
PDF hashes/history reload/reopen passed; independent293-check preservation/access
audit retained both failed records/no pending,12downloads/oldhistories/11coursekeys
7completed rows unchanged/student403. Separate local60s probe found DeepSeek
completion8192/finishlength/content0; no runtime parameter change installed.
Compact-policy local probe returned37.875s/statussupported but missed both
requested retention periods/categories; independentPARTIAL/not deployed.
Request-local evidence_low remains low/8192/45s; overall60s, same model/key/order.
Final product GO remains open; never treat HTTP/deployment success as acceptance.

Fresh exact owner approval covered54regular proxy.deb cache files only after
offhost SHA256 recovery verification. Removed447214984bytes, preserved lock/partial/
othermetadata/services/config/packages, recovered~420MiB; Nginx+WireGuardactive.
All12synthetic uploads/indexes then ready; originals/failure receipts retained.
Recovery files intentionally retained offhost under DOCUMENT57/proxy-deb-recovery57;
no standing broad proxy-cleanup permission. No DB/customer/learning cleanup,
Proxmox/rights/DNS/billing/resources/nativebuild changes. Canonical detailed state:
PRODUCTION_READINESS/release57/CODEX_HANDOFF/TEST_RUN_LEDGER.

## Historical environment — backend/native/DEV56,2026-10-15

Runtime/tagv0.11.56 exact8a612c199423bb4839e03cfae3d8ce7f201ca332; masterCI38757324407,
DEVCI38758238172, native38757356879/artifact11983638875 and protected38759477177
SUCCESS. Native REL-DOCUMENT56-WEB-R3-20261015 RELEASE_OK. API+three blue workers
image74b95aa9…552b3/running/restarts0, public/private/native current/marker/body
exact8a. CT1250181 unchanged/two dialogue tablesFORCE-RLS, non-BYPASS lms_app,
all flags/controller25fa90f7…a3d2e unchanged. Saved routing entire row SHA
7834c8c373ade40508574aeac2ed69d2592fa63cc41d95196f73ba8f5165da3f unchanged,
revision3/order unchanged/reserveOFF. No voice/connector/provider tier change.

Bounded document-content Q&A now accepted, including contextual follow-up,
supported/not_found/conflict statuses, server-derived exact citation windows,
authenticated excerpt/original download and durable private reopen after reload.
Questions do not modify a course brief or execute an operation. Generation remains
a separate preparation/preview/confirm flow. Actual Supabase DEV44/44 isolated
checks/owned cleanup/guarded-public neutrality and full API3013/web1163 pass.
Six final real-model DEV questions on c78; apps/scripts/workflows/product-contract
tree equivalence to8a and fresh final8a browser/111 assertions separately accepted.
Existing DEV Free API dep-db8esblg1s2s73a1v7r0, Free worker dep-db8et9g473hc739h0tng,
Hobby Vercel dpl_DkEBKHKJviZVuHYxdazKEj1WfVB4; no resource/billing changes.

Production Root actual browser six replies/zero failures, conflict/abstention,
two-point simplification, no execution, original download exact SHA, full reload
and recent-task reopen passed. Separate Test Runner43 assertions passed:6 exchanges,
7 citations/excerpts, student403 four routes, old dialogue and seven selected
completed projections unchanged, empty brief/planNULL/no new course-generation job.
Bounded20 recent-job inventory has1 new job of unverified provenance; no all-row
equality or human-efficiency/latency guarantee. Retained QA documentae6b5de0…/
task81abbe1d…/revision13; originalSHA9ec7fb5e…a3638c. No real-tenant/business cleanup.

Signed0181 restore3d560730…9581f/RPO43/RTO19/126tables/122FORCE-RLS plus old private
task/3 exchanges restored; owned temporary DB/directories0 independently confirmed.
API immediate rollback55/green5c3a… healthy/oldworkers stopped, native actual55/381…
marker/boundary verified, extra53/18cc/protected359/299 retained; switchNOT_RUN.
Old55 cannot render56 answered history; preserve it and roll forward for new Q&A.
Standing-rule obsolete native51/exact staging cleanup only, recoverable offhost;
native postdeployfree1114716KiB. Watchdog56/image74b/thresholds unchanged, both timers
active/oneshots success; VM12680%/6412204KiB free. No Proxmox/rights/DNS/tier changes.
Detailed current proof/limits: PRODUCTION_READINESS/release56/TEST_RUN_LEDGER.

## Historical environment — backend/native/DEV55,2026-10-15

Runtime/tagv0.11.55 exact381692f9c6e8781a795c3542c19d649ffbc28f09. MasterCI38728397645,
DEV38729390192, native38729003184/artifact11968902851, protected38731305223 SUCCESS;
deployment7091942947. API+3green workers image5c3a61ae…57fada/running/restarts0,
public/private/native/current/marker exact55, all3existing flagsON. CT125 schema0181,
new task/exchange tables FORCE-RLS2, runtime lms_app non-BYPASS independently verified.
Saved routing entire row SHA7834c8c3…5da3f/order/revision3 unchanged/reserveOFF;
voice/connector/provider resources unchanged.

Durable source-bound document preparation, not general document Q&A. Root live
DEV and production3real-model messages/manualsave/fullreload/close-reopen/recent
task/explicitpreview/oneconfirm/samejob/draft result PASS. Separate ordinary-role
production API32checks including student403 list/detail PASS;7old selected completed
records unchanged, new draft0enrollments. Retained marked QA task/history/job/course;
no tenant recreation, customer writes, email, publication or learning reset.
Production3UI replies1.353–1.681s, persisted generation45.663s; synthetic sample only,
not SLA/human benchmark. Actual isolated DEV32 SQL/service checks/cleanup/public
neutrality/frozen28source hashes PASS; model mocked only in that isolated gate.

Existing DEV Free API dep-db8br6psrm7s73e3u7l0, Free worker dep-db8bs71srm7s73e4140g,
Hobby Vercel dpl_3qrXEQsEYZDDeU5m5xsrSuyJ27do exact381/all9flagsON; public181
explicit migration/readback PASS before rollout. Protected controller25fa90f7…a3d2e
upgrade38731073421 changes version-validation epoch only; backup/rights unchanged.
Fresh signed180/181 disposable restore reports acb9f782…/b9715cae… verified;181
126tables/122FORCE-RLS/RPO43/RTO20 plus actual synthetic task/3exchanges restored,
temporary DBs/work dirs absent. Backend immediate rollback54/image6f healthy/old3workers
stopped, native immediate rollback53/18cc independently boundary verified; extra51,
protected359/299 retained. Native R1 capacity BLOCKED preserved; standing-rule exact
obsolete50/recovery-verified cleanup only, then native R2 RELEASE_OK/free1114920KiB.
Watchdog55/image5c/thresholds unchanged, both timersactive/oneshots success0;
VM12678%/6868164KiB free. No Proxmox, DNS, paid tier/resource or reserve activation.
Scope/identity/limits: PRODUCTION_READINESS/release55/TEST_RUN_LEDGER.

## Historical environment — backend54/native53/DEV54,2026-10-15

API/threeworkers54/tagv0.11.54 exactaf5e9957a165dbdfb36f342afeb17a8f1ed3b15b,
masterCI38712412481/DEV38713165732/protected38714758072 SUCCESS; deployment7089185948.
Blue services running/restarts0, image6f542e2c…2cea6. Public/private API exact54,
native/public marker53/18cc unchanged and compatible. Schema0180 unchanged,
no controller/permissions/topology update. Existing three feature flags unchanged.
Saved ChatGPT reserve OFF; complete routing-row SHA7834c8c3…5da3f/order/revision3
unchanged. Connector53 remains installed/dormant, no voice change.

Existing DEV Free/Free/Hobby exactaf5: API dep-db89rpavcj2c738o6pgg, worker
dep-db89so8u01pc73f297vg, Vercel dpl_3agtJPZ2uiehMf1bsRHWnfUdeF62, all9flagsON.
Root full normal-role real-model dialogue/clarification/contextual correction/
preview/explicitconfirm/GET reload/learner access accepted in both environments.
Production found and repaired C-locale Unicode comparison at the two SQL
predicates; actual C-collated owned DEV/RLS/cleanup gate PASS. Production created1
synthetic assignment, DEV postfix created0/skipped1 and kept prior deadline.
No email/outbox/attempt, prior selected completed-learning projections preserved
(DEV1/prod7 completed). Both temporary QA position department fields restored;
retained QA courses/assignments remain for reproducible acceptance, no deletion/reset.

Signed fresh180 restore32df6c94…6da26/124tables/120FORCE-RLS/RPO43/RTO19 verified;
owned restore DB/temp absent. Backend immediate rollback53/image5771fe19… healthy,
oldworkers stopped; native rollback51 unchanged. Watchdog expects54/image6f,
thresholds unchanged, both timers active/oneshots success0. VM12677%/7313624KiB free.
No CT137 deployment/cleanup, Proxmox, DNS, provider tier/resource or reserve activation.
Actual source/runtime/limits: PRODUCTION_READINESS/release54/TEST_RUN_LEDGER.

## Historical environment — production53/DEV53,2026-10-15

Runtime/tagv0.11.53 exact `18cc41e3a8f9a72be85a0977e82bad11e484f6f3`:
CI38699232647/native38699262419/protected38702195538 attempt2 SUCCESS;
canonical REL-RESERVE53-WEB-20261015 RELEASE_OK plus separate Test Runner acceptance.
API+3workers green/image5771fe19…9952e exact53/running/restarts0; CT137 current,
marker, public API/native identities match. CT125schema0180 independently verified,
generation routing FORCE RLS and non-super/non-BYPASS lms_app unchanged.

Private official CLI0.146.1/gpt-5.6-luna connector installed on existing VM126,
immutable imageed5b65da…4981a9; fixed private edge10.77.77.2:18999/v1, no public
ingress. Protected dedicated managed-auth home/separate application bearer; no
auth in images/Git/reports or raw subscription-token/API-key substitution.
Runtime configuration is shared by API+3workers, private readiness true from all.
Superadmin AI providers → Reserve ChatGPT: configured/OFF, explicit readiness
ready, reload preserves OFF. Test Runner API20/20 and Root live browser PASS;
zero saved-route/business writes. Existing DeepSeek/Qwen/GLM order revision3 and
entire routing-row SHA7834c8c3…5da3f unchanged. No activation performed.
Database-free private acceptance with exact final API image returned real synthetic
model JSON5666ms after controlledprimary404; not an actual provider outage.
Managed auth readiness after restart PASS; forced refresh/quota/commercial hosted
eligibility NOT VERIFIED. Readiness is not an inference or entitlement guarantee.

DEV exact18cc, Hobby/Free/Free unchanged: API dep-db881a2j9qps73c0qdr0, worker
dep-db88295g1s2s739d6abg, Vercel dpl_7Vc3GqCwBaXbFbXm2t6yjnrC3jZ3; schema0180,
isolated14checks/owned cleanup/public neutrality PASS. Public Render intentionally
not connected to private VM126 relay; DEV UI OFF/not-configured, no public bridge.

Fresh179 encrypted backup/signature/disposable restore124tables/120FORCE-RLS,
RPO179/RTO19 and owned DB/plaintext-work cleanup PASS before0180. Controller
upgrade38700815356 installed6dfb51bf… with previouscfe727c8… backup; six other
payloads/rights/config unchanged. Backend/native immediate rollback51/85933,
old APIimage7505949a… healthy/old3workers stopped; native50/6d2 and protected359/299
additional recovery retained. Actual rollback switch NOT_RUN. Only qualified
obsolete native49/exact staging pair cleaned recoverably; no API-image prune.
Watchdog exact53/thresholds unchanged, both timers active/oneshots success0;
final VM126disk76%/7754832KiB free, CT1371115100KiB free. Failed attempt1 caused by
Root-owned empty advisory lock is preserved under RELEASE-007, not hidden as a
provider failure. No Proxmox/DNS/tiers/resources/voice/landing changes.
Evidence and limits: release53 notes/PRODUCTION_READINESS/TEST_RUN_LEDGER.

## Historical environment — production51/DEV51,2026-10-14

Runtime/tagv0.11.51 source85933da4b2bb48a43da4a380dfd36a73c5b195b7,
masterCI38574563481/native38574699131/protected38575499511 SUCCESS;
canonical REL-ASSISTANT51-WEB-20261014 RELEASE_OK. API+3workers blue/image7505949a…
71e9/native/public identities exact51/all3flagsON/restarts0. CT125schema0179 and
private actor-owned dialogue FORCE-RLS verified; signed179 restore124tables/
120force/RPO45/RTO20 and restored2QA pairs/temporary cleanup PASS. Current watchdog
51/timers2active/oneshots success0. Fresh watchdog0CRITICAL/0WARNING; disk72% after
exact owner-approved8 local image copies removed under owned lease, GHCR8manifest/
amd64/71blob recovery proof and all-container reference/preservation checks.
Actual3910396KiB reclaimed; protected51/49/47 and11remaining images independently
present, exact8absent. No threshold change/Proxmox/rights/tiers/resources.
Immediate native rollback50/6d2, additional49/3fe/protected359/299 retained;
backend rollback49/c3c healthy/oldworkers stopped, additional47 retained.
Obsolete native48/exact staging recovery cleanup is separate from the exact8 API
image cleanup; no broad prune, registry/DB/volume/file/backup deletion.

Existing DEV51 exact859, Hobby/Free/Free unchanged:
Vercel dpl_r7Rb5gmuFBcDwc8dAWDVBDXsLJrX,
API dep-db7o8pad0e5s73eiog70, worker dep-db7o9ps9v7es73cop9s0 live/all9flagsON.
Actual QA dialogue→reload→simpler follow-up→reload/private RU-KK history accepted
in DEV and production, no lesson/publish/assignment writes. Original QA bytes,
draft and zeroenrollments retained. History owner/context/limits and current
operational state: PRODUCTION_READINESS/release51/TestRunnerledger. Six other
release-plane files unchanged; separate approved controller upgrade38572755549
installed cfe727c8… with verified e0eaaac4… backup, no rights/config expansion.
Runtime859 is distinct from any later documentation-only master successor.

## Historical environment — frontend50/API49, DEV50,2026-10-14

Production native frontend50/tagv0.11.50 source
`6d2a043520044db01dd74f36d89a72ead9fe8d62` accepted through canonical
REL-ASSISTANT50-WEB-20261014, masterCI38554065318/native38551594406.
API/threeworkers intentionally remain49/source3fe/imagec3c; schema0178, backups,
flags, watchdog49 and ops timers unchanged/healthy. Immediate native rollback49/
3fe, additional48/3609 and protected359/299 retained; backend rollback47 unchanged.
Only obsolete native47 and exact staging pair cleaned recoverably under frozen50
standing capacity rule. No Proxmox, bootstrap, billing/resource/role/flag change.

DEV exact6d2/0.11.50, unchanged Hobby/Free/Free:
Vercel dpl_AWGhYXA9ji7trLi8tqYyrUx4QpyQ READY;
API dep-db7ls0ivcj2c73e4an30 and worker dep-db7lt0qvcj2c73e4dtgg live,
all9 existing flags verified. Ordinary QA actual model→source handoff/download→
sealed apply→reload/manual preservation passed in both contours; original QA text
restored, no publication/assignment/completed-learning/customer writes. Normal
audit/receipt/review timestamps retained, not an all-column or zero-row rollback.
Canonical current gate/limits: PRODUCTION_READINESS/release50/TEST_RUN_LEDGER.

## Historical environment correction — production/DEV49,2026-10-14

Production API/threeworkers/native frontend49 and DEV API/worker/Vercel exact
`3fe3c39acbd256d7e4fa65b91a0c22ce429c295f`, immutable tagv0.11.49.
Protected38527015529/deployment7059236386; actual imagec3c35fb…bef6b;
native38523095859/REL-ASSISTANT49-WEB-20261014. All4 production services running/
restarts0, current/marker/public identities and flags verified. Schema0178,
backup success/active timer unchanged; watchdog expects exact49/image, both ops
timers/checks success. Actual immediate rollback: API47/75d, native48/3609;
additional native47/protected359/299 retained. Actual rollback switch NOT_RUN.
Only obsolete successful46/exact staging capacity cleanup, original offhost
recovery retained; no Proxmox/on-host build/topology/DNS/rights/tier change.

Existing DEV remains Hobby/Free/Free,9flags unchanged:
Vercel dpl_5qnMYTaphXPzJPPYxT7iJ9FHZVRd READY;
API dep-db7i70mq1p3s73cjolhg; worker dep-db7i83t9fdbs73ebp1d0.
Permanent QA identities below unchanged. Root actual DEV/production ordinary-role
current-source download, real context-dependent dialogue and language/refusal
resets accepted with model-quality caveats owned by PRODUCTION_READINESS.
No apply/publish/assign/learning/source edits, no fresh full-row DB snapshot claim.
One prod/two DEV unexecuted synthetic previews retained existing TTL. Current file
is not historical byte proof; session history is not durable memory/command
authority/voice. Documentation closeout does not retag or redeploy3fe.

## Historical environment correction — native48/API47 and DEV48,2026-10-13

Production native frontend48/tag `v0.11.48` exact
`3609c8b31a506b1eb244ad62f335b2faf1544424`; canonical bridge
REL-GUIDE48-WEB-20261013, masterCI38395990168 and nativebuild38394888733 pass.
Production API/threeworkers stay47/source75d61a3857838f420d8ef8f4a7e3eb1bb270fac1,
image9f98e355…d8c8f; API47 public health independently checked. Intentional
frontend-only compatibility, no backend/DB0178/watchdog/flag/resource changes.
Native immediate rollback47/75d boundary-ready,46/f1f65 and359/299 preserved.
Only obsolete42 release/exact staging pair removed under standing rule; original
offhost recovery retained. No Proxmox, on-host build, topology/DNS or tier change.

Existing DEV frontend/API/worker exact3609/48, Hobby/Free/Free and9flags unchanged.
Vercel dpl_DTB3TaxwfubucUqUyGKfxiPdCDZ4; API dep-db71v93l550s73agn45g;
worker dep-db720arl550s73agptp0. Ordinary DEV QA identities below unchanged.
Guide/menu DEV and production live acceptance, scoped limits, initial failed
attempts and source identity owned by PRODUCTION_READINESS and Test Runner ledger.
Public Russian methodologist instruction `/guides/methodologist.html` is pinned
below logo only for active methodologist; public artifact contains synthetic
screenshots, no credentials/customer data. Documentation child does not retag or
redeploy native3609 and leaves DEV3609 intact. Older snapshots are historical.

## Historical environment correction — production/DEV47,2026-10-13

Production/DEV source `75d61a3857838f420d8ef8f4a7e3eb1bb270fac1`/0.11.47.
KZ API/threeworkers image9f98e355…d8c8f, native frontend exact75d; protected
38375015813 and native38371583217/canonical bridge verified. Existing schema0178,
backup/signedrestore and all3production flags unchanged. Immediate backend/native
rollback46f1f65 ready, actual switch NOT_RUN; native extra42/protected359/299
retained. Only exact obsolete38/39 and39staging removed with verified offhost
recovery under standing procedure. No topology/DNS/Proxmox/on-host build.

Existing DEV API/worker/Vercel exact75d, Free/Free/Hobby and all9 flags unchanged.
Render API dep-db6v1jaj9qps73alassg/worker dep-db6v2ic9v7es739u1so0 live;
Vercel dpl_AvBH2PA47Eo8gbv2rWK4siw4QRYS READY. Permanent DEV identities below
unchanged. No DEV admin credential created/reset; ordinary production QA admin
was tested. Browser help DEV37/prod50 PASS; source/role/error-recovery details and
limits owned by PRODUCTION_READINESS. All215 production QA rows/nine tables
unchanged; no new learning, mail/OTP, generation, policy or customer-data mutation.
Documentation-only closeout leaves runtime/tag75d unchanged; current statements
supersede historical46 snapshot below, not its retained quality measurements.

## Historical environment correction — production/DEV46,2026-10-12

Production API/threeworkers and native frontend exact
`f1f65c3de98ac2a6886a60498a3107c1c22218dc`/version0.11.46; schema0178 and existing
3flags ON unchanged. Protected backend38286173518 and native38284281979/ordinary
bridge pass. Runtime/backup/rollback and bounded multiformat acceptance are owned
by PRODUCTION_READINESS and the canonical course-quality benchmark, not by a
historical environment snapshot below. Backend previous45/8ad06921 and native
previous42/d415fd39 retained and independently ready; no actual rollback switch.
Existing older protected native releases also preserved; no cleanup or Proxmox.

DEV API/worker/Vercel exactf1f65, existing Free/Free/Hobby and all9flags unchanged.
Ordinary faithful PDF generation occurred onb06; actual unchanged AI/document/
generation/renderer Git objects and repaired certificate download/public verify
bind revised acceptance. Fixed DEV identity remains the persistent fixture
a7a2c055…/methodologist@kamilya-dev-qa.example.com and learner@kamilya-dev-qa.example.com,
using the existing documented password variable; similarly named env-email drift
must not silently select another tenant. No credentials/role/tier changes.
Free web-worker may sleep during long review: use readiness/reconcile-original
procedure DEV-WORKER-SLEEP-001, not keepalive resources or paid reactivation.
Existing completed production/DEV QA retained with unchanged nine-table old-row
hashes. No mail/OTP/signature or other project mutation. Documentation-only child
commits do not replace the deployed/tagged source SHA.

## Historical production39,2026-10-06 — bounded draft lesson correction accepted

Frontend/API/threeworkers exact `e355fdc6da82b1d276fbf182d37cc7f69ef30335`,
version0.11.39, schema0178 and all3flags ON independently read back. Protected
backend37409462508/deployment6875008426 and native REL-CORRECTION39-WEBB-20261006
passed; exact image0f741d44...f555. Ordinary methodologist browser proposal/apply/
receipt replay/manual edit/reload and review resets PASS; draft/no enrollment.
Wrong seal409, foreign resource/proposal404 and unchanged permanent-QA usage PASS.
Independent Test Runner J executed11 API readbacks; Release Runner reconciled
immutable supplied receipts locally, not independent external execution.
Timers/oneshots/watchdog39 and signed0178 restore RPO43/RTO19/cleanup PASS;
backend/native previous38 retained, actual rollback NOT_RUN. Obsolete frontend36
alone removed with verified offhost recovery, other releases/staging preserved.
No billing/resource/permission/topology/DNS/landing/customer-data changes.
Production decisions/fixture cleanup evidence are owned by PRODUCTION_READINESS;
this closes only the bounded Russian synthetic correction, not voice/whole product.
Documentation-only closeout commits do not replace the deployed source SHA.
Owned disposable tenant deleted204/fresh404; independent19-table/workflow/usage
absence and9unchanged permanentQA fingerprints PASS. Browser logged out. Tenant
login hourly20 was left intact; normal dedicated operator auth plus fresh exact
read-only owned inventory completed cleanup without an auth bypass.

## Historical correction DEV2026-10-06 — bounded live acceptance PASS

Existing Render API/worker and Vercel DEV frontend exact27a682ae9e38b7d4615dc00e7796cc670fd07c27
deployed after successful master/dev CI; public DEV schema0178 and all9 flags
verified. No provider plan/resource changes. Actual ordinary-methodologist source-
grounded proposal, explicit apply, same-receipt replays, later manual-edit
preservation/reload and draft/review markers PASS. Normal disposable cleanup204/
fresh404 plus independent17-table absence and9 unchanged permanent-QA fingerprints
PASS; browser logged out. Bounded acceptance hashbad3b4dd...a3e87; independent
Runner E reviewed supplied artifacts only. Speech/whole-product not accepted.
Protected native/backend flag contracts are local preparation. Fresh root
read-only production preflight confirms38/source370f56fb/image258acfa0/blue four
processes/schema0175/workbench+documentON/correction unsupportedOFF; no production
mutation. Exact contract links/evidence/frontier belong to the module index/plan.

## Historical correction DEV source promotion earlier2026-10-06

Exact e0bf8e65a1821cb1cc406bb0dc26bb4ef8b163a9 fast-forwarded to master;
independent remote readback/account record preserved. CI37399182927 completed
5SUCCESS/2failed dependency audits: source-map-js1.2.1 and multidict6.7.1.
Narrow successor pins1.2.2/6.9.1; frontend frozen install/audit/typecheck/lint and
928tests PASS, C-extension reference leaks20->0 per operator. Fresh successorCI
remains required before migration/activation. Existing Free/Hobby targets and
previous370f56fb API/worker exact identities were freshly verified; live Render
commands contain no Alembic. NonBYPASS READ_ONLY QA-before-B fingerprints cover
9 existing tables including2content releases,2enrollments and3attempts. This is
preflight, not an exercised rollback or public0178 proof. Production unchanged.

Canonical read-only DEV public-schema gate freshly found0175 and refused expected
0178; this is an explicit additive-upgrade gate, not an access failure. New local
DEV controllerV5 accepts correction flags with exact0178 receipt, complete9-flag
inventory and unchanged existing Free/Hobby targets. No provider writes or public
migration were executed. Owned synthetic learner-history proof27/35 source hashes/
exact cleanup/public-neutrality and independent local149/source16 PASS. Final
CI-only successor independently3 PASS with47 source bindings; no independent SQL execution or public-policy
equivalence is claimed. Existing production38 boundary below is a dated
release record, not fresh production readback. Exact contracts and execution
state are in the methodologist module index and approved AI-driven plan.

## Historical client38 boundary,2026-10-05 — RELEASED; bounded document acceptance PASS

Frontend/API/threeworkers version0.11.38/source
`370f56fb9e9ce9cdb173b7193e91dbd0f49675f1` deployed; schema0175 and both
workbench/document-draft flags are ON. Protected workflow37268909670,
deployment6852170372, image258acfa0...e54685; API+3workers/native frontend
blue/running/restarts0, public/private health, watchdog identity, timers and
oneshots PASS. Signed restore175 PASS (RPO44/RTO19), disposable restore DB/temp
cleanup PASS. Root bounded live draft/browser/source/replay/foreign404 checks
PASS. Independent Runner C readback/manual review PASS; frozen acceptance SHA256
`3b2b503ef7e6925440e2ce7a3493de68feac87ca2c779c3186e0c8ccf2c70e09`.
Normal disposable cleanup returned204/fresh404 and DB-after-cleanup confirmed
sixteen owned tables/workflow keys absent; retained QA history/course
fingerprints are unchanged. Browser session logged out and temporary viewport
reset. This is bounded document-draft acceptance, not whole-product or voice
acceptance. Exact-release sign-off belongs to the verified final root decision,
not this context summary. No rights, billing,
topology, landing or customer-data changes.
Detailed evidence belongs to `docs/PRODUCTION_READINESS.md` and the exact
`REL-DOCUMENT38-20261005` / `REL-DOCUMENT38-WEBB-20261005` evidence packets.

## Historical client37 boundary,2026-10-04

Frontend/API/threeworkers version0.11.37/source
`534ce7ef9a881e78a198e071c2cd79a55d39a9e0` deployed; schema0174 unchanged.
CI37182945835/native37183042764/protected37183317430 SUCCESS; protected imagea6c99741,
green4running/restarts0, public/private identity, worker control, FORCE RLS PASS.
Watchdog expects37/imagea6; retention/watchdog timers active, oneshots success0;
signed current174 restore and disposable drill absence PASS. Previous backend36/
image33b2/config retained. Frontend current37/previous36 and configured fallback35,
extras359/299 retained; only eligible obsolete34/exact staging pair removed under
standing recovery rule with offhost copies verified. No console/Proxmox or rights change.

Ordinary methodologist free-description and contextual deadline correction,
editable proposal/fresh server preview/human confirmation/receipt reload PASS;
exact1 assignment/no mail, persisted deadline and confirm replay/no duplicate PASS.
Atomic keyed publish/unpublish/replay/conflict PASS. Independent Test Runner7/7
ordinary role/receipt/release/foreign404/student403/retained100% history checks PASS.
Owned temporary tenant normal cleanup204/404 and ten-table+keys/module/lesson
absence PASS; retained QA14users/3courses/13enrollments and business fingerprints
unchanged. Acceptance is bounded to free-text-assignment/publication-idempotency,
not voice or whole-product AI quality. Existing DEV41e6849f/free tiers preserved;
no provider budget/tier/resource, DNS/landing/customer-data change. Details and
current gates belong to PRODUCTION_READINESS.md; docs-only commits are not runtime.

## Historical client36 boundary,2026-10-03

Frontend/API/threeworkers version36/sourceed349409d3385abdbceb65097bcc47c82fa27f4d
deployed. CI37135574141/native37135758994/protected37137457191 SUCCESS;
backend image33b2082a, blue4running/restarts0, public/privatehealth/schema0174/
FORCE-RLS/workercontrol PASS. Fresh signed174 restore and cleanup PASS;
watchdog36 and retention timers active/oneshots successful. TestRunner QA36F
ordinary retained learning/copy GET/history/localZIP PASS; Root actual browser
freshZIP handoff/acceptedcopy/100%/invitation controls/help PASS and exact retained
QA idempotentfalse PATCH200. Previousfrontend35 and packetrollback34/extras359/299
preserved; only obsolete successful32/exact staged pair removed, original offhost
recovery retained. Backendrollback29/96a and config backups preserved. No migration,
DEV deployment, new provider resource, plan/rights/DNS/landing or old learning reset.
QA stands are demo=false without global/RBAC/RLS/OTP/spend bypass. Mail simulation
accepted by owner; actual receipt NOT_VERIFIED. On2026-10-04 owner removed the
$1 test-run ceiling and authorized efficient paid testing. One fresh QA generation
completed in26.14s,1module/2lessons/2quizzes/4questions; diagnostics DeepSeek,
10chat attempts/no provider fallback. Root/TestRunner I source review bounded
PASS_WITH_OBSERVATIONS; not every source rule is assessed, no full-model claim.
New disposable source/draft cleaned by normal APIs; original history unchanged.
Existing provider/monthly budget untouched; actual cost/tokens unavailable.
LegalEDS NOT_TESTED; fullfeaturePARTIAL. Root gate-chain procedural defect
and fail-closed adapter documented DEPLOY-013; no retrospective preapprovalGO.
Readiness owns exact evidence and residual gates.

## Historical client35 boundary,2026-10-03

Frontend35/sourcef34eac00e79fcccbf3926627c23faac672c00edd deployed,
CI37123482507/native37123504506/protectedrelease PASS. TestRunner35A local862/
145files/build/type/lint PASS; corrected35B2 independent ordinary learning/
original history100%/certificate/PDF PASS. Root fresh34 real learner5lessons/
5quizzes/failure+retry/completion/certificate PASS retained; actual35 resultCTA
RU/KK/EN/click, quizhelp and sharedreader oneH1/mobile/desktop PASS. Active
bestscore live label/filehandoff/UIassignment/newPIN/token/mail/AI/voice/OTP/legal/
signed-copy/review/package notverified; legacyQA content semantics notaccepted,
not current model-quality proof. Full feature PARTIAL, not GO. Immediateprevious34,
packetfallback32/protected359/299 retained. Only obsolete31/exact staging pair
removed under conditional standing recovery rule; offhost pair retained. No more
cleanup; postboundaryfree907968KiB. API29/source32e/DB174/worker baseline unchanged,
no helper/runtime/access/tier/provider change. Readiness owns detailed current gates.

## Historical client34 boundary,2026-10-03

Frontend34/sourceb25653a2f30d0afdd3c81d8222ad1a38bf3753d7 deployed; exact CI37111000718/
native37111030285/protectedexecute/publicidentity and TestRunner34C ordinary-role/
retained-history/globalCSP PASS. Root actual canvas PDF bothadminroutes via menu,
1+2pages/accessibility/help/refresh/mobile/desktop PASS. File handoff NOT_VERIFIED;
full fresh learning-write/token/paid-AI acceptance stillPARTIAL. API29/source32e,
DB174/worker baseline unchanged. Actualprevious32/3f0f/extra31/572f/protected359/299
retained; only obsolete30/exact staged pair removed with verified offhost recovery.
No helper/Node/runtime/data/access/provider/tier changes. Readiness owns detailed
current gates; historical paragraphs below are not current runtime identity.

## Historical client32 boundary / candidate33,2026-10-03

Production frontend32/source3f0f120f1c5f5cd86af1c1e648272ad49a98e99c is deployed;
CI37105674665/native37105704341, exact protected technical and independent bounded
Test Runner C readback PASS. Immediate previous31/572f, extra30/d8ab/protected359/299
retained. Standing capacity rule removed only successful obsolete28/exact staged
pair after verified original recovery. Actual32 browser PDF remains blank; no full
feature GO. Candidate33 renders validated Blob bytes using locally bundled PDF.js,
restores restrictive global frame policy/Next navigation and updates freshly audited
frontend dependencies. No API/worker/DB/helper/data/access/billing changes. See
readiness for current gates; historical31 paragraphs below are not current identity.

## Historical client32 candidate boundary,2026-10-03

Production31 ordinary QA admin/student sidebar/read-only help coverage completed,
including zero-course learner state and browser admin-route denial. Live preview
returns200PDF but parent CSP blocks blob; exact-two-admin-route32 repair and PDF
type/signature guards are local only until the protected release. Role-safe links,
student refreshed API/retry/stale-result cleanup and RU/KK/EN help also integrated.
No new business/customer/provider/billing/credential writes. Full write/token/
paid-AI feature acceptance remains PARTIAL. Published31 remains immutable.

## Репозиторий и сервисы

Current frontend technical readback2026-10-03:0.11.31/source
572f0d9569dfbdce8dc662d5fc6bcf4a52f234a3, CI37099443141/native37099447416
SUCCESS, protected controller RELEASE_OK and independent public health/header
exact. Immediate previous30/d8ab25d6, extra rollback28/64c8bfeb and protected
359d7cda/299481ec retained. Only obsolete successful27/exact staging pair removed
under standing capacity rule with verified offhost recovery. Final client
acceptance PARTIAL: mobile wizard and operations natural-expiry31 SPA refresh
after16minutes PASS; remaining role/token/paid-AI journeys need separate proof.
API public health remains0.11.29/source32e1331d; no API/worker/DB deployment31.
Owner approved only two new ordinary QA admin/student accounts in retained
83552ce6-8058-4561-abe3-cfbda14e030a; random credentials stored only primary.env
PRODUCTION_SMOKE_ADMIN_*/PRODUCTION_SMOKE_STUDENT_*. Ordinary login and role
denials independently Test Runner E PASS; old users/enrollments unchanged,
no mail, existing password/PIN reset, tenant/plan change or new assignment.
Last independently verified2026-10-02: production backend0.11.29/source
32e1331d9b24621de71213ba1150375a261b0464, protected image96a1bc2c,
CT1250174, API+3workers ON; native frontend28/source64 was then live accepted.
Protected37032048857 rerun2 SUCCESS; exact owned A/B normal cleanup and independent
absence PASS, permanent QA history100%/certificate preserved. DEV29/0174 ON on
unchanged Free/Hobby tiers. Full identity/evidence: PRODUCTION_READINESS.md.
The compatibility paragraphs below are historical staged-release snapshots,
not current runtime evidence. No voice/LLM/STT or new paid resources enabled.

| Контур | Текущее размещение |
|---|---|
| Monorepo | `KamillaLMSCRM/Kamilya-NEW`, branch `master` |
| Production frontend | Native Next.js на CT137 `webkml` (текущее размещение: Proxmox node `pve3`); `https://app.kml.kz` через KZ proxy/WireGuard; exact release проверяется отдельно |
| Public marketing landing | Native Next.js на CT137, service `kamilya-landing`, internal Nginx `10.77.77.3:8080`; `https://kml.kz` и `https://www.kml.kz` через KZ proxy; exact source SHA проверяется отдельно |
| DEV кабинет и API | [https://dev.kml.kz](https://dev.kml.kz/login) через входной VPS и WireGuard до VM126. [Инструкция](runbooks/vps-dev.md) |
| Production API | FastAPI на VM126; публичный вход `https://api.kml.kz/api` через KZ proxy/WireGuard |
| Production PostgreSQL/pgvector | Native PostgreSQL 17 + pgvector на CT125, private-only path |
| Production files | Общий файловый runtime API/worker на VM126; backup отдельно |
| DEV данные и файлы | `kamilya-vps-dev-pg` / `kamilya_dev`, локальный том DEV API и worker; видео в Garage CT141 |
| Broker/cache | Valkey на VM126, наружу не опубликован |
| Background jobs | VM126 current runtime last independently read on 2026-11-24: three Celery workers (AI, documents, operations/notifications); candidate branch `fix/production-worker-replicas-20261124` proposes five consumers (AI ×2, documents ×2, operations/notifications ×1), with only operations running beat. Candidate topology is not deployed; verify exact live release after any rollout |
| DEV очереди | `kamilya-vps-dev-valkey` и отдельный worker на VM126; `ai`, `documents`, `maintenance`, `media` |
| Email | Resend, домен `notify.kml.kz` |
| Telegram | Kamilya bot/auth flow |
| Document conversion | Ограниченный локальный сервис: MarkItDown для Office/PDF с текстом, Docling для сканов/OCR, LibreOffice для старого `.doc` |

Vercel DEV, Render DEV и Supabase DEV относятся к прежнему стенду.
Для новых проверок и выпусков используется изолированный VPS DEV. Production frontend,
API, worker, файловый runtime и PostgreSQL размещены в казахстанском контуре;
каждый из них сохраняет собственный release/backup/readback gate.

### Изолированный ASUS STT pilot — 2026-10-03

Владелец разрешил отдельный benchmark и указал актуальный источник доступа:
`C:\Hermes Workspaces\ASUS_LOCAL_ACCESS_STT_HANDOFF.txt`. Использовать именно
его локальную SSH-конфигурацию/alias, strict host checking; не старый WireGuard
маршрут, не VM126 executor и не credentials другого проекта. Перед повторным
запуском проверить текущую доступность/identity/capacity по этому handoff.

Verified на начало пилота: `gx10-d9c0`, `superuser`, aarch64/Python3.12.3,
NVIDIA GB10/driver580.159.03; available RAM116GiB, disk414GiB. Единственный
пилотный write root: `/home/superuser/projects/kamilya-stt-pilot-20261003`, свой
venv/cache/models/public corpus. Существующие проекты/venv/timers/services,
драйверы и ingress не меняются. No sudo, listening STT service или production link.
Известный book-service failure существовал до пилота и не относится к его scope.

Public Google FLEURS CC-BY-4.0 и MIT multilingual weights; inference offline,
внешнему ASR-провайдеру аудио не отправляется. CPU benchmark выполняется с одним
запросом/4threads. ARM `ctranslate2==4.8.2` wheel не содержит CUDA support; GPU
inventory не означает GPU execution. Production speech intake, QR microphone,
private-audio storage/TTL и новые платные ресурсы не включены. Packet/результаты:
[ASUS pilot V2](product/contract-modules/methodologist-workbench/contracts/ASUS_STT_PILOT_ADDENDUM_V2.md),
[текущий план](plans/2026-10-01_ai-driven-methodologist.md).

### Исторический путь миграций на Render DEV

Этот раздел описывает прежний стенд. Рабочие DEV-миграции выполняются
по [VPS runbook](runbooks/vps-dev.md). Render DEV API работает на Free Web Service. Этот тариф не выполняет
`preDeployCommand`, поэтому schema-affecting DEV release до API/worker rollout
обязан пройти явный public-schema gate:
`<canonical-api-python> scripts/ops/dev_public_schema_gate.py --apply`.
Без точного readback `current_revision == repository head` DEV релиз считается
смешанным и останавливается.

Для кандидата methodologist-workbench с head0173 действует принятый
[двухэтапный контракт](product/contract-modules/methodologist-workbench/contracts/STAGED_COMPATIBILITY_RELEASE_ADDENDUM_V1.md),
compatibility A deployed on2026-10-02: `--workbench-phase expand --expected-revision 0169 --apply`
из0168 выдаёт только `EXPANDED_NOT_FINAL`; затем совместимый API/worker с
workbench OFF и независимая квитанция. Только после неё
`--workbench-phase contract --expected-revision 0173 --compatibility-evidence
<exact-root-receipt> --compatibility-sha <exact-compatible-release-sha> --apply`.
Default `--apply` не разрешает обойти этап совместимости. Финальный173 обязан
совпадать с head; промежуточный169 не является feature/isolation GO.

Исторический compatibility-A readback2026-10-02: DEV API/worker/frontend и KZ API/3workers
на exact23630036/0.11.26, оба DB-контура0169, workbench OFF. KZ frontend теперь
27/`30693e45e1338772bf09577461e3f7615d38a73b`, native CI36980536610;
независимый current/marker/public health совпадает. Native26 ранее остановлен
до переключения из-за sidecar-контракта; его исходные evidence сохранены.
Попытка административного обновления helper остановлена по замечанию владельца;
helper не установлен, doas/keys/TLS не изменены. Выпущен frontend-only27:
прежний восьмиполевой manifest плюс отдельный хеш-связанный build-config с
явным OFF, проверяемый до staging. Штатный путь не требует Proxmox.
Actual frontend rollback25/`3d1276443ad8735a5c0bf3dd029be5768c46ca6a` и
дополнительные359/299 сохранены. По отдельному явному подтверждению владельца
устаревший24 и его точные staging-дубликаты удалены с сохранением проверенной
внесерверной копии; свободно1463744KiB. Повторные одинаковые frontend-очистки
регулируются ограниченным standing rule в существующем native runbook.
Исходный неудавшийся пакет26 остаётся неизменным. Полный статус —
`docs/PRODUCTION_READINESS.md`. Root browser compatibility A: вход и сохранённое
завершение100%/действующий сертификат после reload PASS, OFF route возвращает в
обзор; business writes отсутствуют. Этот исторический snapshot относится к
A26/169/OFF и frontend27; current identity приведена выше и в readiness.

Последующий DEV readback2026-10-02: API/worker/frontend28 exact
`eb427100a53e96f45888203f6b46e8e9c24801a3`, public0172, три flags ON,
существующие Free/Hobby ресурсы. Реальный preview/confirm/replay/student/mobile
PASS; populated disposable tenant cleanup500 из-за TENANT-PURGE-004.
Принят [purge addendum](product/contract-modules/methodologist-workbench/contracts/POPULATED_TENANT_PURGE_RELEASE_ADDENDUM_V1.md):
кандидат0173/helper без новых прямых DELETE grants, DEV packetV3/0173 и
защищённый production169->173. Изолированный runtime gate
`scripts/ops/enrollment_purge_dev_gate.py --env-file <canonical-api-env>`
PASS12/cleanup/public-neutrality; public173 ещё НЕ применена и новый код НЕ
развёрнут. Normal API cleanup и новые exact-SHA DEV/production gates не закрыты.

На 2026-09-07 `kml.kz`, `www.kml.kz`, `app.kml.kz` и `api.kml.kz` направлены
DNS-only A-записями на KZ-IP `92.38.49.167`. Public proxy завершает TLS и по
WireGuard направляет лендинг и LMS frontend на разные внутренние listeners
CT137, а API — на VM126. `mail.kml.kz` остаётся отдельным почтовым контуром и
не изменялся при переносе web-ресурсов.

## Карта окружений и доступов

Текущий verified status2026-10-02: DEV API/worker/Vercel на
32e1331d9b24621de71213ba1150375a261b0464/version29, Supabase174, workbench ON;
worker/QA/browser gates PASS на существующих Free/Hobby. Production остаётся
64c8bfebf44a296281d0db3202deaa44bea36e84/version28/schema173/ON, nativefrontend28
не менялся. Protected37032048857 остановлен на docker pull timeout900s до
миграции/переключения. Independent old-runtime readback PASS; retention timer
восстановлен, watchdog old identity active. Authenticated GHCR manifest PASS;
основная причина задержки NOT_VERIFIED, токен не признан неисправным.
Normal synthetic A/B cleanup и final production acceptance остаются NO_GO;
fixtures сохранены, ручного owner DML нет. Исторические snapshots выше не current
truth. Полные gates — `docs/PRODUCTION_READINESS.md`; access/tariffs не менялись.

Этот раздел — краткий канонический ответ на вопросы «где взять доступ» и
«через какой узел идёт запрос». Значения токенов, паролей, private keys и DB URL
здесь не хранятся.

### Vercel: прежний DEV и rollback

Vercel account/team: user `kamillalmscrm`, team
`kamillalmscrms-projects` (`team_EknCOCWEL771BUDea5UFM2Ba`).

| Назначение | Project | Git branch | Domain/alias | Состояние |
|---|---|---|---|---|
| Production rollback artifact | `web` (`prj_hJMzgp9QNFCwUMrsDEBZINpJJzBp`) | `master` | authoritative DNS не направляет `app.kml.kz` в Vercel | Сохранён для быстрого CNAME rollback; не является текущим runtime |
| Исторический DEV | `kamilya-lms-dev` (`prj_JN1xM4BMmhoHzDt6joPaCBXvOSLk`) | `dev` | `kamilya-lms-dev.vercel.app` | Render DEV API `https://kamilya-lms-api.onrender.com/api` |

Канонический источник API-токена — корневой `.env`, имя `vercel_token`.

Для отдельного репозитория публичного лендинга provider credentials берутся
только из `C:\Kamilya New\kamilya-landing\.env.local`: GitHub token имеет имя
`github_landing_token`, Vercel token — `vercel_landing_token`. Не подменять их
`GITHUB_TOKEN` или Vercel credentials из `Kamilya-NEW`; перед mutation проверять
только наличие нужного имени без вывода значения.
Наличие одноимённой переменной в другом локальном env-файле не меняет источник
и не разрешает перебирать старые файлы.
Алгоритм работы агента:

1. проверить наличие имени переменной, не печатая значение;
2. загрузить значение в память процесса и использовать Vercel REST API с
   authorization header, а не передавать token в URL/CLI arguments;
3. перед мутацией прочитать project id, Git repository, production branch,
   domains, env targets и последний deployment;
4. после мутации повторно прочитать те же поля и проверить deployment exact
   SHA, состояние `READY` и HTTP/business smoke;
5. не использовать локальный `.vercel/project.json` как доказательство
   правильного проекта и не выполнять `vercel link` вслепую.

Dev project собирает только ветку `dev`; custom domain не назначен. Rollback
project `web` и его branch `master` нельзя менять в рамках dev-задачи. DNS
`app.kml.kz` управляется в Cloudflare и направлен на KZ proxy, а не на Vercel.
Vercel deployment содержит только committed Git SHA: dirty worktree туда не
попадает.

### GitHub

Для `KamillaLMSCRM/Kamilya-NEW` канонический credential — только
`GITHUB_TOKEN` из корневого `Kamilya-NEW/.env`; канонический account —
`KamillaLMSCRM`. Ambient/keyring account `askar0007amirkhanov` не используется
для push этого репозитория. Точная process-local auth/push-команда и правило
remote-SHA readback находятся в разделе «Git и release» файла `AGENTS.md` и в
`ERRORS.md`, `GIT-001`. После каждого подтверждённого push сохраняются только
repository, branch, local/remote SHA, account, имя credential path и timestamp;
значение token не сохраняется.

### Database verification

Общий Kamilya DEV использует отдельный PostgreSQL на VM126 по
[runbook VPS DEV](runbooks/vps-dev.md). На рабочей станции PostgreSQL в Docker
для integration, migration и RLS evidence по-прежнему запрещён. Контур CT125
зарезервирован для production. Локальный
Docker допускается для database-free image build/runtime probes. GitHub CI
service containers остаются частью отдельного CI-контракта.
`scripts/ci/critical_journey_gate.py` по умолчанию работает в профиле `local`:
он выдаёт только database-free pytest selectors, а DB-проверки оставляет
серверной проверке в DEV VPS. Профиль `ci` разрешён только workflow, который
явно поднимает disposable PostgreSQL service и устанавливает его отдельный
CI-only признак; общий `db_session` останавливает workstation localhost URL до
попытки подключения. Bare `pytest`/`pytest -q` не является workstation release
gate: он обнаруживает DB integration suites. Локально использовать
`critical_journey_gate.py`, а DB-проверки выполнять на изолированной
базе VPS DEV под штатной ролью и с сохранением исходной схемы.

### QA-учётные записи прежнего облачного стенда

Для рабочего VPS DEV используйте его синтетическую организацию `kamilya-qa-vps`.
Ниже описана историческая процедура для Supabase/Render, включая его отдельную
пару аккаунтов и инструменты.

Владелец согласовал 2026-09-30 один постоянный synthetic tenant
`kamilya-dev-qa`. Его точные tenant/user/course/quiz/enrollment/attempt IDs
закреплены в `docs/testing/fixtures/kamilya-dev-qa.json`; это не customer tenant.
Состав: методолог, ученик, одна должность без автоназначений, два курса и два
personal-link назначения. Первый тест имеет одну неудачную попытку из двух,
второй — две из двух. Письма, AI-генерация и платные ресурсы не используются.

2026-10-03 владелец потребовал полноценные QA tenants без demo-ограничений.
У этого точного сохранённого DEV tenant `is_demo` изменён true→false через
штатный superadmin API; independent GET подтвердил false. Старый API29 вернул
500 уже после сохранения (исправление transaction boundary подготовлено локально),
PATCH не повторялся. Текущий внутренний plan free, настройки, лимиты и counts
стенда не изменены; provider Free/Hobby ресурсы не менялись. `dev_qa_stand.py`
теперь требует false и больше не создаёт урезанный demo-стенд. Это снятие именно
demo-ограничений, а не универсальный override всех feature flags, интеграций или
квот. Платная AI-генерация, email/OTP и остальные сценарии имеют отдельные gates.

Повторная API-проверка, из linked worktree каноническим root `.venv` Python:

```powershell
& 'C:\Kamilya New\Kamilya-NEW\.venv\Scripts\python.exe' scripts/ops/dev_qa_stand.py verify --expected-sha <exact-live-dev-sha> --evidence .release-evidence/dev/qa-verify.json
```

`verify` не создаёт и не удаляет tenant, пользователей, курсы, назначения или
попытки, не сбрасывает пароли и не исправляет drift. Допустимы только обычные
auth/session audit записи входа, GET API reads и одна READ ONLY транзакция
Supabase DEV как non-super/non-bypass `lms_app`. При missing/partial manifest,
несовпадении exact SHA, явно заданной revision, идентичности или состава — STOP, без
автоматического bootstrap/replenishment. После изменения схемы сначала обновить
контракт проверки, а не обходить gate. Для этого двухэтапного кандидата
`verify --expected-revision 0169` допустим только на принятом совместимом A,
`verify --expected-revision 0172` — на предыдущем B, `0173` — только после нового
purge-addendum B; отсутствие параметра по-прежнему
требует0168. Bootstrap остаётся0168-only; стенд не пересоздаётся.

Учётные записи: `methodologist@kamilya-dev-qa.example.com` и
`learner@kamilya-dev-qa.example.com`. Для этих двух synthetic QA identities
используется существующий `DEV_QA_METHODOLOGIST_PASSWORD` из канонического
primary `.env`, только process-locally; значения не сохранять в source/evidence.
Не менять пароль ранее существующей QA-учётной записи другого tenant.

Обычный браузерный smoke читает подготовленные состояния; не нажимать «Отправить
ответ», не завершать курс и не создавать action records. Сроки в fixture
фиксированные: с течением времени upcoming закономерно станет overdue; это не
повод автоматически менять дедлайн. Mutation journeys используют отдельно
разрешённые disposable fixtures. Стенд остаётся намеренно, его удаление требует
отдельного разрешения. Worker task execution не доказывается этим read-only
smoke: recurring materialization может отправить уведомление и в данном scope
не запускалась.

Зона `kml.kz` использует authoritative nameservers Cloudflare
`sureena.ns.cloudflare.com` и `syeef.ns.cloudflare.com`. Vercel verified domain
не означает управление DNS-записями: Vercel DNS records для зоны пусты. DNS
нужно менять только через подтверждённый Cloudflare account/API.

### Управляющие каналы VPS и Proxmox

| Target | Канонический источник доступа | Назначение и граница |
|---|---|---|
| Public proxy VPS, reachable target `92.38.49.167` | `C:\Kamilya New\.env`: `PROXY_VPS_HOST`, `PROXY_VPS_LOGIN`, `PROXY_VPS_PASSWORD` | SSH к proxy; target и host key проверяются до auth, пароль не выводится и не передаётся аргументом |
| Proxmox API | корневой `.env`: `VPS_URL`, `PVE_API_TOKEN_ID`, `PVE_API_TOKEN_SECRET` | VM/CT metadata и только явно разрешённые API/QGA operations; не является guest SSH |
| Legacy/общий VPS доступ | корневой `.env`: `VPS_LOGIN`, `VPS_PASSWORD`, `vps_root_password` | использовать только после точного сопоставления target; не подставлять для proxy/VM126/CT125 по догадке |
| Guest VM126/CT125 | подтверждённый host-specific SSH/WireGuard path | routine administration; если путь не подтверждён, это access gap, а не разрешение искать пароль |
| CT137 frontend | Proxmox node `pve3`; guest IPv4 `192.168.1.237`; WireGuard peer `10.77.77.3/32`; одноразовый bootstrap через Proxmox console | Routine path: proxy -> restricted key `kamilya-admin@10.77.77.3`; password auth отключён; отдельные exact helpers для web и landing. Frontend: `scripts/ops/ct137_native_deploy.py`, [runbook](runbooks/ct137-native-frontend-deploy.md); для штатного обновления вход в Proxmox не нужен |

Состояние на 18.08.2026: SSH-аутентификация к public proxy подтверждена,
`wg-quick@wg0` active, `10.77.77.2:8000/health` отвечает 200. На proxy создан
host-specific key `/root/.ssh/kamilya-vm126-admin`; через однократный
Proxmox/QGA bootstrap его public key установлен непривилегированному
пользователю `kamilya-admin` на VM126. Цепочка proxy ->
`kamilya-admin@10.77.77.2` с проверкой host key и `sudo -n` подтверждена.
`PermitRootLogin no` сохранён, ненужная копия ключа из root authorized_keys
удалена. Routine administration выполняется по SSH/WireGuard; console и QGA
остаются recovery/bootstrap-каналами, а не обычным способом deployment.

После двух последовательных ошибок одного доступа агент останавливается по
правилу `AGENTS.md`. Запрещено проверять старые `.env`, backup-файлы, соседние
репозитории, другие логины/пароли/порты или обходить host-key verification.
Встроенная Proxmox console/noVNC допускается только для явно разрешённого
bootstrap/recovery; она не является обычным способом deployment.

Историческое provider-имя `vds36463.vpsza500.kz` на 17.08.2026 возвращает
NXDOMAIN. Рабочий SSH/HTTP target берётся из `PROXY_VPS_HOST`; нельзя снова
переключаться на неразрешаемое имя. На 18.08.2026 новый Proxmox API token
подтверждён чтением VM126 и QGA `agent/info`; значения token id/secret в
документации и логах не сохраняются.

### Трафик: текущее состояние

```text
Production browser
  -> kml.kz / www.kml.kz / app.kml.kz
  -> Cloudflare DNS-only A 92.38.49.167
  -> proxy Nginx / TLS
  -> WireGuard -> CT137 Nginx
       app.kml.kz -> native LMS Next.js on 127.0.0.1:3000
       kml.kz/www.kml.kz -> native landing Next.js on 127.0.0.1:3001
  -> https://api.kml.kz/api
  -> proxy/WireGuard -> VM126 FastAPI/workers/Valkey/file runtime
  -> private DB path -> CT125 PostgreSQL/pgvector

DEV browser -> https://dev.kml.kz -> public proxy -> WireGuard -> VM126 Nginx at 10.77.77.2:13159
  -> Next.js cabinet and DEV FastAPI under /api/
  -> kamilya-vps-dev-pg / kamilya_dev and DEV-local files
  -> kamilya-vps-dev-valkey -> isolated Celery worker / media queue
  -> signed video uploads to media-dev.kml.kz / Garage CT141

KZ production management/ingress path
  -> public proxy VPS (TLS/Nginx + WireGuard hub 10.77.77.1)
  -> app.kml.kz -> CT137 / 10.77.77.3
       native Next.js + Nginx, no Docker
  -> kml.kz / www.kml.kz -> CT137 / 10.77.77.3:8080
       separate native Next.js landing service, no Docker
  -> api.kml.kz -> VM126 / 10.77.77.2:8000
       API + Celery workers + Valkey + local file runtime
  -> private embedding replica pool:
       VM126 -> KZ hub / 10.77.77.1:18003, 18001, 18004
       -> ASUS connector / 10.77.77.4 on the same relay ports
       -> Qwen embedding runtimes / 10.66.66.25, .15, .7:8001
  -> private Qwen 3.8 generation fallback:
       VM126 -> KZ hub / 10.77.77.1:18002
       -> ASUS connector / 10.77.77.4:18002
       -> Qwen 3.8 runtime / 10.66.66.30:8888
  -> private DB path
  -> CT125: native PostgreSQL 17 + pgvector + encrypted backup
```

Для KZ production подтверждены API/worker/broker/file runtime на VM126 и database,
RLS, backup/restore на CT125. На proxy добавлен отдельный virtual host
`api.kml.kz`, который через WireGuard проксирует на `10.77.77.2:8000`.
17.08.2026 в authoritative Cloudflare создан DNS-only A-record на proxy,
выпущен сертификат Let's Encrypt, открыт HTTPS listener `443`, HTTP настроен на
redirect и внешний HTTPS `/health` вернул 200. После tenant/business smoke и
подготовки rollback production environment Vercel project `web` переключён на
`https://api.kml.kz/api`; новый deployment `dpl_5fYKAQhbzgDT3PfpmtvopJq8hre5`
имеет состояние `READY` и собран из того же exact SHA
`69ef25c3383ddd35443e621618c640d708c867ba`, что и предыдущий frontend.
Render/Supabase остаются dev/demo-контуром и не являются production backend
для `app.kml.kz`.

13.09.2026 production embedding route расширен до трёх приватных реплик.
Documents worker последовательно использует listener-ы `10.77.77.1:18003`,
`:18001` и `:18004`; KZ proxy выполняет только внутреннее проксирование к
WireGuard peer `10.77.77.4`, который передаёт запросы на Qwen embedding runtime
`10.66.66.25:8001`, `10.66.66.15:8001` и `10.66.66.7:8001`. Для каждого пути
из VM126 подтверждены model discovery и один конечный 4096-мерный вектор.
Публичный embedding hostname не нужен.

12.09.2026 тем же отдельным peer добавлен приватный маршрут к
`qwen3.8-flash-next`: VM126 обращается к 10.77.77.1:18002, а ASUS connector
передаёт запрос к 10.66.66.30:8888. Из VM126 подтверждены `/v1/models` и
реальный `/v1/chat/completions`. Старый публичный `qwen.kml.kz` не входит в
пользовательскую цепочку генерации и больше не является runtime-зависимостью.

### Действующая production-схема после frontend cutover 2026-09-07

Vercel сохранён как rollback artifact. Текущий production frontend работает на
CT137; API/worker/database topology не менялась:

```text
app.kml.kz
  -> Cloudflare DNS-only A 92.38.49.167
  -> proxy Nginx/TLS
  -> WireGuard 10.77.77.1 -> CT137 10.77.77.3
  -> native Next.js release
  -> api.kml.kz on the same public proxy
  -> WireGuard 10.77.77.1 -> VM126 10.77.77.2:8000
  -> VM126 API/workers/storage runtime
  -> CT125 PostgreSQL/pgvector по private-only DB path
```

Проверенный frontend baseline: exact Git SHA
`e463527cd8f5e67e987c44d8d769f337714bd25f`, Next.js `15.5.23`, native
Node.js/OpenRC без Docker. `app.kml.kz/healthz` и `/login` вернули HTTP 200;
synthetic production methodologist открыл `/dashboard` без page errors или
failed API requests. WireGuard, приложение и Nginx поднялись после restart.
Let's Encrypt renewal переведён на `webroot`, `certbot.timer` enabled/active.
Rollback CNAME и Proxmox snapshot `pre-kml-web-e463527c` сохранены. Подробный
release/rollback порядок — в `PRODUCTION_FRONTEND_RUNBOOK.md`.

Проверенный landing baseline: exact source Git SHA
`e70534f4814fd743edef16363d7393361fe874c7`, source archive SHA-256
`3c96987351c2fb763305e361c476ed24b60d4d6cf50aabf24f64cd8f443698ba`,
Next.js `15.5.23`. Сервис `kamilya-landing` слушает только
`127.0.0.1:3001`; CT137 Nginx публикует его в WireGuard на
`10.77.77.3:8080`. Public proxy обслуживает TLS/redirect для
`kml.kz`/`www.kml.kz`. RU/KK, robots, sitemap, lead validation, CSP, desktop и
mobile прошли production readback. Внешняя аналитика без согласия не
загружалась. `mail.kml.kz` и MX не менялись.

Cutover подтверждён внешним `/health`, production login bundle, API login,
`/users/me`, courses, documents, training log и staff-structure smoke под
контролируемой учётной записью tenant `too-lombard-sandyk`. CT125 имеет schema
head `0111`, private runtime roles без SUPERUSER/BYPASSRLS и активный ежедневный
encrypted backup. Render/Supabase сохранены как dev/demo-контур и rollback
destination; смешивать их очереди, данные или storage с KZ production нельзя.

19.08.2026 отдельно подтверждён исторический candidate assessment production
flow на прежнем Vercel frontend с manager/public candidate routes на SHA
`7b44f11`; VM126 API и
workers работают на image `kamilya-api:db797fd`, CT125 остаётся на `0111`.
Полный disposable journey на опубликованном release tenant Sandyk прошёл от
создания кампании и protected link/PIN до consent, результата и CSV; candidate
не создаёт staff user. Все synthetic записи после проверки удалены. Candidate
retention timer включён, активен и имеет последний успешный recovery run.

## Исторический Render/Supabase baseline (dev/demo fallback)

Application release `c4a5eb8bf58989eff4f4338272dc68941bd416bd`
был production baseline на 2026-08-06 и после KZ cutover сохранён только как
историческая dev/demo/rollback-точка:

- GitHub CI `31092967471` passed; production smoke `31092967755` passed;
- Vercel deployment `dpl_AYjE7QGd1n9hRv5tARDfvYx1WUAP` READY;
- Render deployment `dep-d9q623bm8hqs73e1r40g` live, health HTTP 200;
- VPS checkout `/opt/kamilya-worker` на exact application release;
- три Celery nodes `fast`, `documents`, `ai` отвечают и потребляют только свои
  очереди; AI concurrency 2, document concurrency 1;
- API допускает не более двух активных AI-задач на tenant; третья получает
  стабильный `429` с `Retry-After`, а UI показывает очередь только своей компании;
- converter routing `1.2`: digital PDF/Office идут через MarkItDown, сканы
  через Docling OCR; тяжёлая конвертация ограничена одним процессом;
- Architect/Writer удерживают взаимно исключающие границы уроков по всему
  курсу, а OCR lexical fallback приоритетно использует точные заголовки
  разделов;
- watchdog каждые пять минут проверяет сервисы, три worker и глубину очередей;
- dev/test Supabase остаётся текущей БД; KZ DB/storage для коммерческого клиента
  является отдельным release gate.

Проверка 50 одновременных digital-PDF запросов к converter прошла без ошибок.
Это не подтверждает SLA для 50 многостраничных сканов или 50 одновременных
генераций курсов. Проверенные пределы и расчёты находятся в
[`INFRA_CELERY_WORKER.md`](INFRA_CELERY_WORKER.md).

Технический и прикладной P0 закрыты для контролируемого первого pilot.
Отдельные условные gates сохраняются для SCORM, kiosk, KZ data residency и SLA
массовой нагрузки. Полный список находится в
[`PRODUCTION_READINESS.md`](PRODUCTION_READINESS.md).

## Роли

| Роль | Ответственность |
|---|---|
| `superadmin` | Платформа, tenants, AI providers, операционные действия |
| `admin` | Организация tenant, системная команда, интеграции и доступы |
| `methodologist` | Источники, курсы, тесты, сотрудники, правила обучения, назначения, результаты |
| `student` | Обучение, тесты, программы и сертификаты |

Удалённые роли `teacher` и `org_admin` не поддерживаются. Один пользователь
может иметь несколько назначенных ролей, но в сессии выбирает одну активную
роль. Навигация и API не объединяют полномочия всех ролей.

Канонические границы:

- tenant admin не создаёт курсы, тесты, обучающихся и назначения;
- methodologist владеет staff import, приглашениями и журналом обучения;
- `/admin/team` содержит только системную команду tenant;
- `/admin/enrollments` является legacy redirect, а не отдельной функцией;
- superadmin не получает tenant-возможности без контролируемого tenant context.

## Основные продуктовые потоки

### Регистрация tenant

1. Компания заполняет `/register-tenant`.
2. Если переход выполнен с публичного лендинга, UTM-метки, CTA-источник и
   referrer передаются в API и сохраняются в настройках tenant, lead и audit.
3. Создаются tenant, первый `admin` и trial limits.
4. Вход выполняется по email OTP через Resend или настроенному Telegram-flow.
5. Администратор создаёт системного пользователя с ролью `methodologist`.
6. Admin onboarding завершается после формирования системной команды; учебные
   шаги показываются только methodologist.

### Подготовка структуры

1. Методолог открывает `Сотрудники и структура`.
2. Сотрудники добавляются вручную или через Excel/CSV preview и mapping.
3. Backend нормализует `Department -> Position -> User`.
4. После commit отображается организационная структура.
5. Правила организации, отдела и должности материализуют назначения через
   общий recompute kernel.

### Курс из документов

1. Методолог загружает документы в каноническую библиотеку.
2. Ingestion извлекает текст и embeddings.
3. Совместимость источников проверяется до генерации.
4. Методолог выбирает один смысловой кластер либо явно задаёт цель объединения.
5. Для нового курса backend tenant-scoped проверяет, не использованы ли уже
   выбранные источники. Повторное использование требует явной причины до
   резервирования лимита; существующий draft с `course_id` продолжает штатную
   регенерацию без этого gate создания нового курса.
6. AI job создаёт независимый draft курса и тестов с трассировкой к источникам
   и, при повторном использовании, сохраняет `reuse_reason` в provenance.
7. В списке курсов непроверенный AI-draft имеет статус **Требует проверки**:
   прямое действие публикации недоступно до явного одобрения методологом.
8. Методолог проверяет, редактирует, одобряет и затем публикует курс.
9. В редакторе AI-помощник может дать read-only рекомендацию аудитории по
   текущей структуре tenant. Рекомендация не создаёт назначения или правила;
   для опубликованного курса она только ведёт на контекстный экран
   `/assignments?course_id=...`.

### Должностная инструкция

1. Инструкция привязывается к должности.
2. Из неё создаётся отдельный grounded-курс с provenance/version.
3. Курс входит в профиль квалификации должности.
4. Назначения пересчитываются для сотрудников этой должности.

### Отраслевая заготовка для финансовой организации

1. Методолог открывает карточку заготовки из списка курсов и выбирает русский
   или казахский вариант.
2. Версия `2026.1` создаёт обычный tenant-scoped draft: один модуль, восемь
   тематически разделённых уроков, восемь тестов и шестнадцать вопросов.
3. «70% готово» является продуктовой оценкой базового содержания, а не
   юридической оценкой соответствия. Оставшиеся восемь обязательных пунктов
   описывают системы, данные, доступы, удалённую работу, носители, проверку
   операций, канал инцидентов и различия филиалов/ролей конкретной компании.
4. Методолог может выбрать готовые документы своего tenant как источники для
   проверки. Их текст не вставляется автоматически и выбор не означает
   юридической экспертизы.
5. Повторное безопасное заполнение обновляет только неизменённый draft. Если
   структура или текст уже правились вручную, дальнейшая работа выполняется в
   редакторе курса без автоматической перезаписи.
6. Одобрение блокируется до 100% checklist. Затем действуют обычные review,
   publish, immutable release, assignment и evidence-контуры.

### Доставка и подтверждение

1. Отдельный курс назначается из карточки курса или сотрудника либо
   автоматическим правилом организации, отдела или должности.
2. Программа назначается человеку, группе, отделу или должности; cohort хранит
   только состав аудитории.
3. При подтверждении ручного назначения backend создаёт Enrollment, а для
   существующего сотрудника без подтверждённого способа входа создаёт связанную
   `UserInvitation` без второго `User`. Ссылка создаётся строго по выбранному
   `user_id`; нормализованный email уникален внутри тенанта. Bulk endpoint
   ставит доставку ссылки в Celery. UI показывает delivery status и сохраняет
   персональную ссылку для manual fallback при недоступном provider/broker.
4. Обучающийся открывает ссылку, проверяет кадровые данные в режиме чтения и
   подтверждает рабочий email шестизначным OTP. ФИО, табельный номер и пароль
   повторно не вводятся. Неверный или истёкший код показывает ошибку на том же
   экране и не сбрасывает пользователя на общий login. Успешная проверка
   создаёт access-сессию и защищённую refresh-cookie, после чего открывается
   единственный назначенный курс либо кабинет обучающегося.
5. Проходит уроки и обязательные тесты. После результата теста может вернуться
   в тот же курс или, при успешной попытке, сразу открыть следующий урок.
6. Backend сохраняет прогресс и завершает курс идемпотентно.
7. При выполнении условий выдаётся сертификат. В момент выдачи фиксируются имя
   сотрудника, название курса, настройки эмитента, срок действия и версия
   PDF-шаблона. Последующее изменение настроек tenant не меняет уже выданный
   документ.
8. Журнал обучения показывает назначение, его источник, прогресс, результат и
   доказательство.

### Процедуры, restricted share и retention

1. Methodologist создаёт versioned tenant procedure в `draft`, заполняет
   approval, legal/local basis, confirmation method и retention metadata.
2. `internal_attestation` нельзя активировать без snapshot rules состава,
   quorum и записи решения; `admission_decision` — без authority, записи
   решения и effective date. Это configuration gate, не workflow решения.
3. Generic evidence create/correction отклоняет `training`, `knowledge_check`,
   `internal_attestation` и `admission_decision`: system и regulated события
   создаются только соответствующим доверенным workflow.
4. Evidence share материализует точные PDF/ZIP bytes, SHA-256 и source event
   ids; ссылка имеет expiry <= 31 дня, download cap, revoke, Redis rate limit и
   non-PII access log.
5. Retention policy задаётся по procedure type. Dry-run/manual purge ограничен
   `max_roots <= 100`, использует persistent tenant cursor и не удаляет active
   legal hold или активную share-ссылку.
6. Scheduled purge и backup retention остаются backlog.

Сертификат формируется в A4 landscape, содержит номер, даты, QR-код и
каноническую ссылку `/verify/certificate/{number}`. Публичная проверка не требует
авторизации и возвращает только данные, напечатанные на сертификате, и статус
`active`, `expired` или `revoked`; email, внутренние идентификаторы и служебная
причина отзыва наружу не выдаются. PDF хранится с версией шаблона и SHA-256,
поэтому восстановление из storage выполняется только из снимка на момент выдачи.

Администратор tenant настраивает эмитента, подписанта, срок и примечание и видит
реальный PDF-предпросмотр без сохранения тестового сертификата. Методолог может
необратимо отозвать сертификат в tenant-контуре; операция и внутренняя причина
фиксируются в журнале аудита.

Меню методолога организовано по рабочему маршруту: источники и создание курса,
назначение, сотрудники, затем результаты. `/staff` и `/cohorts` находятся рядом
в разделе сотрудников, но остаются разными доменами: структура хранит штат и
иерархию, а cohort — только повторно используемый состав аудитории.
`/assignments` является видимым каноническим экраном назначения и доступа;
контекстные ссылки из курса и сотрудника лишь предзаполняют его. Самостоятельные
пункты `/competencies`, `/training-rules` и `/invitations` скрыты и открываются
из должности, отдела или сотрудника. Отдельное назначение `Quiz` не используется:
тест урока наследует доступ назначенного курса.

## Ключевые технические инварианты

- Каждая tenant-сущность имеет `tenant_id`, backend-проверку и RLS/FORCE RLS.
- Runtime использует роль БД без `BYPASSRLS`; миграции используют отдельный URL.
- Course/user/position/document IDs валидируются в текущем tenant.
- Завершённое обучение не удаляется при изменении автоматического правила.
- Повторный recompute не создаёт дублирующее назначение.
- Сертификат создаётся backend и идемпотентно.
- Несвязанные документы не смешиваются в один курс молча.
- При отсутствии релевантного источника grounded generation останавливается.
- AI generation и document ingestion показывают состояния queue/running/error,
  stalled и безопасное повторение действия.
- `/admin/super/operations` доступен только superadmin и показывает агрегаты
  очереди, документов, DB pool и процесса без tenant PII.
- Секреты хранятся только в `.env` и provider secrets.

## Локальная среда и секреты

- Локальный `.env` находится в корне репозитория и игнорируется Git.
- Runtime и migration DB URLs разделены.
- Render, Vercel, GitHub, Resend, Supabase и VPS credentials не печатаются в
  документацию или логи задачи.
- Перед добавлением новой переменной проверяется `.env.example`; значения не
  коммитятся.

## Правило документации

После изменения поведения:

1. обновить `PROJECT.md` или внутреннюю документацию;
2. обновить пользовательское руководство, если меняется UI/flow;
3. обновить ADR, если меняется долговечное архитектурное решение;
4. обновить `PRODUCTION_READINESS.md`, если меняется release gate;
5. обновить `PRODUCT_BACKLOG.md`, если задача открыта или закрыта;
6. не создавать отдельный исторический отчёт, дублирующий эти документы.
## Current exact KZ release — 2026-08-24

- `GIT-DERIVED`: backend application release
  `d17a9206086d8557f797a13563353c406d0ce9f4`; GitHub CI run `32743293275`
  passed all backend, unit, PostgreSQL 17 + pgvector RLS, release/security,
  frontend, quality and secrets jobs.
- `RUNTIME-DERIVED`: VM126 API and all three application workers use
  `kamilya-api:d17a9206086d`; public and private `/health` report
  `kz-production` and the full release SHA. All four application containers are
  running with zero restarts and no error-pattern matches after deployment.
- `RUNTIME-DERIVED`: live Alembic remains `0131 (head)`. This release did not
  run a migration and did not change CT125, tenant data, blob data, Valkey,
  Docling or the frontend. The prior exact release
  `760eeb72cac972a9ff2b2763d770f9cfc31d15eb` remains available as the rollback
  image and source directory.
- `RUNTIME-DERIVED`: the exact-SHA public endpoint verifier passed. A
  no-credential, no-file probe of `/api/v1/documents/upload` returned the
  expected HTTP 401 instead of edge HTTP 503 and created no application data.
  The first authenticated production upload is intentionally deferred to the
  owner-controlled synthetic tenant rehearsal.
- `RUNTIME-DERIVED`: the VM126 operational watchdog now expects the exact new
  SHA and image; its service and timer are successful, enabled and active.
- `BLOCKED`: the current push-capable GitHub PAT cannot read or update repository
  Actions Variables (`HTTP 403`), so no provider variable or manual workflow
  dispatch was changed. Scheduled `production-smoke.yml` does not consume that
  variable; it continues its independent public endpoint check.
