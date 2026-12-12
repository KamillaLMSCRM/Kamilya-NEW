# История решений и доработок движка генерации

## CHG-COURSE-LANG-01 — 2026-11-19: один нативный курс на двух языках

Выбор русского и казахского поступает в штатное создание курса. Движок строит
один канонический курс. Дополнительный язык готовится по его полям и утверждается
отдельно. Повторный разбор источника ради второго языка исключён из этого пути.
Редакция языка закрепляется хешем учебного материала, ключей тестов и ссылок
на источники. Старые задания и сертификаты остаются привязаны к своим версиям.
Конкретные прогоны и результаты фиксируются в журнале проверок.

## CHG-VISUAL113 — 2026-11-15: редактор поверх существующего Markdown

UI-only consumer change, не новая версия генерационного пути: исходники,
выбранные модели/reasoning, промпты, worker, сохранение ссылок и генерация вопросов
не менялись. VisualLessonEditor использует прежний lesson PATCH, dirty/session/
source/review/publication owners и общий LessonContent; режим Markdown сохранён.
Формат БД не менялся; caption parser совместимо расширен для экранированных
скобок с прежним URL allowlist. Основные Markdown-блоки читаются старым плеером;
новые экранированные подписи требуют113 для полного отображения — это граница
паритета при откате, не потеря исходного текста/ссылки. В проверках такие подписи
менялись локально и отменялись, не записывались в старые опубликованные курсы.

Source/runtime/tag `37cad08cc231bc4d49d26442de2ffe672c85f61a`/frontend113;
backend112b3bc и worker rollout не выполнялись. Полный source37 web suite1796,
38browser+3style, реальные DEV/prod save/reload и3protected image/no-save cases
на среду PASS.0 application model calls,0 новых document/model-processing runs,
0 клиентских правок; нет оснований повторять генерацию ради этого UI-пакета.
План: docs/plans/2026-10-16_ispring-functional-comparison.md; отдельные ошибки
действий root в ERRORS/AGENT-VISUAL-QA-001 и JOURNAL-DATE-001, не в engine errors.
Подробные receipt/границы: TEST_RUN_LEDGER и .release-evidence/visual-editor113-20261115.

Дата сборки: **11 ноября 2026**. Это отдельный канонический журнал изменений.
Его задача — до очередной правки выяснить, делали ли это раньше, где находится
результат, вызывается ли он сейчас и чем подтверждена его пригодность.

Владелец потребовал вести журнал после повторного предложения «сопоставлять
требования источника с уроками и сохранять условия при правке». Такая работа
действительно выполнялась ранее. Ниже зафиксированы конкретные повторения;
объяснение «раньше просто не было правильного задания» недостаточно.

## Как читать и пополнять

- **ПЛАН** — предложение или контракт; реализация и выпуск из этого не следуют.
- **КОД** — изменение существует в Git или локальном файле. Это не доказательство
  его выбора текущей policy и не смысловая приёмка.
- **ЛОКАЛЬНО** — тест или сохранённый модельный ответ. Полный курс, DEV-worker,
  база, интерфейс и production проверяются отдельно.
- **DEV / PRODUCTION** — только по отдельному точному receipt/отчёту; исторический
  readback не объявляется сегодняшней свежей проверкой окружения.
- **ОБХОДИТСЯ** — модуль сохранён, но новая ветвь исполнения его не вызывает.
- **ОТКЛОНЕНО / НЕ ПРИНЯТО / НЕИЗВЕСТНО** — самостоятельные результаты, которые
  нельзя заменять последующим успешным контролем.

Для новой доработки **до редактирования** добавить `CHG-…`: дата/статус; причина;
похожие прежние записи; фактический прежний и предлагаемый новый путь; сохраняемые,
исключаемые и обходящиеся механизмы; файлы/policy; сохранённый пример и проверка.
После работы дописать точный commit или hashes, результат, обращения/токены,
границы проверки и следующий gate. Смена статуса датируется; неудачи остаются.
Правило обязательно в [AGENTS.md](../../AGENTS.md#история-доработок-движка-обязательная-сверка).

Источники имеют разные назначения:

| Источник | Что устанавливает | Чего не устанавливает |
|---|---|---|
| Git commit и diff | Какие файлы менялись, когда и в какой ветви истории | Выпуск, фактическое подключение, хорошее содержание |
| [Журнал дефектов](GENERATION_ENGINE_ERRORS.md) | Наблюдение, причина/гипотеза, сохранённый пример | Полную актуальную историю успешных изменений |
| [Журнал прогонов](TEST_RUN_LEDGER.md) | Конкретный прогон и его границы | Автоматический перенос результата на следующую версию |
| [Handoff](../CODEX_HANDOFF.md) | Точка продолжения, незавершённые действия | Неизменяемую истину всех старых абзацев |
| CodeGraph / Graphify | Кандидаты связей и путь к исходникам | Семантическую полноту курса, отсутствие дефекта, runtime-переключение |

### CHG-L93I — фактический LOCAL итог, 11.11

Нативный approved cash manifest получен SELECT-only restrictedlms_app: approval97abc070-40b1-4136-9dd8-ba65e54a616f, manifestSHA0a1b5b3f65be04a1e94df1d76639585e1365c9a49fbc3d9d364e182ddba0f6ec. Packetef7a5425/working3c73b32e unchanged;91blocks/264typedsegments concatenate exactly. Full record/receipt native-origin-parity-cash.json, no source/customer mutation.

| Run ID | Тип / модель | Fresh IN/OUT; time | Результат |
|---|---|---|---|
| H10-retained-course03/b | source-first retained editor;gpt-6-luna/HIGH |37476/7895;146.547s|NO_GO: unsupported imperative retained. Additional fiscal option claim subsequently WITHDRAWN as non-exhaustive, not another defect.|
| H10-blind-editorial-qa/b | extra read-only critic hypothesis;gpt-6-luna/HIGH |43968/1459|REJECTED:0findings on known wrong imperative; NOT integrated.|
| H10-retained-course04/b | typed-native-origin retained editor;gpt-6-luna/HIGH |44038/7712;142.562s|Independent LOCAL content GO10L30Q/10originalimages once; accountant field now descriptive, not prescribed. No error hints/manual edits.|

Same6L author and10topic automatic plan supplied from saved responses, NOT native checkpoint cache/replay or fresh complete generation. One positive outcome supports testing inDEV, not a causal guarantee or stable semantic detector. Image pixel/render proof,3freshnativecourses/provider/release gates remain OPEN. H10/origin-cash-full-quality-review.md and document-run-inventory-local93-final.json preserve exact artifact hashes/actual usage/UNKNOWN monetary cost and build. Old failed author6L18Q and earlier editor failures are not relabeled GO.

## Реестр обработок документов по модели и версии

**Обязателен с 11.11.2026 для каждого инженерного прогона.** До вызова сохраняется
intent/run ID; после ответа — фактические stage/model/usage/output receipts; после
QA — отдельный смысловой вердикт и связь с предыдущим run на той же редакции.
Failed/unknown/partial/cached попытки остаются. Первая генерация, обработка
сохранённого курса, только review, адресная правка, extraction и replay — разные
типы; их время/токены нельзя смешивать в стоимость одного нового курса.

Поля полного record: document ID/revision/working SHA и packet fingerprint,
engine version/commit либо LOCAL snapshot, policy/prompt/request hash, выбранная
и фактически сообщённая модель, reasoning, provider system/build fingerprint
при наличии, run/parent/stage IDs, fresh/cache/replay, время, IN/OUT/cached tokens,
денежный расход либо UNKNOWN, output/course hashes, число уроков/вопросов/картинок,
ошибки и независимое QA. Идентичность source packet и SHA рабочей редакции — разные
поля. Смена входной редакции отмечается отдельно от изменения движка. Название
модели-алиаса не доказывает неизменность скрытой provider build; недоступный build
ID остаётся UNKNOWN. Не записывать source/OCR, credentials и персональные примеры.

### Снимок доступных прогонов 11.11 — 18 записей

Это **ограниченная восстановленная выборка**, не полный реестр всех прогонов за
месяц и не все557commits. Детали40наблюдаемых стадий, hashes файлов и причины
отсутствующих полей: [исходный снимок](../../.release-evidence/simple-course-restoration-blind-20261111/document-run-inventory.json),
[расширенные метрики](../../.release-evidence/simple-course-restoration-blind-20261111/document-run-inventory-enriched.json).
Первый снимок сохраняет PDF92 PENDING на момент сборки; ниже завершение транспорта
PDF уточнено отдельно, смысловой QA ещё не объявлен успешным. Кэш не новый расход.

| Run ID | Документ | Движок / commit | Фактическая модель / reasoning | Тип | Свежие + кэш | Токены IN/OUT, свежие | Время; результат | Смысловой итог |
|---|---|---|---|---|---:|---:|---|---|
| isolated91-cash | касса | LOCAL isolated91 | gpt-6-luna / high | isolated review | 1+0 |31926/2738|55.0с;8L28Q|UNKNOWN|
| isolated91-pdf | ДИ из PDF | LOCAL isolated91 | gpt-6-luna / high | isolated review |1+0|33706/1123|24.9с;8L24Q|UNKNOWN|
| isolated91-standards | стандарты26 | LOCAL isolated91 | gpt-6-luna / high | isolated review |1+0|17752/2710|54.6с;4L15Q|UNKNOWN|
| H3-cash | касса | LOCAL92 H3 |gpt-6-luna / high|retained edit|3+0|100620/9754|190.3с;8L28Q|FAIL: добавлена неподтверждённая обязанность|
| H3-pdf | ДИ из PDF |LOCAL92 H3|gpt-6-luna / high|retained edit|3+0|112021/11087|214.6с;8L24Q|FAIL: пропуск/новое усиление ответа|
| H3-standards |стандарты26|LOCAL92 H3|gpt-6-luna / high|retained edit|3+0|54663/6458|132.5с;4L15Q|LOCAL GO|
| H4-pdf |ДИ из PDF|LOCAL92 H4|gpt-6-luna / high|failed worksheet|1+0|34053/12608|UNKNOWN; курс не принят|FAIL shape и смысл|
| H5-cash |касса|LOCAL92 H5|gpt-6-luna / high|retained edit|3+0|110718/11745|225.9с;8L28Q|FAIL: обязанность из образца пропущена ревью|
| H5-pdf |ДИ из PDF|LOCAL92 H5|gpt-6-luna / high|retained edit|3+0|134323/13543|257.6с;8L24Q|LOCAL GO|
| H5-standards |стандарты26|LOCAL92 H5|gpt-6-luna / high|retained edit|3+0|58107/7614|151.2с;4L15Q|FAIL: не замечено условие места|
| H6-cash |касса|LOCAL92 H6|gpt-6-luna / high|example guide control|2+1|78646/10379|196.3с;8L28Q|FAIL; guide удалён|
| H7-cash |касса|LOCAL92 H7|gpt-6-luna / high|addressed edit; supplied QA|1+1|38616/7435|139.3с;8L28Q|LOCAL GO, не blind discovery|
| H8-retained-standards |стандарты26|LOCAL92 H8|gpt-6-luna / high|retained five-role edit|3+1|68530/11184|215.5с;4L15Q|LOCAL GO; обнаружил explanation reviewer|
| native91-standards |стандарты26|b71b89f6|gpt-6-luna / high|fresh DEV course|3+0|53970/11127|346.4с;4L15Q|FAIL: условие места|
| native91-pdf |ДИ из PDF|b71b89f6|gpt-6-luna / high|fresh DEV course|3+0|109164/16701|445.1с;8L24Q|FAIL: предотвращение конфликта|
| native91-cash |касса|b71b89f6|gpt-6-luna / high|fresh DEV course|3+0|101083/15979|435.2с;8L28Q/10images|Контент пригоден; source-review дефект истории|
| native92-standards |стандарты26|20a5d281|UNKNOWN¹|fresh DEV course|ожидает checkpoint|UNKNOWN|487.6с;4L15Q|FAIL: «рядом» не задаёт границу территории|
| native92-pdf |ДИ из PDF|20a5d281|UNKNOWN¹|fresh DEV course|ожидает checkpoint|UNKNOWN|699.5с;9L30Q|Транспорт completed; смысловой QA pending|

¹ В DEV92 выбрана Luna6/HIGH; фактическую модель и полный per-stage расход
заполнить по прямому checkpoint/usage readback, не по настройке маршрута. Денежная
стоимость managed Luna для этих прогонов UNKNOWN; её не выводят из API-тарифа.
L/Q у isolated/retained — размер переданного/исправленного курса, не новая генерация.

**Наблюдаемая динамика, без причинной подмены:** на стандартах H3/H8 исправляли
сохранённый пример, но H5 и свежий DEV92 снова пропустили условие. Поэтому
«локальный пример исправлен» не равно улучшению новой генерации. На ДИ H3/H4
не прошли, H5 восстановил обязанность; свежий92 проверяется целиком. На кассе
H6 не помог обнаружению, H7 подтвердил только адресное исправление. Это разные
результаты, а не одна общая зелёная оценка последней версии.

Сравнения дополняются по тому же run ID; новый прогон получает новый ID и parent,
старый не переписывается. Для будущих моделей/версий действует тот же контракт.

### Обновление native92 после прямого readback и QA — 11.11

Оригинальный pending/UNKNOWN снимок выше сохранён в evidence; это дополнение,
а не замена неудачи успехом. Оба job завершились без ручной правки курсов.
Прямой SELECT-only readback ограниченной роли `lms_app` подтвердил модель,
HIGH route fingerprint, пять отдельных стадий и JSONB custody:
[checkpoint receipt](../../.release-evidence/simple-course-restoration-blind-20261111/checkpoint-read92.executed.json).

| Run | Модель фактически | Fresh calls | IN/OUT | Время | Последующий полный QA |
|---|---|---:|---:|---:|---|
| native92-standards |gpt-6-luna/HIGH|5|96239/16104|487.625с|FAIL: условие территории не задано; [полный review](../../.release-evidence/simple-course-restoration-blind-20261111/native-dev92-standards/independent-quality-review.md)|
| native92-pdf |gpt-6-luna/HIGH|5|210439/27935|699.5с|FAIL: не раскрыта превентивная обязанность; претензия к distractor о ставке позднее ОТОЗВАНА как недоказанная; [review с сохранённой первой оценкой и adjudication](../../.release-evidence/simple-course-restoration-blind-20261111/native-dev92-pdf/independent-quality-review.md)|

По сравнению с native91 на той же редакции standards вход вырос53970→96239,
время346.4→487.6с, но ошибка условия снова осталась. PDF вход109164→210439,
время445.1→699.5с; уроков/вопросов стало8/24→9/30, права и ответственность
дополнены моделью, но существенный пропуск сохранился. **Увеличение числа стадий
само по себе не подтвердило улучшение качества.** Третий fresh92 не запущен
после общего провала; существующий PDF завершён, ничего не отменялось наугад.

В PDF QA была также первоначальная претензия к дополнительной проверке; после
сверки §3.1.4 и формулировки «в установленном порядке» она снижена до advisory.
Это исправление оценки аудитора, не установленный третий дефект движка.

### CHG-DOC02 — 11.11: обязательный реестр document/model/version runs

- По указанию владельца добавлены18доступных инженерных прогонов/40наблюдаемых
  стадий, исходный immutable snapshot, расширенные метрики и прямой native92
  readback. AGENTS/PROJECT-CONTEXT закрепляют intent-before-call и результат
  после ответа/QA, разделение fresh/cache/replay и поколения/edit/review/extraction.
- Показаны неудачи и возврат ошибок после локальногоGO; отсутствие provider build
  ID/цены/старого snapshot не заменяется предположением. Новый запуск должен
  появиться здесь до inference, затем дополниться фактической моделью/расходом/
  результатом. Более ранние недели ещё не восстановлены покомпонентно;557Git
  commits — другая инвентаризация, не557генераций.

### Следующий ограниченный контроль, ещё НЕ результат

| Run ID | Документ / вход | Движок | План / модель | Статус |
|---|---|---|---|---|
| scope93-standards-negative-01 | свежий сохранённый native92 standards; workingSHA8febe470…; полный банк без key/body/explanations | LOCAL93A, base20a5d281; новый custody envelope над прежним v16 reader | 1fresh actualgpt-6-luna/HIGH;19444in3798out74.328s; noauthor/editor/targethints | LOCAL обнаружение: q3-2 DEPENDS/FOUND с альтернативной внешней процедурой;14peerquestions не flagged;0sourcequestions. Не freshcourseGO |
| scope93-standards-positive-01 | тот же saved bank, только синтетическая замена недостаточного места на явное inside-settlement условие; не правка native курса | тот же LOCAL93A/runtime snapshot | 1fresh Luna6/HIGH;19452in3432out;67.25s | PASS контроль:0proposals/15UNIQUE, нет ложного DEPENDS; H9/controls-positive/d/result.json |
| scope93-pdf-negative-01 | полный saved bank свежего native92 PDF; workingSHAea0b2408…; без key/body/explanations | тот же LOCAL93A/runtime snapshot | 1fresh Luna6/HIGH;48819in5362out;101.438s |30UNIQUE/0question-proposals;1source-question о приоритете начальников не требуется для реальных карточек; прежняя претензия к rate option ОТОЗВАНА как недоказанная; H9/pdf-rate-source-adjudication.md |
| prose93-pdf-negative-01 | полные9текстов fresh92 PDF, без тестов/ключей; тот же approved workingSHAea0b2408… | LOCAL93B role candidate; прежняя editorial schema/compiler | 1fresh Luna6/HIGH;52107in5348out;101.562s | FAIL: не найден пропуск профилактики конфликта; добавления о расписании/ознакомлении не приняты как доказанные дефекты; H9/prose-controls/c/result.json; в worker не переносить |
| prose93-pdf-positive-01 | ранее принятые8текстов H5 PDF; тот же approved source | тот же LOCAL93B role candidate |0calls/0tokens|NOT_RUN: negative не подтвердил гипотезу; дальнейший расход на эту роль отменён|
| unit93-standards-II-01 | буквальный source block IIкатегории + его I-category reference/общий context; original workingSHA8febe470… не меняется | LOCAL93C source-view experiment, base20a5d281 | модель не вызвана;0model tokens; остановка до selected-unit/request записи при чтении provider config | PRE_MODEL_FAILED DevReleaseBlocked; не семантический результат и не неизвестный модельный ответ |
| unit93-standards-II-02 | тот же источник/блок/роль; предыдущий model request не отправлялся | тот же LOCAL93C; immutable harness/output ID, расширенная safe диагностика |0model calls/0tokens|PRE_MODEL_FAILED: provider config GET TimeoutError;001request отсутствует|
| unit93-standards-II-03 | тот же буквальный unit и роль; рабочая редакция не меняется | LOCAL93C; тот же approved DEV credential из уже проверенного immutable worker env, только RAM/SSH; без Render GET |0calls/0tokens|PRE_MODEL_FAILED: root передал список в helper, ожидающий packet; ValueError до001request; credential read прошёл, модель не вызывалась|
| unit93-standards-II-04 | один буквальный II-category block +3 точных supporting blocks;5644source characters; исходная редакция неизменна, старый курс/замечания в payload не входят | LOCAL93C pure simple_source_unit module SHA842c876b…; harnessSHAa583164f…; base20a5d281 |1fresh gpt-6-luna/HIGH;12549in1680out;34.0s|4вопроса/ключи/объяснения без установленной ошибки; урок NOT_YET_ACCEPTED: не раскрыта отсылка к действиям при передаче; independent review; H9/unit-controls-04/d/result.json|
| unit93-standards-II-05 | тот же буквальный unit + целый текущий урок/4вопроса из unit04; без списка дефектов/целей правки | LOCAL93C ordinary editor role, тот же selected-source builder/schema |1fresh gpt-6-luna/HIGH;14054in1986out;40.406s|LOCAL_UNIT_PASS после independent QA/adjudication; модель сама раскрыла зависимости;1L4Q,IDs/keys сохранены; H9/unit-controls-05/d/independent-review.md; не полный курс/DEV proof|

Evidence последнего контроля: [intent](../../.release-evidence/simple-course-scope93-20261111/controls/d/intent.json),
[result](../../.release-evidence/simple-course-scope93-20261111/controls/d/result.json),
[8-file source snapshot](../../.release-evidence/simple-course-scope93-20261111/source-snapshot.json).
Actual native92 metrics/model/QA в [новом неизменяемом снимке](../../.release-evidence/simple-course-restoration-blind-20261111/document-run-inventory-final-native92.json):18runs/50observedstages;
первый pending snapshot сохранён. Изолированный LOCAL93control — девятнадцатая
обработка, зарегистрированная отдельно до inference, без новой генерации курса.

## Подтверждённые повторения и места утраты поведения

| Семейство | Прежняя реализация/наблюдение | Что произошло позже | Состояние на 11.11 |
|---|---|---|---|
| Источник → действия → уроки | Октябрьские планы; ENG-025, ENG-042; `2370a35a`, `df91ad9e` | В новом simple-пути старые atomic/compact/focused проверки не вызываются | Сам подход повторяется; сохранённый код не удалён, но обходится |
| Урок отдельно от теста | ENG-006/007, `dc8846ba`, `5467e5ae`, focused `4a3ec606` | Simple V1 снова проверял полный курс совместно | Возврат к разделению в локальном V2; ещё не принят |
| Условие/носитель/ветвь процедуры | ENG-008, ENG-041, ENG-052 | Новые модели повторили перенос или потерю условия | DEV91: вопрос без нужного места; PDF-правка усилила действие без области применимости |
| Составная обязанность | Предотвращение и сообщение разбирались в focused-пути | Общее ревью приняло только сообщение | В ДИ DEV91 и первом retained92 пропущено предотвращение конфликта |
| Актуальный текст против истории | ENG-012, ENG-043; текущие targets/доказательства в `df91ad9e` | Simple V1 снова передал исходные цитаты решений рядом с исправленным текстом | В V2 исключены заменённые quotes/offsets; причины решений и исходный аудит сохранены |
| Незакрытое замечание не пропадает | ENG-002/007/044/047/053, revision-bound retention | V2 собирает вопросы двух reviewers, но наружу берёт список editor | Открытый риск по исходникам; не объявлен подтверждённым случаем потери в живом задании |
| Реальная регистрация нового пути | ENG-021: managed admission выбирал старую policy | Simple был разрешён снаружи, но не во внутреннем owned-stage | `b71b89f6`: общий точный guard + тесты настоящего seam, без model calls |
| Форма/пример ≠ универсальная обязанность | Общие source-scope инструкции существовали | Retained cash92 назначил действие бухгалтеру из примера формы | Не принято; не выдавать за новую неоднозначность для клиента |
| Хороший сохранённый ответ ≠ стабильная генерация | Ранние эталонные/локальные курсы | Следующая native генерация дала иные ошибки | Каждый новый путь требует своих полных курсов; выбранный удачный ответ не доказательство повторяемости |

### Где проходит граница нового и старого пути

Проверено по исходникам текущей рабочей копии; это не отдельный runtime-readback:

```text
ordinary API admission → stored review_policy → generate_v3_course_from_corpus
  simple v1/v2 → generate_simple_course → simple controller
  other practical policy → generate_practical_course
      focused v36 → run_focused_cycle
      coherent v35 → run_coherent_editorial_cycle
      autonomous/joint → run_autonomous_editorial_cycle
```

См. [service.py](../../apps/api/app/modules/ai/v3/service.py),
[simple service](../../apps/api/app/modules/ai/v3/simple_course_service.py),
[practical service](../../apps/api/app/modules/ai/v3/practical_service.py).
В исходниках старые ветви сохранены. **Переключение на simple — обход этих
механизмов, а не их перенос.** Историческая совместимость старых jobs не доказывает,
что новые jobs получают их защиту. Не следует механически вернуть весь каскад:
сначала явно выбрать необходимые свойства, проверить их на сохранённых случаях
и измерить цену нового реально вызываемого пути.

## Существенные этапы с проверкой смысла и границ

### CHG-ARCH01 — архивная незавершённая линия LOCAL и Graphify-план

- Исходный запрошенный владельцем план найден в сохранённом worktree:
  [IMPACT_ADDENDUM_V88_V9.md](<C:/Kamilya New/Kamilya-NEW/.worktrees/cabinet-release-20261018/docs/product/contract-modules/lesson-cycle/IMPACT_ADDENDUM_V88_V9.md>).
  Снимок SHA256 `2dc4a694612f7b19365529ccae267fff96867e31274b933b8cf42750a4d3c4e1`.
- Его собственные записи 27–28.10 прямо говорят: Graphify-derived plan **не
  завершён**, LOCAL discrete engine ещё не подключён к native worker,
  три полных курса/67семейств/16неоднозначностей, DEV DeepSeek и production OPEN.
  Значит, нельзя считать прежний план выполненным по большим номерам локальных
  итераций или числу зелёных тестов. Ссылки на AI-QUALITY-101/116–120 и старый
  `ERRORS.md` — адреса архивных доказательств, не текущие исправленные симптомы.
- Этот архив содержит незакоммиченные попытки; они **не представлены полностью
  Git-реестром**. Их наличие сохранено отдельной ссылкой, а не потеряно при смене
  worktree. Клиентские/архивные данные при этой сверке не изменялись.
- Сохранённый [разбор MICRO R14](<C:/Kamilya New/Kamilya-NEW/.worktrees/cabinet-release-20261018/docs/testing/2026-10-29-microcredit-r14-token-analysis.md>)
  восстанавливает400учтённыхвызовов,7402839input/652708output,8055547всего,
 5828секунд,26уроков/73вопроса; RUNNER_FAILED, не принято. Числа взяты из отчёта
  по400provider-records; текущей повторной сверки каждого raw record не было.
- [Историческое сравнение расхода](<C:/Kamilya New/Kamilya-NEW/.worktrees/cabinet-release-20261018/docs/testing/2026-10-30-generation-token-comparison.md>)
  отличает сентябрьские105свежихGLMвызовов+52replay от R14. Оно уже фиксировало:
  весь набор фактов выбирается при помещении в лимит, а semantic narrowing без
  проверенного блока/связей возвращается к прежнему контексту. Наличие selector
  не означало корректное создание блоков или экономию в worker. Это ещё один
  прежний случай «реализация есть, её эффективное использование не доказано».
- В архивном handoff есть DeepTutor/Gemini/NotebookLM-сравнения и отдельный
  `.release-evidence/deeptutor-eval-20261030/REPORT_RU.md`. Это эксперименты,
  не интеграция в production: разные модели/адаптеры/источники, неполные и ошибочные
  запуски не дают честного A/B победителя. Они указаны для дальнейшего поиска;
  полная переоценка этих внешних движков в нынешнюю проверку не входила.

### CHG-H01 — 19–20.10: полнота правил, списков и условий уже была целью

- Код: `32e3afa2`, `fb9a8343`, `d616ff9e`, `0338f3b9` и соседние commits в полном
  реестре ниже. Названия и diffs устанавливают существование изменений, не успех.
- Исторический план `docs/plans/2026-10-19_lombard-generation-quality.md` доступен
  через `git show 32e3afa2:docs/plans/2026-10-19_lombard-generation-quality.md`.
- Уже требовались исходник → уроки **и** вопросы, независимое сравнение,
  свежая генерация и браузер. Отсутствующий тогда Graphify не был проверкой смысла.
- Вывод: нынешнее предложение «сравнить источник с уроками» не новое изобретение.

### CHG-H02 — 30–31.10: смысловые блоки, зависимости и V3

- `0ad011cc`: исторический root-cause plan описывает потерю управляющего условия
  при разбиении факта между блоками. Предложены зависимости соседних блоков/явное
  восстановление governing scope; это план, не подтверждение выпуска.
- `5dd36ad0`: historical quality plan различает полноту обучения и вопросы,
  сохраняет определения, исключения и ссылки; семантические gates оставались OPEN.
- Оба файла извлекаются `git show <sha>:docs/plans/2026-10-30_generation-engine-root-cause-and-plan.md`
  / `...generation-engine-quality.md`; commits входят в предков текущего HEAD,
  даже если файлы отсутствуют в текущем checkout.
- `f41c9aab` — V3 contracts/prompts/engine; `08349a32` — pipeline/persistence;
  `a915ea50` — транзитивные зависимости и передача ссылок/замечаний.
- Не смешивать существующую ветку другого агента с её фактическим объединением:
  `feat/v3-universal-cogen-assessment-bank`, `fix/generation-quality-audit-20261030`
  доступны локально; ancestor-состояние каждой фиксации приведено отдельно.

### CHG-H03 — 03–04.11: раздельная проверка и стоимость повторов

- V3 live/DEV запись в `ERRORS.md` описывает 36 принятых вызовов/20reviews,
  отсутствие готового курса и повторную передачу источников. Это отрицательное
  свидетельство, которое нельзя закрыть локальными 4948+47 тестами.
- `2370a35a` добавляет `practical_atomic_audit`/`practical_lesson_cycle`.
- [План 04.11](../plans/2026-11-04_practical-engine-release.md) уже описывает
  самостоятельный вопрос, prose/source-first coverage и разбор замечаний до правки.
- `dc8846ba`, `3a721225`, `5467e5ae`: разделение вопроса/текста, правильности ответа
  и полноты курса. Результат сохранённого P16-контроля не равен трём DEV-курсам.

### CHG-H04 — 05.11: типы замечаний, частичная правка и потеря первоначальной цели

- ENG-005: один источник в нескольких уроках ошибочно отвергался; связь many-to-many.
- ENG-006/007: покрытие не равно неверному ответу; несвязанная quiz-правка не может
  закрывать первоначальный учебный пробел.
- ENG-010/018/019/020: нельзя свести связное обучение к буквальным фразам;
  сжатие/смена роли может потерять обязанности и общие инструкции.
- P30 `e9c9571d` → `e1b5b945`/`002d7908` → coherent P31 `a416116c`.
- ENG-021: implementation существовал, но managed DEV admission выбрал v29;
  `c450f1af` исправил маршрут. Наблюдение v31 stage/save — доказательство маршрута,
  не содержательной полноты всех курсов.

### CHG-H05 — 06–07.11: согласование источника, части и иллюстрации

- `bad2df02`: человеческое одобрение рабочей редакции перед генерацией.
- ENG-027/029: модельное замечание об исходнике не должно теряться при косметической
  правке или неполном решении. Исправление исходника не даёт права выдумывать норму.
- `60681e1e`: выбор частей документа и встроенных иллюстраций; оригинал/рабочая
  редакция/хэш/approval/активы остаются разными сущностями.
- `87c423e8`, `ae11c4d3`: сохранённый ответ и его точная stage identity для replay.
- Границы исторической приёмки и оригинальных картинок описаны в старом handoff;
  это не сегодняшняя повторная проверка опубликованных клиентских данных.

### CHG-H06 — 09.11: единое текущее редакторское доказательство

- `d28d3cc4`, `1506f368`, `27391ca9`, `7b17e42d`: autonomous/joint review,
  объединение наблюдений, доказательства по текущим targets, дедупликация вопросов.
- ENG-040/043/044/045/047: исправленный текст мог проверяться по старой претензии;
  частичный ответ мог отбросить хороший остаток; неподтверждённая претензия могла
  повторяться; ремонт доказательства мог стереть актуальное доказательство.
- `df91ad9e`: operative-list guidance/актуальные targets; `7bc6f129`, `947afed9`
  уточняют решения и сохранение. Модули остались, simple-путь их не вызывает.
- Их собственные старые дефекты и расход — основание не возвращать каскад вслепую,
  но отказ от каскада требовал явной матрицы сохранения нужного поведения.

### CHG-H07 — 09–10.11: буквальный источник и focused v36

- `d58b9040`: literal-source/coherent current review после ошибочной производной карты.
- ENG-049/050: родительские/дочерние команды правки конфликтовали; производная карта
  сохраняла ошибочное ограничение даже после проверки.
- `4a3ec606`: focused v36; отдельные source/action/object и key-blind проверки.
- ENG-052: перенос условия между объектами/ветвями и смешение предотвращения с
  сообщением. Локально выбранные исправления не доказали стабильную blind discovery.
- ENG-053: у потерянного замечания была привязка к текущей ревизии; этот инвариант
  нужно явно переносить при новой orchestration.

### CHG-H08 — 10.11: публикация двух новых клиентских курсов с ручной QA

- Исторический handoff production88 фиксирует два новых курса PDF и кассы,
  оригинальные10картинок и неизменность старой когорты. Это поставка, но не полная
  автономность движка: отдельные финальные правки выполнены вручную с разрешения.
- ENG-055: широкий кассовый distractor пережил whole-course review.
- Клиентские опубликованные курсы не используются как разрешение менять их при
  текущем эксперименте. Сравнение с эталоном не должно скрывать его первоначальный
  пропуск двух перечней городов и последующее исправление.

### CHG-H09 — 10–11.11: авторский null-контракт и JSONB custody

- `a23b4f30` / 0.11.89: null-only extensions, source decisions в editor,
  адресные правки по сохранённым замечаниям с сохранением хороших частей.
- Исторический авторский ответ был получен, но tuple/list изменились в JSONB.
  ENG-056; `16504ca0` / 0.11.90: каноническая JSON-представимость и ограниченный
  owned replay без повторного запроса. Это техническое исправление, не новое
  доказательство обнаружения смысловой ошибки.
- Приёмка production90 имеет отдельный отчёт в worktree
  `engine-author-transport-20261110/docs/testing/2026-11-11-engine90-production-acceptance.md`.
  Текущие локальные92изменения в production90 не включены.

### CHG-H10 — 11.11: outline-прототипы отклонены, simple V1 подключён

- ENG-057: outline → author → combined editor потерял действие при передаче смены;
  разделение review/editor не исправило scope, а outline повторно переподчинил его.
- Прототипы сохранены в `.release-evidence/simple-course-editor-20261111/local-r2..r4`;
  они отклонены, не удалены из истории и не объявлены рабочим выпуском.
- `fb0fecae`: author непосредственно из утверждённого источника → reviewer → editor,
  без model outline и старого semantic cascade. Подробные локальные расходы/правки:
  [отчёт](2026-11-11-simple-course-editor.md).
- **Что сохранено:** source custody/approval, null-normalization, worker/persistence,
  proposed provenance, lease/cold replay. **Что обходится:** старые focused/atomic/
  joint проверки. Перенос их существенных свойств не был доказан общей матрицей.

### CHG-H11 — 11.11: реальный transport seam и DEV91

- Первый native job `fb0fecae` завершился до курса: наружный transport признавал
  SIMPLE, следующий owned-stage gate — нет. Отрицательный job сохранён.
- `b71b89f6` разделяет общий exact guard между слоями; тестируется собранный путь
  всех стадий, cold replay, отрицательные source/owner/request/policy случаи.
- В DEV91 получены три полных курса: **4L15Q**, **8L24Q**, **8L28Q/10картинок**;
  **9 вызовов**, **264217 input / 43807 output**, reasoning HIGH. Денежная стоимость
  managed Luna **UNKNOWN**, распознавание исключено.
- API/source/route/custody/assets readback выполнен; общий semantic GO отсутствует:
  ENG-058 фиксирует место в вопросе, часть обязанности и устаревшее слово.
- Источник evidence `.release-evidence/simple-course-editor-nativefix-20261111/`.

### CHG-L92A — 11.11: раздельные bodies/cards и текущие решения, ЛОКАЛЬНО

- Основание: CHG-H03/H06/H07, ENG-043/052/058. Это повтор существующего принципа
  в другом controller, а не новое решение по существу.
- Новый V2 оставляет четыре роли: author, body review, card review, editor.
  Реальный quiz title виден постоянно; отсутствующий контекст нельзя брать из
  соседних вопросов/скрытого урока. Старое слово из replaced quote не считается
  текущим источником; все интерпретационные причины решений сохраняются.
- Файлы: `simple_course_editor_v2.py`, policy/router/service, shared stage guard,
  `practical_author_transport.py`, scoped tests. V1 не переписывается.
- Retained standards:3вызова **54663/6458**, исправлены только prompt/explanation,
 4текста/14соседних вопросов/варианты/ключи сохранены; независимая локальная приёмка.
- Retained PDF:3вызова **112021/11087**, составная обязанность снова пропущена,
  правка ключа усилена без условия пригодности; **НЕ ПРИНЯТО**.
- Retained cash:3вызова **100620/9754**, устаревшая формулировка не вернулась,
 10активов сохранены,0sourcequestions; добавлено неподтверждённое действие бухгалтера
  из примера формы; **НЕ ПРИНЯТО**. Это ошибочная нормативизация примера, не новый
  вопрос владельцу исходника.
- Root и первый независимый аудитор тоже пропустили standards scope; другой
  cash scope вывод отозван после сверки реально видимого quiz title. Нельзя считать
  все замечания root/агента безошибочным эталоном.
- H3=`.release-evidence/simple-course-editor92-20261111/`. Не применено к native
  курсам, не commit/deploy. Никакого нового paid DeepSeek вызова.

### CHG-L92B — 11.11: source worksheet внутри того же review, ЛОКАЛЬНО/НЕ ПРИНЯТО

- Основание/повтор: CHG-H01/H03/H06/H07/L92A. Старый принцип source-first coverage
  возвращён в новый4callcontroller; отличие — явный worksheet по source blocks,
  независимым action/actor/condition и точным excerpts, вместо списка впечатлений.
- Что добавлено: `simple_course_content_review_v2.py`; регистрация нового schema
  в `response_contracts.py` и существующем `simple_stage_allowed`; role tests,
  actual owned seam/cold replay. Нет нового critic call/loop или semantic regex.
- Structural scope/source/excerpt проверки не доказывают entailment. Все blocks
  могут быть формально перечислены, а обязанность всё равно ошибочно признана taught.
- Финальный локальный API unit **7943 PASS /1skip/7warnings**, baseline **1004/2174**;
  focused transport/controller/source **102 PASS**, critical-journey gate **6 PASS**.
- H4=`.release-evidence/simple-course-editor92-worksheet-20261111/retained92/edit/c`:
  один известный ответ Luna **34053 input /12608 output**,229source refs учтены
  без пропусков/дублей,31group/89components. Ответ отвергнут `_ResponseDecodeError`:
  один row помечен context, но содержит component. Editor не запускался; повторов нет.
- Даже до structural rejection ответ признал избегание конфликта taught по
  фразе о сообщении; требование содержания не выполнено. Следовательно, раздувание
  отчётности само по себе не решило ошибку. Сохранять результат отрицательным.
- Открыт отдельный custody risk: reviewer-only source question может отсутствовать
  в финальном editor-only списке без явного disposition. Установлено по коду,
  но не воспроизведено как реальная потеря в native job. Не смешивать с подтверждённым
  старым ENG-053. Изменения не приняты, не выпущены; сначала завершить историческую сверку.

### CHG-DOC01 — 11.11: обязательная история перед новой доработкой

- Запрос владельца: фиксировать каждую доработку и сверять новые предложения с
  прежними реализациями, чтобы не повторять одинаковые попытки под новыми словами.
- Добавлены этот журнал и ссылки/обязательный preflight в `AGENTS.md` и
  `docs/PROJECT-CONTEXT.md`; текущая задача — документация и проверка связей.
- Не меняет runtime/policy/client data/бюджеты. Снимок всех доступных Git-изменений
  приведён ниже, локальные незакоммиченные попытки L92A/L92B отмечены отдельно.
- Графовая сверка и проверка ссылок приведены после автоматического реестра.

## Полный доступный Git-реестр

### CHG-L92C — 11.11: перенос подтверждённых свойств в simple, LOCAL ПРОВЕРЕН

- Основание: новый запрос владельца восстановить удачные наработки по этой истории;
  CHG-H03/H06/H07/H09/L92A/L92B, ENG-042/043/053/058. Два независимых аудитора
  сверили код и доступные raw artifacts. Устойчивого автономного обнаружения
  составной обязанности в старом движке не доказано; это не объявляется «потерянной
  гарантией», которую достаточно включить.
- **KEEP:** прямое авторство из полной утверждённой редакции; текущие решения и
  причины без replaced quotes; source/actor/route custody, JSONB/cold replay,
  оригинальные активы и исторические policy. Никакой смены reasoning/model/provider.
- **RESTORE:** узкий content-versus-question edit authority и сохранение peer
  text/questions/media из `practical_source_editor._restrict`/revision compiler;
  журнал явного решения каждого reviewer source-question, привязанный к source/
  draft, вместо его молчаливого исчезновения в editor-only списке.
- **REUSE:** сохранённое prose-only literal source→lesson задание из
  `engine-author-transport-20261110/.release-evidence/source-alias-r73/blind-editor91-r2/c/001.request.json`.
  Оно обнаружило конкретное пропущенное направление обращения клиента; это один
  положительный control, не общая гарантия и не source-only reader до знакомства
  с курсом. Сохраняется исходник как authority и domain/severity/basis из существующего
  editorial-review контракта; сравнение с уроками отделено от question cards.
- **DROP from active V2:**229block worksheet, уже дважды не подтвердивший нужное
  смысловое поведение; сохранить его файлы/raw/снимки как отклонённый эксперимент.
  **BYPASS:** прежний полный каскад и отдельный source-reader эксперимент, улучшение
  которого не подтверждено. Не добавлять ещё один общий critic или retry-loop.
- Файлы: simple V2 orchestration, отдельный versioned revision-contract/merge helper,
  response-contract registration/actual owned-stage gate, focused tests. V1 не меняется.
- Перед правкой сохранить точный исходный LOCAL92snapshot. Регрессии: quiet editor
  не теряет reviewer source-question; явное разрешение имеет source/draft/disposition;
  content-правка не переписывает quiz, question-правка не переписывает prose/peers;
  исходные10images/ключи/IDs/order сохранены; неверные refs/stale fingerprints reject.
- Модельные сохранённые контроли: PDF compound duty+scope, standards location,
  cash current history/example roles/media; в blind discovery не передавать root
  target hints. Адресный repair ранее зарегистрированного замечания маркировать
  отдельно, не выдавать его за blind discovery. Новые полные курсы только после
  сохранённых контролей; exact DEV/DeepSeek/protected production остаются отдельными.
- Результаты/токены/новые hashes: ещё не получены; дополнить после проверки.

### CHG-L92D — 11.11: перенос границы «образец формы / действие», ОТКЛОНЁН ПО КОНТРОЛЮ

- Основание: CHG-H05/L92A/L92C, ENG-034/035/058. Старый preparation
  `_VISION_REVIEW_TASK` различает печатную строку подписанта, пустое поле и реальную
  подпись/выполненное действие. Новый prose reviewer получил literal OCR, но не эту
  границу: сохранённый H5cash3calls110718in11745out оставил неподтверждённое действие
  бухгалтера. Вход проверен локально: OCR/пометки примера присутствуют; гипотеза
  потери текста отвергнута. Полный source payload с данными примеров не включать
  в распространяемый отчёт; использовать только хэши/счётчики/нормативные выводы.
- Изменение: перенести existing example-authority distinction в prose-review role
  при наличии исходных illustration markers. Не игнорировать изображения вообще:
  обязательные поля/действия, явно заданные инструкцией, остаются обязательными.
  Печатная роль/строка подписи на образце сама не назначает действие организации.
- KEEP: source/course/approved meaning и остальные роли/схемы. Это не новая
  source-interpretation regex, не новый critic и не переиндексация исходника.
- Контроль: повторить только изменённое prose review и адресный editor; прежний
  card review разрешено воспроизвести лишь при точном равенстве request bytes/
  source/draft/schema. Сохранить отрицательный H5cash, явно учесть новые обращения.
  PDF/standards без image markers должны сохранять прежние review bytes.
- Состояние: локальная гипотеза переноса, не доказанное исправление; выполнить
  сохранённый контроль и независимую сверку до DEV. Новые три курса не запускать
  ради проверки этой одной ошибки.
- Результат11.11: H6 вернул те же неполные выводы; accountant assignment остался.
  2freshcalls78646in10379out плюс точный replay прежнего card review,0новыхвызовов
  на replay. Дополнительная инструкция снята из активного кандидата; её точный
  controller/raw сохранены. Повторное промпт-подстраивание этого случая прекращено.

### CHG-L92E — 11.11: восстановление key-blind данных и отдельного объяснения, LOCAL ПРОВЕРЕН

- Основание: CHG-H03/H07, `practical_option_predicates` из старого focused пути;
  отдельная проверка объяснений уже была в истории `906b5a11`. Текущий simple
  card payload фактически включает `correct_index`, `explanation` и author refs.
  Это проверено на сохранённом запросе H5standards002; проверяющий не работает
  только с видимыми ученику данными. Новый повторный H5standards3calls58107in7614out
  снова не заметил пропущенное место l3q2, поэтому общий заявленный standalone brief
  недостаточен при подсказанном авторском ключе. Нельзя считать это гарантированно
  единственной причиной всех смысловых ошибок.
- RESTORE: существующие `option_predicates_messages/format/interpret` без авторского
  ключа, объяснений и refs в независимых item payloads; добавить реально видимый quiz
  title к prompt, чтобы не терять законный контекст. Исходник остаётся полным.
- KEEP: source→prose review; точный source/draft, scoped editor и retention.
  Объяснения не удаляются из проверки: отдельный bounded explanation-review
  использует исходник и вопросы/ключи/объяснения, его результат не поступает назад
  независимому solver. Объединить текущие наблюдения перед адресным editor.
- Новый путь имеет5содержательных вызовов на новый курс: author / prose / independent
  options / explanations / editor. Это фиксированные роли, без каскада повторных
  критиков и без подбора модели; HIGH остаётся. Увеличение с4до5обосновано разделением
  непересекающихся видимостей, а не правилом «повторить ещё раз».
- До модели: RED payload-leak regression; exact five-phase owned transport/cold
  replay и forged-policy/source/request negatives. Сохранённые неизменившиеся
  requests можно replay лишь при полном byte/schema/fingerprint equality; это не
  свежая генерация. Старые policy и их checkpoint identity не переписываются.
- Файлы: новый тонкий wrapper над existing key-blind primitive, V2 controller,
  stage guard/progress и mandatory regressions. Никаких новых semantic regex.
  Критерий: независимый solver не получает hidden key/explanation/body; модельные
  выводы ещё требуют независимой содержательной проверки, не становятся truth.

### CHG-L92F — 11.11: незакрытая независимая проверка → actionable draft, LOCAL ПРОВЕРЕН

- Сверка: CHG-L92C/E уже сохраняют молчание editor и findings без поля, но новый
  key-blind wrapper сохраняет UNDECIDABLE только в nested diagnostics. Независимый
  аудит нашёл реально не подключённый consumer: materializer читает proposals,
  source questions и unapplied findings, но не independent unverified observations.
- RESTORE тот же инвариант retention, без новой модели: source/draft-bound
  UNDECIDABLE становится адресным ordinary editorial issue с question_id.
  Это не неоднозначность исходника и не автоматический запрет создать черновик.
  Последующая правка вопроса не считается разрешением без проверки; retain
  reviewed-draft fingerprint и final question fingerprint отдельно.
- До исправления: добавить actual native service/five-owned/cold replay regression
  с quiet explanation/editor и одной UNDECIDABLE, показать отсутствие issue.
  Затем consumer с проверкой source/draft/target custody и повтор той же регрессии.
- Файлы: simple_course_service и owned-transport/service tests. Никаких новых
  prompt/semantic guard/cascade/provider или клиентских изменений.
- Отдельное замечание аудитора о guide L92D не принято: он намеренно удалён после
  отрицательного H6. Это не потерянная успешная наработка, повтор запрещён.

### CHG-L93A — 11.11: вернуть DEPENDS / контрпример самого вопроса, ПРЕДЛОЖЕНО

- Сверка CHG-H03/H06/H07/L92E, ENG-058 и фактических callbacks: nativeDEV92
  standards cf2b111d завершён487.625s/4L15Q, но вопрос02e18b14 использует «рядом
  с офисом» вместо условия одной территории; first-workday ответ зависит от
  неуказанной границы. Author/reviews/editor завершились без proposals/changes.
  H8retained успех не обобщился; новой приёмки нет.
- Фактический пробел: key-blind `practical_option_predicates` доказывает один
  compatible case, но не представляет альтернативный совместимый случай с другим
  результатом. Старый `practical_review` уже содержит UNIQUE/DEPENDS/AMBIGUOUS/
  UNKNOWN + typed counterexample и tested whole-bank режим v16. Это найденный
  механизм, не новый лозунг «проверь внимательнее» и не обещание стабильности.
- RESTORE в существующей одной question-review роли: старый whole-bank standalone
  contract/reader/interpretation, с реально видимым quiz title, скрытыми ключами,
  объяснениями, body и author refs. Вопрос о требуемой процедуре проверяется по
  всем source-permitted cases, совместимым с указанными фактами. Generic/may
  вопрос сохраняет existential semantics; не требовать универсальности от него.
  Никаких regex для слов «рядом», названий городов или кассовых операций.
- KEEP prose/explanation/editor, scoped merge/UNVERIFIED retention/current source/
  approved reasons/custody. Пять ролей, без шестого критика и каскада повторов.
  СтарыйV2 и его jobs сохраняют прежнее поведение; новый путь получает отдельную
  V3policy/group identity. До native: exact saved negative и explicit-scope
  positive, generic broad/narrow cash controls; сравнить обнаружение и отсутствие
  ложных претензий. Сначала zero-inference producer/owned/cold replay proof.
- Custody-уточнение до реализации: старый v16 echo содержит только source fingerprint
  и IDs вопросов; сырой ответ с теми жеIDs и другой формулировкой сам по себе не
  отличим. Thin wire envelope добавляет **только bank_fingerprint** и собственное
  имя схемы; semantic поля/старый strict compiler не меняются. До компиляции
  сверяется текущая visible-bank projection, envelope снимается и вызывается
  прежний v16 interpreter. Request-hash journal остаётся обязательным. Это не
  новая semantic эвристика; stale-bank negative обязателен до платного вызова.
- Состояние: локальный монитор batch остановлен до cashPOST; уже запущенный
  PDF bba11768 продолжает worker, GET-only observer26571, без повторной генерации
  и изменения failed standards. После общего провала не отправлять третий курс
  на том же заведомо недостаточном reader. Это гипотеза переноса до saved proof.

### CHG-L93B — 11.11: контрпример к положительному покрытию уроком, ПРЕДЛОЖЕНО

- Сверка CHG-H06/H07/L92B/C, ENG-041/052/058 и actual native92 PDF prose reply:
  summary сгруппировал3.11–3.12, назвал только сообщение о конфликте и объявил
  раздел объяснённым. Он НЕ давал отдельного вывода «устранение = предотвращение»;
  почему пропущена самостоятельная обязанность внутри модели, UNKNOWN.
- H4 полный worksheet уже перечислял обязанности, но ошибочно засчитал reporting
  как обе и сломал shape; H5 один source→prose контроль находил старый пропуск,
  но свежий92его не находит. Поэтому не возвращать worksheet/cascade и не
  повторять общий guide. Старый compact review хранит INCOMPLETE/CONTRADICTED/
  SUPPORTED, literal evidence; membership/evidence само по себе не entailment.
- Ограниченная гипотеза В ТОЙ ЖЕ prose-review роли и существующей схеме:
  для материальной положительной coverage claims искать конкретный случай,
  когда сотрудник выполнил всё написанное в курсе, но отдельная исходная
  обязанность/условие остались неисполненными; также проверять, допускает ли
  курс действие, запрещённое источником. Два направления смыслового сравнения,
  а не требование дословных слов. Источник и весь текущий текст доступны;
  тесты/ключи не передаются. Finding содержит sourcequote/currentlessonquote/
  конкретный контрпример в basis, адресную correction; model claim UNVERIFIED.
- До переноса в runtime: candidate role сохраняется отдельно с hash, negative
  полный fresh92 PDF и positive принятый H5 PDF без target hints. Один вызов на
  контроль, без нового author/editor. Проверить также эквивалентные формулировки
  и известные ложные coverage-претензии. Если не подтвердится — сохранить FAIL,
  не называть новой гарантией и не повторять model на той же неизменной задаче.
- Никакой regex для конкретного глагола/финансового документа, нового большого
  перечня требований, шестой роли или deterministic semantic validator. СтарыйV2
  immutable; активировать только отдельныйV3 после saved negative/positive proof.

### CHG-L93C — 11.11: исходный блок → связный урок и вопросы, ПРЕДЛОЖЕННЫЙ КОНТРОЛЬ

- После замечания владельца: задача вопроса к ясному блоку не требует повторного
  разбора всего документа. Actual simple author получает весь source и свободно
  строит уроки, затем независимый global review реконструирует их рамки. Это
  не тождественно генерации по уже выделенным смысловым блокам.
- Сверка CHG-H01/H03/L91/L92A/B: прежний model-authored outline уже терял
  условия; производная карта не становится нормативным источником. Поэтому
  в первом контроле выделить **точные оригинальные source IDs/диапазоны и
  родительский контекст**, без пересказа/новой нормы. Original/approval не менять;
  subset отмечен как model view с full document revision/hash, не новая
  фиктивно согласованная редакция. Нужные отсылки остаются зависимостями.
- Один ясный блок standards26 → один связный урок/3–4вопроса в одном author
  запросе. Source scope передаётся вместе с блоком и сохраняется в видимом
  названии теста; условие отдельного вопроса остаётся в его формулировке.
  Не строить обзор всех воображаемых случаев других разделов. Проверка:
  source fidelity, понятность, один лучший подтверждённый целиком ответ,
  достаточный видимый контекст, ошибочное действие/ключ; не искать дефект
  через придуманное компанией полномочие или буквальную синонимию.
- Это проверка учебного комплекта на выделенном блоке, не готовая автоматическая
  классификация любого документа и не три полных DEV курса. До runtime выбрать
  корректный existing source-unit/dependency путь по доказательству; старые
  paths/5role experiments и неудачи сохранить. Не объявлять новую формулировку
  исправлением без model output и независимой проверки.
- L93B negative не обнаружил preventive duty и вместо этого предложил schedule/
  acknowledgement additions; hypothesis FAIL, positive пока NOT_RUN после
  отрицательного результата. Не переносить этот role candidate в worker.
- Реализация прототипа: `simple_source_unit.py` выбирает только owned literal
  IDs, сохраняет full source fingerprint и approval, явно разделяет primary/
  supporting. Schema повторно использует `_course_format`, без нового смыслового
  валидатора. Unscoped reference context нельзя молча отбросить. 14focused tests
  PASS, включая actual ManagedLuna.prepare/shipped producer с synthetic key без
  сети. Это контрактная проверка, не доказательство качества вопросов.
- Unit01/02 не дошли до модели из-за provider GET timeout; unit03 остановлен до
  модели из-за ошибочного вызова helper в root harness. Все0calls сохранены
  отдельно, не считаются итерациями генерации. Unit04 собран новым frozen
  harness; exact реальный request/producer проверен локально **до** чтения
  credential. Область блока вручную выбрана в эксперименте; автоматическое
  выделение всего документа ещё не проверено.
- Результат C на13:18UTC: unit04 author34.0s12549in1680out дал4корректных
  вопроса, но оставил практическую отсылку без раскрытия. Unit05 ordinary editor
  без списка ошибок сам добавил необходимые действия/условия;40.406s14054in1986out.
  После полного independent чтения selected source/урока/4cards — LOCAL_UNIT_PASS.
  Итого2fresh calls26603input3666output/74.406s модельного времени. Все4keys и
  IDs сохранены; реальный diff в actual-course-comparison.json, поле changes=[]
  в prototype harness — placeholder, не production edit receipt. За metadata
  фиктивную неизменность не выдавать. Денежный managed расход/provider build UNKNOWN.
- Важно для оценки: аудитор сначала распространил I-category signature branch
  на все II-category передачи, но после сверки специального условия «при наличии
  сомнений» отозвал это как недоказанный существенный пропуск. Первая оценка и
  withdrawal сохранены. Дополнительного modelcall по недоказанному finding нет.
  Не переносить максимум предположений по отсылке как универсальные обязанности.
- H9/document-run-inventory-local93-after-unit05.json добавляет10control records/
  6fresh calls166425input21606output, включая неудачный prose control; unit01–03
  имеют0modelcalls и не маскируются как генерации. У unit05 итог в связанном
  independent-review.md; immutable inventory хранит ссылку SEE_INDEPENDENT_QA.
  Это дополнение к18recoveredruns/50stages, не восстановление всех прежних недель.
- Root повторно проверил30focused tests PASS1.52s. Новый source-unit path пока
  не выбран штатным worker: автоматическое разбиение/сборка и3полных DEVкурса
  остаются отдельными gates; production90 не менялся. Текущий вывод относится
  к пригодности простого source-unit author→editor подхода на одном ясном блоке.

### CHG-L93D — 11.11: автоматический source-unit author→editor, ПРЕДЛОЖЕНО до изменений

| Run intent | Input | Actual model target / reasoning | Operation and current result |
|---|---|---|---|
| source-unit93-plan-d | standards26 approved working source;packet9e09475c…;13nonblank blocks |gpt-6-luna/HIGH|1automatic-plan call planned; exact fixture+real prepare+producer preflight PASS; no old course/defect hints; H10/local-plan/d|
| source-unit93-plan-c | approved PDF instruction;packet1db4da1f…;229nonblank blocks |gpt-6-luna/HIGH|1automatic-plan call planned; same assembled preflight PASS; H10/local-plan/c|
| source-unit93-plan-b | approved cash instruction;packetef7a5425…;91nonblank blocks/10originalimages |gpt-6-luna/HIGH|1automatic-plan call planned; same assembled preflight PASS; H10/local-plan/b|
| source-unit93-plan-r1-d | same standards revision, full literal source +owned structural labels |gpt-6-luna/HIGH|1revised automatic-plan call planned; source_structure and unambiguous reference task, no old course/defect hints; H10/local-plan-r1/d|
| source-unit93-plan-r1-c | same approved PDF, source_structure |gpt-6-luna/HIGH|1revised automatic-plan call planned; H10/local-plan-r1/c|
| source-unit93-plan-r1-b | same approved cash instruction/images, source_structure |gpt-6-luna/HIGH|1automatic-plan call planned; first cash plan was NOT_RUN; H10/local-plan-r1/b|
| source-unit93-plan-r2-c | same approved PDF; literal source structure, compact required assignment vector |gpt-6-luna/HIGH|1plan call planned only after1000-block producer+prepare and current assembled3-stage tests; H10/local-plan-r2/c|
| source-unit93-plan-r2-b | same approved cash source/images; same compact assignment vector |gpt-6-luna/HIGH|1plan call planned; no earlier cash planning inference; H10/local-plan-r2/b|
| source-unit93-retained-plan-r3-c | exact complete saved R2PDF request/response unchanged |gpt-6-luna/HIGH prior result;0fresh calls|offline consumer normalization/revalidation; original failure/usage retained; H10/retained-plan-r3/c|
| source-unit93-plan-r3-b | same approved cash source/images, compact vector and benign-support normalization |gpt-6-luna/HIGH|1plan planned; R2b not called because consumer normalization changed; H10/local-plan-r3/b|

H10=.release-evidence/source-unit-engine93-20261111. LOCAL snapshot hashes bind
planner/unit/orchestrator/response registry to exact each preflight request.
Source revision/approval unchanged; no native jobs or business writes in controls.

- First source-only plans: standards1call14611in792out18.047s/6units; PDF1call
  32019in1861out/19units. Standards II unit omitted I-category procedure support
  while keeping only table heading. This is a real dependency-selection miss,
  not ambiguity in the original. Cash first-plan intent NOT_RUN after shared
  flaw,0calls. No author/full course wasted on this plan.
- Before revised planner edit: existing instruction requested only "confirmed"
  cross-reference dependencies, so clear textual references lacked an explicit
  task. Restore general unambiguous textual references and structural literal
  labels/table context; selected support must include target procedure/conditions,
  not just heading. Prefer meaningful original section boundaries; combine short
  related sections into one practical3–4question lesson, without arbitrary count
  or size cap. This is planner task correction, not a case-specific validator or
  new model stage. Preserve original failed plans and compare revised snapshot.
- Follow-up before next code change: revisedPDF plan contained23units and omitted
  only legal-basis SRC4 from primary/non-teaching accounting; known complete
  response saved,47379input2610output, not an unknown network outcome. Source
  content is clear; do not treat bookkeeping omission as semantic ambiguity.
  Revised standards5units includes actual I-procedure dependency,15630in950out.
- Integration decision BEFORE replacement: per-unit2N role loop is technically
  proven but can multiply protocol/context overhead on long documents. Replace
  unreleasedV3 loop with1plan→1batch author→1batch ordinary editor. Each lesson
  remains bound to its explicit literal primary/support selection; union source
  sent once, no rewritten normative outline. Preserve source-unit dependency/
  custody/provenance, editorial ambiguity retention, media/IDs, actual changes,
  owned stage_once/cold replay. Do not invoke old3critics or regenerate good units
  on retry. Prior per-unit prototype/tests retained as historical evidence, not
  claimed current dispatch.
- Planner producer contract will require a keyed assignment for EVERY source ID,
  instead of asking the model to remember every ID in free arrays. Canonical
  units/primary/support/non-teaching interface unchanged. This is closed JSON
  inventory custody, not a code-based semantic judge. Missing instructional
  meaning remains model/editor/independent QA responsibility. New full assembled
  seam test must pass for batched3-stage path before inference/DEV.
- Required per-source object schema was rejected locally by the unchanged512-node
  producer guard at1000blocks. No model call. Compact fixed-length source-order
  assignment vector passes real producer+prepare1000-block synthetic test; every
  position has exact input identity/index, non-teaching reason explicit. Guard
  untouched, no arbitrary source size cap or domain semantic regex. Canonical
  plan interface unchanged. All intermediate formats are unreleased snapshots.
- R2PDF known complete response:46615input2802output,229/229 assignments,
  20units, no foreign/unknown/primaryless units. It was rejected solely because
  supporting_refs repeated each unit's own primary refs. This redundancy changes
  no source or teaching assignment; do NOT spend another model call fixing it.
  Before correction: accept owned redundant support in wire, deterministically
  deduplicate/remove primary refs from support on decode (primary dominates),
  preserve exact raw/hash, retain strict canonical selection. No semantic claim
  relaxed, no foreign refs/primary coverage omitted. Offline re-evaluate the
  exact saved R2response through corrected consumer, not a new generation.
- Independent integration review also separated input selection from used-source
  provenance: candidate persists editor-proposed lesson_sources after checking
  each against that lesson's own selected primary/support; broader selection
  stays diagnostic scope. Model provenance is still unverified meaning, not
  automatic evidence of semantic completeness. No source/model regeneration.

- Owner explicitly requests automatic meaningful units/dependencies, lesson+cards,
  ordinary editorial correction,3fullDEV thenproduction. Prior CHG-H01/H03/L92A/B/
  L93A/B/C checked: lossy outline must not replace literal source; failed global
  prose hypothesis/worksheet/cascaded critics are not restored. Accepted C unit
  author→editor is the behavioral reference, not proof of automatic planning.
- Keep: current approved working source and decision custody, immutable source IDs,
  PracticalModelView, existing practical course schema, media markers, native
  stage_once owned journal/pending recovery, tenant guards, normal persistence/
  human approval/publication. OldV1/V2 jobs keep their frozen paths.
- Replace for newV3 jobs only: full-document author+3critics+scoped final editor
  with1source-unit plan selecting literal primary/supporting IDs; author then
  ordinary editor per unit; deterministic assembly with unique lesson/question
  IDs and actual change/provenance records. Plan wording is navigation only,
  never a rewritten normative source. All nonempty source blocks accounted as
  primary or explicitly reasoned non-teaching context; reusable support may recur.
- Parent headings/table headers/confirmed cross-reference targets stay literal
  dependencies; no hidden unsupported expansion. Course-level prior good content
  is not reauthored on resume; completed exact stages cold-replay without new
  inference. New policy/group/format requires full assembled native-transport
  zero-inference coverage before any model/API run.
- Ownership: bounded writer owns simple_source_unit_plan.py and its tests only;
  root owns source_unit extensions, orchestration, routing/response registry,
  transport seams, diagnostics/docs/release. Independent reviewer owns read-only
  source/dependency/semantic assessment. Production and client courses unchanged
  until exact DEV semantic/technical acceptance. Runtime tunables use existing
  runtime_settings mechanism; no new paid capacity/provider/billing settings.
- Saved proof: standards missing-location, PDF preventive-duty omission, cash
  obsolete history/example-duty/broad-option cases; unit04/05 exact accepted
  learning unit. New3fullcourses only after local assembled-path and saved source
  plan/unit results. Register every document/model/version run before inference.

### CHG-L93E — 11.11: план навигации не становится запретом чтения исходника, ПРЕДЛОЖЕНО

| Run intent | Source/model | Planned check |
|---|---|---|
| source-unit93-course-b | approved cash packetef7a5425… +retained automatic10-unit plan fromR3;gpt-6-luna/HIGH |2fresh calls author+ordinary editor, no old course or known-error hints; full literal source once, proposed map revisable; H10/local-course/b. Real producer/prepare+whole-controller synthetic preflight PASS before credential. First plan supplied from saved model result, NOT native checkpoint/cache proof.|

- Review found cash client-RKO unit lacks the common RKO paragraph in proposed
  support; mixed source block also contains client-PKO image and RKO material.
  All literal source is owned/present, but hard per-unit ref allowance prevents
  author/editor using a legitimate common rule from another proposed unit.
  This is the same conceptual error as treating a derived plan as normative truth.
- Keep automatic literal topic plan as guidance, source inventory and primary
  topic identity. Send complete approved literal source ONCE per batch. Permit
  author/editor to add needed owned supporting context, using full current source
  and actual proposed lesson_sources; do not constrain semantic references to
  imperfect model-proposed support edges. Foreign tenant/document/revision refs
  remain rejected. Question correctness/primary-topic faithfulness stay model and
  independent QA tasks, not inferred from a reference subset.
- Ordinary whole-course editor may relocate an original illustration to its
  correct lesson. Keep source-owned image addresses and course-wide preservation;
  per-lesson image-lock would block repair of a mixed-boundary association.
  Preserve lesson/question identities and actual change/provenance receipts.
- Before new DEV runs: real assembled3-stage regression for common rule reused
  across units, foreign-source negative and legitimate image relocation versus
  image drop/invention. Then one local cash batch author→editor using the same
  automatic plan, without known-error hints; inspect all content/images against
  source. No new planner critic, financial regex or repeated full planning call.
- Final media boundary preserves authored asset identities at least once across
  the course, validates destinations against current owned source, and permits
  relocation/caption correction/consolidation of duplicate copies. It does not
  assert image completeness or correct placement; independent course QA does.
  Current actual3-stage synthetic seam13PASS includes shared common-rule source,
  editor-proposed provenance, media relocation/drop/foreign and cold recovery.

### CHG-L93F — 11.11: не приравнивать число тем плана к полноте курса, ПРЕДЛОЖЕНО

| Run intent | Input/model | Planned check |
|---|---|---|
| source-unit93-retained-course-b | same approved cash packet, retained automatic plan +exact complete author response SHA-bound; gpt-6-luna/HIGH |1fresh ordinary editor call,0author regeneration; no known-error hints; H10/retained-course02/b. Exact real-source6L draft→editor producer/prepare preflight PASS without credentials/network. Original rejected author retained; reuse is NOT exact-request cache/native replay.|

- First cash author completed one known response30896input4585output with6lessons/
  18questions/9asset markers. The navigation plan proposed10units; consumer
  rejected solely because lesson inventory differed. This does not demonstrate
  missing teaching content. Do not regenerate the source/course to satisfy an
  unverified outline count. Retain raw, usage and original failure.
- Correct unreleased path: plan is proposed meaningful topic organization; author
  may combine related topics into coherent lessons, preserving source meaning.
  Editor compares complete approved source with actual draft, can add missing
  lessons/questions while retaining existing identities and good content.
  No automatic claim of coverage from lesson count or source-ref presence.
  Keep3–4questions per actual lesson, source/tenant/revision ownership, valid
  shape, actual provenance, original assets and owned recovery. Human approval
  remains separate. This removes a false semantic gate, not integrity checks.
- Evaluate the exact retained6-lesson draft, then send only the ordinary editor
  role the full source/current draft/proposed topic map without defect hints.
  One new editor call, no author regeneration or invented source correction.
  Independent full-course/image QA determines real omissions and usability.

### CHG-L93G — 11.11: источник раньше проверяемого курса, ПРОВЕРЯЕМАЯ ГИПОТЕЗА

| Run intent | Input/model | Planned check |
|---|---|---|
| source-unit93-source-first-editor-b | same approved source +same exact6L18Q author, proposed map;gpt-6-luna/HIGH |1ordinary editor call with source before candidate;0author regeneration/known-error hints; H10/retained-course03/b; exact producer/prepare on retained draft before credentials|

- Ordinary editor on retained6L18Q draft returned10L30Q, restored online-cash/
  outage/error operations and all10unique assets,37469input7978output/1freshcall.
  Independent QA still found example-derived accountant action and an unrelated
  duplicate cash-book image in outage lesson. Both outputs retained NO_GO.
- Code observation: sort_keys=True serializes current_learning_units before
  source_blocks; previous prose roles similarly put lessons before source.
  This is confirmed request order, NOT proven cause of semantic anchoring.
- Before change: serialize literal source first, then current approved context/
  proposed topic map, actual draft last. Ask the same ordinary editorial role
  to read source before candidate. No new critic, domain rule, field validator
  or additional runtime stage. Source/approval/reasoning unchanged.
- Controlled retained-source test: exact original6L18Q author and same full
  approved source, source-first editor without issue hints. One new editor call,
  not another author or course regeneration. Compare independently with prior
  editor output; do not call one pass proof of reliable detection. Only fresh
  full DEV courses can establish candidate acceptance.

### CHG-L93H — 11.11: отдельное редакторское чтение сохранённого результата, ПРЕДЛОЖЕННЫЙ ЭКСПЕРИМЕНТ

- Source-first G returned10L30Q37476in7895out146.547s; duplicate image fixed,
  accountant example-derived action remains and one listed-set answer omits
  seller name. Independent full review NO_GO; source-first order is useful input
  discipline, not proven semantic fix. Do not repeat same rewrite unchanged.
- Recheck priorH5/H6/L92/L93B: broad prose-only reviews and generic guides failed;
  they are not restored. Test existing typed editorial_review contract as ONE
  read-only independent QA role on the complete final course, including keys,
  explanations and image references, source before candidate, no issue hints.
  Unlike full reauthoring, its only output is concrete supported findings and
  addressable corrections. No new semantic validator or operative regex.
- One saved-current-cash control first. If it does not find the real defects,
  stop this role hypothesis; no unchanged retry and no integration/claim. If it
  works, feed its own findings to the existing ordinary editor, then independent
  content QA. Any runtime extra stage requires separate pre-entry/owned tests.
- Separate static diagnosis: native ApprovedEditorialDocument retains validated
  preparation (typed blocks/assets); simple projection drops origin types, while
  literal text still labels example/OCR/non-normative description. Local fixture
  omits full preparation, so cannot prove native metadata parity. This is a real
  projection gap, not proof of the model's internal error cause; kind=form alone
  is not an authority classification. H10/visual-source-provenance-review.md.

| Run intent | Input/model | Planned check |
|---|---|---|
| source-unit93-blind-editorial-qa-b | approved cash source +complete source-first10L30Q final, no supplied issue list;gpt-6-luna/HIGH |1read-only QA call via existing editorial_review schema; no author/editor regeneration; H10/blind-editorial-qa/b; no new runtime role until saved proof|

### CHG-L93I — 11.11: типизированное происхождение текста иллюстраций, ПРЕДЛОЖЕНО

| Run intent | Input/model | Planned check |
|---|---|---|
| source-unit93-origin-editor-b | same approved cash source +same6L18Q author; exact native immutable preparation restored from restricted readonly DEV, manifest0a1b5b3f…;gpt-6-luna/HIGH |1ordinary editor call, source-first typed origin, no issue-instance hints; no author regeneration/new critic; H10/retained-course04/b; producer/prepare beforecredentials|

- H blind read-only QA returned0findings despite independently demonstrated
  accountant action/incomplete key,43968input1459output/1call. Hypothesis FAIL;
  do not integrate that role or repeat same unchanged call. No new critic stage.
- Static confirmed gap: native resolve_pins/DirectSourceDocument retains validated
  ApprovedEditorialDocument.preparation with typed blocks/asset kind/OCR/description.
  The simple projection reparses working_text and discards those types. Non-scan
  OCR/description is appended to an existing source block. Literal example labels
  remain visible, so cause inside model is UNKNOWN; no claim OCR was absent.
- Before change: reuse authoritative validate_binding/PreparedSource.selected
  and approved raw→working spans to project literal model-view segments with
  origin document body / visual OCR / visual description / scanned-page text.
  Concatenation must equal current owned block exactly; no source rewrite or
  invented normative classification. Kind=form/screen is provenance, not a rule.
  Preserve original asset identities; exclude storage_key/provider secrets.
- NewV3 only: planner/author/editor receive typed source-origin segments, old
  jobs retain old byte requests. No source omission or per-case financial regex.
  Ambiguous mapping stays unclassified with a diagnostic, not falsely labelled;
  invalid/stale preparation binding fails custody as before. No extra model role.
- Local fixture currently reconstructs preparation=None, unlike native. First
  read immutable approved preparation from canonical SupabaseDEV under restricted
  lms_app READ_ONLY/tenant scope and validate exact cached revision/text binding.
  Then test real-source parity and retained-draft editor with typed context once,
  without manual source/course edits or known issue hints. No3freshfullcourses
  while these saved defects are unresolved; DEV rollout and production remain open.
- Readback narrowed to cash after bulk metadata exceeded the unchanged64KiB
  diagnostic-output limit (plain and compressed3source bulk); no model calls or
  business writes. One cash-only compressed READ_ONLY lms_app query succeeded,
  approval97abc070…/working3c73b32e…/manifest0a1b5b3f…; validate_binding matches
  exact original source,5selected parts,129prepared blocks,10assets. Private
  manifest stored locally, storage keys never projected/printed. Receipt
  approved-preparation-receipt-cash.json. No source or approval was changed.
- Pure native/local parity PASS: sourcepacketef7a5425… unchanged; every segment
  reconstructs exact working source.11275document-body chars,13247visualOCR,
  4970visual-description,1556unclassified (including whitespace/edited ranges);
  all10assets mapped. Types are provenance only, not normative judgments.
- Actual3-stage synthetic segment integration/legacyV1/V2 payload checks42PASS,
  baseline1004/2174PASS. No more source-model calls on rejected H reviewer role.
- Re-adjudication: source-first L7Q3 material wrong-key claim WITHDRAWN; stem
  does not demand exhaustive list and all keyed details are source-supported.
  Adding seller name/quantity is advisory precision. Separate unsupported
  accountant action still blocks local semantic GO. No call spent on withdrawn
  question finding. Preserve first independent assessment and withdrawal.

### Результаты L92C–F на 11.11, перед DEV

- C: H5PDF независимый review нашёл пропуск prevention, editor исправил;3fresh
  134323input/13543output,8L24Q, independent LOCALGO. Scoped merge отклонил
  незапрошенное изменение другого вопроса. H7cash suppliedQA→editor1fresh
  38616/7435 independent LOCALGO8L28Q/10media; самостоятельное обнаружение не
  подтверждено. H5cash3fresh110718/11745 и H5standards3fresh58107/7614 FAIL.
- D: H6 guide2fresh78646/10379+exactcachedcard failed; guide удалён. Не повторять
  общую формулировку как будто она была удачной защитой. Отрицательный контроль
  и точные прежние исходники сохранены.
- E: actual RED утечки key/explanation воспроизведён до изменения. H8standards
  3fresh68530/11184+exactcachedprose18538/1841; editor изменил толькоl3q2stem,
  independent полный4L15Q review LOCALGO. **Обнаружил explanation-review**, blind
  solver сам недостаток location НЕ нашёл. Нельзя причинно приписывать весь
  результат key-blind свойству или считать одну удачу стабильностью модели.
- F: quiet-review/UNDECIDABLE actual five-owned/cold replay RED1FAIL1PASS→GREEN,
  затем72focusedPASS3.00s и baseline1004/2174PASS. Stale/foreignsource/draft/target/
  refs и изменённый editor вопрос проверены. Независимый source-review принял
  consumer; его первое замечание о guideD отозвано после сверки отрицательного H6.
- Полная текущая suite7977PASS/1skip/7warnings91.74s. Все calls — Luna6/HIGH,
  local component через существующий managedDEVconnector; businesswrites0,
  managed monetary UNKNOWN. Старые cached usage не считается новым расходом.
  Точные requests/rawresponses/custody/source snapshots в H5–H8, перечисленных
  в `2026-11-11-engine-restoration.md`. Новые nativeDEV92/DeepSeek/prod ещё не
  пройдены. Не применять прежний semanticGO к новому dispatcher.

Ниже добавляется воспроизводимая выборка всех локально достижимых commits,
менявших `apps/api/app/modules/ai`, `source_editorial_review`, `documents`,
связанные model transport/checkpoints/Celery, V3 tests, engine plans/contracts.
Дата и subject скопированы из Git; это **инвентаризация**, а не выдуманная
ретроспективная приёмка каждого изменения. Одна запись соответствует одному
commit; составной commit может содержать несколько исправлений. Для недоступных
старых доказательств тесты, расход и runtime-результат остаются НЕИЗВЕСТНО.
Commits других ветвей включены и помечены отдельно, а не объявлены потерянными.

<!-- ENGINE_HISTORY_GENERATED_START -->
Выборка: **557 commits**, 2026-06-21–2026-11-11; HEAD `b71b89f6f46bf14eb1d251ff09329f388a81eba4`. Источник — только доступные локальные refs, без fetch/сетевых запросов.

`BASE90` — предок принятой исходной ревизии90; `DEV91_SOURCE` — предок b71, не предок90; `OTHER_REF` — доступен через другие refs, не предок текущего HEAD. **Ни один из этих признаков не означает, что конкретный алгоритм вызывается сейчас.**

Для каждой строки тесты/токены/самостоятельная смысловая приёмка: **НЕ ВОССТАНОВЛЕНЫ**; детальные известные результаты — в записях CHG-H/L и связанных журналах. Полные scoped file lists сохранены в локальном receipt `git-inventory.json`. Выборка расширена на model transport, checkpoints/Celery, V3 tests, планы и contracts; полный список pathspecs находится в этом receipt.

### Git 2026-11

| ID / дата | Изменение | Состояние исходников | Основные файлы |
|---|---|---|---|
| <a id="chg-b71b89f6f46b"></a>[CHG-b71b89f6f46b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b71b89f6f46bf14eb1d251ff09329f388a81eba4)<br>2026-11-11T13:34:24+05:00 | fix(ai): register simple editor stages in owned transport and critical journey | DEV91_SOURCE | `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; `apps/api/tests/unit/test_v3_simple_owned_transport.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-fb0fecae16ec"></a>[CHG-fb0fecae16ec](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/fb0fecae16eca99272de10704958caa7211a1611)<br>2026-11-11T12:44:01+05:00 | feat(ai): generate directly from approved source with one curriculum review | DEV91_SOURCE | `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/practical_author_transport.py`; ещё 13 |
| <a id="chg-16504ca00e91"></a>[CHG-16504ca00e91](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/16504ca00e91d681cb4ea66711f500b2600b0118)<br>2026-11-11T06:58:09+05:00 | fix(ai): persist JSON custody and recover owned author finalization (0.11.90) | BASE90 | `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; `apps/api/app/modules/ai/v3/practical_author_transport.py`; ещё 3 |
| <a id="chg-a23b4f30c538"></a>[CHG-a23b4f30c538](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a23b4f30c5384b0b714b21a4b1f7bea28b62960f)<br>2026-11-10T21:34:12+05:00 | fix(ai): preserve author custody and apply retained editorial observations | BASE90 | `apps/api/app/modules/ai/credential_content_guard.py`; `apps/api/app/modules/ai/direct_luna_responses_client.py`; `apps/api/app/modules/ai/llm_client.py`; ещё 19 |
| <a id="chg-de6234d05d40"></a>[CHG-de6234d05d40](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/de6234d05d4093b7b127b9d6d5f882eadc1ae895)<br>2026-11-10T16:53:20+05:00 | fix(ai): canonicalize source-editor labels without changing source | BASE90 | `apps/api/app/modules/ai/source_editorial_model.py`; `apps/api/app/modules/source_editorial_review/analysis.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-c71bd492ebdf"></a>[CHG-c71bd492ebdf](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c71bd492ebdf08573dd4e4cad824bdf590a08d87)<br>2026-11-10T15:43:42+05:00 | fix(web): recover expired author reads without replacing sessions | BASE90 | `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-ec2922c0b0c3"></a>[CHG-ec2922c0b0c3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ec2922c0b0c3cb84b74cbcaef1be92aec0ae1d82)<br>2026-11-10T12:23:13+05:00 | docs(release): finalize 0.11.84 acceptance and rollback evidence | BASE90 | `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-e9f47df36f7c"></a>[CHG-e9f47df36f7c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e9f47df36f7cdee3d622be55c3da76e9259f2149)<br>2026-11-10T11:14:20+05:00 | fix(web): remove legacy methodologist menu and preserve contextual tools | BASE90 | `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-4a3ec6065edc"></a>[CHG-4a3ec6065edc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4a3ec6065edc7b24f27dde0ac9f09b3e46ded80d)<br>2026-11-10T04:15:40+05:00 | feat(ai): add source-bound focused editorial cycle | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; ещё 32 |
| <a id="chg-cbb294d8eda5"></a>[CHG-cbb294d8eda5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cbb294d8eda502aff22f7de2c42f8aebecf1dae3)<br>2026-11-09T14:44:06+05:00 | fix(ai): retain verified fidelity from approved native sources | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-d58b904066bf"></a>[CHG-d58b904066bf](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d58b904066bf6ef908ec9c1df109160df3a58d49)<br>2026-11-09T14:04:10+05:00 | fix(ai): author from literal source with coherent current editorial review | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/practical_autonomous_editorial_cycle.py`; `apps/api/app/modules/ai/v3/practical_coherent_editorial_cycle.py`; ещё 14 |
| <a id="chg-947afed985d6"></a>[CHG-947afed985d6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/947afed985d6ba844c90c12e144b34da84dc6539)<br>2026-11-09T11:57:53+05:00 | fix(ai): reconcile current findings and preserve reviewed assessment saves | BASE90 | `apps/api/app/modules/ai/assessment_schema.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/final_save_readback.py`; ещё 10 |
| <a id="chg-7bc6f1294b49"></a>[CHG-7bc6f1294b49](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7bc6f1294b49fd19cb6d19b3d0e0994e860b0f4b)<br>2026-11-09T09:38:35+05:00 | fix(ai): complete missing model decisions and recover owned joint replies | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/v3/pending_stage_transactions.py`; ещё 9 |
| <a id="chg-df91ad9eb966"></a>[CHG-df91ad9eb966](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/df91ad9eb96663ae6cd86a21e74850a91db3e749)<br>2026-11-09T07:59:53+05:00 | fix(ai): preserve operative lists and adjudicate exact current lesson text | BASE90 | `apps/api/app/modules/ai/v3/practical_compact_editorial_cycle.py`; `apps/api/app/modules/ai/v3/practical_source_semantic_cycle.py`; `apps/api/tests/unit/test_v3_joint_editorial_cycle.py`; ещё 4 |
| <a id="chg-c4604a379442"></a>[CHG-c4604a379442](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c4604a379442cb79ccb11dd489325b1126501adf)<br>2026-11-09T05:49:01+05:00 | fix(ai): preserve source scope through model review and addressed repair | BASE90 | `apps/api/app/modules/ai/v3/practical_autonomous_editorial_cycle.py`; `apps/api/app/modules/ai/v3/practical_compact_editorial_cycle.py`; `apps/api/app/modules/ai/v3/practical_source_comparisons.py`; ещё 5 |
| <a id="chg-d9fc0c57c6fc"></a>[CHG-d9fc0c57c6fc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d9fc0c57c6fc5d63acabf5562b44fa29230acfe9)<br>2026-11-09T04:33:54+05:00 | fix(ai): bind addressed proof repair to current owned evidence | BASE90 | `apps/api/app/modules/ai/v3/practical_compact_editorial_cycle.py`; `apps/api/app/modules/ai/v3/practical_editorial_proof_correction.py`; `apps/api/app/modules/ai/v3/practical_editorial_verification.py`; ещё 2 |
| <a id="chg-7b17e42d138e"></a>[CHG-7b17e42d138e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7b17e42d138e180e80ccb4e873ffe372f1402d1f)<br>2026-11-09T04:15:16+05:00 | fix(ai): use coherent whole-course review and shared current target evidence | BASE90 | `apps/api/app/modules/ai/v3/practical_autonomous_editorial_cycle.py`; `apps/api/app/modules/ai/v3/practical_compact_editorial_cycle.py`; `apps/api/tests/unit/test_v3_joint_autonomous_cycle.py`; ещё 3 |
| <a id="chg-27391ca97848"></a>[CHG-27391ca97848](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/27391ca97848feae4822acbf9996e0651ddf46a9)<br>2026-11-09T03:25:32+05:00 | fix(ai): consolidate source and course observations before model repair | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; ещё 18 |
| <a id="chg-1506f36895e8"></a>[CHG-1506f36895e8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1506f36895e849e548828cc5592427b114c78afa)<br>2026-11-09T02:31:15+05:00 | fix(ai): preserve proof decisions and deduplicate source questions | BASE90 | `apps/api/app/modules/ai/v3/practical_autonomous_editorial_cycle.py`; `apps/api/app/modules/ai/v3/practical_compact_editorial_cycle.py`; `apps/api/app/modules/ai/v3/practical_editorial_proof_correction.py`; ещё 3 |
| <a id="chg-d28d3cc43a12"></a>[CHG-d28d3cc43a12](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d28d3cc43a1228768408b57915ba70032eff632e)<br>2026-11-09T01:58:36+05:00 | fix(ai): verify and repair current course through autonomous editorial review | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; ещё 49 |
| <a id="chg-e6b8f5f81fab"></a>[CHG-e6b8f5f81fab](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e6b8f5f81fab5609a0efb2313ed229a4f84557c9)<br>2026-11-08T12:30:44+05:00 | docs: record full production acceptance of both original documents | BASE90 | `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-466e0f902b70"></a>[CHG-466e0f902b70](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/466e0f902b70283cd3d3375cf216163e8d2b2ea5)<br>2026-11-08T10:49:38+05:00 | fix(source-review): honor audited response budget | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-7797ae7dfe9d"></a>[CHG-7797ae7dfe9d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7797ae7dfe9d3c708d3db59c8261fa4a0a203970)<br>2026-11-07T15:56:26+05:00 | docs: close source preparation 0.11.82 acceptance | BASE90 | `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-ae11c4d3a962"></a>[CHG-ae11c4d3a962](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ae11c4d3a962e35405580d801a01e1e74773a283)<br>2026-11-07T14:20:05+05:00 | fix(ai): match retained replay to practical worker stage identity | BASE90 | `apps/api/app/modules/ai/v3/pending_stage_transactions.py`; `apps/api/app/modules/ai/v3/retained_author_replay.py`; `apps/api/tests/unit/test_v3_practical_author_retained_wrapper.py`; ещё 1 |
| <a id="chg-87c423e811cc"></a>[CHG-87c423e811cc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/87c423e811ccb7f21a14da5ecfbb5c1ae6eef54b)<br>2026-11-07T13:52:17+05:00 | fix(ai): recover retained author replies with stable question identities | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/router.py`; ещё 10 |
| <a id="chg-6eaeb3efa035"></a>[CHG-6eaeb3efa035](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6eaeb3efa035469f2836ce1a693d418e26910c05)<br>2026-11-07T12:32:13+05:00 | fix(source): retain bounded preparation and semantic review progress | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `apps/api/app/modules/source_editorial_review/continuation.py`; `apps/api/app/modules/source_editorial_review/domain.py`; ещё 3 |
| <a id="chg-debecceabca1"></a>[CHG-debecceabca1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/debecceabca13bf389ac4e8c4690f0e3d1952520)<br>2026-11-07T11:14:05+05:00 | fix(source): require verified preparation for new review approvals | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `apps/api/app/modules/source_editorial_review/service.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-b56381225ca2"></a>[CHG-b56381225ca2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b56381225ca24de8f4c406b0ae9ea0225925d3b6)<br>2026-11-07T11:01:35+05:00 | fix(source): verify image readings and recover completed visual replies | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/source_editorial_review/analysis.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-60681e1ed4f6"></a>[CHG-60681e1ed4f6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/60681e1ed4f6442d30f43b39cdfee3a5952ed377)<br>2026-11-07T10:12:39+05:00 | feat(source): bind document parts and illustrations to reviewed course editions | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/practical_editorial_cycle.py`; `apps/api/app/modules/documents/cleanup.py`; ещё 6 |
| <a id="chg-20a53f9a234b"></a>[CHG-20a53f9a234b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/20a53f9a234b96c4a0c37e7e48f884576ab97069)<br>2026-11-07T08:44:44+05:00 | Record production nine-format and Excel pair acceptance | BASE90 | `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-369f82a16726"></a>[CHG-369f82a16726](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/369f82a16726297ff6fd852aaeaeebc89955806f)<br>2026-11-07T08:23:06+05:00 | Preserve rejected review context during schema correction | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-7b00f2270c0f"></a>[CHG-7b00f2270c0f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7b00f2270c0f3ce32fb99652be2584a1e37d553e)<br>2026-11-07T08:17:23+05:00 | Correct completed source review schema failures once | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-f450993e7f61"></a>[CHG-f450993e7f61](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f450993e7f61f50f7a6217cc21f8e60cd616aa87)<br>2026-11-07T07:54:58+05:00 | Fix source review response input echoes | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-ebc80e21b610"></a>[CHG-ebc80e21b610](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ebc80e21b610c364ce39a4679396d365d68dfb93)<br>2026-11-07T07:26:02+05:00 | Fix duplicate source review findings for table quotes | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-fce7b71e2b2e"></a>[CHG-fce7b71e2b2e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/fce7b71e2b2e6d3e2aa474d0559200eb686fa2a3)<br>2026-11-06T22:53:02+05:00 | docs(release): record production document format acceptance | BASE90 | `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-49902a0d45f5"></a>[CHG-49902a0d45f5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/49902a0d45f55a736419acb8e1173d46613f63a8)<br>2026-11-06T21:44:53+05:00 | fix(source-review): retain unconfirmed findings for human review | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-eb6585b176d5"></a>[CHG-eb6585b176d5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/eb6585b176d5b9fb0a3f236217d88c59e2e63fc0)<br>2026-11-06T21:17:05+05:00 | fix(source-review): recover once from a completed invalid JSON response | BASE90 | `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/source_editorial_review/analysis.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-54fc6927e976"></a>[CHG-54fc6927e976](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/54fc6927e9766bdf1d283d8fa94ca18b6019c158)<br>2026-11-06T20:44:56+05:00 | Require evidence for material source clues and preserve layout edits | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `apps/api/app/modules/source_editorial_review/domain.py`; `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-76b199bf2d57"></a>[CHG-76b199bf2d57](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/76b199bf2d578851be347987ae3a795410f82ef4)<br>2026-11-06T20:09:21+05:00 | Separate semantic review clues from cosmetic source edits | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py` |
| <a id="chg-9d6c88639a10"></a>[CHG-9d6c88639a10](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9d6c88639a1036ea85b0b602c8590895ac02866e)<br>2026-11-06T20:05:12+05:00 | Preserve actionable document review failure codes and stage | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `apps/api/app/modules/source_editorial_review/service.py` |
| <a id="chg-668b5f2a25b1"></a>[CHG-668b5f2a25b1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/668b5f2a25b16eff8d9abcedcca24efc3b33395e)<br>2026-11-06T19:37:18+05:00 | Enable PowerPoint source review and pause new SCORM imports | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/pptx_source.py`; ещё 2 |
| <a id="chg-8df0de136544"></a>[CHG-8df0de136544](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8df0de13654445664f4cf4f0d0f3df495fad5f63)<br>2026-11-06T19:17:31+05:00 | Align course document upload formats with the review API | BASE90 | `apps/api/app/modules/documents/router.py` |
| <a id="chg-f0cc2d261740"></a>[CHG-f0cc2d261740](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f0cc2d2617406d022e9a2c672199357f41018ea3)<br>2026-11-06T18:59:41+05:00 | Preserve source review request identity across rollout | BASE90 | `apps/api/app/modules/source_editorial_review/service.py` |
| <a id="chg-c357b84bac5d"></a>[CHG-c357b84bac5d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c357b84bac5d6e41af0096f5341d168c48ed98f8)<br>2026-11-06T18:49:29+05:00 | Clarify the document-based course creation flow | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/documents/schemas.py`; ещё 3 |
| <a id="chg-d6601f9314b1"></a>[CHG-d6601f9314b1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d6601f9314b13b247d0aa0052d5cd2f144223ebb)<br>2026-11-06T18:39:08+05:00 | Prepare database-managed DeepSeek generation limits | OTHER_REF | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/v3/provider_profile.py`; `apps/api/tests/unit/test_v3_native_cooperative_deadline.py`; ещё 1 |
| <a id="chg-91f894d75258"></a>[CHG-91f894d75258](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/91f894d75258a77d958737352b0e371bdea7af72)<br>2026-11-06T18:22:28+05:00 | Remove development models from KZ production generation | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/source_editorial_review/analysis.py` |
| <a id="chg-caf25257764e"></a>[CHG-caf25257764e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/caf25257764e3c03c28e4dcdfebab0786527c5b2)<br>2026-11-06T12:19:54+05:00 | Separate policy ambiguities from safe source corrections | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py`; `apps/api/app/modules/source_editorial_review/domain.py`; `apps/api/app/modules/source_editorial_review/service.py` |
| <a id="chg-31f82041b4c9"></a>[CHG-31f82041b4c9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/31f82041b4c90dc86e3d56ad2c058e888dabe36a)<br>2026-11-06T11:34:04+05:00 | Keep legacy source and correction contracts independent of editorial storage | BASE90 | `apps/api/app/modules/source_editorial_review/domain.py`; `apps/api/app/modules/source_editorial_review/service.py` |
| <a id="chg-93d8d3443d56"></a>[CHG-93d8d3443d56](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/93d8d3443d566908f7b1f6ca997a252088645f1c)<br>2026-11-06T11:26:36+05:00 | Validate source review page coverage and claim typing | BASE90 | `apps/api/app/modules/source_editorial_review/analysis.py` |
| <a id="chg-bad2df0228ef"></a>[CHG-bad2df0228ef](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/bad2df0228efa3117ccbba46ce3c35203e52db88)<br>2026-11-06T11:24:55+05:00 | Add human approval of source documents before course generation | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 9 |
| <a id="chg-991b5a4ce379"></a>[CHG-991b5a4ce379](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/991b5a4ce379b1a1f69211260151cc65f24145e2)<br>2026-11-06T05:42:50+05:00 | Increase the managed DeepSeek budget for new editorial jobs | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; ещё 5 |
| <a id="chg-b426dfde8144"></a>[CHG-b426dfde8144](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b426dfde81441abf88914ea4beed9607a020ab54)<br>2026-11-05T22:18:43+05:00 | Stabilize editorial stage request recovery across JSONB round trips | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/practical_editorial_cycle.py`; ещё 10 |
| <a id="chg-c4a65ae460be"></a>[CHG-c4a65ae460be](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c4a65ae460bed54bc0bda19788b33c23b6bc47a6)<br>2026-11-05T21:43:21+05:00 | feat(ai): route fresh courses through the coherent editorial engine | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/revision_policy.py`; ещё 4 |
| <a id="chg-12d335771a29"></a>[CHG-12d335771a29](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/12d335771a29f23e16d17733271a8b805eeb9b9b)<br>2026-11-05T20:50:56+05:00 | fix(ai): retain rejected stages without a false provider outcome | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py`; ещё 2 |
| <a id="chg-c450f1af16c3"></a>[CHG-c450f1af16c3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c450f1af16c3887185a84bddf3d8d410007e2d6e)<br>2026-11-05T19:15:34+05:00 | fix(ai): select P31 on managed DEV Luna route | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/revision_policy.py`; ещё 3 |
| <a id="chg-0a95a0e265f7"></a>[CHG-0a95a0e265f7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0a95a0e265f7158141771dead443013ba70264ff)<br>2026-11-05T18:33:40+05:00 | feat(web): integrate workspace design with editorial draft review | BASE90 | `docs/testing/GENERATION_ENGINE_ERRORS.md` |
| <a id="chg-a416116cd068"></a>[CHG-a416116cd068](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a416116cd0681481036a220d5ef3316145e26537)<br>2026-11-05T18:06:01+05:00 | feat(ai): integrate coherent editorial course workflow | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; ещё 16 |
| <a id="chg-002d7908f693"></a>[CHG-002d7908f693](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/002d7908f693d2000009ce223875e53d7cb9cf31)<br>2026-11-05T16:46:02+05:00 | fix(ai): reconcile P30 source and review contracts | BASE90 | `apps/api/app/modules/ai/v3/practical_curriculum.py`; `apps/api/app/modules/ai/v3/practical_source_core.py`; `apps/api/app/modules/ai/v3/practical_source_core_cycle.py`; ещё 4 |
| <a id="chg-e1b5b945f53d"></a>[CHG-e1b5b945f53d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e1b5b945f53d5360868927e13f326a6c0df5e968)<br>2026-11-05T15:53:24+05:00 | fix(ai): preserve P30 drafts for explicit editorial review | BASE90 | `apps/api/app/modules/ai/v3/practical_draft_review.py`; `apps/api/app/modules/ai/v3/practical_service.py`; `apps/api/app/modules/ai/v3/practical_source_core.py`; ещё 2 |
| <a id="chg-e9c9571d626d"></a>[CHG-e9c9571d626d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e9c9571d626d814e11fd25cf6ee583251644d759)<br>2026-11-05T12:52:42+05:00 | feat(ai): freeze opt-in source-backed P30 for external audit | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; ещё 13 |
| <a id="chg-906b5a115a38"></a>[CHG-906b5a115a38](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/906b5a115a385771c8cd394ffed112081f5cd08d)<br>2026-11-05T07:47:56+05:00 | fix(ai): separate explanation review and representative coverage | BASE90 | `apps/api/app/modules/ai/v3/practical_arbitration.py`; `apps/api/app/modules/ai/v3/practical_atomic_audit.py`; `apps/api/app/modules/ai/v3/practical_curriculum.py`; ещё 12 |
| <a id="chg-29ece9767232"></a>[CHG-29ece9767232](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/29ece9767232b2707b4ab3fb7dc575df137c4ca4)<br>2026-11-05T04:36:00+05:00 | fix(ai): plan source decisions before scoped curriculum review | BASE90 | `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; `apps/api/app/modules/ai/v3/practical_atomic_audit.py`; `apps/api/app/modules/ai/v3/practical_curriculum.py`; ещё 12 |
| <a id="chg-8f765bd7118e"></a>[CHG-8f765bd7118e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8f765bd7118e579a9070dd02cd1ccbc697ce22f9)<br>2026-11-05T02:08:21+05:00 | fix(ai): preserve review domains without granting repair authority | BASE90 | `apps/api/app/modules/ai/v3/practical_arbitration.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_lesson_cycle.py`; ещё 9 |
| <a id="chg-19a649222761"></a>[CHG-19a649222761](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/19a6492227615ed6c340630185bdcc3b87e47001)<br>2026-11-05T01:12:11+05:00 | fix(ai): verify source child coverage and preserve review domains | BASE90 | `apps/api/app/modules/ai/v3/adapter.py`; `apps/api/app/modules/ai/v3/practical_atomic_audit.py`; `apps/api/app/modules/ai/v3/practical_audit_spans.py`; ещё 9 |
| <a id="chg-f7bfe2721d01"></a>[CHG-f7bfe2721d01](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f7bfe2721d012602ce024c07d3485a961a4cfa85)<br>2026-11-04T22:33:35+05:00 | feat(ai): isolate temporary ASUS DeepSeek profile in DEV QA | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/local_deepseek_dev.py`; ещё 1 |
| <a id="chg-7b1ec626b2f6"></a>[CHG-7b1ec626b2f6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7b1ec626b2f66d8089b226c47b0e6a68a0ac5ae2)<br>2026-11-04T21:31:29+05:00 | fix(ai): isolate review holds and simulate validator transitions | BASE90 | `apps/api/app/modules/ai/v3/practical_arbitration.py`; `apps/api/app/modules/ai/v3/practical_atomic_audit.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; ещё 10 |
| <a id="chg-5467e5aeaca9"></a>[CHG-5467e5aeaca9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5467e5aeaca9171323e8bae04c981211ca41cf82)<br>2026-11-04T19:39:35+05:00 | fix(ai): distinguish taught content from assessed decisions | BASE90 | `apps/api/app/modules/ai/v3/practical_arbitration.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_lesson_cycle.py`; ещё 7 |
| <a id="chg-a33073109d15"></a>[CHG-a33073109d15](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a33073109d159a5d4838bd70d873c75728909a8d)<br>2026-11-04T18:50:45+05:00 | fix(ai): preserve owned question context and source provenance | BASE90 | `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_lesson_cycle.py`; ещё 9 |
| <a id="chg-f7c105b6c165"></a>[CHG-f7c105b6c165](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f7c105b6c16508578462d70481ebd96eae033848)<br>2026-11-04T16:15:10+05:00 | fix(ai): construct mutually exclusive practical answer options for fresh courses | BASE90 | `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_lesson_cycle.py`; `apps/api/app/modules/ai/v3/practical_service.py`; ещё 5 |
| <a id="chg-0da671551066"></a>[CHG-0da671551066](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0da67155106684a079934b4d753366a72e450b9b)<br>2026-11-04T15:22:56+05:00 | fix(ai): bind audit owners and verify native final source | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/practical_atomic_audit.py`; ещё 8 |
| <a id="chg-a1177116880d"></a>[CHG-a1177116880d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a1177116880d0ac281291b4135ae55fe12137707)<br>2026-11-04T13:30:41+05:00 | fix(ai): preserve fresh delivery saves and review question bank once | BASE90 | `apps/api/app/modules/ai/delivery_ownership.py`; `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/v3/final_save_owned_checkpoint.py`; ещё 12 |
| <a id="chg-e87c4f04154b"></a>[CHG-e87c4f04154b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e87c4f04154bb19e0d885cde48c7f2859d97bc31)<br>2026-11-04T12:21:36+05:00 | fix(ai): preserve source conditions when constructing practical cases | BASE90 | `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_lesson_cycle.py`; `apps/api/app/modules/ai/v3/practical_service.py`; ещё 4 |
| <a id="chg-64b1b37c7cc6"></a>[CHG-64b1b37c7cc6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/64b1b37c7cc6e938e978d85b74063e72df48c97d)<br>2026-11-04T11:10:27+05:00 | fix(ai): check source counterexamples before accepting answers | BASE90 | `apps/api/app/modules/ai/v3/practical_arbitration.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_lesson_cycle.py`; ещё 8 |
| <a id="chg-3a72122558a8"></a>[CHG-3a72122558a8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3a72122558a8453495272fc3c6246487a9f383f2)<br>2026-11-04T10:08:23+05:00 | fix(ai): separate answer validity from course assessment review | BASE90 | `apps/api/app/modules/ai/v3/practical_arbitration.py`; `apps/api/app/modules/ai/v3/practical_atomic_audit.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; ещё 11 |
| <a id="chg-dc8846baf6a6"></a>[CHG-dc8846baf6a6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/dc8846baf6a6850e7c707693ea0b0da66787ea85)<br>2026-11-04T09:01:09+05:00 | fix(ai): separate standalone question scope and owned prose evidence | BASE90 | `apps/api/app/modules/ai/v3/practical_arbitration.py`; `apps/api/app/modules/ai/v3/practical_atomic_audit.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; ещё 12 |
| <a id="chg-ce3dd4dd9ab2"></a>[CHG-ce3dd4dd9ab2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ce3dd4dd9ab264b9411684854e1d3f551c127235)<br>2026-11-04T07:33:31+05:00 | fix(ai): adjudicate course feedback before scoped repairs | BASE90 | `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; `apps/api/app/modules/ai/v3/practical_arbitration.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; ещё 10 |
| <a id="chg-2370a35a48a6"></a>[CHG-2370a35a48a6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2370a35a48a68fff5ec477f08d62f7ca603fa120)<br>2026-11-04T05:25:13+05:00 | fix(ai): review coherent lessons and audit atomic source coverage | BASE90 | `apps/api/app/modules/ai/v3/practical_atomic_audit.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_lesson_cycle.py`; ещё 10 |
| <a id="chg-9b0d1960f4df"></a>[CHG-9b0d1960f4df](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9b0d1960f4df48b7a18196da88b082b0e7801da4)<br>2026-11-04T04:19:40+05:00 | fix(ai): use compact independent editor with explicit answerability | BASE90 | `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_review.py`; `apps/api/app/modules/ai/v3/practical_service.py`; ещё 6 |
| <a id="chg-5c5bbb0a4297"></a>[CHG-5c5bbb0a4297](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5c5bbb0a429779fa95c374bc403a9f77290a7145)<br>2026-11-04T03:33:29+05:00 | fix(ai): preserve authored question scope and cross-clause applicability | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/practical_applicability.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; ещё 9 |
| <a id="chg-57d2e1f7dda6"></a>[CHG-57d2e1f7dda6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/57d2e1f7dda6006dab294f37e3e5d5a7f3f3c304)<br>2026-11-04T02:48:58+05:00 | fix(ai): preserve audit negatives and scope assessment repairs | BASE90 | `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_fidelity.py`; `apps/api/app/modules/ai/v3/practical_patch.py`; ещё 9 |
| <a id="chg-8a6d466060d2"></a>[CHG-8a6d466060d2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8a6d466060d2313c8394f330a74b7e2b1f2915ab)<br>2026-11-04T01:57:00+05:00 | fix(ai): bind source-first practical reading and managed model custody | BASE90 | `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; ещё 16 |
| <a id="chg-55bb7d5b45fa"></a>[CHG-55bb7d5b45fa](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/55bb7d5b45faddf501b5e98fb960b2e990b845c5)<br>2026-11-04T00:43:08+05:00 | Keep practical checkpoint requests stable across JSON readback | BASE90 | `apps/api/app/modules/ai/v3/practical_audit_units.py`; `apps/api/app/modules/ai/v3/practical_cycle.py`; `apps/api/app/modules/ai/v3/practical_patch.py`; ещё 6 |
| <a id="chg-c4a5c4c1e7be"></a>[CHG-c4a5c4c1e7be](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c4a5c4c1e7be04932c68324cf879a671752a256e)<br>2026-11-04T00:23:59+05:00 | Implement coherent practical V3 courses with scoped source review | BASE90 | `apps/api/app/modules/ai/direct_luna_responses_factory.py`; `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 35 |
| <a id="chg-65bd0f6bda7a"></a>[CHG-65bd0f6bda7a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/65bd0f6bda7a3c95a433ad2759c250165a728e9a)<br>2026-11-03T10:00:55+05:00 | fix(ai): retain lesson quality holds across course aggregation | BASE90 | `apps/api/app/modules/ai/v3/service.py`; `apps/api/tests/unit/test_v3_option_repair_convergence.py`; `apps/api/tests/unit/test_v3_structural_hold_course_integration.py` |
| <a id="chg-5ba7a900716d"></a>[CHG-5ba7a900716d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5ba7a900716dfe0bebe8bd20bd6e7d6df2b8d489)<br>2026-11-03T09:46:52+05:00 | fix(ai): preserve quality holds and bound fresh native claims | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/option_repair.py`; `apps/api/app/modules/ai/v3/pending_stage_journal.py`; ещё 7 |
| <a id="chg-8eda63724094"></a>[CHG-8eda63724094](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8eda637240946dcc904102e4f2a5456d824b4b75)<br>2026-11-03T08:38:38+05:00 | feat(ai): integrate source-grounded V3 with typed recovery and retained source evidence | BASE90 | `apps/api/app/core/celery_app.py`; `apps/api/app/modules/ai/application_evidence.py`; `apps/api/app/modules/ai/assessment_components.py`; ещё 304 |
| <a id="chg-bbfeb83c3069"></a>[CHG-bbfeb83c3069](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/bbfeb83c30690c01d5c19c1c1f5479d513670220)<br>2026-11-03T07:32:41+05:00 | fix(ai): bind direct response custody to the actual HTTPX wire encoder | BASE90 | `apps/api/app/modules/ai/direct_luna_responses_client.py` |
| <a id="chg-bf72e293c7ca"></a>[CHG-bf72e293c7ca](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/bf72e293c7caedc6e4c07790c467c25859899778)<br>2026-11-03T07:19:36+05:00 | fix(ai): bind review methods to typed result buckets before checkpoint completion | BASE90 | `apps/api/app/modules/ai/direct_luna_responses_client.py`; `apps/api/app/modules/ai/managed_response_rejection.py`; `apps/api/app/modules/ai/v3/batch_review_response_schema.py`; ещё 12 |
| <a id="chg-4e7b896239e9"></a>[CHG-4e7b896239e9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4e7b896239e9db00adfc27f2247d50fe477981c5)<br>2026-11-03T06:25:28+05:00 | fix(ai): type batch review artifacts and preserve legacy request identities | BASE90 | `apps/api/app/modules/ai/v3/batch_review_response_schema.py`; `apps/api/app/modules/ai/v3/batched_review.py`; `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; ещё 11 |
| <a id="chg-20fa1df89c07"></a>[CHG-20fa1df89c07](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/20fa1df89c07bc894e8c8c9c560a5b93034bda8d)<br>2026-11-03T04:55:20+05:00 | Batch source-bound V3 reviews with blind-key separation and exact repair reuse | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/batched_review.py`; `apps/api/app/modules/ai/v3/engine.py`; ещё 12 |
| <a id="chg-7f0f763a6b45"></a>[CHG-7f0f763a6b45](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7f0f763a6b45a0d3e981d4f7afb1a02fda4a8669)<br>2026-11-03T04:08:43+05:00 | Bind V3 model schemas, atomic provider profile and rejected artifact custody | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/managed_response_rejection.py`; ещё 21 |
| <a id="chg-e75e5fe81283"></a>[CHG-e75e5fe81283](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e75e5fe81283c18718d22452115b10ba3cd86a20)<br>2026-11-03T02:24:58+05:00 | fix(ai): enforce typed lesson author contract and retain rejected responses privately | BASE90 | `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/managed_response_rejection.py`; `apps/api/app/modules/ai/v3/author_response_schema.py`; ещё 8 |
| <a id="chg-704aebcfe45a"></a>[CHG-704aebcfe45a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/704aebcfe45a9f6776c5fda6660adea57f5a4383)<br>2026-11-03T01:24:36+05:00 | fix(dev): bound TLS broker health reads and verify reconnect | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-37ddf59662c9"></a>[CHG-37ddf59662c9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/37ddf59662c964d5982a4c1a62a16243c23f9e05)<br>2026-11-03T00:48:55+05:00 | fix(ai): bind confirmed references to literal source planning views | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/engine.py`; ещё 6 |
| <a id="chg-0b7ad8cfec10"></a>[CHG-0b7ad8cfec10](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0b7ad8cfec109d26974adbb002452e8724e9bfa2)<br>2026-11-02T23:45:55+05:00 | fix(ai): preserve completed extraction work and align provider quality | BASE90 | `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; ещё 9 |
| <a id="chg-749d14b9f99b"></a>[CHG-749d14b9f99b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/749d14b9f99b0b8a8fc677b55d33b3312463525e)<br>2026-11-02T22:13:36+05:00 | feat(ai): add isolated managed Luna QA with owned recovery | BASE90 | `apps/api/app/modules/ai/direct_luna_responses_factory.py`; `apps/api/app/modules/ai/managed_luna_client.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 9 |
| <a id="chg-1e13989543df"></a>[CHG-1e13989543df](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1e13989543dfbfcc7ca0f675d80783c5e7b92e40)<br>2026-11-02T20:55:33+05:00 | fix(web): reconcile ambiguous generation dispatch without duplicate submissions | BASE90 | `docs/plans/2026-10-30_generation-engine-quality.md` |
| <a id="chg-614e7f03fc6a"></a>[CHG-614e7f03fc6a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/614e7f03fc6a34a3509e00edbebabe971bea5492)<br>2026-11-02T20:38:22+05:00 | fix(ai): retain admitted jobs when broker publish outcome is unknown | OTHER_REF | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-2726742d6faf"></a>[CHG-2726742d6faf](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2726742d6faf98c39e1fcee634c91bd90c26a1bd)<br>2026-11-02T20:38:22+05:00 | fix(ai): retain admitted jobs when broker publish outcome is unknown | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-a4f81b771694"></a>[CHG-a4f81b771694](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a4f81b771694ca28948762bebe09e2c8b833a4c9)<br>2026-11-02T20:22:30+05:00 | fix(ai): yield direct generation before exhausting delivery budget | BASE90 | `apps/api/app/modules/ai/direct_luna_responses_client.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/tasks.py`; ещё 4 |
| <a id="chg-24225328a860"></a>[CHG-24225328a860](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/24225328a8601772aa186a2b6eed215feb36a04c)<br>2026-11-02T20:22:30+05:00 | fix(ai): yield direct generation before exhausting delivery budget | OTHER_REF | `apps/api/app/modules/ai/direct_luna_responses_client.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/tasks.py`; ещё 4 |
| <a id="chg-5120635f2424"></a>[CHG-5120635f2424](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5120635f2424d83662a50c94815a5236e4142206)<br>2026-11-02T19:09:29+05:00 | fix(ai): fail closed on absent viewer identity without breaking progress stream | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/tests/unit/test_v3_abandon_unknown.py` |
| <a id="chg-fa7f4369a64e"></a>[CHG-fa7f4369a64e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/fa7f4369a64e5efd4b2157cfab8c985af76b8f7f)<br>2026-11-02T18:54:06+05:00 | fix(ai): retain unknown claims while explicitly abandoning owned generation | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py`; ещё 1 |
| <a id="chg-15b335803ab7"></a>[CHG-15b335803ab7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/15b335803ab77bcc8ad8377a27e8289aafc340d8)<br>2026-11-02T18:54:06+05:00 | fix(ai): retain unknown claims while explicitly abandoning owned generation | OTHER_REF | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py`; ещё 1 |
| <a id="chg-db2230b126a5"></a>[CHG-db2230b126a5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/db2230b126a5c412e93f4585cd2bf2f25abf178e)<br>2026-11-02T18:25:58+05:00 | fix(ai): fence scoped lesson and question revisions by persisted policy | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/engine.py`; ещё 11 |
| <a id="chg-1bc4cfcb49b4"></a>[CHG-1bc4cfcb49b4](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1bc4cfcb49b4fb6dd1790bd349d0f6e81ca50457)<br>2026-11-02T18:25:58+05:00 | fix(ai): fence scoped lesson and question revisions by persisted policy | OTHER_REF | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/v3/engine.py`; ещё 11 |
| <a id="chg-6e119ac6c2f3"></a>[CHG-6e119ac6c2f3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6e119ac6c2f3cbed3940b2fdc1d2370a758fd145)<br>2026-11-02T16:26:47+05:00 | fix: bind asynchronous generation refunds to their charge month | BASE90 | `apps/api/app/modules/ai/budget.py`; `apps/api/app/modules/ai/job_service.py` |
| <a id="chg-46b9cbe832eb"></a>[CHG-46b9cbe832eb](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/46b9cbe832eb035a8705320fc3b18c77b8fad579)<br>2026-11-02T16:26:47+05:00 | fix: bind asynchronous generation refunds to their charge month | OTHER_REF | `apps/api/app/modules/ai/budget.py`; `apps/api/app/modules/ai/job_service.py` |
| <a id="chg-c239594f3567"></a>[CHG-c239594f3567](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c239594f35674b1b9122f1b5ecd87981c1614bfa)<br>2026-11-02T15:33:12+05:00 | fix: retain owned Luna rejection receipts without repeating requests | BASE90 | `apps/api/app/modules/ai/direct_luna_responses_client.py`; `apps/api/app/modules/ai/v3/pending_rejection_receipt.py`; `apps/api/app/modules/ai/v3/pending_stage_journal.py` |
| <a id="chg-1834ba297311"></a>[CHG-1834ba297311](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1834ba297311f1b3b3d9bdd38ff3c8fa8a1d9287)<br>2026-11-02T15:33:12+05:00 | fix: retain owned Luna rejection receipts without repeating requests | OTHER_REF | `apps/api/app/modules/ai/direct_luna_responses_client.py`; `apps/api/app/modules/ai/v3/pending_rejection_receipt.py`; `apps/api/app/modules/ai/v3/pending_stage_journal.py` |
| <a id="chg-b40ac801c006"></a>[CHG-b40ac801c006](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b40ac801c0068287e22b02b4713a88b6cf7ad604)<br>2026-11-02T15:02:24+05:00 | fix: classify rejected Luna responses without leaking provider text | OTHER_REF | `apps/api/app/modules/ai/direct_luna_responses_client.py` |
| <a id="chg-a66ac373501d"></a>[CHG-a66ac373501d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a66ac373501d2824dc11b731d4dd712b3e0bbc86)<br>2026-11-02T15:02:24+05:00 | fix: classify rejected Luna responses without leaking provider text | BASE90 | `apps/api/app/modules/ai/direct_luna_responses_client.py` |
| <a id="chg-4a5974242566"></a>[CHG-4a5974242566](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4a597424256608ffff42a070df503c48cf9a57fa)<br>2026-11-02T10:29:36+05:00 | Align direct Luna test fixtures with response contract | BASE90 | `apps/api/tests/unit/test_v3_diversity_direct_journal.py`; `apps/api/tests/unit/test_v3_diversity_repair_selection.py`; `apps/api/tests/unit/test_v3_diversity_variant_author.py`; ещё 1 |
| <a id="chg-b7d4d78ce142"></a>[CHG-b7d4d78ce142](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b7d4d78ce1425c99e1f3f1a22e9625785c0498f2)<br>2026-11-02T10:12:34+05:00 | Record sanitized Luna stage diagnostics | BASE90 | `apps/api/app/modules/ai/direct_luna_responses_client.py`; `apps/api/app/modules/ai/v3/direct_luna_owned_stage.py`; `apps/api/app/modules/ai/v3/direct_usage_metadata.py`; ещё 3 |
| <a id="chg-d0569ebfa7b3"></a>[CHG-d0569ebfa7b3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d0569ebfa7b3b3df43ffcd6c28a35fc3cbe35564)<br>2026-11-02T06:07:36+05:00 | fix(ai): flag exact cross-lesson duplicates | BASE90 | `apps/api/app/modules/ai/v3/exact_duplicate_review.py`; `apps/api/app/modules/ai/v3/service.py`; `apps/api/tests/unit/test_v3_diversity_service_binding.py`; ещё 2 |
| <a id="chg-81ffa9eda628"></a>[CHG-81ffa9eda628](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/81ffa9eda628d6d4869160bdf96a03473b5d4ab2)<br>2026-11-02T05:17:34+05:00 | fix(ai): preserve direct QA source and final-save custody | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/adapter.py`; `apps/api/app/modules/ai/v3/assessment_projection.py`; ещё 49 |
| <a id="chg-0e58ecb9b450"></a>[CHG-0e58ecb9b450](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0e58ecb9b45051bffd5b0f39d8372bda3a549b0a)<br>2026-11-02T02:14:29+05:00 | fix: validate direct QA answer explanations | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/case_repair_gate.py`; `apps/api/app/modules/ai/v3/engine.py`; ещё 8 |
| <a id="chg-d3cfa50f9e86"></a>[CHG-d3cfa50f9e86](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d3cfa50f9e86fc5ad41ce0736a611ffb082a39e7)<br>2026-11-02T01:21:40+05:00 | feat: add guarded direct Luna DEV generation | BASE90 | `apps/api/app/modules/ai/direct_luna_api.py`; `apps/api/app/modules/ai/direct_luna_responses_client.py`; `apps/api/app/modules/ai/direct_luna_responses_contract.py`; ещё 10 |
| <a id="chg-26ca44d10c2d"></a>[CHG-26ca44d10c2d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/26ca44d10c2d66ecd3dd549c0781f1e0a4d18e56)<br>2026-11-02T00:32:23+05:00 | fix: secure DEV Luna acceptance and CI contracts | BASE90 | `apps/api/app/modules/ai/qa_luna_dev_route.py` |
| <a id="chg-05a1126f13aa"></a>[CHG-05a1126f13aa](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/05a1126f13aa995cd1c2e784da33ef1ac8e19d92)<br>2026-11-02T00:13:35+05:00 | feat: harden DEV course generation and learning workspace | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; ещё 10 |
| <a id="chg-4148c53bac8f"></a>[CHG-4148c53bac8f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4148c53bac8fb22d5b49de03a9d157c84f067ce0)<br>2026-11-01T14:36:26+05:00 | Fix V3 regression test quality checks | BASE90 | `apps/api/tests/unit/test_v3_case_citation_custody.py`; `apps/api/tests/unit/test_v3_citation_expansion.py`; `apps/api/tests/unit/test_v3_compatibility_recheck.py`; ещё 1 |
| <a id="chg-276540aefca7"></a>[CHG-276540aefca7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/276540aefca71b39afce65fdb3ca9346e6d9dfe5)<br>2026-11-01T14:31:34+05:00 | Fix source-grounded V3 review and checkpoint custody | BASE90 | `apps/api/app/modules/ai/v3/case_repair_gate.py`; `apps/api/app/modules/ai/v3/citation_expansion.py`; `apps/api/app/modules/ai/v3/compatibility_recheck.py`; ещё 8 |
| <a id="chg-a55965e24d42"></a>[CHG-a55965e24d42](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a55965e24d4210c8cf523e05a40beb46d0e43218)<br>2026-11-01T11:45:04+05:00 | Prepare V3 generation and source evidence for DEV | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 47 |
### Git 2026-10

| ID / дата | Изменение | Состояние исходников | Основные файлы |
|---|---|---|---|
| <a id="chg-a7564f1c33bd"></a>[CHG-a7564f1c33bd](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a7564f1c33bdf9996e00308f2a1a8a5e6945c552)<br>2026-10-31T14:17:51+05:00 | fix(courses): fail-closed snapshot hash, strict authoritative revision and multi-doc check, parent course touch | BASE90 | `apps/api/tests/unit/test_v3_generation_engine.py` |
| <a id="chg-4f852a62ee2c"></a>[CHG-4f852a62ee2c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4f852a62ee2ce7a37e1a4364cba35218b8df2ab3)<br>2026-10-31T14:02:52+05:00 | fix(courses): enforce mandatory content hash, revision pinning, and exact defect resolutions | BASE90 | `apps/api/tests/unit/test_v3_generation_engine.py` |
| <a id="chg-23f545d3c062"></a>[CHG-23f545d3c062](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/23f545d3c0621afe9aa339368ad8865c55e7ff4a)<br>2026-10-31T13:39:27+05:00 | fix(ai-v3): bind source hold resolution to content hash and defect acknowledgment, enforce strict revision presence, and add ASGI test suite | BASE90 | `apps/api/app/modules/ai/v3/service.py`; `apps/api/tests/unit/test_v3_generation_engine.py` |
| <a id="chg-71da34cc6c99"></a>[CHG-71da34cc6c99](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/71da34cc6c999e00ece72d9bba2efd6f08c26bd7)<br>2026-10-31T13:00:29+05:00 | fix(ai-v3): verify chunk-level revision, connect methodologist hold resolution endpoint, and close critic schema fallback | BASE90 | `apps/api/app/modules/ai/v3/service.py`; `apps/api/tests/unit/test_v3_generation_engine.py` |
| <a id="chg-d3305630b12b"></a>[CHG-d3305630b12b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d3305630b12b5eacc3a54f508d7b82f0866e39df)<br>2026-10-31T12:33:58+05:00 | fix(ai-v3): unify unicode space normalization, verify source revision, isolate multi-doc provenance, and enforce strict critic scales | BASE90 | `apps/api/app/modules/ai/v3/service.py`; `apps/api/app/modules/ai/v3/validator.py`; `apps/api/tests/unit/test_v3_generation_engine.py` |
| <a id="chg-2f8637795b3c"></a>[CHG-2f8637795b3c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2f8637795b3cd2a0198640af7ef43fe9f7eff18b)<br>2026-10-31T12:18:45+05:00 | fix(ai-v3): unify critic schema with prompt, ground exact character coordinates, and resolve multi-doc quote ownership | BASE90 | `apps/api/app/modules/ai/v3/engine.py`; `apps/api/app/modules/ai/v3/models.py`; `apps/api/app/modules/ai/v3/service.py`; ещё 1 |
| <a id="chg-755f4eaa8ebf"></a>[CHG-755f4eaa8ebf](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/755f4eaa8ebf4a424dfef75d700e6e4140814932)<br>2026-10-31T11:51:28+05:00 | fix(ai-v3): isolate chunk content from metadata, ground quotes against corpus, enforce strict critic schema and hierarchy resolution | BASE90 | `apps/api/app/modules/ai/v3/service.py`; `apps/api/tests/unit/test_v3_generation_engine.py` |
| <a id="chg-ea7e39570103"></a>[CHG-ea7e39570103](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ea7e39570103eadc314d9deb38087f020f780216)<br>2026-10-31T11:33:20+05:00 | fix(ai-v3): enforce strict critic schema, quote grounding against full_text, collision-free ID sanitization, and compound references | BASE90 | `apps/api/app/modules/ai/v3/service.py`; `apps/api/tests/unit/test_v3_generation_engine.py` |
| <a id="chg-a915ea50977b"></a>[CHG-a915ea50977b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a915ea50977b2d4518cebb49dbdff5992c0445a9)<br>2026-10-31T11:20:56+05:00 | fix(ai-v3): implement transitive dependency closure, boundary-safe reference resolution, and critic defect propagation | BASE90 | `apps/api/app/modules/ai/v3/engine.py`; `apps/api/app/modules/ai/v3/models.py`; `apps/api/app/modules/ai/v3/service.py`; ещё 1 |
| <a id="chg-c748f11687eb"></a>[CHG-c748f11687eb](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c748f11687ebf011c68d1ad2663c04c53b708a87)<br>2026-10-31T10:42:57+05:00 | fix(ai-v3): implement collision-safe curriculum groups, dependency closures, honest audit report, and review propagation | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/v3/adapter.py`; `apps/api/app/modules/ai/v3/engine.py`; ещё 3 |
| <a id="chg-cefe945d30d3"></a>[CHG-cefe945d30d3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cefe945d30d376a2e4b2f1683847efa7d24ed05e)<br>2026-10-31T10:04:29+05:00 | fix(ai-v3): enforce strict full-quote grounding, general curriculum grouping, and honest needs_review status | BASE90 | `apps/api/app/modules/ai/v3/service.py`; `apps/api/app/modules/ai/v3/validator.py`; `apps/api/tests/unit/test_v3_generation_engine.py` |
| <a id="chg-82c26a7e9f87"></a>[CHG-82c26a7e9f87](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/82c26a7e9f8792ec232539037dd4d8ddadbccc19)<br>2026-10-31T09:17:39+05:00 | fix(ai-v3): implement independent quality validator, eliminate length bias shortcut, and fix domain contradictions | BASE90 | `apps/api/app/modules/ai/v3/adapter.py`; `apps/api/app/modules/ai/v3/models.py`; `apps/api/app/modules/ai/v3/service.py`; ещё 2 |
| <a id="chg-db4d85a0b8d1"></a>[CHG-db4d85a0b8d1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/db4d85a0b8d1156ea1b60ea665456ffcd47dc62c)<br>2026-10-30T20:34:09+05:00 | feat(ai-v3): polish branch context in stems, distractor length constraints, and verification tools | BASE90 | `apps/api/app/modules/ai/v3/models.py`; `apps/api/app/modules/ai/v3/prompts.py` |
| <a id="chg-cad9cdb2832e"></a>[CHG-cad9cdb2832e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cad9cdb2832e762c89bde2f770d65cd73aa1325b)<br>2026-10-30T19:44:29+05:00 | test(ai-v3): add end-to-end service integration and adapter unit tests | BASE90 | `apps/api/tests/unit/test_v3_generation_engine.py` |
| <a id="chg-08349a329a22"></a>[CHG-08349a329a22](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/08349a329a2204b4888d186b1ce72f7f24f3d6ef)<br>2026-10-30T19:26:01+05:00 | feat(ai-v3): integrate V3 course co-generation engine into production pipeline and DB persistence | BASE90 | `apps/api/app/modules/ai/assessment_schema.py`; `apps/api/app/modules/ai/generation_engine.py`; `apps/api/app/modules/ai/job_service.py`; ещё 5 |
| <a id="chg-9fc86e07d7f2"></a>[CHG-9fc86e07d7f2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9fc86e07d7f234cc9cdc561f8282dff412ce319c)<br>2026-10-30T18:25:24+05:00 | feat(ai-v3): implement universal course didactic and multi-variant assessment bank architecture | BASE90 | `apps/api/app/modules/ai/v3/engine.py`; `apps/api/app/modules/ai/v3/models.py`; `apps/api/app/modules/ai/v3/prompts.py`; ещё 1 |
| <a id="chg-f41c9aabffd0"></a>[CHG-f41c9aabffd0](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f41c9aabffd08c2958c35950efee67cfdde78f4a)<br>2026-10-30T17:52:47+05:00 | feat(ai): implement core contracts, prompts, and pipeline for V3 course co-generation engine | BASE90 | `apps/api/app/modules/ai/v3/engine.py`; `apps/api/app/modules/ai/v3/models.py`; `apps/api/app/modules/ai/v3/prompts.py`; ещё 1 |
| <a id="chg-463e03882741"></a>[CHG-463e03882741](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/463e038827412715a5f567ba4474c7d987b08ffb)<br>2026-10-30T10:09:28+05:00 | fix(ai): sanitize internal source/condition prefixes from student-facing question prompts | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `scripts/dev/run_generation_quality.py` |
| <a id="chg-ee589ae48524"></a>[CHG-ee589ae48524](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ee589ae48524d036822dfcf37728f71bd5d65925)<br>2026-10-30T09:53:36+05:00 | fix(dev): wrap parser exceptions in AllProvidersFailedError during replay | BASE90 | `scripts/dev/generation_quality_api.py` |
| <a id="chg-ab6da7eea3dd"></a>[CHG-ab6da7eea3dd](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ab6da7eea3dd796343d0d935429be31ea8e541d9)<br>2026-10-30T09:47:17+05:00 | fix(ai): resolve bidirectional source offset mapping and clause-level ambiguity | BASE90 | `apps/api/app/modules/ai/lesson_cycle.py` |
| <a id="chg-0c5039299964"></a>[CHG-0c5039299964](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0c5039299964214bb0de31558274a9b9e297d698)<br>2026-10-30T09:36:21+05:00 | fix(ai): accept fused nominalization of negated source verbs in surface review | BASE90 | `apps/api/app/modules/ai/evidence_engine/provider_engine.py` |
| <a id="chg-6460f010a319"></a>[CHG-6460f010a319](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6460f010a31945db6ffb11e993ecabcb3c22304e)<br>2026-10-30T09:01:34+05:00 | fix(ai): resolve bullet-list teaching proofs, answer-only realizations, and quality API timeout | BASE90 | `apps/api/app/modules/ai/final_teaching_eligibility.py`; `apps/api/app/modules/ai/lesson_cycle.py`; `scripts/dev/generation_quality_api.py` |
| <a id="chg-0ad011ccbc81"></a>[CHG-0ad011ccbc81](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0ad011ccbc81c64f69cf6181ec9511270596889d)<br>2026-10-30T08:18:40+05:00 | fix(ai): resolve lesson/quiz generation bottlenecks and apply P1-P8 quality pipeline improvements | BASE90 | `apps/api/app/modules/ai/component_surface_comparison.py`; `apps/api/app/modules/ai/conditional_connective.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; ещё 12 |
| <a id="chg-5dd36ad0901a"></a>[CHG-5dd36ad0901a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5dd36ad0901a17afba37ea21269f8c44ba316d11)<br>2026-10-30T05:32:41+05:00 | Restore validated lesson realizations without repeated inference | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/lesson_surface_review.py`; `apps/api/app/modules/ai/worker_lesson_cycle.py`; ещё 2 |
| <a id="chg-0f073bbe6ae6"></a>[CHG-0f073bbe6ae6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0f073bbe6ae6d8593dae7373ca891db87c8fce9d)<br>2026-10-30T02:38:50+05:00 | Protect generation delivery ownership and timeouts | BASE90 | `apps/api/app/modules/ai/delivery_ownership.py`; `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/job_service.py`; ещё 6 |
| <a id="chg-58416b23c0ac"></a>[CHG-58416b23c0ac](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/58416b23c0ac971f24c8aaa8389b73039f699d98)<br>2026-10-29T18:56:57+05:00 | Remove legacy implicit document converter endpoint | BASE90 | `apps/api/app/modules/ai/converter_remote.py` |
| <a id="chg-a76f8c695843"></a>[CHG-a76f8c695843](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a76f8c6958438256953594bfd7e3a6f800dcf02a)<br>2026-10-29T18:21:03+05:00 | Support isolated VM development worker identity | BASE90 | `apps/api/app/modules/ai/qa_luna_dev_route.py`; `apps/api/app/modules/ai/worker_lesson_cycle.py` |
| <a id="chg-18694e3d7b94"></a>[CHG-18694e3d7b94](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/18694e3d7b94b6968f01bd5e55bd9e2627f7986f)<br>2026-10-29T16:57:11+05:00 | Fix durable worker question inventory checkpoints | BASE90 | `apps/api/app/modules/ai/worker_lesson_cycle.py` |
| <a id="chg-f2b90fb54f62"></a>[CHG-f2b90fb54f62](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f2b90fb54f62d63f3e33883eb8199a6bbbc22591)<br>2026-10-29T16:16:02+05:00 | Add QA-only source review for converter boundaries | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/ingestion.py`; ещё 2 |
| <a id="chg-4603cc4794b1"></a>[CHG-4603cc4794b1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4603cc4794b142ff18d403bbc48bb17efc534210)<br>2026-10-29T14:52:07+05:00 | Prepare source-grounded generation candidate for DEV | BASE90 | `apps/api/app/modules/ai/application_evidence.py`; `apps/api/app/modules/ai/assessment_components.py`; `apps/api/app/modules/ai/assessment_counter_context.py`; ещё 127 |
| <a id="chg-4afaff38a761"></a>[CHG-4afaff38a761](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4afaff38a761c148a47e9f05d7bb7cef8876289f)<br>2026-10-21T12:11:17+05:00 | fix(ai): isolate disputed assessment targets and retain visible coverage gaps | BASE90 | `apps/api/app/modules/ai/source_assessment_plan.py`; `apps/api/app/modules/ai/worker_lesson_cycle.py`; `docs/product/contract-modules/lesson-cycle/IMPACT_ADDENDUM_V13.md` |
| <a id="chg-3f89306f0857"></a>[CHG-3f89306f0857](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3f89306f0857c62505a468231fed3a51fcc2a414)<br>2026-10-21T11:27:18+05:00 | fix(deps): clear blocking security audits for DEV lesson cycle | BASE90 | `docs/product/contract-modules/lesson-cycle/IMPACT_ADDENDUM_DEPENDENCIES_V1.md` |
| <a id="chg-dc363386c75a"></a>[CHG-dc363386c75a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/dc363386c75a0368448c6823dc40b19857b369d8)<br>2026-10-21T11:18:33+05:00 | feat(ai): add source-planned lesson cycles behind isolated DEV gate | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/lesson_cycle.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 6 |
| <a id="chg-386478de30ff"></a>[CHG-386478de30ff](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/386478de30ffed5ca2d2c81d062f91e0055807cf)<br>2026-10-20T22:31:16+05:00 | fix(ai): keep embedded alternative conditions with their deadlines | BASE90 | `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-1a27d4b8acb2"></a>[CHG-1a27d4b8acb2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1a27d4b8acb2bcb3a2cc77019a5b73e8c3038b60)<br>2026-10-20T22:24:22+05:00 | fix(ai): preserve mixed document teaching order and conditional layout | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; ещё 2 |
| <a id="chg-9165794b2070"></a>[CHG-9165794b2070](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9165794b207099c50f83c3c71f7a57e6e6bd7ecd)<br>2026-10-20T21:46:26+05:00 | fix(ai): bind joint requirements and schedule questions to source contracts | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/operational_requirements.py`; `apps/api/app/modules/ai/evidence_engine/operational_schedule.py`; ещё 3 |
| <a id="chg-f20aac91461e"></a>[CHG-f20aac91461e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f20aac91461ec315ecb2096f9432ee57ec85ad93)<br>2026-10-20T20:51:51+05:00 | fix(ai): preserve independently reviewed option subsets after repair | BASE90 | `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-01f56336dc08"></a>[CHG-01f56336dc08](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/01f56336dc0899f67599139cf514bc2970795b60)<br>2026-10-20T19:50:00+05:00 | fix(ai): preserve conditional signature scope and reject empty recovery | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; ещё 2 |
| <a id="chg-665207f6d6a9"></a>[CHG-665207f6d6a9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/665207f6d6a983aef7fb7d9539f3521d875f36e9)<br>2026-10-20T19:23:24+05:00 | fix(web): avoid promising nonexistent generation checkpoints | BASE90 | `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-3667e29fc35e"></a>[CHG-3667e29fc35e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3667e29fc35e50fded24db6bccf533ce86240cd4)<br>2026-10-20T19:12:23+05:00 | fix(ai): bound complete course audits with sufficient execution time | BASE90 | `apps/api/app/core/celery_app.py`; `apps/api/app/modules/ai/job_service.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-dea939c0a507"></a>[CHG-dea939c0a507](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/dea939c0a5076454b834b30daea1612c40bbf504)<br>2026-10-20T18:37:00+05:00 | fix(ai): close PDF response scopes and preserve readable lesson headings | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; ещё 3 |
| <a id="chg-b1541a55b63f"></a>[CHG-b1541a55b63f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b1541a55b63f73502e9f7c4d577689dfbb3c66d5)<br>2026-10-20T17:38:12+05:00 | fix(ai): bind normative questions to complete source response contracts | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/operational_approval.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; ещё 2 |
| <a id="chg-237a9521ca96"></a>[CHG-237a9521ca96](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/237a9521ca9699c66b707dcd6c717bc438403088)<br>2026-10-20T16:48:42+05:00 | fix(ai): keep compound assessment stems neutral | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-c8ca2f827736"></a>[CHG-c8ca2f827736](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c8ca2f8277362e41eeaddb17de8f8f4e2bd59d45)<br>2026-10-20T16:38:39+05:00 | fix(ai): preserve normative scope and source-owned assessment contrasts | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; ещё 2 |
| <a id="chg-57c7822dac3e"></a>[CHG-57c7822dac3e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/57c7822dac3e68755bde784f9a8a9f4b45ea5785)<br>2026-10-20T15:58:56+05:00 | fix(web): identify saved partial generation as terminal result | BASE90 | `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-b49c11be8aee"></a>[CHG-b49c11be8aee](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b49c11be8aee32f3fbb8a9c3c55185574919a0ea)<br>2026-10-20T15:50:07+05:00 | fix(ai): audit constraint logic with bounded reasoning and scoped actions | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; ещё 2 |
| <a id="chg-fe4f6cf8220b"></a>[CHG-fe4f6cf8220b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/fe4f6cf8220bd8bd8726052df0fac1ad910bd803)<br>2026-10-20T15:02:32+05:00 | fix(ai): preserve prohibition scope and reject unproven capability errors | BASE90 | `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; ещё 1 |
| <a id="chg-8ff668196b8b"></a>[CHG-8ff668196b8b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8ff668196b8b97507b671e0eb0a9ee49ce35c496)<br>2026-10-20T14:17:43+05:00 | fix(ai): preserve normative qualifications and bounded repair budget | BASE90 | `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; ещё 1 |
| <a id="chg-0a9d8aa824c7"></a>[CHG-0a9d8aa824c7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0a9d8aa824c78422839017f7969389878cda0038)<br>2026-10-20T13:40:28+05:00 | fix(ai): admit source-owned assessment shapes before review | BASE90 | `apps/api/app/modules/ai/evidence_engine/operational_approval.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; ещё 1 |
| <a id="chg-6ca1e16feb54"></a>[CHG-6ca1e16feb54](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6ca1e16feb54c7a6d88bd6c0f9660d2b379b9dee)<br>2026-10-20T12:56:44+05:00 | fix(ai): recover invalid operational answer shapes before review | BASE90 | `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-eeb740af1764"></a>[CHG-eeb740af1764](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/eeb740af176445eca8728a8c6446360844355494)<br>2026-10-20T12:16:55+05:00 | fix(ai): preserve operational answer domains through independent review | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; ещё 1 |
| <a id="chg-0338f3b90728"></a>[CHG-0338f3b90728](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0338f3b907288b1ed098921489c56a07a5577d1e)<br>2026-10-20T11:34:41+05:00 | fix(ai): assess full source duties and control responsibilities | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/operational_control.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; ещё 1 |
| <a id="chg-959624145592"></a>[CHG-959624145592](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/959624145592e643e3a10069e0ec7753217c7f5b)<br>2026-10-20T10:29:37+05:00 | fix(ai): preserve scoped decisions and teaching source order | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/operational_approval.py`; `apps/api/app/modules/ai/evidence_engine/operational_steps.py`; ещё 4 |
| <a id="chg-5784e285dab2"></a>[CHG-5784e285dab2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5784e285dab24a72600c0db0e6f85fd95dc81593)<br>2026-10-20T09:46:38+05:00 | fix(ai): focus source-owned duties and retain governing context | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; ещё 2 |
| <a id="chg-d616ff9ee336"></a>[CHG-d616ff9ee336](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d616ff9ee336b18ecb8ba717f7d3dcffa0eeba8d)<br>2026-10-20T08:55:37+05:00 | fix(ai): account for every explicit source list child | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-fa363d609227"></a>[CHG-fa363d609227](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/fa363d6092274c7ab6946f8e3e0b939fd4d64376)<br>2026-10-20T08:32:00+05:00 | fix(ai): preserve original document structure and complete assessment targets | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; ещё 11 |
| <a id="chg-7ea58c268b8a"></a>[CHG-7ea58c268b8a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7ea58c268b8ac5d8303f635788f1c5af006d842f)<br>2026-10-20T06:45:40+05:00 | fix(ocr): corroborate scanned list boundaries and add private DEV transport | BASE90 | `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-c0fd90aa901e"></a>[CHG-c0fd90aa901e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c0fd90aa901e95e5cce2d19577cfc52e1c865349)<br>2026-10-19T21:03:57+05:00 | fix(ai): preserve operational scope and assessment alternatives | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/models.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; ещё 1 |
| <a id="chg-fb9a8343fc04"></a>[CHG-fb9a8343fc04](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/fb9a8343fc04d6ebc4e79c954ebc95c5aac7232a)<br>2026-10-19T20:31:31+05:00 | fix(ai): complete source rule coverage and preserve writing scope | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/operational_approval.py`; `apps/api/app/modules/ai/evidence_engine/operational_coverage.py`; ещё 8 |
| <a id="chg-cdb7a6cba2db"></a>[CHG-cdb7a6cba2db](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cdb7a6cba2db081b50e4294953d8db047134f44b)<br>2026-10-19T19:02:32+05:00 | fix(ai): preserve operational rule scope and explicit coverage | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/operational_steps.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; ещё 3 |
| <a id="chg-498769c35882"></a>[CHG-498769c35882](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/498769c35882a2ed09cd6774ef0450c2fc089d7c)<br>2026-10-19T17:44:38+05:00 | docs(qa): require clean original-document production acceptance after release | BASE90 | `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-7ae2a22ce87c"></a>[CHG-7ae2a22ce87c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7ae2a22ce87c1be58dd319565d6aa87ff707ff5e)<br>2026-10-19T17:42:09+05:00 | docs(ai): record adaptive assessment DEV results and remove stale quota copy | BASE90 | `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-7b536d07859e"></a>[CHG-7b536d07859e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7b536d07859e8f7745604945d66dfb9e5d1fd255)<br>2026-10-19T17:27:13+05:00 | fix(ai): bind regeneration worker transactions to tenant context | BASE90 | `apps/api/app/modules/ai/router.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-402986228aab"></a>[CHG-402986228aab](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/402986228aabee7408665df559f591c7a3ef565c)<br>2026-10-19T17:04:35+05:00 | fix(ai): normalize quiz identity before guarded regeneration | BASE90 | `apps/api/app/modules/ai/router.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-597ce7200306"></a>[CHG-597ce7200306](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/597ce7200306d75c397c5831c395ab0b77acd7de)<br>2026-10-19T16:54:30+05:00 | test(ai): assert reviewed regeneration delegation instead of legacy prompt count | BASE90 | `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-2c1228c917ac"></a>[CHG-2c1228c917ac](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2c1228c917ac543d508f3265cbccfe568e77cd74)<br>2026-10-19T16:47:41+05:00 | fix(ai): use adaptive reviewed tests in lesson regeneration | BASE90 | `apps/api/app/modules/ai/regeneration_assessment.py`; `apps/api/app/modules/ai/router.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-aa91160665b4"></a>[CHG-aa91160665b4](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/aa91160665b43ffdae486368d5eff40bd0e2ea60)<br>2026-10-19T16:27:08+05:00 | fix(ai): repair ambiguous assessment ranges with exact option feedback | BASE90 | `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-7081c95584a9"></a>[CHG-7081c95584a9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7081c95584a9f598f291cbf6354317e4e2b80882)<br>2026-10-19T16:03:27+05:00 | fix(ai): scope adaptive questions to complete source conditions | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; ещё 1 |
| <a id="chg-1552d6146c50"></a>[CHG-1552d6146c50](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1552d6146c502e52c7c1cac782aba0c0817993d8)<br>2026-10-19T15:09:59+05:00 | fix(ai): preserve numeric rules and audit source-sized assessment batches | BASE90 | `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; `apps/api/app/modules/ai/evidence_engine/quality.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; ещё 1 |
| <a id="chg-23dece3f8aa6"></a>[CHG-23dece3f8aa6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/23dece3f8aa686e180ba55d9bf08c7ac5d507840)<br>2026-10-19T14:34:05+05:00 | fix(ai): size source-grounded assessments by independent rule targets | BASE90 | `apps/api/app/modules/ai/converter_remote.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; ещё 6 |
| <a id="chg-8099de660657"></a>[CHG-8099de660657](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8099de6606578db158ae8c25d3e6c612d8765397)<br>2026-10-19T13:11:50+05:00 | docs(quality): satisfy journal release contract and record navigation proof | BASE90 | `docs/plans/2026-10-19_lombard-generation-quality.md` |
| <a id="chg-32e3afa2f3af"></a>[CHG-32e3afa2f3af](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/32e3afa2f3af51f55fbb47aabb6ccb17fdd4dac5)<br>2026-10-19T13:08:29+05:00 | fix(ai): preserve operational source rules and readable course review | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; ещё 3 |
| <a id="chg-c34007c6ddb5"></a>[CHG-c34007c6ddb5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c34007c6ddb5b3813c32fb6b8eb494d66e7c39d9)<br>2026-10-19T08:16:53+05:00 | feat(dev): integrate four reviewed runtime and staff improvements | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/reviewer.py`; ещё 1 |
| <a id="chg-46cecca6811a"></a>[CHG-46cecca6811a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/46cecca6811a5c6340b38fad409135e8a55fc2d4)<br>2026-10-18T18:19:46+05:00 | merge: validate loop-safe cabinet60 worker on preserved DEV | BASE90 | merge/path history |
| <a id="chg-ab9cb5d403b9"></a>[CHG-ab9cb5d403b9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ab9cb5d403b9ee723fd28d4df371479634b9f204)<br>2026-10-18T18:19:24+05:00 | fix(worker): isolate short-lived task loops from API connection pooling | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-af97f8b1ecd4"></a>[CHG-af97f8b1ecd4](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/af97f8b1ecd4e4ff28df0459289f3f9f92cc5b92)<br>2026-10-18T17:36:10+05:00 | fix(cabinet): consolidate reviewed workflow and course-quality repairs | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py`; ещё 1 |
| <a id="chg-8d8f39818e38"></a>[CHG-8d8f39818e38](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8d8f39818e3802a9ea7f06ec05055e0a192366c0)<br>2026-10-18T06:08:59+05:00 | fix(ai): reject unsupported temporal distractor assumptions | BASE90 | `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py` |
| <a id="chg-f82759267a72"></a>[CHG-f82759267a72](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f82759267a72082c178e9154d2acf25b00efbce4)<br>2026-10-18T05:50:48+05:00 | fix(ai): preserve explicit prohibitions in assessment selection | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py` |
| <a id="chg-e1f95b386ad7"></a>[CHG-e1f95b386ad7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e1f95b386ad74ce9fe790bd75417f5e198fb47a4)<br>2026-10-18T05:38:41+05:00 | fix(ai): separate saved assessment review drafts from active generation | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-65a4a76fff07"></a>[CHG-65a4a76fff07](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/65a4a76fff072576be356c76a34a0c067c6c468a)<br>2026-10-18T05:20:50+05:00 | fix(ai): preserve reviewed operational counterfactual questions | BASE90 | `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py` |
| <a id="chg-6caa02932855"></a>[CHG-6caa02932855](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6caa029328554db05c882f9294b74fa44c5441b3)<br>2026-10-18T05:04:17+05:00 | fix(ai): prioritize operational assessment targets and audit critical gaps | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py` |
| <a id="chg-61ae049c7b92"></a>[CHG-61ae049c7b92](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/61ae049c7b920ecc4488eb2500500108aa34fd27)<br>2026-10-16T17:01:43+05:00 | fix(ai): make evidence profile caps honor audited runtime settings | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-24cf9aef03b5"></a>[CHG-24cf9aef03b5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/24cf9aef03b592c8dfb52a2faacd1cea29d34519)<br>2026-10-16T16:52:58+05:00 | feat(admin): add audited hot runtime settings and scoped AI policies | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/reviewer.py`; ещё 1 |
| <a id="chg-c7d4cf3a6aea"></a>[CHG-c7d4cf3a6aea](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c7d4cf3a6aea8cfacc5edee9514358ccc8819e62)<br>2026-10-16T14:59:52+05:00 | fix(ai): give assignment reserve its own bounded response budget | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-a5e7e90b5ffb"></a>[CHG-a5e7e90b5ffb](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a5e7e90b5ffb64b36dcfc692ab0eefa359ea60e2)<br>2026-10-16T04:23:17+05:00 | fix(ai): scope managed evidence reasoning to document answers | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-18cc41e3a8f9"></a>[CHG-18cc41e3a8f9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/18cc41e3a8f9a72be85a0977e82bad11e484f6f3)<br>2026-10-15T12:22:55+05:00 | feat(ai): install dormant official Codex CLI reserve with manual control | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `infra/codex-reserve/.dockerignore`; `infra/codex-reserve/Dockerfile`; ещё 5 |
| <a id="chg-77f0b0651691"></a>[CHG-77f0b0651691](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/77f0b06516917426b0f5983787f803c9e4c575c4)<br>2026-10-15T08:26:37+05:00 | fix: preserve assignment fallback within bounded deadline | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-92a32fefec1f"></a>[CHG-92a32fefec1f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/92a32fefec1f9d6ac431d2c983f5d744e2fcf785)<br>2026-10-14T17:54:27+05:00 | feat(ai): persist private lesson dialogue with safe scoped recall | BASE90 | `apps/api/app/modules/ai/dialogue_models.py`; `apps/api/app/modules/ai/lesson_dialogue.py`; `apps/api/app/modules/ai/router.py`; ещё 1 |
| <a id="chg-3fe3c39acbd2"></a>[CHG-3fe3c39acbd2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3fe3c39acbd256d7e4fa65b91a0c22ce429c295f)<br>2026-10-14T11:32:12+05:00 | fix(ai): acknowledge valid marker-only lesson proposals | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-8a0677fc0830"></a>[CHG-8a0677fc0830](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8a0677fc08303ca7f1cc93d88e5161911d447f2b)<br>2026-10-14T10:57:36+05:00 | release: prepare 0.11.49 assistant dialogue and source downloads | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-5e400ac302de"></a>[CHG-5e400ac302de](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5e400ac302de6a45749ed158058759b333bfd103)<br>2026-10-14T10:46:24+05:00 | feat(ai): add correction source downloads and bounded dialogue history | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py` |
| <a id="chg-b06ee33cb4e8"></a>[CHG-b06ee33cb4e8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b06ee33cb4e882188e21f1a3a537fdab6cba910d)<br>2026-10-12T20:45:10+05:00 | fix: preserve PDF table facts and complete multiformat workflow usability | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/pdf_table_layout.py` |
| <a id="chg-97f4efd2834c"></a>[CHG-97f4efd2834c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/97f4efd2834c9d6bb0056f848b79cb7ecbf85816)<br>2026-10-12T13:47:49+05:00 | fix(ai): separate source capacity estimates and preserve table identity | BASE90 | `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/source_analysis.py` |
| <a id="chg-422588f01b88"></a>[CHG-422588f01b88](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/422588f01b8835f727d2f18228757d4e990e5f0c)<br>2026-10-12T12:59:31+05:00 | fix(ai): preserve operational sources and repair source-bound assessments | BASE90 | `apps/api/app/modules/ai/document_passport.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; ещё 4 |
| <a id="chg-c453658aa30b"></a>[CHG-c453658aa30b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c453658aa30b1826d9395f976c6355d3bc760de9)<br>2026-10-10T18:43:38+05:00 | fix(ai): bind postfix prohibition assessment to source-owned question | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py` |
| <a id="chg-d1bc925704c1"></a>[CHG-d1bc925704c1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d1bc925704c19d6a92e4b123bcaf404d157c37bf)<br>2026-10-10T17:44:51+05:00 | fix(ai): repair source-bound learner presentation | OTHER_REF | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; ещё 1 |
| <a id="chg-5f4b890b20ef"></a>[CHG-5f4b890b20ef](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5f4b890b20ef878edbc0a5d2ce5d72d7b642084e)<br>2026-10-10T17:44:51+05:00 | fix(ai): repair source-bound learner presentation | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; ещё 1 |
| <a id="chg-d41d8c423289"></a>[CHG-d41d8c423289](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d41d8c4232894aa4178008bd1a837dc9e3ccb4cf)<br>2026-10-06T07:17:51+05:00 | fix(workbench): align correction provenance with generated facts | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/engine.py` |
| <a id="chg-e9509fdaf427"></a>[CHG-e9509fdaf427](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e9509fdaf427c32280d480db505f6f0876a4857c)<br>2026-10-05T09:06:30+05:00 | fix(ai): guard assessment answer-length shortcuts and localize document workbench | BASE90 | `apps/api/app/modules/ai/evidence_engine/adapters.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; ещё 3 |
| <a id="chg-b7478d3b4320"></a>[CHG-b7478d3b4320](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b7478d3b4320cafe09f0bce4e28fce7cf06b701c)<br>2026-10-04T14:13:41+05:00 | feat(workbench): add human-confirmed document draft plans | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-301564b76a61"></a>[CHG-301564b76a61](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/301564b76a61e546b4a8036cd71c5048024efe72)<br>2026-10-04T09:05:19+05:00 | feat(workbench): add bounded free-text assignment interpretation | BASE90 | `apps/api/app/modules/ai/budget.py` |
### Git 2026-09

| ID / дата | Изменение | Состояние исходников | Основные файлы |
|---|---|---|---|
| <a id="chg-c5c8d21677ad"></a>[CHG-c5c8d21677ad](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c5c8d21677adad0919044c98fda3c643dcd40a8b)<br>2026-09-29T21:25:10+05:00 | fix(ai): enforce tenant-aware provider routing | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-2d68b4d52a43"></a>[CHG-2d68b4d52a43](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2d68b4d52a43b1233dd2579376d6ea6165bc77ee)<br>2026-09-28T11:35:21+05:00 | feat(source): add actuality review workflow | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-66576b1a4ab3"></a>[CHG-66576b1a4ab3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/66576b1a4ab33f201956aae0e3798aed26d0023b)<br>2026-09-26T10:48:53+05:00 | fix(ai): classify exact assessment claims | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py` |
| <a id="chg-546ca47a7da2"></a>[CHG-546ca47a7da2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/546ca47a7da213e7db2b00831be8a0680aa29796)<br>2026-09-26T09:37:15+05:00 | fix(ai): close corporate stage one acceptance gaps | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py` |
| <a id="chg-9e2f039f0d44"></a>[CHG-9e2f039f0d44](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9e2f039f0d44f61e975ed2d7eba3093468a215ee)<br>2026-09-25T14:23:19+05:00 | fix(ai): preserve valid courses after bounded omissions | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_coverage.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py` |
| <a id="chg-86714a3ff2f1"></a>[CHG-86714a3ff2f1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/86714a3ff2f1245e6836ac51fbb3118aa36afa0a)<br>2026-09-25T11:55:50+05:00 | refactor(ai): retire legacy assessment engine | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/assessment_audit.py`; `apps/api/app/modules/ai/assessment_completion.py`; ещё 4 |
| <a id="chg-ed6650857d97"></a>[CHG-ed6650857d97](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ed6650857d9746d291c0d1f70d371d75fe82866e)<br>2026-09-23T16:57:10+05:00 | fix(ai): diversify tabular lessons and assessments | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py` |
| <a id="chg-cdb8977c5298"></a>[CHG-cdb8977c5298](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cdb8977c5298265ef5e03cff27d431dfc481f350)<br>2026-09-23T16:17:06+05:00 | fix(ai): make evidence v2 the sole course generator | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; `apps/api/app/modules/ai/generation_engine.py`; ещё 4 |
| <a id="chg-7e346cf4f213"></a>[CHG-7e346cf4f213](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7e346cf4f2135d04faa5f614cc9a9dee7dbea689)<br>2026-09-23T13:59:04+05:00 | Expand source-owned course quality corpus | BASE90 | `apps/api/app/modules/ai/evidence_engine/provider_engine.py` |
| <a id="chg-d91a1474a310"></a>[CHG-d91a1474a310](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d91a1474a310f1eb16a31b86e8b638ea8ab19733)<br>2026-09-23T12:55:05+05:00 | Improve source-bound course and assessment quality | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/models.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py` |
| <a id="chg-8e051fde6c4a"></a>[CHG-8e051fde6c4a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8e051fde6c4ae1b3df0d7b5beb26adafaf6f8fa4)<br>2026-09-23T11:49:53+05:00 | test(ai): validate backward course quality with local GLM | BASE90 | `apps/api/app/modules/ai/document_passport.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; ещё 2 |
| <a id="chg-6ec5e6157a85"></a>[CHG-6ec5e6157a85](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6ec5e6157a85d34be8ccaf1fe16546f5f00fa9ea)<br>2026-09-23T09:43:35+05:00 | test(ai): add backward course-quality corpus and source density fixes | BASE90 | `apps/api/app/modules/ai/document_passport.py`; `apps/api/app/modules/ai/evidence_engine/application.py` |
| <a id="chg-7a69d405718d"></a>[CHG-7a69d405718d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7a69d405718da5d0b6e74b5fc599cd83ddab18da)<br>2026-09-22T23:08:45+05:00 | release: improve tenant workflows and assessment quality | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-6dfaaf6ebc64"></a>[CHG-6dfaaf6ebc64](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6dfaaf6ebc64c16b81f9a5b2831e530e4dbaab6d)<br>2026-09-22T15:19:49+05:00 | release: improve course quality and privileged quiz preview | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/structure_quality.py`; ещё 1 |
| <a id="chg-657946c7b3ec"></a>[CHG-657946c7b3ec](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/657946c7b3ec4b97034c38ecc1708ed354e2b814)<br>2026-09-19T21:02:52+05:00 | fix(ai): bound lesson assessment quality | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/assessment_coverage.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py` |
| <a id="chg-3e2e21d3a212"></a>[CHG-3e2e21d3a212](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3e2e21d3a212ec786f74422f2fba331b6cf0b90b)<br>2026-09-19T17:47:04+05:00 | fix(ai): satisfy strict assessment typing | BASE90 | `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/semantic_assessment.py` |
| <a id="chg-098b622e75b9"></a>[CHG-098b622e75b9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/098b622e75b9a24f4423d3d98c280f84434ab15f)<br>2026-09-19T17:40:24+05:00 | feat(ai): close source-owned assessment quality loop | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; ещё 3 |
| <a id="chg-7661aba31613"></a>[CHG-7661aba31613](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7661aba31613c1d64fcc8f5a05ca4abc6f573efa)<br>2026-09-19T13:19:55+05:00 | feat(ai): release grounded assessments 0.7.3 | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/assessment_axes.py`; `apps/api/app/modules/ai/evidence_engine/assessment_coverage.py`; ещё 9 |
| <a id="chg-46fccaec609f"></a>[CHG-46fccaec609f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/46fccaec609fec852d4f384ea3ae8ed58fb6d3f2)<br>2026-09-18T10:43:39+05:00 | fix(ai): keep evidence courses proportional and grounded | BASE90 | `apps/api/app/modules/ai/document_passport.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; ещё 5 |
| <a id="chg-21a26a8d46c0"></a>[CHG-21a26a8d46c0](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/21a26a8d46c01f2150cd9cc97a0aa74ae27c16de)<br>2026-09-17T19:34:33+05:00 | fix(ci): enforce Python quality tooling for hierarchy release | BASE90 | `apps/api/app/modules/ai/audience_advisor.py` |
| <a id="chg-998a588c12ba"></a>[CHG-998a588c12ba](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/998a588c12ba40a4ed583d4144155ac4286c0f75)<br>2026-09-17T18:27:47+05:00 | feat: project hierarchy through training records | BASE90 | `apps/api/app/modules/ai/audience_advisor.py` |
| <a id="chg-96dc96ad06c3"></a>[CHG-96dc96ad06c3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/96dc96ad06c337064f6aad7e93c2975cd1f67d7a)<br>2026-09-17T18:22:40+05:00 | feat: apply organization hierarchy to audience and qualifications | BASE90 | `apps/api/app/modules/ai/audience_advisor.py` |
| <a id="chg-371d86e6a094"></a>[CHG-371d86e6a094](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/371d86e6a094d114a83f9922dd3f3f9602736b9a)<br>2026-09-16T12:12:39+05:00 | fix(ai): preserve plain-text course structure | BASE90 | `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/engine.py` |
| <a id="chg-015d766746dc"></a>[CHG-015d766746dc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/015d766746dc8d7469af1543e6338ff95e2430f8)<br>2026-09-16T11:04:47+05:00 | fix(ai): harden automatic course recovery | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-6b1c58b66d9c"></a>[CHG-6b1c58b66d9c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6b1c58b66d9c2dd130582b88bef6d5475bf02428)<br>2026-09-16T10:12:11+05:00 | fix(ai): recover useful course structure and quizzes | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-5cf0a8204190"></a>[CHG-5cf0a8204190](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5cf0a820419022c03a41284951ee18b2dd984298)<br>2026-09-16T08:46:27+05:00 | fix(ai): harden synthetic evidence journey | BASE90 | `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; `apps/api/app/modules/ai/evidence_engine/quality.py` |
| <a id="chg-90d65615b877"></a>[CHG-90d65615b877](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/90d65615b8776b6dd2bce6ce7d7a52a06700b8c8)<br>2026-09-15T13:53:17+05:00 | fix(ai): cover marketplace noun comparisons | BASE90 | `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-7d0606370f22"></a>[CHG-7d0606370f22](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7d0606370f223579a149c9eb23f94eb9aeb58c47)<br>2026-09-15T13:21:34+05:00 | fix(ai): enforce evidence v2 quality gate | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; ещё 3 |
| <a id="chg-68e7b1454556"></a>[CHG-68e7b1454556](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/68e7b1454556c84bcd2dc8a202507fd96c366a58)<br>2026-09-15T11:36:52+05:00 | fix(ai): reject ambiguous assessment choices | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-7f8f1098d544"></a>[CHG-7f8f1098d544](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7f8f1098d5440d352ca97bc881e00407535470e1)<br>2026-09-15T09:08:29+05:00 | fix(ci): remove obsolete mypy suppression | BASE90 | `apps/api/app/modules/ai/job_service.py` |
| <a id="chg-baa8a919afc0"></a>[CHG-baa8a919afc0](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/baa8a919afc0e31666c87a8cbc1a882230b23526)<br>2026-09-15T09:01:26+05:00 | feat(ai): release evidence-first course generation v2 | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/evidence_engine/application.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; ещё 17 |
| <a id="chg-6eff95aa9dd7"></a>[CHG-6eff95aa9dd7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6eff95aa9dd78812c9dfbae7efee6e5c1f1a81cb)<br>2026-09-15T00:00:30+05:00 | experiment: define V2 publishability gate | BASE90 | `apps/api/app/modules/ai/evidence_engine/__init__.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; `apps/api/app/modules/ai/evidence_engine/provider_engine.py`; ещё 3 |
| <a id="chg-73f1f3abe185"></a>[CHG-73f1f3abe185](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/73f1f3abe1859a11082ff1723e6432e115688f33)<br>2026-09-14T22:56:56+05:00 | experiment: add provider-backed V2 simulation | BASE90 | `apps/api/app/modules/ai/evidence_engine/__init__.py`; `apps/api/app/modules/ai/evidence_engine/adapters.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; ещё 4 |
| <a id="chg-e2e882f59056"></a>[CHG-e2e882f59056](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e2e882f59056cd3645c3f424067739311f923375)<br>2026-09-14T21:57:20+05:00 | experiment: add evidence-first course engine v2 | BASE90 | `apps/api/app/modules/ai/evidence_engine/__init__.py`; `apps/api/app/modules/ai/evidence_engine/adapters.py`; `apps/api/app/modules/ai/evidence_engine/engine.py`; ещё 1 |
| <a id="chg-e089324100ed"></a>[CHG-e089324100ed](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e089324100ed531f88094ad42d23772146d650da)<br>2026-09-14T17:40:30+05:00 | fix(ai): keep generated questions within lesson scope | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-bfc30307a1fc"></a>[CHG-bfc30307a1fc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/bfc30307a1fcc1713d4fd270aad34f8da525d361)<br>2026-09-14T15:58:37+05:00 | fix(ai): bind comparison courses to entity scope | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/assessment_audit.py`; `apps/api/app/modules/ai/direct_source.py`; ещё 2 |
| <a id="chg-9ae9656ec031"></a>[CHG-9ae9656ec031](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9ae9656ec031de01db40bb8651ec9bd7c0718883)<br>2026-09-14T13:02:40+05:00 | fix: bind generated course facts to source rows | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/assessment_audit.py`; `apps/api/app/modules/ai/assessment_completion.py`; ещё 3 |
| <a id="chg-a09ebed1d9e8"></a>[CHG-a09ebed1d9e8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a09ebed1d9e856346e41d37ca8c324c91dd5119a)<br>2026-09-14T10:47:31+05:00 | fix(ai): audit assessments blindly and complete uncovered topics once | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/assessment_audit.py`; `apps/api/app/modules/ai/assessment_completion.py`; ещё 4 |
| <a id="chg-4a3914fa7b25"></a>[CHG-4a3914fa7b25](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4a3914fa7b25423c7abf17c3fec3d11843f674a6)<br>2026-09-14T07:40:45+05:00 | fix(ai): improve source-grounded generation and explicit draft quality in 0.5.42 | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/lesson_quality.py`; ещё 4 |
| <a id="chg-ae81b12a845e"></a>[CHG-ae81b12a845e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ae81b12a845e21845bf505a6257e4f1f99d84cdb)<br>2026-09-14T05:57:02+05:00 | fix(ai): resume after provider exhaustion | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-30df7307aad3"></a>[CHG-30df7307aad3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/30df7307aad3cbbe903ce1ea008a3c71448bafa9)<br>2026-09-14T05:24:45+05:00 | fix(ai): retain grounded lesson content | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-55c34fb5cfb8"></a>[CHG-55c34fb5cfb8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/55c34fb5cfb82d84b34b2e3523a5a424f8ea91cd)<br>2026-09-14T04:44:33+05:00 | fix(ai): compact verbose source summaries | BASE90 | `apps/api/app/modules/ai/source_topic_map.py` |
| <a id="chg-fc5d9eb88665"></a>[CHG-fc5d9eb88665](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/fc5d9eb886651a526570b2aba6f3a639c800b6f1)<br>2026-09-14T04:30:21+05:00 | fix(ai): bound source maps by size | BASE90 | `apps/api/app/modules/ai/source_topic_map.py` |
| <a id="chg-7b6259a6405c"></a>[CHG-7b6259a6405c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7b6259a6405cd4bcf16d203d4508858bc304a92b)<br>2026-09-14T04:03:23+05:00 | fix(ai): retry transient provider connections | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-d60eadd7b976"></a>[CHG-d60eadd7b976](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d60eadd7b9769ad02afe022f9a61f05776da005a)<br>2026-09-14T03:31:45+05:00 | fix(ai): align saved course with accepted lessons | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-610212ada74e"></a>[CHG-610212ada74e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/610212ada74e7d0774d16efb43941f800cdc5252)<br>2026-09-14T02:43:16+05:00 | fix(ai): preserve checkpoint identity after omissions | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/generation_checkpoint.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 1 |
| <a id="chg-b0a428cbd223"></a>[CHG-b0a428cbd223](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b0a428cbd223356935f12359fbfe237731f351a7)<br>2026-09-14T01:58:02+05:00 | fix(ai): rebudget grounded source on quality retry | BASE90 | `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-f3f888fbdba1"></a>[CHG-f3f888fbdba1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f3f888fbdba1338d347be8a3cc7d539562a277d1)<br>2026-09-14T01:35:44+05:00 | fix(ai): accept detailed source topic maps | BASE90 | `apps/api/app/modules/ai/source_topic_map.py` |
| <a id="chg-dd4e26576844"></a>[CHG-dd4e26576844](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/dd4e265768442f43ac157b6b89dad6ab3528c529)<br>2026-09-14T01:10:33+05:00 | fix(ai): fit oversized OCR source excerpts | BASE90 | `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-c041e5ed0e7a"></a>[CHG-c041e5ed0e7a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c041e5ed0e7a0cce34dbafc561b770564491bbf3)<br>2026-09-14T00:38:18+05:00 | fix(ai): omit exhausted lessons without padding | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-4a78d699b52a"></a>[CHG-4a78d699b52a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4a78d699b52a2e29a3d22c3780018b3ac1cbd29e)<br>2026-09-14T00:03:04+05:00 | fix(ai): trust approved lesson title heading | BASE90 | `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-8821bd3e4563"></a>[CHG-8821bd3e4563](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8821bd3e4563437623bbc42047d1188bdbce752b)<br>2026-09-13T23:18:02+05:00 | fix(ai): preserve multi-source language admission | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-341577578612"></a>[CHG-341577578612](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/341577578612fa0d082df89aea2881e0f79dda8a)<br>2026-09-13T23:11:08+05:00 | fix(ai): queue large sources without duplicate conversion | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/source_analysis.py` |
| <a id="chg-00fd0d9b8e31"></a>[CHG-00fd0d9b8e31](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/00fd0d9b8e316585da2fafc72eeed622b15c6d1b)<br>2026-09-13T20:09:31+05:00 | fix(ai): recognize flattened worksheet assessments | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-ae716dddacd5"></a>[CHG-ae716dddacd5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ae716dddacd52a192c2e849fcfaa086a91d9959d)<br>2026-09-13T19:35:27+05:00 | fix(ai): drop invalid structured questions without retries | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-3c5dae7779f1"></a>[CHG-3c5dae7779f1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3c5dae7779f1893175a763761327b0fdfac79429)<br>2026-09-13T19:14:25+05:00 | fix(ai): reject contextless structured questions | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-af8e48e34b17"></a>[CHG-af8e48e34b17](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/af8e48e34b17297c98c66cd432f8a86778900505)<br>2026-09-13T18:56:08+05:00 | fix(ai): keep course when a lesson has no valid quiz | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-5010879f4fa9"></a>[CHG-5010879f4fa9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5010879f4fa9cf95b274fd528fce93b625d255f8)<br>2026-09-13T18:35:00+05:00 | fix(ai): drop weak questions without quota padding | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-e811cce43339"></a>[CHG-e811cce43339](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e811cce43339e62caa147e62c1bd061d28328096)<br>2026-09-13T17:43:46+05:00 | fix(ai): drop qualified assessment paraphrases | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-d7f313efa4e9"></a>[CHG-d7f313efa4e9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d7f313efa4e9f048f1fee85bf43b0cacd880a327)<br>2026-09-13T17:12:13+05:00 | fix(ai): drop cross-row assessment paraphrases | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-6dfc61106361"></a>[CHG-6dfc61106361](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6dfc61106361a01af38d27f07d801d24816ebf07)<br>2026-09-13T16:21:50+05:00 | fix(ai): prefer unique assessment facts | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-cabea07799c9"></a>[CHG-cabea07799c9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cabea07799c927e7f61042a3e67e4f6c31fa1a26)<br>2026-09-13T15:31:46+05:00 | fix(ai): prefer question quality over padding | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-741f17d6096e"></a>[CHG-741f17d6096e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/741f17d6096ee8546be34a8d496b8c8f07444f3e)<br>2026-09-13T14:25:10+05:00 | fix: make document embeddings resilient | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/documents/operations.py` |
| <a id="chg-6f84a3865d89"></a>[CHG-6f84a3865d89](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6f84a3865d89c397959664553822274f486b1240)<br>2026-09-13T13:02:45+05:00 | fix(ai): ground spreadsheet assessments and show indexing progress | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-954863eed86e"></a>[CHG-954863eed86e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/954863eed86ed315c65486a156559a9530937121)<br>2026-09-13T11:07:07+05:00 | fix(ci): preserve Python quality baseline | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-a6d7c86dcd40"></a>[CHG-a6d7c86dcd40](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a6d7c86dcd40d5277c7f2161aa02ad70b9c0c4a3)<br>2026-09-13T11:02:41+05:00 | fix(ai): revalidate resumed assessments | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-76c51c99fd5c"></a>[CHG-76c51c99fd5c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/76c51c99fd5c695ae18181885f2dfbcf085729ab)<br>2026-09-13T08:59:40+05:00 | fix(ai): keep structured assessments deterministic | BASE90 | `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-1283f2fa0f35"></a>[CHG-1283f2fa0f35](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1283f2fa0f350b9f904ce3ed3a2aa69b5e059fd9)<br>2026-09-13T08:22:45+05:00 | fix(ai): harden generated course assessment quality | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-766dd3846354"></a>[CHG-766dd3846354](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/766dd3846354435dcd44077256315ce636cd805a)<br>2026-09-12T22:15:22+05:00 | fix(ai): harden large workbook embeddings | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-7ddecd886a75"></a>[CHG-7ddecd886a75](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7ddecd886a7554d78d7a4579fefd2e94138deed5)<br>2026-09-12T21:03:24+05:00 | fix(ai): reject low-quality generated questions | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-81fcc979d81f"></a>[CHG-81fcc979d81f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/81fcc979d81f6b3d9b798a3fdaf11472830b89fc)<br>2026-09-12T18:00:57+05:00 | fix(ai): route Qwen fallback privately | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-040335520946"></a>[CHG-040335520946](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0403355209468ce123e9ff7c0c2cff8759ef5757)<br>2026-09-12T15:42:43+05:00 | fix(ai): tolerate legacy job projections | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-63ed5fd82945"></a>[CHG-63ed5fd82945](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/63ed5fd829459abae19705ba3338bfc946e030f5)<br>2026-09-12T15:38:38+05:00 | feat(ai): report exact generation progress | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 3 |
| <a id="chg-817205c72b05"></a>[CHG-817205c72b05](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/817205c72b0520c8a6e6e1fde4e5ebd6eed30972)<br>2026-09-12T13:43:11+05:00 | fix(ai): preserve wide spreadsheet course structure | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-b322fa9c212b"></a>[CHG-b322fa9c212b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b322fa9c212bdbb8912e0b60f2d77d26bccab4fe)<br>2026-09-12T10:49:16+05:00 | fix(ai): enforce document-scoped source roles | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/document_passport.py` |
| <a id="chg-59f0a2c82a9d"></a>[CHG-59f0a2c82a9d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/59f0a2c82a9dbe932c77c7f7993de3b174c65ad6)<br>2026-09-12T04:41:23+05:00 | fix(ai): generate grounded adaptive spreadsheet courses | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-5450b92c7376"></a>[CHG-5450b92c7376](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5450b92c73767fec24db780175970864ac114247)<br>2026-09-12T03:39:40+05:00 | fix(ai): guide grounded lesson repair | BASE90 | `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-762fb4505113"></a>[CHG-762fb4505113](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/762fb4505113a25d2cbe04d5777a697f79fffe66)<br>2026-09-12T03:22:37+05:00 | fix(ai): validate emphasized sales commands | BASE90 | `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-939def24b97c"></a>[CHG-939def24b97c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/939def24b97ce78c178bc30220854b908610a249)<br>2026-09-12T03:16:59+05:00 | fix(ai): detect markdown sales commands | BASE90 | `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-eb83eec2774f"></a>[CHG-eb83eec2774f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/eb83eec2774fce62ac3149a5b7fc25d79a44d93f)<br>2026-09-12T03:11:35+05:00 | fix(ai): distinguish sales commands from offer terms | BASE90 | `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-5abb020ad59f"></a>[CHG-5abb020ad59f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5abb020ad59f0df18b0550e3be546d4dc78fee8b)<br>2026-09-12T03:01:22+05:00 | fix(ai): block direct unstated sales recommendations | BASE90 | `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-887f45c04f41"></a>[CHG-887f45c04f41](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/887f45c04f41423488bd9ad4754e11fb34dc2240)<br>2026-09-12T02:53:20+05:00 | fix(ai): reject unstated sales advice in lessons | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-27b2b3a2607a"></a>[CHG-27b2b3a2607a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/27b2b3a2607a23adf0f6e5939e8884b25aca6c83)<br>2026-09-12T02:46:36+05:00 | fix(ai): retry grounded lesson quality repair | BASE90 | `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-0316f2f152ba"></a>[CHG-0316f2f152ba](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0316f2f152babfad2bfaeb958ef870d4a92b9105)<br>2026-09-12T02:31:17+05:00 | fix(ai): preserve lesson-relevant assessment facts | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-0d46901b875d"></a>[CHG-0d46901b875d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0d46901b875d7a20a1f13dfa5d4905b317446843)<br>2026-09-12T02:15:22+05:00 | fix(ai): exhaust table facts before model fallback | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-12a264e334e1"></a>[CHG-12a264e334e1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/12a264e334e15fd693f837cbd1d54bd3e3f0b536)<br>2026-09-12T01:56:24+05:00 | fix(ai): cover common relationship grammar | BASE90 | `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-ddf35bf25015"></a>[CHG-ddf35bf25015](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ddf35bf250154ae70d4c71d22179b7bfdc192b09)<br>2026-09-12T01:49:24+05:00 | fix(ai): preserve linked claims and dotted evidence | BASE90 | `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-44c0238749d3"></a>[CHG-44c0238749d3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/44c0238749d36d66c8366b57dc64420710685d69)<br>2026-09-12T01:41:28+05:00 | fix(ai): bind source claims to exact operators | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-68e04d1ff093"></a>[CHG-68e04d1ff093](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/68e04d1ff093183ddc836a886b751839097ff1c5)<br>2026-09-12T01:33:16+05:00 | fix(ai): preserve relationship direction in quality gate | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-22612a9ef1be"></a>[CHG-22612a9ef1be](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/22612a9ef1be5cd7bab4a9f2f743f5264237809d)<br>2026-09-12T01:25:55+05:00 | fix(ai): bind course evidence to stable lesson identity | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-7ee394decfd9"></a>[CHG-7ee394decfd9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7ee394decfd99bf9b8b098ad871e3a28dfefe218)<br>2026-09-12T01:11:18+05:00 | fix(ai): align acceptance with exact lesson evidence | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-1defea1f0f2b"></a>[CHG-1defea1f0f2b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1defea1f0f2b207c2169a8d8208686b0fa29a96f)<br>2026-09-12T00:56:55+05:00 | fix(ai): keep table scope and claims source-local | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-61753c64067a"></a>[CHG-61753c64067a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/61753c64067a4db19fb44badeec99d1816c8ff7f)<br>2026-09-12T00:48:38+05:00 | fix(ai): close structured-course acceptance gaps | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-d31e51f1f1f2"></a>[CHG-d31e51f1f1f2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d31e51f1f1f2f0929e0aefbed2ef42ba233b3e0c)<br>2026-09-12T00:40:27+05:00 | fix(ai): parse converted workbook tables reliably | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-54e1d9a545e9"></a>[CHG-54e1d9a545e9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/54e1d9a545e99e9d6ee541aeb2db37e49dc784e5)<br>2026-09-12T00:20:30+05:00 | fix(ai): validate vertical table courses end to end | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-e638c162629e"></a>[CHG-e638c162629e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e638c162629e413125f67eb32ff4a5b86170454a)<br>2026-09-11T23:58:05+05:00 | fix(ai): preserve repeated attributes by subject | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-d2110463fd20"></a>[CHG-d2110463fd20](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d2110463fd202aafeaf7060d2c006e6134b8ba53)<br>2026-09-11T23:44:00+05:00 | fix(ai): ground partial-table quiz alternatives | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-63312a48cc5d"></a>[CHG-63312a48cc5d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/63312a48cc5dd7bca325ad2f3961138b7e9e128d)<br>2026-09-11T23:26:08+05:00 | fix(ai): accept grounded style attributes | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-ec6f8573262d"></a>[CHG-ec6f8573262d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ec6f8573262d39dbc7c9318a3e3c75e0438e1525)<br>2026-09-11T23:11:45+05:00 | fix(ai): map indexed rows to lesson tables | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-20311ac1153c"></a>[CHG-20311ac1153c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/20311ac1153c0ee86012f540a4f86a14a07ea283)<br>2026-09-11T22:57:31+05:00 | fix(ai): keep table quizzes source-only in all profiles | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-a3d80d317898"></a>[CHG-a3d80d317898](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a3d80d317898e3efef8558b8fc4d4c739b62ceb5)<br>2026-09-11T22:41:44+05:00 | fix(ai): build grounded quizzes from structured tables | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-7c270b9baf03"></a>[CHG-7c270b9baf03](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7c270b9baf03467108f8f7c17800971dbba8e2dc)<br>2026-09-11T22:03:46+05:00 | fix(ai): align distractor gate with client failure pattern | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-4605c8aabf2a"></a>[CHG-4605c8aabf2a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4605c8aabf2a2916048aef0fee9185e4920e5a93)<br>2026-09-11T21:45:47+05:00 | fix(ai): reject generic action-only distractors | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-129b91aedd21"></a>[CHG-129b91aedd21](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/129b91aedd21d056ba64baf6e7e8ab4d077ad087)<br>2026-09-11T21:29:15+05:00 | fix(ai): prioritize lesson-specific source evidence | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-8498421c615b"></a>[CHG-8498421c615b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8498421c615bc5d3be34bd4e4d2306ef014c6fbd)<br>2026-09-11T21:09:16+05:00 | fix(ai): prevent repeated facts across course quizzes | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-56411472292f"></a>[CHG-56411472292f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/56411472292f7a01146ab6191032fd982a6fdaec)<br>2026-09-11T20:45:48+05:00 | fix(ai): ground course assessments in source evidence | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/lesson_quality.py` |
| <a id="chg-e987f8d74253"></a>[CHG-e987f8d74253](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e987f8d74253024c2f9991de96982ab4e9dea32e)<br>2026-09-11T20:16:50+05:00 | fix(ai): reject presentation-driven quiz questions | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-0920e4abebc0"></a>[CHG-0920e4abebc0](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0920e4abebc045fc0649ed5443d4a08fe148cff9)<br>2026-09-11T19:56:29+05:00 | fix(ai): reject supporting-sheet course drift | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-dc7f71190e53"></a>[CHG-dc7f71190e53](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/dc7f71190e53650ff1e851c1f02d5a28381293c6)<br>2026-09-11T19:30:47+05:00 | fix(ai): reject low-information answer variants | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-cbfcdc7c78dc"></a>[CHG-cbfcdc7c78dc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cbfcdc7c78dc1bc570eb1f009ec2643e25b02b4f)<br>2026-09-11T19:09:09+05:00 | fix(ai): canonicalize passport worksheet grounding | BASE90 | `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-1863091cc717"></a>[CHG-1863091cc717](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1863091cc71781924bf06a2933c5c56d538e571c)<br>2026-09-11T19:03:25+05:00 | fix(ai): ground lessons in primary source sections | BASE90 | `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-ad13dbed867f"></a>[CHG-ad13dbed867f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ad13dbed867f8b748f3db2b3082f18028f45a40f)<br>2026-09-11T18:50:11+05:00 | fix(ai): accept document passport section labels | BASE90 | `apps/api/app/modules/ai/direct_source.py` |
| <a id="chg-0f63e8da11b5"></a>[CHG-0f63e8da11b5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0f63e8da11b5a2622934dd6dbd3a09a136f818f9)<br>2026-09-11T18:11:44+05:00 | fix(ai): satisfy course quality release gate | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/document_passport.py`; `apps/api/app/modules/ai/ingestion.py`; ещё 1 |
| <a id="chg-358764aea776"></a>[CHG-358764aea776](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/358764aea776bb7399bfc3c0fce409ee29411b05)<br>2026-09-11T17:56:13+05:00 | feat(ai): add document passport quality gates | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/document_passport.py`; `apps/api/app/modules/ai/ingestion.py`; ещё 5 |
| <a id="chg-b3e396d7859c"></a>[CHG-b3e396d7859c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b3e396d7859cfb1990a4f9e0236119c09f89996e)<br>2026-09-11T11:55:04+05:00 | chore(ai): satisfy Python quality gate | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/tasks.py` |
| <a id="chg-3aaf8bf0a9e8"></a>[CHG-3aaf8bf0a9e8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3aaf8bf0a9e83ee526bfe9bb5af1b6792a26008a)<br>2026-09-11T11:48:40+05:00 | fix(ai): resume course generation after soft timeout | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/tasks.py` |
| <a id="chg-6cc3e5e5a4fe"></a>[CHG-6cc3e5e5a4fe](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6cc3e5e5a4fe7b5458517d23d6d51e0dc893c8f6)<br>2026-09-11T10:42:11+05:00 | fix(ai): preserve cancellation compatibility | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-c7fd68b02f3b"></a>[CHG-c7fd68b02f3b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c7fd68b02f3b7e9216ebc89b76dcd4960bff65c3)<br>2026-09-11T10:35:37+05:00 | fix(ai): satisfy release quality and save compatibility | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; ещё 1 |
| <a id="chg-e8a3f7ffeb89"></a>[CHG-e8a3f7ffeb89](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e8a3f7ffeb89190c1ad19fea0bcd8dfaae6f45cb)<br>2026-09-11T10:25:31+05:00 | feat(ai): make course generation adaptive and resumable (0.5.0) | BASE90 | `apps/api/app/models/ai_generation_checkpoint.py`; `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/assessment.py`; ещё 11 |
| <a id="chg-56f07a4bcbb9"></a>[CHG-56f07a4bcbb9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/56f07a4bcbb96a32542a5cadf5243c6f5ad4cb47)<br>2026-09-10T18:35:16+05:00 | fix(ai): bound large Excel topic maps (0.4.4) | BASE90 | `apps/api/app/modules/ai/source_topic_map.py` |
| <a id="chg-849b6a28cc91"></a>[CHG-849b6a28cc91](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/849b6a28cc9105f5d02cf5602b7bf6b53935f834)<br>2026-09-10T16:54:34+05:00 | fix(ai): ground quiz answers in exact lesson evidence (0.4.3) | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-cf719ec996dc"></a>[CHG-cf719ec996dc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cf719ec996dcb6389bdb12800924e0a0aae048fa)<br>2026-09-10T15:49:33+05:00 | fix(ai): release 0.4.2 resilient full-source Excel generation | BASE90 | `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 2 |
| <a id="chg-3c0519310d2c"></a>[CHG-3c0519310d2c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3c0519310d2c435de740eb5aad098b07bf012b1f)<br>2026-09-10T13:16:21+05:00 | fix(ai): bound one repair for overlong source map summaries | BASE90 | `apps/api/app/modules/ai/source_topic_map.py` |
| <a id="chg-808b768af806"></a>[CHG-808b768af806](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/808b768af806eac1c48b70435b3351dd8cddfa75)<br>2026-09-10T13:08:29+05:00 | fix(ai): deduplicate topic-map metadata for large Excel sources | BASE90 | `apps/api/app/modules/ai/source_topic_map.py` |
| <a id="chg-2c76e84235b3"></a>[CHG-2c76e84235b3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2c76e84235b3b5ce6af0d4a48be847443714bce0)<br>2026-09-10T12:07:42+05:00 | feat(ai): prepare 0.4.0 tenant providers and resilient course generation | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/direct_source.py`; `apps/api/app/modules/ai/ingestion.py`; ещё 6 |
| <a id="chg-7a130815cfc6"></a>[CHG-7a130815cfc6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7a130815cfc6c47d7846db66598639c424915274)<br>2026-09-07T14:02:11+05:00 | fix(ai): parse apply marker before public redaction | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-b753ce45f637"></a>[CHG-b753ce45f637](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b753ce45f63708a88b7dfe1c776e7993e59e31c6)<br>2026-09-07T12:55:23+05:00 | feat(admin): manage generation model routing | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-9b2fad9056e2"></a>[CHG-9b2fad9056e2](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9b2fad9056e2e6f64728b99a4c31a14bfb271d7d)<br>2026-09-07T12:00:39+05:00 | fix(ai): enforce owner-selected provider order | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-1de7ed7ec6fc"></a>[CHG-1de7ed7ec6fc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1de7ed7ec6fc9ec4a1cf411fc9d7218c75482914)<br>2026-09-07T10:50:38+05:00 | feat(ai): prepare owner-selected provider chain | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-e7beec59743a"></a>[CHG-e7beec59743a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e7beec59743a9690bb0762e3e098a701b09bd344)<br>2026-09-07T09:23:58+05:00 | fix(documents): persist shared indexing summaries | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-9d7c60248280"></a>[CHG-9d7c60248280](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9d7c60248280fb0b17cb124dd1c979d107b4d703)<br>2026-09-06T21:24:30+05:00 | fix(ai): make generation cancellation transactional | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 1 |
| <a id="chg-3442a2126165"></a>[CHG-3442a2126165](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3442a2126165c7db69414431cb6508c5d8bb34c6)<br>2026-09-05T18:01:22+05:00 | feat(learning): add deadline reporting and opt-in recurring reminders | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-8b6e7fb19a67"></a>[CHG-8b6e7fb19a67](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8b6e7fb19a6792078d7399b3f139ceef8256b4e2)<br>2026-09-05T09:41:53+05:00 | fix(ai): constrain tenant assistant disclosures | BASE90 | `apps/api/app/modules/ai/assistant_policy.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py` |
| <a id="chg-68e2c6083dda"></a>[CHG-68e2c6083dda](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/68e2c6083dda176ba3a46150a5db1f977963c5e0)<br>2026-09-03T12:50:52+05:00 | Harden course approval tenant workflow | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-131afcbcacbf"></a>[CHG-131afcbcacbf](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/131afcbcacbf7302a1a62d8cf0b8eb081581ea32)<br>2026-09-02T17:34:27+05:00 | fix(ops): bound recovery scheduler interval | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-115d7e23a71e"></a>[CHG-115d7e23a71e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/115d7e23a71e1728d3d6fc798832bf90b4a6e41d)<br>2026-09-02T17:21:31+05:00 | fix(ops): schedule learning recovery in release worker | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-30c02dcd1b96"></a>[CHG-30c02dcd1b96](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/30c02dcd1b96235eba98bcbf39a78025df79ee30)<br>2026-09-01T07:19:43+05:00 | feat(documents): expose YouTube source and provenance | BASE90 | `apps/api/app/modules/documents/schemas.py`; `apps/api/app/modules/documents/service.py` |
### Git 2026-08

| ID / дата | Изменение | Состояние исходников | Основные файлы |
|---|---|---|---|
| <a id="chg-d63bf52f46fb"></a>[CHG-d63bf52f46fb](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d63bf52f46fbf70687fced0f2b481df5ce49a4aa)<br>2026-08-31T22:31:29+05:00 | fix(ai): preserve course source references | BASE90 | `apps/api/app/modules/ai/writer.py` |
| <a id="chg-b76ce5dc5145"></a>[CHG-b76ce5dc5145](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b76ce5dc51450d1899cb569a9bbe0981ee15b5c8)<br>2026-08-31T22:05:28+05:00 | fix(ai): retry rejected focused assessments | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-7db785093a27"></a>[CHG-7db785093a27](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7db785093a2703e739d609162a5cbca221938ccc)<br>2026-08-31T21:37:29+05:00 | fix(ai): recover assessments from focused evidence | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-de817fb82ae7"></a>[CHG-de817fb82ae7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/de817fb82ae740d3273d5fbbba889e70434735ad)<br>2026-08-31T21:06:09+05:00 | fix(ai): recover questions across assessment retries | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-58e37f115e71"></a>[CHG-58e37f115e71](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/58e37f115e7174a01fb591c837a0dff328654c56)<br>2026-08-31T20:33:09+05:00 | fix(ai): recover valid assessment questions | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-dbdba7c4c4e8"></a>[CHG-dbdba7c4c4e8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/dbdba7c4c4e861a9775ad1e4ab495bb4bbe57ee0)<br>2026-08-31T20:04:31+05:00 | fix(ci): satisfy assessment release gates | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-8706febac6a9"></a>[CHG-8706febac6a9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8706febac6a9e26921afe84f18d16ef0e42c5d44)<br>2026-08-31T19:53:05+05:00 | feat(ai): require review for generated assessments | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-b741bce711c7"></a>[CHG-b741bce711c7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b741bce711c72df203c9e4994dcd584987efc189)<br>2026-08-31T12:38:52+05:00 | fix(youtube): reuse analyzed transcript | BASE90 | `docs/plans/2026-08-31_youtube-source-cache-course-regeneration-plan.md` |
| <a id="chg-88d327ed1aa4"></a>[CHG-88d327ed1aa4](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/88d327ed1aa43e3549d47cb27b3119d7e2680d67)<br>2026-08-31T00:35:10+05:00 | fix(ai): enforce generated course size budget | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; ещё 1 |
| <a id="chg-1cc8fb0fba5a"></a>[CHG-1cc8fb0fba5a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1cc8fb0fba5a392fa2339c6d862ac59e25ded3da)<br>2026-08-30T23:56:59+05:00 | fix(ai): tolerate partial job response fixtures | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-685247f7de85"></a>[CHG-685247f7de85](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/685247f7de85b352750a59ef0aebd00d2535a701)<br>2026-08-30T23:50:29+05:00 | fix(ai): restore active course generation | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py` |
| <a id="chg-9173d8f1fefc"></a>[CHG-9173d8f1fefc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9173d8f1fefcf1f2fb1ab67d446913a7322c7836)<br>2026-08-30T20:37:22+05:00 | fix(ci): align editor assistant release gates | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/question_preview.py` |
| <a id="chg-dce3affd0b40"></a>[CHG-dce3affd0b40](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/dce3affd0b40cd73856812309c559717571b45cc)<br>2026-08-30T20:29:12+05:00 | feat(quizzes): add methodologist question assistant preview | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/question_preview.py`; `docs/plans/2026-08-30-contextual-ai-editor-and-generation-quality-plan.md` |
| <a id="chg-42bc1e9dd171"></a>[CHG-42bc1e9dd171](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/42bc1e9dd171f960b3551cf015fe6ad306b7af2c)<br>2026-08-30T08:24:04+05:00 | fix(demo): return AI quota after admission failure | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-fbcd96f1ae2b"></a>[CHG-fbcd96f1ae2b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/fbcd96f1ae2b9f4473fbe9b65d42f9df1b1dc0e7)<br>2026-08-30T08:04:00+05:00 | fix(ai): preserve ORM identifier compatibility | BASE90 | `apps/api/app/modules/ai/job_service.py` |
| <a id="chg-e3ce6e4a776a"></a>[CHG-e3ce6e4a776a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e3ce6e4a776a9d7766b177e68e5fd5b189fa9030)<br>2026-08-30T07:58:20+05:00 | feat(ai): support tenant-specific admission slots | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-c525f0ec45df"></a>[CHG-c525f0ec45df](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c525f0ec45dfbfca35c883b6f5da9fcb5bcaf221)<br>2026-08-30T05:52:02+05:00 | fix(dev): isolate inline YouTube execution | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-285c8d888650"></a>[CHG-285c8d888650](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/285c8d888650a64142a169375dbac82a9bfdf975)<br>2026-08-30T05:13:35+05:00 | fix(dev): allow guarded eager task execution | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-d4788da5f7d5"></a>[CHG-d4788da5f7d5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d4788da5f7d567ab45c7a55e493760873ca872c1)<br>2026-08-30T04:34:16+05:00 | fix(ci): type multi-source generation boundaries | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py`; `apps/api/app/modules/ai/source_analysis.py` |
| <a id="chg-dc2199318bce"></a>[CHG-dc2199318bce](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/dc2199318bce3d5692cb0ac81bbb0091dacacf67)<br>2026-08-30T04:19:25+05:00 | feat(ai): add governed multi-source course creation | BASE90 | `apps/api/app/core/celery_app.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py`; ещё 2 |
| <a id="chg-a4438bc5eac8"></a>[CHG-a4438bc5eac8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a4438bc5eac8cccfb4b7f16650fba7fe0d86115c)<br>2026-08-29T09:34:10+05:00 | docs(product): plan YouTube course generation | BASE90 | `docs/plans/2026-08-29_youtube-course-generation-plan.md` |
| <a id="chg-b4cca57bded6"></a>[CHG-b4cca57bded6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b4cca57bded652c1c4b825c2cdcb6fff4ddb27a5)<br>2026-08-27T13:22:30+05:00 | fix(ai): satisfy context expansion quality gate | BASE90 | `apps/api/app/modules/ai/context_expansion.py` |
| <a id="chg-901df3658b13"></a>[CHG-901df3658b13](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/901df3658b13ae50d3ee1dc7de51779e05d63ef5)<br>2026-08-27T13:16:37+05:00 | fix(ai): deduplicate overlapping context windows | BASE90 | `apps/api/app/modules/ai/context_expansion.py` |
| <a id="chg-4de6358851dc"></a>[CHG-4de6358851dc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4de6358851dc22fadcb0a41320e4d52bad9c8069)<br>2026-08-27T12:51:50+05:00 | fix(ai): align document source revision with retrieval | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/documents/operations.py` |
| <a id="chg-b85688931aba"></a>[CHG-b85688931aba](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b85688931aba97040eb65ac37152fa3525a96830)<br>2026-08-27T10:18:15+05:00 | fix(ai): type provider response format mapping | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-bd35f7a77eaf"></a>[CHG-bd35f7a77eaf](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/bd35f7a77eaf37232df087e2e5b7aa9fade952f3)<br>2026-08-27T10:12:36+05:00 | feat(ai): prioritize DeepSeek with local Qwen fallbacks | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-57439672a6b5"></a>[CHG-57439672a6b5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/57439672a6b5c61e0a5ccafcdbf34736d27c76cf)<br>2026-08-26T12:21:38+05:00 | fix(documents): require OCR before embedding scanned PDFs | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/tasks.py`; `apps/api/app/modules/documents/operations.py` |
| <a id="chg-e533555dd993"></a>[CHG-e533555dd993](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e533555dd993f161ddbaae5959b6ebd1f4ca4454)<br>2026-08-25T16:15:40+05:00 | fix: verify text document embedding ids | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-39c0a45eff0f"></a>[CHG-39c0a45eff0f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/39c0a45eff0f43594474ea72a4af41cc1fc7f26e)<br>2026-08-24T19:34:23+05:00 | fix(api): offload document storage upload | BASE90 | `apps/api/app/modules/documents/router.py` |
| <a id="chg-d32c4262e2f4"></a>[CHG-d32c4262e2f4](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d32c4262e2f42d37832d83c5be2c80817c257f80)<br>2026-08-23T20:09:28+05:00 | fix(ai): align KB-RAG release contracts | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/context_expansion.py`; `apps/api/app/modules/ai/embedding_provenance.py`; ещё 10 |
| <a id="chg-0492fd72dc18"></a>[CHG-0492fd72dc18](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0492fd72dc18c760f91de7acc96cce14de72d9d1)<br>2026-08-23T19:41:00+05:00 | feat(ai): add hybrid KB-RAG lifecycle and release gates | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/context_expansion.py`; `apps/api/app/modules/ai/embedding_provenance.py`; ещё 10 |
| <a id="chg-758d41753830"></a>[CHG-758d41753830](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/758d41753830382db7473e46c171d477fa225897)<br>2026-08-20T21:07:53+05:00 | security: harden tenant runtime and release gates | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/converter_remote.py`; ещё 9 |
| <a id="chg-ca8b523e3d90"></a>[CHG-ca8b523e3d90](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ca8b523e3d90ddfa5596bfc6ffe5d260e557a596)<br>2026-08-20T16:17:09+05:00 | fix: exclude incomplete assessment evidence | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-0fbf57141d92"></a>[CHG-0fbf57141d92](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0fbf57141d92536a245f7c61d9462712ff2639c3)<br>2026-08-20T16:10:21+05:00 | fix: repair unanchored assessment questions | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-08f846605ffc"></a>[CHG-08f846605ffc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/08f846605ffc89b36948cfd5d90c642c135da77e)<br>2026-08-20T16:02:00+05:00 | fix: make grounded answers server-owned | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-ed4e71761b87"></a>[CHG-ed4e71761b87](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ed4e71761b870bcdba53d9eeffcc110d796f84c4)<br>2026-08-20T15:54:04+05:00 | fix: enforce structured assessment responses | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-3daef5a0b735"></a>[CHG-3daef5a0b735](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3daef5a0b7352c5096caabc1ec9ecda716fe42a6)<br>2026-08-20T15:38:49+05:00 | fix: make generated assessments reliably grounded | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-29aff6e76f6a"></a>[CHG-29aff6e76f6a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/29aff6e76f6af156367faefc40399c082f8991fb)<br>2026-08-20T15:14:53+05:00 | fix: harden tenant acceptance flows | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/assessment_schema.py` |
| <a id="chg-0a4c9a3b906c"></a>[CHG-0a4c9a3b906c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0a4c9a3b906c95a69cf09761ee085a712224e6ac)<br>2026-08-20T13:29:39+05:00 | fix(ai): create LLM usage rows with UUID | BASE90 | `apps/api/app/modules/ai/budget.py` |
| <a id="chg-98e17423897c"></a>[CHG-98e17423897c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/98e17423897ca54afc4e561e09727abdd9d65a7b)<br>2026-08-20T13:04:06+05:00 | fix(documents): add local DOCX and PDF conversion | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-282fcf02628b"></a>[CHG-282fcf02628b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/282fcf02628b428d36dbc4345a36f3a0e39994e6)<br>2026-08-20T10:39:06+05:00 | feat(staff): add adaptive organizational import | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-9c4d10e2b5cc"></a>[CHG-9c4d10e2b5cc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9c4d10e2b5ccb87502f29c5a5f9a4e21360e6098)<br>2026-08-13T14:17:01+05:00 | feat: add timed personal assignments and learner evidence | BASE90 | `apps/api/app/modules/ai/tasks.py` |
| <a id="chg-368116a278b5"></a>[CHG-368116a278b5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/368116a278b525726109d6d14ebbc987ac009ae3)<br>2026-08-12T06:04:54+05:00 | feat: guard duplicate documents and source reuse | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py`; ещё 2 |
| <a id="chg-002d9c0fce1c"></a>[CHG-002d9c0fce1c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/002d9c0fce1cd52fa089589d797ab29eefabba62)<br>2026-08-09T17:01:54+05:00 | feat: productionize learning access workflows | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-0406eafaac6c"></a>[CHG-0406eafaac6c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0406eafaac6cec48e8de3b89d9d008291d8ff135)<br>2026-08-09T14:20:00+05:00 | feat: deliver leads to CRM through durable outbox | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-7e601c43be85"></a>[CHG-7e601c43be85](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7e601c43be85ebf9f1955d116d57af057f702987)<br>2026-08-08T19:47:33+05:00 | Harden sessions and generation execution | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 2 |
| <a id="chg-021a3218176f"></a>[CHG-021a3218176f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/021a3218176f0c78346fca4e4ad16056a86c60f3)<br>2026-08-08T08:45:03+05:00 | Make quiz builder safer and clarify answer types | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-16af4ec2e830"></a>[CHG-16af4ec2e830](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/16af4ec2e83072601d4377a65a5d32020ca9ef53)<br>2026-08-07T10:33:43+05:00 | refactor AI job and frontend workflows | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-f959a2368d39"></a>[CHG-f959a2368d39](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f959a2368d3951a5f51731a8cf8063355afd1cdb)<br>2026-08-06T16:57:08+05:00 | fix(ai): persist generated lesson durations | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-e274757565d8"></a>[CHG-e274757565d8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e274757565d85e52f2b9d592a960e9638cae759e)<br>2026-08-06T16:31:42+05:00 | fix(ai): reserve architect finalization turns | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-c4a5eb8bf589"></a>[CHG-c4a5eb8bf589](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c4a5eb8bf58989eff4f4338272dc68941bd416bd)<br>2026-08-06T15:20:31+05:00 | Prevent overlapping AI course lessons | BASE90 | `apps/api/app/modules/ai/writer.py` |
| <a id="chg-93f90b4a2472"></a>[CHG-93f90b4a2472](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/93f90b4a24728974988ba8e6df1ac7d8a0d1fb4e)<br>2026-08-06T14:41:18+05:00 | Fix OCR course provenance chunk IDs | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/writer.py` |
| <a id="chg-ce6a7008bc63"></a>[CHG-ce6a7008bc63](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ce6a7008bc630cbca391a9136c642b20b41d7bc3)<br>2026-08-06T13:50:46+05:00 | fix: harden tenant demo and provider failover | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-929e2e8d4eba"></a>[CHG-929e2e8d4eba](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/929e2e8d4ebab103575f820d6a6c428d09e356dd)<br>2026-08-04T11:40:58+05:00 | feat(ai): add tenant-fair generation admission | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py` |
| <a id="chg-3364344c9ca8"></a>[CHG-3364344c9ca8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3364344c9ca8939e89d12ba3456c2084bfab9721)<br>2026-08-03T17:07:25+05:00 | feat(infra): isolate document and AI workloads | BASE90 | `apps/api/app/core/celery_app.py`; `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-c57178c5fa60"></a>[CHG-c57178c5fa60](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c57178c5fa60da599a0787632ca680622fdd53d8)<br>2026-08-03T15:04:02+05:00 | feat(documents): add hybrid MarkItDown conversion routing | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/documents/operations.py` |
| <a id="chg-43b0545cb417"></a>[CHG-43b0545cb417](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/43b0545cb417bea5da3bb12ee4b94e6ad8df9f51)<br>2026-08-03T12:58:41+05:00 | feat(evidence): harden invitations procedures and retention | BASE90 | `apps/api/app/core/celery_app.py`; `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/documents/cleanup.py`; ещё 2 |
### Git 2026-07

| ID / дата | Изменение | Состояние исходников | Основные файлы |
|---|---|---|---|
| <a id="chg-b9ed78efb0e6"></a>[CHG-b9ed78efb0e6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b9ed78efb0e6f7b34f04fa165a146c87978bae81)<br>2026-07-30T15:01:07+05:00 | fix(quizzes): localize generated test titles | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-4e8c3c24c157"></a>[CHG-4e8c3c24c157](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4e8c3c24c15704c15ceebd9d1e7047764080a781)<br>2026-07-30T14:11:35+05:00 | fix(ai): enforce complete generated assessments | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-d1c8b1c0bb0d"></a>[CHG-d1c8b1c0bb0d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d1c8b1c0bb0d33a519b5b734bdd02632ea406caf)<br>2026-07-30T13:59:08+05:00 | fix(ai): keep generated assessments reviewable | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-74e77c3b10a4"></a>[CHG-74e77c3b10a4](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/74e77c3b10a47e38348e4429d57b3990be979cb9)<br>2026-07-30T13:33:24+05:00 | feat(evidence): preserve course releases and quiz attempts | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/writer.py` |
| <a id="chg-2fe135c77e3e"></a>[CHG-2fe135c77e3e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2fe135c77e3e7c0669aa764371d36084471cea95)<br>2026-07-30T12:49:38+05:00 | fix(ai): recover from unsupported course outlines | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/writer.py` |
| <a id="chg-a082486ae952"></a>[CHG-a082486ae952](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a082486ae952e1fcaad88860df0ac974e97867ed)<br>2026-07-30T12:37:33+05:00 | fix(documents): return upload after tenant commit | BASE90 | `apps/api/app/modules/documents/router.py` |
| <a id="chg-c04a49bb8a15"></a>[CHG-c04a49bb8a15](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c04a49bb8a1524896349a784cca9d938a5b89515)<br>2026-07-30T12:03:29+05:00 | fix(documents): move OCR indexing to durable worker | BASE90 | `apps/api/app/modules/ai/converter_remote.py`; `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/documents/router.py`; ещё 1 |
| <a id="chg-f3df397c9a32"></a>[CHG-f3df397c9a32](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f3df397c9a326964b17d4d8aa9370ecbb5995547)<br>2026-07-29T18:26:32+05:00 | fix(reliability): harden async jobs and storage transactions | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/tasks.py` |
| <a id="chg-3418c0e2a1eb"></a>[CHG-3418c0e2a1eb](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3418c0e2a1eb4cc303b3acbee8d6c92f9a518fd6)<br>2026-07-28T15:29:52+05:00 | fix(ai): enforce audience advisory boundaries | BASE90 | `apps/api/app/modules/ai/audience_advisor.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-a1664fe29c8b"></a>[CHG-a1664fe29c8b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a1664fe29c8ba07ad939a18351e554bf05492db5)<br>2026-07-28T15:07:53+05:00 | fix(ai): harden audience advisor context and i18n | BASE90 | `apps/api/app/modules/ai/audience_advisor.py`; `apps/api/app/modules/ai/schemas.py` |
| <a id="chg-af8ab40c799b"></a>[CHG-af8ab40c799b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/af8ab40c799be3e3402c8a75f270e03a74afb8e0)<br>2026-07-28T14:29:36+05:00 | feat(ai): add read-only audience recommendations | BASE90 | `apps/api/app/modules/ai/audience_advisor.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py` |
| <a id="chg-89548c6f369b"></a>[CHG-89548c6f369b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/89548c6f369b9ef9b2ae1bf0f8a1624c1bfe23a8)<br>2026-07-28T08:43:24+05:00 | fix(documents): recover missing sources safely | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py`; `apps/api/app/modules/documents/operations.py` |
| <a id="chg-365c8b9e2298"></a>[CHG-365c8b9e2298](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/365c8b9e229860e17390f73266e36aa94f6af2d9)<br>2026-07-27T18:38:56+05:00 | feat(p1): harden role onboarding and async workflows | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py` |
| <a id="chg-955764e6a230"></a>[CHG-955764e6a230](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/955764e6a230384a17e6617f0f6c7f5d115330c6)<br>2026-07-25T11:40:46+05:00 | fix(worker): isolate async tasks and flag missing source blobs | BASE90 | `apps/api/app/modules/ai/tasks.py`; `apps/api/app/modules/documents/operations.py` |
| <a id="chg-9d08a9016c52"></a>[CHG-9d08a9016c52](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9d08a9016c526542a66d660df7ba64e2c663fae9)<br>2026-07-25T10:44:24+05:00 | feat(documents): complete durable source library rollout | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/source_analysis.py`; `apps/api/app/modules/ai/tasks.py`; ещё 5 |
| <a id="chg-b3a460875e52"></a>[CHG-b3a460875e52](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b3a460875e52fd5b3f76efa1adb779ed5fed5307)<br>2026-07-24T16:15:27+05:00 | fix(documents): preserve expand-compatible source rollout | BASE90 | `apps/api/app/modules/documents/router.py`; `apps/api/app/modules/documents/schemas.py`; `apps/api/app/modules/documents/service.py` |
| <a id="chg-0e56893baee3"></a>[CHG-0e56893baee3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0e56893baee3f173dbdc4157642cd6f7fadf2f2e)<br>2026-07-24T15:57:08+05:00 | feat(documents): expose paginated source catalog | BASE90 | `apps/api/app/modules/documents/router.py`; `apps/api/app/modules/documents/service.py` |
| <a id="chg-4641a1d255fc"></a>[CHG-4641a1d255fc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4641a1d255fc1e140b697e3767a6f7012d53a7e8)<br>2026-07-24T15:52:36+05:00 | feat(db): expand document source catalog metadata | BASE90 | `apps/api/app/modules/documents/schemas.py` |
| <a id="chg-d94ad205843d"></a>[CHG-d94ad205843d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d94ad205843df83aeb2f1a9b1a6acb084be71bf7)<br>2026-07-23T18:16:10+05:00 | secure and productionize Docling OCR | BASE90 | `apps/api/app/modules/ai/converter_remote.py`; `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-afab37a40e28"></a>[CHG-afab37a40e28](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/afab37a40e28724c4741704b47efff869b6a8d7a)<br>2026-07-23T17:49:05+05:00 | fix tenant gates and enable docling OCR | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-add2f6758fdf"></a>[CHG-add2f6758fdf](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/add2f6758fdfff7df2bf5759090aa09721459183)<br>2026-07-23T13:34:23+05:00 | fix learner progress and quiz copy | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-42c7c72bb048"></a>[CHG-42c7c72bb048](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/42c7c72bb048e6fd956dac47063e4aab8c2c350f)<br>2026-07-23T12:49:55+05:00 | ground methodologist assistant in course content | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-937c0697660b"></a>[CHG-937c0697660b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/937c0697660b6951cb1e73e9b46a370430b6c4fe)<br>2026-07-23T12:49:48+05:00 | add cohere embedding fallback | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-506c38bc54f7"></a>[CHG-506c38bc54f7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/506c38bc54f72be44da4012666fb8e0d4ef516a8)<br>2026-07-23T12:31:37+05:00 | handle voyage embedding rate limits | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-6b17948262fd"></a>[CHG-6b17948262fd](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6b17948262fdb26b88a3a2c9a7f4bfd3c41e1273)<br>2026-07-23T12:25:13+05:00 | refund failed ai generation quota | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-30d892947efe"></a>[CHG-30d892947efe](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/30d892947efec87dee5afc08eda0e0e808464968)<br>2026-07-23T12:21:40+05:00 | fix ai generation status encoding | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-6042aadc994e"></a>[CHG-6042aadc994e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6042aadc994e98aba522e4feb0cc636dca99064b)<br>2026-07-23T12:11:49+05:00 | prefer voyage for document embeddings | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-58b5fe57446a"></a>[CHG-58b5fe57446a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/58b5fe57446aeaf1e6ae20303c87cc01cc851690)<br>2026-07-23T12:08:00+05:00 | prefer deepseek for llm generation | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-1025089b09ca"></a>[CHG-1025089b09ca](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1025089b09ca076ffeb614c597a5eac926a7dbc0)<br>2026-07-23T12:05:20+05:00 | fix voyage embedding fallback dimensions | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-a829582cd407"></a>[CHG-a829582cd407](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a829582cd40770a142fc1ea96382acc1d5643980)<br>2026-07-22T10:54:23+05:00 | fix: flush websocket rejection frames | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-62095663dc76"></a>[CHG-62095663dc76](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/62095663dc762018ca9e9be4b2b43a60ce8ed4b7)<br>2026-07-22T10:29:24+05:00 | fix: deliver websocket authorization close codes | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-2a76e063e03d"></a>[CHG-2a76e063e03d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2a76e063e03d88c098eee98c006d1ad3aa3268d9)<br>2026-07-22T09:50:36+05:00 | fix: harden tenant auth role policy and release gates | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-564748add24a"></a>[CHG-564748add24a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/564748add24ab47ef5832ad17e29762488b40470)<br>2026-07-21T14:35:23+05:00 | feat(ai): govern course sources and harden release tests | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 6 |
| <a id="chg-4c994c31ee86"></a>[CHG-4c994c31ee86](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4c994c31ee861cbc1b3d18da46108c402d8d7926)<br>2026-07-21T09:59:00+05:00 | refactor(auth): canonicalize methodologist role | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-03b509e111ef"></a>[CHG-03b509e111ef](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/03b509e111efcd7388772bb8c025490d00937146)<br>2026-07-20T12:47:20+05:00 | fix(courses): enforce review publish and assignment boundary | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-407725e1460b"></a>[CHG-407725e1460b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/407725e1460be7f57c1b1d793ed04475e237e077)<br>2026-07-16T10:39:55+05:00 | feat(positions): complete job instruction course flow | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/documents/router.py`; `apps/api/app/modules/documents/schemas.py` |
| <a id="chg-55a926f79a71"></a>[CHG-55a926f79a71](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/55a926f79a7109924382800722f78255b4661698)<br>2026-07-14T18:23:43+05:00 | fix(worker): preserve SQLAlchemy model metadata | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-8df82e4cd61a"></a>[CHG-8df82e4cd61a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8df82e4cd61a38abfa27ad0f68eb75d3ba9ca489)<br>2026-07-14T13:40:24+05:00 | fix(infra): configure Celery Redis TLS verification | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-ca835917d0b6"></a>[CHG-ca835917d0b6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ca835917d0b649ad0e32b52904067e1106aa9be3)<br>2026-07-14T12:38:13+05:00 | fix(api): enforce trial access and queue AI jobs | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/tasks.py` |
| <a id="chg-3b9e61262f8c"></a>[CHG-3b9e61262f8c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/3b9e61262f8c5842195c4cf63803aa739468f3cb)<br>2026-07-13T14:20:55+05:00 | feat(rbac): separate tenant administration from learning | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-dc4291853e25"></a>[CHG-dc4291853e25](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/dc4291853e2591069272695186c780dfcae17818)<br>2026-07-04T10:05:40+05:00 | fix: fail over on wrong embedding dimensions | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-a0d98134b8d6"></a>[CHG-a0d98134b8d6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a0d98134b8d6054632d5ca39ebe5bbb32b30267b)<br>2026-07-03T07:14:16+05:00 | fix: enforce trial usage limits | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-50360cb7b133"></a>[CHG-50360cb7b133](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/50360cb7b1331ebf3c43166a1d613ed8b33edf41)<br>2026-07-02T18:28:53+05:00 | fix: make document uploads visibly progress | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-faecdf25e7f7"></a>[CHG-faecdf25e7f7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/faecdf25e7f72b6230fd455f1bbe68290d4d3a03)<br>2026-07-02T18:04:32+05:00 | fix: skip docling for text document uploads | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-2990f2f3c32b"></a>[CHG-2990f2f3c32b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2990f2f3c32b7d168b9c47e3261c4d4aac6c2f16)<br>2026-07-02T13:55:50+05:00 | fix: ignore empty ai quizzes in completion | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-f660d1207d72"></a>[CHG-f660d1207d72](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f660d1207d725da8a4dc99b07db676983ffb8e80)<br>2026-07-02T13:39:47+05:00 | fix: bound ai review stage latency | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/reviewer.py` |
| <a id="chg-2be42b49de80"></a>[CHG-2be42b49de80](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/2be42b49de807ab979e3b4e2da4e84601be73420)<br>2026-07-02T12:54:16+05:00 | fix: serialize ai job course id safely | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-e2c59f57e2db"></a>[CHG-e2c59f57e2db](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e2c59f57e2db91dfba896e870fa3dc4901fecafb)<br>2026-07-02T12:41:09+05:00 | fix: persist generated course id on ai job | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-ca5192eef5a3"></a>[CHG-ca5192eef5a3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ca5192eef5a334c6a16bac23538e1b57c500d093)<br>2026-07-02T12:25:49+05:00 | fix: read ai documents under tenant context | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-ca53e9068f26"></a>[CHG-ca53e9068f26](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ca53e9068f26b454934ae23d010b5e3d09dc0a8e)<br>2026-07-02T12:18:03+05:00 | fix: update ai jobs under tenant context | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-a61652fd9441"></a>[CHG-a61652fd9441](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a61652fd9441ab4d822b09bdaf156a39a497730e)<br>2026-07-02T12:08:54+05:00 | fix: run ai generation as background task | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-4a3702f04c11"></a>[CHG-4a3702f04c11](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4a3702f04c1181de238598f94bd1f2e5a1d6f351)<br>2026-07-02T11:55:23+05:00 | fix: preserve tenant context in ai ingestion | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/pipeline.py`; ещё 2 |
### Git 2026-06

| ID / дата | Изменение | Состояние исходников | Основные файлы |
|---|---|---|---|
| <a id="chg-bff2b5f07bfd"></a>[CHG-bff2b5f07bfd](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/bff2b5f07bfdad11f12d6e877f95d41e219558e1)<br>2026-06-29T19:08:02+05:00 | fix(api): switch Celery tasks to asyncio.run() + add worker_process_init engine reset | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-9c0eeb3d94d9"></a>[CHG-9c0eeb3d94d9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9c0eeb3d94d98077d8f1c9020aa3b2efb7a0872a)<br>2026-06-29T18:14:15+05:00 | fix(api): use ssl.CERT_REQUIRED int instead of string | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-b1d7232e181b"></a>[CHG-b1d7232e181b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b1d7232e181b405b47b90db49e810c717d89975f)<br>2026-06-29T18:12:59+05:00 | fix(api): explicit SSL options for rediss:// broker (Celery 5.6+ requires ssl_cert_reqs) | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-1c21e914ec1c"></a>[CHG-1c21e914ec1c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/1c21e914ec1c77df55390ee7444f2762ddbc11fc)<br>2026-06-29T17:03:54+05:00 | feat(api): B1b — wire recompute kernel into all rule-change triggers | BASE90 | `apps/api/app/core/celery_app.py` |
| <a id="chg-468220e55c7c"></a>[CHG-468220e55c7c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/468220e55c7c627c7a3ac9b1de068302ed7fb70b)<br>2026-06-28T11:35:12+05:00 | feat(6.3): per-tenant LLM budget enforcement (default \/month) | BASE90 | `apps/api/app/modules/ai/budget.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-327cd7023e8f"></a>[CHG-327cd7023e8f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/327cd7023e8f3a142e3ee2ef6289081bd24176a8)<br>2026-06-28T11:21:34+05:00 | fix(4.6/4.7): file-upload size ADR + text-content heuristic | BASE90 | `apps/api/app/modules/documents/router.py` |
| <a id="chg-9481bf74aab3"></a>[CHG-9481bf74aab3](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9481bf74aab3af62e4c47188730e470ab4adb804)<br>2026-06-28T11:12:48+05:00 | fix(2.4/6.4/6.5): replace silent except and PII print() with structured logger | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-5069712c4331"></a>[CHG-5069712c4331](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5069712c4331c426ca37fcd49eb8a391431d9695)<br>2026-06-28T10:56:28+05:00 | fix(3.2/3.3): restrict legacy email fallback and tenant-scope get_ai_job | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-5a476b62cd67"></a>[CHG-5a476b62cd67](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5a476b62cd677ecca8effbc96e7a51175e9c1fb6)<br>2026-06-28T09:19:09+05:00 | fix(deploy): move ml_prompts into apps/api/app/ for Render rootDir | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/reviewer.py`; ещё 2 |
| <a id="chg-a0822aff5eab"></a>[CHG-a0822aff5eab](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a0822aff5eab055c2de1e4ab173fd0b8c601922a)<br>2026-06-28T08:21:55+05:00 | feat(ai): Jinja2 prompt templates — extract inline f-string prompts to .md files | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/reviewer.py`; ещё 2 |
| <a id="chg-8f3b1f3e0dc6"></a>[CHG-8f3b1f3e0dc6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8f3b1f3e0dc622dd25f3a51672a4507121246be9)<br>2026-06-26T15:53:30+05:00 | debug(ai): count rows on a FRESH session after commit | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-74c79318d879"></a>[CHG-74c79318d879](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/74c79318d879928220c522247dc0efe28e9a695a)<br>2026-06-26T15:25:10+05:00 | fix(ai): explicit flush() before post-commit SELECT in add_chunks | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-451ea9cfa616"></a>[CHG-451ea9cfa616](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/451ea9cfa61688c5525f26ce5d9991350ff74c6d)<br>2026-06-26T15:01:56+05:00 | debug(ai): verbose add_chunks logging to pinpoint where embeddings go | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-01349f7123ec"></a>[CHG-01349f7123ec](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/01349f7123ec56a76a11c77c14842380ede4631b)<br>2026-06-26T14:54:00+05:00 | fix(ai): truthful embedding_status + loud logging in ingest pipeline | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-c7cd55d40953"></a>[CHG-c7cd55d40953](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c7cd55d409537ce2aaaf5e940f9025a1e00e88a9)<br>2026-06-26T14:13:42+05:00 | fix(ai): POST embeddings to /embeddings not /chat/completions | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-150f60c7ed32"></a>[CHG-150f60c7ed32](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/150f60c7ed32cc61cbe2a92bdd4e50761e7ba359)<br>2026-06-26T14:05:22+05:00 | fix(ai): rewrite hash_embedding to never emit NaN/inf | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-7b1683814338"></a>[CHG-7b1683814338](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7b1683814338c9de4a392ced8fa5c1c48aeae515)<br>2026-06-26T13:54:53+05:00 | fix(ai): skip malformed (NaN/inf) embeddings instead of failing the doc | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-e3b2c6c17240"></a>[CHG-e3b2c6c17240](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e3b2c6c17240d343067d80d3f707b0087976a177)<br>2026-06-26T09:59:18+05:00 | fix(tenant): block superadmin from tenant-only endpoints + UI | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-cc0659ab1879"></a>[CHG-cc0659ab1879](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cc0659ab18797026ef1b3cd6708428e461902031)<br>2026-06-26T07:54:43+05:00 | feat(demo): sandbox limits + prospect UI banner | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-82c1d2d39a24"></a>[CHG-82c1d2d39a24](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/82c1d2d39a243750ea8e8886e66eefab096f2f96)<br>2026-06-26T07:25:04+05:00 | fix(ui): chat panel + ring-inset; docs schema fields; superadmin demo-login | BASE90 | `apps/api/app/modules/documents/schemas.py` |
| <a id="chg-f03a5d067110"></a>[CHG-f03a5d067110](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f03a5d067110a3546d170b1533fed3c88082aa36)<br>2026-06-26T06:03:33+05:00 | feat(admin): superadmin UI + DB storage for AI provider API keys | BASE90 | `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py` |
| <a id="chg-b4262e8fbf78"></a>[CHG-b4262e8fbf78](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b4262e8fbf78953c42468d1822cc65555ee56c81)<br>2026-06-26T05:38:11+05:00 | feat(ai): add DeepSeek + Voyage fallback chain for LLM and embeddings | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-ef81aab571eb"></a>[CHG-ef81aab571eb](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ef81aab571ebf82733c7c621b2f88507d9bd097f)<br>2026-06-26T04:59:41+05:00 | feat(ai): inline lesson edit, chat apply, document short summaries | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-c44ac505cc8c"></a>[CHG-c44ac505cc8c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c44ac505cc8c49c76c9da782570c8cece99e1929)<br>2026-06-26T04:48:26+05:00 | feat(ai): methodologist chat assistant + per-module/lesson regeneration | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/schemas.py` |
| <a id="chg-5f8b0f752004"></a>[CHG-5f8b0f752004](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5f8b0f75200429e9963a482ace7d5513797ff329)<br>2026-06-25T09:52:53+05:00 | fix: use CAST(:emb AS vector) instead of :emb::vector in pgvector query | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-e68159cc680c"></a>[CHG-e68159cc680c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/e68159cc680c856c73c168555017ab9ade6d329b)<br>2026-06-25T04:14:11+05:00 | fix: tenant isolation in architect + embedding status + www.kml.kz CORS | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/documents/router.py`; ещё 1 |
| <a id="chg-72a28ba860c6"></a>[CHG-72a28ba860c6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/72a28ba860c6d5c0b6396ac2027f73653a20d711)<br>2026-06-24T14:45:50+05:00 | feat: Docling as remote service on VPS | BASE90 | `apps/api/app/modules/ai/converter_remote.py`; `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-4d09d933e2be"></a>[CHG-4d09d933e2be](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4d09d933e2be52a78edfb8f721815b237f1abd43)<br>2026-06-24T13:49:30+05:00 | security: complete all 10 audit blockers | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/tasks.py` |
| <a id="chg-a1ea9c92f336"></a>[CHG-a1ea9c92f336](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a1ea9c92f33694a8bd8e4589ae7dbc110e8ff24e)<br>2026-06-24T13:17:49+05:00 | security: fix critical audit findings | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-01304a2fe341"></a>[CHG-01304a2fe341](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/01304a2fe341432a40568ba9925257c33c7dfb71)<br>2026-06-24T12:20:27+05:00 | fix: LLM client retry on 502/503/504 + 600s timeout | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-58bca59520a1"></a>[CHG-58bca59520a1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/58bca59520a1b94d760b76a6610ec31140fa7785)<br>2026-06-24T09:40:45+05:00 | fix: architect pre-check — better error when doc IDs don't match embeddings, verify all docs exist before starting | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-4b651ccadada"></a>[CHG-4b651ccadada](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/4b651ccadada5eb9d6964369293dbfec2605665d)<br>2026-06-24T09:29:55+05:00 | fix: architect MUST use documents — real embeddings in search, scope filtering, pre-check, stricter prompt | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-50c6c9ceeae8"></a>[CHG-50c6c9ceeae8](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/50c6c9ceeae849768015926d40c5bd878b918d13)<br>2026-06-24T08:54:59+05:00 | fix: writer generates content from LLM when vector search fails (no more 'No relevant content found') | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/writer.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-b69fe34e0290"></a>[CHG-b69fe34e0290](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b69fe34e02907a5d9603ca16f5bd021983c49ec4)<br>2026-06-24T08:35:20+05:00 | fix: architect tool parsing — fix regex for nested JSON, make tools async, remove dead code | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-28ef703ae804"></a>[CHG-28ef703ae804](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/28ef703ae804474a89ae2f31534a67900f4e5022)<br>2026-06-24T08:19:39+05:00 | feat: cancel generation — asyncio task cancel + frontend button + pipeline checks | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/ai/writer.py` |
| <a id="chg-69c8c4d38c79"></a>[CHG-69c8c4d38c79](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/69c8c4d38c793ad1b5ee9b51ef90a27120d0a30a)<br>2026-06-24T08:03:01+05:00 | fix: architect tools read from DB instead of ephemeral disk (list_documents, get_document_summary, get_document_toc, get_chapter_text) | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-9ee6a006c981"></a>[CHG-9ee6a006c981](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9ee6a006c981db0d471340bd5d0ef0d2b51c6d78)<br>2026-06-24T06:42:01+05:00 | fix: progress 500 (add course_id), pipeline messages in Russian, step indicator auto-advance to result | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-cd7b33ee3f39"></a>[CHG-cd7b33ee3f39](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/cd7b33ee3f39ed42ce3323e9acd35a6d3f8b6078)<br>2026-06-23T21:57:08+05:00 | fix: ingest documents at upload time into pgvector (Render ephemeral disk fix) | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-6e0f8743be11"></a>[CHG-6e0f8743be11](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6e0f8743be11deb4368340935e02dc81b492b915)<br>2026-06-23T21:41:53+05:00 | fix: add GET /lessons/{id} endpoint, auto-enroll creator after generation, skip enrollment for admins | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-afb779ccc017"></a>[CHG-afb779ccc017](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/afb779ccc017b0dcf5ab36a10f6524ca31023f6f)<br>2026-06-23T21:09:13+05:00 | fix: document upload saves to disk, pipeline actually ingests docs, edit page has content editor, back button goes to courses | BASE90 | `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-806a312afa58"></a>[CHG-806a312afa58](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/806a312afa5806e2682421d66eadf6b12b603a8d)<br>2026-06-23T20:18:50+05:00 | fix: use json_repair library as fallback for LLM JSON parsing in architect + assessment | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-a2e9f1c8d4a6"></a>[CHG-a2e9f1c8d4a6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a2e9f1c8d4a6344ce9585a5359421e3f9be9d4c2)<br>2026-06-23T20:05:42+05:00 | feat: add course delete button + fix pipeline stage on completion | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-62456f5d67fd"></a>[CHG-62456f5d67fd](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/62456f5d67fd24804b87f4b3b25e26596c0a7dd2)<br>2026-06-23T19:49:19+05:00 | fix: add missing comma repair for string values in JSON parsers | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-26527a2d7839"></a>[CHG-26527a2d7839](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/26527a2d783962abd182f52be141c44eaa7151d1)<br>2026-06-23T19:41:25+05:00 | fix: LLM self-correction for broken assessment JSON | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-00cef9f86d8a"></a>[CHG-00cef9f86d8a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/00cef9f86d8aef5f34c5eed20664f38f05d9f202)<br>2026-06-23T19:31:12+05:00 | fix: aggressive JSON repair for malformed LLM output | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-b8c064d52e87"></a>[CHG-b8c064d52e87](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/b8c064d52e87f3207e349a01186983080fca764e)<br>2026-06-23T19:22:28+05:00 | fix: embed embedding vector as string literal in SQL to avoid :: parsing | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-90016f95902a"></a>[CHG-90016f95902a](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/90016f95902af0e50da2fa041ca7612ac2bc5532)<br>2026-06-23T19:22:01+05:00 | fix: remove ::vector cast from pgvector query, let PostgreSQL infer type | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-ef694cfb2c51"></a>[CHG-ef694cfb2c51](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ef694cfb2c51a9ae16dc7bbb8024d2d694cbcef1)<br>2026-06-23T19:15:20+05:00 | fix: single embedding param in pgvector query, use distance alias | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-7ddddc969872"></a>[CHG-7ddddc969872](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7ddddc969872fb47da46cb4c8bb56e8ef44b8e9b)<br>2026-06-23T19:14:18+05:00 | fix: use separate param names for embedding in pgvector query | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-406fb013f901"></a>[CHG-406fb013f901](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/406fb013f90148016f94a0afd7d120b5203721c0)<br>2026-06-23T19:01:00+05:00 | fix: make VectorStore methods async, fix embedding dimension 4096 | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/writer.py` |
| <a id="chg-8dd934acd27c"></a>[CHG-8dd934acd27c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8dd934acd27c7165c9fc3a43913c4907de7d9c29)<br>2026-06-23T18:47:07+05:00 | fix: retry architect JSON parse with LLM self-correction | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-6e120770691b"></a>[CHG-6e120770691b](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6e120770691b9686567d4d1657fd36221d53993a)<br>2026-06-23T18:45:46+05:00 | fix: robust JSON parsing for architect course structure | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-bb0d179288ab"></a>[CHG-bb0d179288ab](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/bb0d179288abba33b42941dea68df40473e3f845)<br>2026-06-23T18:38:27+05:00 | feat: replace ChromaDB with Supabase pgvector for embeddings | BASE90 | `apps/api/app/modules/ai/ingestion.py` |
| <a id="chg-057394b5aa58"></a>[CHG-057394b5aa58](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/057394b5aa5814d187b695dbcf959e4261237fea)<br>2026-06-23T18:34:57+05:00 | fix: better JSON parse error logging + retry with cleanup | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-5bd0d5992603"></a>[CHG-5bd0d5992603](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5bd0d5992603ad784869e19f74f42cc750b6f480)<br>2026-06-23T18:34:08+05:00 | fix: await async on_progress callbacks in writer and assessment | BASE90 | `apps/api/app/modules/ai/assessment.py`; `apps/api/app/modules/ai/writer.py` |
| <a id="chg-d9a0c949f728"></a>[CHG-d9a0c949f728](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/d9a0c949f728c57360e20f449f426c3ab932f52d)<br>2026-06-23T18:30:37+05:00 | cleanup: remove Groq references, set default model to Qwen | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-57b9ed0945c7"></a>[CHG-57b9ed0945c7](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/57b9ed0945c79551af1f990d6638511ad590d8bc)<br>2026-06-23T17:58:31+05:00 | fix: strip thinking tags + debug logging in JSON parser | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-8cce18237f1c"></a>[CHG-8cce18237f1c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/8cce18237f1c35382f252fd57f34fd87f4a7f1fc)<br>2026-06-23T17:46:27+05:00 | fix: switch back to Qwen with enable_thinking=false, revert Groq workarounds | BASE90 | `apps/api/app/modules/ai/architect.py`; `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-0599bcc71ae5"></a>[CHG-0599bcc71ae5](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0599bcc71ae5dac0aedca3b9bb5dd25a17460cb1)<br>2026-06-23T17:19:52+05:00 | fix: increase retry backoff to 30s steps, 5 retries for Groq TPM | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-eb4f45202ceb"></a>[CHG-eb4f45202ceb](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/eb4f45202ceb7412e5df03eeeb6d9b07bc93cba0)<br>2026-06-23T17:13:49+05:00 | fix: back to llama-3.3-70b + drastically shorten architect prompt to fit 12K TPM | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-f6249b054186"></a>[CHG-f6249b054186](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/f6249b054186b2eb7c815d74b226ebe0c1d6d6cd)<br>2026-06-23T17:08:35+05:00 | fix: limit architect messages to last 8 for Groq payload limit | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-ff4d73998644"></a>[CHG-ff4d73998644](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ff4d73998644363a80418d9e5a4c904f4a5df0b4)<br>2026-06-23T17:03:57+05:00 | fix: reduce payload size for Groq free tier (truncate tool results, fewer chapters) | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-7736b19a591c"></a>[CHG-7736b19a591c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/7736b19a591c2eb2a8294d4d848ca006fb6f1bbb)<br>2026-06-23T16:58:57+05:00 | fix: switch to llama-3.1-8b-instant + 5s delay between assessments | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-5f4c09512b59"></a>[CHG-5f4c09512b59](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5f4c09512b59cf5f74aefbcfd936141e7f0a81b2)<br>2026-06-23T16:49:41+05:00 | fix: find largest JSON block in LLM response + debug logging | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-79b4ee48776f"></a>[CHG-79b4ee48776f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/79b4ee48776f6fddf57d70f9e1d3326c05ddaf62)<br>2026-06-23T16:44:37+05:00 | fix: robust JSON parser for Groq markdown-wrapped responses | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-a56cfc0d1273"></a>[CHG-a56cfc0d1273](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a56cfc0d12732aab188801a68e59ec28a1d33304)<br>2026-06-23T16:39:20+05:00 | fix: add description field to architect Module dataclass | BASE90 | `apps/api/app/modules/ai/architect_schema.py` |
| <a id="chg-229868df6a72"></a>[CHG-229868df6a72](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/229868df6a7261e6e2cfcdaf8e79435f121052f5)<br>2026-06-23T16:33:40+05:00 | fix: generate UUID for Course when course_id is None | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-94f411f33b86"></a>[CHG-94f411f33b86](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/94f411f33b86784ae58a8196ae353b10882f41ef)<br>2026-06-23T16:25:58+05:00 | fix: add retry with backoff on 429 rate limit for Groq free tier | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-a7a3e5ff6ca9"></a>[CHG-a7a3e5ff6ca9](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/a7a3e5ff6ca9b862b8ae42df181017276dd0d7c5)<br>2026-06-23T16:21:58+05:00 | fix: remove Qwen-specific chat_template_kwargs for Groq compatibility | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-bf5ef876b819"></a>[CHG-bf5ef876b819](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/bf5ef876b819459db919424335c105bbac331194)<br>2026-06-23T16:18:39+05:00 | switch LLM from Qwen to Groq (llama-3.3-70b), keep Qwen embeddings | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-455bd68dd4fc"></a>[CHG-455bd68dd4fc](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/455bd68dd4fcec3e83caa0b2d2ba31cffa44c8da)<br>2026-06-23T15:41:22+05:00 | fix: increase assessment retries to 4, better JSON parsing | BASE90 | `apps/api/app/modules/ai/assessment.py` |
| <a id="chg-9a44b57f2bf1"></a>[CHG-9a44b57f2bf1](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/9a44b57f2bf1971011a556ba0eed4bbf24a6bb62)<br>2026-06-23T09:13:23+05:00 | fix: ai_generated boolean type in course save | BASE90 | `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-5535b0f25036"></a>[CHG-5535b0f25036](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/5535b0f25036fb0fd8668f21e516a2fc34a4909f)<br>2026-06-23T09:03:35+05:00 | fix: merge system prompts to fix Qwen400 - system message must be first | BASE90 | `apps/api/app/modules/ai/architect.py` |
| <a id="chg-adb11ab452ed"></a>[CHG-adb11ab452ed](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/adb11ab452ed3be17f4c80dd0918c9f6d1c2efae)<br>2026-06-23T09:00:02+05:00 | debug: add print logging for LLM errors | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-28286cb4d839"></a>[CHG-28286cb4d839](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/28286cb4d839f5dfcc463bf4483849d660d7ee5e)<br>2026-06-23T08:47:36+05:00 | fix: disable Qwen3 thinking mode, fallback to reasoning field | BASE90 | `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-0fc5fd195c8f"></a>[CHG-0fc5fd195c8f](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/0fc5fd195c8fa1f63156c52348de273b4d56c129)<br>2026-06-23T08:40:45+05:00 | fix: Cloudflare tunnel Qwen URLs, correct model names, asyncio pipeline | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/llm_client.py` |
| <a id="chg-44ce7ce30f4e"></a>[CHG-44ce7ce30f4e](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/44ce7ce30f4e5a989d0ea314c5dfbfdc6e3c050b)<br>2026-06-23T07:18:10+05:00 | fix: run AI pipeline directly via asyncio instead of Celery | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-172776319d27"></a>[CHG-172776319d27](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/172776319d27f9237e95efe9105db58728b4bba9)<br>2026-06-22T17:37:40+05:00 | feat: replace hardcoded Qwen URLs with VPS proxy via config | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/llm_client.py`; `apps/api/app/modules/ai/pipeline.py` |
| <a id="chg-6c54a137dfab"></a>[CHG-6c54a137dfab](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6c54a137dfabcfb209190d8d72dcb264f2968ccc)<br>2026-06-22T13:59:24+05:00 | Phase 3-5: security fixes, UI improvements, audit logs | BASE90 | `apps/api/app/modules/ai/ingestion.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/reviewer.py`; ещё 2 |
| <a id="chg-aa04aad9b10d"></a>[CHG-aa04aad9b10d](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/aa04aad9b10d6f05a9ada215e8a109d2ceb7ac61)<br>2026-06-22T12:30:21+05:00 | fix: Phase 1+2 security — auth sessions Redis, rate limiting, WS auth, MIME check, CORS, blacklist, password | BASE90 | `apps/api/app/modules/ai/router.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-437ed03c86d6"></a>[CHG-437ed03c86d6](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/437ed03c86d68d3a1eb4c343dce684db884ddd08)<br>2026-06-22T10:40:55+05:00 | fix: AIJob import path in ai router (was app.modules.ai.models -&gt; app.models.ai_job) | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-fc907387726c"></a>[CHG-fc907387726c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/fc907387726c98947f7949068382d1d1e540c48a)<br>2026-06-22T10:10:37+05:00 | fix: celery import graceful + duplicate document check | BASE90 | `apps/api/app/modules/ai/tasks.py`; `apps/api/app/modules/documents/router.py` |
| <a id="chg-98c8e0ddf307"></a>[CHG-98c8e0ddf307](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/98c8e0ddf30748324595fd966397c43937ab1ac6)<br>2026-06-22T10:00:36+05:00 | fix: graceful fallback when Celery/Redis unavailable | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-6ce88db398ea"></a>[CHG-6ce88db398ea](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/6ce88db398ea1069da14165fb2e34d98305e5593)<br>2026-06-22T09:18:56+05:00 | feat: add GET /ai/jobs list endpoint | BASE90 | `apps/api/app/modules/ai/router.py` |
| <a id="chg-ccc2a5bc0b2c"></a>[CHG-ccc2a5bc0b2c](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/ccc2a5bc0b2cda697081de2311291aacf6a73f66)<br>2026-06-22T08:54:31+05:00 | feat: merge positions+JD, redesign documents+AI generation pages, fix sidebar nav | BASE90 | `apps/api/app/modules/documents/router.py`; `apps/api/app/modules/documents/schemas.py` |
| <a id="chg-71e8bac10515"></a>[CHG-71e8bac10515](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/71e8bac10515e52e2ee44757956cc5b84572d22a)<br>2026-06-22T08:08:34+05:00 | feat: Quiz system, enrollment UI, content blocks CRUD, course structure editor | BASE90 | `apps/api/app/modules/ai/job_service.py`; `apps/api/app/modules/ai/pipeline.py`; `apps/api/app/modules/ai/router.py`; ещё 1 |
| <a id="chg-c006390b6d67"></a>[CHG-c006390b6d67](https://github.com/KamillaLMSCRM/Kamilya-NEW/commit/c006390b6d67d452b7398fa6507676619584b8dc)<br>2026-06-21T10:40:09+05:00 | Initial commit: Kamilya LMS Core v1.0 | BASE90 | `apps/api/app/core/celery_app.py`; `apps/api/app/models/ai_job.py`; `apps/api/app/modules/ai/__init__.py`; ещё 17 |
<!-- ENGINE_HISTORY_GENERATED_END -->

## Графовая сверка и ограничения

<!-- ENGINE_HISTORY_GRAPH_START -->
Завершена 11.11.2026 в текущем worktree. Использованы **CodeGraph1.6.2** и
**Graphify0.9.105**, без новой установки, watchers, внешних модельных запросов,
изменений provider/DEV/production. Read-only readiness после обновления — **READY**.

| Проверка | Фактический результат | Ограничение |
|---|---|---|
| CodeGraph `search` + bounded `callers` | Найдены `generate_simple_course` и caller `generate_v3_course_from_corpus`; найден V2 caller в simple service | Статические edges; выбранная policy подтверждена чтением `if` в исходниках |
| Graphify основной AST, directed path | `generate_v3_course_from_corpus → generate_simple_course → run_simple_course_editor_v2`,2hops EXTRACTED | Это локальный92sourcepath; не доказательство его выпуска в DEV91 |
| Основной AST source/exclusion audit | CodeGraph2525files; Graphify34781nodes/116353edges/2563sourcefiles, exclusions PASS,0input/0output LLMtokens | Число nodes не показатель качества курса или полноты динамических связей |
| Отдельная карта истории в Graphify | 1139nodes/3180edges: Gitcommit → изменённый файл; проверенная тема → прежние попытки/локальные92варианты | Карта собрана детерминированно из Git и проверенных человеком ссылок; это **не независимое LLM-извлечение смысла Markdown** |
| Graphify bounded query/path по истории | `concept:coverage → local:L92B` показывает повтор той же цели в новом локальном варианте; links к19.10/20.10/04.11/09.11/11.11 | Ребро «повтор» внесено после сверки исходников и отчётов, а не выдумано AST-инструментом |
| Graphify `diagnose multigraph` карты истории |0missing/danglingendpoints,0exactduplicates,0collapsededges;1139/3180сохранены | Отсутствие структурных ошибок графа не означает отсутствие ошибки в модели |
| Независимая проверка журнала |557уникальныхSHAs/anchors;546BASE90/2DEV91_SOURCE/9OTHER_REF; архивный plan hash и R14 figures совпадают | Все557diffs не проходили повторный смысловой аудит; metadata-only строки честно отмечены |

При построении основного AST потрачено147.873s на Graphify и1.754s на CodeGraph.
Первый широкий поиск Graphify вернул2039кандидатов и был усечён; он не использован
как доказательство зависимости. Затем заданы точные IDs/seed и directed path.
Часть полного ответа CLI может превышать заданный budget из-за отображения всех
рёбер найденного набора; бюджет вывода не считается доказательством экономии.

Markdown сам по себе CodeGraph не анализирует: в нём сознательно исключён `docs`.
Поэтому через CodeGraph проверены **ссылки журнала на текущий код**, а через
Graphify — основной кодовый путь **и отдельная карта истории**. Исключения не
ослаблялись, архивные документы не загружались в облако и не отправлялись ASUS.
Так не подменяется реальная сверка текста ложным утверждением «граф всё проверил».

Воспроизводимые локальные receipts:
`.release-evidence/engine-change-history-full-20261111/git-inventory.json`,
`graph-check-summary.json`, восемь отдельных `codegraph-*.json`/`graphify-*.json`/
`navigation-readiness.json`; source-index receipt
`.release-evidence/navigation/receipt.json`.
Карта истории: `graphify-out/engine-history/graph.json`.
Подготовка inventory/карты и восемь финальных запросов: **0modelcalls**.

**Практический вывод:** повтор не объясняется одним «плохим промптом». Доказаны
смены маршрута, обход прежних проверок, различие local/native и повторные ошибки
модельного сравнения. Следующая попытка обязана сослаться на записи выше и показать,
какое конкретное свойство старой реализации она сохраняет либо сознательно заменяет.
Это ограничение процесса, а не обещание безошибочности модели. Непринятый L92B
нельзя выпускать или объявлять успехом на основании зелёных structural tests.
<!-- ENGINE_HISTORY_GRAPH_END -->


### Final frozen LOCAL93 checks — 11.11

Full API8060PASS/1skip7warnings86.57s; required critical journey29selectors→79PASS8.89s (database gate deferred to approvedDEV). Baseline1004/2174PASS; diffcheckPASS. CodeGraph2538files/Graphify34942nodes117404edges2576sourcefiles/exclusionPASS,read-onlyREADY sourceb09bf586e4ec6b5ade45105e334835ba4330ed46f6327539e7cb4d4af41ab0b2. Typed-origin actual owned seam covered by existing parametrized mainselector. No new model calls. NativeDEV/prod not accepted.


### Native93 acceptance started — 11.11

Exact87f5e500/CI43049241570/build43050113170/image85b42e65;soleworker15cc;APIdep-dbq8to59fdbs73dnpdr0/webdpl_FSH9F4SysTc6jLe7q4GvTfNZE4Co RELEASE_OK. Before inference,H10/native-dev93-standards/submit-intent.json bindsrun native93-standards/source8febe470/engine93/Luna6HIGH. Job3f2745cc-bde2-420c-b84e-375f9fbcc6f6 PENDING/RUNNING, course/actualusage/semanticQA notavailableyet. Freshfullnative generation, notretainedlocaledit. Source/customerwrites0. DEVcapacityfailure correctedunderexactowner-approved8recoverablecachecleanup,all94containers/state unchanged,free8.92GiB/disk81%;no threshold waiver. Ownerauthorized separateDeepSeek93max$1/spent0, afterthreeLunaGO. Production90 unchanged.


### CHG-L94A — ПРОЕКТ перед кодом: редакторские дельты вместо полного замещения урока, 11.11

Предыдущие CHG-L92C/F (domain-scopedmerge), CHG-L93D-I (3stages/sourceunits/typedprovenance) сверены. Freshnative93-standards job3f2745cc/course3eb70efc NO_GO: автор L1 содержит лимиты/города/суммирование, редактор возвращает только новое вступление, полный snapshot замещает весь L1. Все11keys остаютсякорректными, но учебныйтекст теряется. RestrictedREADONLYlms_app:0separatecontentblocks,3realstagecheckpoints; неAPIprojection или hypotheticwrongkey. Evidence H10/native-dev93-standards/{private-stage-block-readback.json,stage-block-readback-receipt.json,independent-quality-review.md}.3calls51800IN10466OUT/343.515s/actualgpt-6-lunaHIGH; ценаUNKNOWN.

Причинаконтракта: V2scopedmerge сохраняет соседние domains, но targetlesson.content всёещё полный snapshot. V3проверяет IDs/ownedrefs/media, а несемантическуюэквивалентность полного переписанного текста. Нельзя автоматически чинить это числовой/городскойрегуляркой или новымсудьёй. Предлагается таже3стадийнаясхема, но обычныйредактор выдаёт адресные exactbefore→after дельты; неизменённыефрагменты сохраняеткод. Source/drafthash/ID/anchorunique/nonoverlap/media ограниченияструктурные, несемантическийвердикт. Редактор по-прежнему сам сверяетисходник и пишетисправления/нужныедобавления.

Сохраняются sourceunitplan/parenttable/confirmedrefclosure/typedorigins/actualusedrefs/pendingjournal/custreplay/sourcequestions/humanapproval. СтарыеV1/V2/V3jobs сохраняютвыбранныйполныйsnapshotпуть. НовыйV4policy/groupконтракт необходимдоDEVчтобысменаформатанеподменяластарыеownedstages. Доинтеграции: savedauthorstandards nohintsonlyoneLunaeditor; pureactualproducer/prepare/transport/anchor/partial-overwrite/media regressions. Затемfresh3fullDEV+DeepSeek$1+protectedprod/live. Не повторять неудачныйдополнительныйcriticH илиwhole-courseгенерациюдлядиагностики. ТекущийPDF93job196cd5d2ужеrunning, его завершаем/сохраняем, cash93неподан. Измененийкода94ещёнет.


### CHG-L94B — ПЛАН до кода: независимое редактирование учебного текста и карточек

CHG-L92C/D/F и CHG-L94A сверены. Saved-delta94/d:1freshLuna6HIGH20608IN1574OUT32.64s, всеgoodгородскиеlimits/aggregation/11cardsсохранены, исправленобщийзапретпролонгации. НоindependentNO_GO: авторскаяфраза привязываетвыборлимита кнаселённомупунктуприёмногопунктавместоегоРД. Новыйдельтаредактореёнеобнаружил. Этоотдельныйсмысловойдефект, неотменаисправленияpartialoverwrite. H11/saved-delta94/d/independent-quality-review.md;94ещёLOCAL/неразвёрнут.

Фактически новыйeditorinput опятьсмешиваеттекстыуроков скарточками/ключами/объяснениями. ПрежнееL92разделениепрозынеперенесеновновыйвызов: инструкции 'readbodyfirst' неравны отсутствиюответоввконтексте. НельзявыдатьдобавлениеметкивтомжеJSON занезависимость. Выбраны4осмысленныестадии:sourceplan→author→teaching-onlyaddressededitor→cardaddressededitor. Оба последнихвносятправки, ненеобязательныесудьи. Первыйневидитсуществующихкарточек/ключей/explanations; второйполучаетизменённыйкурс, нонеимеетправапереписыватьbody/title/addlessons. Удалятьсодержательныеsourcequestionsпервогоредактора вторымнельзя, серверunion. Bodyprovenance сохраняетсяприкарточнойправке.

СохраняютсявсеCHG94Aexactanchordelta/source/draft/ID/media/ownership/journalкритерии. V1/V2/V3историческиеразвернутыепути иLOCALV4single-editorprotoнеперетолковываются: новыйV5policy/groupidentities,94версияещёнекоммичена. Ни семантическихregex, нифиатногомодельноголимита, ниповтораwholecourseдлядиагностики. Одинsame-native93author/source/planлокальныйконтроль→двеeditorcallsсновымивходами, безизвестныхerrorhints;actualproducer/prepare+4ownedstages/replay/rolefencesдоinference. ПослеGO3freshDEV94/DeepSeekapproved$1/prod/live.


### 11.11 CHG-L94B фактический LOCAL результат

H11/separated94/d: sourcepacket9e/currentapprovedworking8f, exactsame native93author/automaticplan (retained,nocheckpointcache).2freshgpt-6-lunaHIGH:teaching18101IN1210OUT26.532s;cards20362IN441OUT11.0s. Firstbodyrolewithoutoldcards independentlychangedonlyL1openingtoregionaldirectorate lookup; cardsnoedits. Independentall3bodies/11cardsLOCALGO;alllimits/cities/aggregation/questions/peerbodiespreserved. CHG94A singlecombineddelta control20608IN1574OUT32.64s remainsNO_GO onmissedauthoredscopeerror, notrelabeled. Freshnative94/production stillOPEN. Full8088PASS/1skip7warnings76.67s; critical96PASS8.13s; baseline1004/2174PASS; graph2542files/34981nodes117630edges refreshdone. ExistingV3/V4ownedreplays23PASS;V5actualfakeseam6PASS. Metadata/usage/hashreceiptsinH11, managedUSD/providerbuildUNKNOWN. No paidDeepSeekcall.


### CHG-L95A — предложено до кода: полный клиентский decode-контракт адресного редактора

11.11.2026 17:11UTC. Сверены CHG-H11, CHG-L94A/B, transport/custody90. При независимой проверке будущего native94 readback обнаружено: ManagedLunaClient._decode_response регистрирует practical/whole-editor/revision-v2, но не новый simple_delta_editor_format. prepare и matches_transport_contract разрешаютV5, поэтому валидный JSON может дойти до результата; однако исходный ответ/нормализация null-extra не становятся PracticalAuthorArtifact, и custody двухeditorstages отсутствует. Это детерминированный пробел соседнего потребителя, не смысловая ошибка модели; full94freshcourse не запускался.

Предлагается добавить delta-format в существующую общую ветку клиента, сохраняя все constraints/typed hash/model/usage/credential checks. Файлы: managed_luna_client.py и тест реального decode/envelope в test_managed_luna_client.py; root проверяет fullchain+replay/null-negative. Не менять prompts/роли/семантические условия и не добавлять critic. Синтетический envelope с двумяV5editor formats должен возвращать PracticalAuthorArtifact и валидную custody, обрабатывать только разрешённые unknown-null, отклонять ненулевые extras; без запросов к модели. Новый95 package после завершения текущего94controller; существующая94попытка сохраняется отдельно. BudgetDeepSeek$1 не расходован.


CHG-L95A — реализовано LOCAL17:16UTC: узкая регистрация deltaformat в реальномdecode; 4positiveRED→GREEN,4negativeсохранены.65focusedPASS1.52s,0modelcalls. AI-COURSE-01 дополнен тем же real-envelope параметризованным selector. Роли/prompts/sourceunit/deltaapply/media/custody/recovery прежние; quarantine replay не расширялся, обычный owned checkpoint/replay остаётся покрыт существующимиV5тестами. Exact94 Render deploydep-dbq9rnon74is73cidp5g сталlive17:12:47, но обычныйpublichealth возвращает93/87f5; controllerBLOCKED/api_release_sha_mismatch. ExplicitRELEASE_SHA/RENDER_GIT_COMMIT отсутствуют в74serviceenvvars, no-storefreshGETs также93, причинаUNKNOWN. Не подменятьstamp и не запускатькурс приmismatch. Подготовка95 включает новыйdecodefix и техническиеgates; production90неизменён.


CHG-L95A итог LOCAL: full8096PASS/1skip7warnings76.73s; critical32selectors+gates106PASS8.58s; quality1004/2174PASS. Initial proof-harness/journal/style failures сохранены и исправлены безослабленияgates. Изменениеruntime только recognition новогоdeltaformat в существующейnormalizationветке; независимыйread-onlyreview подтвердил. Source/plan/4roles/deltaapply/semanticinstructions неизменны,0новыхLLMобращений. Новыйrealdecode selector закреплён в обязательномAI-COURSE-01. H12=.release-evidence/managed-delta-custody95-20261111. Триnativeкурса95ещёнеподаны.


### RUN-native95 planned — 11.11.2026 17:41UTC, fresh DEV before model calls

Candidate3b958fc5c16905ddb9107d36338573a79b61f2e0/version0.11.95, V5plan→author→teachingdelta→carddelta. Planned native95-standards (working8febe470deb9633f85e0388862d39ddfd4e07aa09476666fc4e92c5251982f9a), native95-pdf (ea0b240872b6750fb655ea6f29968cec3c0c5ca8c41764efe05524e69ce4609f), native95-cash (3c73b32ead06cbfe5c89eb70baf207e16511f267f84efeb2a2444f1c36cb1249), selectedgpt-6-luna/HIGH; actualmodel/tokens/time/cost/result NOT_YET_OBSERVED. OneordinaryPOST perapprovedfixture, frozenindependentmatrixH12/native-acceptance-matrix95.md. BeforeeachPOST scriptpersists exactsource/approval/run/model/version intent in H12/native-dev95-<name>/submit-intent.json. No known-error hints or manualcontentpatches. Failed/unknown stops withoutresubmit; later resultmustlink actual4checkpoint/model/custody/semanticproof. DeepSeek1USD still0spent, gatedonTHREELunaGO.


RUN-native95-standards — фактический NO_GO11.11 17:54UTC. Jobede55edc-ef8f-4c74-ac18-f2de08c3a816/course1ee8b424-40b6-4054-a278-bf6d78e53a0a,3L11Q/317.266s.4freshsuccessfulgpt-6-luna/HIGHcalls70506IN8201OUT; priceUNKNOWN. Plan16258/731,author15618/4038,body18190/2663,cards20440/769. RestrictedREADONLYlms_app подтверждает exactcourse/routefp/4phases/3contentJSONBcustodies;0separatecontentblocks. НезависимыйполныйsourceQA: пропущена подписьсменногоэксперта при согласии; коллективнаяответственностьпересказана какдвасамостоятельныхоснования вместоwrongassessment(listedviolations)→directdamage. Неверныхключей11Qsнедоказано. Всеcitygroups/limits/aggregation/остальныерабочиемаршрутысохранены. Дефектыужеестьвавторе, bodyредактор исправилscopevisualcheck ирасширилпереченьвответственности, нообапробелаоставил; cardsбезправок. Плансодержитлишь3широкихзаголовка/ownershipvector, неоперативнуюсмысловуюкарту. Этонаблюдение, НЕдоказаннаяединственнаяпричинаошибок. PDF/cash95неподаны,DeepSeek1USD0spent,production90неизменён. H12/native-dev95-standards/{independent-quality-review95.md,root-semantic-verdict.json,private-stage-block-readback.json,plan-response.json,author-batch-response.json,editor-body-response.json,editor-cards-response.json}. Всеошибочныеответысохранены; ручныхсодержательныхправокнет.

### CHG-L96A — предложено ДО кода: проверить содержательный source-first план вместо карты владельцев storage-блоков

Сверка: CHG-H/Lsource-first и CHG-L93sourceunits, L94delta/isolation, L95decoder.95ужеимеет4содержательныхэтапа, нопервыйвозвращаеттольконавигационныезаголовки; одинsourceIDможетбытьprimaryтолькоодногоunit, хотяоднастрокабольшойтаблицысодержитнесколькопроцедур/условныхветвей. Авторможетrefine, нофактически95оставил3широкихтемы. Гипотеза: первичноеописываниерабочихположенийисточника (сусловиями/отношениями, опираясьналитеральныецитаты) иосмысленноеразделениевнутрисмешанныхstorageблоков дадутследующемуавтору/редакторуоснованиелучшеуниверсального«проверьполноту». ЭтоНЕновыйкритик,НЕлимитдлины/числаобращений,НЕдокументныеregex.

Доизмененияproductionкода: LOCALсохранённый95курс,1source-onlyLuna/HIGHпланбезкурса/дефектов/подсказок +1teachingdeltaнаоснованииэтогоплана/оригинальногоисточника. Проверитьвесьрезультатнезависимо, включаятрактовкусвязей/ветвей,нетронутыекарточки/изображения. Новыеwholecourseпрогонынеделатьдлядиагностики. Лишьприуспехеперенестивсуществующийпервыйплан/4stagepath, снастоящимclientdecode/ownedtransport/checkpoint/replayкросс-тестом. Кода96ещёнет, гипотезанеутверждаетсякакдоказаннаяпричина.


CHG-L96A уточнениеLOCALпилота17:57UTC: независимыйdesignreviewнашёланалогH4/L92Bworksheet (typeddecode229refs/31groups иложноезакрытиеconflictpreventionчерезreporting). Невосстанавливаемтотслой/критиков. Новыйчистыйopt-inmodsimple_source_teaching_outline.py +tests, source-onlysemanticteachingpoints сsource_refs, nonteachingсreason, повтородногоstorageblockвнесколькихтемахразрешён; notes навигационные/неподтверждённые, весьлитеральныйsourceсdecisioncontextсохранён. Ниодинproduction/DEV95selectedpathнепереключён. Rootдобавитлишьclosedresponse-formatrecognitionдляLOCALclient. Сначала1source-onlyoutlineбез95курса/замечаний, его независимаяsourceпроверка; затем1authorсэтимпланомпротивсохранённого95author (НЕполнаягенерация/неnativecheckpointreplay). Этоотличаетсяотсразуочередногоредакторскогоповтораисвязановпервуюочередьспроверкойвлиянияплана. ДальнейшееgeneralizationтребуетPDFprevention/cashvisualnegative-transfercontrols, передDEVновый4stageassembledseam/decode/custody/replayproof. Припровалеpilotневыдаватьгипотезузапричину.


RUN-outline96-standards-source-only — LOCAL sourceplan GO_FOR_AUTHOR_PILOT,11.11 18:05UTC.1freshactualgpt-6-luna/HIGH15484IN2572OUT50.687s,7units22teachingpoints; no95course/errors/hints inrequest,0businesswrites,priceUNKNOWN. Fullsameapprovedpacket9e/working8f/internalpreparation2a9 kept. Independentreadall22points: positivehandover/signature and source-bounded wrongassessment→directdamage relation present; allotherprincipalsourceconditions represented. This proves outline quality for this source, NOTauthor/native/stability. H16/standards-plan/{001.request.json,001.response.json,001.usage.json,outline.json,independent-source-outline-review.md}. Newlocaloutline13tests+realdecode5tests+existingmanaged/V2plan→99PASS2.91s; baseline1004/2174PASS. Producer1000sourceformat/realclientprepare passbeforecredential.

RUN-outline96-standards-author PLANNED beforecall: ONE source-groundedauthor withsame95author systemprompt/schema (plus generic note that teachingpoints are unverified navigation), newsource-only outline and unchangedfull literal source/context. No retainedcourse or known-error findings supplied toauthor. Native95planusedonlyofflinetoreconstructoriginalsourcepayload; replacedtopicoutline/planfingerprintwithnew7-topicnotes, literal sourceblockdigest unchanged. SameLuna6/HIGH/output32768; expectedactualmetricsNOT_YET_OBSERVED. H16/run-author96.py author-offline-preflight.json producer/realpreparePASS beforecredential, prospective standards-author/intent.json. Retained95course is comparator, notmodelinput. No editor/nativecourse/publication in this probe.


RUN-outline96-standards-author — LOCAL firstdraft5L15Q,1freshLuna6/HIGH18353IN4486OUT84.313s,priceUNKNOWN. НезависимыйполныйsourceQA: новаяподготовка сохранилаpositivehandoversignature иsource-boundedcollectiveassessment→damage; всечисла/города/агрегация/процедурыостались. Ноавторсократил«городаРД»до«города», потерявоперативныйвыборгруппыпороговдляпунктоввнегородаофиса. ЭтоNO_GOнеотредактированногоавтора, НЕполной4stageцепочки: обаредактораещёнезапускались. H16/standards-author/independent-quality-review.md. Новая sourceplan гипотезанеобъявляетсярешениемпослелишь2calls.

RUN-outline96-standards-existing-editors PLANNED18:12UTC:2fresh ordinary teaching/card editor calls наэтомсохранённом5L15Qавторе, систочником/семитемнымsource-onlyoutline. Системныеeditorprompts иbody/cardизоляцияиз95неизменены; независимыезамечания/QAотчётыредакторуНЕпередаются. Goal: проверитьисправлениеобычнымредакторомиотсутствиепорчисохранённогоматериала. H16/run-editors96.py/prepare-editors96.py, actualproducer+realprepare/isolationpreflightPASS, neutralcardpreflightтолькоструктурный; actualcardrequestбудетсвязанстеальновнесённымиbodydeltas. LOCALwrapper использует95navigationлишьдлясборкиисходногополногоliteralpayload, newoutlineвmodelpayload, oldunitrecordsнеявляютсяnative96evidence. НикакойреальнойDEVзадачи/бизнес-записи/productionmutation. ПриunknownSTOPбезretry.


RUN-outline96-standards-existing-editors —2freshLuna6/HIGH45002IN1673OUT39.703s (body21138/1125/24.547s,cards23864/548).0sourcequestions. BodyeditлишьуточнилконтекстIIhandover;cardsбезизменений. LookupгородовРДвтекстеосталсянеявным: LOCALfull4stagepilotНЕПРИНЯТ, хотяпервые2ошибки95вновомавторенеповторились. FourcallsfullLOCALtotal78839IN8731OUT174.703s, notnative/cache/replay,priceUNKNOWN. Необъявлятьsource-firstпланлекарствомпослепервогодрафта. H16/standards-editors/result.json/preview.md; authorfindingостаётся.

### CHG-L96B — предлагается ДО следующего вызова: контраст роли аудитора против непосредственной правки

ПредыдущиеH4/L92B и L94/L95/L96A сверены. Раздельныйbodyeditorвидитsourceиlessontext, ноегоoutputформатсразуdeltas; независимыйагентвидитсмысловойпробелтемжечтениембезправки. Проверяем наТОМЖЕсохранённомфинальном5L15Q, можетлисамLunaвролинезависимогорецензента выдатьсущественноезамечание, незадаваясразупереписывание. ОдинLOCALLuna6/HIGHвызов, существующийclosed simple_course_review формат(proposals/correction/source_refs), teaching-onlypayloadбезtestcards, никакихrootQAзамечаний/старыхошибок. Не добавляетсярольвDEV/production, некаскадкритиков, невалидаторсмыслапорегуляркам. Еслирольнайдётпробел—адреснуюправкуможнопоручитьмоделипоеёсобственномупакету; этопроверкаразличиявзадаче, неручнойподсказкойгородаРД. ПустойотчётНЕозначаетсемантическийGO. Наэтойпроверкеещёнетновыхmodelcalls/результатов.


RUN-outline96-independent-review — ONEfreshLuna6/HIGH20217IN1462OUT30.516s,2modelproposals/no sourcequestions. ПредложилуточнитьremoteIIrefusalrouteвL4 ипереченьсеребравL5, ноНЕобнаружилпотерюключагородовРД. ЭтоНЕGOинеоправдываетновыйкаскадкритиков; outputформатрецензентавэтойпробенепродемонстрировалнужноговыигрыша. H16/standards-reviewer/{review.json,001.usage.json}; oldscopematerialfindingсохраняется,0businesswrites.

### CHG-L96C — ПРОЕКТ до zero-LLM baseline: не пересказывать нормативное ядро урока

Подтверждённыйкласспотерь: припересказеавтор/редакторпропускаютдействие/qualifierилименяютсвязьусловиясобъектом; простопередачалитеральногоисточникаилиещёодинreviewнеустраняютего. СвереныH4/L93: тамисточникибылиliteralINPUT, ноOUTPUTвсёещёгенерируемаяпроза. Проверяемпринципиальноиное, невнедряяещёвselectedpath: AIвыбираетсвязныетемы/источники/заголовки/вопросы, нормативныйучебныйтекстcompilerберётнеизAIпересказа, аизCURRENT APPROVED source сparent/table/refdependenciesиownedillustrations. Негенерируемыеопорныеправилавидимыученику; AIобъяснениямогутбытьлишьотдельнымипредложениями, неавторитетнойзаменойнормы. ЭтоНЕгарантируетполнотунекорректнойselection иликачествоquestionkeys, источник/coverage/readabilityпроверяются отдельно.

Передкодомruntime:0LLMлокальнаяпроекциянаСТАРЫХ95(3L)и96(5L)lesson_sources. Сохранитьточныесрезыисточникависходномпорядке, tableheaders/context, listedunassignedrefs, исходныеquestions; ничегоБД/источниках/модельныхответахнеправить. Независимосравнитьполноту/связи/читабельность/дублисполнымисточником. ЗатемPDFtable/cashvisualnegativecontrols. Необъявлятьrawquote-custodyдоказательствомпедагогическойпригодности; еслиbaselineнепригоден, невыкатыватьего. Обновлённоеправилосогласованияреальныхsourceambiguitiesдоgenсохраняется.


CHG-L96C firstzero-LLMbaselineFAILED: rootошибочнопрочёлSourceUnit.contextкакполнуюстроку, ноэтотолькоheader; rowвSourceUnit.text. Обеисходныепроекциисодержалитолькоповторённыешапкитаблицвместосодержания; reviewerподтвердилперединтеграцией. Этоагентскийprototype-дефект, НЕЛЛМошибка/дефектselected95,0modelcalls. Неисправлятьстарыйрезультат: отдельныйr2используетcontext+text, assertполныйselectedtextввыводе, traceхешсодержимогоблока/вывода. AGENT-LITERAL-PROJECTION-001. Reviewerтакжеупомянул«approvedORinterpretation»aggregation; фактическиapproved_decisionsсодержитлишьp2replace/gapkeep, ORнеподтвержденкакownerrecord. Неизобретатьновоеapprovedрешение; смыслI/IIвконтекстевзаимоисключающихинтерваловоцениватьотдельно, неавтоматическиблокироватьdraftиз-заэтойформулировки.


CHG-L96C r2 фактический zeroLLM результат:3L11Q/5L15Q source-projections содержатполныевыбранныеblocksвactualsavedbodies (containment15/17pairs), unhashednormbody14325/17448chars. НезависимыйполныйsourceQA: demonstratedwrongaction/key/essentialsourceomission НЕнайдены; positivehandover/RДtable/liabilityrelationсохранены. Этоsource-faithfulcoreCANDIDATE, НЕполнаяlearner/nativeприёмка. Readabilityдолгихповторяющихсяячеек/таблицсущественна; реальныйLessonContent.tsx неинтерпретируетliteralHTMLbrвcells, отображениенуждаетсявструктурномпредставлениибезизмененияслов. SourceUnit.context header +text теперькорректно; whitespace/titleunassignedexplicit. H17/independent-literal-baseline-r2-review.md; ORapprovalутверждениеотозванорецензентомиз-занеточногооснования.

Доappкода: выделитьчистыйcompiler simple_literal_lesson_core.py +unit tests. Входыcurrentapprovedpacket/corpus, действующийcourse cquestions иlesson_sources; выходcourseсдетерминированнымисходнымтекстом+expandedactualrefs/source-origin/layouttraces/unassigneddiagnostic. Parent/table/confirmedrefclosureчерезсуществующийsource_unit_request; точныеprimarycells/valuesсохраняются, таблицымогутпереходитьвlabel/valueMarkdownдлямобильногочтения (толькоразметка/br,никакогопересказаправил). Сохранитьownedillustrations иихнетребовательныйillustration/OCRcontext, невыдаватьoriginзанормативнуюистину; неизвестное/сложноеformattingсохраняетсяявнобезсемантическойнормализации. КурсныеQ/keys/explanations/IDsнеизменны. ЭтоLOCALopt-inmodule; selectedV5/DEV95/sourceapprovalsнепереключатьдоPDF/cashnegativecontrols, nativeassembler/decoder/custody/replay/testgates. Никакихновыхкритиков/семантическихregex/спецправилРД. Новыйruntimepolicy/транспорт/phasecountопределятьтолькопослепригодногобазиса, нескрыватьнепокрытое.


### CHG-L96D — ПРЕДЛОЖЕНО до интеграции: literal-core V6, четыре осмысленных стадии

Cлучай95/96показываетпотериизгенерируемогонормативногопересказа, несмотрянаsourceinput/раздельныередакторы/отдельныйreview. Cbaselineподтвердил, чтокопированиеутверждённогоучебногоядравместопересказасохраняетизвестныеусловия/действия/отношения; sourceformat/readabilityотдельны. Новыеpurecompiler+10tests: label/valuedisplayдляпростыхтаблиц, br→linebreaks, row/headercustody, source/questionrefclosure, полныйнеизменныйbank, ownedmedia/origintrace, explicitfallback/unassigned. СохранённыеSTD95/96/PDF93/cash92контроли0LLMсозданыH17/compiler-*, semantic/readabilitynegative-transferQA ещёOPEN (cashdiagnosticselectionоснованнаqrefs,60unassignedневыдаватьзаfullcoverage).

НовыйV6 (`v3-simple-literal-source-core-v6`) предполагает **plan → author-batch → editor-sources → editor-cards**,не4semanticscritics. Plan: текущийsource-onlymeaningfuloutline, notesНЕнормативныйsource. Authorготовиттемы/3–4Qs/полезнуюструктуру;proposedproseневыдаётсязаутверждённыйучебныйтекст. Compilerсразустроитdraftteachingизутверждённогоsource+parent/ref/visualcontext. Sourceallocator корректируеттолькоlesson_sources (existingdeltaformat: body/title/question/additionsзапрещены), распределяетвсесодержательныеблоки, учитываетневыбранныеиобоснованныйnonteachingcontext; нетновогопересказаправил. Compilerпересобираетsourcecore. Cardseditorисправляеттолькосуществующиеcards; тело/заголовки/новыеурокизапрещены. Егоисточникидобавляютсякallocatorrefs, неёряются; финальныйbodyпроизводитсяcompilerпоследиторскихправок.

Сохраняютсяsourceapprovals/typedprovenance/ownedimages/currentinterpretations/tenantguards/normaldraftapproval, stableIDs, JSONBraw-normalizedcustody, boundedpending/coldreplay, стараяV1–V5policyдляисторическихjobs. Никакихdocument-specificwordingrules, семантическихregex, скрытыхповторовилиавтопубликации. Unassignedteachingrefsнеисчезают: сохраняютсякакunverifiedcoursefinding/diagnostic, анеподдельнаяsourceambiguity. Реальнонужнаяsourceнеоднозначностьдержитсяотдельно.

Modulewriterownsnew simple_literal_course_v6.py +purecontroller tests;rootownsservice/routing/policy/actualtransport регистрация всех4roles+realdecoder/null/custody/replay+criticaljourney. ДоexternalV6callsполнаяzero-inferenceсборкаactualownedpath/producer/decoder/journal; затемLOCALretainedcontrolsбезподсказок/источникнеизменён, frontendLessonContentrendercheck,триfreshDEVfullcourses,LunaHIGH→authorizedDeepSeek1USD(0spent)→protectedprod/liveonlyGO. GraphlookupUSED: generate_simple_course caller generate_v3_course_from_corpus service.py1952, sourceconfirms; navigationfinalrefreshafterallcode. Кодselected95/DEV95ещёнеизменялся, никакойsourceapproval/customer/prodmutation.


### CHG-L96D verdict / CHG-L96E — source semantic slices, proposed before code

12.11.2026 (local). Independent design and actual compiler QA in H17/independent-{integration-design,compiler-quality}-review.md reject L96D integration: whole storage-row copies repeat I/II procedures across lessons, cash examples/OCR swamp instructions and selection can still omit transaction classification. L96D is REJECTED AS SELECTED PATH, not silently renamed accepted. Pure compiler remains diagnostic, no routing change.

L96E reuses L93 source_unit_request/dependency closure, literal current approval/typed origins, L94/L95 addressed edits and custody. Unlike old storage-block ownership, deterministic addressable slices within source blocks are merely positions, not inferred meaning: split existing line/br boundaries while preserving exact text/ranges/origins and full coverage. One SOURCE-ONLY model groups slices into coherent useful teaching units and names supporting slices; nonteaching requires explicit reason. This plan replaces unverified paraphrased teaching points as source authority; model notes never establish truth. Each coherent unit has ONE author invocation producing ONE connected lesson and 3–4 questions, with selected exact slices as task scope and full literal parent/table/ref context available. No per-clause author or critic cascade; unit count follows material, not a request quota. Two existing separated addressed editors inspect assembled teaching and cards; source approval, immutable IDs/media and ordinary persistence/recovery retained.

Bounded LOCAL helper and synthetic tests first; no whole-row literal body insertion, no known-error hint/RD/cash regex, no generation rerun on unknown transport. New simple_semantic_source_plan.py owns slice catalog/closed plan/decode/selected unit request. Source and final lesson refs remain authenticated block refs plus exact internal slice provenance. Root owns controller/policy/service/transport/decode/journal integration and native proof. The prior source-outline/author/editor/reviewer results remain NO_GO, with their actual calls/tokens. Before fresh local calls record exact intent/model/HIGH/source/snapshot; independently compare all content against retained approved source and accepted standards quality. At this point DEV95, production90 unchanged, DeepSeek additional $1 unused.


RUN-semantic96-standards PLANNED before fresh calls: source9e09475c/working8febe470 unchanged, LOCAL V6 snapshot H18/standards-preflight.json,87literal address slices (technical positions, not87lessons). Source-only group plan then one author per meaningful unit then addressed body/cards editors. No course/errors/hints passed. Actual producer/prepare/decoder/owned journal/cold replay/role fences synthetic proof10PASS; combined newhelper/V5/managedclient90PASS3.02s. Unknown outcome STOP; no implicit repeated request. Intent and every actual request/response/usage/custody persisted H18/standards. Selected gpt-6-luna/HIGH, actual model/time/tokens/price and semantic verdict not yet observed. This is LOCAL full-controller pilot, not nativeDEV acceptance; DEV95/production90 unchanged, paidDeepSeek0spent.


CHG-L96E LOCAL integration finding, before fix: first pilot saved1plan+7authors (8known successful responses), then KeyError for blank packet block before any editor request. Offline exact request/schema replay reproduces source_ref alias lookup for whitespace-only block; PracticalModelView intentionally excludes blank blocks. H18/offline-replay-integration-failure.txt. Fix editor source-slice projection to omit blocks outside model-visible nonblank inventory; preserve source catalog/trace reconstruction. No model call for diagnosis. Resume only8exactmatching saved requests/validated raw responses, then2unsubmitted editors; initial STOP retained. Typed parent-context/media-inventory correction is separate and will follow this frozen pilot, not silently change its author inputs. Add zero-inference regression for actual approved standards whitespace catalog.


CHG-L96E actual LOCAL course:7L27Q,10uniqueactualgpt-6-luna/HIGHcalls174676IN14310OUT/293.392modelseconds,priceUNKNOWN. Eightknown responses reused with exact bytes/realdecode after blank projection fix, only2newcalls; initial failure retained. Independent fullsourceQA: restored positivehandover and assessment→damage, thresholdtable namesRD; no objectively wrongkey. NO_GO for L5 unidentified 'this category' (source I positivehandover vs II doubt-qualified reference). L1 fragment-knowledge padding advisory. No nativeDEV proof and no automatic manual content patch. H18/standards/independent-quality-review.md. This is materially different from claiming a new model produces flawless text.

### CHG-L96F — proposed before code: preserve literal hierarchy alongside selected source slices

Earlier L93 carried table headers on whole rows; L96E split row text into addressable slices but did not carry literal row label/header on EACH excerpt. An excerpt beginning 'this category' loses its immediate category label in the focused source representation, even though a whole parent row remains available elsewhere. This is an observed representation gap, not proof it alone caused the model error. Restore exact structural row_label/header/kind metadata via existing plan_source_units/source_table_topic (no category-specific rule, paraphrase or semantic regex). Model authors/editors receive literal hierarchy alongside source excerpts; genre instructions require practical learner language and explicitly bound conditions instead of source-fragment commentary/internal aliases. Introductory roles/definitions should support practical units rather than create padded fragment-knowledge tests. Current approved text, numeric decisions and offsets unchanged.

Independent code review also found whole-parent visual context lost typed provenance. Restore ordered source_origin_blocks segments on each emitted parent instead of raw untyped text before cash/PDF. Add source illustration inventory from primary slices for the EXISTING body editor; after final correction missing primary illustrations become explicit unverified editorial issues, not a source ambiguity, silent success or whole-course destruction. No new critic or extra automatic call.

Verify zero-inference structural/visual/blank/realdecoder+replay contracts first. Then ONE no-known-error-hint addressed teaching edit of the retained L96E fullcourse using new structural input; original author responses are retained legacy content, NOT current new author provenance. Recheck entire result and unchanged peers independently. Only if useful integrate defaultV6 and run threefreshnativeDEVcourses; oldfailedexperiments never relabelled. Freeze2-stage diagnostic intent and exact hashes before calls. Rootowns helper/controller/artifacts integration; no change to customerdata/approvals/production90 orbilling. AdditionalDeepSeek$1spent0.


RUN-semantic96-retained-hierarchy PLANNED before calls: reuse saved final7L27Q course from H18/standards, no manual fixes or known-error hints. Same approved working/source packet, exact87slice id/start/end/text tuples verified unchanged; legacy grouping rebound only to new structural catalog with explicit provenance boundary. TWO existing addressed editor roles, shared edit_semantic_course implementation, gpt-6-luna/HIGH. Actual producer/prepare pass H18/retained-hierarchy/standards-preflight.json. Old authors are supplied retained course content, never relabelled current author responses. H18/retained-hierarchy/standards stores every request/response/custody/usage; actual metrics and semantic result pending. No DB/businesswrites or new generation.


### CHG-L96G — proposed before code: generic-cloud delta custody uses the same registered format

Prior CHG-L95A fixed managed-client delta recognition. Before spending the owner-approved final DeepSeek dollar, exact generic cloud invoke_payload was inspected and a new raw-string full-controller regression reproduced the analogous omission: practical_course/editor/revision-v2 normalize, delta still bypasses that branch. RED1FAIL/2negativePASS; positive valid nested unknown-null fails v3_stage_response_shape_invalid -> pending_provider_outcome_unknown,0APIcalls. Restore delta-format recognition in the same existing normalization branch, retaining required-null/nonnull-extra rejection and raw/normalized custody for BOTH editor roles. No new format/schema semantics, external retry, pending outcome reclassification, or model configuration. Regression must complete all4ordinarycloud stages+3contentcustodies and cold replay. Root owns service.py discriminator; test separate from managed path.

L96F transfer follow-up before code: editor illustration presence inventory must be recalculated from each CURRENT base revision rather than carry original missing list into cards; root will add a body-restores-image regression. Restore old batch author's nonredundancy intent at course-bank editor and primary-topic question ownership at unit writer (generic task relevance, no example-specific validator). Failed outline/literal-body experimental app modules and their tests will be archived with hashes under H16/H17, removed from selected application source/format recognition; failed code evidence preserved, not shipped as unused alternative engines.


CHG-L96E/F/G final LOCAL gates 2026-11-11T19:34:26.327680+00:00: frozen source matched all recorded hashes; full8125PASS/1skip7warnings76.60s, critical38selectors+gate122PASS9.14s, baseline1004/2174PASS. Current fresh admissionV6 and historicalV1–V5 tested; both actual managed decoder and generic raw cloud custody/coldreplay tested before paidcall. Final independent static code review no material unresolved defect, permits DEV verification only. Navigation READ_ONLYREADY source8f956c86c506dd066a5126873576087c5e8eb64a2663c6c2e09bd479a8a39a00; boundedCodeGraphcallers+Graphify40nodes91internaledges confirmed in code/tests, not runtimeproof. Retained model edit practicalGO7L27Q; no fresh96native result. Preparing candidate96commit/push, actualDEV95/production90 untouched, no model/deploy/worker/controller active, DeepSeekadditional1USD0spent. H18 contains exact freeze/gates/reviews/retained model receipts/rejected prototype archive.


RUN-native96 planned before model calls: exact817ff48588728478ac94de64f97e09b23f93799a/0.11.96/V6 approved by canonical DEV controller RELEASE_OK. CI43088596496 and attestedbuild43089766488success; image131833718d25a092820f937c32c1acc18236f11cb0b9a204ad28d83ee45f2ece, soleworker0cee9c445c78aeb14a8d4ad11dc78d9c3aa3930ed1c13401cc0fc0f6bf5c22b1/env1757441f,185source/coldSettings/SSHproof/free7.33GiB. Renderdep-dbqcedbncjis739un030live/public96;Verceldpl_ESvcQNREwr2eiKvMmLz2EGGZnTXGREADYHobby. No auto96providerdeploy existed afterpush; ONE exact existing-free-service cleanbuild triggered, auto-trigger causeUNKNOWN, not code/modelfailure. Old95workerwarmstoppedexit0retainedrollback; productionprojection444fd814unchanged.

Native96 standards working8f/packet9e first, thenPDFworkingea0b/packet1db4 andcashworking3c/packetef7. OnePOSTeach, gpt-6-luna/HIGH, no retainedcourse/errorhint/manualcontentfix. Actualmodel/stages/time/tokens/cost/semanticresult pending; frozenH18/native-acceptance-matrix96.md. Scriptpreserves perdocumentsubmitintent and allresponses; unknown outcomesstopwithoutnewPOST. Threefullcourses requiredbeforeDeepSeekapproved$1(spent0). No customer/sourceapproval/providerplanchanges.


### CHG-L97A — proposed BEFORE fix: selected context is accounted source, not missing primary teaching

Native96 standards job7a93a379-f3d0-4ac7-991c-215e2b5b6cff stopped after ONE actualgpt-6-luna/HIGH plan25525IN1095OUT/94.828s end-to-end. Exact owned READONLYlms_app exportH18/native-dev96-standards/private-failed-stage.json shows pendingclaim+complete200 quarantined structured_shape response (raw9d5f45eb...). APIreconciliation_required is projected DBinterrupted (initialreadonlyharness assumedsameenum, corrected beforefurtherSQL;0writes). No course/PDF/cash/DeepSeek. Full rawresponse retained and hashes/strictschema echo/currentcatalog/sourceallmatch.

Root offline proof: strictJSONschemaTRUE, same source9e/currentcataloga36baa/formatSHAechoTRUE, allselected refs coverevery nonblank slice, foreign0. Existing matches_semantic_plan requires primary|nonteaching==all and ignores supporting. Six slicesS1,S4,S7,S30,S33,S34 are literal headings/introductory scope correctly used ONLYas support by coherent5-unit modelplan. Code wrongly treats their declared context role as an omission, while same current prompt asks introductory roles/definitions to support practical units. This is deterministic contract mismatch, NOT lowmodelquality or modeltimeout. Prior L93 allowed explicitcontext; L96E lost that role in its coveragecounter.

Fix only accounting: allprimary|supporting|nonteaching must still equal ownednonblankcatalog; nonemptyprimary for eachunit, uniqueunit IDs, perunitduplicate/overlap/foreign/stale/hash/primary-nonteaching checks retained. No semantic approval from coveragecounts. Preserve current V6prompt/schema/messages byte-for-byte for frozenjob; no prompttuning/newcritic/document-specificrule. Synthetic role regression and exact saved response must turnRED→GREEN, missing/foreign/stale negatives stayRED.

Completed-response replay is currently intentionally unavailable for this new plan kind. Reuse existing owner/source/route/request/claim-bound quarantine recovery, extending ONLY V6 review plan + structured_shape + same closedsemanticformat and storedV6policy. Realdecoder must revalidate exact original rawbytes/currentformat, no network/modelrequest and no directDBstatus rewrite. APIeligibility, replayclient and coldownedpath tests must reject wrongphase/stage/source/user/job/route/wire and incomplete/mutated receipts. Originalinterruption remains inhistory; normal scopedendpoint mayauthorize a new delivery only after exact97runtime andofflineactualreceiptverification. Root owns appfixes; modulewriter owns isolatedreplaytests. Production90 andcustomerdata unchanged; DeepSeekapproved$1spent0. New97patch/CI/image/DEV required before recovery, not livehotpatch.

CHG-L97A LOCAL verification 2026-11-11T20:19:01.210781+00:00: exact native96 saved plan accepted unchanged; all five request-producing functions BYTE_IDENTICAL to committed96. Replay narrowed to V6 stored policy/structured_shape with original owned claim, request, route, schema and raw-body guards. New29 tests and critical42selectors+gate151PASS9.66s; full8154PASS/1skip7warnings80.12s. Baseline1004/2174PASS after test-fixture-only F401/F811 annotations; initial linter failure retained. Independent static review no material defect, DEV recovery remains NOT_VERIFIED; no new model calls. Candidate97, production90 unchanged.

CHG-L97A delivery recovery 2026-11-12T00:56:07.599725+00:00: old CI43095441707 still queued/zerojobs >4hours and not cancellable. Proposed BEFORE Git action: one allow-empty same-tree commit/push event on reviewed97, preserve oldattempt and verify identical Git tree. No application/prompts/settings/model calls; full8154/critical151/baseline remain exact-content evidence. New exact-SHA CI and attested image still required, no gate bypass.

RUN-native97b planned 2026-11-12T00:59:02.806464+00:00: same reviewed97 tree9e487befe49bbc09413f24c55d3135b99d33dce7/new event SHA45b672422f3c53363da80abb8f96241497d0bbee. Native standards continuation of7a93a379-f3d0-4ac7-991c-215e2b5b6cff uses exact retained96 plan after ordinary authorization, no fresh standards admission. Then fresh full PDF and cash through sole normal DEVworker on Luna6/HIGH; approved working hashes8f/ea0b/3c and source packets9e/1db4/ef7 unchanged. MatrixH18/native-acceptance-matrix96.md applies; no targeterrorhints/manualcoursefixes. Actualmodels, fresh/replay calls, tokens/time/semantics pending and recorded percase. Three full GO before separately approved DeepSeek1USD/spent0, protected production/live onlyafteracceptance. CI43130944858 now actually running; old43095441707 remains historical stalled, no rerun ofold.

### CHG-L98A — proposed BEFORE bounded saved-response experiment: preserve source adjacency and remove conflicting novelty task

2026-11-12T01:30:58.044385+00:00: Native97b samejob restored correctly: replay audit matches originalraw9d5f45..., 0newplanattempts,7freshLuna6/HIGHcalls145083IN14359OUT; full8stage usage170608IN15454OUT, continuation528.359s. Fivebodies/20cards independently+root NO_GO: author replaces regionaldirectorate threshold owner with branchcity; bodyeditor leaves it. More decisively, cardseditor replaces already source-correct approval-status question with unsupported new positive prolongation procedure. Thesearemodel-semantic outcomes, not transport errors; originalcourse/history preserved. PDF/cash/DeepSeeknotstarted.

PriorL94B successful3L body-only repair, L96A/B repeated whole-source review misses, L96D rejected literal bodycompiler, L96E/F source slices and nonredundancy transfer reviewed. Source owner IS present in original rows and slices; no missing-fact causal claim. V6 editor physically removes complete source_blocks and instead receives line/br fragments each interrupted by metadata. This is a presentation gap, effect unproven. Cards prompt orders revision of repeated skill checks while contract offers only same-ID replacement/min3cards; saved correct->unsupported replacement is verified, the model reason remains hypothesis.

ONE paired-source-input control on exact retained FINAL97 course: existing two isolated addressed editors, no newcritic/no semanticregex/no author regeneration/no known-errorhint. Replace fulltext slice duplication in editor input by ordered COMPLETE typed original source blocks; retain thin exactslice index/plan for navigation. No paraphrased source authority and no literal source copied into learner bodies. Remove mandatory dedup/rewrite goal; keep correct source-grounded cards even when similar, edit only demonstrated source errors. Existing source/draft/ID/anchors/media/3-4 guards unchanged. Laboratory request transformer only initially, selectedV6 frozen prompts unchanged. Realproducer/client/schema preflightbeforecalls; two Luna6/HIGH calls only, then independentall5bodies/20cards+unchangedpeers QA. Compare saved currenteditor outputs aszero-cost baseline; not rerun known failed baseline. Ifsuccessful, integrate through newfrozenpolicy with actual transport/owned/coldreplay tests before DEV, not silentV6 wirechange. BudgetDeepSeek1USD0spent.

CHG-L98A actual LOCAL:2gpt6LunaHIGH calls60626IN4610OUT/90.813s, no authorcalls orknownerrorhints. Bodyroleadds detailedIIchecking butleaveswrongbranchowner; cardsnoedits. MainRDMiss remainsNO_GO. Simplereadableinput alone isREJECTEDassolution, notselectedV7. Post-response helperKeyError in diagnosticmaterializer(omittedreviewkeys) occurs AFTERbothvalidresponses saved; correctedofflineonly, no repeatedinference. Newmodeloutputsandfailedrunpreserved. IndependentthirdadjudicationofprolongationQ saysvague/advisory, notprovennewapprovalduty(noexplicitagain); rootretains concernbutdoesnotclaimfalsematerialfailure. L1indisputable andstillblocksGO.

### CHG-L98B — proposed before focused-role control
2026-11-12T01:39:18.662607+00:00: L94B useful3L body-onlyeditor didrepairscope; global5Lreview repeatedlymissesdespiteallfactsavailable. Beforeanynewappcode, test SAMEexistingteachingrole on FIRST semanticunit andits literalprimary/parent/dependency closure, no otherlesson/cards and no suppliedfinding. Selectfirstunitbyplanorder, not modelcontentpatch; this is focuseddiagnostic, notfullcourseGO. ONEfreshLuna6HIGHbodycall, cardsrolepureunchangedno-op; no newcritic/schema/cityrule or authorregeneration. If useful, evaluateautomaticallunitreview usingretaineddata beforechoosingfrozennewpolicy. Removeconflictingnoveltypressure onlyifintegrated; currentselectedV6 unchanged. Threefullnative/DeepSeek/production remainOPEN.

CHG-L98B actual:1freshLuna6HIGH17304IN1874OUT38.032s, savedfirstunitbodycontrol stillstatesbranchcity; moreoverexpandedtext. Hypothesis unitfocusalone REJECTED, notintegrated. Complete3stage/rawoutputs preservedH20; no fullregeneration/nativechange.

### CHG-L98C — proposed source-only comprehension diagnostic, no draft
2026-11-12T01:48:25.681565+00:00: Needdistinguishsourcecomprehension fromdraft-confirmation bias, notrepeatglobaleditorprompts. Reuseexisting practical_source_semantics registeredreadformat(actor/action/object/conditions/limits/literalquote) on firstsemanticunit currenttypedliteralprimary/parent/dependencies, no course/text/findings supplied. PriorL96A sourceoutline groups topics, not relationships; old source_semantics module retained but notcalledbyV6. ThisONEcalldiagnostic doesnotrestoreoldcritic/timeheuristics or declareparaphrasednotes normative. Ifsource-onlyreaderalsoreplacesliteralqualifier, presentation/confirmation hypotheses notsupported; ifcorrect, testdraftcomparisonagainstindependentreading withoriginalsourceavailable asauthority. LOCALregisteredproducer/client shape beforecall; anyoutputnottruthwithoutsourceQA. Noappcodechanges; DeepSeek1USD0spent.

CHG-L98C first-unit source-only result:1Luna6HIGH12018IN2304OUT44.656s. Independentreadingpreserves limitsFORRD inconditions/limits, contrastingwithdraftpresenteditors. Italso proposesAND/ORuncertainty fromenumeration, whichrequirescontextadjudicationandisNOTautomaticallyhumanblocker. ReadingisnotnormativeauthorityandnotfullcourseGO.

CHG-L98D proposedbeforecalls 2026-11-12T01:53:55.960011+00:00: expandexistingregisteredsource-onlyreadtoFULLcurrentapproveddoc withapprovedinterpretationcontext, thenpassitsfalliblereadingalongsideoriginalsourceintoexistingtwoaddressededitors of retained97course. Threecalls total(1reader+2editors), no authors/newcritic/semanticregex; previoussource-onlytopicoutlinehadnorelationshipfields, this reusesold practical_source_semantics READ only, notitsverification/repaircycle. Questionnoveltydriverremovedas98A. Compareall5bodies/20cards anduntouchedpeers; ifnoimprovementdoNOTintegrateV7. Scopekeep/remove remainsnewreviewpolicyrequired, V6frozenmessages unchanged.


CHG-L98D actual LOCAL: full source-only reading (no draft/findings)15416IN7283OUT134.313s; same two addressed editors74487IN5333OUT102.406s. Total3freshLuna6/HIGH89903IN12616OUT236.719s. Model removed wrong branch-city owner in L1, preserved four peer bodies and all20cards byte-identically. Independent full5L20Q practicalGO, source-only reading is fallible (23/24quotes custodyvalid, semantic truth not implied). Earlier prolongation-card material allegation withdrawn: vague/advisory, no demonstrated requirement to repeat approval. Original native NO_GO retained, this local result does not update native course/acceptance. H21/source-first-reading98-20261112/edit/standards.

### CHG-L98E — proposed BEFORE implementation: frozen V7 independent reading before draft

2026-11-12T02:05:53.526703+00:00 Prior L96A topic outline and L98A/B editor-only/isolated-unit controls missed owner; L98C/D source-only actor/action/object/condition reading plus original-source comparison fixed saved97 course without hints. Restore existing practical_source_semantics READ contract only; do NOT restore its verifier/repair loop, temporal heuristic, literal learner-body compiler or coverage worksheet. New frozen V7 policy/stage groups; V6 prompts, formats and recovery remain unchanged. Plan -> ONE full source-only reading -> per-unit author -> existing two addressed editors (N+4stages). Approved source and decisions remain authority; reading is fallible assistance with literal-custody flags, not approval. Unit authors receive only rules whose refs intersect their PRIMARY refs; original dependency context remains available. Editors receive original ordered typed blocks, thin slice index and complete reading; source-reading uncertainties never automatically become human blockers. Remove forced duplicate-card rewrite task only in V7, retain correct similar cards. Preserve IDs, delta anchors, source/media custody, ordinary persistence, history and cold replay.

Root owns registrations/router/service/transport/version/critical manifest/docs; bounded writer owns new simple_course_editor_v7.py and isolated synthetic tests only. Verify actual producer+managed/cloud decode+owned/cold replay before inference, previous V6 tests unchanged. Then three fresh full native V7 DEV Luna/HIGH courses, independent full source/accepted standards comparison, DeepSeek approved1USD (spent0), protected prod/live only if GO. No source/customer/billing changes.

CHG-L98E finalLOCAL 2026-11-12T02:17:15.899641+00:00: frozenV7 registered through actualrouter/service/transport. Full8178PASS/1skip7warnings79.88s; mandatory45selectors174PASS10.79s; quality1004/2174PASS. Actualmanaged/cloud owned/cold replay proves no repeated completed reader/author/editor calls. Independent runtime review no material defect; V6 requests/recovery unchanged. CodeGraph2554files/Graphify35091nodes118291edges2592sources, READY b3daa9d4. H21/local98-freeze.json; original failed/version/EOL/manifest attempts preserved. Preparing98commit/DEV only; threefullnativeV7Luna/DeepSeek/production gatesOPEN. No freshmodelcalls/businesswrites.

RUN-native98 PLANNED before calls: candidate6b875a216f8204c22d1b227f0f86ffc1d4e82bbb/0.11.98 frozenV7; exact DEV/soleVMworker gate required. Three separate full courses standards working8f/packet9e, PDFworkingea0b/packet1db4 and cashworking3c/packetef7, approvedversions unchanged. Luna6/HIGH; plan+independentreading+Nauthors+2editors, no knownerrorhints/manualpatches, complete source-owned images required. MatrixH18/native-acceptance-matrix98.md frozen; intent andactual stages/usage/time/model/hash/independentwholecourse QA eachcase. Old restored97job not relabelled98; differentsemanticpath warrants freshacceptance. DeepSeekadditionalUSD1spent0 gatedonall3GO; protectedproduction/live onlyafterDeepSeekGO.

DEV98 exact6b875a216f8204c22d1b227f0f86ffc1d4e82bbb/0.11.98 RELEASE_OK: CI43140394792, attestedbuild43141158052/image86b3f5b80eb53ef83a2a399f642ea4e0b5e73acd9e3f1c8471dabc212feb6402. Renderdep-dbqi6srbc2fs73df7ao0live, Verceldpl_CGtwCdMsJBjP65KKMpqCCmZ1TH1vREADY/Hobby, soleVMworkerdbc047baf851a67b82e50598b1cc3407582be591f8154d92e5d7d809abba0f96/env7bd07d177b78529cce41a773030cfb8325245b45977ef5e64af53bcf90a61ff0 restart0/unless-stopped;186files+SSHproof/free6.26GiB. Old97b warmstoppedexit0retained rollback; protectedprod projection unchanged. Native98standards4874fefe-c3c4-4e7c-b226-fbbe904291dd onePOST running, no duplicate. Threecourse semantics andDeepSeek/prod gates stillOPEN. Before protectedprod, docs/releases/v0.11.98.md must be created and final exact-SHA CI/image validated; runtime-equivalence proof required if finalcommit changes docs only.

RUN-native98-standards completed4874fefe/course24930130:6L23Q/10actualLuna6HIGHstages210550IN19292OUT847.907s; independent+rootFULL semanticGO, no manualcontentpatch. Freshauthors+editors correctRDowner andhandover/liability, notjustoldretainedrepair. Originalapprovedsource/hashunchanged. Knownkeptthresholdgapstillpersistedsource_holdTRUE, notworkflowcleared; legitimatecontextualunclassifiedgap lesson/question, no fabricatedcategory. Aggregationcardnoquote is deliberate _question_quote(noncontiguousSRC2+SRC6), notunsupportedanswer/falsecitation. Threecourse/provider/releasegatesopen; DeepSeekUSD1spent0. H18/native-dev98-standards/{complete-read,private-checkpoints,model-usage-proof,root-semantic-verdict}.


### CHG-L98F — proposed BEFORE code: isolate cloud consumer from optional DEV private SSH bridge

2026-11-12T03:05:26.624776+00:00 Native98 standards full6L23Q semanticGO. PDF41aaf73c remains ingestion before any observed model attempt. Actual soleworkerdbc047 has14restarts; sanitized74supervisor markers prove ssh_start_failed_network_connect_timeout /exit255 beforeconsumer; latest tunnel connected. Kernel load0.20,7.9GiBavailable,6.26GiBdisk; production90+DEV98HTTP200. OOM not demonstrated(oomfalse/no retained OOM events); do NOT raise memorycap or blame Luna. Canonical readprogress timeout is observed separately; one kernel diagnostic first used invalid CLI mode readonly (never remote), preserved then corrected toreviewed mutation-mode read-only Python.

Prior DEV-BROKER-IO-001 onlyboundsRedisI/O, doesnotuncoupleprivateSSHavailability. Existing dev_private_model_runtime alwaysstartsSSHbeforeconsumer andkillsconsumer onSSHloss, includingVMtopology whereLuna connector is independently reachable atbridge19000. Keepenabledstrictbehavior onRender/API anddisabledexecbehavior; onlyexisting vm-development-worker +worker role gets optional bridge availability. No newenvsetting/providerroute/fallback/model/reasoning/billing/resourcechange. Validatekey/hostpin/role/foreignlisteners asbefore; childneverinheritsSSHsecrets. Transient private-tunnel startup/loss mustreportdegraded andleavecloudconsumeralive; finitebounded reconnect usesonlysamepinnedendpoint, neverforeignlistener/unknownservice. Exhaustionstaysexplicitlyunavailable, notwholeconsumerrestartloop. Security/configfailures andforeignlisteners remainhard/quarantined; allownedchildren/SSH correctlyreapedonexit/signals. PreserveOCR/embeddingloopbackURLs andexistingproviderorder; do not claimtheiravailability or runnewingestion/paidfallback asproof.

Writer owns supervisor +itsisolatedtests; root ownsopsrecovery/registrations/docs. Firstprove0PDFmodelruns/pendingclaims andcurrentconsumeridle/oldjobpredateslastboot; fence only ownedlostdelivery usingexisting service(notrawSQL), preserve reservation/history, thennormalAPIresume SAMEjob afterexactnewDEVworker. Ifanypending/unknownprovideroutcome, stopratherthanreplay. Generator apps/runtimeprompts V7 unchanged: preserve fullstandardsGO by exactengine/build-inputequivalence, notnewmodelregeneration. Addrelease98notesbeforefinalcommit. NewCI/attestedimage/soleDEVhandoff andcontinuedthreefullcourses remainrequired. DeepSeekUSD1spent0; productionunchanged.

CHG-L98F root review refinement BEFORE correction: actualmarkers includeunclassifiedssh_start_failed_exit_255_diagnostic_bytes_255. Merely catchingrecognizednetworkcodesstillkillscloudconsumeronobservedcase. VM-onlyoptional mode mustquarantine PRIVATEbridge onunknown/auth/hostpin SSH-start failures AFTER structurallyvalidcredentials/role/pinconfig, ownedprocesscleanupandno foreignboundlisteners. DoNOTaccept/retrysecurity/unknownfailures; reportunavailableandkeepindependentcloudconsumeralive. Onlyknownnetworktransientcodesreceivefinite reconnect. Foreignlistener/localbindconflictandinvalidlocalkey/env remainfatal. StrictRender/APIprofilesunchanged; no newproxy/providerfallback. Existingcontainerprocess-isolationassumption/pollingTOCTOU documentedwithoutinventingadversarialinfrastructure.

CHG-L98F independentreview correction BEFORE code: classify actual live SSH exit diagnostics before stop, do not blindlyretry unknown/auth/hostpin/localbind asgenericconnectionloss. Same optionalquarantine/fatal/retry semanticsand liveexit regressionsrequired. Rootclarifies finitebudget:3supervisorrecoverysessions retainexistingstart_forward singlepreauthreset/closedretry, thereforeat most6actualpinnedSSHstarts afterinitialsession. No promiseof3rawSSHlaunches; addactualspawn-countcaptest andpreserveoldstrictstartupfunction. No additionalmodelcalls/providerchanges. NativePDFreadonlyproofpending_model_stageTRUE/generation_runs2/active_tasks0, so no rawstatusreset/automaticrepeat: inspectexactownedpendingreceipt andknownupstreamoutcome first; normalresume onlyeligibleguardedrecovery. Originalworkerstart02:58 laterthanjobstarted02:48.

2026-11-12 PDFunknownfence98: ordinary POSTabandon-unknown executedONCE andAPIreadbackstatus=abandoned/stageabandoned, cost/outcomeUNKNOWN, journal/reservationpreserved. Post-successhelperassert incorrectlycomparedAPIstatuswithDBfailed; correctedofflineusingretainedresponse, NO repeatPOST. This repeats APIprojection-vs-DB enumclass; beforefutureopsassertions useAIJobResponse projectorandactualschema. Modelcompletedresponses0retained, pendingclaimnotcleared/relabelled; samejob cannot safelyreplaywithoutproviderresponse. Nativefirstattempt remains unaccepted; onefreshPDFadmission onlyafterfixedruntime andalloldworkfenced.

CHG-L98F LOCAL 2026-11-12T03:23:00.656880+00:00: actualSSHtimeout/exit255 caused14DEVworkerrestarts, notprovenOOM/modelerror. FixedVM-onlyoptionalbridge; strictRender/API anddisabled behavior unchanged. Knowntransients3sessions<=6SSHstarts, unknown/auth/pin quarantinedwithoutretry/consumerrestart; localkey/config/bind/foreignlisteners remainfatal. Nativehandoff/degradedcloud continuity stillpending. Ops156PASS2skip1.76s incl73supervisor tests; baseline1004/2174PASS; independentreview no materialdefect. Source appstree 850d0e9860af372cfd08165e5b9f40c948895c3a EXACTsameas accepted6b875a21; keepstandards6L23QGO, no newauthor/criticcalls. NavigationREADY23918e61. Release98notes+datedchangelog prevalidated. PDFoldjob ordinaryabandonUNKNOWN outcome/cost/pending/reservation retained; onlyonefreshacceptanceafterfixedworker, notmanualpendingreset. DeepSeekUSD1spent0; prod90unchanged. H21/ops98r-freeze.json andH18/dev98-*.executed.json.

CHG-L98F rollouthelper correction BEFORE retry: initial worker-start98r rejected old RestartCount0 assumption despite exact retained14 knownrestarts; it stopped BEFORErename/create. Independentstateinspection confirms olddbc047 cleanexited0/restartpolicyNO/count14,0DEVconsumers/newworkerabsent/rollbacknameabsent/produnchanged. New exacthelper binds previousRestartCount toidentity.previous_worker_restarts=14 (not>= andnotnewworker0); add executable ASTguard positives/negative0/13/15/foreignstate. Preservefailedreceipt, distinctrecoveryfilename/correlation; no blindretry/modelwork.

RUN-native98r-pdf-f4853681 continuation001 PLANNED beforePOST: originalfullrun732.672s safelyyielded at9/20; APIinterrupted/abandonfalse/retainedresponse_replayfalse, completedplan+source-read+7authors checkpointed. Samejob/source workingea0b/packet1db4/modelLuna6HIGH/route unchanged. Useordinaryresume endpoint, no newlogicalcourse/admission/quota/modelversion. Completed9stage groups mustreplaywithoutPOST; futurefinalownedmodelproof/log signaturesmustshow no repeatedcompletedattempt. Originalterminal/failedharnessexit preserved, continuationwritesnewsubfolder; no forceclear/modelunknown replay. NativecaseuniqueID f4853681 disambiguates inheritedhelper run_idlabelnative98-pdf (originalunknown41aaf73c isseparateabandonedcase).

RUN-native98r-pdf-f4853681 actual2026-11-12T04:15Z: same job completed course191114ef-0d02-42b1-b18d-a3818460e47c,16L63Q,20unique Luna6HIGH stages600226IN39339OUT; initial732.672s + continuation723.813s, wall1621.739s includes human inspection gap. Each of20stage signatures has exactly ONE managed phase=attempt; completed9stages were not regenerated. Source/role/route/custody and authenticated fullcourse read PASS. CONTENT NO_GO: source3.2.1 qualifies microcredit purpose; lesson ecf3762e and card8342bfaa change qualifier to person. Independent initial blindGO withdrawn after source-grammar counterexample; both observations preserved, not counted as blind detection. Reader copied clause but conditions.applies_to named appraisal event, not qualified entity. No manual patch or fresh course to hide failure. Cash/DeepSeek/prod gates remainOPEN; DeepSeekUSD1spent0.

### CHG-L99A — proposed BEFORE saved-response experiment: explicit qualifier referents in existing source reading

2026-11-12T04:16Z: Compare L98A/B failed generic/isolated editors and L98C/D source-first improvement; L98E already preserved source-first reader but its free-text condition contract permits copying a multi-entity clause without identifying the restricted entity. New bounded hypothesis: same source-only role and same schema must express each qualification with explicit source noun/entity in applies_to/expression, separating independent conditions and preserving exact quote. No domain-specific noun/city/rate rule, source edits, semantic regex, new critic, schema or loop. Source uncertainty only when referent truly undecidable, not when a model omitted analysis.

LOCAL control planned RUN-L99A-pdf-retained: approved PDF ea0b/packet1db4, native98r16L63Q retained final course; ONE fresh full-source reader with generic referent instruction and SAME two addressed editor roles on retained course. No known-error examples or target IDs in model input. All good peer text/cards preserved unless model establishes a source error. Three Luna6HIGH calls max for this control, actual request/response/usage hashes retained; no fresh authors/native admission/business writes. First offline reconstruct exact native V7 result/producer format before external call. If source referent or resulting scope still wrong, reject hypothesis rather than integrate/repeat. Native selectedV7/DEV5ae/prod90 unchanged until measured saved control and integration gates.

RUN-L99A-pdf-retained actual2026-11-12T04:27Z: offline exact20stage replay/request/response digests and persisted16L63Q practicalcourse equality PASS after canonical READONLY fullpreparationexport; no setup inference. First fresh reader request c90d3903 returnedHTTP503/20bytes after approximately270s, no structured result retained; editors NOTcalled. Outcome/content and usage UNKNOWN, not rejected semantic hypothesis and not zero cost. Helper failed to retain short error body, so timeout classification from installedcode/bodylength remains inference until actualruntime proof; do not label capacity or retry identicalwire. OriginalfailedfolderH22/pdf preserved, no newapplicationversion/nativejob/prodaction.

CHG-L99A refinement proposed BEFORE distinct second control: preserve complete original approved source for every role; source reader should use minimal literal support for EACH explicit relation instead of copying whole multi-rule source paragraphs into a second outline. Its output is navigation to original evidence, never replacement authority. Existing source-read quote contract allowed copying nearly whole document (native98r11762output/274.218s), which obscures entity binding and approaches existing300s route deadline. Add generic minimal-sufficient exactspan guidance, no output truncation, numerical cap, domain hint or reasoning change. New LOCAL input/wire/folder/runID mandatory; previousunknowncost retained. Before any distinct request verify prior connector operation idle, exact installedrunner/server and runtime deadline; preserve ALL nonsensitive failure response bytes on first failure. Same maximum3calls, no authorregeneration/businesswrites. Do not integrate until semantic evidence exists.

RUN-L99A-pdf-retained-r2 actual2026-11-12T04:35Z: distinct wire d2f51178 returnedHTTP503 with retained exact body error=timeout after285.625s,0completedreaderresponses/0editors. Cost/partialworkUNKNOWN; no semantic result to accept or reject. H22/pdf-r2/001.failure-body.bin SHA b3e8d2a preserved. Two full-document reader attempts exceeded existingconnector deadline; STOP this global-reader control branch, no third global attempt, model switching or deadline/plan changes. Prior native274.218s reader success does not establish timing reliability on larger source work.

### CHG-L99B — proposed BEFORE bounded unit control: retain source-first comprehension at semantic-block scope

2026-11-12T04:36Z: Preserve successful L98C/D independent source-before-draft reading and V7 source custody/editors, but move reading to the semantic unit's complete primary/parent/dependency closure, not whole-document relationship transcription. L98B failed unit REVIEW with an already misleading draft; L98C independent unit source-only reading succeeded. Therefore do not replace reading by a generic author slogan or another critic. Proposed production graph, ONLY if measured: plan -> for each unit independent source read then author -> same two addressed editors;2N+3meaningful calls, no repair loop/global semantic transcription. Explicit source referents use existing format; exact source authority and fallible readings remain distinct. Preserve frozenV7 groups/messages for old jobs, source/route/wire/owner custody and cold replay. No new semantic regex, count/size cap, output truncation or reasoning change.

LOCAL diagnostic RUN-L99B-pdf-unit3-retained PLANNED: select original automatic plan unit ordinal2 (zero-based) containing failed applicability clause; this selection is ROOT diagnostic, not blind whole-document detection. Give reader only that unit's original literal closure/current decisions, no existing lesson/card/finding. Merge this fresh reading with retained other readings, then SAME2global addressed editor roles on complete retainedFINAL16L63Q. Max3freshLuna6HIGHcalls, no authorregeneration or businesswrites, exact new input/folder/runID, allgoodpeercontent preserved. First offline ownership/closure/schema/prepares and20originalnative requestdigest reconstruction. If relation or editor correction fails, reject measured hypothesis rather than claim implementation. New all-unit policy/native3course acceptance stillrequired before release.

RUN-L99B-pdf-unit3-retained actual2026-11-12T04:43Z:3successfulLuna6HIGHcalls218895IN6540OUT/128.437modelseconds,16L63Q byte-identical/no edits. Scopedreader38.453s/16147IN1961OUT fitsdeadline butEXPLICITLYbinds condition to person,0uncertainties; bothglobaleditorskeepwrongscope. SemanticNO_GO, hypothesis that source-only smallview+explicitentity demand suffices REJECTED, doNOTintegrate2N+3policy on this evidence. No native/provider/productionchanges. Readeralso reportsunnamedactor: existingclosuredoesnotinferallproseparentchapeaux, asindependentreviewwarned. Preservefullsourceeditors anddoNOTcallstructuralclosure semanticallycomplete.

### CHG-L99C — proposed BEFORE one-call source-linguistic diagnostic

2026-11-12T04:44Z: Rootdistinguishedactualsource qualifier using original grammaticalagreement, whileL99Breader picked adjacententity despite instruction toexplicitlynameentity. Test ONE source-onlyunitread withgenericrule tobindrelative/participialqualifiers accordingtooriginalcase/gender/number/prepositionalrelationships BEFOREparaphrase, andnotrepairagreementbychangingreferent. No domainnouns, defectexample, existingcourse/card/finding ortargetanswer in modelinput. Sameunit3selectionisdeclared targeteddiagnostic, notblindfull-documentdetection. Samecompleteoriginalunitclosure, existingformat/refguard, Luna6HIGH/deadline/outputunchanged. Newfolder/runID/wire/raw/usage; STOPafterreaderresponse forindependentsemanticQA BEFORE anyeditorcalls. Ifwrong, no automaticeditors/repetition/integration. Ifcorrect, onlythenreviewwhetherretainedtwoeditorsuseit; existingV7/DEV5ae/prod90 unchanged. This tests languagecomprehensionrole, notcode-basedsemantictruthvalidator.

RUN-L99C-pdf-unit3-grammar actual2026-11-12T04:48Z:1Luna6HIGHcall16210IN3754OUT/70.485s; sourceunchanged, no course/finding/hint inmodelinput, plannedunit3selectiontargeted. Readercorrectlybinds entrepreneurial-purposequalifier toMICROCREDIT; priorL99B assignedPERSON. All17derivedrulesreadroot; thisisTARGET-RELATIONGO, NOTnormativecertificationofreading. Two ellipsisquotes markedcustodyFALSE, actorunknownbecauseunitclosuredoesnotincluderolechapeau; copiedclause/scopeloss canstilloccurinothernotes. Fulloriginalsource remainsauthority, neverrelabeltheseprovenanceflagsvalid. 0editors/author/nativecalls. H22/pdf-unit3-grammar/{reader-result,001response/value/usage,summary}. ProposednextRUN-L99C-pdf-unit3-grammar-edit: revalidate/reuseEXACTsavedreaderwithoutnewPOST, mergetypedfalliblenotes, SAME2globaladdressededitors onORIGINALretainedFINAL16L63Q; max2freshcalls, priorreaderusagereplaynotnewspend, fullsource/peersQAafter. Noappcodechangeuntilmeasuredcourseoutcome.

RUN-L99C-pdf-unit3-grammar-edit actual2026-11-12T04:54Z:2freshLuna6HIGHcalls204810IN5214OUT/101.281s, existinggrammarreadreused0newcalls. Bodyeditorcorrected3othergroundedphrases(traininglist/securitycredentials/liability); cards0edits. Targetlesson+cardstillwrongpersonscope =>semanticNO_GO despitecorrectsourcereadingavailable. DoNOTclaimgrammarreaderalonefixeseditororintegratenewpolicyyet. EarliernativeNO_GO andoldpeercontentpreserved; current3newaddressedchanges aremodeleditswithrawcustody, notmanual. H22/pdf-unit3-grammar-edit/{diff,result,summary,retained-reading-receipt,001/002raw/value/usage}.

### CHG-L99D — proposed BEFORE final bounded comparison-role control

2026-11-12T04:55Z: Source comprehension nowcorrectonpreservedinput; remainingfailureisatdraftcomparison. Existing V2 PROSE_REVIEW_INSTRUCTION explicitly demanded comparing source/draft formulations and concrete changed applicability; V7 _BODY/_CARDS retained only broad actor/action/condition commands and canacceptmatchingtopic despitechangedbearer. Restore a GENERIC comparison operation in SAMEtwoeditorroles: independentlyidentifyqualifierbearer inoriginal andactualdraft, respectgrammaticalagreement, compareincluded/excludedcases, repairmaterialdifferences despitecorrectmainaction/sharedvocabulary/citation. No domainnouns/defectexample/targetIDs/knownanswer supplied, no newcritic/regex/semanticvalidator/schema/rolecount/model/effort/deadline. This differsfromL98A/B: actualcorrectindependentreading+explicitcomparisonoperation arepresent, notjustfocused/genericreview.

RUN-L99D-pdf-grammar-compare PLANNED: revalidate/reuseEXACTsavedcorrectgrammarread (0freshreader), retainprior3validmodelbodyimprovementsaftercheckingcachedreceipt/basechain, then SAME2editorswithnewgenericcomparisoninstruction,2freshLuna6HIGHcallsmax. Newfolder/wire/runID, allraw/normalizedcustody/time/usage/diff; noauthor/nativeadmission/manualpatch. Noapplicationintegrationwithoutactualtargetcorrection/fullpeerQA. FailuresremainNO_GO, no thirdidenticaloldeditorrun.

RUN-L99D-pdf-grammar-compare actual2026-11-12T05:04Z:2freshLuna6HIGHcalls205009IN5340OUT102.672s. Bodymodelcorrectedactualqualifierreferent inlesson2 andclarifiedapplicabilityofwhole dossierlist inlesson7;63cardsunchanged. Prior3validmodelbodyimprovements retained viaexactcachedresponsesreplay, notmanualpatch. Root+freshindependentTerra6.1 all16L63Q contentGO onoriginalsource, LOCAL ONLY. CardHOW-method isadvisoryperson-wording, notdemonstratedwrongaction/key: independentlyapplicable3.2.2+3.2.5 supportitsanswer, anditdoesnotassertentrepreneurexclusion/WHENmandatory. EarliernativeNO_GO remainsvalidforwrongLESSON; doNOTforceadvisorycardrewrite orclaimenginefixed2materialitems. Targetedreadselectionnotblindwhole-docdetection; modelinputsnevercontainedknownfinding/targetanswer. CompleteLOCALpositivechainincludes1grammarreader+2priorvalideditors+2comparisoneditors=5successfulcalls426029IN14308OUT274.438s; reusedoriginal20nativestages arenotnewspend. FailedL99B3calls and2globaltimeouts remainseparate. H22/pdf-grammar-compare result/diff/fullquality/raw/usage, independentreview saved_course99_independent.

### CHG-L99E — proposed BEFORE application implementation: freeze measured block-reading and concrete editorial comparison as V8

2026-11-12T05:05Z: TransfermeasuredL99C source-reading grammaticalreferent operation andL99D concrete source-vs-draft comparison. PreserveL98C/D successfulindependent source BEFORE draft, L94/95 addressedraw/normalizedcustody/nullfixes, stable source/lesson/question/media IDs, currentdecisionsfilter, originaltypednormative/exampleorigin, literalparent/table/authenticatedreferencescope, globalfullsourceeditorauthority, keepgoodcards andcooperativecoldreplay. RejectL99Aglobalrelationshiptranscription (2timeouts) andL99B explicitentity-onlyreader (semanticNO_GO); doNOTsubstituteanothercritic/sourceworksheet/semanticregex/primitivecountcap/outputtruncation/effortdeadlinechange.

New frozen V8 paralleladapteroverexistingV6 (notV7mutation): plan -> perunit ownedliteralprimary/support/parent/authenticateddependencyclosure independentreader -> sameunitauthor -> SAME2globaladdressededitorswithmeasuredcomparisoninstruction,2N+3logicalstages. Reader instruction/payload/format equivalent to measuredunit-grammar99 (rootno domainhints), narrowrefenum/consumerforeignrefguard; readingsremainfallible, falsequotecustody staysFALSE, uncertaintiesnotautomatic humanholds. Aggregatewithdeterministicunit/plan/selection provenance, noR1collisions orsemanticdedup; originalwholeapprovedsourcealwaysavailabletobothglobaleditors. DoNOTclaimclosureinfersallimplicitproseparents. Newpolicy/groupidentitiesbindunit+plan+selection; frozenV7andearlierrequests/recoverybyteidenticalforoldjobs. Rootownsregistry/router/service/transport/progress/version99/criticalmanifest/docs; modulewriteronlynewv8module+tests. Beforeinferenceverifyactualproducer/managed/cloudownedseams andcolddone-read/author replay, wrongscope/shape negatives, V7retained20requestdigestssame, fullmandatorylocalgates/graph. ThennewexactCI/image/DEV andTHREEfullcourses onLuna6HIGH, independentfullsource/reference QA, finalDeepSeekapprovedsameUSD1 andprotectedprod/live onlyifGO. Noappversion/readinessclaimbeforetheseactualgates.


CHG-L99E implemented LOCAL candidate99: frozenV8 adapter and actualfresh router/service/owned custody registries connected. 2N+3 stages, independent original-unit read before author, measured grammaticalreferent and concrete applicability comparison transferred. Exact20savedV7requests+final16L63Q replayed unchanged; V8unit3reader messages/schema equal measured control (app99-offline-proof.json). Realmanaged+cloud assembled22PASS, module3PASS, critical193PASS, full8203PASS/1skip7warnings123.94s, baseline1004/2174PASS. Firstfull9FAIL were stale fresh-admissionV7 expectations only; updatedfresh expectations, existingstoredjobpolicies unchanged. Independent reviewer caught missing V8 practical_author_transport custody registration BEFORE native calls; fixedexact patterns, finalreview no material registration/recovery issue. No freshmodelcalls since retainedcontrols. Fullnew3nativeLuna/DeepSeek/prod gatesOPEN; no semantic claim from tests. Navigationfirstprepare refused because fresh-admissiontestsource changed duringbuild; no receipt accepted, secondfrozenprepare underway.

CHG-L99E frozennavigationREADY: CodeGraph1.6.2/2558files; Graphify0.9.105/35145nodes118498edges2596sources, excludedPathAuditPASS/zeroLLM. Firstsourcechange refusalretained, secondfrozenbuildaccepted. Finalunit8203PASS1skip, critical193PASS, quality1004-2174PASS; .release-evidence/explicit-referents99-20261112/local99-freeze.json. PreparingGitpublication99only; DEV98r/prod90 unchanged.

Candidate99 releasecorrection: CI43161267524/5775fd77 ran, no schedulerstall. Versiongatesfailed because root omitted webmanifestbump98->99. APIunit/fullcontentcode notfailed. Canonicalreleasevalidator+20version/workflowtests nowPASS; only webversionmetadata+agentjournal corrected. OldCIcancelrequested toavoidunusedintegrationwork, no imagebuilt/deployed/modelcall. Correctivecandidate keeps99/V8 andsamefullunit+criticalproof, newexactCI/image/runtime required.

Candidate99b CI-contract correction: f2d67e20/CI43161748537 cancelledaftercompletedKBcontract failure; exactengineapps/api/packages/infra/scriptsops/deploytrees equal5775fd77 (8203unit/193journeyPASS). scripts/ci/test_critical_journey_gate.py exactcounts50/51 andfiveV8membership updated; full31CIbackendunit scriptfiles616PASS2skip17subtests23.23s, focusedKB/version68PASS9.13s. No freshmodelcalls/DEVorproddeployment. NewexactCI/image required; no rerunofunchangedfailedCI.

Candidate99b exactc04: CI43162371302/build43163270515/attesteda611PASS. 187coldimagefiles/SettingsSSHproofPASS, capacityNOTaccepted: pull6.30->5.77GiB stoppedfullpreflightbeforeworkerdrain. Environment45keybf07staged; sole98rworker98a/prod90 unchanged. 101container/liveinventory/GHCRfiveproofPASS; independentreviewexcluded14e85retainedreserve, finalexact4unusedcacheplanpreparedSHA7d47d80c withfreshpermissionpending OPS012. No newmodelcalls; three99fullcourses stillNOTtested. Failedoriginalpreflight andfirstinvalid-evidenceinventory retained, nocapacitywaiver.

DEV99b preparationactual: Ownerexact4cleanupPASS/4removed101containersstatepreserved/free7.67GiB84percent; 85/86additionalimagesretained. InitialcleanupLOCALcorrelationdate mismatch beforeSSH0actions; label-onlyr2samefourapprovedtargetsPASS. 187coldsourcechecksPASS; newsoleworkerd054 exactc04/imagea611/envbf07READY/unlessstopped; old98a cleanexit0retainedrollback. Canonicalcontrollerexec94708ACTIVE; no99nativeinferenceyet. H18exact-cache-four99b-r2/image-preflight99b-r2/dev99b-warm-drain/worker-start99b-reviewed/enable-restart99b receipts. Production90unchanged; DeepSeekUSD1spent0.

RUN-native99b-standards / RUN-native99b-pdf / RUN-native99b-cash PLANNED beforePOST 2026-11-12T06:06:44.190772+00:00: threefreshFULLordinaryDEVcourses serial on exactc04/version99/V8, soleworkerd054/imagea611/envbf07/APIdep-dbqldcgae/Verceldpl_A8N5X97NrjqZctjJdbcQUHdPjLdo RELEASE_OK. Approvedsourcehashes standards8febe470/pdf ea0b2408/cash3c73b32e unchanged; independent3source-onlymatrices H22independent-matrices99b.json preparedbeforecourses. SelectedLuna6/HIGH/currentroute, actualmodel/usage/source/2N+3/currentdecisions/media verifiedafter. Firststandardscomparedaccepted7L23Qbenchmark; no exactcountoracle. Freshadmissioneachsource ONCE, interrupted delivery ordinaryownedresumeSAMEjob/completedresponses0repeats, no unknownPOSTretry. No manualcontentedits; knownsourcegaps humanholdseparate, semanticGOonlyfullroot+independentread. Haltlaterfreshsourcesifmaterialsystemdefect requires saved-responsefix. MoneyUNKNOWN(Luna), DeepSeekapprovedsingleUSD1spent0. Production90unchanged; no customerdatawrites. Eachrun actualtime/tokens/coursehash/semanticverdict tosameledgerafterresponses.

RUN-native99b-standards continuation001 PLANNED 2026-11-12T06:21:02.574826+00:00: original57da3e63-e45a-4074-a02f-1ea8c7d372b0 safelyinterrupted/79percent/no course/noabandon/noquarantinereplay after731.391s. Sameexactc04/V8/source8f/routeLuna6HIGH, existingcompletedstages retained; ordinaryresumeendpointONLY, no newlogicalcourse/admission/unknownrequestretry. BeforePOST recheckAPI currentownedstatus/source/otherjobs. Expectedcompleted11of15 fromprogress isINFERENCEuntilactualcheckpointproof; no asserted count fromUIpercent. Finalread-native mustverifyalluniquestages and0repeatedcompletedattempts.


### CHG-L100A — proposed BEFORE saved controls: independent editors must not promote upstream hypotheses into source facts

2026-11-12T06:30Z. RUN-native99b-standards57da/coursefe64 completed5L17Q/13uniqueLuna6HIGHattempts0duplicates273860IN26037OUT, ordinarysamejobcontinuation; allowned/source/media/shapePASS but independentfullCONTENT_NO_GO. Reader invented city-limit ambiguity; FIRSTAUTHOR correctlypaired both citygroups/limits. ActualBODYdelta removedcorrect mappingsolelyafter receivingreaderuncertainties; CARDeditor thenmade demonstrablywrongkey andnewsourcequestion. SeparatelyIIhandover-with-doubts rule WASpresent incorrectunitreading butmissingfromauthor andunchangedbyeditor. Thusfallible reading warning doesnotstop sharedhypothesis bias, and a correctanalysis inventorydoesnotestablishstudent-facing conditionalcoverage. Original5L17Q preservedNO_GO, noPDF/cashfreshadmissionorproduction.

Prior CHG-L98A/B broad/isolated editor review missedqualifier; L98C/D source-firstreading helped butfield-onlyreadingfailed; L99C/D grammaticalreferent+actualapplicabilitycomparison correctedretainedPDF; L99E/V8 copiedcombinedreadingINCLUDINGuncertainties intoeditors andintroducedthismeasuredfalseuncertaintyregression. Preserveunitreaderassistanceforauthors(thesealreadyexcludeuncertainties), literaloriginalsource/decisions/sourceIDs/media, exactrawdelta custody/nullfixes andfrozenV8oldjobreplay. Newhypothesis: SAMEtwoeditorroles seefulloriginaltypedsource+actualdraft, withnoothermodelreading/uncertainty/custody/outlinejudgement tobiasindependentjudgment. Preserve literalnavigation/sourceidentities, notderivedcoverageclaims. Use a concrete human editorial operation: traverse source obligations withtheirconditions/references and locateactualmatchinglesson instruction; conditionallydifferentpeerteachingisnotcoverage. Independentlycomparegrammar/referents/applicability andtable/list relationships fromoriginalstructure; do notinventambiguityfrommissingredundant prose. No domain/city/knownfinding/targetanswer supplied, no newcritic/schema/semanticregex/loop, no effort/deadline/provider/workingdocumentchanges. This is an input-authority correction measuredoncorrect-author->bad-editor trace, notanotherunmeasuredcoverage slogan.

RUN-L100A-standards-independent / RUN-L100A-pdf-independent plannedLOCALretainedcontrols ONLY: native99bfinal5L17Q andnative98rfinal16L63Q, originalapprovedsources8f/ea0b unchanged. Offline reconstruct exact13V8/20V7requests beforeanycall, then SAMEbody/cards addressededitors2freshLuna6HIGHcalls percase,max4total, no knownfindings/reviewerhints inwire. Rootonlyexternalcalls; helperwriterOFFLINEonly. Requireallpeers/source/keyQAandindependentreview. Ifcontroldoesnotwork, stopthisbranch; no application integration justbecausepromptlooksbetter. IfmeasuredGO, NEWfrozenV9policy/groupsparalleladapter(noV8mutation), actualownedmanaged/cloud/coldseams/completeCIlocalprofiles, version100all3manifests/releasecontract/updatedcriticalcounts+owntests BEFOREpush, exactDEV andTHREEfreshfullcourses thenapprovedsameDeepSeekUSD1spent0/protectedprod/live.


RUN-L100A-standards-independent actual:2freshLuna6HIGHcalls57437IN3110OUT63.094s. Sourcefull/shape/custodyPASS butsemanticNO_GO: onlyaddsintroductorypurpose, leavesfalsecityambiguity/wrongkeyandIIhandoveromission. NoPDFcontrolcalled; stopL100Abranch, NOappintegration. Originalhypothesisremovalofderivedreadingaloneisinsufficient despiteconfirmednativebadreader->badedittrace. H23standards fullwire/raw/value/diff/summary retained. No freshnativecourse/newappcode.

### CHG-L100B — proposed BEFORE restoring existing explicit editorial audit role on saved course

Read exactactualH23wire: originalorderedtableSRC3/4/5fullypresent, normativeprovenancecorrect, onlywrongcityclaimoutsideoriginalislessonitself; approvedkeepreasonconcernsonlygaps, noapprovedmappingambiguity. CLIrunner uses ephemeralcwd/project_doc_max_bytes0/ignoreuserconfig/textonly/no tools; knowncapacitysingle retry only. Rawmodeldelta itselfiswrong, notrendering/nullnormalizer/cachedmutation. Hostagent-architecture-audit applied: input-authority bias confirmednative, but source-onlydirectpatchcontrolstillanchorswrongdraftandfailsmaterialcoverage. No modelblamewithoutwrappercheck.

Recover actualpreserved V2 PROSE_REVIEW_INSTRUCTION andregisterededitorial_review_format/_call/compile_editorial_review, ratherthaninventanothercoveragephrase. V8 omittedthisexplicitreviewoperation/summarycoverage-to-actualbody andreturnseditsdirectly. ONEsavedstandardscontrol usingEXACTexistingindependentbody-onlyauditrole: fullapprovedsource/currentdecisions+5bodies, noquestions/keys/readerhypotheses/hints, source-derivedsectionstocoursecoverage summary thenmaterial/advisoryfindings+concretecorrection. Existingtypedformat/producer/managedprepareofflinefirst; no newformat/tools/schema/criticcascade/retry/effort/provider. This tests whethermodelcandohumaneditorialdiagnosis separatelybeforeediting, notanotherfullcourseorAPIjob. MaximumONEfreshLuna6HIGHcall first; ifitfindsbothactualsourceproblemswithoutfalsematerialfindings, existingaddressededitorswillgetITS findings inlaterseparatelyrecordedcontrol; no rootwrittenfindings sent. Ifitfails, doNOTintegrateorclaimrestoredreviewworks. AlloldV1-V8requests/appcode remainfrozen. USD1DeepSeekunused/prod90unchanged.


CHG-L100B actual 2026-11-12: preserved V2 body-only audit completed ONE Luna6HIGH call19289IN2138OUT42.250s, no hints/newauthor. Independently finds missing II handover applicability (material), but accepts false city mapping ambiguity and in source_notes incorrectly associates it with approved keep. NO_GO for complete autonomous diagnosis; do not integrate as proven fix. Exact wire original table/current decisions intact. H23/audit-standards result/source_notes/raw preserved.

### CHG-L100C — proposed BEFORE one approval-scope ablation of editor contract

User explicitly requested personal editor investigation. Concrete L100B output conflates preserved numeric-gap decision with draft-invented city ambiguity. Existing _COMMON says reason governs interpretation but also broadly Do not reopen deliberately kept or already registered source matters. Hypothesis: broad issue closure protects an unapproved draft interpretation anywhere in quoted block. This remains unproven. ONE same-final-course/body-only V2 audit with ONLY common approval-scope wording corrected: a decision binds its explicit issue/reason only, not all claims about quoted text; current draft and derived analyses do not acquire human approval. Original source/decisions/quote/source IDs/review role/schema/effort/transport unchanged; no city/knownfinding hints, no appchange/semanticsregex/extra critic chain. Compare exact L100B wire, no domain terms added, offline producer/client first. Maximum one fresh Luna6HIGH call; no identical retry. Require both material issues correctly detected and no false material claim before addressed edit control. If no improvement, reject this ablation, do not run more prompt slogans or deploy it. Original failed native remains NO_GO. This scope control addresses an observed inference, not a post-hoc claim that keep is confirmed cause.


CHG-L100C actual: ONE Luna6HIGH call19330IN3163OUT61.047s on identical final/source/schema/model, only2approval-authority sentences changed (wire-equivalencePASS). Body audit finds BOTH material source errors without root hints and explicitly distinguishes numerical-gap keep from city mapping. Diagnosis LOCAL_GO for this one control; stochastic contribution not excluded, not production/autonomous quality guarantee. Correction wording contains preceding/following slip but numeric associations and cited basis correct; downstream editor must cross-check original source, never blindly apply reviewer. No source/document/client changes.

### CHG-L100D — proposed BEFORE model-generated-review addressed correction control

Recover actual V2 review->targeted edit operation while retaining V5/V6 anchored nonoverlapping deltas/raw-null/media/source identity checks. On SAME saved99b final5L17Q, SAME2independenteditors from L100A, remove all upstream reader hypotheses, apply ONLY measured scoped-approval wording fromL100C, supply ONLY model-generated full L100C content review (no root known-error additions). Body role cross-checks findings against original source and preserves good parts; cards role sees revisedbody and same review to reconcile source/lesson/key. No body re-author/fullsnapshot, no newreview/reader/author/native admission. Maximum2freshLuna6HIGH calls. Offline actualproducer/managed/custody first. QA all5bodies17cards, sourceQuestions mustnotpreserve draft-invented ambiguity; real numericgaps stay unassigned. Check original RD-city scope, not invent branch-to-RD rule. Require both corrections and unchanged goodcontent before subsequent separate savedPDF/cash controls and any app V9. SameUSD1DeepSeekspent0/prod90unchanged.


CHG-L100D actual2calls60963IN3296OUT68.266s: two addressedbodyedits +one sameIDkey/explanationedit; original falsemappingandIIhandoveromission corrected automatically,0rootcontentedits; good3otherbodies16cards preserved. Informedfullindependentreview5L17Q NO_GO: RD qualifier absent fromthresholdcityscope. Source says forregionaldirectorates, course says forcities; this missingreferent alreadyinoriginalauthor(notintroducedbyD). Cannot presentmappedcitiesasfullygoodauthororiginal; associationwasrightbutRDscopeunderexplained. No furtherfullgeneration/native/prod.

### CHG-L100E — proposed BEFORE one post-edit residual review using recovered applicability operation

L100D reviewer/patcher found mapping but both failed to retain explicit RD referent; do not add RD/city-specificvalidator or feedrootfinding. Existing measuredL99D _GRAMMAR/_COMPARE operation is present in V8patcher but was NOT transferred into restoredV2 diagnostic role inL100B/C. Recover sameoriginalgrammatical entity/includes-excludes comparison in that review role, not newwording. ONEindependentbody-onlyaudit on allcorrected5bodies, no priorfindings/keys/rootresidualhint/readeranalysis; unchangedsource+scopeauthority/schema/model/HIGH. This tests actual post-edit teaching relation, not re-running fullcourse. If it cannotfind remaining materialreferent issue, recordNO_GO and stopthispath, no semanticheuristic/promptcascade. If materialfindingcorrect, mayseparatelytestreview->existingaddressededit on savedcourse; no rollout untilfullcontrolsandfresh3DEV. Previouscontrols/failuresstayunchanged. MaximumONEfreshLuna6HIGH initially.


CHG-L100E actual ONEcall19560IN1908OUT38.203s returns0findings oncorrectedcourse despiteRDscopeomission; NO_GO, stop furtherpostreviewprompttuning. Additionalgeneralcomparisoninstructionsdonotestablishdetection. Preserveemptyfindingsasfailureevidence.

### CHG-L100F — proposed BEFORE matched author-vs-editor redesign control

Independent Terra sourceaudit confirms V6 forces body-onlydelta then cards-onlydelta; latter inherits revisedbody whilecodeforbidsrepairingbody. Botheditors havefullsource butneitherdiagnosis/outputcontract establishessemanticcoverage. ProposedONEtwo-stepeditorstage replacingtheexistingpair, notaddingcritic: untouchedauthor5L17Q -> preservedsource-to-bodiesdiagnosis(scopedhumanapproval,noreaderhypotheses) -> ONEjointaddressededitor referencing SAMEoriginalcourse/source/review andeditingbodies+cards together; applyonceagainstoriginalfingerprint. Existingdeltaformat/anchors/nonoverlap/questionownership/media/nullcustodychecks retained; no newsemanticvalidator/schema. Diagnostic stillcannotguaranteecoverage; cardcontextcanbiasjointeditor, comparedratherthanassumed. Testexactoriginalauthor response, notthe alreadycorrupted/previouslypatchedfinal. Record introduced/fixed/remaining defects separatelyagainstpredeclaredsourceQAmatrix inclRDqualifier. Maximum2freshLuna6HIGHcalls, no rootfindings/domainhints. Offline actualproducer/manageddecoding first; neitheroriginalrequest norpreviousfailure relabelled. IfcompleteLOCALGO then same2callcontrols savedPDF/cash beforeappintegration. No fullgeneration, noappchanges/noDEVorprodmutations.


CHG-L100F actual2calls43670IN4473OUT87.970s: untouchedoriginalauthor retainedcorrectassociation, source-onlybodyreviewfindsIIhandoveromission; ONEjointdeltaaddsIIhandoverinstruction andsame-IDassociatedquestion, nofalsecityambiguityintroduced/nootherbodyrewrites/sourcequestions0. HoweverRDqualifieralreadyabsentfromauthor remains; completeLOCALNO_GO, notanacceptedengine. Jointcoordinationworksforthismeasuredcasebutdoesnotproveuniversalreviewaccuracy. Preserveoriginalauthor vsV8 vsjoint hashes/edits separately.

### CHG-L100G — proposed BEFORE first-unit vs whole-course editor-input scope control

Useraskseditor-specificcause; doNOTaddanothergeneralpromptwordorretrywholecourse. SameV2 source-to-bodyreview+existingGRAMMAR/COMPARE+scopedapproval, but automaticallyfirstplannedsemanticunitfromnativeoriginalauthor with its actualliteralprimary/supporting sourceclosure, insteadofall5bodies/fullsource. No selectedknown-errorfield/rootfinding/domainhint. Inputscopeis changed (not claimblindwhole-coursedetection); firstunitpredeclared bysourceorder andexactplanreceipt, allnormativetable/definitionsincludedunabridged. Existingview/schema/producer/managed/canonicalsourcehashes preserved; reportcontextsourceIDs/hashes. ONEfreshLuna6HIGHcall afterofflineprepare. Testwhetherwhole-coursesummarylosesqualificationthatunitlocaleditorcatches. Ifsuccessful, separatelychecksameprincipleonotherunits/documents beforearchitecture; noautoapprovefromsubset. Potentialminimalpathwouldreplacefalliblesource-onlyreadN with source-vs-authoredunitreviewN then ONEjointglobaladdressededit, preservingplan/dependencyclosure andoldjobreplay, notaddingcriticcascade. This is onlyhypothesis, noappimplementationyet. Ifsamefailurestopthatcontrol, norepetition.


CHG-L100G actualONEcall14436IN2029OUT40.157s firstplannedunit/allliteralunitclosure returns0findings; RDqualifiermissed. NO_GO, stopscope-narrowingbranch; sourcebreadthalonenotconfirmedcause. OfflineinitialidNonefiltererrorfixedbeforeexternalcall, no unknown request repeated.

### CHG-L100H — proposed BEFORE behavioral differential review replacing summary-first review

L100B/C/E/F/G reviews produce section-summary claims rather than demonstrated operational equivalence. Exactmiss remains despiteclearoriginaltable andgrammarwording; no more genericfullness/attentionpromptadditions. TestONEdifferenteditorialoperation onSAMEjointcourse: generate source-permitted counterexample situations and independently determine what action/decision source requires vs what employee using lesson would choose; materialfindingrequires concrete divergent outcome and source/body basis. Summaryrecords compared situations, not sectioncheckboxes. This is behavioral differential review replacing diagnostic role, notextra productioncritic/cascade, no semanticregex/countcap/domain/RD/cityhint. Samefulloriginalsource/currentdecisions/full5bodies/noquestions/previousfindings, same typedreviewformat/HIGH/transport. MaximumONEfreshLuna6HIGH. Ifnofactualcounterexample detected, reject ratherthanrepeat orassertworked. RequiresrootQAofcasevalidity; hypothetical scenario mustnotinvent unstated normative obligations. Alloldresults preserved, noapp/native/prodchange. This directlytestsmanualcounterexampleoperationmissingfromsummary-ledmethod.


2026-11-12 adjudication ofL100D/F/G/H: root re-read exact accepted7L23Q reference, whose first lesson says categorydepends amount+citygroup and likewise doesNOT explicitlylabelRDcities. Jointoriginalfirstbody says groupofregions and givescorrectassociations; no positivebranch-citysubstitution. Independent reviewer withdraws NO_GO solelyonRDnoun afterreferencecomparison: no demonstrated wrongoutcome withoutinventingbranch-to-RDassignment. This is an informed calibration/withdrawal, NOTblinddetection and NOTa waiverofactualwrongnorm. RDclarity remainsadvisory. Originalnativefalseambiguity/wrongkey stillmaterialNO_GO. L100F5L17Q root+independent LOCAL_CONTENT_GO atowneracceptedbenchmark,0rootcontentedits, allgoodpeercontent preserved. L100D sameknowncorrections also no demonstratedmaterialresidual afteradjudication; keeporiginalNO_GOreceipt/history and separatewithdrawal. L100E/G/H emptyfindings cannotprovecompletecoverage; RDmiss no longerassertedmaterial. L100H ONEcall19214IN1586OUT32.469s producednocounterexample; no evidenceitbeatsV2 andDO_NOTintegrateanothercritic. Allfailedattemptsarepreserved andno priornativeverdictrewritten.

RUN-L100F-pdf-joint-original-author PLANNED BEFOREcalls: exactsavednative98rPDF20requestreplay, original16L63Q author, same2stageexplicitbodyreview->jointaddressededit/scopeauthority/nohypotheses, fullapprovedDIparts/sourceea0/packet1db. No rootqualificationhint inwire. Maximum2freshLuna6HIGHcalls, actualproducer/client/format/coldreplayprepare first. Requireall16bodies63cards and unchangedgoodparts/source scope/noorderboilerplate, independentreview before application integration. Rootknowsoldqualifierdefect butdoesnottransmitit; verificationinformed, detectionmeasuredinrawreview. No newnative/DeepSeek/prod.


L100F PDF actual: two modelresponses preserved but finalapply rejected simple_delta_anchor_invalid. Offline exactrequest/raw/custody replay identifies one before paragraph existsinresponsibilitylesson a116 butmodel selecteddifferent validlesson6a. No semantic/manual rehoming; original unchanged. Bodyreviewdidnotdetectoldmicrocreditqualifier despiteother3findings. Thuswholesale removalofallsource-onlyreadingslosesmeasuredL99C/D grammaticalreferent assistance; can'tdiscardthatgoodworkbecauseuncertaintiespoisonedstandards. Rawfailure remainsunaccepted; decoderusage recoveredoffline0newcalls. Firstoffline debug mistakenlyreturneddecodedvalidatorvalue to _call (doubledecode); correctedreplayreturnsrawvalue, actualfailureanchorconfirmed. No unknown externalrepeat.

### CHG-L100I — proposed BEFORE isolated V9 editor module / integration preparation

Transfermatrix: keep V8 automaticplan+perunitliteralgrammarreading+author with exactqualifiedsource/dependencies; keep measuredL99C/D source grammar assistance, V5/V6 anchored delta/null/media/ownership controls, cooperativecoldreplay, oldV1-V8 requestidentities. REMOVE only reader uncertainties as editorial input, notallsource-derivedsections. Sectionsremainfallibleauxiliarynotes withliteralcustody flags, neverhuman/sourceauthority. PreserveL100C scoped human decisions; use V2 explicit source->bodies diagnosis (cardsnotcoverage) and ONEjoint addressededitor againstoriginalcourse, measuredL100Fstd practicalGO. This REPLACESexistingtwoeditors, same2N+3stages; no newcriticcascade/semanticregex/outputcap/effortchange/fullre-author. Modelquestion/bodydeltas coordinated; rawinvalidowner staysrejected notsilentauto-rehome. Safeoriginaldraftanddiagnostic journal mustsurvivefailedcorrection.

Root owns V6/V8 optional explicit editor hook (defaultnochange), V9 dispatch/registry/transport/service/version/criticaltests/docs. Boundedwriter owns ONLY new simple_course_editor_v9.py and new focusedunit test, unselected untilrootintegration. New module edit_reviewed_course_v9 takes originalplan/selections/stage/source_reading and returns existing4tuple; diagnostic review underregisterededitorial_reviewformat thenjointunderexistingdeltaformat. Typed source+currentdecision/fullcourse+factualmissingimageinventory, sectionsbutNOuncertainties. No global _COMMON mutation. Bodyreceipt retains actual contentreview+jointreceipt; cards passthrough mechanicallymarkednotextraLLM. Bothnull/coldrealproducer/managed/cloud seams MUSTbeforeAPIcalls. Localcasesmustmeasureactualnewfunction on retainedstandard/nativePDF andcashoriginal6L18Q/9of10images; no prooffrompromptlooksbetter. Priorfailures preserved. Fullfresh3DEV/HIGH thensameapprovedUSD1DeepSeek/prod onlyaftergenuineGO. No blanket semantic guarantee; acceptedreferencecalibration requiredbeforeadditionalblockingcriteria.


CHG-L100I independentpreinferencecorrection: newV9 diagnostic source-domainfinding couldbeomittedbyjointdelta andremainonlynestedreceipt, losing specific UIissue/sourcehold. Preserve materialsourcefindingsasUNVERIFIED viaexisting revision_receipt.unverified_source_questions boundtosource+originaldraft, no inferredhumanapproval/factualtruth andnoreaderuncertainties. Exactsamequestion+refsinjointinventoryneedsno duplicate UI entry; nofuzzysemanticdedup. V9-onlymaterializationholdconsidersunverifiedreceipt; oldpolicies unchanged. Add module/result/UI regressions BEFOREanyV9nativeinference. Generic editorialblockalreadyremains, butspecificsourceclarificationmustnotvanish. Root ownsservice/test, writer samev9module/unitfilesonly.


L100I LOCAL assembledmodule beforeinference: sourceexplicit review+jointmodule9focusedPASS; actualmanaged+cloud producer/decoder/pendingowned/coldreplay tests15PASS (interruptafterauthorandafterreview0completedrepeats; unknownNULLstrip preserved; nonnull/requirednull/echo/foreignanchor/mediareject); V8owned/cloud22PASS, V8unit3PASS, V9sourceissue materialization2PASS. Initial7testfailureswereharness assumptions: mixedoriginsyntheticfidelityalreadyneedsreview, andwrong-ownerprobeusedidenticalanchorvalidinbothbodies. Correctfixture assertions/addressimageuniquetofirst, no runtimeguardweakened. Actual13V8+20V7 savedrequests/finalcourse replayunchanged afteroptionalhooks. V9registeredexactpolicy/groups/custodybutfreshadmissionSTILLV8. No newnative/deploy/prod.

RUN-L100I-standards / pdf / cash PLANNEDbeforeMODEL: actualnewunselectedmodule edit_reviewed_course_v9; each2freshLuna6HIGHmaxserial, exactsourcefp/workinghashsameownedfixtures. Standardoriginal5L17Q plusactualnativeV8readingsections(nouncertainties). PDForiginal16L63Q pluspreservedmeasuredL99C/Dgrammaticalsource-readingassistance; cachedreadingselectionwasDIAGNOSTIC_TARGETED, notblindfullcoursedetection,0newreadercalls/nohumancontenthints. Cashoriginal6L18Q/9images exactraw/custodyproof, source10typedimages, nooldsemanticreadingavailable; explicit emptyreadingstatus andwhole-source controlplanNOTmodelplanner. QAallbody/card/media/source/noharmagainstreferenceandpredeclaredmatrices. Nonearefreshcoursegeneration/nativeacceptance. ThreefullfreshDEVrunsstillrequiredafterlocalcontrols/appfullgates/exactrelease. Modulehasha4bf32db preservedinfutureintents, methodbasec04+LOCALsnapshot. Ifstageinvalidretainraw/custody/usagebeforeanyrepair, no guessing targets or repeatunknown. Source-reviewobservations UNVERIFIED throughreceipt path, notreaderuncertainties/sourcefact. SameDeepSeekUSD1spent0/prod90unchanged.


RUN-L100I-standards actualactualmodule2freshLuna6HIGHcalls62751IN5247OUT103.376s, original5L17Q->5L17Q, onlyIIhandoverbody+sameIDcardchanged, all4otherbodies16cardsunchanged. Root+informedindependentfullsemanticCONTENT_GO atacceptedreferencequality. Properoutsideprocedurecardstillpresent. No falsecityambiguitynew/sourcequestions0, no rootcontentedits. This isLOCALeditorcontrol, notfreshDEVcourse. Newmodulequalitybaselineinitial2mypyerrors fixed bydirectimportofsamecourse_media_safeobject andlocaldictannotation; reconstructedoriginalmodulehasexacta4bfhash, runtime/messageequivalenceproofsaved. Baseline1004/2174PASS. Actualownedmanaged/cloud15+module9+oldV8owned/cloud22+V9materialization2=48PASS. Currentlocalmodulehashreadfromnewintent; no native admission switch/version/deployment. PDFnextsame2calls usingr2transportpreservingdecodedrejection+usageBEFOREvalidator, withcachedgoodgrammarreadingprovenanceexplicit.


RUN-L100I-pdf actual2calls184329IN9206OUT174.875s16L63Q: corrects microcredit-not-person qualifier automatically inbody+card,2otherbodies/1othercardedited; sourcequestions0/anchorsvalid. Independentfull16L63Q ROOTNO_GO remaining written-contract condition inliability lesson a1165 theft/concealment leftunchanged. Complementaryactualcontrols: L100F source-onlyreview(no readingnotes) detectedTHISliabilityscope butmissedpurposequalification; L100I reviewerWITHreadingnotes detectspurposequalificationbutmissesliability. Sameoriginalcourse/source, no roothints. Source-reading hypotheses influence both supposedlyindependentroles; wholesale droppingallreadinglostgoodgrammar, sharingitwithreviewcorrelatesblindspots. Preservebothfailedcases, nofreshnative/prod.

### CHG-L100J — proposed BEFORE factual independence correction to V9 reviewer input

KeepV9same2editoroperations/schemas/custody/progress andallmeasuredsource-unitgrammarassistance forCORRECTOR. ReviewerreceivesONLYfullapprovedtypedsource/currentexplicitdecisions+actualbodies, NOreadingsections/custody/uncertainties. Jointcorrectorreceivesoriginalfullcourse/source + independentliteral-sourcebodyreview +falliblesource-readingsections(nouncertainties), mustcrosscheckbothagainstsource. This is a data-boundary correction demonstratedbycomplementarymisses, notanotherwording/countercritic ornewcall. ExactV2source-onlyreviewrequestshouldequalL100F savedrequest forstandards/PDF (source/course/schema unchanged); verifyfullmessages/fmt hash before reusing anyresponse. LOCALdiagnosticcache reuse0newspend explicit, notnewnativecheckpointclaim. ThenONEfreshjointrequest perretainedcase. DoNOTfeedrootliabilityorqualifierfinding; onlyactualearliermodelreview alreadycaptured BEFOREcontrol. No source/doc/ownerdecisionchanged. Ifsameinputidentitydoesnotmatchstopoffline, no guessedcache. Cashno retainedsource-readinganalysis: runliteral-sourcebodyreviewfresh andjointsamepipeline, source10/author9imagesexplicit. BeforeAPI newrolesrealproducer/managed/cloud+cold/persistencefakesupdatedproofthatreviewreceivesNOhypotheses butjointdoes. Rootownsallfilesnow. No V9freshadmission/version/releaseuntil3retainedcontrols/rootindependentpracticalGO andmandatorylocalgates. Productionunchanged.


L100JPDF actualONEfreshjointresponse +EXACTL100Fsource-onlyreviewreuse0newspend, messages/schemaidentityPASS. Responseknownbutrejectedanchor: one quotedexactsubstringuniquelybelongs liabilitylesson a116, model repeatsreportinglesson6a asparentID. Rawquote/replacement/usage/custody preserved, no automaticrehoming orfuzzyapply. Correctsconditionalwrittencontractbutdoesnotcorrectpurposequalifier(unflaggedbyliteralreview). Thuscorrectorsmostlyfollowexplicitfindings, andtwohypothesiscontexts producecomplementarymisses. No freshnative/prod.

### CHG-L100K — proposed BEFORE unit-source editorial control and address-contract implementation

Replace work, notstackcritics: proposedfreshV9 plan->forEACHsemanticunit authorfromliteralapprovedsource+grammaroperation thenSOURCE_VS_AUTHORED_UNITreview withliteralprimary/dependencyclosure->ONEindependentwhole-source/bodyreview(nohypotheses)->ONEjointaddressededitusingbothsets offindings. This REPLACES V8 source-onlyreadingN (beforeauthor, hypotheses) withunitreviewN AFTERauthor; same2N+3modelstages. Preserveliteraldependency/typedimage/sourceIDs,currentdecisions,measuredgrammaticalreferentcomparison, body-onlyevidence(noanswersmasqueradingasteaching), oldV1-V8 exactreplay. Removebaremodelreadingsenttootherroles, notgrammaticaloperationitself. Globalreviewcoverscross-unit omissions, unitreviewchecksapplicabilityatlocalblockscale, jointcrosschecksallagainstoriginal. No domainvalidator/looserqualitygate/noeffortchange. FIRSTmeasureONEknownsavedPDFthirdunit source->actualbodyreview(noanswer/roothint) usingactualautomaticplanprimary/supportclosure andsameV2PROSE+GRAMMAR/COMPARE withexplicitprimaryvssupportscope. DiagnosticselectionNOTblindfullcoursedetection. Ifcatchesqualifier, combineONLYitsactualmodel findingandknownexactsource-onlywhole-reviewtoonejointcontrol; no rootknownfindinginwire. DoNOTintegrateunitflowuntilpositivecontrol.

Independent discreteaddressfix inparallel: existing jointdelta asksmodeltocoordinate TWO redundant bodyaddresses(lessonID+literalbefore) andmodel repeatedlymismatchesparents despiteuniquewording. NewunselectedV9-onlyblockdelta protocol givesimmutable request-localbody-blockID boundtocompleteoriginalcoursefingerprint; codeownslesson/start/end. ModelreturnsblockID+after, notcopiedbefore+parent. QuestionIDalreadyownedsimilarlycanmapitsparentserver-side. Separatephysicaladdressblocksfromsemantic sourceunits; doNOTinfermeaningfromparagraphsplit. Exactrange/nooverlap/foreignID/fingerprint/media guards remain. Newformatregisteredacrossproducer/managed/cloud/pendingseamsbeforecalls, oldV1-V8 unchanged. No silentlyretargetingfailedlegacyresponse, no contentmanualpatch/newfullgeneration. Boundedwriter ownsnewpureblock-editor module+testsonly; rootregistry/V9integration. Thisimplements stablemarkingprinciple ratherthananothersemanticregex. Unitcontrolexternal1callmax, blockformatimplementationdeterministic0calls. Productionunchanged, DeepSeekUSD1spent0.


L100K firstunitcontrolactualONEfreshLuna6HIGH18674IN2106OUT42.438s: originalPDFunit3 sourceprimary/supportclosure->actualbody reviewer independently detects microcredit-to-person qualification shift, givesliteralcase/gendercomparison andrighttarget/sourcebasis, no cards/hypotheses/rootfinding. Supporting3.1checks correctlyclassifiedcontext, notfalsemissingteaching. Diagnosticselectiononly, notfullnativeGO. This validates replacingV8preauthor source-onlyworksheet withpostauthor source-unitreview; no additionalmodelstage.

L100K implementationauthorizedbylocalpositivecontrol: freshunpublishedV9 ownadapteroverV6(noV8source-readerpath): plan->authorunit->reviewunit for each, then independentliteralwhole-review andjointblockeditor. Same2N+3 calls. V9prototypebeforethismigration savedv9-at-L100J.py hashf297...; no nativeV9jobs everadmitted, freshrouterstillV8. No oldpolicychange orpretendV9checkpointrecovery. Unitreviewusesonlyactualprimary/dependencyclosure andbody; no baremodelreading/hypotheses inANYreview. Jointreceivesunitreviews+globalreview andsameoriginalcourse asBODY-addressedparts. Source findingsfrombothreviewsets preservedUNVERIFIED throughsamefingerprintboundreceipt/UIguard. Rootownsregistry/transports/realassembledtests, modulewriterV9/testonly; blockformatwriterdone12PASS. Preserveold13V8/20V7exactrequestreplay, retainallfailedrawresponses. Beforemodeljointnewblockformat realmanaged/cloud/producercoldtestsrequired. No deploymentuntilsavedthreecases/coremandatorygates.


CHG-L100K null-custody transfer BEFORE format registration: existing historical editorial_review_v1 is strictdict and doesnotuseunknown-null-extras normalization, whileauthor/delta do. RestoringitfornewV9unit/globalreviews wouldleaveknownnullhandlingincomplete. NewV9-only editorial_review_v2 namedwrapper keeps EXACTsamevalue schema/semantics butallows existinglosslessraw/normalizedartifact machinery; oldv1request/oldpolicyfrozen. Recognizeonlyv9review-unit/content as custody-capablestages, neveroldv2review groups. Realmanaged/cloud required/null/non-null/echo/coldpositivecasesbeforeinference. This is structuralformatcompatibility, notnewcritic or semanticvalidator. Currentretainedunitreview/L100Fwereunderoldv1; reusingtheirvaluesasexplicitpriorreviewevidenceisNOTexactnewtransportreplay andmustlabel accordingly, neverforgeproviderenvelope/new echo. NativefreshV9mustuseactualv2delivery. Newblockformat andnormalizedreview importsregisteredatomicallyandtestedbeforeanynewformattedcall.


L100K retained-editor seam clarification BEFORE extraction: nativeorchestratorMUST requireeveryplannedunitreview; a jointedit module hasnoreason topretendunknown reviews exist. Split internal apply_reviewed_course_v9(packet,corpus,intent,original,plan,stage,*,content_review,unit_reviews) from collection: validate eachACTUALprovidedunitrecord andexactglobalreview source/draftbinding, but doNOTclaimunitcoverage when calledalone. edit_reviewed_course_v9 stillrequirescompleteNcollection then invokeswhole-reviewandapply; freshrun alwayscomplete. Retainedcontrols mayuseexistingactual C/Fwhole-reviewandKunit3 evidence asinput withexplicitpriorformat/provenance, no fabricated emptyunitreviews or providerenvelope/versionecho, no nativecheckpointclaim. Partialcollectionlowlevelcontrolisnotfullpipelineacceptance; fullnative3courseslaterproveallNreviews. This enablesONEjointformattedcallonknownreviews ratherthanrerunningauthor/reviewermodelsorweakeningnativecomplete guard. ActualAPIhasno bypassflag/untrustedreviewinjection; helper remainsinternal/source-owned/fingerprintbound, semantic_approvalFalse.


L100KblockPDF firstformattedmodeldeliveryknown72309IN4063OUT; strictdecoderstructured_shape rejectedduplicateBODY33 (twoDIFFERENTfullreplacements, documentationvsconflict/safety), no contentapplied. NewfixedIDs removeparent/quote mismatchbutmodelcanstillrepeatID. DoNOTcoalesce/discard/retargetbyroot orhideoriginalfailure. Raw/schemamatchesotherwisevalid; JSONarrayuniqueness isapplicationaddressconstraint, notunknownprovideroutcome. Preserveoriginalraw/value/usage/failure. No fullgenerationrepeat.

### CHG-L100L — proposed BEFORE bounded address-only reconciliation / layering fix

MoveONLYblock-IDduplicate detection outoftransport-shape matcher into unchangedstrictapplyguard. Transportmustpreserve a knownwelltypedmodelresponsewithraw/nullcustody, evenwhenitsapplicationaddressesconflict; unknownfields/requirednull/foreignBODYenumremainrejected. V9jointstage persists typedboundproposalwithshapevalidator, thenstrictapplydetectsduplicate. ExactlyONEexplicit address-onlymodelstage permitted for this knownconflict, NOTanothercontentcritic/regeneration/unboundedretry: source/draft/proposal fingerprints bound; modelseesoriginalBODYmap+numberedpreparedreplacements, returnsEDIT_ID->BODY_ID only. No new aftertexts/questions/sourceclaimscanbeemittedbyformat. Compilerrebuildsoriginalproposal changingONLYaddresses; requirescompleteonce-eachEDITset anduniquetargets, alloldstrictapply/media/fingerprintguardsremain. UNRESOLVED sentinelforcannotplacewithoutmergingtext; noforcingdifferentblocks tofit. No autoretryunknown/timeout. Additionalstagegroupbindsproposalsha; nativeprogressraisesplannedtotalbeforeoneextracall. Ifreconciliationremainsknownunresolved, keeporiginalauthordraft +allactualmaterialfindings UNVERIFIED inexistingunapplied_review_findings receipt, publicationblocked; doNOTerasealllessons orclaimcorrected. Existinggenericeditorialguard/sameAIstatus path, no DBmigration/providerplanchange.

Newpurethinaddressformat/helper+tests boundedwriter, rootregistry/normalizer/coreintegration/coldtests. Newformat sameexistinglosslessartifactmachinery. PreserveoldV1-V8 request/resultprotocol; newV9stillunselected/no nativejobs. ForcurrentLOCALPDF revalidate SAMEretainedrawjointrequest/response under unchangedJSONschema transportshape (notoldfailureoverwrite) anddoONEfreshthinaddresscall, notnewfullsource/jointagain. Provenance/costkept, originalfaileddecode remainshistorical. AllsourcecheckingRLS/version/CI/DEV/prod gatesunchanged, DeepSeekUSD1spent0. This implementsowner's addressedclarificationapproach toadiscreteformatfailure, not a new semanticheuristic.


2026-11-12T09:45:53.642141+00:00 L100L owned assembled managed/cloud/cold/protocol tests87PASS7.40s. RUN-L100L-pdf-address recovery planned: SAME retained72309/4063 joint wire/raw must byte-match new preparation,0 new source/joint cost; at mostONE thinaddress model call Luna6HIGH, no content edits possible, retain old failure. Independent code review found valid unrelated joint edit can drop material actionable finding; next change must register explicit disposition correction before code/native release.


### CHG-L100M — proposed BEFORE editor finding-disposition custody

Independent reviewer reproduced global_gap: valid unrelated body/question edit marks proposal applied while material lesson2 finding disappears from actionable receipt. Same class as prior source-question silence (simple_course_revision_v2); restore explicit inventory/disposition operation, not another critic or domain validator. V9 joint SAME call gets server-generated material non-source finding IDs with all review origins and returns explicit per-finding model claim CORRECTED/ALREADY_SATISFIED/NOT_MATERIAL/UNRESOLVED, reason, owned source quote and exact final-course field evidence. Existing block protocol v1 remains for retained recovery; new optional block-format v2 carries dispositions in same response. No model call added. Physical apply remains atomic; bad/missing/duplicate disposition must NOT discard safe content or erase finding. Preserve every finding in fingerprint-bound receipt with claimed status, evidence custody and semantic_approval=False. Missing/unproven/UNRESOLVED remains visible blocking through existing unapplied_review_findings. Evidence-backed model resolution remains visible nonblocking as a MODEL claim, not independently verified truth/human approval; general course approval unchanged. CORRECTED evidence must name an actually changed teaching/question field at original target or genuinely added lesson, ALREADY same before+after evidence; source quote actual owned block. This is structural evidence custody, NOT proof semantics correct; full source QA and three fresh native courses still decide acceptance. Source-domain uncertainty stays existing separate human path; no blanket auto-resolution.

Pure helper/tests bounded writer only; root block/address signatures, transport recognizers, V9 orchestration and materializer/test integration. All consumers updated together before model call. Saved recovery L100L completed with exact original wire+response reuse, ONE new thin address call16952IN359OUT11.937s. All7 prepared aftertexts/questions immutable; BODY33 documentation edit correctly assigned BODY30 by model. Original known failure retained. Result16L63Q awaits full independent QA, no native acceptance.


### CHG-L100N — proposed BEFORE unit-review assessment visibility control

Full independent PDF saved-control read16L63Q confirms repaired purpose/liability scopes, but flags source-condition overreach in a pre-existing card. Current V9 unit reviewer receives ONLY prose; all63cards are left to single whole-course joint corrector. This is a principled omission of question checking at the same small semantic unit, not a need for another model critic or per-phrase prohibition. Preserve independent whole-course source->BODY review EXACTLY body-only (previous masking defect/CHG100K); extend existing per-unit afterauthor review to see explicit separate keyless/explanation-free assessment_cards (id,prompt,choices) alongside literal source and actual lesson. Tasks separate: teaching must be evidenced solely in lesson body; questions must be unambiguous from own stem+title and source, cannot rely on other cards; do not show keys/explanations as authority. Same normalized review schema already accepts assessment/question targets. NO extra calls, same2N+3, no supplied knownfinding/root hint. Unit role uses generic editorial prefix plus actual body+visible-card operation rather than the misleading statement tests were not provided; globalbody review unchanged. Pre-existing draft records retain provenance; old unit3K model response remains OLD BODY-ONLY evidence, not falsely replayable under new request. Diagnostic saved unit5 may measure discovery without root clue; old3record supplied as retained prior evidence via saved actual record, not fabricated new transport. AllV1-V8 unchanged, V9 still unselected. Validate null/producer/managed/cloud/cold source and absence of keys/explanations before any call; final fullcourse QA/native3courses stillmandatory.


CHG-L100N REJECTED AFTER MEASUREMENT: one actual Luna6HIGH unit5 visible-card review17605IN1937OUT39.797s. It did not flag the alleged card issue; instead raised two extra material prose claims (and/or literal wording; implicit same-employer division). Independent full16L63Q reviewer recalibrated the original blocker: rejected option asserts ALWAYS reporting zero, source establishes no such duty; key does not forbid explaining no debt. No source-required action denied. Initial NOTREADY withdrawn to advisory/READY; root concurs. Preserve initial verdict and separate adjudication, not blind success. Thus no demonstrated card defect justifies changing the measured input operation. N app/test changes reverted exactly, snapshot v9-at-L100N.py retained, unit reviewer BODY-ONLY restored, same oldKrequest reproducibility preserved. DO NOT repeat N or turn advisory ambiguity into another critic/prompt cascade. Local recoveredPDF16L63Q practicalCONTENT_GO after root source/diff and independent all-content QA, NO native/fullpolicy acceptance. Mfindingcustodyfix remains needed independently of withdrawn blocker.


RUN-L100M-standards/pdf/cash joint explicit-disposition controls PLANNED BEFORE calls. Actual current V9 apply_reviewed_course_v9 optionalfindingformatv2, source/currentoriginal hashes from H23 block-control fixture/replay, no root contentfinding injection. Standards uses retainedactual Cmodelreview over corrupted native5L17Q; PDF uses retainedFglobal+Kunit3 actualmodel findings over original16L63Q; actual priorreview input provenance NOTnewmodeldetection/nativecheckpoint. Cash original6L18Q/9images/source10, fresh literalwholebodyreview thenjoint; deterministicwhole-sourcecontrolplan NOTnativeplanner, no imaginedunitreviews. New format tests105PASS/full60recentfocused, null/artifact/cold replay verified beforecall. Each baseline ONEjoint (cash2inclreview), at mostoneexplicit address-only repair ifknownconflict. Allmaterialfinding dispositions checked after actualfinalapply; source-domainpendingpreserved separate. Root+independent fullsemanticQA, oldfailures preserved, no claimfullnativeacceptance. Actual usage afterresponse; modelLuna6HIGH/moneyUNKNOWN; sameDeepSeekUSD1spent0/productionunchanged. FreshthreeDEVmustfollowexactrelease.


L100M firststandardscurrentjoint ONEcall25653IN2269OUT44.953s appliesgoodcontent fixesbothknownerrors, but first model disposition remainsUNVERIFIED solelybecause copiedsourcequote usesregularspacewhere exactsourcehasNBSPin1 100000. Numerictext/words/delimiterssame, finalquoteexact. DoNOTrerunmodelorweakenmeaningcheck: reuse existing validator.normalize_literal_quote (case+whitespace only, preserves digits/tableboundaries) forSOURCE evidence custody, record matchingmethod and preserve rawquote. Add typography-positive/numeric-or-delimiter-negative regressions BEFORErevalidating savedresult,0newmodelcost. Unchanged fullmodelraw/results stayimmutable; separatedatedrevalidationreceipt. This is citation typography compatibility, notsemanticapproval/newdomainvalidator. Fuzzy wording/numeric changes remainunresolved. Full8310PASS1skipped7warnings109.02s beforethisdelta; alloldtestsactual.


L100M cash actual2LunaHIGHcalls89478IN7356OUT141.453s, valid newonline-cashlesson+fivequestions+missingimage proposed; pure blockcompiler accepts7lessons, V9postapply rejects solely max4questions, keepsoriginal6L18Q/9images. Sameoldoverstrict-count class: authorrequest3–4 is practical planning target, not reason to discard safe editor addition of missing source topic. Existing generic course schema accepts1+questions, frozenunit author stillstrict3–4. Proposed V9POSTEDITOR only remove upper4 guard, retainmin3/questions/source/media/ID/ownership checks and practical independentQA. No source or model response changes, revalidate SAME savedjoint2response0calls, preserve originalunappliedfailure; add5questionnewlesson regression BEFOREfix. Also explicit disposition corrected evidence may refer another OWNED lessonbody when correcting course-widecoverage, ratherthan treating reviewer's suggestedtarget as exclusive field authority (earlier owner safe-unbound correction principle/simple_revision_v2scoperestrictions are not V9 semantic rule). Keep actual model target/quote/reason and original finding/provenance; no testexplanationcanclosecontentfinding, source/draft/finalbinding remains. Missing/noopdispositionstillunresolved. DoNOTrerunmodels merelytoformatquotes; abbreviated/changedquotes stayUNVERIFIED, goodcourse retained, no fabricatedsemanticverification. Pendingeditorialevidence isnot domain=source humanambiguity.


### CHG-L100O — proposed BEFORE fresh admission/release candidate selection

RetainedcurrentV9M controls on standards5L17Q/PDF16L63Q/cash7L23Q practicallyCONTENT_GO afterrootactualsource/diffs and independentcompletecomparisons. Preserve initial two reviewerNO_GOclaims anddatedwithdrawals: zero-reporting distractor assertsunconditionaldutyabsentsource; standardspluralinspectionkeydoesnotauthorizeappraiseraloneandacceptedbenchmarksubstanceequivalent. Theseareadvisoryprecision, notautomaticmodeldiscoveryGO. Alloldfailed/native99bremainunaltered. Cashall10sourceassetIDsonceatmatchingoperations; pixels/nativeUIstillunverified. CurrentM actualfresh4calls across3cases191366IN13354OUT258.265s; extraLaddress1call16952IN359OUT11.937s; rejectedN1call17605IN1937OUT39.797s; moneyUNKNOWN/allLuna6HIGH. Revalidation0calls/4knowndeliveries aftertypography/crossownedbody/min3posteditorfix. Pendingliteralquoteproof remainsUNVERIFIED evenwhen actualcontentsemanticallyGO; do not generateagain solelyforcitationformat orrequireownerinterpretationoftechnicalmetadata. No fakeclosedsource/autoapproval.

Candidate0.11.100 nowSELECT fresh router V9 aftersavedcontrols, registerallnewcontracts and requiredcriticalselectors, VERSION/API/WEBmanifestsandCHANGELOG together. HistoricalexplicitV1–V8 jobs retain exactpolicy andcoldrequests; old13V8/20V7 replaymustPASS. Newsource/modulesinattestedimage/coldproof all5newfilesincluded. Nativeversion100 threeFRESHfullcourses in permanentDEVQAonLuna6HIGH onlyafterCI/exactAPI+web+soleVMworkerrelease; source-onlymatricesreusedsameapprovedversions, no-rootknownfindinginwire. SameDeepSeekUSD1spent0 finalcompleteDEV+syntheticprod. OrdinarysafeyieldcontinuationSAMEjob/no completedduplicates, no unknowncallsretry. Production90/customerdata/providerplans unchangeduntilallgatesGO. Thisisrouting/versionintegrationnotanothersemanticattempt.


L100M independent integration review BEFOREfinalfreeze: CORRECTED evidence could quote unchangedtextA in bodyA+B while unrelatedB->C edits cause before!=after, falselyclosing model finding aboutA. Preserve evidence custody asstructuralnotsemantics: CORRECTED sameexistingfield mustcite an exactfinalquote NOTalreadyintheoriginalfield, inadditiontofieldactuallychanged/sourcequote/reason/ownership. Newlessonbodyhasnobeforeandremainsvalid. ALREADY_SATISFIED/NOT_MATERIAL explicitclaimsretainbeforeevidence; no semanticfuzzycasecomparison. Existingfalse/unrelatedmissingdecisionregression plusoldquote/unrelatedchange regression BEFOREfix; no newmodelcall, no contentchange, safe editsretained withUNVERIFIEDfindingifproofinsufficient. Sourceauthority/media/oldpolicies unchanged.


2026-11-12T10:28:18.984388+00:00 L100O FINALLOCALGATES:8320unitPASS1skipped/7warnings96.86s;316critical+manifestPASS;31workflowfiles616PASS2skipped17subtests;baseline1004/2174PASS;releaseversionall3/notesPASS;13V8+20V7exactrequests/finalcoursesreplay0callsPASS;independentreviewclosedMfalse-resolutioncase. FrozenASTgraphsREADY3f757b51/2652files,CodeGraph2570/Graphify35264nodes119153edges2608sources0modeltokens. No native100/DeepSeek/prodacceptance. Scopecommit/pushnext, preservecurrent99b/90rollback.


RUN-native100-standards / RUN-native100-pdf / RUN-native100-cash PLANNED BEFORE POST 2026-11-12T10:52:10.782078+00:00: threeFRESHfullordinaryDEVcoursesserial on exact5c71e89b/version0.11.100/V9, soleworker7a7f1c7858f4c0fb97319ab40482b48c772917eccc17eb6038fab8e5fcf35c91/image926bc4/envdee63de9, APIdep-dbqpigqjnfac739d55ng/Verceldpl_BVSneM5Apcdranq9uVE8DbffgM6A RELEASE_OK. CI43200888416/build43202081503SUCCESS/attested; cold192files/Settings/SSH+free7.14GiB andsoleconsumer/prodprojectionPASS. Same approved sourceversions/hashes standard8febe470/PDF ea0b2408/cash3c73b32e; independentpre-generation source-onlymatricesSHA94940a615c07b9aabc75aebe2310e4d5006aad11fc2577a6033ac6b9cc2a73c5 reusedBECAUSEsourceunchanged, notnewblindreview. ActualrouteLuna6HIGH tobeverifiedaftereachcourse; 2N+3normalstages plusatmostoneexplicitaddress-onlyreconciliationifneeded. No knownsourceerrorhints/rootpatchesincodeorrequest. Everyactualquestion/body/sourceasset independentlyassessed; standardsagainstacceptedbenchmark, cash10imagesauthbytehash/dims/rendercontext. Samejobordinarysafeyieldcontinuationonly/completedattempt0repeats; no retryunknown/failedjobguessing. Per-caseartifact folder H18/native-dev100-CASE storesintent/approvedsource/actualstageusage/timing/fullpreviews andraw/checkpointexports. Stoplaterfreshcasesifmaterialsystemicdefectrequiresfixedsavedresponse. MoneyUNKNOWN(Luna); sameapprovedfinalDeepSeekUSD1spent0. NOprod/customerdatachanges; localcontrolsnotfullacceptance.


### CHG-L101A — proposed BEFORE formatting-only plan accounting and exact owned V9 recovery

2026-11-12T11:05:12.992634+00:00. DEV100 exact5c71/image926bc4/worker7a7/API+webRELEASE_OK. FIRST native standards e156803f-03b8-4b80-b00b-33c65899d62e stopped reconciliation_required95.781s beforeanylesson. Actual ONE Luna6HIGH response25564IN1373OUT29.997sHTTP200/2556bytes rawSHA2ba55199ad0a4566c91a37fc53d62c9e0bb7d9ed905bb70be0f02aac971b1c9e completeownedquarantine. Schema/source/catalogfingerprints/IDs/titles/7coherentunitsPASS; strictcomplete-accounting failsONLYunassignedS37literal'<br>'. Allmeaningfulsourceaccounted. Replayavailabilityfalse because old registeredplan rescueONLYv6/policy6. PredecessorENG059/CHG97 supportingaccounting fixeddifferent omission; doNOTrepeatthatguardchangeorregeneratecourse. ENG065 ownsnewformattingclass.

Keep ALLrequestmessages/formatname/schema/route/policy/group/budgetunchanged so retainedwiree63145d72b8816fda620ffe8072fbf7440e27248ba7b2f0228cef2cec72ced57 canrecoverwithoutnewmodelcall. Separate typed plan transport-structure check from COMPLETE source-accounting inconsumer (samepatternasblock-addresslayering100L). OldV1–V8 final plancompiler remainsSTRICT; alloldvalidrequests/finalcoursesexactunchanged, no blanketacceptanceofmissingcontent. V9 planconsumer deterministicallyclassifies ONLYcurrentlyunassignedliteralwhitespace/standaloneHTMLlinebreaktokensasnon_teaching; preservesoriginalplan+normalizationreceipt/source/catalog/offsets andallmodeltopicselections. No word/numeric/image/heading/condition automaticallydiscarded; meaningfulmissingorforeign/duplicate/cross-scope stillfails. Sourceannotationsarenotsemanticcertification. No prompt/domainvalidator/extraLLMstage.

Extend existing ownedretainedplanreplay narrowlytoEXACTv9-plan+V9policy, structured_shape200knownfullbody/unchangedsource/currentexactrequest/schemaecho/claim+privatequarantine/resultabsence/routefp. Oldv6pathunchanged, otherphases/V7/V8/foreignjobs/unknownnetwork/no-raw NOTnewlyeligible. NewpolicyaddsnoUIbypass/manualDBstatusrewrite. Testactualnativecapturedraw, realproducer/Managed/cloud+ownedcoldpath andallnegatives BEFOREROLL. Preserveoriginalfailedreceipt/modelusage; samejobnormalresumeonlyafternewDEVreadbackpermitsretainedresponse. Onefreshlogicalcourse100→101withknownplanreuse mustlabelversionboundary, notfakeallstagesnew101. No freshPDF/cashbeforefirstfullcontentGO. SameDeepSeekUSD1spent0/prod90unchanged.


2026-11-12T11:27:04.643796+00:00 CHG-L101A review follow-up BEFORE release: classifier must require textual source origin and no asset owner; OCR/visual-description/asset-backed observations never auto-excluded, even literal <br>. Full synthetic quarantined-plan -> owned eligibility/authorization -> actual Managed decoder -> pending finalization -> V9 author boundary required, zero provider POST. Shared semantic-plan V1 transport deliberately validates owned TYPE/structure rather than COMPLETE accounting; valid old wire/result replay stays exact. Invalid incomplete V6 output now reaches strict consumer and may quarantine as stage_finalize instead of structured_shape; remains rejected and is NOT newly replay-eligible. This failure-phase distinction is intentional and regression-tested; no legacy invalid plan is approved, no recovery phase broadened. Native retained V9 structured_shape receipt keeps exact old wire and source.


2026-11-12T11:35:31.037627+00:00 CHG-L101A LOCAL FIX VERIFIED: actual retained native plan wire/source/descriptor/raw all byte-identical; only document_body S37 <br> auto-classified nonteaching, 7units unchanged and following7unitrequests strictPASS,0modelcalls. Provenance guard rejects visual/OCR/asset/unclassified cases. Real synthetic owned quarantine -> Managed replay -> finalization -> V9 author boundary PASS, meaningful missing source remains pending/no result/no POST. Focused116PASS; full8375PASS1skip7warnings116.08s; critical370PASS85selectors; all31CI-scriptfiles616PASS2skips17subtests; qualityruff1004/mypy2174PASS; version101/0187releasecontractPASS. Legacy13V8+20V7 exact request/finalcourse replayPASS0calls. Independent scoped integrationreview94PASS/no actionablefinding, liveDBrecovery NOTverified. First graph preparation correctly refused SOURCE_CHANGED after final lint-only edits; no staleREADY used. Rebuild frozen current source once, then scopecommit/push/CI/DEV101. Original e156 job retained,0planresubmissions, no fresh PDF/cash or DeepSeek, production90unchanged.


2026-11-12T11:38:48.585596+00:00 CHG-L101A navigation final: combined READ_ONLY READY source0c1c9a20633e14d40a8afdabc781d3bbb685dfa18f2bed805d34ce3f374876e4/2655files; CodeGraph1.6.2/2573files, Graphify0.9.105/35296nodes119314edges2611sources/exclusionPASS/0LLMtokens. CodeGraph callers resolves V9 validated_plan -> complete_formatting_plan; confirmed current source and real owned replay tests, navigation is not runtime proof.


2026-11-12T11:55:35.414275+00:00 RUN-native101-standards PLANNED BEFORE POST: SAME logicaljob e156803f-03b8-4b80-b00b-33c65899d62e from100, ordinary exact-retained-plan resume ONLY AFTER release101/controller RELEASE_OK and public retained_response_replay_available=true. Source working8febe470/packet9e09475c, Luna6HIGH; original oneplan25564IN1373OUT29.997s/raw2ba55199 reused, NOTfreshcost/notall-stagesfresh101. Candidate9482bf7a/image28a0d4/CI43211130516/build43212334616attested, worker982cca5f/env113a6cb5/cold193/settingsproof; old7a7warmstopped0retainedrollback-5c71e89b-926bc4c6/free6.61GiB/prodprojection444fdunchanged. API/web exact101controller stillpending, no generation POST yet. Normal17stages for7units includes reusedplan; onlyunstartedauthors/unitreviews/globalreview/joint maycallmodel; atmostoneexplicitaddress-onlyrepairfor knownconflict, no unknownrepeat. Persistintents/polls/source/finalallbody/cards and actualstageusage. Independent unchangedsource matrix+acceptedbenchmark; no rootknownfindinginwire. Fullcoursequality/result and exactactualcalls/token/time/moneyUNKNOWNtobeappended, notinferred. Other fresh PDF/cash waitfirstfullGO. DeepSeek finalUSD1spent0/production90unchanged.


2026-11-12T11:59:24.361906+00:00 RUN-native101-standards ADMITTED: DEV101RELEASE_OK exact9482/28a0/APIdep-dbqqi6/Verceldpl21J/worker982/env113a. PublicDTO nowretainedreplaytrue; ordinaryresume202 SAMEe156, source8febe470approved; session89112runningingestion5. Thisprovesownedadmissiononly, NOTcompletedreplay/semanticacceptance; modelnewusagepending/knownoldplanusageunchanged. No newcoursePOST.


2026-11-12T12:06:21.732903+00:00 ENG065/CHG101A LIVE PLAN RECOVERY PASS: restrictedREADONLYlms_app checkpoint nowcompleted714607d0 withORIGINALmodel-planSHA7b65602a/7units. Newworkerlog400boundedcapture 83lines has0original-planattempt, 7 distinctotherattempts/0duplicates sofar. Proof H18/native-dev101-standards/plan-recovery-live-proof.json. CourseSTILLRUNNING, notfullacceptance/completeusage. Reader0calls/0businesswrites; no manualsource/content/status changes.


2026-11-12T12:11:37.712726+00:00 RUN-native101-standards delivery1 ended ordinaryinterrupted73 after762.375s, publicretained_response_replay_available=false/generation_interrupted andexplicitordinarycontinuationmessage, no courseyet. Thisis safe preclaim delivery-window yield, NOTfullcoursefailure/modelsemanticQA. Beforecontinuation001 proposed SAMEe156 throughordinaryresume with strictstatus/ownedsource/currentrelease/nootheractive guards; completed checkpoints reused, no repeatedknownplan. Fullactualattempt/usageauditaftercompletion. No newlogicalcourse or SQLstatusrewrite.


### CHG-L102A — proposed BEFORE native connector rejection custody

2026-11-12T12:23:12.452529+00:00. ENG066 actual503unknown onauthorunit7, notsemanticfailure. EarlierlocalH22rejection-body capture was not transferred to native managedclient; preserve allsuccessful13checkpoints/216089IN22425OUT and knownplanreuse. Proposed narrow authenticated fully-read finite-rejection receipt with request/stage/route/bodyhash/bytecount andownedsource/claimpersistence; capacity mapping exact, no generic503retry/no invented oldbody/no zero-spend claim. Existing pending_rejection_receipt/quarantine/source-review protocols reviewed and NOT interchangeable retry authority. No implementation/modelcall102 yet. Remainingoldpending is UNKNOWN and cannotbeunlockedretroactively from newobservability. Beforeanyrecovery/replacement owner-authorizedcanonicalfence/source/worker/model-state andexactcost/provenance mustbeverified; never repeatcompleted13stages blindly. FullcourseNOTgenerated, no newPDF/cash/DeepSeek/prod.


### CHG-L102B — proposed BEFORE explicit same-job recovery of one unknown text stage

2026-11-12T12:29:45.015591+00:00. Owner explicitly requests restore e156 without regenerating ready parts after being told503cause/bodylost. This authorizes ONE acknowledged retry of the unfinished pure-text model request, not reclassification of its unknown result/cost. Prior retained raw-response replay(97/101), pending fences and13completedstages preserved. No guessingcapacity/no pendingSQLreset/no existingclaim/result deletion. Add QA-DEV-only owner-scoped optional recovery request to ordinary resume (expected exactpendingstageSHA, UUIDrecoveryID, explicit unknown-outcome acknowledgement). Revalidate currentV9/managedLuna/tenant/actor/terminaldelivery/source/noresult/onepending under admission lock, archive original unknown attempt and pending digest immutably, preserve original privateclaim/resultplans. New requested-stage plan gets a server-bound recovery identity; allotherstage identities/messages unchanged, so13completedresults replay. Only activepending index is retired through this audited API operation, not erased from history; originalcost remainsUNKNOWN. One authorization peroriginalstage, reject concurrency/ABA/changedsource/foreignactor/duplicate andalreadycompleted stage, no genericproduction unlock. Requeue samejob/no newquota charge through existing admission/dispatch guards. Durable recovery overrides come from server-owned jobparams, never client stageplan or modeltext; worker validates exactoriginalplan/digest/source/route before adding retryidentity. Before external retry prove soleworker/managedprovideridle and explicit owner scope. Existing normal/retained/source-first/repair paths unchanged; preserve lostack pendinghold. Capture future managedHTTP bounded full finite rejection code/status/bodyhash/bytes andstage/request/wire/route underownedclaim/source lock, inclcapacity; malformed/incomplete/secret-bearing body remainsunknown. No automatic503retry, no new semanticvalidator/critic. Tests must exercise actualproducer/Managed/Pending journal13cachedstage replay+exactlyonefailed-stage newcall, forcedlostack/duplicate/foreign/source/race negatives. Root owns integrations; boundedwriter owns HTTPclient receipt seam only. LOCAL then version102/CI/exactDEV/coldproof, SAMEe156 recovery; currentproduction90/sameDeepSeekUSD1spent0.


2026-11-12T12:47:28.869376+00:00 CHG-L102B independent P1 BEFORE correction: unchanged failed-stage identity alone doesnotguarantee priorready parts cannotregenerateif prompts/source/routechange. Add server-owned completedstage inventory atlockedauthorization (actualownedresultplans+response/metadatadigests), notjustdummyreadycount. Workerrecovery resetsatV9plan, requires everyinventoried stage exactcached/revalidated andallvisitedBEFOREauthorizedfailedstage. Unknown/mismatchedprefix/changedoldgroup ormissingcachedresult rejectBEFOREanymodelPOST; laternewstages allowedonlyaftertargetreachedsuccessfully. Missingtargetflowalsorejectsnextfreshstage. One explicit recovery perlogicaljob inthisboundedQAoperation (notautomaticchainacrossdifferentstage IDs); ledgerimmutableandoldunknownkept. RealHTTP/fullservice changedearliermessage/route/cap/cachemissing zeroPOSTregressions requiredbeforedeploy. No newsemanticcritic or generation rerun.


2026-11-12T13:05:15.330595+00:00 CHG-L102A/B LOCAL IMPLEMENTED: ManagedLunaHttpRejectedError retains fully read <=1024-byte finite credential-safe connector error (including capacity), status/bodyhash/bytes/wirehash/route/ownedstage. Existing pending_rejection_receipt persists it under exact claim/source lock; incomplete/oversized/duplicate-key/secret-bearing/badlength/unknown errors remain unknown, no automatic retry. Explicit owner-requested unknown-stage recovery is restricted to permanent QA+RenderDEV+managedLuna+same actor/currentV9/sourcepins. One acknowledged operation/job archives original unknown result/cost, keeps original privateclaim/result records, retires only activepending index, snapshots actualownedcompletedstage metadata, creates a new identity for failedstage only. Worker enforces exact cached prefix/frontier and rejects priorprompt/source/route/cap/cache drift beforePOST; models receive no recovery metadata. Original503cause remains UNKNOWN.

Verification: full8444PASS1skip7warnings122.82s; focused69PASS; broader224PASS; critical426PASS97selectors; qualityruff1004/mypy2174PASS; version102/releasecontract0187PASS. Actual native saved13requests/responses and pendingunit7descriptor b09202b6 identical undercurrentV9,0modelcalls; source9e09475c unchanged. Legacy13V8+20V7 exactrequests/finalcourse replayPASS0calls. Independent P1 beforefreeze corrected withcompletedinventory/frontier andoneentry; re-review noactionablefinding. RealHTTP+Pending+fullservice synthetic tests2positive/5drift useactualdecoders/persistence/recovery inventory querywithfakeSQL; no liveDB/RLSclaim. Realadmission/sourcepins/tenantjoblock/dispatchunknown/racesnegative coveredwithfake repositories, notnativeacceptance. Connector actualreadonlyidle proof7fb/2145/profileLuna6/285s/server6498/runner57d1/restarts0/providerchildren0. CurrentDEV1019482/job e156 stillheld;102notdeployed, no native retry yet, sameDeepSeekUSD1spent0/prod90unchanged.


2026-11-12T13:06:18.746296+00:00 CHG102A/B FINAL LOCAL: all31CI-script files616PASS2skip17subtests20.61s; navigationREAD_ONLYREADY98615e225780bd5f27acf63f0bced9cb9d3e2405ab6e36510e519bbdc78006b0/2659files, CodeGraph2577/Graphify35360nodes119574edges2615sources/exclusionPASS0LLMtokens. Exactcaller stage_once->guard_recovery_stage verified in source andrealHTTPreplay tests. Earlier full8444/critical426/quality/version/legacy33 andactual13prefix remainPASS. Scopefreeze/commit102 next; no native102 or modelcalls.


2026-11-12T13:17:24.528316+00:00 CHG102A/B DELIVERY: exactcommit eda24abcd1cfd734210b16e4b63dc94270e74a9e/version0.11.102 pushed feature anddev through canonicalprojectaccount; independentls-remote/accountreceipts+owner-requiredmemorynotes stored. CI43224932748 ACTIVE, buildhelper91722 waits then attestedbuild-only(deploy_to_production=false). VMreadpreflightPASS: soleworker982 idle/queue0/free6.61GiB/memory7.52GiB/prodprojectionunchanged. Samee156 remainsheld/no102resumePOSTyet. Prepared194filecoldproof/recoveryhelper; old13metadata inclauthor_custody compared; actualnewmodelcalls0. H18release102-identity/feature-push102-receipt/dev-push102-receipt/dev102-read-preflight.executed.


2026-11-12T13:27:27.708695+00:00 RUN-native102-standards INTENT: same e156; owner-acknowledged ONE unfinished author7 retry after old503unknown, recovery_id=a4ad3240-870e-4b35-b2e9-e536fab4db81. Exact102/managedLuna6HIGH/source8febe470,13completedstages216089IN22425OUT replay; oldunknown cost retained; no newplan/no customer/prod changes. Evidence H18/native-dev102-standards/submit-intent.json; actualusage/semanticverdict pending.


2026-11-12T13:28:42.211944+00:00 CHG102A/B DEV RELEASE_OK exacteda24abcd1cfd734210b16e4b63dc94270e74a9e/version102: CI43224932748/build43225942552 attestedimage0b07fa8715ed7976a894f8bba2131d5e4191f922fe4e94781c6eb8cea6f40291; APIdep-dbqrrclbedkc73ei4hog LIVE/Verceldpl_E8uBfMqx8VTru7BiBMTctmbJVbhH READYHobby; soleVMworker7a81b1e2193212ab0772cb9c85abf12b77edbd37b9b8d07d3c03f42d236e968b/env21dc9ad6035be5bf9ac3bb89f55c977fcc375d9743e632a250d5c1b48dc931c1/restart0/unless-stopped. Cold194PASS/free6.08GiB; old101982 warmstop0retainedrollback9482/28a; prodprojection444fd unchanged. Freshconnectoridle0children. ONE explicitretry POST accepted202 SAMEe156, nativehelper82993 ACTIVE; all13ready stages expectedcache but finalproofpending. Original503cause/costUNKNOWN; newmodelactualusage/courseQA pending; no PDF/cash/DeepSeek/prod yet.


### CHG-L102C — proposed BEFORE saved-card control: restore measured v16 visible-card operation

2026-11-12T13:43:03.722184+00:00 Native102 recovery PASS: SAMEe156/course06fd1d11, all13oldcompletedresponse+metadata byte-identical/0oldstagePOSTs, exactly4newsuccessfulcalls86626IN7243OUT; totals17successful302715IN29668OUT, old503costUNKNOWN. Full7L26Q root+independentQA NOT_GO: card51500d25 uses peer-dependent “В этом же порядке” without II/inside-office-settlement scope; explicit point-location rule inlesson9cd8 replaces RD association (independent conditional counterexample; no actualbranchmappinginvented). This differs from oldL100D/F/G/H omission-only RDnoun allegation withdrawn atacceptedbenchmark; originalverdict andnewadjudication preserved. Two automatedbodyfindings werecorrected, card miss persisted.

Prior ENG058/CHG-L92C–F: separate explanation role helpedone savedcase butnative92 stillmissedterritory; doNOTrepeatgenericL92prompt. CHG-L93A measuredexistingv16 key-blind UNIQUE/DEPENDS/counterexample contract detectedthissamefailureclass withoutkeys/body/targethints andacceptedpositivecontrol. CurrentV9restoredmeasuredunitbodyreview butdidnotcarrythisquestionoperation; _JOINTvisibilitysentence aloneisnotthesameoperation. L100Nvisible-cards-in-body-review experiment wasrejectedfalseallegation; doNOTrepeatN or exposeanswers tobodycoverage.

Proposedboundedcontrol: exactcurrentnative102saved7L26Q bank withunchangedapprovedsource9e09475c/working8febe470; ONEexistingquestion_scope_request/compile_question_scope_review (v16 counterexamples), no lessonbodies, keys, explanations, targetIDs, oldfindings or rootexpectedanswer inmodelinput. CurrentlessonTITLE remainsvisible. SameLuna6HIGH/32768cap/300deadline; actualproducer/typedclient/custody checks offlinefirst. Recordrawresponse/request/usage/verdict,0nativeAPIwrites/noauthors. Ifitdetectssubstantivequestionissue, separatelyuseexistingjointaddressededitor once, notfullgeneration; preservegoodparts/cached17responses. No appcode/policychange untilmeasureddetection/positivecontrol andfullcontentQA; no newsemanticregex, no primitivecountcap or additionalper-questionloops. Native102threecourseacceptance/DeepSeekUSD1spent0/prod90remainOPEN.


2026-11-12T13:45:07.326927+00:00 RUN-L102C-standards-saved-scope-review INTENT: one existingv16 key-blind full26bank modelreview, exactnativefinalfp868672ec/source9e09475c/working8febe470/baseeda24abcd, Luna6HIGH,0authors/0APIwrites. Offlineactualproducer+wirecardisolation26rowsPASS: lesson_id/id/prompt/choices ONLY; no keys/explanations/body/knownfindings. H24/scope-standards. Failedofflineassertionpreserved,0externalcalls. Actualmodel/usage/QA pending.


2026-11-12T13:51:41.716893+00:00 RUN-L102C-standards-saved-scope-review ACTUAL:1freshLuna6HIGH25778IN6900OUT130.422s,0authors/0APIwrites. Existingv16 key-blind operation detectedactual515peer-context failure without targethints; italsoclaimsquestion88requiresordinaryhours, butrootchecksWHOLEoption0 andfindsitscomprehensive-inspectionclaimunsupported forinsideIIafter18. TreatthisadditionalclaimasUNVERIFIED/likelyfalse; jointeditormustcrosscheck,notblindlyapply. Typedsourcequestions0; compiledproposals4 are2findingtargets plusderivedanswerabilityfeedback,not4independentdefects. Actualcounterexamplematerialitycheckedbyroot. Detectioncontrolpositiveforknownclass,NOTfullcourseGO/nativeintegration. QA-001 recordsmissedpreDEVsemanticinspection; bothdefectsalreadyinsaved13stages. H24/scope-standards raw/value/review/usage immutable.


### CHG-L102D — proposed BEFORE one saved joint correction

2026-11-12T13:54:32.625982+00:00 Same native102 final7L26Q/source9e09475c. Use existing apply_reviewed_course_v9 with exactimmutablebodyblocks, realmodelv16 findings (includinglikelyfalsequestion88, notsilentlyfiltered) plusONEroot+independentgroundedbodyfindingforpositivepoint-location/RDreferentsubstitution. ThebodyfindingisASSISTED, notblinddetectionclaim; question515wasdetectedblindbyoneL102Ccall. Preserveoriginal17checkpoints/nativeNO_GOverdict, no source/manualcourseedits/APIwrites/authors. Convertactualscopefindings toexistingeditorialcontract(domainassessment/questiontarget) withoutinventingnewfindings; keepnarrative-source map onlyasnavigation, notcoverageapproval. Same source/caps/HIGH/schema/ownership validators; ONEjointmodel edit (+existingboundedaddressrepaironlyifactualownedproposalneedsit), rejectgood-cardcorruption. Requireall7bodies26cards/source/benchmarkafterdiff; falseq88claimmustbecrosschecked, notblindlyrewrittenaswrong. Beforeanyproductionintegration measuregenericrestorationonactualsavednegative+positive; no newsemanticregex/generalpromptlore.


2026-11-12T13:55:54.884367+00:00 RUN-L102D-standards-saved-joint-correction INTENT: savedcoursefp868672ec/source9e09475c/working8febe470/baseeda24abcd; existingV9jointapply with2rawL102Cmodelquestionfindings(unfiltered,oneallegedfalse)+1disclosedrootbodyfinding. Luna6HIGH/32768; onejointcall, existingboundedaddressonlyifproposalneedsit(max2). Offlineactualproducer/registeredstage/emptyeditapplyPASS;0authors/0APIwrites/manualcontentedits. H24/joint-correction-standards; fullQA/usage pending.


2026-11-12T14:02:20.518625+00:00 RUN-L102D-standards-saved-joint-correction ACTUAL:1freshLuna6HIGH27162IN3928OUT76.093s;0authors/0APIwrites/manualcontentedits. Twooriginaldefects corrected bymodel; RDfindingwasroot-assisted, card515detectionblindL102C. Modelalso narrowedcorrectq88 inresponsetounprovenfalsecriticism; harmlessclarity, NOTevidencethatcriticwasrightorfalsefindingsarerejected. IntroducedNEWmaterialquestion73b7: asksnumericIIlimitwhilechoicesarecategorylabels andstemalreadyanswersII. Root+independentposteditNO_GO; fullartifacts/diff/oldverdict preserved. Modeldispositionforcard515 containsellipsisinsource_quote, custodyevidenceinvalid, remainsUNVERIFIED despitevalidcontentfix; nofalseautomaticclosure. No needfullgenerationforanyofthese.

### CHG-L102E — proposed BEFORE actual post-editor bank review

2026-11-12T14:02:20.518625+00:00 L102D provesbank-reviewBEFOREjointalone cannotcatcheditor-introducedregression. No applicationintegrationhasbeenwritten. Reuse SAMEmeasuredv16 whole-bank key/body/explanation-blindoperation onACTUALmodel-producedjointresult98f4a0995eafd30776fe1dcb8b097bf8b1c83f1155373945f20b0dfa36c379a7, unchangedsource9e09475c/working8febe470. ONEfreshLuna6HIGH/32768/deadline300, all26cards/ownvisibletitles, no knownfindings/targets/rootexpectedanswer inwire. ThisisPOST_EDIT_REVIEW, nota manuallyfabricatedgoldpositive. Requireindependentvalidationofnewfindings; preservefalseonesasunverifieduntilcrosschecked. Ifitdetectsnewdefect, oneexistingcards-onlytargetedmodelcorrection withimmutablebodies/titles/images/unflaggedcards; no repeatwholecourse/cascade/percardloop. CandidateV10seam, ONLYaftermeasured: delegatefrozenV9 ->ONEposteditorbankreview ->ONEoptionaladdressedcards-onlyrepair, normal2N+4/repair2N+5 calls; findingsnotapproval. Earlierbefore-jointproposalNOTselectedaftermeasuredregression, oldV1–V9replaypreserved. LocalactualsavedqualityBEFOREDEVtransfer; no appcode yet.


2026-11-12T14:02:35.047503+00:00 RUN-L102E-standards-postedit-bank-review INTENT: model-producedsaved98f4a099bank26cards/source9e09475c/working8febe470, exactexistingv16reviewwithoutkeys/body/explanations/knownfindings; Luna6HIGH32768/300s ONEcall. Offlineproducer+isolatedwire26cardsPASS; H24/postedit-scope-standards, actualusage/detection/QA pending. No author/API/prod/providerplan changes.


### CHG-L103A — proposed BEFORE bounded cards-only repair helper/integration

2026-11-12T14:05:48.474763+00:00 BasedonL102C blinddetection +L102Dintroducednewstemdefect +L102Eposteditorcontrolpending55140, preparestructuralcards-onlyrepairleaf apps/api/app/modules/ai/v3/simple_postedit_cards.py andownedtests. Reuseactualexistingblockeditorformat/apply/custody/current-sourceprojection; model receivesfullapprovedsource/currentdecisions+ONLYflaggedcards/ownvisibletitles+findings, no hiddenlessonbodies/othercards. Serverforbidsbody/title/addlesson/unflaggedcardedits, source/draft/IDs/anchors/media/ownerchecked; preserveallgoodfields byte-identical. No lexicalsemanticvalidator/numericdomainrule/prompt-onlyslogan. FalsefindingsmayreturnnoeditwithsupportedNOT_MATERIAL, unresolvedretainedUNVERIFIED notdeleted. RootownsV10controller/dispatch/registries/transport/runtime/version/Git; leafwriterownsnewhelper+newtestfileonly. No freshadmissionpolicychange untilsavednegative/posteditdetection+targetedrepairfullQA andoldV1-V9exactreplays. ProposedstoredV10 wrapsunchangedV9 courseoperation, oneposteditorwholebankv16review, optionalONEcards-onlyrepair (normal2N+4,repair2N+5); keepNbody-onlyreviews+globalbodyreview+joint editor. No automaticrepairloop or genericunknownretry; V9 recoveryfencesnotautomaticallyextended. SamecurrentDEV102/eda/prod90 unchanged; DeepSeekUSD1spent0.


2026-11-12T14:10:58.316937+00:00 RUN-L102E-standards-postedit-bank-review ACTUAL:1freshLuna6HIGH25814IN5751OUT107.687s; failed todetectactualnewquestion73b7numeric-limit/category-label mismatch. Onlyraisedgap-clarificationclaimcontrarytokeptregisteredissuecontext; rootdoesNOTacceptthatclaimautomatically. No nonUNIQUEanswerability. ThereforeL102E bank-onlyposteditorvalidation hypothesisNOTACCEPTED forautomaticV10integration. Preservefailedresponse/request/verdict, no repeatofsamequestion-scopeoperation. CardrepairhelperstructurallyusefulbutUNCONNECTED;15testsPASS only, notdetectionevidence.

### CHG-L102F — proposed BEFORE actual edit-delta editorial review

2026-11-12T14:10:58.316937+00:00 ManualrootandindependentreviewfoundL102Dintroducederrorbyreading4-cardactualbefore/afterdiff. Existingv16per-option sourcepredicatesall26cards missedthisdifferenttype-of-answerdefect. TestdifferentEDITORIAL OPERATION, notsameblindsolveragain: fullcurrentapprovedsource/currentdecisions +ONLYactualchangedvisiblecards(before/afterownlessonTITLE/stem/choices; no keys/explanations/body/unmodifiedcards/knownfindings/targets). Askordinaryeditor toreadexactchange, answerthestemliterally andcheckwhatkindofanswerisaskedagainsttheactualchoices, supportedcondition/actor changes andanswerleaks; distinguishrealdefects/advisory. Existingnormalizededitorialformat/custody, ONEfreshLuna6HIGH/cap32768/300s. DeltaselectionautomaticbyactualsemanticJSONfielddiff,notknownbadtarget. No schemafieldperoption/counterexampletranscription. This mirrorsactualrootoperationonasavededit, nofreshauthors/DEV/API/prodwrite. Ifitmisses, rejectratherthanaddanotherslogan/repeat. No applicationdispatch/policychangeuntilmeasuredpositive. Rootcard-onlyhelpermaynotforbidlegitimatefull-cardindex-onlyfix: partialkeyobjectisinvalidschema, completecardwithcorrectedkeyisvalidtargeteditandmustremainUNVERIFIEDwithoutmeaningproof. Clarifyguardbeforeuse, no new semanticrule.


2026-11-12T14:12:31.188660+00:00 RUN-L102F-standards-actual-edited-cards-review INTENT: actualsource9e09475c/working8febe470 andeditorresult98f4a099, sixbefore/afterVISIBLEcardrecords (fourquestionedits+twounchangedcardsaffectedbychangedtitle), no keys/body/explanations/knownfindings/selectedbadtarget. Existingnormalizededitorialformat; Luna6HIGH32768/300s ONEcall. Offlineproducer/schema/visiblepayloadPASS; H24/delta-review-standards, actualusage/semanticverdict pending. No newgeneration/API/DEV/prodwrite.


2026-11-12T14:15:52.425627+00:00 RUN-L102F-standards-actual-edited-cards-review ACTUAL:1freshLuna6HIGH19722IN1934OUT38.656s. OrdinaryactualdiffreviewBLINDLY detectedexactq73numeric-limit/category-labelmismatch, literalnumericanswerinsummary,0otherfindings/0newsourcequestions. Itcorrectlyacceptsremainingfivevisiblecardcontexts inclkeptgapregisteredclarification. UnlikefailedL102E/v16no per-optiontheorytranscription. Detectionisactual6changed-visiblecardcontrol, NOTyetwholefreshbankcoverage. NextONEtargetedcardmodelrepairwithexistinghelper; onlyq73permitted,bodies/titles/other25cardsimmutable. Rootcorrectedoverbroadleafkey-onlyban: completecardwithcorrectedindexallowed(partialresponseinvalid);16focusedPASS. Basiccurrent_SCOPED_COMMON source/data/approved-decisionguard retainedforhelper, no semanticrule or providerchange.


2026-11-12T14:16:44.696603+00:00 RUN-L102F-standards-single-target-card-fix INTENT: saved98f4a099/source9e09475c/working8febe470, actualmodeldelta-reviewfindingforq73ONLY; oneLuna6HIGH32768/300s correction usingLOCALsimple_postedit_cards helper(existingblockformat/rawcustody/sourcepin/structuralguard), owncard+source/currentdecisions, no lessonbodies/othercards. Offlineproducer/apply/noopPASS; normalenvelopeallrequired source refs preserved;16focusedguardsPASS. Bodies/titles/images and25unflaggedcards cannotchange. H24/targeted-card-standards; no author/API/native/prodwrite; actualusage/fullQA pending.


2026-11-12T14:23:24.653261+00:00 RUN-L102F-standards-single-target-card-fix ACTUAL:1freshLuna6HIGH18025IN1440OUT29.609s. Onlyq73prompt/explanationchanged; all7bodies/titles/images/25peercards/choices/key/source refs byte-identical. Root+independentLOCAL_CONTENT_GO finalfp5537b077d6d825370155c58a5a33cd53e2442f8bd0e36cd5fee4f1c412bb56e1. Returnedsourcequestionisgenuinealreadykeptregisteredthresholdgap, notnewlyresolvednorautomaticallysilentlydropped; oldownerdecisionstillgoverns. ThisisLOCALmodelcorrectionwith1disclosedrootbodyfindingearlier, NOTnative102GO/notappliedtoDB/noauthorregeneration. Root3course/DeepSeek/prod gates remainOPEN.

### CHG-L102G — proposed BEFORE whole-bank ordinary editorial negative/positive controls

2026-11-12T14:23:24.653261+00:00 L102F provedordinaryliteral-answer/edit-awareoperation catchesintroducederror in6visiblecarddeltas wherev16predicate-transcriptionfailed. Beforeanyapplicationintegration, testgeneralizationtoinitialwholebank withoutbeforecards: ONEordinarykey/body/explanation-blindreviewoforiginalnative1027L26Q868672ec (newlyauthoredunapprovedcards), completeapprovedsource/currentdecisions, literalanswerthenwhole-choice fit/requiredconditions; no rootspecificfindings/targethints/domainexample. Existingnormalizededitorialformat/custody; sameLuna6HIGH32768/300s. Ifdetectsactual515 independently, ONEpositivecontrolonsamecorrectedmodelbank5537b077 requiringnoinventedmaterialdefects. Ifnegativefails,rejectwhole-bankoperation ratherthanblindrepeat; do notshipV10on6cardcontrolalone. Thisreplacesrejectedv16postbankhypothesis, notanotherproductioncriticstack. No newauthors, source/DB/DEV/prod changes. Structuralcardrepairhelperstaysunconnecteduntilmeasuredwhole-bankacceptance.


2026-11-12T14:24:18.536776+00:00 RUN-L102G-negative-ordinary-whole-bank-review INTENT: native102saved868672ec 7L26Q/source9e09475c/working8febe470, ordinaryliteral-answerwholebankreview withoutkeys/body/explanations/knownfindings. ONE L una6HIGH32768/300s; existingnormalizededitorialformat/custody, offlineproducer+visible26payloadPASS. Needdetectrealstandaloneissue515beforepositivecontrol/integration; ifmissedrejectnotrepeat. H24/readable-bank-negative. No authors/API/DEV/prodwrite.


2026-11-12T14:30:29.153818+00:00 RUN-L102G-negative-ordinary-whole-bank-review ACTUAL:1freshLuna6HIGH22058IN2651OUT51.860s. Exactlyactualquestion515hiddenpeercontext detected withoutknownfindings; all26literalanswerssummarized,0falseq88finding, keptgap+approvedp2 correctlysource_notes notnewhumanquestions. ActualordinaryfullbanknegativePASS, no native/application integration yet.

2026-11-12T14:30:29.153818+00:00 RUN-L102G-positive-ordinary-whole-bank-review INTENT: sameordinaryrole/schema/source9e09475c/working8febe470 onmodel-corrected7L26Q5537b077, no keys/body/explanations/knownfindings; ONE Luna6HIGH32768/300s, offlineproducer/26visiblecardsPASS. Requirezero inventedmaterialfindings, actualverdictpendingH24/readable-bank-positive. No newauthors/API/DEV/prodwrite.


2026-11-12T14:37:39.619647+00:00 RUN-L102G-positive-ordinary-whole-bank-review ACTUAL:1freshLuna6HIGH22091IN2583OUT50.891s; oneFALSE-MATERIAL/advisoryfinding onregistered-gapwording(q-a912), no actualwrongcategory/action established: keystillcannotassigncategory andrequestingclarificationdoesnotconflictwithapprovedkeepreason. ThuspredeclaredZERO-FALSE-MATERIALpositivecriterionFAILED, doNOTrelabelfindings0/PASS. Negative515detectionstillactualPASS. Needboundedcorrectorfalse-finding/no-harmtestbeforefreshpolicyselection, notanotherreviewrepeat. RawfalsefindingmustremainUNVERIFIED; a safeoptionalclarificationeditisnotprooforiginalmaterial.

2026-11-12T14:37:39.619647+00:00 RDseverityadjudicationseparate: secondindependentv9_editor_safety_review classifiescurrentpoint-locationwordingADVISORY/CLARIFICATION_RISK atacceptedreferencelevel; sourcequalifiesRDgroups,currentfigures/cityassociationscorrect, nodemonstratedwrongoperationalanswerwithoutunstatedpoint-to-RDmapping. Rootacceptsadvisorycalibration: earlierroot+firstreviewmaterialclassificationwithdrawnforreleaseblocking, originalreportsretained. No claimRDandpointinterchangeable; requireactualwrongassociation/escalateifshown. Native102stillNO_GOonreal515, unaffected. TheassistedRDclarityeditwasoptional, notnecessarymaterialfix; ittriggerednewq73, whichwasthenfixedlocally. Donotdrivemorebodyrewritesfromthewithdrawnseverity. H24/rd-practical-calibration.json.

### CHG-L103B — proposed BEFORE unselected ordinary card-review leaf/controller

2026-11-12T14:37:39.619647+00:00 PrepareexplicitstoredV10wrapperthatdelegatesFROZENV9 thenONE ordinaryliteral-answervisiblewholebankreview (measuredL102Gnegative, notfailedv16predicateoperation). ONEoptionalcompletecards-onlytargetcorrectionusesexistinghelperstructuralpermissions. Same2N+4normal/2N+5targetrepair(+existingV9addressfallback1ifactuallyneeded); no repeats/perquestioncalls/domainregex/countcaps/effortchange. Reviewfallibilityisvisible: falsepositivecriterionfailed, unselectedprototypeonlyuntilactualpositivecorrector/no-harmcontrol andsource/fullnativeQA. Rootownsimple_course_editor_v10/policy/dispatch/registries/materialization/transport/release; leafownsnew simple_card_editorial_review.py +focusedtests only, exactmeasuredsysteminstruction andwireprojection. OldV1–V9requests remainbyte-identical; V10acceptsoldinnerV9groupsasexplicitfrozenchildandnewreview-bank/repair-cards:v10groups withsource/draftboundnormalized/blockformats. No silentlychangedV9jobs/newunknownretryfences. Source/humanquestionsanddistinctunverifiedmaterialfindingsmustsurviveevenwhenothercorrectionapplies; sourcequestionsunion,parentreviewstatesnotautocleared. No runtime/freshadmissionflipuntilgates.


2026-11-12T14:44:11.919985+00:00 RUN-L103B-negative-autonomous-postreview-fix INTENT: ORIGINALnative102868672ec/source9e09475c/working8febe470, actualordinarywhole-bankMODELreviewL102Gnegative suppliesq515finding; no humanfinding/targetanswer ininput. ONELuna6HIGH32768/300s targetcorrection withnewleafstructuralguard; bodies/titles/25peersbyteimmutable. Offlineactualproducer/request/applyPASS. H24/autonomous-negative; no authors/nativeAPI/DEV/prodwrite, fullcontentQA pending. Thisisactualcompletebefore/after operation tofeedV10prototype, nottheearlierroot-assistedRDbodycontrol.


2026-11-12T14:48:27.532583+00:00 RUN-L103B-negative-autonomous-postreview-fix ACTUAL:1freshLuna6HIGH18720IN1945OUT38.907s, target515prompt/explanationonly, all7bodies/titles/25peerquestions byte-identical. Finalfp3ba9c15167bdcdca3856480af47cd3875d369af33a944a579fa5c1109c8b0dea. No humanfinding/targetanswerinmodelinput; precedingordinarynegativebank detected515autonomously. Correctorunsolicitedoutside-after18sourcequestionisnotneededforflaggedINSIDEcard; rawreturnedquestionretained, mustnotgainunreviewedsource-human authority. ExistingV9upstreamsourceholds/registeredsourceissues remainunchanged. NativeDBcourseuntouched.

### CHG-L103C — proposed BEFORE source/navigation authority boundary in V10

2026-11-12T14:48:27.532583+00:00 Thepost-cardcorrectorisnotsource-reviewauthority. Itsunsolicitedsource_questions cannotreopenanapprovedsourceorblockalllessons; preserveeachasUNVERIFIED editorialobservation, notsilentlydelete orclaimfalse. A requiredunresolvedtargetfinding remainsblockingeditorialreview; independentlyreviewedgenuinesource/sourcefindingsandALLupstreamV9sourcequestions/holdsremainownedsourcehumanpath. No new semanticclassifier/regex: rolepermissionsseparateauthorityfrommodelclaims. Preserveallrawreview/proposal/sourcequestions/evidence. Bankreviewnarrative_sources are navigationONLY, notauthoritytorewriteunchangedbodyrefs; useinheritedbase.lesson_sources forapplicationreview/helpercontext andkeepactualrawreviewseparately. Correctedcards mayupdatetheirownsource_refs; bodies/titles/images/allunflaggedcards+lesson-sourceownershipremainimmutable. Re-evaluate priorV9findingdispositions againstoriginaldraft andnewfinalfields viaexistingcompilefunction; doNOTblindlyrebaseverifiedclaims/changefingerprints withoutactualfield/quote/sourcechecks. Preserveunresolvedpeer/sourcefindingsevenwhennewtargetfixworks. OwnV10postreceiptbindsitsactualreviewedcourse868/currentresult andsource; nevermislabelthatreviewastheearlierauthorcf984. Materializerchecksseparateancestryandstableper-finding IDs, notonlyqidcollision. Testsforfalseunsolicitedquestion, realupstream/sourceholds, multipleindependentfindingssamequestion, changedpeerquoteinvalidatesoldclaim, out-of-scopeproposalkeepsbasegoodcourse+visibleunresolvednotes. Rootownsintegration; oldV1–V9defaultwireandgatesunchanged.


2026-11-12T14:50:41.011267+00:00 RUN-L103B-positive-autonomous-postreview-fix INTENT: corrected7L26Q5537b077/source9e09475c/working8febe470, actualordinaryreviewpositiveadvisory-false-materialq-gapclaim unfiltered; targetcorrectormustcrosscheck, no falsecritictruthclaim. ONELuna6HIGH32768/300s, all7bodies/titles/25peersimmutable. Offlineproducer/applyPASS; no humanfinding or targetanswer input. H24/autonomous-positive. SourceQsreturnedwillbepreservedunverifiededitorialobservationsbynewroleauthoritycontract, notsilentlydeleted/newhumansourcehold; upstreamindependentsourceholdsunchanged. No author/API/DEV/prodwrite.


### CHG-L103D — proposed BEFORE assembled saved-native V10 LOCAL control

2026-11-12T15:04:33.328884+00:00 CandidateunselectedV10nowimplementsfrozenV9child+measuredordinarywholebankreview+oneboundedcardcorrection, role-authority/unchangednavigation/postreceiptancestry/revalidatedparentclaims. 63helper/registryand12postboundarytestsPASS, freshrouterstillV9/HEAD102/native/produnchanged. TestACTUALrun_simple_course_editor_v10 usingALL17native102cachedresponseswithEXACTmodelrequestdescriptors +ACTUALL102GnegativebankreviewwithEXACTmessages/schema; no newauthors/reviews. OnlytargetrepairmayneedONEfreshLuna6HIGH becausenewserver-ownedlesson-navigationprojectiondiffersfromoldcorrectorinput (intentionalsourceownershipfix, notsemantictextrewrite). Firstofflineallcachedprefix/producer/noopapply0calls; recordfrozenactualsourcefilehashes. Requireactualmodelcallconsumerpermission+sourcepins+old13preservation+final7L26Qroot/independentmatrix/referenceQA beforefreshpolicyselection. Thisusescurrentappmodule, notjustparallelprototype; nativeworker/DB/RLSproofremainslater. FalsepositivecorrectorcontrolL103Bpositive1call18481IN988OUT22.234s madeharmlessgapanswerclarification-only,25peers/bodiesunchanged; literalquoteinvalid soobservationUNVERIFIED, NOTproofcriticwasmaterial. ItsunsolicitedknownsourcegapquestionpreservedwithoutnewsourceauthoritybyV10. Allrawfailedhypotheses/outputsremain.


2026-11-12T15:05:35.565517+00:00 RUN-L103D-standards-actual-app-saved-native-replay INTENT: actualunselectedV10 app/source_snapshot inprivateintent, exact17native102stage request/response digests+exactmeasuredL102Gbank messages/schema offlinePASS,0freshauthors/reviews; modelrepairrequesthasintentionalserver-ownedunchangedlesson-navigationprojection. ONEfreshLuna6HIGH32768/300s targetrepaironly, existingreadonlyDEVworkercredentialpath/imageeda, no nativeAPI/DB/prodwrite. Rootfreezes7appsourcefileswhilecallactive; verifyafteragainstintent. H24/app-control-standards; actualsemanticQA/usage pending.


### CHG-L103E — preserve the existing exact-evidence disposition contract in the scoped card editor

2026-11-12T15:15:54.906865+00:00. Before edit, searched CHG-L100M/L101A/L103B–D, ENG064/ENG058, simple_course_editor_v9.apply_reviewed_course_v9 and simple_postedit_cards.prepare_postedit_cards. Actual assembled L103D reused17native stages+1measured bank with exact descriptors, made ONE new Luna6HIGH repair18814IN1358OUT28.031s, source freezePASS; same7bodies/titles/25peers unchanged, actual515 visible conditions corrected. However the disposition source_quote combines passages with ellipses and compile_finding_dispositions correctly leaves it UNVERIFIED/blocking. LOCAL_CONTENT fix is not automatic closure. All actual outputs/raw values remain immutable. Cause: new scoped request shortened V9's explicit short exact source_quote/final_quote instructions to generic field quotes, losing a known executable evidence contract at path transfer. Restore that specific existing contract in the NEW helper, specify one contiguous source extract without editorial omissions and exact final field. Keep frozenV9 bytes, bank role, source/IDs, finding inventory, literal validator and no-harm guards unchanged. No quote guessing, repairing raw responses, automatic acceptance or semantic regex. Test once in actual app saved-native replay: reuse17+bank, only one changed-request card repair; root verifies all7L26Q plus literal evidence/compiler and field-level immutability. Old failure and rejected controls not rewritten. No DEV/router/prod flip until this local evidence and regression pass.

2026-11-12T15:16:12.008088+00:00 RUN-L103E-standards-actual-app-saved-native-replay INTENT: one actual scoped repair with restored existing literal disposition contract;17native exactresponses+1measured bank reused, no newauthor/review, Luna6HIGH32768/300s;7source hashes frozen in private intent; H24/app-control-r2-standards. OriginalL103D preserved, no quote rewriting/DB/native/prod mutation. Offline prepare then one external run only; usage/content/compiler verdict pending.

2026-11-12T15:19:52.880943+00:00 RUN-L103E-standards-actual-app-saved-native-replay ACTUAL: onefreshLuna6HIGH18951IN1371OUT28.421s,17native+1measured review reused/0authors. SourcefreezePASS, literal source_quote+exactfinalfield existingcompileevidencePASS; onlyq515promptchanged, all7bodies/titles/all25peers/choices/keys/refs unchanged, no humanfinding/contentedits. Actualfinalf104ad7e3aa1a6dcd2ac1ba29b3e4b2fc2a8083f5f2a4a0452d2fee6bb695c9b. posteditstate0blocking/1nonblockingobservation/no newsourcehold; simple_course_artifacts completes. Typing/lint-only edits followed finishedfreeze; exact19-stage currentappreplayPASS0calls/finalsame at H24/app-control-r2-standards/final-local-proof.json. OriginalL103D ellipsisnotrewritten. FullindependentpracticalQA pending, no native103. 110focused passed; firstbaselinefailedlocalnewstyle/typeviolations, scopedfixes applied, no baseline relaxation.


### CHG-L103F — fresh admission selects tested V10, stored jobs retain their own policy

2026-11-12T15:20:15.056519+00:00 Proposed BEFORE router edit. L103E actual assembled saved7L26Q is root+independent LOCAL_CONTENT_GO, blind measuredbank+ONEscopedmodelrepair/finalf104; original17native descriptors and measuredbank exact,0repeat author calls. 110focusedguardsPASS; typing/style fixesawaitbaseline. Prior CHG103B–E restored measuredvisible-cardoperation and exact evidence while preservingV9. SelectV10 only at the SAME two fresh-admission assignments currently selectingV9 (ordinarynewcourse and specificallyeligibleeditorialQA). HistoricalQAmarkers, existingdraftregeneration, storedoldpolicies, recoveryguards and frozenV1–V9modelrequests unchanged. First assert newdefaultinrouteradmissiontest(redbeforeedit); actualassembledownedtransport tests cover V10 child and coldreplay/errors. Criticaljourney manifest includes these selectors, notfile-only placeholders. No additional modelcall required for routing selection. Update release103source/version together onlyaftergates; native103 remains unaccepteduntilthreefullLuna/DeepSeek/livechecks.


### CHG-L103G — preserve unsupported material source-domain findings visibly

2026-11-12T15:25:08.339158+00:00 Proposed BEFORE runtime edit. Independent code audit found a concrete untested combination: existing normalized schema permits domain=source with a question/lesson/course target. V10 role-scope projection excludes it from application, while existing disposition inventory excludes all source-domain findings and source-human hold only accepts source/block targets. Raw finding survives but is absent from user-facing issues. This repeats ENG064 finding-custody class; previous same-question/distinct/body-scope tests did not cover source-domain unsupported-target cross product. Fix projection-to-interface only: every unsupported MATERIAL source finding remains distinct UNVERIFIED blocking EDITORIAL issue; do not invent source-human authority or suppress independently safe card correction. Current genuine source/block holds and all existing findings untouched. First add parametrized question/lesson/course regression through actual V10 controller; verify red, implement, verify green; extend assembled owned-transport/persistence tests. No model prompt/request/source mutation and no external calls needed.


2026-11-12T15:28:21.322486+00:00 ENG064/CHG-L103G LOCAL follow-up: source-domain finding with unsupported question/lesson/course target reproduced3red then3green through actualV10controller; six assembled managed/cloud producer+decoder+journal+materializer casesPASS. Safe flaggedcardrepair stillapplies, unsupportedfinding remainsvisibleblockingUNVERIFIED withoutinventinghuman-sourcehold. No modelcall/source/requestchange. Initial full1038544PASS10FAIL:9oldfresh-policyexpectations plusmissingQA001journalVerificationfield; updatedfresh-onlyexpectedV10 andjournalfields, historicalpoliciesremainfrozen; focused67PASS priorjournalformatfix, currentfullrerunrequired. Separate110newguardPASS/baseline1004/2174PASS beforethissemantic-accountingfix. Native103notdeployed.


2026-11-12T15:33:53.679225+00:00 CHG-L103B–G FINAL LOCAL: full8563PASS1skip7warnings124.50s; critical539PASS121selectors41.98s; newtotal119caseguards(110+3unsupportedcontroller+6assembled) coveredfull; qualityruff1004/mypy2174PASS; CI-script40PASS13.31s; releasecontract0187/185revisions/40deps/388errorentriesPASS. Currentactual19stage savedreplay/materializerPASS0modelcalls/finalf104; literalfixturehasinheritedconversionfidelityhold, preservedV9=V10 (not native sourceapprovalproof). Individualpostreview0blocking/no NEWsourcehold. Root+independent content7L26QGO; independenttechnicalL103G re-reviewnooutstandingblocker. NavigationREAD_ONLYREADY sourcefda810ea4cf54b3baf77a3fcd867c024157901958f10f63b33f3ac915f6033c7/2667files, CodeGraph2585 andGraphify35442nodes119992edges2623sources/exclusionsPASS0LLM. CodeGraphnarrowsactualcaller generate_simple_course->run_simple_course_editor_v10; GraphifyEXTRACTED3hopgenerate_v3_course_from_corpus->generate_simple_course->simple_course_artifacts->postedit_review_state, decisivecode+assembledtestsconfirmdynamicroute. No native103/threecourse/DeepSeek/prodGO. CurrentVMreadsoleworker102idle/produnchanged/free6.07GiB, noimagecleanupauthority.


2026-11-12T15:39:01.677878+00:00 CHG103 source transport: exactef4b9133bb176faaebfbef58e95cf628be74fb5c/version103 onfeature+dev, independentlygitls-remotereadbacks/accountKamillaLMSCRM via canonicalwith_project_github_token; feature/dev-push103 receipts +owner-requiredsanitizedmemorynotes saved. CI43249458052 ACTIVE/buildhelper57756 ACTIVE; no duplicate. Production90/master untouched, nativeDEV102 untilCI/image/env197filecoldproof. Local8563/539/quality/releasecontract/actual19savedreplay0calls andindependentcontentGO complete.


2026-11-12T15:53:48.902844+00:00 CHG103 DEV-stage boundary: ef4b9133bb176faaebfbef58e95cf628be74fb5c, CI43249458052SUCCESS, build-only43251114265SUCCESS attestedimagea6fe8e597bc940d11bccfeeeb5a49cbdb5c5b2b184c8acbde50bf76225cc1853 (deploy_to_production=false). DEVenv103staged45keysSHA46db11fcc9e808c1b4f17a1925cd9be9ab5e14e7860fde69d46cbf663139f28f. Cold197SOURCE-identitystaticPASS, actualcoldexecutionNOTyetreached: image-preflight103.sh failedaftercandidate_pull; subsequentreadonlyproofimagepresent/free5947637760bytes(5.54GiB)<6GiB/all105containers. Existingworker1027a81stillrunning/unless-stopped/produnchanged; no warmdrain/start/controller/native103POST. OwnerapprovalPENDING for exactfour oldstoppedDEVsnapshots96/97b/99b/100 plusownlocalimages; NO deletionauthorityyet. All4nomounts/readonly10001/exited/no restart/0otherimagerefs, registry4/4manifests+allblobsverified. H18/cleanup103-review-packet-complete.json andscriptold-dev103-four-cleanup-reviewed.sh SHAeea51c0bb33ba6f34e94a19fe26c8bf8624a8c9b9ddf14497bb76b8fc706ef37; preserveall101others,current102/previous101,allproduction/rollback/envfiles/DB/volumes. Old8+4cleanupauthoritiesconsumed. AfterexplicitapprovalONLYcleanup->image-preflight103-r2.sh SHA9eb6b50f33f5feffd0711a37c30c7387fb1b7a2c5ab6328e3819fedd2cb5a608/headerDEV103-IMAGE-PREFLIGHTR4-20261112->warmdrain/start103/finish-worker103-reviewed.py/controller. No newmodelcalls. Native103helperspreparedfreshall3V10/readersnotoldrecovery; threeLuna/DeepSeekUSD1spent0/prod/liveOPEN.


2026-11-12T15:58:35.837534+00:00 CHG103 exact cleanup AUTHORIZED by newownerreply and CONSUMED: removedONLYfourstoppedDEV96/97b/99b/100containers+theirlocalimages, registryreverifiedunderexclusivelease; all101othercontainers andproductionreleasestatebyte-unchanged,0volumes/DB/businesswrites. Actualfree8212643840bytes(7.65GiB). H18cleanup103-owner-authorization.json andold-dev103-four-cleanup-reviewed.executed.json PASS. No remainingdeleteauthority; image-preflight103-r2 next, no newnative/modelcall.


2026-11-12T16:05:22.203374+00:00 RUN-native103-standards INTENT: fresh full nativeDEV course, exactef4b9133/version103/V10/managedLuna6HIGH, document=c2257a1d-b12b-42d7-bed5-7e8c0b9bb411, approvedworkingSHA=8febe470deb9633f85e0388862d39ddfd4e07aa09476666fc4e92c5251982f9a. One ordinary generate-course POST, no duplicate/unknown retry; actualmodel/usage/time/semanticverdict pending. H18/native-dev103-standards/submit-intent.json. SamefinalDeepSeekUSD1spent0; production unchanged.


2026-11-12T16:06:49.841553+00:00 CHG103 DEV RELEASE_OK exactef4b9133/imagea6fe/env46db: Renderdep-dbqu5jrm8hqs73888su0 LIVE, Verceldpl_7NvcenwRMehY11DMoTGr1BmyPnZ7 READY/Hobby; soleVMworker307f3c17692d85e84411da409fdbc26bb3716b8b408da46669526ee608c733d6 running/restart0/unless-stopped/1CPU1GiB/user10001/readonly/noports/nomounts. Cold197PASS/free7.65GiB; old1027a81retainedwarmrollback, production90unchanged. NEWstandardsnativejob0ec7e3f0-e9fe-4520-8384-7f4609de7c06 ONEordinaryPOST accepted, helper95084ACTIVE; no duplicateQAactorlogin. SelectedLuna6HIGH, actualpersistedroute/usage/source/contentQA pending. No PDF/cash orDeepSeeknewcalls yet, sameDeepSeekUSD1spent0. Cleanupnewfourauthorityconsumed/no remainingdeletes.


2026-11-12T16:21:54.057181+00:00 RUN-native103-standards delivery1 ACTUAL: samejob0ec7e3f0 safeinterrupted66/no course/retained_response_replay_available=false after741.625s;12successfulstages204718IN19469OUT,12HTTPattempts0duplicates0rejections,actualmanagedrouteLuna6HIGH fingerprintf36cfd62. Readonlylms_app prefixcapturebusinesswrites0/modelcalls0 atH18native-dev103-standards/private-prefix-before-delivery2.json plusproof. NOTsemanticcoursefailure/completion, no rootcauseassignedtoamodel. INTENTdelivery2: ONEordinaryresume SAMEjob via continue-native103.py standards1 afterowner/source/otheractiveguards; preserveall12readyresponses+metadata/custody and exactrequestroute, onlyremainingstages maycallmodel. No newsource/logicalcourse/unknownretry; finalprefixequality/actualusage/contentQA pending.


2026-11-12T16:39:54.591360+00:00 RUN-native103-standards ACTUAL COMPLETE7L27Q/course487a0305-976b-4e29-bfd0-b1aab817e792/samejob0ec7. Delivery1safe-yield741.625s/12stages; ordinarydelivery2 ONLY6newstages, exactall12oldresponse+metadata+custody preserved, total18uniqueHTTPattempts0duplicates/0rejections/333275IN30826OUT; actualLuna6HIGHroutef36c verified. Source8febe unchanged/sourceholdfalse/structuralquotes+refs+onecorrect/choicesPASS. ROOT+independentfullcontentNO_GO: lesson4genericvisibletitle andthreeIIcards lackoperativeinside/outside location, yetkeyinside-onlysame-day/firstworkingday/refusal paths; outsidebranchdifferent. Actualordinarybankreviewmade27literalanswers butsilentlyassumedinsidefromavailablechoices/context andreported0findings. ThisisFAILUREofL103generalization; doNOTclaimGOonpriornegativecontrolortechnicaltests. Allrawsource/outputs/initialemptyreviewpreserved. No manualedits/PDFcashfresh/deepseek/prod. Investigationnext onSAVEDnative103 toseparatestemanswerabilityfromoption-drivenassumption; no newfullgeneration/semanticregex/geo-specificrule.


### CHG-L104A — proposed BEFORE saved per-block comparison and full local replay

2026-11-12T16:45:17.273091+00:00 Owner again requires full LOCAL new generation before DEV, and explicit comparison of successful/failed variants of SAMEsourceblock. QA001 recurrence: L103 localappcontrol replayed17oldnative responses+measuredbank andonefreshrepair; it didNOTperformafreshfullgeneration. Localcontrollednegative/positive successes were insufficientgeneralization, yetfresh18callnativeDEV103 revealedthreevariants ofknownscopefailure. Thiswasprocesserror; no claimnative-only necessity. PauseallfurtherDEVgeneration/rollout (103service remainshealthy/current, production90unchanged). First collect exact source/block/revision-linked good/bad variants with actual visible titles/stems/keys/expectedsourcecases and measuredreviewverdicts; preservebadandgoodimmutable. ReplayALL18currentnative103stages locally with exactrequest descriptors andsameappV10,0newmodelcalls, reproducingactualfailedcourse. Thisproveslocalreproductionnotfreshacceptance. Thenchooseonecausalexperiment fromobservedcomparison, notrepeatanothergenericprompt. Runtimecodeunchangeduntilmeasuredsavednegative+positive. AfterfixrequiredTHREEFULLFRESHLOCALcourses onactualapprovedcorpora/LunaHIGH+matrix/reference, thennativeDEVthreecourses/DeepSeek/prod whenGO. No localDockerPG/no customer/rights/plans/sourcechanges.


### CHG-L104B — proposed BEFORE opt-in preservation of semantic-unit title context

2026-11-12T17:00:41.905350+00:00 Prior CHG-L104A/QA001 and ENG058 scope findings reviewed against actual V6/V9/V10 assembly. Full18-stage exact native103 replay reproduced original7L27Q/threebadcards with0networkcalls. Same-block comparison preserves native102/native103, two saved corrections and owner-accepted reference; corrected snapshots are NOT fresh generations. Independent projected-title audit resolves the three current missing-location blockers with actual planned u4 title, with no bodies/cards changed; original native103 remains NO_GO. Verified code loses plan title twice: V9 partial before unit review, V6 final assembly. Proposed LOCAL ONLY opt-in retains BOTH planned topic and authored title in the actual learner-visible title before existing reviews; preserves content, IDs, questions, sources and raw author response. No new model critic, geography rule or semantic certification. Shared title assembly must be used at both seams. Default false preserves every old policy/request, no router/admission/version/provider change. Existing addressed title editing remains allowed because plan is fallible; this is preserving supplied context, NOT locking it as truth. Regression drives full V10 path with different plan/author titles and observes actual unit/global/bank review plus materialized quiz title; an intentional addressed title edit remains possible. Test red BEFORE code. Fresh LOCAL full-course acceptance must follow; this opt-in prototype must NOT be deployed solely on saved projection or deterministic tests. Run registration/source hashes/HIGH/source-matrix-reference verdicts required for3fullLOCAL courses before furtherDEV content transfer.


2026-11-12T17:05:23.862073+00:00 CHG-L104B LOCAL prototype: optional shared title assembly now used at BOTH V9 pre-unit-review and V6 final-assembly seams, opt-in propagated by V10. Default false/no policy or admission change; deployed ef4 unchanged. Full pipeline regression initially default1PASS/opt-in2RED missing parameter; after implementation43focusedPASS, materialized assessment-title3PASS. Intentional addressed title correction remains effective; plan is not locked as truth. Quality baseline1004/2174PASS. H25 same-block comparison contains28questionvariants across5snapshots (actual JSON count verified). Independent planned-title projection reviewed all27cards: original3missing-scope blockers resolved in experimental visibility only, no other confirmed material failure; source/body/cards immutable. This is NOT fresh generation or native acceptance.

RUN-L104-FRESH-standards INTENT: next operation is ONEcomplete fresh LOCAL V10 pipeline with opt-in context preservation on approved standards8febe470/packet9e09475c; actualLuna6HIGH, no priorcourse/errorhints/cache, no DEVjob/DBbusinesswrite/providerchange. Existing managed connector is inference transport only, engine runs on workstation. Per-stage request/raw/custody/usage/validation and full result/materialization retained at H25/fresh-local-standards. Unknown response stops/no retry. AllengineV3sourcehashes saved before firstcall; semantic verdict remains PENDING until full source/matrix/reference review. No blanket count- or schema-based semanticGO. Prior native10318calls333275IN30826OUT remains NO_GO.


2026-11-12T17:11:27.931860+00:00 CHG-L104B technicalproof: all8566unitPASS1skip/43focused/3materialization/qualityPASS andactual35oldV9/V10 descriptors unchanged0newcalls. GraphREADY0b072369 andbothcallers verified; independentread-onlystaticreview no concreteblocker. Helper-generator finalprint NameError andstandalonereplay missingapp importpath occurredLOCAL beforeanynetwork inthosecommands; fixed scopes anddidnotrerunexternalrequests. Whole-fileCRLFrewrite caughtbydiffstat, LFrestoredwithassertedidenticaltext/prior-dirtycontentpreserved; diffcheckPASS. FreshLOCALstandards71240remainsactive/sequential; semanticGO remainsPENDING, no nativeDEVadmission/prodchange.


2026-11-12T17:19:20.650603+00:00 RUN-L104-FRESH-standards COMPLETE LOCAL_PRACTICAL_GO root+independent,7L26Q/allread,18fresh0cached0duplicates, actualLuna6HIGH all18request/responseconfigs verified,319757IN31723OUT/650.984s/priceUNKNOWN. One automatic global finding and joint actor-phrase correction, onlylesson2body changed;6otherbodies/all7titles/all26cards unchanged,0manualcontentedits. No sourcequestions; registeredthresholdgap remainsunclassified. Two advisory clarity issues retained, no perfection-based rejection. Exactfinal18dea5e3; H25/fresh-local-standards/{result,summary,practical-verdict}.json andquality-view.md. Same-block dataset extended immutably toafter-local104 file; original good/bad28rows preserved. Native103 remainsNO_GO; noDEV/prodacceptance.

RUN-L104-FRESH-pdf INTENT: ONEcomplete freshLOCAL onapprovedDI workingea0b2408/packet1db4da1f, Luna6HIGH, samefrozenprototype/no knownerrorhints/savedcourse/cache. Existingapprovedsource preparation/selectedpart preserved; order excludedbyexistingownedselection, no HRlifecycle requirements added. Per-stage evidence at H25/fresh-local-pdf; unknown stops/no retry. No nativeDEVjob/businesswrite/providerchange. Afterfullcompletion source/matrix practicalQA before cash.


2026-11-12T17:26:16.884743+00:00 RUN-L104-FRESH-pdf STOPPED LOCALLY after1known preserved plan response/18units, 64555IN/2699OUT/52.015s; no authorrequest/no course/no nativeDEVjob. matches_owned_structure=true, missingONLYS28 introductory normative-basis paragraph. Rawplan/value/usage/validation/diagnosis retained; no structuralforeignIDs/overlap and no unknown response. This is model accounting omission plus absence of bounded plan correction, NOT document ambiguity and NOTsemanticcourseNO_GO. DoNOTregenerate/discardthe18unitplan or regex-classifythemissingmeaningfulparagraph. H25/fresh-local-pdf/failure-summary.json. Need one model-owned accounting decision and same-known-plan continuation through testedtransport; not implemented/accepted yet.


### CHG-L104C — proposed BEFORE bounded model-owned plan-accounting recovery

2026-11-12T17:29:04.306658+00:00 Reviewed ENG065/ENG068, CHG101A and current semantic_plan/V9/V10/service/transport. Actual freshLOCALPDF known HTTP200 plan has18goodunits, onlyS28 unassigned; originalraw/custody/descriptor preserved, noauthors started. Do not broaden formatting-only regex, auto-discard meaningful source or rerun entireplan. New V11-only path accepts owned structural plan first; if strict complete accounting fails solely on missing source, ONEtyped model assignment delta allocates missing IDs as primary/supporting/nonteaching with reason, optionally a new coherent unit for uncovered instructional material. No original unit/title/assigned source can be silently changed; complete strict compiler validates merged result. New schema binds source+originalplan fingerprints, allowed missing IDs and existing units; preserve raw proposal and normalized plan lineage. It is navigation, not source/semantic approval. No extra critic or retryloop. V11 reuses V10 reviews/scopedcardrepair plus measured titlecontext; oldV1–V10 request/validator defaults frozen. Register newpolicy/contract/stage in service, managed/clouddecoder/retainedownership BEFORE calling model; do not widen V9explicit-unknownretry. Tests first: actual savedfailure0calls, compactdelta positives/negatives/newunits, completeplanzeroextra, fullmanaged/cloudowned coldreplay, exactold35+standards18 descriptors. Previously accepted freshLOCALstandards may transfer only with exact current-request/result replay demonstrating newinactivebranch, never relabel replay as fresh. LOCALsamePDF continuation reuses originalknownplan0POST, firstfailure immutable; no native/production mutation until3LOCALGO andnativegates. Independent read-only integration inventory completed; no runtimecode for this stage yet.


2026-11-12T17:43:38.840521+00:00 CHG-L104C LOCAL implementation/gates: V11-only structural-plan-first +ONEtyped missing-slice allocation, existingV10reviews/titlecontext; olddefaultsfalse/routerstillV10/noadmissionflip. Source/plan/missingIDs/unitsbound, optionalnewunit, strictcompletecompile andoriginal/proposal/canonicalreceipt. Full8661PASS1skip7warnings122.95s, realmanaged/cloud/cold123PASS andcontract/pipeline16PASS; quality1004/2174PASS. Fulltransportcaught missing is_practical_author_stage registrationLOCALLY (v11_missing branch), fixedbeforeexternalmodelcalls; doNOTclaimtechnicalgreen meanscontentGO. Independentstaticreview no concreteblocker. Exact18acceptedfreshstandardsrequestCONTENTS+final18dea replaythroughV11 unchanged0calls (onlyplan groupnamespace v9->v11), no repairused; thisisTRANSFERREPLAY, notnewfreshgeneration. PDF actualoldplan reused0calls to newrepairboundary; runnerstrictschema+Managedprepare+V11admissionverified0calls, missingonlyS28; H25/pdf-v11-continuation-preflight-proof.json. NavigationpreparedCG2589/GF35474nodes120157edges2627sources/exclusionsPASS; frozenreadbacknext.

RUN-L104-V11-pdf INTENT: resumeoriginalLOCALPDF logicalrun usingknownoriginalplan729058cf andsameactualmessages/schema, ZEROrepeatplanPOST. NewoutputH25/fresh-local-v11-pdf; onecompactmodelallocation then18existing-unit authors/reviews/global/joint/cardbank, normal2N+4 plusONEaccountingcall. No humanclassification/errorhint/course supplied. ActualLuna6HIGH/sourceea0b2408/packet1db4da1f; fullsource/code/helper/runner/clienthashes savedbeforecalls. No newnativeDEVjob/DBbusinesswrite/prodchange. Preserveoriginalfailedattemptcost64555IN2699OUT52.015s andappendnewusage separately. Unknownresponse stops/no retry; no loop. Finalsource/matrix/content/ownedassetQAmandatory.


2026-11-12T18:18:39.680135+00:00 RUN-L104-V11-pdf COMPLETE LOCAL_PRACTICAL_GO root+independent/all18L71completecards; new40Luna6HIGH calls944884IN77135OUT1581.203s, plusoriginalplan1call64555IN2699OUT52.015s countedseparately (41logicalcalls,1009439IN79834OUT; engineering-gapwalltimeNOTexcludedfromhistory orrelabelledasmodeltime). Originalplan729058cf reusedexact0POST/18unitspreserved; onlyS28supportU1 allocation frommodel. Rootsource/hash end checksPASSallV3/helper/runner/client; final51d9ac35. Jointchanged12bodies7cards/alltitlespreserved; sourcequestions0/unresolvedmaterial0/manualedits0. No supportedsemanticregression; advisoryconjunction/language/style retained, falsematerialpurpose-phrasecriticism notcountedasdemonstratedwrongaction. Sourcefidelityfixturehold preserved, notnativeapproval. No DEV/prodacceptance, standardsGOtransferunchanged. H25/fresh-local-v11-pdf/practical-verdict.json.

RUN-L104-V11-cash INTENT: ONEcompletefreshLOCALV11 onapprovedcash3c73b32e/packetef7a5425, actualLuna6HIGH, no savedcourse/knownerrorhints/cache. Tenownedillustrations/sourcepreparationpreserved; sourceimagepresence/placement and actualrendering separate QA, no falsepixelproof. Per-stage typedrequest/raw/custody/usage pluscode/helper/runner/client hashes savedbeforecalls atH25/fresh-local-v11-cash. No nativeDEVjob/businesswrite/providerchange; unknownstops/no blindretry.


### CHG-L104D — proposed BEFORE four retained-course editorial-input controls

2026-11-12T18:56:44.588473+00:00 Freshcash9L36Q/22calls completeLOCAL, NOTGO: root+independentidentifywrong/ambiguousinterest-directioncard94b353 andeditorloss ofexplicitexpert-any-operationreceipt duty. All10images11placements preserved andsourcepixelsmatched. Threecorrected-contentfindings remainUNVERIFIED solelybecause modelstitched/changedliteral source_quote (signaturetemplate/separatefiscalfunctions/general-v-specificreceipt), notbecausebodyfixabsent. Preserveall raw/outcomes; no DEV/push. PriorCHG-L102C–G/103A–G andL92body/cardseparation reviewed. Currentblindbank deliberatelyreceivesno authoredkey/explanation, andno editedbodies: it cannotdirectlycheckwrongkeys orposteditorbodyregressions. Actualcashbanksummarymatchedreturned-interestlabel despiteclientassubject, so keyvisibilityaloneisnotclaimedassolecause. New experiment changes EDITORIAL TASK INPUT, notanothercriticlayer: source+separatelylabelledfinalbodytexts+standalonecardswithauthoredkey/explanationasUNTRUSTEDclaims; operator-role derives literalactor/action/object/direction/conditions beforecheckingkey, bodycoverage countsONLYbody notquestions. Four unchangedsavedcasesAstandardsGO/BPDFGO/CcashNO_GO/Dnative103NO_GO; no knownfindings/expectedanswers/targethints injected. Reuseexistingnormalizededitorialcontract/realmanageddecoder/custody, oneLuna6HIGHcallpercase, no writers/regeneration. Requireknownmaterialnegativescaughtandpositivefalsefindingsadjudicated; Dspecificallyguardsagainstreintroducingbody-to-cardcontextleak. Do not replaceV11finalbank/guards until measured. Source-quotation metadata is not semantictruth; do not silentlywaiveproof orclosefindingsonunrelatededits. Anylatermetadata-contractchange needsseparateexplicitproposal/negativecontrols; currentcodefrozen.


2026-11-12T19:02:31.284326+00:00 RUN-L104-V11-cash ACTUAL LOCAL_PRACTICAL_NO_GO,9L36Q/final3839f61/22fresh Luna6HIGH calls583290IN47190OUT947.547s. Root+independent fullcourse review found interest-flow card94b353 and posteditor loss of explicit expert-any-operation receipt duty. Three actually corrected content findings remain UNVERIFIED because literal source_quote was stitched/changed. Preserve original raw/summary/failure outcomes; no manual edits or false source-human gate. Ten original images byte-matched/viewed,11placements correct; native rendering NOTVERIFIED. H25/fresh-local-v11-cash/practical-verdict.json; CHG-L104D four unchanged-course review controls next, no full regeneration/native release. Selected private helper prepares actual producer/managed schema0calls; no runtime prompt change.


2026-11-12T19:09:02.698287+00:00 CHG-L104D ACTUAL four saved-course reviews completed: cash detects1confirmed direction question; native103 detects3confirmed missing-location questions; acceptedPDF0findings; acceptedstandards2false material completeness claims (nonexhaustive correct options). Bodyreceipt concern recalibratedADVISORY root+independent, no proven wrong action. Reviewer findings remain unverified, not automaticapproval. NextINTENT one existing scoped card-corrector call per cash/native103/standards on MODEL-produced findings, no root hint or expected correction. Check whether corrector rejects unsupported criticism or preserves meaning, corrects bad cards and leaves all unflagged bodies/titles/cards untouched. No fresh generation or runtimecodechange. H25/run-editorial-repairs104.py actualproducer/managed0callprepare cashPASS.


### CHG-L104E — proposed BEFORE integrating the measured final operational editorial task

2026-11-12T19:10:59.422853+00:00 Prior CHG-L104D four unchanged-course controls: detects4confirmed material cards, acceptedPDF0, acceptedstandards2unsupported material completeness claims. Reviews are UNVERIFIED, not semantic approval; existing scoped model corrector now adjudicates/corrects without root hints. Cash corrector changedONLY94b353, exactsource/finalquotes verified, no bodies/titles/othercards changed; freshrootQA pending. Proposed V11-only final operational task exactly reuses measured SYSTEM+payload/source/schema, replacing finalblindbank instead of addingcritic. Scoped existing block-delta corrector may fix only material-target questions or body blocks owned by material-target lessons; other bodies/titles/cards/media/navigation frozen. Unsupported broad targets retained visibly, never silently dropped or mapped to human source ambiguity. Sourcequestions authority unchanged. Full receipt reconstructs beforecourse and revalidates all earlier findings after edits. Old V1–V10 defaults/messages remain frozen. V11 joint instruction additionally requires one contiguous source quote from one citedblock, no stitched evidence; knowncashjoint response must be continued once, not regenerateauthors or waive3unverifiedclaims. Test request projection/key/body boundaries, unsupportedtargets, allowedbody/forbiddenpeerbody/media/stale receipts, realmanaged/cloudcold matrix BEFORE external candidate calls; actual four request equality vsprivateexperiment mandatory. No freshadmission/push/prod until localcoursequality andnativegates.


2026-11-12T19:17:25.665022+00:00 CHG-L104E LOCAL implemented V11-only operational finalreview and scoped lesson-body/question correction with unchanged schemas/stage ownership; olddefaultsfalse. Initial161focused incl123ownedmanaged/cloudcoldPASS; newmedia duplicate/caption negative2RED then36focusedPASS andquality1004/2174PASS. Independent audit found globalimageset insufficient; operational editor now preserves full image markdown occurrence/order pereditedphysicalBODY, notjustURLset; old V9 relocation remainsunchanged. Wholecourse body scopes/ancestry/defaults reviewed; fullregressionpending. Cash previous isolatedmodelcorrector fixedONLYq94b353/1call35482IN1726OUT35.141s/literal dispositiontrue; acceptedstandards oldcorrector needlesslyexpanded2goodchoices and1literalquoteinvalid, no semanticacceptance. INTENT existingcashlogicalruncontinue: actualV11 replays20known plan/authors/unitreviews/global requests exactly0POST, thenONEnewjoint withcontiguousquoteinstruction plus finaloperationalreview andatmost1scopedcorrection. No newauthor/source/manualhints; originals preserved. H25/run-cash-editor-continuation104.py ->continued-local-v11-cash-editor. Local20prefix replayNOTfreshgeneration; newusage separately. No native104/push/prod.


### CHG-L104F — proposed selected-unit question review, no new reviewer calls

2026-11-12T19:25:30.738840+00:00 CHG-L104E continuation actual3newcalls preserved20oldrequests0POST; all5oldquote dispositions nowliteralvalid andbodyreceipt clarified, but finalreviewmissedunchangedcashq94 previouslydetectedindependently. Thus finalwholecourseoperatorreview alone NOTstablesemanticacceptance; finaldcc7c40e remainsNO_GO, not relabelledsuccess. Root+independent preserve earlier successful modelcorrection31406981 ratherthan loseit. Existing V9 source-unit review schema knowsquestionIDs butitsinputandtask explicitlyomit ALLquestions/keys/explanations. Proposed V11-only sameexistingunitreviewcall reads separated unitbody and3-4completecards withsourceunit conditions; applies same measuredrole at local meaningful-unit scale BEFOREjointeditor, so foundquestionfindings joinexisting durable material inventory. No addedcritic or callcount, no semanticregex. Prior body/test separation retains proof rule: onlybodycountsasteaching; onlycardtitle/stem/choices countvisiblefacts. Before runtimechange test five targeted savedunitcontrols cash/native103 negatives; twoacceptedstandards refusal units andacceptedPDF unit positives. Exact same unit source selection/schema/group/currentraw authordraft retained; no knownfindings/errorIDs/expectedanswers inwire. H25/run-unit-controls104.py actualproducer/managed0callprepares cash/nativePASS. Modeloutcomesandprecision mustbeadjudicated, not assumed. Fullcandidatecurrently8666testsPASS1skip/quality1004-2174/graphREADY; no native104 or production change.


### CHG-L104G — proposed stem-only answer control BEFORE author-option comparison

2026-11-12T19:29:07.013259+00:00 CHG-L104F REJECTED without runtimeintegration: cash selected-unit4cardreview STILLmissedq94, native103selectedunit foundONLY1of3knownscopefailures. Remaining3positivecontrols NOTcalled because negativehypothesisfailed; no spend tocollectirrelevantgreens. Oldbody/card/key-blind reviews allstillshowchoices; exposingkeys/bodydidnotresolve anchoring reliably. New test changes actual information available: source+ownvisiblequestiontitle/stem ONLY, no choices/key/explanation/body. Employee independentlyanswers before author suggestions exist. Use existingtypedreviewcontract andactualselectedsource/group/manageddecoder, ONEcash4questioncontrolfirst, no expectedanswers/findings/IDs suppliedasprompt. Ifindependentanswercontradicts authoredkey, a subsequentexistingmodelcorrector may compare thatanswer withfullcard; no semanticregex or extraunitcritics. Thisisnotyetimplementedorvalidatedruntime, no promotionbasedononeanswer. ExistingV11E source remainslocal/3nativegatesopen, lastcashNO_GO.


2026-11-12T19:33:05.659892+00:00 ACTUAL per-document/model processing receipts (all LOCAL, no author rerun/native mutation; cached20 notnewspend):

RUN-L104-editorial-controls-cash | gpt-6-luna/HIGH | 1newcalls/50072IN/5079OUT/95.921s | DETECTED_ONE_CONFIRMED_CARD_DEFECT; body concern subsequently advisory | .release-evidence/reused-good-blocks104-20261112/editorial-controls-cash
RUN-L104-editorial-controls-native103 | gpt-6-luna/HIGH | 1newcalls/26256IN/3600OUT/69.734s | DETECTED_THREE_CONFIRMED_LOCATION_DEFECTS | .release-evidence/reused-good-blocks104-20261112/editorial-controls-native103
RUN-L104-editorial-controls-standards | gpt-6-luna/HIGH | 1newcalls/27011IN/3424OUT/64.968s | TWO_FALSE_MATERIAL_COMPLETENESS_CLAIMS | .release-evidence/reused-good-blocks104-20261112/editorial-controls-standards
RUN-L104-editorial-controls-pdf | gpt-6-luna/HIGH | 1newcalls/88681IN/4708OUT/88.719s | ZERO_FINDINGS_ON_ACCEPTED_COURSE; not independent approval | .release-evidence/reused-good-blocks104-20261112/editorial-controls-pdf
RUN-L104-editorial-repair-cash | gpt-6-luna/HIGH | 1newcalls/35482IN/1726OUT/34.781s | ONE_MODEL_CARD_CORRECTION_VALID; other content unchanged | .release-evidence/reused-good-blocks104-20261112/editorial-repair-cash
RUN-L104-editorial-repair-standards | gpt-6-luna/HIGH | 1newcalls/20249IN/2238OUT/43.531s | UNNECESSARY_TWO_EXPANDED_CHOICES; one invalid literal disposition; NOT_ACCEPTED | .release-evidence/reused-good-blocks104-20261112/editorial-repair-standards
RUN-L104-continued-local-v11-cash-editor | gpt-6-luna/HIGH | 3newcalls/150268IN/10186OUT/196.032s | NO_GO_UNCHANGED_INTEREST_CARD; allfive upstreamliteraldispositionsvalid; body/media preserved | .release-evidence/reused-good-blocks104-20261112/continued-local-v11-cash-editor
RUN-L104-unit-controls-cash | gpt-6-luna/HIGH | 1newcalls/21331IN/1954OUT/38.547s | REJECTED_HYPOTHESIS; samecard missed despite4-card unit | .release-evidence/reused-good-blocks104-20261112/unit-controls-cash
RUN-L104-unit-controls-native103 | gpt-6-luna/HIGH | 1newcalls/17273IN/1626OUT/32.859s | REJECTED_HYPOTHESIS; only1of3 scope defects detected | .release-evidence/reused-good-blocks104-20261112/unit-controls-native103
RUN-L104-stem-only-cash | gpt-6-luna/HIGH | 1newcalls/20335IN/659OUT/15.312s | REJECTED_HYPOTHESIS; purchase answer repeated without choices/key/body | .release-evidence/reused-good-blocks104-20261112/stem-only-cash


### CHG-L104H — proposed recovery of independent direct card EDITOR, not another reviewer

2026-11-12T19:38:44.618785+00:00 Exacthistory reread100N confirms selectedunitkeyless-card trial alreadyREJECTED after39.797s andfalsepositivecalibration; new104F differedbykeysvisiblebutsamevisibilityhypothesisalsofailed, notintegrated. 104G stem-only control actual20335IN659OUT15.656s alsomissedcashq94; donottryit anew. Twoindependentauditors agreegeneratedcardneedsoperationdirectionorfaithfulnamedoperation; sourceSRC23containsrefundoperation,categorylabelsSRC71/75 elsewhere. Fulldocumentalreadyphysicallypresentinmissedreview, so merelyaddingsource text isNOTprovenfix. Human sourcegateforgeneratedcardmistakeREJECTED; sourceitself coherent.

Current V9 jointeditor reconciles questions associatedwithchangedteaching; V10 finalcorrector seesONLYflaggedcards andisSKIPPEDwhenbankmisses. HistoricalV6/V7/V8 hadseparateindependentALL-CARD editor (_CARDS) withsource+revisedlesson+everykey/explanation; preservedfiledoesnotmeanitrunstoday. Proposed ONEprivate savedcashdirect-card edit usingthatactualrole+existinggrammarcomparison, no knownfindings/targetanswers, all36completecards sourcefull, bodies/titles/additions/navigationimmutable. Generalconservative synthesisrule: ifsourceonlynamesoperation/category withoutactorrelation, askaboutliteralnamedoperation ratherthan inventdirection. Nonexhaustivecorrectanswers doNOTneedwholeprocedure. Existingblockformatv1/realproducer/manageddecoder/scopevalidated0calls, no newvalidator/schema/domainregex/critic. H25/run-direct-card-editor104.py cashdcc7. Ifgood, positiveacceptedstandards/PDF controls beforeproposingreplacementof finalreview+conditionalrepair byONEindependentcardedit; no automaticsemanticapproval or newhumanhold. Thisdiffersfromallprior104reviewtests: modeldirectlyeditsunreporteddefects instead of writing findings thatgatewhethereditorruns. No runtimeintegrationyet.


### CHG-L104I — existing source-only relation reading, before any new graph implementation

2026-11-12T19:44:49.940734+00:00 104H directall-cardeditor FAILEDwithoutintegration: onecall42253IN1416OUT29.531s,0edits/finaldccunchanged. No positivecalls justified. Sourceclosureaudit points to disconnectedrefund-operationSRC23 andclassificationSRC71/75; merelyselected4cards/nochoices/body/allsource didNOTfix. ReuseEXISTINGV7source_semantics_format/_READ andV8minimalspan/qualifiergrammar onceonentireAPPROVEDcashsource, NOcourse/questions/knownfindings. Newstage/format/graphDBNOTcreated. ActualV7stage/producermanaged0callpreparePASS; sourcefacts remainfallible/quotesnotsemanticproof. Examinewhether source-onlyreading explicitlypreserves actor/action/object/condition links acrosssections BEFOREconsideringtheiruse. Ifitdoesnotestablishrelationship, doNOTinventedgeorautohumansourcehold. OnecallatH25/source-reading-cash/run-source-reading104.py; existingV11Esourceunchanged/notadmitted. Thisrestoresolderreadingasboundeddiagnostic, notanothercourse-reviewer orclaimoldV7workedhere. DeepSeekUSD1spent0/DEV103/prod90unchanged.


### CHG-L104J — proposed BEFORE metadata-only source-evidence recovery

2026-11-12T19:55:28.412921+00:00 Confirmed repair-layer error: three cash corrections were alreadypresent and modelclaimtarget/finalquote valid, but source_quote copied/stitchingformatinvalid. Re-runningWHOLEjoint tofixmetadata changedgoodbody/cardvalues andsubsequentreviewmissedpreviouslyfoundQ. DoNOT repeatthatrepairpath. 104I source-onlyreading actual28024IN6375OUT118.938s/57rules54literalcustodies: omittedonlinecashclassificationrelations andinventeduncertainty about explicitAND(manager,accounting); no graphclosureestablished, notintegrated or madehumanhold. 104F/G/H rejected; no moregenericreviewer/sourcegraphprompts.

NewV11-only boundedMETADATA repair afterV9joint/beforefinalcardreview: if a material disposition failsONLY literal-source-quote custody while actualtarget/finalquote/status/change/reason/ownedrefs otherwisevalid, askmodeltochoose ONE ofits alreadycited sourceBLOCK IDs (orUNRESOLVED) for eacheligiblefinding. OutputcontainsONLYsource/draft/current-result/inventoryfingerprints andfindingID->sourceRef selections. No lesson/card/title/text/claimstatus edits possible. Server expands model-selected ownedblock toits literaloriginalpassage, retainsoldinvalidmodelquote/rawdecision/selection/hash, recompilesexistingunchangedfindingproof; selectedpassageisMODEL-evidence, notsemanticapproval. Neverdeterministicallyinventacorrectingquote/waivevalidation. Allsourcequotes remainstrictforoldpolicies. Missing/duplicate/foreign/stale/unrelatedselections remainunresolved andcannotclosepeerfinding. RemoveONLYprecise correspondingunappliedfindingIDs ifexistingcompilerresolvesactualchangedtarget; keepallsourceholdsandunrelatedissues. Newtypedformat mustbe registered atproducer/prepare/managed+clouddecode/custody/ownership/normalizer/coldreplay beforemodel. V10after-body callback defaultNone preservesalloldrequests; V11removescontiguityjointrewrite, preservinggoodoriginal21knownstagebytes. Oneadditionalmetadata call onlywheneligible, normalcountunchanged. Finalreview/autoquestioncorrection unchanged. Materializer verifies selectionreceipt againstcurrentapprovedsource andsameoriginaldecision beforedisplayingresolvedmetadata; laterquestion/bodychanges stillrevalidateactualtargetquote.

Savedcash acceptancecontinuation must reuseoriginal21knownplan/author/review/jointresponses EXACTmessages/schema0POST, fixesmetadatawithoutchanging3839course, usesalreadymeasuredsame-requestoperationalbankC (actualmodeldetectedQwithoutroot hints), thenactualmodelscopedcorrection. No manualcoursepatch or inventedsourcewording. Cached/privatecontrols areLOCALreplayevidence, notnativejobcustody/freshcost. Allgoodrawresults/missescostspreserved. ThreecompleteLOCALlogicalcourseswithupdatedstageproof+fullmatrix ->nativeDEV3LunaHIGH ->authorizedfinalDeepSeekUSD1spent0 ->protectedprod/live. No104admission/push/prod yet.


2026-11-12T20:12:10.295937+00:00 CHG-L104J technicalgates COMPLETEbeforeexternalcall:16puretestsPASS, newactualmanaged/cloud/cold8cases REDmissingcallback->GREEN;179focusedPASS; full8691PASS1skip7warnings125.50s; quality1004/2174PASSafterexplicitI001-onlyscopedimportfixes. Independentreadonlyaudit no confirmedblocker, no hidden semanticapproval. Newformat fullyregisteredproducer/prepare/actualmanaged+clouddecode/custody/V11group/normalizer/materializer. Allolderdefaults/requestgrammarretained. Full0callactualcashcontrollerprefix21matchesoriginalmessages/schema EXACT; same-request successfulmachinebankC reused0call; tiny3-selectionnewformat andnewscopedquestioncorrector preparePASS. Initialdryknownoldcardproposal hadwrong oldreview-authorizednavigation andwasSAFELYunapplied; preservedpreflight3839. R2explicitlySYNTHETICnavigationrebindingonlyfor0callstructuralproof appliesknownmodelcardvalue31406981; neverclaimedexactrequestreplay orsemanticacceptance. ActualrunusesNEWmodelcorrectorwithgiveninheritednavigation, no proposalrebinding. H25/metadata-only-v11-cash-preflight-r2.json.

RUN-L104J-METADATA-cash INTENT: samefullLOCALcashlogicalrun, NO newauthor/source/humanhints. Reuse21knownoriginalplan/authors/unitreviews/global/jointresponses0POST (jointrequest restoredunchanged); ONEtiny metadata-only modelblockselection, same-source/course/actualsame-requestbankCresponse0repeat, thenONEnewscopedmodelquestioncorrection. OutputH25/metadata-only-v11-cash, helperrun-evidence-continuation104.py; selectedgpt6lunaHIGH/currentworker307f inferenceonly; newusage separately, unknownstop/no retry. Fullsource/matrix/allcards/10originalimages/unchangedbodyQA beforeacceptance. No actualnewnativejob/104admission/commit/push/deploy/prod. FinalDeepSeekUSD1spent0.


2026-11-12T20:18:37.336718+00:00 RUN-L104J-METADATA-cash ACTUAL completed2newLuna6HIGHcalls50149IN2112OUT49.172s, original21stage messages/schema exact0POST +same-requestbankCrawreplay0repeat. Modelmetadata3blockselections14234IN409OUT10.984s; no body/card edits atmetadata. Newscopedmodelcorrector35915IN1703OUT about32s, onlyq94prompt+explanation changed; all9bodies/9titles/35othercompletecards/10images11placements identical3839. Finalc3bedb6b, sourcequestions0/all5parentdispositionsvalid/no unresolvedpeers. Root+twoindependent fullsource/content practicalGO; actorrefundremunerationSRC23 andreturnedinterestpurchaseSRC71/91 coherentlylinked context, not source contradiction. CorrectedcardrefsomitSRC23: traceabilityADVISORY, no claimclassificationquotealoneprovesactor; modelsourceobservationretainedUNVERIFIED nothumanhold. Original3839/dccfailures/quotes/raw allpreserved; no manualtext/sourcepatch/semanticapproval. ThisisLOCALlogicalcontinuation, notnative/freshrestart.

RUN-L104J-FINAL-TRANSFER-pdf/standards INTENT: acceptedfreshLOCALlogicalcourses retainoriginalplan/authors/unitreviews/global/joint; afterbodyJcallback shouldbeINACTIVE(allparentliteralvalid). Exactlymeasurednewoperationalbankrequest+rawresponse reused0repeat (PDF0findings, standards2falsematerialclaims). Existingactualnewopcorrector forstandards1call mustadjudicate/preservecorrectnonexhaustivechoices; PDF0newcalls. HelpersH25/run-final-transfers104.py actualproducer/managed0callpreparebothPASS; source/identities unchanged, no knownrootanswer/findingadded. FreshnativeDEV3LunaHIGH/DeepSeekUSD1/prod stillOPEN; no104admission or push yet.


### CHG-L104K — proposed BEFORE strict owned-final-field citation typography compatibility

2026-11-12T20:26:35.794514+00:00 Standardsnewoperationalcorrector actual1LunaHIGHcall20393IN2390OUT47.656s completed7L26Q/final396a9dab. It unnecessarilyexpanded2correctchoices (previousfalsematerialclaims) but source-compatible; allbodies/titles/24othercards preserved. One disposition literal-source-valid remainsUNVERIFIED solelybecause final_quote hasterminalperiodwhile actualcompletechoicehasnone. Exacttargetkind/id/choiceindex correct, actualchoicechangedandwordsidentical. DoNOT rerunmodel/rewritecourseforpunctuation. Prior100Msource-quote typography handling reviewed; newchange is V11-operational FINAL evidence at a knownownedfield, notsourcefuzzymeaning ornewsemanticvalidator.

Optionalallow_final_field_typography=False preservesoldpolicies. Existing literal-substring path unchanged. Onlyiffailedliteralcheck may the COMPLETE normalized modelquote equalCOMPLETEactualownedfield after strippingoneoptionalterminalfullstop; preserveallwords/internalpunctuation/digits, no substringfuzzysearch. Bind evidence toactualfield, keeprawmodelquote andexplicitmatchmethod. CORRECTEDstillrequiresactualbefore!=after and matchedACTUAL evidence absentfrombefore; anoldproofcannotcloseanunrelatededit. ALREADYrequiresactualevidencealreadybefore. Source-quote strictness unchanged/Jmodelselectionstillrequired; no inferredsource ornewhumanhold. Testpositiveperiod/case/whitespace andnegativewrongactor/number/internalpunctuation/oldspan/unchangedfield BEFOREcode. RevalidateSAMEsavedstandardsresponse0newAPI withexactunchangedmessages/schema; oldfailure preserved. Practicalwholecoursecomparisonagainstsource/reference independently decidesquality, notmetadataflag. PDFtransfercomplete0newcalls51d9unchanged; cashc3bedroot+twoindependentpracticalGO. No104admission/push/prod yet.


### CHG-L104-RELEASE — proposed fresh admission/version104 after three LOCAL logical-course acceptances

2026-11-12T20:43:46.596795+00:00 K7RED->214focusedPASS+quality1004/2174; SAMEsavedstandardscorrectorrawresponse revalidated0newcalls, actualmetadata extra-pointmethodowned_field_typography, allwords/digits/internalpunctuation intact. FullCURRENTV11controller EXACTmessages/schema saved-outputtransfer proof: standards19stages/planned19/final396a9dab7L26Q; PDF41/planned41/final51d9ac3518L71Q; cash24/planned24/finalc3bed9L36Q/10images11placements. Allrawresponsesreal(notdrysynthetic),0newmodelcalls/NOTnativecustody/freshrestart. Freshauthororigins+newactualreview/correction/metadatausage remainseparateregistry; initialfailures preserved. Root+independentfullsource/matrix/referenceQA practicalGOall3, advisories(long2standardchoices,cashactorrelationreference completeness) retained. Currentsemanticclaims stillUNVERIFIED notautomaticapproval.

SelectV11 ONLYnew ordinary/managed-QA course admissions, retainallstoredV1–V10 jobs/requestidentities/explicitunknownrecoveryboundaries. Bump productVERSION/api/webmanifest0.11.104/releasenotes/changelog. Scopedold35-descriptorproof/admission+fullcritical/quality/releasecontract/currentgraphs beforecommit. No migration/providerplan/voice/rights/customerexistingcourse changes. DEV/source/CI/image/soleworkerexactreadback ->THREEfreshnativeLunaHIGHcourses (replaylocalnotthatevidence), finalauthorizedDeepSeekUSD1spent0, onlythenprotectedproduction/live. Allcleanupauthoritiesconsumed; old103current/102previousrollback andallproductionpreserved.


## CURRENT 2026-11-12T20:51:40.279912+00:00 — three complete LOCAL V11 controls GO; preparing exact DEV104

result: Complete LOCAL standards7L26Q/396a9dab, PDF18L71Q/51d9ac35, cash9L36Q/c3bedb6b practicalGO after root and independent full source/matrix/reference review; no material unresolved finding. All10originalcashimages byte-matched/pixel-reviewed,11placements retained. This is LOCAL logical continuation, not three fresh native DEV courses or production acceptance.
changed: J metadata-only recovery fully registered and orchestrated; K opt-in complete-owned-final-field typography implemented without semantic approval. Fresh admissions select V11; VERSION/API/web manifests104. Original21cash stages reused EXACT0POST; one metadata selection and one actual new model card repair fixed q94, all9bodies/titles/35peercards/images unchanged. Standards same saved correction revalidated without new call; false material completeness claims noted as model overreach. No client course edit, migration or new provider resource.
verified: Full current V11 exact-message/schema replay19/41/24stages, planned totals exact,0modelcalls; full legacy35actualV9/V10native descriptors and outputs unchanged0calls. Independent final K/admission static review no confirmed blocker. Quality1004/2174PASS. Current full suite41802 ACTIVE; initial failures in other fresh-admission test expectations under investigation locally, not DEV. H25/full-current-v11-*/proof.json and practical-verdict.json; legacy-final104-proof.json.
blockers: No104commit/push/CI/image/deploy/nativecourse yet. DEV103ef4/imagea6fe/soleworker307f/env46db remains current; native103contentNO_GO immutable. Production90/API16504/frontend86/schema0187 unchanged. Cleanup authority0; finalDeepSeekUSD1spent0. Latest graph must refresh after final source freeze.
next: Finish suite/fix concrete local failures, final graphs/release contracts/scoped commit+canonical project push and exact account/SHA receipt; CI/build-only/attestation, live VM space and cold source/env checks, sole DEV104worker/controller exact readback. Then THREE fresh native Luna6HIGH courses/all-content+media QA, authorized final DeepSeek, protected production and live full synthetic path. Do not stop at this local result or rerun failed historical hypotheses.



2026-11-12T20:52:02.310855+00:00 CHG-L104-RELEASE test contract follow-up BEFORE edit: broad local API run 9862PASS/547SKIP/9FAIL, all9 assert former V10 fresh admission after intentional V11 selection. Three test modules contain only fresh-selection references (managed route, editorial worker admission, practical QA destination matrix); update those explicit expectations to V11, preserve historical worker/recovery V10 tests and actual35descriptor replay. No runtime fix or weakened assertion. Re-run these modules then full unit suite; broader skipped integrations are not Supabase evidence.


## CURRENT 2026-11-12T20:55:37.379586+00:00 — LOCAL104 source freeze PASS; preparing commit and DEV delivery

result: Three complete LOCAL logical courses practicalGO: standards7L26Q/396a9dab, PDF18L71Q/51d9ac35, cash9L36Q/c3bedb6b with10originalimages/11placements; root+independent full content/source/matrix/reference QA. Full current V11 exact saved-message/schema replay19/41/24PASS0calls; legacy35actualV9/V10native descriptors/output unchanged0calls. Not fresh native DEV acceptance.
changed: J metadata-only recovery, K opt-in owned-final-field typography, V11 fresh admission/version104 complete locally. Historical defaults/policies remain unchanged. All9bodies/titles/35peerquestions and images retained around actual scoped cash model repair; no manual content changes. No migration/new provider resource/customer-course edit.
verified: Final full unit8698PASS1skip7warnings122.37s; preceding broadAPI9862PASS547SKIP9FAIL were exactly9staleV10 fresh-admission expectations, correctedonlyinthree explicit contract tests then63PASS and full8698PASS. Quality1004/2174PASS, release-contract185revisions/head0187/Celery/40deps/388journalPASS. CG1.6.2 2593files/GF0.9.105 35520nodes120384edges2631sources/exclusionPASS, read-onlyREADY source180c2acc7a424baff376880af9a3e5a90a93f90576deb585dda964c57360a3cc/2675files. Independent final code review no confirmed blocker. Live VM read-onlypreflightPASS103soleworkeridle/queues0/free7.62GiB/mem7.54GiB/productionprojectionunchanged.
blockers: No104commit/push/CI/image/deploy yet; exact source freeze/ops binding in progress. DEV103ef4/imagea6fe/worker307f/env46db remains current, oldnative103contentNO_GO immutable. Production90/API16504/frontend86/schema0187 unchanged; cleanupauthority0/finalDeepSeekUSD1spent0. All owned local tests/graph/helpers COMPLETE; no model calls active.
next: Scoped104commit/projectcredentialpush+independentremoteSHA/account receipts, CI/build-only/attestedimage, env/cold201files/soleworker/controller exactreadback; THREE freshnativeDEV Luna6HIGH fullcourses with independent all-content/media QA, authorized DeepSeek, protectedproduction/live fullsynthetic. Do not restart historical failed experiments, rerun authors for metadata or use LOCAL replay as native proof.


2026-11-12T21:15:07.696994+00:00 RUN-native104-standards INTENT: fresh full nativeDEV course, exactb7de6dee/version104/V11/managedLuna6HIGH, document=c2257a1d-b12b-42d7-bed5-7e8c0b9bb411, approvedworkingSHA=8febe470deb9633f85e0388862d39ddfd4e07aa09476666fc4e92c5251982f9a. One ordinary generate-course POST, no duplicate/unknown retry; actualmodel/usage/time/semanticverdict pending. H18/native-dev104-standards/submit-intent.json. SamefinalDeepSeekUSD1spent0; production unchanged.


2026-11-12T21:37:10.962079+00:00 RUN-native104-standards ACTUAL/NATIVE_CONTENT_GO: exactb7de6dee/V11/actualLuna6HIGH, jobb36514c6-0eee-4036-8666-417d03fb70cf/coursecfafbd34-dfaa-4bfd-a19e-c4c75dd2d03e,5L19Q/14successfuluniqueactualcalls268685IN29731OUT/moneyUNKNOWN/0explicitretry/0repeatedstageattempts. SAMEjobordinarycontinuation reused12exactplan-response-metadata-authorcustody records0oldHTTP, only2newstages56307IN5727OUT; allbody-card/source/matrix/reference reviewedroot+independentGO/0manualcontentedits. OneAlmatyIIcardcitationnull retainedADVISORY, factualkey1400100correct, automated_review_passed=false/sourcehold=falseunchanged. Notpublication/threecourse/prodapproval. H18/native-dev104-standards/{root-semantic-verdict,continuation-preservation-proof,model-usage-proof}.json. Initialdelivery784.016s, continuation=301.0s; originalpausedrecordpreserved.


2026-11-12T21:37:14.896734+00:00 RUN-native104-pdf INTENT: fresh full nativeDEV course, exactb7de6dee/version104/V11/managedLuna6HIGH, document=dfd0aa40-1eca-413d-b0bb-09508a558226, approvedworkingSHA=ea0b240872b6750fb655ea6f29968cec3c0c5ca8c41764efe05524e69ce4609f. One ordinary generate-course POST, no duplicate/unknown retry; actualmodel/usage/time/semanticverdict pending. H18/native-dev104-pdf/submit-intent.json. SamefinalDeepSeekUSD1spent0; production unchanged.


### CHG-L105A — proposed BEFORE restoring primary-dominates reference normalization

2026-11-12T21:46:44.465030+00:00 Native104standards accepted5L19Q/14actualLunaHIGHcalls; PDF23716495 firstONLYplan received completeHTTP200/7245bytes SHA5eddf884763759a1bb85d99d5cf79bd3d9cbba97f440afc0ec86cad6714581d7/64545IN2804OUT, retained structured_shape rejection. PureLOCAL actualresponse proof:17units/strictJSONschema/sourcefingerprint/catalogfingerprint/ownedrefs allvalid, no within-listduplicate/unitduplicate/nonteachingprimaryconflict;11same-unit primary/support overlaps in u4/u5/u12 cause rejection. APIretainedreplayavailabletrue, no authorcalls. No blindresume/replan/DBrewrite.

History search found EXACT successful behavior already recorded at lines732–740(R2PDF20units229assignments): primary dominates support, raw/hash preserved, no anothermodelcall. CHG-L97A explicitly retained overlap rejection when fixing supporting-only coverage; current simplified semantic-slice path lost earlier harmless-reference canonicalization. This is a deterministic contract regression, not model semantic error. Independent readonly actual17unit review confirms diagnosis andintegrationpitfall: canonicalize BEFORE formatting/compiler AND before missing-slice accounting fallback; preserve true originalrawplan receipt separately.

Implement minimalgeneralrestore: structural transport admits SAME ownedref inprimary+support only; individualarrayduplicates/foreignrefs/stalehash/unitduplicates/nonteaching-primaryconflicts stillreject. Strict canonical compiler remainsunchanged. V11-only deterministic copy removes primary refs from support; does notchangeunit/title/primary/nonteaching/sourcewords orchoosemissingroles. Rawstage/HTTPbody remainimmutable inexistingcustody, separate original-to-canonical receipt lists removed redundant refs andsemanticapprovalfalse. Existing V9/V10 strictconsumers/defaultoutputs remainunchanged; V11 no-overlap outputs/messages unchanged. Existing modelallocation onlyforactuallymissing source usingcanonicalbase; no new modelrole/critic/regeneration/size cap.

Files: simple_semantic_source_plan.py structuralmatcher, simple_plan_formatting.py rolecanonicalizer, simple_course_editor_v9.py V11opt-in seam usingalreadyrepair_plan_accounting flag; syntheticfixturetests plusactualsavedPDF0calls/realmanageddecoder+retainedcoldreplay beforeexternalactions. Test RED->GREEN, strict/foreign/stale/duplicates/conflict/mixedmissing negatives; full currentLOCAL3 andnative104standards14actual descriptors/output unchanged0calls, fullunit/quality/graphs/CI. Then newimmutabletechnicalrelease105; recover SAME capturedPDFplanthroughnormalretainedendpoint0oldproviderPOST, continue authors; preserveactualnative104standards as104evidence+exact105equivalence proof (doNOTclaimfresh105regeneration). Rootacceptance guard must explicitly validate transfer, not waiveSHA. Cash thenfresh105; finalDeepSeekexistingUSD1spent0; protectedprod/live onlyafterallfullcourseQA. Production90 unchanged; no additionalcleanupauthority.


## CURRENT 2026-11-12T21:59:54.083678+00:00 — LOCAL105 technical recovery PASS; PDF retained, no new model calls

result: Native104standards remainsCONTENT_GO5L19Q/coursecfafbd34/14LunaHIGHcalls268685IN29731OUT; all12oldstages preserved0repeatedHTTP. NativePDF23716495-11a2-40bf-900c-560ab6f86841 interrupted/reconciliation afterONEknowncompleteHTTP200 plan64545IN2804OUT/17units/0authors; original7245bytes SHA5eddf884 retained. No actual newmodelcalls since this knownplan. DoNOTrestart/replanPDF or regenerate acceptedstandards.
changed: LOCAL105 restores earlierprimary-dominates behavior recordedR2PDFhistory: ownedtransportstructure allows sameprimary/support membership, strictcanonicalcompiler unchanged; V11 copies/stripsONLY11redundantsupportrefs beforeformatting AND allocation, separatetrueoriginalraw/normalizedhashreceipt/semanticapprovalfalse. Three runtimefiles only; VERSION/API/web105/releasenotes. OneS76headingstillunassigned, existingmodelallocator handlesit; notdroppedbycode. OldV9/V10strictconsumers/defaults preserved. No newrole/critic/semanticregex/sizeguard/migration/providerresource.
verified:9newpure+mixedpipeline+actualmanaged/claim/finalize/coldretainedtests;145focused/17relevantPASS; full8709PASS1skip7warnings122.38s; quality1004/2174/version105/releasecontract185head0187/388journalPASS. Independentstaticreview no blocker. ExactnativePDF request/schema/wirehash+unchangedrawdecodePASS0calls ->existingallocationONLYS76; actualnative104standards14descriptors/finalcourse4a05a50c unchanged0calls (NOTfresh105). SavedLOCAL3currentcontroller19/41/24/allold35nativeV9/V10descriptors unchanged0calls. GraphREADY3645f90e3ef90fe7a2c77e0644d01dba2c490e2769a74bd46bda319e8f99083e/2676sources,CG2594/GF35529nodes120433edges2632sources/exclusionPASS. Allownedtest/graphhelpersclosed0.
blockers: No105commit/push/CI/image/runtime/recoveryyet. CurrentDEV104b7de/image351fa/soleworkerf943/envf96f/Renderdep-dbr2n5g/VercelD1nw stillcurrent. Production90/API16504/frontend86/schema0187 unchanged; samefinalDeepSeekUSD1spent0/cleanupauthority0. STDcitation771784a3NULLretainedadvisory/factualkeycorrect, automatereviewfalse/sourceholdfalse unchanged. Cashnotstarted. Source/error/testjournalsupdatedENG070, agentQA001; no source/customer edits.
next: Scoped105commit+canonicalprojectpush/remoteaccountSHAreceipts; bind105ops fromSUCCESSFULcorrected104helpers/201paths(no newruntimefiles, doNOTappend4again), env104f96f guard, rollbackb7de/351fa/f943. CI/build-only/attestedimage/cold201/free>=6/soleworker/controller exact105. Recover SAMEPDFcapturedplan viaordinaryresume{} ONLYifretained_response_replay_available=true, no explicitunknownretry ornewplanPOST; outputuniquerecovery105folder undernative-dev104-pdf, preserveoldraw. S76oneallocationthenauthors. Native104stdtransfermustexplicitlybindnewcommithashes/14exactrequests/finalsamecourse; notclaimfresh105. FullPDF+cashnativeQA ->finalDeepSeek existingUSD1 ->protectedprod/fullsyntheticlive. Do notstopatthishandoff.


2026-11-12T22:18:24.830067+00:00 RUN-native105-recover-PDF INTENT: SAMEjob23716495-11a2-40bf-900c-560ab6f86841, existing captured HTTP200/body5eddf884/stageea40a1aa; exact66107151bfccbbb4981ffc92407c5bd968f98dca/V11/Luna6HIGH, normal resume emptybody, no explicit unknown retry/no newplanPOST. All17goodunits retained; only S76heading allocation then authors. Actual usage/content pending, old64545IN2804OUT preserved once. H18/native-dev104-pdf/recovery105-001. Production unchanged.

- RUN native104-pdf / DEV105 continuation2 at 2026-11-12T22:51:39.313047+00:00: SAME document approvedea0b2408/packet1db4da1f, engine66107151/V11/Luna6HIGH. 26unique completedstages cumulative535429IN41315OUT monetaryUNKNOWN; no repeated currentworkerstage attempt(25fresh+original104plan retainedonce). Ordinary safe-yield continuation17465 active; notnewcourse orsemanticPASS. H18/native-dev104-pdf/before-continuation-002-paged andcontinuation-002. Diagnosticpagingfix only/0modelcalls; originalfailedexport retained.

- 2026-11-12T23:05:06.644009+00:00 RUN native104-pdf / DEV105 continuation3: same approvedsourceea0b2408/packet1db4da1f/engine6610/V11/Luna6HIGH;36unique successful checkpoints739952IN57629OUT monetaryUNKNOWN. Currentworker35newattempts0repeats plusretained104planonce. SnapshotH18/native-dev104-pdf/before-continuation-003-paged; continuation3samejob39360active. Fullcourse/matrixGO pending; noenginecodechange/manualcontentedit.


### CHG-L106A — 2026-11-12T23:24:12.120071+00:00 PROPOSED: preserve structured custody across real JSONB ordering

Previous: ENG026/CHG-b426dfde8144 canonical prompt object serialization; ENG056/CHG-H09 JSON tuple/list custody fix. Those preserve response bytes and receipt arrays, but dynamic evidence-format recognizer rebuilds required arrays from JSONB-reordered object keys. Native105PDF SAMEjob23716495 finalmetadata stage81ce returnedHTTP200/validated13537IN713OUT thenrolledback atfinalize persistence_or_commit. Exact38priornative request descriptors reconstructed0calls; original evidenceformat valid, JSONB-reordered invalid with2reverse-order bindings; requestd9e11062 exact. Notmodelsemantic failure.

Proposed minimalruntimefix simple_finding_evidence.is_evidence_format reconstructs binding order from persisted required array, validates exactunique keyset, leaves builder/prompts/schemas/requests/custody/source guards unchanged. General regression fixture must simulateJSONB objectordering+JSON array conversion through actualmanaged/cloud pending finalizer/cold replay, notonlydictcopy. Audit comparable dynamic recognizers (accountingpasses, evidenceonlyiteration-derivedrequired). Relevant tests/actual SELECT-only codec proof beforeDEV.

Secondary CHG-L106B PROPOSED: old successfullyreplayed plan quarantine singleton prevents retaining a later valid response; currentreceivedmetadata output was lost despiteknownusage. Preserve historicalreceipt, supportexactactivependingreference withoutacceptingoldorforeignreceipt; retained-replay eligibility andaudit mayneedboundedmulti-history handling. No manualcourseprose, no newcritic/semanticrule/providerplan/migration. Currentunknownoutput NOT re-requested; all38goodstages remainstored. Recovery strategy must preserve oldclaim/usage and never regenerate completed lessons. H27=.release-evidence/jsonb-custody106-20261113; H18/native-dev104-pdf/unknown-final105-read-r2.


### CHG-L106C — 2026-11-12T23:48:47.552930+00:00 PROPOSED: restore captured normalized object order on checkpoint replay

General JSONB journal fixture exposed8oldV3–V6 cold-replay tests performing extraeditorcalls; currentV11focused179+2+50passed. RelatedENG026 alreadyproved objectkeyorderinsidepromptstringschangesrequesthash; ENG056/CHG-H09 preservesraw-normalizedcustody. Existing savedauthor_custody.normalized_text carries exactoriginalnormalizedorder, but stage_checkpoint validatesit thenreturnsJSONB-reordered responseobject. Proposed restoreparsed normalized_text ONLYAFTERfull existingcustodyvalidation anddigest checks inbothownedread paths; no prompt/schema/array/contentchange ornormalizationloosening. Preservelegacywirebytes ratherthanchangeoldpolicyinstructions/canonicalizeoldprompts ordisableJSONBtests. Reproduce8reds andbroadallactual38native/legacydescriptors0calls. Firstfullunit8FAIL8737PASS/quality3newviolations fixedlocally; graphprepareNOT_READY correctlyrefusedchangedsource. Retainoriginallogs; no newmodel/DEVactions.


### CHG-L106B/C — 2026-11-13T00:03:40.547109+00:00 LOCAL implementation and final transport audit

106A required-order recognizer, 106B validated multi-digest quarantine/history and narrow DEV one-nonce metadata retry,106C captured original response object order implemented. Existing author normalized custody restored after full validation; NEW non-author compact response_ordered_json/SHA captures preserve first-read/cold prompt bytes without duplicating author content. Historical absent captures remain compatible; lost historical order is never guessed. Fake journals now model real JSONB ordering and JSON arrays. Firstfull8FAIL8737PASS retained; fixed actual managed/cloud cold-path76PASS, full8755PASS1SKIP7warnings132.62s, quality1004/2174, releasecontract/versionPASS. Exact38native descriptors+35legacy+14standards descriptors remain unchanged0calls. GraphREADY70bd460e/2678sources. H27 source106-check-results-r2.json binds tested files.

Independent final review found transport integration omission: owned_candidate accepts retained V11 repair-evidence HTTP200 body, but ManagedLunaClient.replay_completed rejects its exact metadata contract before decoding. No POST occurs, but recovery would remain held. Proposed same106B completion: exact registered evidence format/plan, phase stage_finalize only, source/group/stage/request/wire/body/tenant/route guards plus real captured-body stage_once/owned-candidate replay regression and negatives. Existing complete-body replay is distinct from explicit missing-output retry; only latter stays DEV-QA one nonce. No model/prompt/schema/content/customer edits. Root runtime frozen pending action_navigation single-file transport fix; final checks must be rerun/rebound afterward.


2026-11-13T00:15:24.392661+00:00 LOCAL106 final transport integrated and independently reviewed. Real stage_once->owned_candidate->managed retained2binding body -> savedresult/audit PASS,0POST. Distinct packet fingerprint and working-source SHA retained; coherent wrong packet/stage negatives reject. Full8760PASS1skip7warnings133.85s;73transport tests PASS after test-only duplicate-helper removal; finalquality1004/2174PASS. Original broad8755PASS/first8FAIL and qualityF811 attempts retained. Exact38PDF/35legacy/14nativeSTD request proofs re-run0calls under finalruntime. No prompt/schema/course/source edits. Graphfinalr4 pending only test duplicate-helper index refresh; source unchanged. Final106commit/DEV/native recovery stillpending, sameDSUSD1spent0/cleanupauthority0. H27/unit-final106-r3.log,transport-final106.log,quality-final106-r5.log,actual*-r3proofs.


2026-11-13T00:23:52.862185+00:00106 SOURCE/PUSH: c848cdf6276453a4863cd54dcb25ee475ac325d1,30files/9runtime; full8760unit+73followup/quality1004-2174/contracts/graphREADY5c628PASS. Current106actualread_verified_stage_result reproduces38PDF+14STD savedrequests0calls, exactSTDcourse4a05a50c; legacy35proofPASS. Independentretainedtransportreview+realstage_once2bindingreplayPASS0POST. Canonicalfeature/devremoteSHA/accountreceipts saved; CI43335783211/session8412 active, no image/DEV106yet. FreshREADONLYVMpreflight6.56GiB/7.53GiB/sole105idle/queues0/produnchanged. H27/actual-cold106-transfer-binding.json,source106-commit.json. Allnativefullcourse/DS/prod gates remainOPEN, no newmodelcall.


2026-11-13T00:37:14.803481+00:00 RUN-native106-PDF-metadata-recovery INTENT: SAMEjob23716495-11a2-40bf-900c-560ab6f86841, exactc848cdf6276453a4863cd54dcb25ee475ac325d1/V11/Luna6HIGH; one nonce output recovery81ce,38completed unchanged, original known13537IN713OUT retained separately;0author repeats. H18/native-dev104-pdf/recovery106-001/intent.json. Production unchanged.


2026-11-13T00:37:59.002885+00:00 DEV106 RELEASE_OK exactc848/imagef4ce/soleworkerffb/env710c; CI43335783211/build43336890054success,201coldpaths/free6.03GiB/rollback105747 retained, production90 unchanged. SAMEPDF23716495 recovery106-001 ONE202/session9391active,81ce one acknowledged metadata output nonce;38completed protected, no author/plan/newcourse repeat. No fullnativecontentGOyet. Failedfirstpreflight retained; sameguardsr2PASS, failurecauseunknown notmodel. H18/dev106-execute-result.json; finalDSsameUSD1spent0/cleanup0.


2026-11-13T00:52:26.098688+00:00 RUN-native106-cash INTENT: fresh full nativeDEV course, exactc848cdf6/version106/V11/managedLuna6HIGH, document=306e08bd-615f-455d-962c-ded49415c5f8, approvedworkingSHA=3c73b32ead06cbfe5c89eb70baf207e16511f267f84efeb2a2444f1c36cb1249. One ordinary generate-course POST, no duplicate/unknown retry; actualmodel/usage/time/semanticverdict pending. H18/native-dev106-cash/submit-intent.json. SamefinalDeepSeekUSD1spent0; production unchanged.


2026-11-13T00:56:52.858982+00:00 RUN-native104-PDF recovered106 FINAL CONTENT_GO17L68Q root+independent allsource/body/cards/keys/explanations; exactprefinaleducation0changes/0manualedits. Same38completed/79rows preserved, noauthor/planHTTP repeats. TWO new106calls: acknowledgedmetadata13528/678 plusrequiredpreviouslyunrunbankreview86074/4863; unique40checkpointusage1028347/73549, plusoriginallost13537/713 =>1041884IN74262OUT/allknown41invocations/moneyUNKNOWN. Recovery602.812s.23quotelessadvisories/automatedfalse retained; no material defects. H18/native-dev104-pdf/root-semantic-verdict.json,retained-recovery106-final-proof.json. NEXTfreshcash54f4fc7e ONE202/session20238 ACTIVE10images, no duplicate/QAlogin whilepolling; finalDSsameUSD1spent0/production90 unchanged.


2026-11-13T01:16:53.887082+00:00 RUN-native106-cash delivery1 safeinterrupted55/862.234s;12successfulLuna6HIGH stages298613IN22153OUT/12uniqueattempts0rejections/pendingNone. SnapshotH18/native-dev106-cash/before-continuation-001-native106. SAMEjob54f4fc7e ordinaryresume{}ONE202/session93818active, no newlogicalcourse/unknownnonce/QAlogin. Actual10semanticunits. Rootall31048sourcechars+10originalimages inspected/sourceassetrawSHAexact; independentexpectationsnotfedtomodel, no image edits. FullcourseQA stillpending. PDF17/68andSTD5/19 GOs remain; sameDSUSD1spent0/production90 unchanged.


2026-11-13T01:30:39.379217+00:00 RUN-native106-cash CONTINUATION2: initial862.234s safeinterrupted55 then continuation1 728.375s safeinterrupted84, SAMEjob54f4fc7e; readonlyprefix22successfulstages510406IN41466OUT,22attempts22unique0rejections, all10authors+10unitreviews+1globalreview+1plan. Ordinarycontinuation2 ONE202, session25061 active; no newlogicalcourse, no unknownretry, no oldHTTP repeats observed. Root read all10 saved author bodies and40cards/choices/keys/explanations as PRELIMINARY ONLY; finalmodel edits and savedbank notyetaccepted. Independent source10image checklist complete; finalQA pending. H18/native-dev106-cash/before-continuation-002-native106.


2026-11-13T01:37:12.220739+00:00 RUN-native106-deepseek-standards INTENT: fresh full native DEV DeepSeek with reasoning, exactc848cdf6276453a4863cd54dcb25ee475ac325d1/V11; same previously authorized final USD1, zero prior spend, bounded synthetic production cycle reserved. Three actual104LunaHIGH source/content GOs required; source workingSHA=8febe470deb9633f85e0388862d39ddfd4e07aa09476666fc4e92c5251982f9a; actual provider/model/usage/cost/quality pending. H18/deepseek106/native; no provider-plan change.


2026-11-13T01:40:57.203554+00:00 RUN-native106-cash COMPLETE_CONTENT_GO:10L40Q/10originalassets/all40keys root+independent no materialwrongaction/key;0manualedits. 25uniqueLuna6HIGHstages663213IN49023OUT,0repeatHTTP,original12/22checkpoints and24/44privaterows unchanged. Deliveryseconds=[862.234, 728.375, 445.015] sum=2035.624; source-extraction excluded, not promised<15min. Existing5missingquotes/precision/scope advisories retained, automated_review_passedfalse/sourceholdfalse. Fresh finalDeepSeekdf0afbab running session20520 separate actor; providerDeepSeek confirmed, servedaliasUNKNOWN, conservative highestPropricing meter3upper0.05516676/2calls; noFlash discount presumed. Production90read01:40Z unchangedprojection444/all4flags true. No master/tag/prodchange.


2026-11-13T01:56:46.587558+00:00 RUN-native106-deepseek safecontinuation1: originaldf0afbab interrupted77/generation_interrupted/retainedfalse after18completedpaidcalls90922IN96951OUT; conservativehighestPropeakupperUSD0.503943. READONLYcheckpoint-snapshot002 confirms actualV11,36completedprivaterows/18results,full_result onlyv3_native_profile_binding/no pendingclaim or rejection. SAMEjob continuation68136 ONE202, no explicitretry/newcourse; exact18plan/responsehash and budgetreserve0.25 guards beforePOST. Reader snapshot001 failedlocalpaged_source formatting assertion BEFORE remotequery,SSHonly; fixedtoexactexistingpaged_source signature, new002PASS/no capchange. Paidresults neednotdirect_metadata; compareallresponse checkpoints/groupdigests+providerusage separately. Ordinaryroute currentREADONLY confirmsmanagedDeepSeekFlash/thinkingON/existingLOW/max65536/retries0, fallbackLuna5.6, noGLM. ServedaliasstillUNKNOWN. Source/runtimeunchangedc848.


2026-11-13T02:11:41.361863+00:00 RUN-addressed-boundary106 INTENT: finalnativeDeepSeek9L35Q independentNO_GO one generated interval endpoint inclusion (ENGsource-scope class); all35quotes literal and keys assessed. Preserve originalNO_GO/course/checkpoints. Reuse existing run_source_editor on exactsavedapprovedpacket7dfc/practicalcourse inmodel-boundary106.py with one retained explicit finding. ManagedDEV Luna6HIGH existingconnector, NOT anotherpaidDeepSeekcall, NOT blind discovery/NOT native-worker generation; no manualprose or newvalidator/codepromptchange. Offlinefixture9L35Q packetexactPASS0calls. Modelresult must be independentlyreviewed/replayed before normalownedDEV APIapplication, peerpreservation/approvalinvalidationsverified. Existing$1 DeepSeekbudget conservativeupper0.74319168,remaining0.25680832 reservedprod; Lunaadditionalusage trackedseparately, moneyUNKNOWN.


2026-11-13T02:14:48.755052+00:00 RUN-addressed-boundary106 FOLLOWUP_INTENT: Luna6HIGH existingrun_source_editor correctednumericendpoints in2calls48921IN3540OUT, then independently discovered a DIFFERENT original liability wording issue (collective evaluation vs collective liability) withoutroot hint. Pending1 preserved. Followup feeds exactmodel final_review tosameeditor oncorrectedcourse, no newhumanfinding/manualprose/newfullgeneration. Current paidDeepSeeknative22calls164702IN132774OUT conservativehighestProupper$0.74319168 unchanged; bothaddressedruns managedLuna noadditionalpaidDeepseek. Need finalsemanticandpeerpreservation beforeAPIapply.


## CHG-L107A — release-package correction, 2026-11-13T02:36:33.337060+00:00

Status: PROPOSED before edit. RELEASE-002 recurrence: protected106 run43352472898 rejected missing dated changelog and wrong release-note heading before image/prod mutation. Earlier87/99 packaging prevention applies; it was omitted by root. Preserve immutable106 tag/release and all failed evidence. Replacement107 changes only VERSION, API/web product-version manifests, changelog/release notes and owned journals. Engine/modules/prompts/providers/source requests and saved course contents remain byte-identical to c848cdf6276453a4863cd54dcb25ee475ac325d1. Required local release-mode validator and version/workflow tests BEFORE any push; exact source-hash transfer and new CI/runtime readback, no repeat generation for metadata. Model calls:0. Production90 unchanged.

CHG-L107A local validation 2026-11-13T02:37:34.786772+00:00: release-mode107 PASS;20canonical version/workflow tests PASS0.35s; diff LF normalization corrected before commit (no broad semantic edits). New generation/model calls0. Exact runtime transfer proof and remote/runtime gates pending.

CHG-L107A 2026-11-13T02:56:24.362883+00:00: CI43353551857SUCCESS/build43354289599ATTESTED9b1a4051; exact201appsourcehashes in actualisolatedimagePASS/0modelcalls. DEV107handoffblockedonlycapacity5.50<6GiB; old106ffb andproduction90 unchanged. Source content acceptance transfers byfullruntimeequivalence, notnewgeneration; paidbudget unchanged. Exact3-oldDEVcleanup packet/independentreview/freshregistryproof ready, freshownerapproval pending. No deployment/prodGOclaimed.

## RUN-PROD107-33F196 — 2026-11-13T04:26:37.934967+00:00

Type:freshfullnativecourse onexistingapprovedsynthetic source758dad4c/rev18/doc01525d29, job33f196d2, target652/v107/image08fd; exactbefore-callintent H18/production107-run-intent.json. SourceV11actualconfirmed, DeepSeekconfiguredFlash/thinkingON/LOWexisting; actualservedaliasUNKNOWN. Partial4freshcalls9704IN12335OUT/highestProupper0.06165588; priorfinalDEV0.74319168 sameUSD1, notfinalusage. No replay/newgenerationroot/editcalls. Output/allcontentQA/time/finalusagePENDING. Comparedold90source case onlyafterindependentQA; do notseedgeneratororjudgewithknownerrors. Rootsourceindependentreview readsall1547chars/checklist. Productiondeployment+rollback/settingsverified; livingfullcyclepending. H18/production107-smoke privateartifact and usage001; actualmodelclassification/custody incheckpoint001.

2026-11-13T04:45:18.220882+00:00 RUN-PROD107-33F196 closeout update: native COMPLETED 5L/18Q; full root+independent semantic GO,0manual edits. Usage14calls58360IN60409OUT; exactrequestFlash price-contract bound0.08999880, withpriorDEV0.83319048/approvedUSD1, actualinvoiceUNKNOWN. OldPro sensitivity retained. Ordinarysyntheticmethodologist Chrome loginPASS; ComputerUse policy stopped exactcourse navigation, outcomeUNKNOWN; publication/enrollment/learner/certificate/finalgate NOT VERIFIED. Evidence H18/production107-smoke/root-semantic-verdict.json, budget-final-production.json, live-flow-interrupted.json; zero additional generation.

## CHG-L108A — 2026-11-13T05:14:31.405770+00:00 — PROPOSED: retained model observations break publication manifest

Prior search: CHG-L104B/ENG066 multi-finding custody and p30-editorial-draft-v1 contract; existing successful content/source receipts remain, but simple_course_service appends model_resolved blocking:false records to issues. Strict read_draft_review correctly requires issues true/observations false; native production107 GET source-uncertainty409 and actual restricted READONLY stack prove this serializer mismatch. No model/content failure and no new inference is required.
Fix future producer placement and read-only exact-receipt compatibility for already persisted producer rows. Preserve raw storage/content hashes, IDs/messages/evidence, actual source holds and real unresolved issues; reject arbitrary false rows, conflict/duplicates/foreign/stale receipts. Tests must exercise producer -> strict read -> snapshot -> source inspection/resolution with saved shape and negative controls before DEV. No semantic regex, prompt/reasoning/provider change, generation restart or direct customer data patch. Root owns API and catalog metadata; authorized existing action_navigation owns assignment frontend. CodeGraph READY5da978/search read_draft_review identifies shared automated-acceptance consumers; decisive path checked in source and runtime.

Owner UX13Nov: course catalog should show saved author + creation/last-edit dates; course-context assignment should retain exact course and show recipients first, separate existing records and collapse advanced access details. Use genuine API provenance, no generated description or guessed author; missing legacy identity explicit UNKNOWN. Metadata name exposure remains tenant-filtered/RLS, bulk projection no per-card request. Frontend changes separately tested, no billing or existing enrollment changes.

2026-11-13T05:32:04.915535+00:00 CHG-L108A LOCAL: producer model dispositions and postedit findings now route blocking:false to observations; actual strict read_draft_review consumer runs before returning persisted artifacts. Exactreceipt-only legacy adapter recovers same metadata defect across saved standards/PDF/cash/production4courses, raw analysis unchanged, source holds/human approval retained,0modelcalls. New synthetic fixture/predictable malformedJSON and actual HTTP inspect->snapshot->resolve->audit regressions pass; broad217transportPASS, first fullsuite9stalebucket assertions identified and corrected to retain all IDs/evidence in proper buckets. Known sibling V10 failure included rather than sample-only fix. Shared CGcaller17edges narrowed snapshot/inspection/approval/update/autoacceptance. Assignment task delegated to existing authorized auditor, newmode/direct-course and metadata41frontendPASS. Final fulltests/graphs/build ongoing; NOT DEV/production108.

## CHG-L108A PRODUCTION ACCEPTED — 2026-11-13T08:08:01.270971+00:00

Exactdc23/v108/imagead450 shipped; no prompt/model/reasoning/retry change.8799API/1766web/version20/build67/qualityPASS;201actualprotectedimage source +97dependencies equal acceptedDEV. Readonly compatibility projection fixes actual publication contract across retained STD5L19Q/PDF17L68Q/cash10L40Q/DS9L35Q without editing source/body/question/raw manifests. These are retained logical full courses, not fresh108 generation. Source inspections200 preserve actual required human decisions. Production course7cdc46f9 generated107 on approvedsyntheticrev18 was reviewed/published/assigned/completed on108:5lessons18cards unchanged,5real100%quizattempts,certificate/publicverification/PDF/journalCSV30cols PASS, independentread-onlyPASS.0manualteaching edits; no extra provider calls or budget. Six Lombard cohort hashes unchanged. Prior restore helperBLOCKED/UNKNOWNfinally retained; separate signeddrill/currentrollback-reader/ownedcleanup reconciliation is bounded readiness, not executedapplicationrollback.

## RUN-PROD108-RETAINED-7CDC46 — 2026-11-13T08:08:01.270971+00:00

Document01525d29/source working758dad4c9bd8aa6a7432d55bc05499c84abea506d44b53fc791d34145e142def/rev18; originaljob33f196d2-47cb-4c96-8b76-1ca196fd89e7/course7cdc46f9-3fd9-46fb-bb00-747fbc1e5639. Type: delivery/publication+real learner closeout of accepted107 DeepSeek run, NOT new generation or replay. Added requests/tokens/cost=0; source/body/allfullquestionfields unchanged, humanreview audit legitimately added. Original107model14calls58360IN60409OUT conservativeupper0.08999880; cumulative finalUSD1upper0.83319048/invoiceactualUNKNOWN, actualreturnedmodelaliasUNKNOWN. Review5L18Q/contentGO; actual18GUIanswers/five100%/complete100%; activeKML-2026-1A3838A5D2D2, sourcePDF1pagevisual/publicanonymous200/journal30cols. H18/production108-closeout/final-course-proof.json and independent-closeout.json and production107-smoke originalusage/content. No accepted lesson/question regenerated or manually rewritten.


### CHG-ASSISTANT111 — proposed 2026-11-14: complete editor assistant context

Owner asks complete lessons + actual source + quizzes for review/revision; prior AI-CHAT001–004 and 14Nov live4call evidence reviewed. Current router clips course bodies2000/focus4000 and omits sources/quizzes, unlike sourcechecked correction owner. Keep same chat route, RBAC/RLS, durable actor-owned history, secret guards, selectedlesson-only proposals and explicit sourcecheckedapply. No new critic/enginepath/provider/DBschema. Proposed: batch-owned full course/module/lesson and quiz/choice/key/explanation context; immutable course SOURCE_PINS approved workingtext, otherwise explicit unverified legacy source, never replace bad pins with today source. Missing sources explicitly limit completeness. Prompt distinguishes source authority from draft/keys/history and exact lesson/card location. Runtime catalog owns output/context budgets, oversize rejects clearly without silent clipping; no source model/index call. Local tests fulltail/key/tenant/approval failures and saved shortcourse baseline, then bounded real DEV/source/tests and production after acceptance. Budget separately approvedUSD0.50 for atmost6requests;0spent atintent. LOCAL only, no runtime deployment.

2026-11-14 CHG-ASSISTANT111 revision before DEV: fullLOCAL8809PASS/2FAIL captured frozenSQLcatalog mismatch for two proposed new settings; no DB/provider mutation. Rejected duplicate assistant settings and hypothetical migration: reuse existing audited generation.editorial_luna_max_tokens (32768) as common compatible editorial response budget. No input truncation/cap added: complete context reaches provider, whose native context limit remains authoritative; failed/incomplete responses cannot apply. Remove proposed arbitrary input cap and associated UI/test; retain existing40-key closed catalog/schema0187 unchanged. Full-web1770PASS. Original proposed design/failures retained, not relabelled as product failures. New focused full100k-sentinel test and same no-migration DEV/release required.

RUN-DEV111-BLIND-REVIEW INTENT: fresh real DEV assistant, exacta9b16911/0.11.111, source pins and hashes at A/dev111-blind-review.json; original standards working8642chars, separate QA5818char lesson/3cards, source-first full context19791chars. No knownfinding/expectedanswer hints sent. ConfiguredDeepSeekFlash/currentreasoning unchanged/Luna fallback; USD0.50 separate budget, reservation 0.16918110. No customer or acceptedcourse writes. Outcome PENDING.

RUN-DEV111-SOURCE-CORRECTION INTENT: exacta9/111, same owned fixture/source revision18, actual assistant reply replayed through DEV UI without fresh chat/provider POST, sourcechecked preview is one fresh existing-owner model request; no expectedanswer hints/manual lesson edits; max4500/primaryretry0/reserveUSD0.045 within approved0.50. Evidence A/dev111-correction-preview.json.

RUN-DEV111-BLIND-REVIEW RESULT: HTTP200/9.292s, actualreturnedmodel/tokens/invoice NOT_EXPOSED, configuredDeepSeekFlash/currentroute8 primary withLuna reserve andno tenantoverride. RootsourceQA: both seeded materialerrors caught without hints, correct lesson proposed; extra incorrect/redundant claim about alreadyconjunctivequestion2 andstyleundererrors are ADVISORY, not an automaticgate. No automaticquizapplication. USD0.1691811 reserved, fresh1/cache0.
RUN-DEV111-SOURCE-CORRECTION RESULT: existingowner HTTP200/2.576s, appprovenanceDeepSeek/deepseek-v4-flash (returnedprovideralias notindependentlyexposed),4500cap/retry0/USD0.045reserve. Bothcitations matchapprovedliteral spans. ExplicitordinaryUI consent/apply returnsreceiptb18c7028; freshGET382modelchars exact,2goodcards unchanged, originalcfafbd34body/source18 unchanged. Savedassistantresponsehandoff UIreplay0freshmodelcalls distinguished. CapabilityDEVGOwithadvisory; fixture retainswrongkey deliberately/unpublished. Productionnotreleased yet.

RUN-PROD111-EDITORIAL-ACCEPTANCE INTENT: deployed966/0.11.111, real production ordinarymethodologist in retainedQA83552ce6/course7cdc46f9. Actual immutable source1547chars/5lessons/18questions/fullcontext39781chars64331bytes; exactsource/context hashes in private A/prod111-context-read-r3.executed.json. No error hints, no edits/publish/assign. CurrentDeepSeekFlash/Luna/routing5/reasoning unchanged. Inputupper 87543, output32768, peak3attempt reservationUSD0.19675350 under approvedUSD0.50. Metadata tokens/actualcost UNKNOWN; outcomePENDING.

RUN-PROD111-EDITORIAL-ACCEPTANCE RESULT 2026-11-14T19:54:05.773902+00:00: HTTP200/3.430s, actual deployed966/source758dad4c9bd8, configuredDeepSeekFlash/routing5/Luna reserve unchanged. Root literal source/four exact question keys and neighboring lesson comparison PASS. No false materialerror in this positivecontrol; no automatic proposal/application/source/quiz/course change. History restored and1440/390 screenshots accepted. USD0.1967535 reserved for this freshcall; cumulative3fresh/USD0.4109346 <= approved0.50; actualtokens/invoice/returnedalias UNKNOWN. No duplicate or unknown modelcalls.
CHG-L111 completion 2026-11-14T19:54:05.773902+00:00: exact966 released via protected43632490804/native43631701283; allapps/scripts/workflows identical to actual DEVaccepted a9, source-equivalence proof retained. Final fullcontext assistant acceptance GO, immutable source first/testclaims untrusted/explicitcorrectionconfirmation retained. Sourceandcourse snapshots unchanged in productionQA; original standards fixture untouched in DEV. No fullfreshenginegeneration/autonomousquizrepair/perfectreview claim. Known bounded output12k/handoff4k/native context limits remain. See root111-live-acceptance and canonicalhandoff top.

RUN-20261115-LUNA-CASH-ASSISTANT-FULL-REVIEW INTENT: explicitownerLuna choice, existing productionreserve5.6/defaultlow unchanged; currentLombard publishedb05421bb8L31Q/pinnedrevision113 source36fa2898. Exactnativeassistantprompt/DTOfullsource/keys/explanations and LLMClient, isolated SSH TCP adapter, no productionroute/config/coursewrites, no priorfindinghints. One freshcall/output32768/retries0/noDeepSeek; full hashes/request metadata in private .release-evidence/assistant-cash-luna-20261115/request-intent.json. Actualtokens/time/cost/model pending. Not an ordinary productionHTTPchat/history acceptance.

RUN-20261115-LUNA-CASH-ASSISTANT-SELFCHECK INTENT: explicitownerLuna choice, existing productionreserve5.6/defaultlow unchanged; currentLombard publishedb05421bb8L31Q/pinnedrevision113 source36fa2898. Exactnativeassistantprompt/DTOfullsource/keys/explanations and LLMClient, isolated SSH TCP adapter, no productionroute/config/coursewrites, Own previousmodelanswer in untrustedhistory; genericselfcheck only, no root errorlocations/countcorrections/expectedanswers supplied. One freshcall/output32768/retries0/noDeepSeek; full hashes/request metadata in private .release-evidence/assistant-cash-luna-20261115/request-intent.json. Actualtokens/time/cost/model pending. Not an ordinary productionHTTPchat/history acceptance.

RUN-20261115-LUNA-CASH-ASSISTANT-FULL-REVIEW RESULT 2026-11-15T08:56:19.540658+00:00: returnedgpt-5.6-luna/defaultlow,28.219s/100606IN1237OUT/fresh1/cacheUNKNOWN/exactcostUNKNOWN. Blind fullsource31516chars/current113/8L31Q; one source-confirmed typography proposal, but firstwrong35count/falsecitationabsence/malformedID. Root semantic verdict NO_GO forunattendedreview; rawresponse preservedf23f04f6. No course/source/quiz/providerwrites.
RUN-20261115-LUNA-CASH-ASSISTANT-SELFCHECK RESULT 2026-11-15T08:56:19.540658+00:00: sameLuna/nativeprompt/defaultlow/genericselfcheck only ownhistory,33.250s/101504IN1620OUT/fresh1/cacheUNKNOWN/exactcostUNKNOWN. Partialretraction butwrong34count persists; existing wholequotes contain relevantsource, specificIDs corrected; counts still wrong. Root semantic NO_GO; one confirmedwordingproposal retained unapplied, no forcedmodelrepetition. Bothruns cumulative202110IN2857OUT61.469s,0DeepSeek/0coursewrites/0routechanges; afterboth exact8quiz31card/API/sourcepins unchanged. PrivateA=.release-evidence/assistant-cash-luna-20261115, REVIEW.md/root-audit-result.json/preservation-proof.json.
ASSISTANT-REVIEW-002 OPEN: stochastic semantic reviewer failure with completecontext, not a deterministic lost-source binding. Repeatquote surplus275412/460826UTF8bytes (~60%) measured separately; possibleattentioneffect unproven. No productionprompt/role/reasoning/budget/validator/citation changes in this read-only task. Compare any next experiment against both retained blind/selfcheck failures, unchanged sourcehash36fa2898 and currentcourseb05421bb.

RUN-20261115-LUNA-CASH-ASSISTANT-SELFCHECK evidence-path clarification: its exact intent/wire/response/readiness and result reside under private .release-evidence/assistant-cash-luna-20261115/self-check/; the intent line named the parent predecessor folder. First-call files remain at parent; no result overwritten or request repeated.

CHG-ASSISTANT112 PROPOSED2026-11-15: owner requests citation deduplication and model self-filtering, sameLombardcash/Luna/no course edits. Prior CHG-ASSISTANT111/ASSISTANT-CONTEXT-001 retained fullsource/pins/tenant isolation/confirmation; ASSISTANT-REVIEW-002 and both preserved blind/selfcheck failures reviewed. Generic selfcheck on unchanged100k-token material failed, so do not repeat it. New: lossless context-only interning of exact citation strings into one registry plus server-owned lesson/question inventory; no source/lesson clipping or DB rewrites. Explicit existing course_review intent uses typed candidate findings then bounded model adjudication of each candidate against full compact source/course, including counterevidence; one-to-one decisions, malformed/missing decisions remain visibly unverified, never blanket-cleared. Structural checks cover identity/literal witnesses only, not semantic regex or case-specific rules. User-facing course review action selects that existing intent; lesson rewrite/apply/history and default chat remain. Test stored rawcontext roundtrip, saved falsequote witnesses and decision preservation offline; actual unchanged Luna5.6/defaultlow blind samecourse review + saved-allegation control. No new provider/settings/schema/deploy/customer edits. CodeGraph NOT_READY(checkout-local runtime missing), bounded exact source fallback. Candidate local scope assistant_context.py/newassistant_review.py/router/prompt/UI+focusedtests; no new engine generation.

RUN-ASSISTANT112-CASH-STAGE-1 INTENT: same approvedsource113/36fa2898/currentclientcourseb05421bb8L31Q, LOCAL frozenhashes/typedreview/citationregistry; actualLuna5.6/defaultlow/32768/retries0/0DeepSeek/0customerwrites. Stage1blinddraft, stage2owncandidateadjudication, stage3savedallegationcontrol without truthlabels; privateAassistant-review112-20261115/stage-1-intent.json. OutcomePENDING.

RUN-ASSISTANT112-CASH-STAGE-2 INTENT: same approvedsource113/36fa2898/currentclientcourseb05421bb8L31Q, LOCAL frozenhashes/typedreview/citationregistry; actualLuna5.6/defaultlow/32768/retries0/0DeepSeek/0customerwrites. Stage1blinddraft, stage2owncandidateadjudication, stage3savedallegationcontrol without truthlabels; privateAassistant-review112-20261115/stage-2-intent.json. OutcomePENDING.

CHG-ASSISTANT112 LOCAL v1 firstactualLuna result retained: compactblinddraft8reviewedlessons/findings0 (misses known smallfieldlabel error); separate savedallegationadjudicator correctlyrejects3falsequoteclaims andconfirms1realcopyerror.2actualcalls98240IN1401OUT35.906s, source/courseunchanged. Do NOT describe as blinddiscoveryPASS. LOCAL v2 proposed: explicitgeneric source-label/operation/account/role comparison in candidate role (no source-specific terms or errorlocations), actual reviewed_question_ids coverage; missingcoverage visible ratherthan fullGO. Same adjudicator, context, model/reasoning unchanged; transfer oldcontrol only if exactadjudicationwire unchanged, no controlrepeat. New blind draft+ownadjudication only; persist v1 failure.

RUN-ASSISTANT112B-CASH-STAGE-1 INTENT: same approvedsource113/36fa2898/currentclientcourseb05421bb8L31Q, LOCAL frozenhashes/typedreview/citationregistry; actualLuna5.6/defaultlow/32768/retries0/0DeepSeek/0customerwrites. Fresh blind v2draft then owncandidateadjudication; no saved allegations, old source-specific remarks or expected replacement supplied; privateAassistant-review112b-20261115/stage-1-intent.json. OutcomePENDING.

CHG-ASSISTANT112 RESULT 2026-11-15 — LOCAL implementation and bounded Luna experiment complete; no release/version bump:
- Preserve full source, all course/card content, source pins, tenant isolation, explicit apply/history and existing provider/reasoning/output settings. Added assistant_context_compaction.py, assistant_review.py, two review-role prompts, existing course_review router dispatch and explicit whole-course UI action. Ordinary chat uses the same lossless citation registry; no separate model/provider setting or DB schema. Model classifies each candidate, Python enforces identity/decision/witness integrity only.
- RUN-ASSISTANT112-CASH-STAGE-1 completed blind v1: 48933 IN /605 OUT,15.328s,8 lesson IDs,0 findings; known typo missed. No own-candidate adjudication because zero candidates. Retained unchanged; not a PASS for discovery.
- RUN-ASSISTANT112-CASH-STAGE-2 completed separate saved-allegation CONTROL: 49307 IN /796 OUT,20.578s; model rejected3 false broad-quote allegations and confirmed1 genuine field-label typo without expected truth labels. Role clarification: stage numbers are actual request ordinals. The earlier generic intent text described possible stages; actual ordinal2 was saved control, not blind own-candidate adjudication. No ordinal3 occurred in this directory.
- RUN-ASSISTANT112B-CASH-STAGE-1 completed blind v2: 49062 IN /1559 OUT,31.485s, all8 actual lesson IDs/all31 actual question IDs,0 findings. Generic prompt asks exact field/requisite/role/operation checks, no cash-specific error hints. Known typo still missed. No more model calls to chase this minor defect; independent discovery remains limited.
- Total3 fresh Luna5.6 calls147302 IN/2960 OUT/67.391s,0DeepSeek,0unknown,0retries. Context460826->187802 bytes (-59.25%); latest blind input49062 vs predecessor100606 (-51.23%). Latest31.485s vs predecessor28.219s does NOT demonstrate speed improvement. Exact invoice/cache allocation UNKNOWN; no billing/resource/config changes.
- Final local changes: pure projection idempotence; reviewed_question_ids coverage; per-row malformed decisions preserve valid peers and leave the affected finding pending. Both model messages exactly equal the saved wires after final changes; saved control3rejected/1confirmed/0pending re-rendered by final code with0inference. final-replay-proof.json owns file hashes. No manual alteration of model decisions or client content.
- Tests: broad API8825pass/1skip (before final3 small projection/parser/coverage regressions); final affected API96pass; frontend195files/1770pass; build67pages/typecheck/scopedlint/diffcheck and quality1004/2174 PASS. No extra full-suite repetition for covered pure delta. Graph preflight NOT_READY checkout-local CodeGraph runtime absent, bounded source fallback; not a graph result. Source-preservation fresh API proof2026-11-15T09:21:45Z: metadata/structure/all8quizzes31cards/source113 identical,0writes.
- Private .release-evidence/assistant-review112b-20261115/REVIEW.md and root-result.json own bounded result; assistant112/112b are local experiment labels, production remains0.11.111/966ad998. ASSISTANT-REVIEW-002 remains OPEN for blind discovery. No perfect-review/full-course semantic GO, DEV test or production switch claimed.

CHG-ASSISTANT112-RELEASE PROPOSED2026-11-15: owner explicitly requests samecashcourse Luna DEV then production, course unchanged. Source76005f0d retains CHG-ASSISTANT112 boundedfiltering and blind-discovery limitation. Prepare112 release metadata only, canonical exactCI/DEV/native/backend release and rollback; no source/course/test edits or providerplan/billing changes. DEV copy must preserve full8L31Q/source113 and contain no enrollments. Existing DEV route may temporarily select authorized Luna only after active-job check and exact routing snapshot, then restore; production routing stays unchanged. Do not claim standalone saved-Luna run is deployed HTTP acceptance. All resource cleanup remains bounded by existing standing authority.

CHG-ASSISTANT112-SELECT PROPOSED2026-11-15: canonical catalog requires DeepSeek first; the preceding possible temporary DEV routing reorder is REJECTED before mutation. Existing worker-only QA Luna path changes reasoning and is not the ordinary assistant API, so also not used. Add explicit optional review_provider=chatgpt_reserve for whole-course review only, selecting solely from the already enabled/resolved tenant chain. Unavailable/disabled/BYOK-only Luna fails without fallback; no global order/key/settings changes. Expose one operation-local UI choice (configured default or Luna), preserve default route and reasoning. Tests must prove single selected chain, no fallback/default mutation, invalid operation rejection and request/UI binding. New source requires fresh CI; do not reuse old112 CI as proof for this delta.

CHG-ASSISTANT112-SELECT LOCAL RESULT2026-11-15: native optional review_provider restricted to explicit whole-course scope; resolved-chain for_provider preserves model/options/temperature/budget and has no fallback or extra retries. UI configured-default/Luna choice and explicit unavailable message, no automatic request.36focusedAPI/31web/types/scopedlint/baseline1004-2174PASS; initial2testimport-order issues fixed only via importsorting then baselinePASS. Fullweb/build underway; olddevelop43701284950 belongs to4a49f4a6 beforethisdelta and is not finalCI. NewDEVQAclonece8537c2 has all8L31Qtext/keys and exactapprovedsourceworking36fa2898 via explicitQAtextprojection; no customerwrites or freshOCR/sourceanalysis. Preparedseedstaticcompile caught missing spaces before numeric defaults before any remote mutation, fixed locally; actual scopedseed oncePASS under lms_app/noBYPASS. NativeordinaryAPI/source equality still tocheck. No modelcall or globalrouting/settings/providerwrites.

RUN-DEV112-CASH-LUNA INTENT: exactbbee0eb6 ordinaryDEVmethodologist5187/tenanta7a2, retainedQAclonece8537c2 of all8L31Q and exactapprovedworking36fa2898. ActualUI wholecourse review with explicitexistingLuna5.6/no fallback/defaultreasoningunchanged, no knownfindings supplied. Nativecandidate+adjudicator stages as needed; no content edits, no regeneration, no DeepSeek/globalsettingschange. PrivateAassistant-release112-20261115/dev112-browser-review.json. OutcomePENDING; unknown mustnotreplay.

RUN-DEV112-CASH-LUNA RESULT: actualordinaryAPI/frontend exactbbee0eb6/112, explicitLunaonly nofallback,55.296s/HTTP200. Nativecandidate independentlyproposed a false multi-answer complaint for originalquestion4e92865e; nativeadjudicator rejected aftercheckingactual4choices. Root verified counterevidence, no knownfindings sent.8L31Qcounts correct, no confirmedmaterialfinding, knownsmalltypo stillmissed; notperfectdiscovery. Desktop1440/mobile390 actualscreens reviewed; noapplyaction or businessmutation, fullbefore/aftercourse/8quiz31card/sourcebytes identical. Invalidselectedlessonreview422beforeinference, DEVglobalrouting exactbefore/afterequal. Two modelstageswithinoneUIoperation; actualtoken/model/invoice notexposed, exclusivelyconfiguredLuna5.6/codeboundchain. Sameworking36fa31516chars inQAprojection. Boundedassistantcapability GO withadvisory, fullcoursequalitycertificate notclaimed. Rootacceptance/privateAassistant-release112-20261115; ownerconditionalproduction authority nowapplicable.

CHG-ASSISTANT112-RELEASE metadata correction2026-11-15: finalmasterCI43703415199 and native43703475902 successful for bbee0eb6. Release-mode validator stopped on exact release-note heading (ASCII hyphen vs canonical emdash), before anytagintent/remote tag/release or protecteddispatch; read-only remote404 confirms both absent. No production mutation, no model rerun. Correct docs only plus append-only journals/errorprevention; app/prompt/scripts/workflows/VERSION objects must equal accepted DEVbbee. New exactCI/artifacts required for corrected source; do not retag oldbuild or claim oldnativeartifact as newsource. Explicit subprocess UTF8/byte capture prevents masking the first gate.

RUN-PROD112-SYNTHETIC-LUNA INTENT: actualordinaryproductionmethodologist2f49/tenanta83552, exactb3bc112 API/nativefrontend, retainedsyntheticcourse7cdc5L18Q/pinnedsource. ExplicitexistingLunaonly/nofallback/defaultreasoningunchanged; no seedederrors or knownfindings supplied. Nativewholecoursecandidate/adjudicator asneeded, no contentapply, generation or DeepSeek/globalsettingchanges. PrivateAassistant-release112-final-20261115/prod112-browser-review.json; outcomePENDING, unknownmustnotreplay.

RUN-PROD112-SYNTHETIC-LUNA RESULT2026-11-15: exactb3bc112 native/API, ordinarymethodologist2f49/tenanta83552 retainedcourse7cdc5L18Q,18.256s/HTTP200/1configuredLuna5.6 call,0findings/allcoverage/no apply. Source/metadata/structure/all5quizzes18cards exactbefore/after;1440+390actualscreens reviewed, wrongscope422 beforeinference. OriginalLombardb0548L8Qz31cards/source113/36fa freshAPIequal afterrelease. Current release3nativecalls total(DEV2+production1),0DeepSeek/0metadata-modelrepeat; nativeactualtokens/invoice/returnedaliasUNKNOWN. Local prior3controls not repeated. Defaultreasoninglow/currentbudgets/globalrouting unchanged.
CHG-ASSISTANT112 RELEASE COMPLETE: b3bc46986e00b1d915b2d60641adc24b8fa4e957/version112 API+3workers green/fb4/nativeCT137. CI43704339066, protected43704968063, native43704413627 SUCCESS; all9installedchangedsourcehashes/public/private/frontend andwatchdog112 verified. Actual DEVbbee has3694identicalnon-docGitobjects; doc-onlymarker correction didnot triggermodelrerun. Local36affectedAPI/195files1772web/build67/types/lint/1004-2174PASS; finalCI fullDB/unitpassed. Signedfresh131table127FORCE restore/current111restrictedreader0187 andindependenttarget/tempabsencePASS, settings-history92c636unchanged. Onlyobsolete109nativecopy/stagedpair removed after originalacceptedartifact/offhostproof;111/110/extras299359 protected. VMimages/volumes/clientdata untouched. Backend111blue/de6 andnative111/110 rollbackretained; rollbackfront111 thenbackend111. BoundedreviewfilteringGO; blindminorlabeltypo stillmissed, nofullgeneration/vision/perfectcritic claim. PrivateAassistant-release112-final-20261115/root112-live-acceptance/REVIEW. Initialmetadata/CRLF/precreation-imageguard failures preserved/reconciled; no unknownmutation or inference replay.


## CHG-LOMBARD-CONTENT-20261116 — completed source/content correction, no engine release

Previous entries consulted: ENG-062, prior Lombard20261116audit, CHG-ASSISTANT112
blind-review limitation; this is a retained-output correction, not another model
or prompt experiment. Runtime/source remains0.11.114/e3f0296ddd2c50ac5df3bf4545d975282a4eef8f.
No policy, role, prompt, routing or application file changed. No old workflow
removed/bypassed, no new generation, model calls, tokens or provider spend.

Owner authorized correcting found Lombard errors while preserving good content
and employee history. Review packetR2 removes an unsupported broad claim about
customer entrepreneurial status. Applied16confirmed API edits:10lessons6questions,
4published courses+1draft. IDs/order/keys/points and unaffected content retained.
Existing approvals/source holds resolved with attributable exact-source review;
canonical create_course_release(require_usable_content=True) used in an atomic
four-course transaction with normal publication gates, audit/idempotency and row
locks, including lesson sources. No unpublish/assignment recompute/history edits.
Current v2: DI764d50d3/fullrules86e3aab2/fire03e32360/cash2045f5d5. All4actual
published projections match reviewed API content. Draft remainsdraft. Old8releases,
23enrollments/6attempts/6progress/1certificate exact before/after hashes. Twelve
position assignments intentionally stay on their old frozen full-guide release.

Source diagnosis corrected: OCR original_text is correct. Grammar auto edit
a0-dative_person changed го→му and referent; source independent review admitted
it. Undo through normal editorial API produced revision117/approval4a22b4e0;
old approval and all other edits retained. Existing preservation prompt already
mentions scope: no claim that another general instruction fixes model judgment.
Legacy import is not proven to have passed current generator. General failure
class remains open; saved negative/positive editorial controls needed before
claiming a model/prompt remedy. No model-run registry row is invented for this
zero-inference operation. Historical13source stages observed, exact model unknown.

LOCAL offline full-field/identity/preservation assertions PASS; actual production
API/RLS published readbacks and10image byte comparisons PASS. No DEV generation,
application build/deployment or UI interaction claimed for content-only edits.
Application114 unchanged. Private .release-evidence/lombard-course-fixes-20261116
holds exact before/after,16intents/outcomes, source undo, root-cause, check/commitR2
hash/mode-equivalence proof, final-verification. Canonical report and ENG-062 link
this record. No fresh model response, unknown retry, notification or employee reset.

## CHG-SOURCE-AUTOCORRECT115 PROPOSED 2026-11-16

Previous ENG-062, CHG-LOMBARD-CONTENT-20261116 and existing source-editorial-v4
independent review inspected. Original DI was valid; grammar edit changed its
qualifier head, yet nine generic flags admitted it. Preserve existing two calls,
raw/source custody, typed proposal, independent review, human material questions,
retained immutable approvals and source provenance. No new critic or semantic regex.
Proposed general change: in the existing review require necessity/grammaticality
and bound original/candidate head+dependent evidence for lexical edits; valid or
uncertain originals/optional edits/changed attachments retain original and a
nonblocking rejected-edit record. Layout-only word-identical edits keep existing
checks. New analysis/ingress policy must prevent resuming old auto approvals as
new-policy work while retaining historical readback. Add saved-DI and synthetic
negative/positive controls before implementation; then real Luna source-only
controls, exact DEV source-review and protected release. No full-course generation,
customer content edits, new provider/billing settings or DeepSeek spend authorized
for this task. Scope source_editorial_model.py, new pure admission helper, analysis.py
and focused tests; transport/restore/native contracts and journals kept aligned.
A=.release-evidence/source-autocorrect115-20261116. Independent Luna6/medium
review recommends necessity+attachment proof but notes semantic judgments remain
fallible; structural witnesses are not a universal semantic guarantee.

RUN-SOURCE115-saved-proposal-review-1 INTENT 2026-11-16T07:16:45.381005+00:00: LOCAL source-only Luna/gpt-5.6-luna, existing default reasoning; source/wire/code hashes in luna-1-intent.json; no expected labels/findings supplied, zero course generation/writes, no fallback. OutcomePENDING.

RUN-SOURCE115 saved-proposal-review-1 RESULT known200/25.625s/Luna5.6/8209IN1208OUT; completed content malformed JSON, no effective edit or course/source mutation. Original retained. Initial nested dependent-evidence schema not admitted; flattened witness to necessity/status and before/after head+relation, using native exact replacement instead of duplicating dependent text. Three native local regressions added before next controls; no new critic, no expected answer/hints. New request identity distinct; not an unknown repeat. Two earlier harness preparations failed before intent/inference (missing canonical env, then wrong private _request signature and nonexistent close method); corrected to actual producer. No invoice inferred.

RUN-SOURCE115-saved-proposal-review-1 INTENT 2026-11-16T07:20:42.703953+00:00: LOCAL source-only Luna/gpt-5.6-luna, existing default reasoning; source/wire/code hashes in luna-1-intent.json; no expected labels/findings supplied, zero course generation/writes, no fallback. OutcomePENDING.

RUN-SOURCE115-r4 RESULT: one actual Luna5.6 reply20.625s preserved contract reattachment negative but falsely admitted DI as necessary/same person head. Original outcome NO_GO retained, no product writes. Flattened witness alone REJECTED as sufficient. Added general dictionary-only negative guard: no inflection change of a known adjective/participle when original has a compatible noun reading in native paragraph. This never positively approves meaning, does not invent a source problem/human hold, and is category-independent; missing dictionary abstains safely. Existing installed morphology reused, no new dependency/critic/domain regex. Red actual-Luna regression proved false admission;88focused PASS including good necessary agreement, typo, spelling, unchanged layout, other attachment and unavailable dictionary. Next r5 replays exactly the known r4 author/reviewer0newcalls and runs only the still-unrun blind source-only author/reviewer2calls. No full course generation.

RUN-SOURCE115-blind-author-and-review-1 INTENT 2026-11-16T07:25:39.877783+00:00: LOCAL source-only Luna/gpt-5.6-luna, existing default reasoning; source/wire/code hashes in luna-1-intent.json; no expected labels/findings supplied, zero course generation/writes, no fallback. OutcomePENDING.

RUN-SOURCE115-blind-author-and-review-2 INTENT 2026-11-16T07:25:54.385116+00:00: LOCAL source-only Luna/gpt-5.6-luna, existing default reasoning; source/wire/code hashes in luna-2-intent.json; no expected labels/findings supplied, zero course generation/writes, no fallback. OutcomePENDING.

RUN-SOURCE115-blind-author-and-review-1 INTENT 2026-11-16T07:29:16.442406+00:00: LOCAL source-only Luna/gpt-5.6-luna, existing default reasoning; source/wire/code hashes in luna-1-intent.json; no expected labels/findings supplied, zero course generation/writes, no fallback. OutcomePENDING.

RUN-SOURCE115-blind-author-and-review-2 INTENT 2026-11-16T07:29:30.241571+00:00: LOCAL source-only Luna/gpt-5.6-luna, existing default reasoning; source/wire/code hashes in luna-2-intent.json; no expected labels/findings supplied, zero course generation/writes, no fallback. OutcomePENDING.

CHG-SOURCE-AUTOCORRECT115 LOCAL RESULT2026-11-16: final guarded ingressv3/analysisv5
implemented within existing author+independent reviewer2calls, no new critic.
Raw votes preserved, native necessity/head-address checks plus dictionary-only
negative veto; literal unknown-to-known same-letter spelling permutation retains
obvious transpositions, never a positive semantic certificate. Applied/rejected
cosmetic proposals persist in checkpoints/analyzed events; only original material
questions use human workflow. Historical-v2 reads retained; removed/relabelled
v3 serialization rejected; v5 request/basis identities do not resume v4 automatic
acceptance. No customer content/history/provider/settings mutation.

Final actual LOCAL Luna5.6 control r6:13.796s+20.094s,15968IN1580OUT, two calls,
3useful corrections/1withheld bad agreement/0human questions. Same r4 false-positive
review replayed with identical author/proposal0calls; both unsafe reattachments
withheld, useful agreement/spelling retained. Exact native final request/reply
and checkpoint replay PASS0newcalls (final-replay.json). Previous r5 savedreply
replay also protects DI; blind isolated-clause control found over-withheld spelling
and a context-dependent question, retained NO_GO; no manual result alteration.
Existing source role heading added only to a separately identified synthetic
complete-context control, never relabeled as identical request replay. Native
spelling transposition exception and original-vs-hypothetical-source question rule
were verified before r6. All original failed artifacts/usage remain.

Full unit8876PASS/1skip/7warnings128.19s before final isolated conservative-boundary
test; focused90PASS then additional measured false-positive boundary. Quality
1004/2174PASS. Final frontend/CI/DEV/production pending. Independent Luna6/medium
review no critical fresh-path blocker; possible over-withholding from an unrelated
compatible noun is explicitly tested/documented, not called semantic proof.
Canonical runtime/tag remains114/e3; candidate115 not deployed yet.

RUN-SOURCE115-DEV-positive INTENT 2026-11-16: exact candidate8e7ae2e80cb9c719d8b951dafcf31885d463c233/0.11.115, ordinary QA methodologist5187fa5f tenant a7a2c055. Synthetic source a9b49bc1-33b6-4ac3-9cd2-bf37a40cc8f5 SHA ff9cf14009225d888b227605c2b6be9439a43d3287a482080b2622e19bacdab5, same complete-context r6 native text. Existing managed Luna6/HIGH worker profile, no routing/settings change; actual model/stages/usage pending. Source preparation/author/independent review only; index cancelled before claim, no embedding/course/employee writes. Compare DI/contract referents, useful agreement/spelling/layout and human questions. Private A/dev-positive-* records exact request identities and readback. No unknown retry.

RUN-SOURCE115-DEV-conflict INTENT 2026-11-16: exact8e7ae2e/0.11.115, same ordinary permanent QA role; synthetic source8c8ea609-f966-4c1f-8023-74e1f69d9165, exact native text/hash in A/dev-conflict-source.json. Existing managed Luna6/HIGH; source preparation/author/independent review only, original contradictory deadlines must remain and produce a material human issue. No model hints/expected findings in API request, no index/embedding/course/employee writes. Actual model/stages/usage pending; A/dev-conflict-* immutable identity receipts. No unknown retry.

RUN-SOURCE115-DEV-positive RESULT 2026-11-16: ordinary API/sole VM worker exact8e7. Actual gpt-6-luna3fresh calls (preparation/editor/independent_review),32014IN2657OUT, reasoning tokens unavailable, configured HIGH unchanged, currency UNKNOWN existing Luna allocation; usage_complete=true. DI qualifier and contract referent byte-preserved,3useful automatic edits,0human questions. Source approved revision16 and independently reloaded; original SHA ff9cf140... unchanged. No full course/index/embedding generation or customer/history writes. Comparable final LOCAL Luna5.6 source preserved with same3useful corrections; models/reasoning differ and are not relabeled identical. Saved actual false-Luna negative remains separately verified by exact0call replay. A/dev-positive-final.json and controller RELEASE_OK.

RUN-SOURCE115-DEV-conflict RESULT 2026-11-16: same exact native route gpt-6-luna3fresh calls,31110IN852OUT, configured HIGH, usage_complete=true. Original/working byte-identical,0automatic edits, exactly1unresolved conflict correctly references contradictory10:00/12:00 deadlines. Retained in_review revision15, not approved or manually resolved. No course/customer writes. A/dev-conflict-read-15.json. Both DEV controls semantic PASS; no new critic or full generation. Historical source approval compatibility still required for production readback.

CHG-SOURCE-AUTOCORRECT115 DEV ACCEPTED: API dep-dbtc9voae00c73aav5l0, frontend dpl_DSLDUJGpaS8KC9Qah6KH8sjbehZN, sole worker85b5d9b7/image973b7330; exactsource8e7; dev CI43834192226 SUCCESS. Managed Luna flags/isolation unchanged, RenderFree/VercelHobby and suspended legacyworker unchanged. Two permanent synthetic sources retained; their unused index jobs cancelled before worker claim. Harness-only DTO correction questions vs issues occurred before approval POST; no duplicated mutation. Proceed conditional protected production, no database migration or customer edits.

CHG-SOURCE-AUTOCORRECT115 PRODUCTION ACCEPTED 2026-11-16:
exact8e7ae2e/version115, masterCI43836542603/protected43837537267/native43834202032
SUCCESS. Final image3b9 differs from develop973: separately verified OCI provenance
binds master/source/run,993cold files exact and retained source-only replay0calls
PASS, no relabelled DEV image. Root envelope initially NO_GO due using late local
binding-document mtime as artifact time and old preartifact rollback read. Original
failure retained; R2 references actual successful OCI verification receipt and fresh
independent runtime rollback proof, no backdating or omitted gate; structural GO
and independent root reference check preceded protected approval.

DEV native positive/ref16 and conflict/ref15 results above retained. Actual DEV
editor never proposed bad DI change: rejected_automatic0 is observed, not1. Exact
saved r4 false-necessity wire tests its rejection separately. Restricted lms_app
SELECT-only custody read confirms0188/FORCE RLS,1analyzed event per fixture, native
stages3+3, original/working/approval persisted. No prompt hints, manual model-result
edits, full generation or DeepSeek calls. LOCAL6fresh calls and DEV6fresh calls
are different records; production inference0. Money UNKNOWN existing Luna use.

Production public/private API+3workers green3b9 and native version8e7 PASS;
same unchanged9Lombard course/structure hashes and current/historical DI approvals
read back through ordinary tenant context. No customer/employee/source mutation.
Fresh encrypted backup be33fafa...2832f, signed isolated0188 restore+restricted114
reader/settings-history match, RPO74/RTO19, owned DB/temp absent independently.
114blue rollback retained; native114/113/extras299359, watchdog identity-only
ed125f68...64a4b/both timers/oneshot, settings/history92c63625...3ff unchanged.

Capacity standing OPS012: initial4retirements completed but insufficient space;
next20 then final4old stopped no-volume DEV copies/images removed (28total),
registry parent/child/blob recovery checked, all other containers/data protected.
Each partial/final result independently reconciled, never replayed. Final78other
containers preserved and free~7.1GB. Native initial proposed113 cleanup blocked
because113 is actual rollback;0deletions. New exact packet preserves113, removes
only obsolete112 after offhost archive+manifest/previous successful receipt and
root cleanup-tree proof; current114,113,extras preserved. No force/prune/volumes,
new billable resources, provider plans, thresholds, voice or reserve changes.
No traffic rollback drill or fresh production-provider inference claimed.


CHG-SOURCE-AUTOCORRECT115 FOLLOW-UP ACCEPTED 2026-11-16:
Owner asked to return from the landing release to the same autocorrect failure.
Current handoff/source/receipts establish that the bounded repair already shipped
as115/8e7ae2e8. Do not repeat completed inference or redeploy unchanged code.
Fresh canonical-wrapper regressions98PASS/6.58s; actual saved r4 false-preservation
vote through current native admission rejects both DI/contract reattachments and
keeps two good edits. Exact r6 requests/replies and completed checkpoint replay
match prior native output:3useful edits/1withheld/0human questions,0newcalls.
Network is explicitly forbidden in that local replay. Fresh DEV ordinary-role GET
confirms unchanged approved positive revision16/3edits/0questions and original
conflict revision15/0edits/1question, both complete DTO hashes identical to the
accepted115 receipts. Fresh DEV/API production and native production frontend
identities8e7/115; both current/historical DI approvals match saved hashes.
DEV frontend login200 is availability only; this follow-up does not infer its
exact SHA from a nonexistent healthz endpoint. Prior Vercel identity receipt is
separate.0model/source/course/employee writes,0localDocker, no new release needed.
Navigation SOURCE_FALLBACK: exact CodeGraph search stopped at missing per-checkout
runtime; direct bounded owner/test inspection used, no global tool changes.
A=.release-evidence/source-autocorrect115-followup-20261116. Recorded initial
acceptance-wire failures separately; neither proved an application regression.
Limits retained: conservative over-withholding possible; no universal semantic
guarantee or fresh production model-inference claim. Current runtime/tag unchanged.


## RUN-SOURCE115-PRODUCTION-FRESH-LUNA-20261116 — completed with a format-recovery finding

Owner requested new production-model examples and explicitly selected only the
already-paid Luna. Current ordinary source-review API has no per-operation model
selection and starts with DeepSeek; no global routing/flags were changed to evade
that boundary. Used actual production115/8e7 green API image3b9, verified six source
owner hashes, and its native analyze/admission code in isolated subprocesses.
Existing from_settings_async().for_provider('chatgpt-reserve') resolved ONLY the
already enabled Luna5.6; no fallback, provider-plan/key/resource change or local
Docker. This is production-core/model evidence, NOT normal HTTP upload/worker/
custody or frontend acceptance. No source/course/employee rows were created/edited.

- A: novel receiving-equipment source,2fresh calls/32.736s;7333+8492input,
 452+901output. Exactly3required corrections (dispatcher transposition, plural
 predicate, feminine agreement),0human questions, exact independent expected text.
- B: novel referent/AND/count-boundary/negation source,2fresh calls/26.288s,
 exact original retained. One human question correctly identifies an unassigned
 refusal-recording actor. Root's initial zero-question oracle was INVALID;
 preserved raw oracle and B-oracle-adjudication, never reclassified as model error.
- C: contradictory15:00/17:00 single-report rules plus unclear singular approver,
 2fresh calls/18.949s;7376+7773input/327+368output. Original intact, exactly2
 source-grounded questions (conflict,responsibility); no invented resolution.
- D: B with only an explicit refusal-recording actor added.1fresh call/14.863s,
 7396input/634output. Fully received response contains a trailing comma; JSON
 decode stopped before review. Original failed run/artifacts retained. No unknown
 request or semantic manual repair was replayed; no source change was applied.
- E: same D source/request identities, explicit experiment applying the EXISTING
 _ManagedSourceJsonRecovery to the known completed invalid D result. Exactly one
 format-only corrective prompt, then native independent review:2fresh calls/
 31.363s;7446+8487input/451+785output. Editor newly proposed unsafe прошедшего→
 прошедшему and a false conflict. Reviewer independently rejected the transfer
 and dismissed the clue using the original's explicit terminal reference.
 Final text exact-original,0automatic edits/0human questions/1rejected cosmetic.
 Native Resilient source route does not yet invoke that same automatic recovery;
 E is NOT a relabelled ordinary production success. ENG-073 remains OPEN.

Total9actual requests, model fields allgpt-5.6-luna,69212input/4994output,
 usagecomplete;124.199s summed model stages, not whole task duration. Reasoning
 token breakdown unavailable, currency UNKNOWN existing allocation;0DeepSeek.
 Root supplied no expected findings/answers to the model and made no edits to
 model replies. All actual input/reply/usage/checkpoint artifacts retained under
 A=.release-evidence/source-autocorrect115-production-fresh-20261116 and owned
 VM126 QA directories. Read-only postflight: global routing/runtime exact,
 existing34QA document and35course/structure DTO hashes identical; container
 identity/config/start/restarts unchanged per execution. Runtime/tag stay115/8e7.

Frozen sanitized nine-call/source fixtures committed at docs/testing/fixtures/source-autocorrect115-production-luna-20261116.json. Reuse them for ENG-073 regression before another model request. No customer data/keys/headers included.

## CHG-SOURCE-JSON116 PROPOSED 2026-11-16 — ENG-073 ordinary-route JSON recovery

Previous RUN-SOURCE115-PRODUCTION-FRESH-LUNA and ENG-073 prove the saved D reply
is fully received invalid JSON; existing managed helper succeeds only when
explicitly attached in E. Reuse that one document-wide helper for both transports:
parse only a returned raw response, then issue at most one format-only corrective
request. Move normal-provider send/custody inside a current-messages callback so
the corrected bytes sent equal the recorded identity. Preserve original source,
all semantic admission/review, valid managed behavior, existing token/reasoning
settings, completed-result replay, and unknown/timeout fences. No new critic,
regex JSON repair, global provider reorder, migration, or customer edits.
Keep request/policy identities for unchanged messages so prior completed good
parts stay reusable; corrective message bytes already produce a distinct key.
Scope analysis.py, source-review unit tests, release metadata/docs only.
First red replay frozen D/E, native non-managed custody test, bounded negatives;
then standard DEV worker Luna and protected no-migration production116.
Navigation SOURCE_FALLBACK: CodeGraph exact search reports missing pinned runtime;
bounded owner/caller/tests inspected, no installer/config change or repeat query.
A=.release-evidence/source-json116-20261116. Owner authorizes fix, Luna DEV and
conditional production; only existing paid Luna for model tests, no DeepSeek.

CHG-SOURCE-JSON116 LOCAL RESULT2026-11-16: one existing helper now decodes only a
successfully returned raw value, normal and managed paths share its one-reissue
budget. Normal provider callback receives/sends/custodies the exact current
message bytes. Initial known identities and all semantic admission policies are
unchanged. Exact frozen D/E request/response sequence and three-completion replay
pass0newcalls; native worker facade preserves invalid raw reply+usage and records
a distinct corrective request.106focused pass; full API8885pass/1skip/143.17s;
quality1004/2174pass. No DB/provider/resource/customer mutation or local Docker.
Original RED and intermediate assertion/import-order logs retained. Candidate
version116, DEV/protected production pending; current deployed115 remains.


CHG-SOURCE-JSON116 DEV RESULT2026-11-16: exact68fc candidate accepted through
ordinary-role HTTP source checks on the standard VM worker. Real Luna6/HIGH:
positive076160f3-6ac2-4aec-8828-1d5f0e4262e9 approved16/3edits/0questions,
conflict14e564f9-bd6b-43d4-83e1-c841d14e39aa retained15/0edits/1real question.
Source/working hashes, exact per-stage model/usage and151.722141s/179.456664s
queue-inclusive source timings in A/dev-acceptance.json;6calls63307IN4154OUT.
Native0188 read-only lms_app/FORCE RLS journal read confirms3distinct completed
calls each; no repeats, DeepSeek, course generation or customer changes.
Correct schema label is0188, not a new revision. Cold image993files/frozen D/E
and custody replay0freshcalls PASS. Current normal-provider raw JSON routing is
covered by run_analysis regression; managed native Luna completion behavior is
fresh HTTP proof, not a fabricated fresh non-managed invalid-JSON incident.
Master candidate68fc pushed/read back at13:42:06UTC; CI/protected release pending.


CHG-SOURCE-JSON116 FINAL2026-11-16: ACCEPTED/PRODUCTION. Exact68fc9109/version116,
protected image0c2ad75e, masterCI43878299330/protected43879683371/native43875686597
SUCCESS. Shared known-completion JSON recovery is attached to both actual
transports; unchanged request/policy identities retain completed good parts.
Saved D/E and real run_analysis raw-provider custody tests, final image993file
manifest and network-none replay0freshcalls pass. Actual native DEV source-only
Luna6/HIGH results and all6calls stay as recorded, no subsequent model call.
Independent current production frontend/API/all3workers,115rollback,0188 settings
and watchdog identity/timers pass.9customer courses/structures and2DI approval
hashes match pre-release. Fresh signed restore RPO113s/RTO18s, restricted current115
reader, final owned DB/plaintext absence pass.0customer/employee writes or local
Docker. Cleanup removed minimum3recoverable obsolete DEV copies/images only;
current/rollback/additional recovery resources preserved. No native cleanup.
All final proofs A/final-release116.json, final116-preservation, root predeploy
and post-closeout final gate. ENG-073 CLOSED, previous failed D remains immutable.
Metadata closeout does not retag/rebuild/redeploy application68fc.


## RUN-FURNITURE-LARGE-XLSX-116-20261117 — PROPOSED native large-workbook check

Owner requests checking the furniture tenant large Excel. Exact production Plus
document153cc494-b0c3-4fa2-995f-8372d66eaebe, original SHA
00783869f407800c94917053d84430091424de2cf36108d4e972540cf8bc52be.
Original/customer content read-only; new retained copy/draft only in existing
permanent DEV QA a7a2. Engine116/source68fc, existing managed gpt-6-luna/HIGH,
no new DeepSeek/embeddings/tiers/routing/profile changes or local Docker.
Previous large-Excel metadata/source-map and distractor failures (historical
0.4.4/GENERAL quality) are navigation, not current runtime proof. Existing client
draft29lessons109questions captured unchanged. Independent physical workbook:
2sheets/291product rows/2183nonempty cells/636490text characters,0formulas/media,
262180exact duplicate text characters. Actual116 local conversion/direct corpus
644776characters/1076chunks,0.953s, verified openpyxl metadata/2tables,0network/DB/
model calls. Full-scope source checker partitions into19blocks/minimum38writer+
review calls (forecast, not actual usage). Native preparation may select a subset;
check selected coverage before treating the full workbook as processed.
First exact-copy upload with owned unclaimed index cancellation, source review,
then course generation only after genuine issues are resolved/absent; no fake
approval, manual course edits, discarded source, provider retries or publication.
All intents/statuses/calls/tokens/currency UNKNOWN and comparison hashes stay in
private A=.release-evidence/furniture-large-excel-20261117. API/worker116 and idle
queue/protected production fingerprint reverified before isolated work.


RUN-FURNITURE-LARGE-XLSX-116-20261117 RESULT2026-11-17: whole-workbook NO_GO,
not a generation/semantic quality success. Exact original XLSX copy ad336f44 in
permanent DEV QA a7a2; ordinary source-review HTTP/sole VM worker116, Luna6/HIGH
unchanged. Native terminal in_review/ref15,0automatic edits/0human questions.
3fresh known completed calls: preparation77332IN413OUT, editor12658IN765OUT,
independent12773IN389OUT; total102763IN1567OUT/usagecomplete. First terminal
observed112.501s after submission (queue/poll included), not summed model
time; reasoning split/currency UNKNOWN, only already-paid Luna/0DeepSeek.
Preparation correctly preserves both parts but auto-selects only learning
part-d9b3213a11fc0e980fa7dd52. Supporting catalogue part-cd14f2f6ce83884b2ffc20e7
is unselected: original/working review text7002chars of644776extracted (1.086%).
This is code policy learning-first/fallback-supporting at analysis.py795-800,
not Excel extraction loss or an unproved stochastic review failure. UI has an
explicit part checkbox override; no claim exclusion is hidden from all users.
ENG-074 OPEN: product-training scope is incomplete by default. No fake approval,
full-catalogue recheck, fresh course, repeated request or application patch made.
Prior38minimum model-call estimate applies only to full-source editorial path,
NOT actual usage here. Existing historical draft29lessons/109questions is a
separate baseline;109stored correct choices are position1 (same per-attempt
rotation in current player, no live attempt created). No full semantic verdict
on the historical course. Final production original binary/metadata/course/
quizzes unchanged by independent GET+hash equality; DEV copy byte-identical,
terminal state unchanged/unapproved. Same worker resumed with exact config and
production fingerprint preserved. Persist QA copy and failed scope evidence.
A=.release-evidence/furniture-large-excel-20261117, final-assessment/preservation.

## CHG-SOURCE-CATALOG117 PROPOSED 2026-11-17 — ENG-074 supporting source retained

Owner authorizes ENG-074 repair, complete real Excel DEV course acceptance and
conditional production. Reuse RUN-FURNITURE-LARGE-XLSX-116-20261117 exact workbook,
selected IDs, source custody and model outputs; current116 remains production.
Change only the initial automatic selection to learning+supporting, excluding
administrative. Existing queued explicit selections, approvals, source bindings,
format recovery and unknown-call fences remain unchanged. Supporting catalogue
rows remain source facts; existing V11 primary/supporting_refs and CONTEXT plan
must group coherent themes rather than force one lesson per SKU. Add that task
to the existing planner, no new critic, special filename or adjustable limit.
Regression first exercises actual run_analysis preparation handoff and resumed
review for learning/supporting/admin mixtures and supporting-only fallback.
Then replay actual saved part classification and all workbook bytes offline;
generic explicit-selection/history tests remain authoritative. Only existing
paid Luna/HIGH for native DEV checks; no client edits, new providers, plans,
embeddings, migrations or local Docker. Current permanent QA copy is unapproved;
never silently widen it by replay: explicitly reselect both saved parts for the
owner-requested complete-file check after corrected candidate is deployed.
SOURCE_FALLBACK: checkout-local CodeGraph runtime missing per navigation preflight;
known bounded owner/caller/tests inspected, no graph installation/watcher.
Private evidence A=.release-evidence/furniture-source117-20261117; record every
actual call/token/result and all unsuccessful attempts before claiming GO.

CHG-SOURCE-CATALOG117 LOCAL2026-11-17: actual native run_analysis preparation/
continuation regression RED4/GREEN12; mixed learning/supporting/admin retains
both substantive parts, supporting-only still works, existing explicit-selection
and approval controls unchanged.158focused PASS; full API8893PASS/1skip/162.33s;
quality ruff1004/mypy2174 PASS, release version/contracts/diff-check PASS.
Saved actual Luna parts replay selects both IDs0model calls, original SHA exact.
Application delta: initial selection predicate plus existing planner task only;
version117, no migration/schema/provider/reasoning/runtime setting changes.
DEV/native full-workbook quality and protected production remain PENDING.

CHG-SOURCE-CATALOG117 R2 PROPOSED2026-11-17: full-size offline actual planner/
producer/client.prepare probe caught two additional pipeline incompatibilities
BEFORE fresh Luna use: complete644776char source produces1182129UTF8 message
bytes against a shared512KiB transport cap (ENG-075), and source_units recognizes
only2prose blocks because converter table rows have blank lines between them
(ENG-076). Existing1000-small-paragraph schema tests did not exercise this size.
Candidate94c845ff/devCI44020037203/image f02f07ba is technically green but NOT
accepted or released; worker116 still running, source calls0for117. Keep it as
failed acceptance history; no model retries, fake API approval or truncation.
R2 will recognize spaced Markdown tables losslessly with exact row/header spans,
preserving normal contiguous tables, prose and explicit approved text bytes.
Align managed client/runner/server bounded input with supported full documents:
8MiB structural wire bound, same model/reasoning/output cap/ownership/tool/timeout
guards and original literal text. No DB/runtime key, provider plan or routing
change. Update only the existing isolated DEV connector code after exact image
proof; shared production connector stays unchanged until independent acceptance
and separately scoped protected rollout. Generic native scope tests remain;
add spaced/multiple-table and actual large UTF8 prepare/producer negatives first.
No source semantic rewrite, registry substitution, new critic or SKU-specific rule.

CHG-SOURCE-CATALOG117 R2 LOCAL2026-11-17:4new RED controls retained,261focused
GREEN including actual managed client/CLI producer, generic spaced LF/CRLF tables,
multiple table headers, long unsplit row and >8MiB rejection. Full API8896PASS/
1skip/138.39s, quality1004/2174 and release contracts/diff-check PASS. Full exact
Excel wire fixture now313literal spans (formerly2prose blocks),1305610message
UTF8 bytes, actual prepare/discard+producer schema pass0network/DB/model calls.
Fixture has explicitly synthetic approval DTO only; no native approval created.
Initial94image/candidate remains NOT_ACCEPTED; no worker switch or model request.
Its993file/frozen JSON recovery readback PASS after report-format reconciliation;
original failed evidence retained, no second pull/env installation. Shared
production/soleDEV116 kept. OPS-012 exact oldest stopped no-volume copy7b9d361a /
image3aa2b4d1 removed after matching registry manifest+16available blobs; all75
other containers/state/volumes preserved, free7277912064bytes. No force/prune,
customer/provider/plan/model/reasoning change. Existing isolated DEV connector
2145d0bf/private19000 requires compatible receiver image before fresh full test;
shared production connector/config is unchanged. Native quality/prod still OPEN.

CHG-SOURCE-CATALOG117 R3 PROPOSED2026-11-17 (release proof only): existing
build-codex-reserve workflow still asserted/recorded CLI0.146.1 while the pinned
installer/runner are0.166.0. Inner sh-c lacked fail-fast, so a failing version
test could be hidden by final successful environment check; image build reported
success. Exact POSIX shell/stub regression proves wrong CLI erroneously returns0;
two cross-source metadata checks also RED. Correct the two stale version fields
and enable inner set-eu, preserve all hardening/credential/plan/model bounds.
Nine focused workflow controls will execute actual extracted shell without
Docker/model/network. Application source and runtime tests from EA remain
unchanged; no duplicate full API LOCAL/model run needed for workflow-only child.
Do not install the earlier mismatched-metadata connector image as accepted.
New exact CI/image/CLI proof is required before native full-file acceptance.


RUN-CATALOG117-FULL-XLSX-DEV-20261117 INTENT 2026-11-17T06:41:29.126153+00:00: exact008b5585/version117, ordinary DEV QAa7a2/documentad336, same original00783869 XLSX. API/Vercel/soleworker and isolated Luna6 receiver matched; controller RELEASE_OK. Reuse verified original preparation and explicitly select BOTH learning/supporting parts, not regenerate good manifest. Fresh initial auto predicate is separately proved by actual run_analysis RED/GREEN and saved native classification replay. Full source review then one full course/all lessons+tests/citations on existing paid Luna6 HIGH, no customer write/DeepSeek/billing/local Docker. A=.release-evidence/furniture-source117c-20261117/run-intent.json; failed earlier candidates retained,0new117model calls before this intent.


CHG-SOURCE-CATALOG117 R4 PROPOSED 2026-11-17: native008 full Excel review
failed103/editor_response after known returned editor JSON proposed a20230-char
before ->86-char after as grammar. This is NOT the second JSON decode incident;
raw reply102 is valid and preserved. Earlier115 source ingress correctly rejects
unsafe changes and has a non-addressable diagnostic path, but a >2000-char before
raises quote_shape before that path. One malformed cosmetic therefore prevents
all real source questions reaching the human. No full source rerun or author
request is justified:14complete blocks and the failed block author response are
saved. Owner reiterates real catalogue facts must be corrected by a human; no
blanket KEEP/source approval/course generation is allowed.
Proposed extension: strict compiler still rejects oversized executable spans;
guarded ingress retains a bounded length/hash diagnostic instead of applying the
proposal. Existing source-only independent reviewer continues and real questions
remain human-gated. Persist withheld diagnostics in analysis audit, not as source
facts/human grammar questions. No new critic, quote-to-source guess, source
truncation or schema/meaning relaxation. Synthetic and saved102 offline replay
first; compatible completed block/custody contract stays unchanged so resume can
reuse accepted blocks and author102. CodeGraph preflight NOT_READY/runtime absent;
bounded source fallback follows analysis->prepare_source_working_edition->guarded
compiler->restore verification plus exact regression owners.

RUN-CATALOG117-FULL-XLSX-DEV-20261117 RESULT original117C FAILED103,
2026-11-17T06:41:38Z--07:19:35Z (37m58s):30completed fresh Luna6/HIGH calls,
28ok/2known invalid_json; known595636IN81252OUT plus2usageUNKNOWN. Earlier
preparation77332IN is reused history, not fresh.13/19source blocks completed.
Final public view still projects earlier15 source text7002chars/3oldcalls;
actual immutable failed-event usage/custody owns current failure, not that view.
Source not approved, no course submitted, customer blob/course/quizzes equal.
Real cause is author102 oversized/nonliteral before, NOT JSON decode failure;
root corrected initial mistaken diagnosis in commentary. Failed attempt retained.

CHG-SOURCE-CATALOG117 R4 LOCAL:2synthetic RED,109related GREEN (includes8new
controls), quality Ruff1004/Mypy2174 PASS after explicit dictionary typing. Real
author102 replay0fresh/network/DB calls PASS: original retained, no executable
patch, bounded hash/length diagnostic, rederivation/tamper controls. Strict direct
compiler still rejects >2000before; guarded route holds only that known cosmetic
shape, keeps ordinary useful corrections/real questions, no new critic. Full
API/regression and resumed DEV remain pending. Existing completed block and
request keys remain compatible; no accepted model finding is silently relabeled
as human approval. Owner reiterated real ambiguities go to human correction.

CHG-SOURCE-CATALOG117 R4 LOCAL FINAL2026-11-17: long replacement also withheld
when before is oversized; strict malformed field/category/alias negatives remain
terminal. API8905PASS/1skip/129.81s; final quality1004/2174 PASS. Existing native
13block keys/custody remain compatible; app source changes only guarded quote
admission and audit projection. All human conflict gates stay intact. New exact
DEV candidate/CI/image and resumed source check remain next; no source approval.

RUN-CATALOG117D-SOURCE-RESUME-20261117 INTENT 2026-11-17T07:53:00.599918+00:00: exact70e4f9d1/117, same source00783869/QAad336, failed103 retained. Ordinary DEV API/frontend/sole576584a6worker coherent, controller RELEASE_OK; CI44040293248/build44041179724/image00f1c8b0 verified993source and actual102/frozen JSON replay0calls. Reuse13complete blocks and known author102; only remaining6blocks/reviewer may call existing paid Luna6 HIGH unchanged. No source approval/course submission: owner requires genuine product ambiguities corrected by human first. No customer/employee/DeepSeek/provider/billing/local Docker change. D=.release-evidence/furniture-source117d-20261117.

RUN-CATALOG117D-SOURCE-RESUME-20261117 RESULT2026-11-17: exact70e4f9d1/117
DEV API/frontend/sole576584a6worker independently RECONCILED. Native source
review104->137 completed all19blocks, both worksheets/parts selected, all291
catalogue rows, original644776chars/SHA2ba5e28a.13accepted blocks and author102
reused;11fresh Luna6/HIGH completed calls237357IN31672OUT, no new unknown outcome.
Native analysis reports12usage receipts because it also includes cached author102;
do not charge that again. Combined117C+117D full-source41fresh completed calls,
known832993IN112924OUT plus2known invalid_json calls with usageUNKNOWN. Original
classification3calls/77332preparation input is reused history, not fresh. C ran
37m58s, D15m15s; rebuild/diagnosis interval is separate from processing time.
Currency UNKNOWN existing paid Luna allocation; no DeepSeek or billing changes.

Source result:5safe automatic edits (four С->Со, one Светлоый->Светлый),23
withheld proposals including actual20230-char before. Root independently checked
all5edits; no numeric/product fact changed. Model emitted122question records,
NOT122distinct proved errors. Two same-row no-conflict comments (s14-5/u14-5)
independently declined via existing ordinary QA resolve/KEEP, original/working
bytes unchanged; source139still in_review/120open/approvalNULL. No genuine
product ambiguity resolved by assumption. Human queue and source/no-course gate
visibly read back in IAB as ordinary methodologist; approval button disabled.
Actual customer original/metadata/course/all quizzes independently equal again
at08:15Z, production116/68fc unchanged. No customer/employee writes.

Owner chooses best resolution method: choose per-product confirmation, no blind
column priority. Grouped private review covers93navigation-linked product rows;
9unmapped remarks separated as an addressability limitation, never guessed. Raw
model remarks/journal retained. Source columnC is weight, not price; raw s7-6/7
price assertion corrected in supporting QA report, genuine description mismatch
retained. ENG-078 tracks residual false/duplicate/unbound question contract and
missing table-header scope; no claim of automatic resolution of these defects.
Full native course/all lessons/tests and protected production remain PENDING
verified source facts and semantic acceptance. Human data is now required; do
not force synthetic approval or rerun completed source parts to bypass it.
D/source-full-check-result.json, source-qa-readback.json, catalogue-human-review-by-product.md,
source-human-open-questions.md and two browser JPGs own exact private details.


## CHG-SOURCE-QUESTIONS118 PROPOSED2026-11-17 — ENG078 row-scoped review

Owner continues ENG074 pipeline. Prior CHG-SOURCE-CATALOG117/ENG078, actual
110/112/137 and source-row-context-proof reviewed BEFORE code changes. Current
character checker omits source table headers; global quote uniqueness rejects
row-local evidence and reviewer puts dismissed comments into human questions.
Proposed: existing independent reviewer receives literal row/header context from
existing lossless source_units inventory, emits explicit needs_human/dismissed
question dispositions and source_refs. Bind quotes/evidence within proved source
rows, not arbitrary nearest text or semantic regex. Confirmed author clues may
share a source question when they concern one issue; preserve independent peer
findings and all rejected decisions. No third critic or factual correction.
Table-question checkpoint policy changes; existing raw author requests stay byte
identical and replay through custody, so only affected reviewer calls may be fresh.
Old accepted question checkpoints are not relabeled under new policy; old source
approvals/history remain unchanged. First synthetic and saved-case0call controls,
then bounded Luna14 review before native refresh. Human product facts remain
unknown and no source approval/full course/production GO is inferred. CodeGraph
NOT_READY/runtime absent, bounded source fallback analysis->source_units/context
->existing reviewer->source question projection/custody tests. No global installs.

RUN-SOURCE118-BLOCK14-REVIEW-20261117 INTENT 2026-11-17T09:05:39.532115+00:00: LOCAL saved110 author reused, one fresh existing paid Luna6/HIGH review; literal global row IDs/headers, no answer labels/manual findings added, max1call/no retry/fallback, no DB/customer/source writes. Code/source/wire hashes in .release-evidence/furniture-source118review-20261117/luna-1-intent.json. Outcome PENDING.
CHG-SOURCE-QUESTIONS118 scope clarification2026-11-17: refreshed table-review checkpoints are incompatible, but an existing unapproved source currently cannot explicitly start the updated review without changing its selected parts. Add a narrow can_recheck capability for an in_review table whose last analyzed question_context_policy predates the current contract; start must preserve the exact verified preparation/pages and revision/idempotency guards. Existing approved revisions/prose/current-policy/running/unknown cases stay unchanged. UI uses the existing start route with explicit restart effect and disabled unsaved-input guard. This avoids dummy reselections/new documents or forensic DB event injection. It is preparation for DEV-only QA recheck, not authority to approve catalogue facts.
RUN-SOURCE118-BLOCK14-REVIEW-20261117 RESULT2026-11-17: one fresh paid Luna6/HIGH completed110.360s,33848IN/5869OUT; no unknown call/new fallback. Saved110 writer reused; old112 projected9records (including duplicates/false/unbound), new reviewer3real discrepancies all literal row-bound/0fallback. Root checked every new question and dropped old class against exact source: title/door attribute conflict and two shelf-count conflicts preserved; collection introduction, compartment-versus-door inference, partial-versus-total shelves, explicit denial and duplicate author clues no longer human questions. No truthful product value selected. E=.release-evidence/furniture-source118review-20261117/root-semantic-verdict.json. PASS_BOUNDED only, not full-file/native/course/prod. All19current writer requests independently matched original completed custody keys on unchanged Luna6/HIGH route,0newcalls; full updated native check can reuse them.
LOCAL118 naming is a private experiment/run ID; product VERSION stays0.11.117 while ENG074/078 DEV candidate117E is unaccepted. No118release/tag is created.

CHG-SOURCE-QUESTIONS118 LOCAL GREEN2026-11-17:8917API PASS/1skip,197files1807web PASS,83focused source/recovery,16source-review UI, Ruff1004/Mypy2174, TypeScript/scopedESLint/build PASS. One fresh actual-block review33848IN5869OUT110.36s,19exact writer custody proofs0newcalls. Same-model reasoning HIGH unchanged. Explicit stale-table refresh keeps verified selection, revision/idempotency and old history; never auto-refreshes approved/prose/current/unknown jobs or sources with human replacement/undone auto edits. Critical journey owns new regressions. DEV117E rollout/full-file review still PENDING;116production protected.

CHG-SOURCE-QUESTIONS118 PRE-NATIVE RECOVERY GAP2026-11-17: all19writer identities match, including TWO completed known invalid-JSON+corrected pairs. A new table checkpoint policy replays previously skipped authors; the single document-wide new-correction counter must not charge reading a known completed corrective receipt. Reproduce locally with real invoke_once custody before DEV, preserve one genuinely new format reissue and no retry for unknown/incomplete/mismatched receipts. Apply equally to managed and normal provider routes through the existing recovery helper; no new model critic or broader retry. Candidate6e0dd5f5 CI/build is superseded for native acceptance until this deterministic regression passes.

ENG-073/ENG-078 preserved-custody regression2026-11-17: actual saved writer blocks7/12 reproduced first-completed/second-rejected locally0calls/0writes; both now read successfully0calls/0writes without using the one NEW reissue.104focused tests PASS including real run_analysis normal+managed routes. Exact source/selection/policy/route/key/attempt/status/value/usage checked before cache-only correction read; unresolved intent/outcome never becomes a retry. Current6e0dd5f5 was NOT used to start source QA or accepted as coherent DEV; CI44056346261/build44057428505 success artifacts remain superseded. No remote worker/prod/customer changes.

CHG-SOURCE-QUESTIONS118 FINAL LOCAL2026-11-17:8920API PASS/1skip146.20s after native cached-correction change;104focused includes actual run_analysis managed+normal0provider calls.1807web/typecheck/lint/build from unchanged frontend delta remain green; Ruff1004/Mypy2174 PASS. Four model prompts identical to6e0dd5f5; saved-model bounded verdict unchanged, no additional inference. Actual prior replies7/12 replay2/2with0freshcalls/0writes/unused new reissue. Critical-journey regressions include this case. Candidate6e image not pulled/staged; sole VM worker still70e/prod116, new source run not started.

RUN-SOURCE118-BLOCK7-REVIEW-20261117 INTENT 2026-11-17T10:00:05.304555+00:00: LOCAL saved110 author reused, one fresh existing paid Luna6/HIGH review; literal global row IDs/headers, no answer labels/manual findings added, max1call/no retry/fallback, no DB/customer/source writes. Code/source/wire hashes in .release-evidence/furniture-source118review-20261117/luna-1-intent.json. Outcome PENDING.

CHG-SOURCE-QUESTIONS118 PRE-NATIVE QUOTE CONTRACT2026-11-17: second bounded local Luna6/HIGH block7 review86.609s25353IN4459OUT correctly removed two weight-as-price findings, preserved8real data conflicts, but joined5quotations with literal " ... "; four pairs are exact source fragments, one also shortens words in its second part. Exact row IDs are correct; current binding leaves5unbound plus2fallback duplicates. This is a mechanical quotation/address gap, not new wrong product facts. First14verdict remains3real/0unbound.
History checked before change: L99C/L102D/L103E preserve invalid ellipsis provenance; existing evidence_engine._constraint_quote_is_source_bound normalizes text and answers a semantic fact-specific boolean, so it is NOT reused to silently certify these source quotes. Do not invent an ellipsis/word-normalization rule or mark old quotes literal. Add one bounded address-only correction through the SAME existing owned independent_review transport only for nonliteral questions whose row refs are already known. Input only bad quote IDs/reported text and their frozen native rows; output only index/excerpt. Require new excerpt to be an exact substantial substring of BOTH the old reported quote and its selected native row. Keep all reasons/categories/dispositions/refs/peer findings frozen; preserve old quote and repair audit. No new semantic critic/source edit/factual choice or whole-file regeneration. Invalid/unknown repairs stay visible; no recursive content loop or retry of unknown outcome. One correction request per affected block, normal JSON recovery unchanged. Reproduce on saved block7/14, real native normal/managed transport and cold artifact before next DEV source start. fe8 image/CI remains superseded for native acceptance; no VM switch/source POST occurred.

RUN-SOURCE118-BLOCK7-QUOTE-ADDRESS-20261117 INTENT 2026-11-17T10:22:35.831839+00:00: LOCAL saved block7 review retained, one mechanical Luna6/HIGH quote-address repair within frozen rows; no answer labels/manual findings added, max1call/no retry/fallback, no DB/customer/source writes. Code/source/wire hashes in .release-evidence/furniture-source118review-20261117/luna-1-intent.json. Outcome PENDING.

CHG-SOURCE-QUESTIONS118 LOCAL RESULT2026-11-17: policy source-question-row-context-v2 explicitly invalidates v1 table-question checkpoints; writer policy v5/request bytes remain unchanged. One optional address-only formatter call serves bad excerpts through the existing owned independent_review route, not a new semantic critic. It cannot change reasons/categories/dispositions/refs/peers or source words; repaired quote must occur literally in both the reported excerpt and the frozen native row. Original quoted error and accepted/rejected repair indices persist. Normal+managed actual run_analysis three-request tests PASS before DEV.
Actual block7 repair11.141s14477IN391OUT corrected5addresses. Original175-char author clue0 is literal in4products; confirmation can link it once inside the already-open question's explicitly referenced native row. This does NOT allow dismissal of globally ambiguous clues; strict dismissal and another-product negatives remain. Linkage/count audit retained. Final saved replay block7=8real/0unbound/0fallback; block14=3real/0unbound. No truth value picked, source untouched. Source-entry labels derive literally from source_units first cell so short quotes still identify the product in the UI. No SKU-specific matching rule, semantic regex or automatic source edit.
Model run register: RUN-SOURCE118-BLOCK14-REVIEW, BLOCK7-REVIEW and BLOCK7-QUOTE-ADDRESS together3fresh paid Luna6/HIGH requests73678IN10719OUT208.110s, monetary cost UNKNOWN existing paid allocation. All further projections0newcalls. G=.release-evidence/furniture-source118review7-20261117/two-block-final-verdict.json; H=.release-evidence/furniture-source118review7-address-20261117. Native full-file/course/prod remain PENDING. Candidatefe8/CI44059303997/build44060801725 image4d6ebf8b verified but never pulled/switched; source139 untouched. Next candidate contains this fully replayed correction.

2026-11-17 ENG078 final validation: API8925PASS/1skip228.81s; Python quality1004/2174, frontend type/scopedlint/build PASS. Full frontend first run1807PASS/1FAIL in unchanged courseAssignmentsFlow token-refresh checkbox wait(1109ms). Focused rerun40/40PASS with unchanged assertions; cause of transient failure UNKNOWN, no assignments code or timeout weakened. A second full default frontend run without competing test/build jobs is required and pending. Do not count the failed run as1808PASS.
Model intent metadata correction: block7 intent's copied saved110 label is inaccurate; G/saved-projection.json binds actual block7 completed corrective author by exact custody key. Address run used H's own request file, not the copied E path label in the Markdown intent. Actual immutable request/body hashes,3receipts and sourceSHA00783869 are authoritative; none was resent or overwritten. Existing bad labels preserved plus this correction.
The remaining author clue after quote repair was NOT nonliteral: its175char literal appeared in4product rows. v2 confirmation may link it within the explicitly referenced row of a STILL OPEN human question; no question is dismissed. Strict dismissal remains globally anchored to the clue; another-product/global-duplicate dismissal regression passes. Clue linkage count and original disposition remain in checkpoint/audit. This is row navigation, not factual approval.

CHG-SOURCE-QUESTIONS118 FINAL FREEZE2026-11-17: API8925/1skip228.81s; full web repeat197files1808PASS163.74s after recorded transient assignment-wait failure; isolated40/40 and source UI17/17PASS, no timeout/assertion/assignment-code relaxation.109source/custody/native focused, Ruff1004/Mypy2174/types/scopedlint/build PASS. Two actual saved blocks with3fresh Luna6/HIGH calls ->11real questions/all exact row-bound/0fallback; source text and semantic finding fields preserved. This is bounded source QA, not full-file/course/production acceptance. Candidate117F next;6e/fe8 stayed unaccepted for native scope and were never switched into VM worker. E19writer custody proof remains valid under unchanged writer request policy5; table question/cache policy2 and quote task1 are explicit.

RUN-SOURCE117F-NATIVE-20261117 INTENT2026-11-17T11:23Z: exact14043f6dadeb72a8c0ad6323210fda98d975d87a/version117, CI44071274761/build44072485454 success, attested imagef583bddb9e3e832df8489ea8c5665a756e65dd74d0ae0cbdbc9c2fb4c15c55dd. Synthetic network-none995file image replay PASS0calls. DEV-only workerad8747f9 ready/old576584a6 retained; Renderdep-dbu3gurl550s739qut80 live, final provider reconciliation pending. Ordinary QA sourcead336 revision139/binary00783869/text2ba5e28a/manifestde7261ad/two selected parts; one existing start action only AFTER coherent DEV RELEASE_OK, no approval/source facts guessed. All19completed writer custody keys match; reuse known replies including both completed JSON corrections. Only new policy2 independent reviewer and optional bounded address-only responses may be fresh, Luna6/HIGH existing paid capacity only. Preserve raw replies/checkpoints and separate fresh/cache usage; do not retry unknown outcome. Full native source questions/course/prod acceptance PENDING. Evidence F=.release-evidence/furniture-source117f-20261117. Customer binary/document/course/quizzes reverified unchanged11:22Z; production116/68fc9109 unchanged.

CHG-SOURCE-QUESTIONS118 REFERENCE-CONSISTENCY PROPOSED2026-11-17T11:34Z: native117F block3 preserves an exact globally unique literal excerpt naming its true table row but supplies the neighbouring known row ID. Address correction selects a generic shared paragraph inside that wrong row; source_label becomes the neighbour and the retained author clue reappears as a fallback. Original question remains, but the duplicated confident navigation is NOT accepted. Earlier v2/another-product tests covered quoting an absent different-row sentence, not a shared paragraph in a conflicting known row. Freeze native run14043 while it completes; do not change its in-flight requests or discard good blocks. Before any new inference reproduce saved block3 and a generic two-row case locally. Proposed: canonical globally unique original literal span outranks a conflicting SINGLE known model row hint for OPEN questions; correct only its navigation, retain reported refs/repair audit and all semantic fields. Never infer from shared/fuzzy text, unknown IDs, multiple rows or dismissed findings. Separate projection/checkpoint version from unchanged model context wire v2 so completed author/reviewer responses replay without another review. No semantic filter, factual decision, extra critic or source edit. Files question_context.py/question_quotes.py/analysis.py plus real normal/managed and saved-case regressions. Full source/course/prod GO remains withheld; new factual questions still go to a person.

CHG-SOURCE-QUESTIONS118 REFERENCE-CONSISTENCY LOCAL2026-11-17: generic two-row shared-paragraph regression RED3calls/wrong-neighbour ->GREEN2calls/true-row/no fallback. Existing literal globally unique original excerpt now corrects only a conflicting SINGLE KNOWN row hint on needs_human findings; original reason/category/quote/decision/source are frozen, reported refs and unique_original_literal_v1 audit retained. Ambiguous/fuzzy/prose/multirow/unknown/dismissed hints are not guessed. Projection policy3 separates from unchanged model request policy2; actual saved native block3 author/reviewer request identities both EXACT, 0freshcalls/0writes, two real questions instead of three, correct labels00079302/00079303, no quote-address call. Application full unit8930PASS/1skip136.20s and quality1004/2174PASS; two additional actual run_analysis normal/managed reference cases pass in focused27PASS after the full suite, without runtime code changes. Previous1808web/type/lint/build apply to unchanged frontend. Source fallback: prepare_navigation NOT_READY/CodeGraph runtime missing; no installs/hooks/index borrowing. Native117F/14043 continues unchanged to collect all19completed replies; do not mistake this LOCAL reprojection for deployed repair or repeat inference for a navigation fix. Model language drift and residual unverified quoted findings require final source QA; no factual product decision/source approval/course/prod acceptance.

RUN-SOURCE-QUESTION-EDITOR-20261117 INTENT 2026-11-17T12:10:40.414981+00:00: one LOCAL blind global editorial verification of120 saved source remarks against complete original/source inventory, paid Luna6/HIGH unchanged, no answer labels or owner fact answers, max1call/no retry/fallback, maxoutput32768 existing supported ceiling. No source/course/DB writes, no runtime policy change. Exact immutable input/request hashes in .release-evidence/furniture-source-question-editor-20261117. Known classes are scope mismatch (part vs total), nonessential generic introduction and repeated findings across windows; no SKU-specific expected answer supplied. F14043 native29fresh completions/603420IN60376OUT finished; G44b literal-navigation fix remains a separate bounded candidate, not a semantic pass.

RUN-SOURCE117F-NATIVE-20261117 RESULT: ordinary full source139->234 in_review,121projected questions/11minimal cosmetic edits/approvalNULL, all19windows complete; 29NEW Luna6HIGH requests=19review+10quote-address,603420IN60376OUT, all known completed. Historical author/corrective receipt reads are not new expense; old invalid JSON usage remains UNKNOWN separately. Final result is NOT semantic GO: residual unbound/duplicate remarks, collection-vs-product scope and part-vs-total false concern found. All11automatic edits independently checked in context: punctuation, Со шкафом, plural endings and Светлоый->Светлый; no numeric/product truth edit. Immutable source and both-part manifest preserved; no course generation or customer writes. F/source-run-final.json/source-progress-1794917131266579800.json.
RUN-SOURCE117G-CACHE-ONLY-20261117 RESULT: full19-window reprojection on code44b7210166e5a1e94873093660f81bea25b505e3 uses48EXACTcompleted receipts (21author requests including2known JSON corrections,19reviews,8quote-address); 0freshcalls/0writes,3canonical reference rebindings,120questions/12unbound/14verification-required/11auto. No new format reissue, no source facts chosen. Runtime G44b rollout remains separate from source semantic acceptance; no ordinary G source recheck has been posted. F/full-custody-projection-v3{,-summary}.json.
RUN-SOURCE-QUESTION-EDITOR-20261117 RESULT: one LOCAL blind whole-source/question-set Luna6HIGH call,1,291,057message bytes,211472IN6657OUT124.906s, HTTP200/known result. No manual true/false labels or factual answers supplied.120ids complete:102keep/8dismiss/10duplicate. Root verified scope-class improvement (collection introduction, part vs whole); one duplicate crosses distinct native products00079335->00079330 and must be rejected. Mixed experiment NOT applied to DB/source/questions. Do not treat all model dedupe proposals as correct. All raw input/output/intents retained in .release-evidence/furniture-source-question-editor-20261117.
CHG-SOURCE-QUESTIONS118 SUBJECT-SCOPE PROPOSED2026-11-17T12:15Z: native full-F disproves bounded14review as a general semantic acceptance. Prior v2 literal/header context solves navigation but existing procedure-oriented reviewer still compares scopes incorrectly on some catalogue rows; a table prompt replacement also dropped the original-language clause after splitting the common prompt. Global experiment demonstrates that the SAME Luna can perform the editor's domain/scope reasoning, but full-source extra finalization adds context/provider constraints and fallible dedupe. Do NOT add that new permanent critic or silently apply its merges. Instead transfer the general subject/property/scope, compatible-part/total, omission-not-negation, collection-introduction versus explicit product fact and original-language requirements into the EXISTING independent table reviewer. Preserve author policy5/request bytes, good source/lessons, original custody, reference projection and human-owned product facts. New model request policy3/projection4 must explicitly invalidate old table reviewer checkpoints; raw19authors and known JSON corrections remain reusable. First test saved native blocks14 and18 through Luna6HIGH with no factual hints; compare all real retained issues and false concerns, then decide whether full DEV recheck is justified. No new semantic regex, SKU-specific rule, third critic, source edit, plan/billing/DeepSeek or production action. Files question_context.py/analysis.py and actual native seam tests; final full source/course/prod acceptance still pending.

RUN-SOURCE-SUBJECT-SCOPE-14-20261117 INTENT 2026-11-17T12:21:32.887587+00:00: one LOCAL existing-reviewer subject/property/scope verification on saved block14 author, paid Luna6/HIGH unchanged, no answer labels or owner fact answers, max1call/no retry/fallback, maxoutput32768 existing supported ceiling. No source/course/DB writes. Original writer/proposal bytes remain exact, requestpolicy3/projection4 LOCAL candidate. Exact inputs and body hashes in .release-evidence/furniture-source-subject-scope-14-20261117.

RUN-SOURCE-SUBJECT-SCOPE-18-20261117 INTENT 2026-11-17T12:24:49.747100+00:00: one LOCAL existing-reviewer subject/property/scope verification on saved block18 author, paid Luna6/HIGH unchanged, no answer labels or owner fact answers, max1call/no retry/fallback, maxoutput16384 matching the existing native route. No source/course/DB writes. Original writer/proposal bytes remain exact, requestpolicy3/projection4 LOCAL candidate. Exact inputs and body hashes in .release-evidence/furniture-source-subject-scope-18-20261117.

CHG-SOURCE-QUESTIONS118 LITERAL-SIZE PROPOSED2026-11-17: new LOCAL subject-scope14 reviewer removed the generic introduction and retained3real conflicts, but returned excerpts2013/3311/3492chars. Exact diagnostic disproved an initial visual assumption: q0 is nonliteral (omits a middle clause); q1 is an exact original row; q2 is exact globally but has the neighbouring row ID (already solved by G canonical-literal override). All3 hit preferred2k validation BEFORE binding/format repair, causing an unnecessary full semantic reissue. Reproduced on exact saved reply0calls; immediate schema failure is string_too_long. Separate presentation preference from finite36k internal quotation safety bound, retain STRICT literal coordinates/row/ownership checks and visible unverified handling for fabricated/wrong-scope quotes. q0 still needs the existing single bounded address-only model call; never relabel it as literal. No truncation, semantic weakening, source edit or new critic. Test real analyzer for no extra model request on a long literal quote and continued flagging of long fabricated evidence. Existing requested2k/response byte bounds/address repair remain. Not permission for unbounded responses or factual approval. Trial14 used32768output ceiling from the large-query experiment; actual6291output tokens are below native16384, but this is NOT a controlled proof that ceiling has no effect. Trial18 used native16384 BEFORE request and returned0questions18002IN360OUT10.266s. HIGH unchanged in both; no repeat of either completion. E14/quote-diagnostic.json and F/literal-quote-length-red.json preserve exact scope.

RUN-SOURCE-SUBJECT-SCOPE-14-ADDRESS-20261117 INTENT 2026-11-17T12:34:13.800383+00:00: one LOCAL existing bounded quotation-address request for nonliteral quotation0 only; saved14 semantic findings/reasons/refs/peers and original frozen, no owner fact labels or manual correction text. Paid Luna6/HIGH/native16384 ceiling, max1call/no retry/fallback, no source/course/DB writes. Exact request and hashes in .release-evidence/furniture-source-subject-scope-14-address-20261117.

CHG-SOURCE-QUESTIONS118 SUBJECT-SCOPE LOCAL GREEN2026-11-17: existing independent reviewer now compares the same object/property/scope, distinguishes component from total and generic collection introduction from an explicit universal/product-specific assertion, treats absence as non-negation, and restores original-language reasons. No global extra critic or model dedupe stage added. Requestpolicy3/projection4 explicitly invalidates old table reviews; all19original author custody keys INCLUDING2known completed JSON corrections and the entire prose model contract match44b exactly0newcalls. Current deployed DEV remains G44b; no H native start/production change.
Saved actual14 under new role kept3genuine conflicts and dismissed the generic introduction; actual18 (native16384 ceiling) returned0false part/whole questions18002IN360OUT10.266s.14first response had2013/3311/3492char excerpts:2literal/1nonliteral, one wrong known row hint. Finite36k candidate quote bound replaces preferred2k rejection; requested short quotes and response byte caps unchanged. G canonical override repairs wrong native hint; existing address formatter fixed ONLY nonliteral quotation0 in8.703s11254IN130OUT, all semantic fields/peers/source frozen. Final14projection3real/all bound/0fallback,18empty, no source facts chosen. Three paid Luna6HIGH calls63327IN6781OUT138.797s; all further replays0calls. Trial14semantic ceiling32768 differs from native16384 (actual6291output); not a controlled proof about that ceiling. No repeat semantic request to correct its citations.
Final LOCAL full8936API/1skip130.76s,31focused incl normal+managed real run_analysis long-literal no-reissue and fabricated-evidence-visible cases, quality1004/2174PASS. Frontend unchanged from197files1808PASS/type/lint/build. Safety: long fabricated or wrong-scope quotation still unverified, not accepted automatically; raw refs/quotes/audit retained. H=.release-evidence/furniture-source117h-20261117/local-validation.json/author-contract-transfer.json. Full native H source/course/production acceptance pending. Real product facts remain human-owned; do not blanket approve the catalogue.


RUN-SOURCE117H-NATIVE-20261117 INTENT 2026-11-17T13:32:30.850798+00:00:
coherent DEV42d587ce34d38fab073749e4c20cba958a9308b2/version117 RELEASE_OK;
CI44087095015/build44088165646/imagee540e361959fe31d2ead91aef1fed067d05860584e8becacbeaa2337e05d57c4.
Renderdep-dbu5d53l550s73a06kn0/Verceldpl_483PTDzqsuFZhRLhtsCxorcfBvnA/
sole0d8b4273worker exactH, oldG rollback retained; no plan/schema change.
Ordinary QA sourcead336f44/revision234, binary00783869/text2ba5e28a/
two selected parts and manifestde7261ad preserved. One existing start only;
reuse all19author completions and both known JSON corrections. New table
requestpolicy3/projection4 independent role only, optional existing quote-address
repair; Luna6/HIGH/native16384 output unchanged, existing paid capacity only.
No expected true/false labels, product answers or manual source repair supplied.
No retry unknown inference/dispatch, no approval/column priority/customer writes.
Record fresh versus cached stages and inspect full resulting human queue/UI;
source-only result is not full-course/production acceptance. H private receipts.


CHG-SOURCE-QUESTIONS118 EXPLICIT-REFERENCE-TEXT PROPOSED 2026-11-17T13:43:51.046796+00:00:
H native block1 retained6semantic findings but3known row hints point to neighbours:
reasons name00079199/00079284/00079280, reportedS63/S56/S61 instead ofS64/S57/S63.
One v1 quote-address call cannot repair generic repeated excerpts inside the
wrong row; unresolved author clues remain visible duplicates, not silently lost.
Actual context.request references contain only id/start/end/kind for EVERY
fully contained row. Literal id->text association is supplied ONLY for rows cut
by a character window. This is a confirmed contract gap; its causal contribution
to model row errors needs a blind saved-block comparison, not an assumption.
Prior G unique-original-literal binding and H subject-scope/longquote controls
remain useful and retained. Do not add a semantic regex, parse product numbers
out of reasons, weaken evidence, or add another critic. Proposed systemic input
fix: put exact complete_original_context on EVERY referenced unit, not only cut
rows; preserve original text/header/coordinates, same existing reviewer/roles,
authorpolicy5/prose/provider/reasoning, all known completions and unknown fences.
Requestpolicy4/projection5 must version new table request bytes; known H source
continues unchanged to collect replies. First0-call association regression and
full contract transfer, then one actual block1 blind review on paid Luna6 HIGH
native16384 with no expected rows/answers. No factual source edits/approval or
customer writes. Do not repeat a whole-file review unless bounded evidence
justifies it. Files question_context.py, table/native-route regression tests.


CHG-SOURCE-QUESTIONS118 EXPLICIT-REFERENCE-TEXT LOCAL TECHNICAL GREEN 2026-11-17T13:58:23.469985+00:00:
RED before fix: one whole-row source test fails KeyError complete_original_context.
GREEN:32focused including actual normal+managed run_analysis transport capture;
full8937API/1skip/7warnings142.93s, quality1004/2174. Only context.request now
pairs EVERY ID with exact unit.text; requestpolicy4/projection5. Across actual19
windows328reference associations,292new complete-row texts; all literal original
spans/IDs/order/headers/offsets preserved. Entire analysis.py including writer,
reviewer roles, prose and source grammar rules is byte-exact H42d. H exact19author
custody transfer remains applicable. Critical journey includes the new input gate.
No semantic regex, guessed product priority, new critic/provider/reasoning/billing
or source/customer edit. Native H42d continues; this local delta is NOT deployed.
One blind saved block1 review is prepared but NOT submitted: existing single-slot
Luna runner is busy with native source, so no duplicate/concurrent inference.
CodeGraph preflight NOT_READY runtime missing; bounded source fallback only,
no installation/hooks/foreign index. Evidence I=.release-evidence/furniture-source117i-20261117
and .release-evidence/furniture-source-reference-text-1-20261117. Full source/course
and production gates remain OPEN; literal input correctness is not semantic GO.

RUN-SOURCE-REFERENCE-TEXT-1-20261117 INTENT 2026-11-17T14:16:31.464755+00:00: one LOCAL existing-reviewer explicit id-to-full-row association verification on saved block1 author, paid Luna6/HIGH unchanged, no answer labels or owner fact answers, max1call/no retry/fallback, maxoutput16384 matching the existing native route. No source/course/DB writes. Original writer/proposal bytes remain exact, requestpolicy4/projection5 LOCAL candidate. Exact inputs and body hashes in .release-evidence/furniture-source-reference-text-1-20261117.


CHG-SOURCE-QUESTIONS118 REFERENCE-TEXT PILOT RESULT2026-11-17T14:17Z:
one blind paid Luna6HIGH/native16384 LOCAL saved block1 call47.64s31796IN2192OUT.
All6reported questions now use correct source IDs S55/S64/S57/S54 (the three
wrong-reference examples are fixed), no source/customer writes. It also omits
two genuine extra findings previously found natively (00079280dimensions and
boundary00079292description). Therefore NOT full-block semantic GO; do NOT
replace successful prior findings with a fresh model response merely because
its addresses are cleaner. No repeat of this pilot or fabricated missing answers.
Exact context draft preserved in I/context-reference-draft.patch with file hashes;
runtime/source tests/critical-journey delta reversed ONLY through that exact own
patch, no unrelated work reset. This is deferred, not lost or deployed.
Immediate recovery candidate retains H table policy3/projection4 and all H
completed authors/reviews. Next contract work must preserve prior findings until
explicitly verified/dismissed, using the existing reviewer rather than a new
critic or SKU-specific validator. Current infrastructure failure ENG079 is
independent: continuation history SELECT lost DB connection outside main catch.

CHG-SOURCE-CONTINUATION117I PROPOSED
## ENG-079 — source continuation database disconnect leaves an inert running review

- Date:2026-11-17T14:27:33.864770+00:00, OPEN. NativeH42d full furniture review
 235->295 stored13of19blocks and18NEW complete Luna6HIGH responses. All18intents
 have matching completed receipts, no unknown inference. Worker0d8b running/
 restarts0/active0; source still reports running. No source/customer fact changes.
- Runtime traceback proves run_analysis:1019 -> continue_later:744 ->
 continuation.handoff:83 -> history:56 SELECT -> DBAPIError/asyncpg
 ConnectionDoesNotExistError. This is a DB disconnect during continuation read,
 not model503 or capacity. Cause of the underlying network disconnect UNKNOWN.
- Confirmed code defect: BeforePostDeferred handler calls continue_later OUTSIDE
 the main failure catch; a DB failure escapes without persisting a source failure.
 Existing20min stale guard holds all interrupted claims as unknown, even when a
 complete turn checkpoint proves no unsettled request. Do not weaken unknown
 intent/visual/lease/tenant/actor/source/selection gates or manually forge events.
- Proposed bounded correction: one fresh-session retry for invalidated DB
 connection during handoff, reconcile any already committed exact successor
 before a new write/dispatch. Catch exhausted deferred-handoff failures through
 ordinary failure persistence with phase/cause class. Add ordinary revision-
 guarded start capability for stale owned nonvisual terminal-turn checkpoints
 only when every request intent is strictly terminal; preserve exact continuation
 lineage/binding and all completed parts. No model retry or source approval.
- First synthetic DB-disconnect/lost-commit/unknown-claim RED/GREEN and actual
 normal+managed run_analysis failure-persistence tests, then saved actual295
 zero-call recovery proof. Recovery release keeps H model/quote policy unchanged
 so13stored blocks and all authors can resume without regenerated parts. The
 explicit-reference context experiment remains preserved, NOT deployed or GO.
- Private H/worker-frames117-executed.json and source-progress-1794924639130887900.json;
 I=.release-evidence/furniture-source117i-20261117. Full source/course/prod pending.


CHG-SOURCE-CONTINUATION117I LOCAL GREEN2026-11-17: handoff retries only ONE
invalidated-connection transaction in a fresh session, first reconciling an
already committed exact successor; no duplicate queue/model request. Exhausted
deferred handoff failure now persists code source_review_continuation_failed,
phase continuation_handoff and cause_class instead of leaving an inert running
state. Ordinary start resumes ONLY the same actor's stale20min terminal-turn
checkpoint, all text request intents strictly complete, verified original and
exact nonvisual selected manifest; unknown/corrupt/orphan/live/foreign/visual
receipts stay held. Same revision/request idempotency and continuation lineage.
Actual H295 zero-call/zero-write SELECT-only proof PASS with lms_app/FORCE RLS.
Two synthetic lost-read/lost-commit RED -> GREEN;65focused incl actual normal+
managed failure persistence; full8952API/1skip146.25s/quality1004-2174 PASS.
Analyze/blocks and all model roles/policies/quotes/custody byte/AST exact H;
all19author and13complete table blocks remain reusable, no fresh inference for
this fix. H native partial18fresh responses384133IN41263OUT/13blocks, NOT full
source/course acceptance. Underlying network disconnect cause UNKNOWN.
Input-context pilot47.64s31796IN2192OUT improved refs but omitted two prior
genuine findings, NOT GO; exact own patch/reply retained outside recovery package.
Do not silently replace good prior findings or repeat that pilot. No source/
customer facts, production116, provider/plan/reasoning/limits/schema/local Docker
changes. Native DEV recovery/full source/UI and all course/prod gates pending.
Evidence I=.release-evidence/furniture-source117i-20261117; ENG079.


RUN-SOURCE117I-RESTORE295-20261117 INTENT: exact0655d790b2565c58bb22d22881dbe45f58c1b28f/
117 RELEASE_OK; CI44106279564/build44108225262, image4ea8b119f70519edb32abeb62ff285839da2279dab42c1b4d922c9f9a03c0fa2,
sole27fffd87worker/env185edf20, Renderdep-dbu6q449v7es73dj0slg/Verceldpl_AHEjc4ZAe8c36aSBp9CfYSdKx9PM.
Cold996files/synthetic DB reconnect+unknown fence+saved JSON/quote tests PASS0calls;
H0d8b warmstopped exit0 retained, protected production unchanged; disk6,620,946,432
bytes, no cleanup. API preflight transient SSLEOF was GET-only before intent;
one known deploy POST, no mutation retry. Ordinary QA UI resumes exact295 once,
same source/both selected parts/actor, preserved H semantic policy3/projection4.
All19authors/13processed blocks/18completed model responses reusable; remaining6
reviews only plus necessary existing address calls, paid Luna6HIGH unchanged.
No source truth decision/approval/client change, no unknown request reissued.
Native UI recovery/full source/course/prod acceptance still PENDING.

CHG-SOURCE-IO117J PROPOSED

## ENG-080 — source-review polling and claim checks repeatedly fetch the full payload archive

- Date:2026-11-17T15:35:17.608454+00:00, OPEN. Recovery I0655 DEV RELEASE_OK;
  ordinary UI start created exact continuation296 for295, no selection/source fact
  changed. Worker admission fails at analysis652->service.history57 SELECT with
  DBAPIError/ConnectionDoesNotExistError BEFORE claim/provider call. Active0,
  queued296 retained,0new model requests. Underlying TCP failure cause UNKNOWN.
- Confirmed amplification:295event snapshot payload30,374,809bytes, including
 21,938,773bytes in19queued copies of the same prepared source. Source page
 setInterval4500 calls FULL load, including while a preceding request is pending;
 each API load calls full history. save_block/verify_claim/final persistence also
 load full history only to inspect its last event. This is deterministic I/O
 amplification, not a new semantic validation or a reason to repeat inference.
- Previous work: ENG079 correctly handles handoff disconnect/stale known-turn
 recovery, but not the bulk initial SELECT. No previous bounded history-reader/
 lightweight source-page polling fix found in change journal. Preserve all I
 recovery protections, H model contracts and13completed blocks/18responses.
- Proposed systemic correction: streamed bounded history read (same ordered SQL
 statement/MVCC result, all payload bytes preserved); current-event metadata-only
 reader for ownership/checkpoints/final append; existing bulk status endpoint
 for nonoverlapping UI polling, full snapshot only initially/after command/at
 terminal status. Runtime batch parameter through existing runtime_settings
 catalog/history, no new env/table. Keep tenant/source/revision/session/abort and
 unknown-inference fences. No archive deletion, source truncation or model-role
 change. Completed work must replay, not regenerate.
- BEFORE code/deploy: actual current I worker READ ONLY lms_app/FORCE RLS stream8
 reads all295events in12.681s; complete canonical content hash matches local
 immutable30MBsnapshot.0DB/model/customer writes. Heavy source page navigated
 away and local full-view monitor stopped intentionally; queued296 unchanged.
- Next: local query-volume/no-overlap/terminal-refresh regressions, full suites,
 exact J DEV rollout, redispatch existing296 only after no-active/no-new-claim
 proof. Never create a new source job or redo13completed parts. Full source,
 actual full course and production117 NOT GO. J/history-stream117b-executed.json.

CHG-SOURCE-IO117J proposal refinement BEFORE final runtime edit: full LOCAL
suite caught frozen SQL/runtime catalog equality (2fail/8954pass/1skip). The
cursor fetch size is a transport implementation quantum, not an operator-facing
source policy or result limit. Keep a fixed eight-row cursor batch; no new
runtime knob is needed for correctness or acceptance. Withdraw the proposed
catalog key instead of exposing an unbacked DB setting or changing frozen old
migrations. Existing runtime_settings/history mechanism remains mandatory for
actual configurable policies. No schema/operator configuration/API policy change.
All rows and complete payloads retained; streaming close/fidelity/head/poll
regressions remain mandatory. Original failed full-suite log preserved in J.


CHG-SOURCE-IO117J LOCAL PASS 2026-11-17T15:50:56.596290+00:00: service.history streams a single
ordered SQL/MVCC result in eight-row transport fetches; no partial return after
disconnect, all payloads/receipts retained, cursor always closed. Worker
save_block/verify_claim/final append select latest id/sequence/kind/claim string
only, preserving document locks/source hash/single-claim ownership. Normal and
managed native replay regression now proves one archive read instead of nine.
Frontend uses existing metadata-only status endpoint, at most one in-flight
poll, full result only initially/after explicit command/once at terminal state.
Aborts/version/session/tenant/pinned approval guards tested; no polling POST.
Full8956API/1skip,1814web/197files,types/lint/build69/69 and quality PASS. Original
red cases and first2failed catalog-contract tests retained in private J; unneeded
catalog knob withdrawn BEFORE release, no schema or operator config change.
All model roles/analyze/blocks/request bytes/custody/recovery exact I0655;
13complete blocks/all authors/18known replies reusable,0fresh patch inference.
DEV I0655 coherent, original continuation296 queued after admission DB failure,
not claimed. Actual I VM read-only stream295/30MB matched immutable local SHA
in12.681s; this proves transport fidelity, not underlying network root cause.
Next: exact J CI/image/DEV; same existing296 delivery only after idle/no-new-claim
readback. No new source selection, generation, fact guesses, customer writes,
production117, provider/billing/reasoning/limits/local Docker changes.


CHG-SOURCE-IO117J CI packaging correction 2026-11-17T15:57:13.171059+00:00:
55f57a18 CI44119197921 failed required_test_selector_missing because root added
a bare file selector where the existing critical-journey contract requires
file::function.8956API/1814web remain valid but did not cover that manifest
consumer. Build helper stopped at CI_FAILED_NO_DISPATCH, no image dispatch,
DEV deploy or model call. Replaced the single bare selector with all three
explicit test functions; no runtime/model/source/schema change. Local exact
CI syntax/safety48PASS; full emitted139selector journey also PASS (parameterized
cases counted in private log). Keep55f failed receipts; J2 child is the corrected
release candidate. Before future manifest pushes run its loader/safety suite
and emitted local journey, not only apps/api/tests/unit.


RUN-SOURCE117J2-CONTINUE296-20261117 INTENT 2026-11-17T16:14:37.637084+00:00: coherent DEV117J2 exactc2d985aa,
CI44120223671/build44121726460 PASS; image8909d157,soleworker185b9be8,
env3cfa7a39,Renderdep-dbu7o05ckfvc73bbnso0,
Verceldpl_4B1BzKCiJW8qztmEQUrnP8qDCNCU,controller RELEASE_OK. Rollback I27ff
warmstopped/exit0 retained, protected production8 fingerprint unchanged. No
cleanup needed (free6,589,214,720bytes), no schema/provider/billing changes.
Actual DEPLOYED service.history prefix295 all30MB matched immutable SHA in
75.379s; latest_event metadata head296queued, lms_app/FORCE RLS/READ ONLY,
0DB/model/customer writes. Archive transfer remains slow/variable (old raw stream
12.681s), not claimed a resolved network root cause. Removed repeated fetches.
Next ordinary visible Continue ONCE dispatches existing296, not a new queue or
source check. Same original/manifest/both selected parts;13completed blocks and
18known-complete responses must replay. Only remaining6reviews/necessary
existing literal-quote formatting on already-paid Luna6 HIGH; no DeepSeek.
Full source/course/all lessons/tests and production117 are NOT accepted yet.
Keep failed55f CI/oldI admission failure and all successful source work.


RUN-SOURCE117J2-CONTINUE296 control transport reconciliation 2026-11-17T16:26:29.925971+00:00:
Visible Continue and its existing same-body Check-save received no confirmed
browser response; actual head stays296queued,0claims/0new inference. Exact UI
Network.requestWillBeSent command captured without auth headers: start/expected
296/request4c5dfe61-72f7-4cd7-ac6c-5deb915999a7. Browser navigated to Documents,
cancelling local pending request; server outcome still reconciled through DB.
Canonical process-only VM TLS path reads same API c2d/ordinary QA/status in5.609s.
Saved295 read_state0.312s/review_view0.031s locally: lifecycle CPU not reproduced
as cause. Own DEV DB wait projection shows one old idle-in-transaction session,
no active blocker/claim; no session terminated. No network root cause asserted.
Offline actual295+296 payload/lineage proof: apply_command dispatches EXACT
existing dc150c5f event with0add_event/0flush/0model calls; APIrevision guard and
worker single-claim retained. Next one canonical TLS delivery reuses EXACT
observed UUID/body, not a new source job or provider retry; on unknown only
readback, never repost. All13saved review blocks/18completed requests and both
selected parts preserved. HTTP control timeout180 is private probe-only, not an
application/model limit change. No global network/security/provider/billing,
customer facts/course/production writes. Source UI stale queued continuation
may require explicit snapshot refresh after claim; full live flow remains open.


## ENG-081 — lost pre-claim connection leaves an orphan QA document row lock

- 2026-11-17T16:37:36.342421+00:00, confirmed operational blocker, recurrence guard
  still OPEN. Source control POST hangs at router.change_review68 ->
  owned_document50 SELECT FOR UPDATE, not at model/semantic review. Render logs
  DBAPIError; Render/canonical DEV DSN role/host/port/database/user all match.
- Exact source QA ad336f44 / tenant a7a2c055 row xmax101756 matches only backend
  PID2494588, lms_app, backendstart15:10:30.294340Z, xactstart15:12:04.719426Z,
  idle-in-transaction ClientRead, final ordered editorial-history SELECT, no
  RowExclusive or DDL relation lock. This matches old I pre-claim admission
  failure after queue296. Old I worker27ff is warmstopped/exit0; no297claim or
  new provider intent exists. Product/customer/source/employee data untouched.
- Confirmed-PID-only canonical precedent: course_uncertainty_dev_concurrency_gate
  terminate_lingering_test_sessions. Operational recovery executes as same
  non-super/non-bypass lms_app. Single guarded pg_terminate_backend verifies
  PID/start/xid/query hash/state/own tenant+doc row/no write or DDL locks in the
  mutation statement. Exact backend closed16:36:36Z, absent on independent read;
 0businesswrites/0modelcalls/0other sessions closed. No broad query/schema kill,
  role, DB global setting, provider, billing, customer or production mutation.
- Read-only postproof: old source xmax has no live backend, source296 still
  queued. Prior HTTP commands ended unconfirmed/RemoteDisconnected with no claim;
  their source/custody state is preserved. Next one redelivery uses captured
  EXACT UUID4c5dfe61 and expected296 through existing TLS route; not a new job,
  selection or unknown inference retry.13completed blocks/18known replies replay.
- Before further code: add regression and a bounded source-transaction lifetime/
  lock-wait policy that leaves model work outside transactions and does not
  weaken ownership/recovery. J2 archive/read and local lifecycle replay alone
  did not detect an old server-side row lock; full acceptance needs lock-state
  negative case. No prompt/critic/model change justified by this infrastructure
  fault. Underlying initial TCP loss cause remains UNKNOWN.
Evidence J2/source-row-lock*,render-diagnostic*,orphan-lock-release*; all saved
network/CI failures retained. Full source/course/production117 NOT accepted.


CHG-SOURCE-LOCK117K PROPOSED 2026-11-17T16:44:41.737246+00:00, ENG081:
Operational orphan2494588 closed with exact PID/backend/xid/source-row/no-DML
guards. Same queued296 accepted HTTP200 in10.329s; no new source event/selection.
Current J2 native claim297 progresses through remaining source reviews on Luna6
HIGH, all13completed blocks/cached authors retained. DO NOT restart its worker or
repeat an in-flight model request while preparing this local correction.
Previous ENG079 reconnect/custody and ENG080 streaming/head/status fixes remain
exact and active. They do not bound a server-side transaction whose client is
lost after SELECT FOR UPDATE. Existing source transactions never contain model
inference; a fixed maximum60s of IDLE while holding a source row lock is a
transport safety invariant, not a generation or operator policy knob. Add
SET LOCAL idle_in_transaction_session_timeout='60s' before ONLY lock=True
owned_document; resets on commit/rollback, no global DB config/env/migration/
rights/provider/model change. No timeout on active model work.
Regress real owned_document ordering; actual PostgreSQL two-session advisory
lease proves idle-orphan release and LOCAL reset without touching any business
table. Test accelerates only its own LOCAL timeout to1s after verifying actual
60000ms guard. Canonical Supabase DEV through approved loader/PowerShell pytest
wrapper, no local Docker or new resource. CI checks the same database regression.
Also poll lightweight status for a safe interrupted continuation, treating its
same interrupted state as waiting (no repeated full snapshot) and hiding stale
Continue after a real running claim. No polling POST or new semantic critic.
All model contracts/source originals/selected parts/custody/claim checks and
source facts stay unchanged. Production117/full course acceptance still OPEN.


CHG-SOURCE-LOCK117K LOCAL PASS 2026-11-17T17:09:40.535892+00:00: fixed source-row-lock idle guard
SET LOCAL60s before lock=True; no model inside these transactions, no global
setting/env/catalog/schema/right change. Local8958API/1skip/1815web/197files,
types/lint/build69/69/quality1004-2174, CI safety48/critical659PASS. Combined
unit/integration collection8PASS/1expected no-DSN skip; unique unit file basename
prevents CI import collision. Native PG guard integration on canonical DEV
lms_app/non-bypass PASS: verifies60000ms setting, LOCAL reset, server releases
abandoned advisory lease; no business table/model writes. First fixture attempt
failed teardown on deliberately dead socket, preserved; r2 explicitly invalidates
dead test connection, warms both sockets and uses3s test-only timeout. Runtime
guard60 unchanged. Two stale expected-one-DB-test checks caught LOCALLY before
push; contract now strictly lists both DB gates. No weakened test or source gate.
Frontend safe interrupted continuation uses lightweight polling; no repeated
archive or command, stale Continue hidden after observed running claim.
All model/analyze/blocks/custody/roles/quotation policies exact J2; no source
re-generation needed for this guard. J2 resumed296->321 FULL19blocks;13saved
blocks reused,7fresh known replies170472IN17331OUT,6new blocks/1literal formatter,
0unsettled. H+J2 review-policy run totals25fresh known replies554605IN58594OUT;
not47new calls (native total also includes cached/legacy unknown-usage receipts).
321in_review/116open/11cosmetic, original/both parts intact, approvalNULL.
Still17unbound/23verification-required source questions: not all116 are proved
distinct factual errors; do NOT dump those model address defects onto a human
as confirmed facts or choose catalogue values. Full course/production117 NOT GO.
Live ordinary QA UI auto-refreshed to321; observed status-only GET55 / one terminal
full snapshot /0POST/0HTTPerrors. Screenshot J2/source-reviewed321.jpg. Production
Plus original/document/course/quizzes and116 runtime independently unchanged at
17:07Z. Employee outcome tables not separately freshly hashed; no writes to them.
Next: exact K CI/image/DEV only once idle, real app lock-guard readback without
inference; remaining address issues investigated on retained answers, preserving
good findings and no new critic. Human confirms only actual source ambiguities.


CHG-SOURCE-ADDRESS117L EXPERIMENT PROPOSED 2026-11-17T17:30:53.321672+00:00:
Prior CHG-SOURCE-QUESTIONS118/G/H unique-literal binding and explicit-reference-text
pilot are retained. Kfc78 guard/IO does not change any model contract. Native321
is exactly replayable from47known receipts with ZERO new model requests.17unbound
questions remain; five reported labels disagree with a literal object named in
reason. Old quote formatter v1 is constrained to both reported paraphrase and
reported row; when either is wrong it cannot repair the navigation. A deterministic
SKU parser is explicitly NOT proposed: prior journal prohibits semantic regexes,
zero-padding and choosing product facts. Full-text semantic-review pilot omitted
good findings, so DO NOT rerun or replace the semantic review.
Bounded experiment: reuse one saved block's author/reviewer findings unchanged;
give an address-only locator the original native rows, finding reasons and reported
quotes. It may return only existing row IDs and exact original quotes; no removal,
new finding, dismissal, factual edit or human answer. Preserve every input finding,
raw reply and failed/ambiguous address. Validate native-row ownership, literal
substring and independent same-object readback; exact quote alone is not semantic
approval. One already-paid Luna6/HIGH request max,0retry/fallback; unknown stops.
First extract and compare saved payloads locally with0network; no runtime code,
policy,source/DB/course or customer write. Krelease staysfc78. Only integrate if
same-object quality and preservation improve; otherwise record NOT GO. Private
experiment furniture-source-literal-address-1-20261117; prior E1/Q rejected
experiments remain untouched.

RUN-SOURCE-ADDRESS-1-20261117 INTENT 2026-11-17T17:33:19.046964+00:00: one LOCAL existing address-formatter contract experiment on six saved block1 findings, paid Luna6/HIGH unchanged, no answer labels or owner fact answers, max1call/no retry/fallback, maxoutput16384 matching the existing native route. No source/course/DB writes. No runtime policy/code changes. No finding removal or new semantic verdict. Exact inputs and wire hashes in .release-evidence/furniture-source-literal-address-1-20261117.

CHG-SOURCE-ADDRESS117L EXPERIMENT RESULT 2026-11-17T17:36:25.350413+00:00: one paid
Luna6 HIGH known reply in23.969s,21252IN/977OUT,
0DB/source/customer writes. Six of six existing findings located to literal
same-object original rows; three wrong neighbour refs corrected(S63->S64,
S56->S57,S61->S63), three good refs retained. All six findings/reasons intact;
not a new semantic verdict or factual answer. Original v1 required intersection
with wrong reported quote/ref; v2 original-only address task removes that false
constraint without repeating author/reviewer. Supporting evidence private address-1.

CHG-SOURCE-ADDRESS117L IMPLEMENTATION PROPOSED 2026-11-17T17:36:25.350413+00:00:
Use the EXISTING optional formatter stage, version its task to v2. Trigger only
when current literal binding fails, as before; include all existing findings and
native rows from that block so a wrong reference is repairable. Finding reasons
are untrusted context, not instructions. Output only question_index, source_refs,
literal excerpt; no new findings/dismissals/facts/rewritten reasons. Preserve every
omitted/rejected finding and raw quote/ref audit. A valid unique-global original
quote wins over model reassignment; keep good bound quote if row unchanged.
Unknown/duplicate index, foreign/missing/duplicate refs, fabricated/cross-row quote
or attempted semantic extra fields rejected. No new critic/prompt for author or
reviewer. Version only question projection; model-facing main REQUEST3 and
analysispolicy5 stay unchanged so completed author/reviewer receipts replay.
Tests include original wrong-hint cases, preserved good peer, fabricated/cross-row
quotes, omitted results, custody/native normal+managed transport. Replay all19
saved blocks before DEV; fresh formatter requests require exact intent/no unknown
retry and same Luna6/HIGH, NEVER repeat author/reviewer/course. Source facts and
human acceptance remain unresolved; no course or production117 approval.

CHG-SOURCE-LOCK117K DEV PASS 2026-11-17T17:41:23.884134+00:00: exact fc78bee95849c035245e44ce880c832f2676ec8e,
CI44133951479/build44135931545 SUCCESS. Artifact download first503 Azure egress;
idempotent read-only retry succeeded, no new build/plan/resource. GH attestation
verified image948fbb09b961ea6f7a574c73be34e9356f77a562ec459c6096b1e2b6a5f9da8c.
Cold exact996source + synthetic replay PASS0calls, free6557224960bytes>=6GiB;
no cleanup. Sole DEV worker e7e67075/env16292764 ready/restarts0/restart=no;
previous c2d985aa worker185b9be8 warmstopped exit0 retained rollback. Existing free
Render dep-dbu8tttckfvc73cma2ig and Vercel Hobby dpl_3Qmxa8iSyWt3Niy8LcedsYwwLGm8
exact fc78; canonical controller RELEASE_OK. No provider/model/schema/right/billing
change and protected production fingerprint unchanged.
Actual deployed owned_document(lock=True), own QA source under lms_app/FORCE RLS,
installed60000ms idle guard, rollback reset and source321 metadata equality PASS
in5.454s.0business writes/0model calls. Ordinary methodologist fresh API read:
321in_review,644776chars,both parts intact,116questions/11cosmetic,approvalNULL,
no continuation/error. Current 17unbound/23verification-required and factual owner
answers remain acceptance holds; full course/production117 NOT GO. Evidence K.

CHG-SOURCE-ADDRESS117L LOCAL PASS 2026-11-17T17:47:38.364576+00:00: red wrong-hint/paraphrased quote
regression reproduced before change. Existing formatter v2 changes navigation
only; projection5/mainREQUEST3/analysispolicy5. No semantic regex/critic or source
facts. Actual current formatter on saved Luna reply preserves6findings/reasons,
corrects3refs,keeps3goodrefs; marked projection test, NOT forged wire custody.
All19saved blocks replay40exact author/reviewer receipts; only7new formatter
requests remain, main writer/reviewer messages byte-exact. Full8965API/1skip,
43focused,666critical cases/142explicit selectors,6CI contract, quality1004/2174PASS.
First full run3FAIL/8962PASS retained: legacy questions without source_refs gained
unneeded formatter calls. Restored prior no-ref local-span recovery, same strict
assertions now PASS; fullr2 PASS122.52s. No checks weakened. Native normal+managed
source route and exact-completion/unknown fences tested. Frontend byte-exact
already deployed K; no repeated frontend suite claimed. Graph preflight
NOT_READY pinned runtime missing, bounded actual source fallback, no installs.
Initial private CI selector guessed absent filename and ran0tests; corrected via
file discovery,6PASS; original failure preserved. Independent Git author correct.
DEV remains Kfc78; L not deployed. Next exact CI/image/coherent DEV, ordinary source
recheck321 ONCE: preserve40main request receipts and19author outputs, no new course,
selected-part change, product truth choice or unknown retry. Seven new format-only
known replies require full count/literal/same-object preservation readback. Owner
fact packet8initial genuine discrepancies prepared privately, no value selected
or customer write. Full-source semantic/full-course/production117 gates OPEN.

RUN-SOURCE-ADDRESS117L-NATIVE-20261117 INTENT 2026-11-17T18:08:24.175797+00:00: exact718d4f24 coherent DEV RELEASE_OK; ordinary QA methodologist rechecks321once, FULL644776chars/all19blocks/both parts. Forty completed author/reviewer request receipts reuse; expected7new existing-formatter v2 calls only, Luna6 HIGH unchanged/already-paid. No true values/expected repair answers, original/customer/source-selection change or new course. Unknown calls/control require reconciliation, no blind replay. Exact image2b0d9bb0/worker033d49a5/env6aa9ce52, CI44140916545/build44142297465. Prior K rollback retained, production116 unchanged. Intent and fresh versus replay receipts private L.

RUN-SOURCE-ADDRESS117L-NATIVE-20261117 RESULT 2026-11-17T18:24:50.900277+00:00: exact718d4f24 DEV117,
CI44140916545/build44142297465, GH-attested image2b0d9bb0, sole worker033d49a5/
env6aa9ce52 ready/restarts0; Renderdep-dbu9c08m7kps73bctrrg and Vercel
Hobbydpl_5ecZKA3SzYF5ADJid6B9ScchhywN, controller RELEASE_OK. K rollback retained,
no schema/provider/reasoning/rights/plan/billing/resource changes or local Docker.
Cold exact996files+synthetic0-call replay PASS; free6526205952>=6GiB, no cleanup.
Ordinary methodologist UI ONE POST start321 UUIDbb68f9f1 accepted200, queued322,
native FULL19blocks analyzed357 in457.222s by event timestamps. Exactly7new known
Luna6 HIGH FORMATTER replies150772IN/10529OUT,0unsettled; ZERO new main author/
reviewer calls. Offline current-code replay independently reproduces all19 final
blocks/issues/automatic/dismissed/quote audits/clue bindings byte-exact from40main
known receipts+7newformatter receipts,0network/DB writes. Native model_calls47 is
active cached+fresh receipt count, NOT47new calls; aggregate usage_complete=false
retains known legacy unknown usage, no fabricated cumulative USD/token total.
112open questions versus116;12unbound versus17;15verification-required versus23.
Seven final ref corrections independently match the SAME object/property, including
3wrong neighbour refs from saved block1 and2each in blocks3/6. ALL11good cosmetic
edits EXACT, original644776chars/SHA and both selected learning/catalogue parts
EXACT. Reasons/dispositions are immutable in formatter; cache-only replay confirms
raw main response preservation. No product truth chosen, approvalNULL, no course.
UI auto reached357; selected00079199 shows matching question, source label and
literal original row; approval disabled, no recheck/continuation while current.
Observed102light statusGET/1terminal fullGET/0extra POST/0HTTPerror, no truncation.
Screenshot L/source-reviewed357.jpg, tab retained.0customer content writes; fresh
18:01Z production116/68fc original/document/course/quizzes exactly unchanged.
Employee results untouched, not separately freshly hashed. No production117 tag,
release or full-course/all-lessons/tests semantic acceptance.
Remaining address failure is explicit, not blamed on missing provider permission:
one formatter quote changes original typography; one quote repeats TWICE inside
its own product row; two findings quote the same phrase once in EACH of2/3listed
rows. Current single-unique-span contract correctly refuses ambiguous edit anchors.
Three unverified author fallbacks also carry cut/escaped source quotes. Real source
facts still need owner confirmation; do not expose machine-address defects as
confirmed owner ambiguities, guess column priority, blanket KEEP or launch course.
Initial owner-fact packet8independent genuine discrepancies is private address-1/
catalogue-owner-facts.md, no answers filled. Further source evidence work must use
this exact saved357 and rejection-cause proof, preserve good findings and solve
multiple literal evidence occurrences as a contract, not another blind semantic
review/full generation or SKU regex. All native requests are settled; no work to
retry and no unknown invocation. Full course/production117 gates remain OPEN.


CHG-SOURCE-EVIDENCE118 PROPOSED 2026-11-18T00:52:22.065362+00:00, ENG082 continuation:
Prior CHG-SOURCE-QUESTIONS118/G/H/ADDRESS117L remain active. Source357 and all47
active request receipts (40author/reviewer+7formatter) are frozen. L fixed wrong
row hints but one unique edit span cannot express identical quotations repeated
within a row or across products. Exact saved rejection causes, NOT a new whole
source run, are the reproduction. CodeGraph preflight NOT_READY runtime missing;
use bounded source/test fallback, no install. No active duplicate local job found.
Proposed contract separates readonly evidence occurrences from actual edits:
source_ref plus exact original coordinates/quote per occurrence. Preserve repeated
proofs, never choose an arbitrary first occurrence. Cross-product pending findings
remain separately resolvable per native product row. Actual human edits use
explicit row-scoped replacements, optional explicit all-occurrences choice,
revision/original-text/overlap checks, immutable grouped history and full undo.
Legacy single-span commands/approvals remain readable. No DB schema/RLS change.
Only remaining unbound findings/clues get ONE bounded correction by the EXISTING
source reviewer against frozen rows; good findings and all completed main replies
are reused. It supplies per-row literal evidence, true ambiguity/dismissal/covered
verdict and reasons. Missing/invalid/cross-object proof remains an INTERNAL
verification item, never a proved human ambiguity or silently dropped warning.
No new critic cascade, source-value guess, SKU-specific regex or rewritten course.
First synthetic RED tests and actual357 replay0calls; then bounded paid Luna6 HIGH
saved-pending correction, no unknown retry/fallback and no paid DeepSeek. Every
fresh request gets intent/hash/usage/result. Native DEV then conditional protected
production only with complete evidence/compatibility and source/customer rollback.
Exact production patch scope must be checked before release; unaccepted unrelated
engine behavior cannot hitchhike. Customer original/courses/results untouched;
QA source only, no local Docker/provider/plan/capacity/right changes. Files expected:
question evidence helper, analysis projection, source review domain/service/API
DTO/UI and focused contracts. Details/test outcomes append to this same entry.

RUN-SOURCE-EVIDENCE118-SAVED-BLOCK6-20261118 INTENT 2026-11-18T01:16:42.605696+00:00: one LOCAL pending-evidence continuation of existing source reviewer on three unresolved block6 findings, paid Luna6/HIGH unchanged, no answer labels or owner fact answers, max1call/no retry/fallback, maxoutput16384 matching the existing native route. No source/course/DB writes. LOCAL contract118 changed. Only supplied pending IDs may change verdict with literal per-object proof; no source edits or true values chosen. Exact inputs and wire hashes in .release-evidence/source-evidence118-20261118.

CHG-SOURCE-EVIDENCE118 LOCAL trial1 NOT GO 2026-11-18T01:19:44.221557+00:00:
Known Luna6/HIGH response20.344s21060IN945OUT, no source/DB writes. Literal JSON
proofs pass but u6-1 chooses00079340 while saved author alias door_count_79336
identifies a different original product. Source projection had DROPPED the alias
and full author candidate, retaining only a generic English reason and repeated
quote. The reviewer therefore lacked the original identity clue; no provider or
reasoning change justified. Preserve trial1/input/output/unknown fence, NOT an
accepted result. Amendment BEFORE fix: retain the original author_candidate
(alias/excerpt/category/reason) in each unresolved projection and correction input;
warn the existing reviewer that wrong reported refs alone do not dismiss the
underlying finding. No SKU parser, guessed zero-padding, target answer or factual
edit. Add an executable wire assertion through the actual projection/repair seam.
Only new pending-correction wire changes; all47old main/formatter requests remain
exact/reusable. One corrected LOCAL trial max1newcall, same paid Luna6 HIGH;
unknown is never retried. Failed literal-only technical pass remains NOT GO.

RUN-SOURCE-EVIDENCE118-SAVED-BLOCK6-R2-20261118 INTENT 2026-11-18T01:20:40.496511+00:00: one LOCAL pending-evidence continuation of existing source reviewer on three unresolved block6 findings, paid Luna6/HIGH unchanged, no answer labels or owner fact answers, max1call/no retry/fallback, maxoutput16384 matching the existing native route. No source/course/DB writes. LOCAL contract118 changed. Corrected lost author_candidate identity is preserved. Only supplied pending IDs may change verdict with literal per-object proof; no source edits or true values chosen. Exact inputs and wire hashes in .release-evidence/source-evidence118-20261118.

RUN-SOURCE-EVIDENCE118-SAVED-BLOCK6-CORRECTION-20261118 INTENT 2026-11-18T01:25:41.812596+00:00: one LOCAL explicit literal-validation correction on two remaining block6 findings; the accepted third verdict is retained, paid Luna6/HIGH unchanged, no answer labels or owner fact answers, max1call/no retry/fallback, maxoutput16384 matching the existing native route. No source/course/DB writes. LOCAL contract118 changed. Corrected lost author_candidate identity is preserved. Only supplied pending IDs may change verdict with literal per-object proof; no source edits or true values chosen. Exact inputs and wire hashes in .release-evidence/source-evidence118-20261118.

RUN-SOURCE-EVIDENCE118-FULL-LOCAL-20261118 INTENT 2026-11-18T01:35:02.374709+00:00: full-local-01 pending-only existing-review continuation, paid Luna6 HIGH, native source357 frozen/all47main+formatter receipts reused; no fact answers/source/DB/course edits, no unknown retry. Logical/wire/source/code hashes and exact messages private source-evidence118-20261118.

RUN-SOURCE-EVIDENCE118-FULL-LOCAL-20261118 INTENT 2026-11-18T01:35:28.570761+00:00: full-local-02 pending-only existing-review continuation, paid Luna6 HIGH, native source357 frozen/all47main+formatter receipts reused; no fact answers/source/DB/course edits, no unknown retry. Logical/wire/source/code hashes and exact messages private source-evidence118-20261118.

RUN-SOURCE-EVIDENCE118-FULL-LOCAL-20261118 INTENT 2026-11-18T01:35:47.172998+00:00: full-local-03 pending-only existing-review continuation, paid Luna6 HIGH, native source357 frozen/all47main+formatter receipts reused; no fact answers/source/DB/course edits, no unknown retry. Logical/wire/source/code hashes and exact messages private source-evidence118-20261118.

RUN-SOURCE-EVIDENCE118-FULL-LOCAL-20261118 INTENT 2026-11-18T01:35:58.493059+00:00: full-local-04 pending-only existing-review continuation, paid Luna6 HIGH, native source357 frozen/all47main+formatter receipts reused; no fact answers/source/DB/course edits, no unknown retry. Logical/wire/source/code hashes and exact messages private source-evidence118-20261118.

2026-11-18T01:40:34.536764+00:00
CHG-SOURCE-EVIDENCE118 scoped release PROPOSED: only source-review contract,
its checkpoint/idle-lock/history fixes and source-review UI are in release118.
Unaccepted ENG074 course planning, oversized managed transport and Codex runner
build changes are explicitly restored to production116 bytes. Spaced table
parsing is opt-in ONLY for source review; the course-generation default must
match116 on retained native sources. This is a scope isolation, not a new
generation policy. All47 completed source receipts and six accepted pending-only
review replies are reused for DEV. Add default-parser equivalence and scoped
decision/history/approval/undo tests before release. Real source facts remain
unanswered; no full catalogue course/production117 acceptance is inferred.


CHG-SOURCE-EVIDENCE118 LOCAL RESULT 2026-11-18T01:46:36.937408+00:00: repeated same-row and cross-row
proof restored from saved357, ALL47 main/formatter replies reused. Trial1 known
NOT_GO20.344s21060IN945OUT retained (lost original author alias); trial2 PARTIAL
26.484s21221IN1281OUT retained (two nonliteral proofs), trial3 corrective PASS
18.937s21868IN902OUT on remaining2only, previous valid decision preserved.
Full local pending completion4fresh calls92852IN2967OUT83.750s; trial2+3 reused.
Final106owner questions,0machine-unverified,11prior cosmetic changes EXACT;
no source facts chosen, source/DB/course writes0. Only paid Luna6/HIGH unchanged;
monetary UNKNOWN, no paid DeepSeek. Replies/intent/raw hashes private current A.
Scoped candidate reproduces all53known receipts exactly,0calls/DBwrites.
Production116 generation parser equivalent on full native source plus4controls;
source review sees308table units (307product/comparison rows plus native heading).
First verifier guessed307total units (failed before inference); second included
the run-intent in a numeric-stage glob (file-not-found); both local harness
failures retained, fixed to explicit numeric stages and correct heading count.
No transport unknown. New source_changes=None must be excluded from legacy
request digest; regression keeps historical idempotency receipts readable.
Explicit row-only all-occurrences, stale/foreign/overlap negative, approval pin
and grouped undo regressions added. DEV/production acceptance still PENDING.

RUN-SOURCE-EVIDENCE118-NATIVE INTENT 2026-11-18T02:23:08.978972+00:00: exact3c1eba22 coherent DEV controller RELEASE_OK. Ordinary QA source364 recheck once, all19blocks/644776chars/2selected parts;47main/formatter+6known completed pending replies restored with immutable provenance and independent364same-source readback. Expected0fresh inference, no product truth/source selection/course/customer edits. Unknown control/call readback, no repeat.

CHG-SOURCE-EVIDENCE118B PROPOSED 2026-11-18T02:33:32.529440+00:00: native3c1eba22 source388 completed107questions/11exactauto/0unverified, NOT GO: one unexpected completed corrective review request08c0ce6b was sent because assistant JSON object key order changed across JSONB persistence. It reintroduced a false s6-1 and altered u6-2 while local accepted trial3 did not. All47main/formatter and5of6pending completed replies reused; original/selectedparts/good11 unchanged. Save actual388/rawreceipt/usage and failed equality first; no new whole generation. Fix only canonical identity/serialization of the quoted assistant JSON in this typed pending-evidence corrective transcript, leaving all2message author/reviewer/formatter wire/keys and source string values exact. Import equivalently-bound reviewed completed local corrective reply with explicit old/new identity provenance; do not import unknown or fabricate new completion. Retain rejected native08c reply. Projection7 invalidates only stale projected block results, not completed model calls. Add local actual JSONB-key-order roundtrip and unknown-hold/native custody regressions before DEV; no fresh inference expected. No new semantic critic, SKU condition, source facts or provider/reasoning changes.


CHG-SOURCE-EVIDENCE118B LOCAL PASS 2026-11-18T02:38:36.291578+00:00: actual388 retained, one unexpected
known Luna6 HIGH correction21868IN652OUT, invoiceUNKNOWN, not a regeneration of
main/good parts. Native107 versus expected106: s6-1 asks two-versus-three while
its literal proof says two; rejected. Existing LOCAL trial3 correctly dismisses
this and preserves real u6-2, retained as the accepted model response. No manual
source/course rewrite or owner factual answer. The fault is nested assistant
JSON key order lost by JSONB, not source extraction or provider selection.
Canonicalize ONLY quoted assistant JSON for the typed4message evidence correction
in both wire and identity; original2messages/allsource-string bytes/47request
keys unchanged. No fabricated completion or new provider response. Migrate the
known accepted equivalent reply with explicit prior key/raw hash/equivalence
proof; keep the rejected08c reply unchanged. Unknown handling/acknowledgement,
ownership and literal guards unchanged and51focused/native tests PASS.
Actual JSONB-order roundtrip now reproduces all53known replies/106issues/0unverified/
11exactauto at LOCAL0freshcalls0DBwrites, including full native644776chars.
8982API PASS1skip, qualitywrapper1004/2174 PASS. Frontend byte-identical3c already
1817tests/197files/build69/type/lint accepted; no repeated frontend suite claimed.
Pure analyze logical51 versus physical53receipts differs by2existing JSON repair
responses inside complete_json; native run_analysis reports actual custody53.
The initial LOCAL assertion conflated these counters; preserved failed log,
corrected proof separates them. NativeB/production gates PENDING.

CHG-SOURCE-EVIDENCE118C PROPOSED 2026-11-18: B native ordinary QA390->412 PASS in186.365s;53known replies reused,0new requests,106issues/0unverified/11safe automatic exact. Follows118/118B, no model/analysis/custody change. Live synthetic repeated-row proof revealed old UI label incorrectly equates absent unique edit span with missing evidence although exact row and two occurrences are present. Change only the label predicate to accept a scoped row; preserve actual unbound warning and all enforcement. Existing repeated-row unit regression must assert absence of the false warning. Saved response result remains identical; no regeneration required. DEV/prod C acceptance pending.


CHG-SOURCE-EVIDENCE118 /118B /118C ACCEPTED 2026-11-18:
Current source6a234b54/prod0.11.118. Source evidence/unique edit-anchor separation,
row-level grouped edits and pending-only existing reviewer preserve good parts.
118B canonicalizes only typed corrective assistant JSON object key order; original
user/source bytes and legacy2message keys exact. Actual JSONB replay and ordinary
DEV390->412 PASS0fresh inference;53known replies reused,11good auto edits exact.
118C only fixes false missing-citation UI label for a valid scoped repeated quote;
existing26focused/UI regression and full1817web PASS. Backend code equals B7d.
8982API/1skip/quality1004-2174,5exact CI/build runs PASS. No native author or
ready course regenerated. Real product truth remains human-owned; no mass KEEP,
column priority or approval bypass. No generic new critic or SKU-specific parser.

RUN-SOURCE-EVIDENCE118B-NATIVE-412: ordinary DEV source review, QA copyad336f44,
original2ba5e28a97e9292385acd4a5478f59e206ba99885397c516d40091139e0406b6,
644776chars/all19blocks/2selected parts. EngineB7d346d95, Luna gpt-6-luna/HIGH
unchanged. 390->412,186.365s,53known physical replies reused(47main+6pending),
0fresh requests/0new input-output tokens; replayed historical usage is NOT new
spend, historical invoice UNKNOWN.106owner questions/0unverified/11auto exact,
full output equals accepted LOCAL. Bad A388/08c response retained, not relabelled.
C6a234b54 re-read same412 and approved synthetic pin through real API/DB; backend
bytes exact, no new worker dispatch or source selection. Evidence B/native118-
acceptance.json and C/dev-acceptance.json. No full course generation acceptance.

RUN-SOURCE-EVIDENCE118-PROD-QA: exactC6a234b54, permanent QA83552/source345a1eea,
original54d54bf63a8680b9c994283cd7aa92cf89ace0a354c306dfef3a537cf2d0cc03.
Explicit synthetic saved-review fixture compiled by real evidence projection,
model NONE/0fresh/0tokens/0external provider cost, not a fresh model-quality trial.
Native API1->5 save/undo/redo/approve,2unique child edits, neighbor/original exact,
4negative409/cross-tenant404/download PASS; live methodologist UI and immutable
approved snapshot PASS. C/prod-fixture-acceptance.json, prod-ui-acceptance.json,
final-release118.json bind exact runtime/API/3workers/frontend and rollback116.
All real customer course/source/test content preserved. Semantics of all catalogue
facts are not newly independently certified; source owner decisions remain open.

CHG-SOURCE-HUMAN119 PROPOSED 2026-11-18: follows CHG-SOURCE-EVIDENCE118/C and
ENG-074. Live ordinary methodologist review412 has106 real owner questions but
no SKU search. A unique prefix quotation also loses the existing row-edit form,
making changes elsewhere in that same proven row impractical. Reuse existing
scoped source_changes/undo/pin guards: hydrate a row scope only from a single
canonical table reference with exact original literal evidence, for in-review
questions only. No new source/model analysis, source truth, request identity,
policy bump or completed-response invalidation. Add bounded searchable question
navigation and expose its existing fragment field for every verified row scope.
Saved412 replay must retain11 automatic edits, all106 questions and all source
bytes; foreign/stale/unverified proof cannot gain editable scope. Then owner-
authorized test-human choices on QA copy only, full native Luna HIGH course and
independent all-lesson/all-question QA. Customer original stays read-only.
CodeGraph preflight NOT_READY (runtime missing); direct source/tests fallback.

CHG-CATALOG-HUMAN119 PREFLIGHT 2026-11-18: history confirms117 ENG-074 two-line
catalogue planning guidance and paired8MiB managed client/receiver bound were
intentionally excluded from118 source-review release, not semantically rejected.
Restore only those3 deltas from4da94e88 after full native source prepare RED/GREEN;
retain116 generation segmentation/default parsing, source proof/unknown fences,
output/token/reasoning limits and all completed source receipts. Wire byte bound
is transport safety, not an increased model spend allocation. No new critic or
per-SKU validator. Both producer and actual private receiver must match before
one native course; test source decisions remain explicitly human QA assumptions.

CHG-SOURCE-HUMAN119 LOCAL 2026-11-18: saved412106questions/11safeautomatic
edits retained, deterministic scope reconstruction0.203s; foreign/stale/unverified
and approved-history regressions PASS. Actual full producer118 RED before POST:
1182130UTF8 message bytes exceed524288. Paired8MiB bound GREEN with0network/
0DBwrites. Existing private DEV receiver already8MiB/Luna6HIGH, confirmed by
canonical VM read; no receiver/provider change needed. Human test packet:
106explicit decisions/89product rows/130disjoint fragment edits,412->518 local
domain replay, original exact/11auto enabled,0fresh model calls. Stored in private
furniture-human-course-20261118 evidence; values are test assumptions only.
204transport/focused PASS;10433API+ops PASS/550skipped(no liveDB claim), fullweb
1818/197files PASS before final no-match copy; type/scopedlint/build69 PASS.
First full API run had health version mismatch because agent changed VERSION
during the running suite; unchanged-source rerun PASS, failed log retained.
Python quality1004/2174 PASS. Live source still412; no approval/model dispatch yet.


RUN-FURNITURE-HUMAN119-COURSE-DEV-20261118 INTENT 2026-11-18T06:02:10.321881+00:00: exact224f5129/API+web+soleworker RELEASE_OK; QAad336approved521/be228b72, original2ba5e28a/working95ee5166. Root-human106decisions/89product rows/130edits and11auto preserved; original binary00783869 unchanged. One full ordinary-UI standard course on existing paid Luna6/HIGH only, no DeepSeek/model/plan changes; all lessons/questions/keys/explanations checked independently. Actual V11 preflight627slices/291products/1318609message bytes and registered decoder PASS0calls; two source containers are not two teaching units. Earlier legacy source_unit_plan_request preflight is not active V11 evidence. No new segmentation policy or ready-source reanalysis. Job/actual usage/quality PENDING; private furniture-human-course-20261118/course119-run-intent.json.

RUN-FURNITURE-HUMAN119-COURSE-DEV-20261118 RESULT 2026-11-18: nativejob131484b5
completed5L20Q/course621b267a with15successful Luna6/HIGH responses3593279IN/
40860OUT/30.86min; one ordinary resume preserved9completed answers exactly.
0new source calls/53known source replies retained. Source521/be228b72 is based
on106explicit HUMAN test decisions/89products/130edits,11auto unchanged; root
choices do not certify manufacturer facts. Catalogue remains complete reference,
not291separate lessons. Same activeV11 plan/author/unitreview/jointeditor/card
path; no new critic, regex or source-segmentation policy added.

Independent final QA read all5bodies/20stems/allchoices/keys/explanations against
approvedsource. Native editor corrected material omissions and kept good bodies.
Root withdrew a false matte-handle concern after finding explicit source support.
One card's pedagogy was improved by HUMAN after two additional LOCAL known503s
returned no correction text;usageUNKNOWN/no further requests or paidfallback.
All5model bodies/other19questions exact. Do not claim autonomous discovery/repair
for that human step. One final finding already fixed in body was manually checked
and resolved through normal snapshot-bound UI; source/publish guards unchanged.
All5quiz previews100PASS/75FAIL at80 with0learnerattempts; all5approved, course
approved/published in DEVQA only. Immutable release147ab54d/version1/SHA958d629e
matches reviewed texts,all20options/keys/order under readonlylms_app/noBYPASS.

DEV119224f coherent/CI44242148132/build44243310717/controller RELEASE_OK;
production1186a234b54 unchanged/customer original+course+quizzes exact. Current
handoff/context/testledger updated locally. This is HUMAN-accepted content GO,
not perfect automatic semantic QA or optimized token economics. Full catalogue
is repeated in model context, so3.59M input is an explicit remaining performance
issue, not a reason to regenerate this accepted course. Live source UX search/
scope/save/undo/redo/approval and390px PASS; full decision report/private evidence
at furniture-human-course-20261118. No pending model/job;119prod not released.

CHG-CONTEXT120 PROPOSED BEFORE CODE 2026-11-18: owner rejects119 full-course
30.86min/3593279IN/40860OUT and requests bounded source access plus autonomous
card correction, LOCAL->DEV->protected production. Preserve approved521 and
published QA621b, original customer/source/results and53completed source calls.
Actual V11 semantic unit requests duplicate full parent segments despite exact
selected slices; planning and global roles also repeat reference descriptions.
First capture red zero-inference wire-volume replay, then introduce a versioned
source view: immutable complete approved store, compact reference inventory,
explicit selected literal rows/dependency closure and exact source IDs. Keep
operative prose/visual scope, source/tenant/revision bindings and unknown fences;
never truncate silently or treat a search/index summary as factual evidence.
New V12 request policy must not replay old V11 responses under changed prompts.

Prior approaches checked: CHG-L100N visible-card unit review was MEASURED AND
REJECTED; do not repeat that extra unit-review experiment. V10/V11 already has
separate final operational body/cards review and scoped automatic postedit. Use
that existing stage for explicit assessment-to-taught-skill comparison, not a new
critic or SKU regex. Test original saved furniture card without human correction
or issue hint; false matte-handle concern must stay rejected. Verify one owned
model correction preserves good bodies/cards and closes its exact finding.
Native transport/admission/claim/save/cold replay seams and source custody must
pass locally before any full DEV run. Full catalogue remains retrievable, including
late/unselected rows, exact table headers and original visual provenance. Model
usage/time measured per stage; actual provider invoice/cache counters UNKNOWN
when unavailable, already-paid Luna only. CodeGraph preflight NOT_READY/runtime
missing; bounded source fallback. Current119 docs retained; no new inference yet.

## CHG-CONTEXT120 LOCAL MEASURED — 2026-11-18

Frozen approved supporting-row access, compact complete index, whole literal
lookup, V12 envelope, same existing reviewers/editors. Managed/cloud decoders,
owned group/claim/checkpoint/save DTO/cold replay tested. New admissions pin the
runtime_settings revision and both budgets; stored/dispatched drift is fenced.
V1–V11 producers and historical completed request identities unchanged. No new
semantic critic, SKU validator, provider/model/reasoning/billing change.

Actual approved521 resolved read-only under lms_app: packet0ca11644/working95ee,
291products/1222origin slices. Earlier local reconstruction627slices had different
spans despite same text; use immutable snapshot spans, never relabel old receipts.
Actual whole-chain replay found canonical-vs-alias evidence stage and prepared
row/newline boundary before DEV; fixed with regression. All291rows including late
rows accessible.15saved-stage messages20884658->3037115bytes(-85.46%); schema
47098->199111bytes. Zero inference benchmark, not actual token/time acceptance.

Fresh LOCAL existing-paid Luna6HIGH: first14saved stages used only as fixture,
then2literal lookups+final operational review+scoped correction,4calls,
303823IN12239OUT236.125provider seconds; invoice/cache/reasoning count UNKNOWN.
No supplied issue/questionID/desired answer or source edits. Model independently
found original weak labelled zoning card and corrected it toward own-lesson
request/position/parameter verification. Root checked all5bodies/titles andother
19cards exact, literal article00079263/37kg/401x480x2201/group and matte-metal-handle
positive control. Straightforward distractors/longer correct option accepted as
practical draft, not a psychometric claim.0source/course writes.

Full unit first run9016PASS/1SKIP/4obsolete current-admission V11 expectations;
those assertions updated, affected77PASS, fragmented source9PASS. New managed/
cloud owned cold seam6PASS. Quality1005/2174PASS. Isolated Supabase0189 PASS:
non-BYPASS/FORCE RLS, upgrade/downgrade/reupgrade, audited bounds/revert/history,
invalid SQL/active-override downgrade guards, cleanup/public-schema neutrality.
No public migration/customer write/production change. DEV full new course actual
economics/content matrix and protected production remain PENDING.
Private evidence: catalog-context120-20261118/projection-benchmark.json,
model-control-acceptance.json, isolated0189.json. Preserve published119course,
approved521 and53source replies; rejected CHG-L100N is not restored.

CHG-CONTEXT120 release preflight: candidate6061d7a0 PR CI44266884388 failed existing controller-epoch regression (0188vs0189), before any public migration/deployment. Added exact120epoch and wired actual controller/head comparison into mandatory local release-contract-gate; controller/bundle/workflow73PASS. New exact SHA CI required; failed run preserved.

## CHG-CONTEXT120 DEV execution — 2026-11-18, IN PROGRESS

Exact07550a263749d3177fdbd6b90ebe85096198d57a coherent DEV120, PRCI44267394061,
DEVCI44268978534/image44268928427 SUCCESS, image73e16ed2, controller RELEASE_OK.
Public DEV0189 PASS; pre/post runtime_settings/history hash228a35e2 exact.

| Run | Source / model | Observed result, not final acceptance |
|---|---|---|
| RUN-CONTEXT120-FURNITURE-NATIVE-DEV-20261118 | approved521/working95ee5166; Luna6 HIGH | Job06339b6f, eight fresh ready replies508628IN24349OUT; plan3units. Preclaim interruption, no pending/unknown; one ordinary UI resume, all ready responses must remain exact. |
| RUN-CONTEXT120-CASH-NATIVE-DEV-20261118 | approved108/97abc070/working3c73b32e, original DOCX10assets; Luna6 HIGH | Job70473c0d accepted once, full course running; source reanalysis0. Full metrics/content verdict pending. |

Root's cash admission before furniture completion means resumed furniture waits
behind cash on the sole DEV-worker. This is QA-induced waiting, not inference
latency. Preserve actual whole wall time and separately measured provider/queue
time; do not claim timing from byte benchmark. First native final-content review
autonomously flags narrowed Street compatibility and missing catalogue-use skill,
without a root hint. Findings are not corrections until the editor returns.
Standards approved18 pending admission, at most2active; no old course/source writes.
Production118 remains unchanged; protected0189 controller/migration still gated.

## CHG-CONTEXT120B — proposed 2026-11-18: match the editor's added-lesson contract

Native120 furniture06339b6f completed11calls/711832IN33062OUT, but semantic NO_GO:
the model's six useful addressed body corrections and catalogue lesson were all
unapplied. Exact saved-output LOCAL replay,0freshcalls, reproduces
simple_v9_question_count_invalid at apply_edit: the emitted block-editor schema
allows a new lesson with1question whereas the inherited V9 application requires3.
This is a deterministic producer/application contract mismatch, not a new source
ambiguity or weak model. Generic simple_v9_correction_unapplied hid the concrete
cause. Native draft9c6fba84 retained, never publish it as accepted.

Prior CHG-L93/L104J and earlier unapplied-disposition entries preserve scoped
edits/evidence; they did not align this added-lessons minimum. Keep atomic scope,
immutable body addresses, source/draft IDs, all good original cards and the
existing3-question requirement. No new critic or semantic validator. Add a closed
block-editor V3 contract with min3 for added lessons, selected only by V12 at the
actual producer; old V1/V2 formats and V1–V11 requests unchanged. Existing complete
registered format recognition must cover managed/cloud/native ownership paths.
Retain a safe concrete deterministic application code in the receipt. Bind the
new format into the V12 request-context fingerprint; completed earlier8stages keep
their unchanged identities. Test the exact saved1-question case locally plus
complete3-question addition, all unaffected card/body bytes and both transports.
Only the saved editor response needs new model work locally, not source parsing
or course authors. Live cash/standards already-known parts remain retained.

### CHG-CONTEXT120B LOCAL measured — 2026-11-18

Commit8b41cd91c28182955c9c79ce616c62e1dc18a0be, CI44280214944 SUCCESS; PR40
mergeaa837e7f and source8b41cd91 share tree3012bb428d258d7de4b563a8862179e9fc6cfb2e.
Image44281942741/71159d6c attested. Full9033/1skip,38focused including12owned seams,
quality1005/2174 PASS. Frontend tree2371a143 exact to tested120A.

RUN-CONTEXT120B-FURNITURE-RETAINED-LOCAL-20261118: approved521/working95ee5166,
same8native earlier replies used only as LOCAL fixtures, not native cache transfer.
Fresh Luna6HIGH lookup3rows + joint editor + existing evidence metadata repair +
existing operational review:4calls246472IN7697OUT155.608provider seconds,
cache/reasoning/invoice UNKNOWN, already-paid only. No root-authored issue,
answer, lesson text or source correction. The model economically incorporated
catalogue-use teaching into the existing room-selection lesson rather than adding
another lesson. Three final lessons12cards; one compatibility card changed to
both Chicago collections, other11cards/thirdlesson/alltitles exact. Root checked
source00079358/52/1244x2042x753, allmatrix colours and compatibility, all changed
choices/key/explanation, own teaching and positive matte-handle control. Body
application applied, unresolved0, source_questions0, final reviewer findings0.
LOCAL PASS only; no database/course/source writes. Private modelB-control-acceptance
and all4intent/request/outcome/raw responses retained. Added-lesson min3 positive
coverage is synthetic owned transport; actual model chose no new lesson.

Actual native prefixes preserved for continuation: cash70473c0d22ready494651IN38349OUT,
standardsab22159412ready209407IN22581OUT; no pending/unknown. No reanalysis or new
authors requested while resolving ENG083. New120B workerf8333194/env56057e49 starts
after an idle/warm stop with0755worker retained. Cold1003source hashes PASS/0calls,
production118/116 unchanged,6.96GBfree. API/webcoherence and native final quality
remain pending; production must not be inferred from local or worker success.


CHG-CONTEXT120B observed before owner deferral: coherent8b41 DEV, cash70473c0d
completed26ready/11L41Q,22old exact+4fresh; standardsab221594 failed15ready,
12old exact+3fresh, causeUNKNOWN ENG084. No semantic acceptance or production.
Owner explicitly postponed course checks for media/learner-assistant readiness.
Stopped local future-furniture admission waiter before anyintent orPOST; no new
furnitureBjob. Native118production/source/customer preservation remain unchanged.


CHG-LEARNER121 ACCEPTED 2026-11-18 / exact13f35694:
This is an isolated learner/API package from accepted production118 app tree,
not an engine path replacement. Student current-lesson-only/full text and scoped
history replace optional lesson/whole-course-description fallback/7000clip. Native
player and teacher share Lesson.content. Tenant/course/module/assignment boundaries
and all good source/course/test/results data retained; no migrations. Existing
single teacher instruction clarified explicit current facts before false abstention.
No generic new critic, source-specific rule, retry of ready course generation,
model/reasoning/billing/global order change, or engine119/120 code.
Prior relevant evidence: learner121 LOCAL/33scope/39player and nativeA in TEST_RUN_LEDGER;
existing learner_assistant router/access tests. No earlier engine editor experiment
was reused as learner acceptance. Nine initial REDs, A false refusal and both local
transport failures retained. Root rejected A despite substring protocol PASS.

RUN-LEARNER121-A-DEV: source8da7f10c/current synthetic QA course21ef1fc2,11407chars,
provider chatgpt-reserve/configured gpt-5.6-luna, reasoning inherited unchanged.
3fresh native HTTP calls7.515/4.938/4.562s; tail and scope PASS, switched explicit
fact false abstention NO_GO. Actual alias/tokens/invoice NOT_EXPOSED. No course edit.
RUN-LEARNER121-B-DEV: source13f35694/same course+lesson bytes,3fresh native HTTP Luna
calls8.719/4.531/4.328s, root content PASS for all3. Scoped histories retained+A
failure visible; ordinary assigned student desktop390/reload/switch PASS. No source
or quiz changes. DEV whole generation worker/deferred jobs NOT claimed accepted.
RUN-LEARNER121-PRODUCTION: source13f35694/current0.11.121, permanentQA83552/new manual
course06526063-25d3-452d-b3c2-bfc18b8eb832/two lessons11407chars+separate marker.
3fresh native HTTP Luna calls4.782/3.906/4.953s; all3root semantic PASS. Full tail
37minutes understood; other-lesson marker not used; own switched marker correct.
Five pre-model boundary controls passed; normal personal-link student live desktop
and390px UI/readback/switch/reload PASS.0DeepSeek calls.0customer or old result writes,
no source/course/test edits; new QA progress remains0%. Returned alias/token counts/
invoice UNKNOWN, not guessed. Native positive model POST used explicit Luna; UI
send was only locally exercised to avoid an unapproved default DeepSeek call.
Original retained responses/intents/hashes/fixtures/screens are in private B evidence;
production-native-result and production-acceptance bind all facts to exact runtime.
Protected44301116067/master44299562723/native44299717407/feature44297769021 allSUCCESS,
995cold source hashes/network-none full-tail/scope checks PASS0calls; schema0188.
Runtime release13f/imagec5a49eb8; backend/native current118 rollback and native116/
299/359 kept. Encrypted backup94MB/signed owned restore/independent absence PASS.
No traffic rollback drill was performed; no semantic certification of deferred120.

CHG-LEARNER122 PROPOSED 2026-11-18: owner requests lesson-scoped server dialogue
history after accepted learner121. Previous CHG-LEARNER121 deliberately did not
send history to the model. Add completed saved actor/tenant/course/lesson messages
through the existing teacher/selected provider, with current full lesson once.
History supplies conversational references/examples, never new organization facts
or authority over current material. Fix oldest60 to newest chronological messages
and stable user-before-assistant order for same-transaction timestamps. Retain all
old rows/assignments/content; no schema rewrite, source/editor/generation changes.
Move the existing60 window to runtime_settings catalog/default60; no DB override
write. Tests cover actual query filters/order/limit, complete text/one source,
follow-up context, role injection, failure/no paid fallback. Fresh Luna DEV then
production only after acceptance. Existing frontend121 API-compatible; no visual
change or new native frontend deployment required for this API-only package.
Evidence .release-evidence/learner122-20261118; no delegation or model calls yet.

CHG-LEARNER122 proposal amendment before native inference: the frozen SQL catalog
test correctly caught that adding a configurable history key requires a separate
DB validator migration. Do not ship an unusable admin setting or weaken that test.
Keep the existing protected recent-message window60 as one shared API/transcript
contract, preserving its size and all older stored rows. No new adjustable limit,
runtime setting, schema migration or override write. The full lesson remains uncut.
Runtime catalog and its tests restored byte-for-byte; actual new local SELECT
regression checks70messages/4foreign scopes/tied turn timestamps without a model.

CHG-LEARNER122 pre-DEV review: corrected only test fixture to independently vary
each foreign scope from the same valid row. Runtime/router bytes exactly9f7d41e6;
8history cases PASS. No native/model calls or provider deployments occurred.

## CHG-LUNA6-20261119 - Audited connector model alignment

Managed DEV source text and images use the same Luna 6 connector identity
(ENG-085). The separate global candidate adds Luna 6 to the existing audited
model setting, uses the effective model for administrative readiness, and
requires matching connector readiness before a change is persisted. A model
switch has no default fall-through to another provider. DeepSeek's admin key
probe reads the effective model and timeout used by normal application requests.
Legacy receipts and explicitly retained connector profiles remain readable.

Source-only and isolated Supabase DEV checks passed, including rejection of
downgrade while Luna 6 is active, audited rollback, retained history and
re-upgrade. The disposable schema was removed. This is not proof of the
shared production connector cutover. The earlier PPTX DEV course and release
retain their own exact acceptance record.

## CHG-VIDEO-PRACTICE-02 - Ground timed video questions

DEV 0.11.130 returned `provider_blocked` on two captions requests before any
model call. Preserve the provider reason for the editor. A timed SRT or VTT
file can serve as the caption source for the same clip when that route fails.
Use original cue times and exact source evidence. A separate Luna review
checks the question, key and explanation in both languages before the methodologist
gets the suggested draft. Existing pending unknown requests retain their claim.
Local parser, provider-error, duplicate-request and reviewer cases are covered.

## CHG-CONTEXT146 — catalog release candidate — 2026-11-23

Restore the verified V12 literal catalogue path from the current DEV engine against the production 0.11.145 baseline. Old V1–V11 plan prompts and persisted job identity remain preserved. Source context budgets are admitted from runtime_settings with migration 0194 after production schema 0192. Production provider defaults, model routing and connector wire limits retain their current values.

Saved 15-stage benchmark on approved revision 521 reproduced 291 accessible rows, identical final course and a reduction of message bytes from 20,884,658 to 3,037,288. This was a replay without inference. The isolated migration verified runtime settings history, numeric limits, role and forced RLS. Native attempt ee05f360-5d49-451b-a427-896387b360d2 on the same exact source uses the existing Luna 6 QA connector. Native content and token acceptance is tracked separately.

### 2026-11-23 — DEV acceptance results

All runs used the already approved furniture workbook revision 521, working text SHA-256 `95ee5166259fda36b8928c819d92d259944b8a29aecb53ee9de29055ffdc72f6`, and Luna 6 with high reasoning. Production candidate `fe85137535200de663d8a19f205f69aacc306275` remains unissued.

| Run | Observed result |
| --- | --- |
| `ee05f360-5d49-451b-a427-896387b360d2` | Original and scoped stage retry returned HTTP 503. Two ready plan responses, 298,644 input and 4,510 output tokens. Retry reused both replies. The 503 requests' usage and cost are unknown. The old job was terminally fenced after recovery was exhausted. Both saved responses were verified unchanged. ENG-087 and ENG-088. |
| Saved accounting replay | Same plan and 291 indexed references. Corrected failing stage measured 153,977 message bytes versus 3,618,653 previously. The two earlier request identities were preserved. Zero model calls. |
| `d2f42f12-ea06-4773-bfa4-0049892caae6` | Owner-authorized new run, DEV API and worker `eeb3af4aa7c6678f42d618808f090a803bc8ebc2`. Four lessons and four tests with 15 questions saved in draft `4b79c9d4-d9e5-4c54-bccd-24936502e477`. Fourteen recorded native responses, 946,037 input and 41,427 output tokens. The live run paused with eight ready responses and continued through the ordinary same-job endpoint. All eight checkpoint hashes matched on completion. Wall time 35m15s including pause and operator wait. Cache, reasoning and invoice unavailable. |
| Saved final replay | All 14 request hashes reproduced within the production transport limit. Maximum complete request 378,769 of 524,288 bytes. Course digest `9ca6f3536f0bf816c6104ef38621d718bc4beb66d3225dac699b378fd78967dd`. Zero model calls. |

DEV measured 72.83% fewer recorded input and output tokens than the earlier 3,634,139-token native run on the same approved workbook. Fourteen ready calls and the workbook catalogue record count are attested. The new result does not establish an improvement in elapsed time.

**Semantic verdict: NO GO.** The engine added missing collection facts and applied three targeted question edits. The catalogue card still admits the original shortcut and other cards remain redundant. The published application remains 0.11.145. See ENG-089, the test ledger, and private exact-run receipts `engine-146/native-run-journal.md`, `metrics146-compact-continued-terminal.json`, and `native-prod-wire-continued-terminal.json`.

### 2026-11-24 — one new Luna 6 DEV run

DEV API and worker at `1d3cff024a452487c1e721e9a02b4e3e83f505b5`. The V12 bank reviewer now compares the decision tested by each card across lessons. The addressed editor receives the affected lesson text and peer cards and is instructed to solve the replacement using visible criteria. Replay of all 14 previously saved responses verified the transport and scoped input, with zero model calls. This replay is structural evidence, separate from the semantic outcome.

One new job `4efb025b-83b4-46b3-a3ae-8ad7cd70f18e`, same approved revision 521 and text checksum, same managed Luna 6 high. The run stopped after 11m58s. Recorded usage for three completed replies was 385,915 input and 11,583 output tokens. The unfinished plan-accounting lookup asked for 288 rows and timed out with HTTP 503. A zero-call replay matched the wire hash at 1,420,306 bytes, exceeding the production cap. Usage for the incomplete request is unknown. No draft exists, no approval was repeated, and the job was retained without a second submission. Outcome NO GO, ENG-090. Production API remained 0.11.145 with frontend 0.11.147.
## CHG-DOCX-EMBEDDED-XLSX — 2026-11-24

**Proposed.** ENG-032 retained embedded lesson illustrations, but it did not
interpret an editable workbook represented as a Word OLE object with an EMF
preview. No previous accepted path for this object type was found. The ordinary
source-review worker calls `extract_native_source` before preparing source
blocks. The original client DOCX deterministically fails there.

Read the attested internal XLSX relationship as a workbook within the existing
DOCX extractor. Keep the worksheet's content at the object position as a table
with workbook and sheet provenance. Reuse spreadsheet conversion bounds and
cell formatting. Cover unsupported objects, linked content, formulas and
drawings without flattening or running them. Preserve source file identity,
approval and other native document extractors. Local admission and block
coverage first, using synthetic fixtures and the original unmodified DOCX.
No provider requests are planned for this replay.

**Local verification.** ENG-091 reproduced on the saved original before the
change. The corrected extractor returned 106 blocks, two tables and 38
populated cells in the embedded worksheet. The prepared source preserved the
embedded table and its original location among 104 nonblank source blocks.
The part selection used a deterministic fixture. No model or vision calls, no
asset uploads, and no writes to a tenant. DEV and production acceptance pending.

Focused extraction, preparation, Excel, presentation, and source review: 121
tests passed. Extractor file SHA-256 prefix `79dd81330f55`; embedded workbook
reader SHA-256 prefix `b6c146d115ca`.

## CHG-SOURCE-EDIT-FINALIZE — ENG-092 local correction, 2026-11-24

Agreement is compiled against the same exact original spans. Optional automatic edits that fail the renderer contract or overlap each other are recorded as withheld. The independent findings and valid disjoint edits remain available for the methodologist. Synthetic retained-block regression reproduces the old exception and passes without calling the model. Production observation identifies the failing contract and phase, not the exact retained customer edit. No rollout or customer write occurred.

## CHG-BOUNDED-JOINT-EDITOR-20261124 — late editorial stage on large courses

Reproduced locally after pinning the same approved DEV source. All 31
retained producer responses decoded and matched their original stage groups.
The next request matched the retired whole-course request group exactly.
Its model-facing messages contained 819,483 UTF-8 bytes, 14 lessons, 56
cards and 59 distinct material findings. The original live provider attempt
returned a 503 timeout. Retained prior failures and quality findings are in
the 2026-11-24 Lombard source and lesson evidence.

New native V12 jobs pin the scoped editorial projection at admission.
Historical jobs keep their original request identity. The overall source
review still finds missing content. For large courses, each rewrite uses
two owned lessons, their source passages, the corresponding application
decisions and findings, and the course outline. The same application
validates and combines the returned edits. Validated DEV timeout recovery
preserves the original rejection and all completed receipts. It only
accepts the exact managed V12 job, source, custody and prior course-level
review. It may reach the new bounded stage only after replaying the entire
completed prefix and may never dispatch the retired request.

Actual saved-source replay with deterministic empty-edit fixtures reached
seven joint requests. All 14 lessons, 56 cards and 59 findings were
covered. Largest recorded model-message payload 188,248 bytes
(77.0% below the prior 819,483-byte request). Local replay uncovered a
second defect during the final review: the common context carried a blank
separator with no source alias. The projection now omits only blank
separators with a null alias. Nonblank source with an unowned alias remains
invalid. Final bank-review request construction reached 485,947 bytes.
No model queries were sent in this test. Content quality and production
acceptance require the live course results.

Scope of runtime acceptance: latest four distinct uploaded Lombard files,
using exact verified copies in the isolated DEV QA tenant and only the
already-paid managed Luna 6 route. Preserve completed stages and avoid
changing the client tenant. Record the eventual result of each document,
model identity, elapsed time, known usage and any unknown attempt.

The disclosure guide's DEV document held revision 12 in the old worker
claim. The exact same prepared text-only source had two completed request
receipts and one last committed text-request intent without a completion.
The upload endpoint correctly rejected a duplicate of the same blob.
The source-review command can now record the stale owned text attempt as
unknown, then continue the same document following an explicit
acknowledgement. It verifies the owning actor, preparation binding,
claim, source revision, the one pending initial intent and the absence
of visual assets. Old replies and the unknown-cost event remain recorded.
The ordinary API and existing acknowledgement control handle this case.
57 source-review focused tests passed before DEV rollout.

### CHG-SCOPED-EDITOR-COMPANION-SOURCE-20261125

The already-saved rules course exposed a recurrence recorded under QA-001:
the first scoped editor replaced an assessment whose key required unconditional
spouse consent. Its admissions lesson still taught the rule without the
unmarried declaration alternative. Exact offline replay found that the
literal alternative reached a different batch. The whole-course critique
and first batch had no applicable finding for that omission, and the final
assessment bank repair does not rewrite lesson prose.

Newly admitted jobs select a separate joint-editor policy. While assembling
the owned source sections, it also locates substantively overlapping
passages anywhere inside the same approved document. These are bounded
literal companion passages for the editor to compare, with the existing
source alias and provenance. This adds no separate model stage. General
similarity is navigation only, and the model must compare applicability
before proposing an edit. Source ownership, edit ownership, original
question inventory, main on-demand table route, and historical policies
remain enforced.

First offline replay used the exact 31 saved model responses with zero new
provider calls. All 14 lessons, 56 cards and 59 findings stayed in scope.
The first joint request now includes the actual alternative (129,131 bytes
versus 103,694). Largest joint request 204,519 bytes versus the original
819,483-byte monolithic request. This is evidence projection, not proof of
semantic correctness or four-course acceptance.

### CHG-COMPACT-REVIEW-WIRE-20261125

The second DEV rules course retained 33 complete stages. Its independent
course review then received a recorded HTTP 400 invalid_input. Exact
offline reconstruction matched the rejected stage identity and request hash.
The DEV connector runtime confirms a 65,536-byte schema cap. Expanded
review format 76,835 bytes repeated the same approved source alias inventory
for all 16 lesson fields.

Keep the lesson-to-source response shape and use one strict source inventory
for oversized review requests. Restore the full original alias constraints
for application validation. Reject unowned references, missing lesson
fields and any unchanged oversized review wire. Requests below the size
cap, including already completed reviews, retain their exact fingerprint.

The reconstructed first unsuccessful request shrank to 18,883 schema bytes.
Messages, job, source, route and all 33 completed response hashes stayed
the same. The local test exercised the same response under both formats
and rejected an unowned source reference. The scoped DEV recovery must
prove the exact retired request from the new compact format and replay
all completed stages before the single replacement can dispatch. Normal
production jobs do not receive this case recovery action.

### CHG-JOINT-EDITOR-OWNED-BODY-ADDRESS-20261125

The second debt settlement check retained 24 replies and one complete
HTTP 200 Luna 6 reply to the last scoped edit. The reply passed the schema
and contained three edits to the only owned lesson. The model cited the
edited BODY IDs in its five finding dispositions. The editor expected
lesson IDs for those disposition targets and rejected the complete reply.

Resolve a lesson-content disposition's owned BODY ID to its lesson.
The original receipt and scope remain intact. Keep rejecting foreign
blocks, use the normal finding and literal-quote checks, and leave
unrelated editing targets untouched. The complete managed response can
be replayed in the existing isolated DEV QA job only when the receipt,
review role, stage, wire request, pinned source, route and ownership agree.
No output text or saved scope is changed.

Reproduced from all 24 actual response checkpoints and the exact failed
request. The original 9,469-byte Luna response was validated again through
the managed transport and lawful scoped editor with zero additional inference.
The archived response reported 21,244 input and 1,834 output tokens.
Live final lesson and quiz checks remain required for this change.

### CHG-BRANCH-REVIEW-20261125

The recovered microcredit review passed the connector. Its first scoped
editor response still taught the threshold and spouse consent without
the alternative document for the unmarried case. Exact offline request
reconstruction showed that the editor received both approved alternatives
in SRC280 and SRC329 among 68 source blocks. Global critique and the
first joint edit did not flag the lesson body.

After the joint proposals, compare a bounded set of likely omitted
conditions or alternatives in the edited paragraphs. Literal companion
clauses already come from the same approved source. Language markers
and overlap select candidates only. A focused editor compares actor,
action and scope, changes only the supplied paragraph addresses, and
binds its source references to the owning lesson. The ordinary final
question-bank stages see the resulting teaching. One call per large
course when there are candidates. Prior accepted paths retain their
pinned policy. The exact DEV compact-review recovery may use the
extra step before final assessment work, preserving completed replies.

Offline replay of the real first scoped body selected both affected
paragraphs and the exact two companion references. Scope tests verify
an unchanged supported alternative, stable unrelated paragraphs and
cards, and rejection of references to another lesson. No inference
was used for these checks. Live scope and release acceptance remain open.

### ENG-075 production wire parity for the four Lombard sources

DEV retained the previously tested 8 MiB managed producer and receiver. The
production replay of the microcredit rules planner produced 677,085 UTF-8
bytes against a 524,288-byte app and live shared receiver limit. The schema
compaction fix alone does not address this wire limit.

Port the existing paired transport bound and its producer/receiver regression.
Keep the production connector default profile, authorization, model routing,
deadlines, reasoning output limits, visual limits and source text unchanged.
Require verified matching live producer and receiver before claiming production
Luna readiness for oversized documents. No inference in the boundary replay.

### Owned transport admission for branch comparison

The exact microcredit-rules DEV run retained 42 validated Luna replies, then
failed locally before the new branch comparison could claim a provider call.
A replay over all 42 original replies reproduced and isolated the rejection
at the V12 owned stage admission. The earlier mocked stage validated output
shape but had omitted the real transport gate.

Admit the branch comparison only as a V12 repair with the matching source,
base-group digest, context and draft fingerprint. Verify the full original
saved prefix through the same gate. Preserve the 42 replies and approved source.

### Retain supported branch repairs from a mixed model response

The Rules branch comparison reached Luna 6 and returned HTTP 200. It added
the missing unmarried-applicant alternative in three paragraphs. Another
proposed edit cited evidence supplied to a different lesson, which formerly
rejected the entire response. The original managed reply is retained by its
request, owner and body hashes in the existing quarantine.

Apply only independent edits with exactly scoped lesson citations. Leave
the rejected lesson's text and references unchanged. Permit this exact V12
branch role under the existing guarded retained-response protocol so the
native worker can continue without another request for the branch review.
Replaying the actual 42 validated responses plus the retained response
reached the evidence-repair stage with zero provider calls.

### Final review preserves source branches across lessons and questions

- The full Rules course completed in DEV through Luna 6 with 46 validated responses and 16 lessons / 64 questions. The quarantined branch reply was reused by exact body SHA, without another model call for that stage. The final bank review and repair completed. Reading the persisted course identified two material scope errors and a reintroduced duplicate, which blocked acceptance.
- The application lesson preserved both branches of the consent requirement, while its test card retained only one, and a later lesson still juxtaposed both branches with an unconditional refusal. The final editor had no direct handoff from its scoped companion-clause comparison.
- Carry deduplicated, already selected literal companion clauses into the existing final review and repair. The review checks each applicable case against all lesson statements and visible quiz facts. A repaired question receives its actual same-lesson peers, including peers already flagged for edits. Scope and acceptance remain model decisions over the approved source.
- Replay of the exact 44 unaffected responses reaches the amended bank review without calling the model. It measures 600,575 request bytes. Existing stage boundaries and source ownership remain intact.

- The amended whole-bank prompt still missed the consent scope in authentic Luna review. Removed that prompt-only approach. The final pass presents the model with the exact companion clauses it previously cited in accepted edits and the nearest candidate paragraphs and assessment cards. It also offers close same-lesson card pairs so repairs can preserve a useful original and replace a duplicate. The same block editor validates IDs, references, and media while the model determines whether action is needed.
- Replayed all 46 genuine responses without another model call. The 59,855-byte final request included the contradictory paragraph, the unqualified threshold question, and both 15-day cards, selected from the course and source without naming those targets in application code.
- Luna returned one paragraph edit and two card edits. Replay exposed redundant lesson citations in the typed result. The validator now accepts them only for edited lessons and only when they bind to the supplied evidence. This uses the saved answer without another model request. The threshold card gives an explicit married scenario, the lesson retains the alternative declaration, and the two 15-day questions no longer test the same decision.


## 2026-11-26 — Luna 6 route for the production smoke tenant

The live API 0.11.154 could not pin both document review and course generation to Luna for an ordinary methodologist in the production smoke tenant. The existing managed Luna route was scoped to DEV. As recorded in CHG-ASSISTANT112-SELECT, changing global provider order to validate a single operation was rejected.

The local candidate scopes AI_PRODUCTION_SMOKE_LUNA_ONLY to the existing synthetic production tenant. It requires enabled Luna 6 and connector readiness, uses the existing no-retry Luna client and keeps document embeddings on the existing private Qwen pool. A missing provider ends its operation without a paid fallback. Activation must be consistent across the API and workers. Complete or reconcile the synthetic jobs before disabling the flag.

The combined local AI-COURSE-01 and focused suite passed 785 tests. The source-review worker test confirms that only the selected production tenant passes its identity to this resolver. The isolated route tests cover disabled, offline and wrong-model Luna as well as unavailable private embeddings. No model calls, uploads, production activation, or course data changes were made.

## CHG-20261127-DOCLING-TESSERACT-SECURITY

- 2026-11-27 · ПЛАН. Перенести исправления путей растрового OCR из Tesseract 5.5.5 на Debian 5.3.0-2, без перехода на новый алгоритм разметки. Связанные записи CHG-d94ad205843d, CHG-afab37a40e28 и DOCLING-001.
- Прежний и новый маршрут сохраняют Docling 2.106.0, OSD, PNG → TSV, пакеты eng/kaz/rus и отдельное чтение чисел. Сравнение полного 5.5.5 ранее выявило перестановку текста двух колонок. Проверка кандидата сравнит Markdown через реальный HTTP-конвертер на одинаковых синтетических PDF. Обращений к внешним моделям нет.

- 2026-11-27 · DEV ПРИНЯТО. Debian-пакеты tesseract-ocr и libtesseract5 версии 5.3.0-2+kamilya2 пересобраны из Debian 5.3.0-2. SHA-256 deb соответственно 8132c7551a87303031fb956923060a312c2656c34f8a09ce1556c5b851a68d23 и 8f084b159e2b5abc33a60e0212f8c939686b96894201206cf01c05a9487beffd. В рабочем образе Docling заменены только эти пакеты. SHA-256 всех четырёх файлов языковых моделей совпали. 11/11 пар совпали полностью по ответу HTTP-конвертера, порядок шести опорных фраз двух колонок и шесть ячеек читаемой таблицы проверены по эталону. Сложная таблица теряла часть ячеек и до обновления, это сохранено в контрольном сравнении. Обращения к моделям генерации и биллинг — 0.
- 2026-11-27 · PRODUCTION. На VM126 работает образ sha256:280a89161f5342beaecbcf7d8113537a446e8293fb6b62d98bd6c886fda291b3. Активный worker документов выполнил штатный вызов конвертера для двухколоночного и казахского сканов. SHA-256 Markdown совпали с DEV. Откат: kamilya-docling:ad8eb2a4, sha256:bdb9b97696dcbb13ddd7c73fe2f5a03dd510023153873ee3a99e5cc8997555fd, /opt/kamilya-runtime/compose.before-tesseract-5.3.0-2-kamilya2.yml. Приёмка ограничена конвертацией до индексации.
- Проверки, которые потребовали корректировки: сборка man-страниц завершалась ошибкой AsciiDoc; взяты штатные man-страницы того же Debian-пакета. Legacy Docker на VM126 потребовал COPY для установки deb. Первый изолированный запуск не видел кэш моделей; повторный запуск получил точные пути HOME/HF_HOME из текущей конфигурации. Числовой критерий на сложной таблице не прошёл на обеих версиях. Его дополнили парным тестом с читаемыми порогами, количеством и пустой ячейкой.

## CHG-20261130-DOCLING-SCANNED-TABLES

- 2026-11-30 · ПЛАН. Продолжение CHG-20261127-DOCLING-TESSERACT-SECURITY и AI-SCAN-001. На сохранённом table.pdf в текущем образе Docling с сопоставлением ячеек выдаёт сетку 2×3. Без сопоставления — 5×4, почти без текста. Полностраничное OCR теряет числа, а отдельный локальный прогон по видимой сетке восстанавливает их.
- Сохранить основной Docling OCR и порядок блоков. Для найденной в скане таблицы с полной видимой сеткой сравнить два чтения чисел в пределах ячейки. Применить результат целиком только при уверенной сетке, подтверждённых числах и выигрыше в заполнении ячеек. Приёмка на неизменённых PDF, включая таблицы, тексты на трёх языках, две колонки, поворот и цифровой PDF. Внешних вызовов модели нет.

- 2026-11-30 · DEV ПРИНЯТО. Изолированный HTTP-конвертер на VM126, образ sha256:33612bb2f97259613a23541af6fd38407bcd462f3b917e081370227ca62e6a60, база sha256:280a89161f5342beaecbcf7d8113537a446e8293fb6b62d98bd6c886fda291b3. Таблицы 5×4, 6×3 и 6×3 совпали с исходным содержимым всех 56 ячеек и окружающим текстом. Восемь нетабличных контрольных ответов HTTP совпали полностью. Сквозной PDF table.pdf занял 8,953 с против прежних 8,28 с при одинаковом лимите CPU. Функциональные проверки 32 PASS. Модельных обращений и расхода нет.
- Сохранены границы первых попыток. Первый кандидат поднял складскую таблицу с 2×3 до 5×4, но пропускал бледные линии второго скана. Второй восстановил две таблицы, а процент 5.25% и его прочтение 5,25% отклонил как несовпадение. Итог сравнивает эквивалентную десятичную запись только для отдельного процента и сохраняет формулировку из ячейки. При расхождении значения или неясной сетке исходный результат остаётся в штатной проверке.
- 2026-11-30 · PRODUCTION. Переключён только Docling. Штатный worker документов вернул тот же Markdown, что в DEV, для скана складской таблицы, двухколоночного и казахского сканов. Новый контейнер 5aa4efa4201f369b7ff102640ebd71f34ddff0d2ff1311d8d265342c08b6999d, образ sha256:33612bb2f97259613a23541af6fd38407bcd462f3b917e081370227ca62e6a60. Откат: предыдущий образ с Tesseract 5.3.0-2+kamilya2 и /opt/kamilya-runtime/compose.before-table-ocr-20261130.yml. Приёмка охватила конвертацию до индексации.

## 2026-11-30 — Save searchable document text before embeddings

- Earlier production table smoke preserved the source document while all three ASUS relay routes returned 502. The conversion worker discarded the parsed search chunks when no embedding response was available. It also removed the previous search rows before a replacement text index was ready.
- Candidate stores the text and lexical search rows in one tenant-and-source-bound transaction before calling embeddings. Vectors upgrade these same row identities. Semantic search still requires verified embedding provenance. An unavailable route leaves the text ready, and the next bounded delivery reads the saved text checkpoint. The ordinary approval and course review routes are retained.
- Scope for live acceptance: the three saved synthetic table scans and a long synthetic procedure with cross-references. Compare the stored source rows, draft lessons, and every answer key while ASUS/paid embeddings are unavailable. Restore and check the vector path separately.

- DEV · 30.11.2026. API и единственный воркер проверены на 0ccadbd3, схема 0195, Docling 33612bb2 в отдельном DEV-контуре. Выключен ASUS, ключи внешних эмбеддингов отсутствуют. PostgreSQL возвращает блоки и результаты текстового поиска для всех четырёх исходников. Для другого tenant context результатов 0. Все 56 ячеек с заголовками совпали для трёх сканов. У длинной инструкции 12 блоков, контрольные отсылки и числовые пределы сохранены. После исчерпания повторов векторного индекса текст остался доступен.
- Первый запуск выявил HTTP 429 при наличии готового текста. AI admission считал фоновые reindex-задания вместе с курсами. Второй кандидат исключает из лимита и расчёта очереди только задания reindex с подтверждённым сохранением исходного текста. В живом DEV генерация принята, когда оба контрольных reindex-задания находились на стадии embedding 30%. Контрольный вектор в изолированном документе отдельно записан поверх той же строки с сохранением ID и текста. Это проверка хранения с синтетическим вектором, без вызова внешнего сервиса.
- Локально 9 199 unit-тестов прошли, 1 пропущен. Отдельный прогон AI-COURSE-01 и затронутых контрактов — 705 прошли. В ветке релиза локально проверены версия 0.11.162, Alembic epoch 0195, 78 тестов release controller и 377 SQL-проверок tenant-gate без нарушений.

### Содержательная сверка DEV

- Скан с целыми порогами, документ 344baa5d-4455-46d0-8f71-04eb897f5da4, исходная редакция утверждена без вопросов, задание abbdadb2-0495-4b21-ab29-f7bb13e1130d, черновик 698d9684-e3ae-4ed8-b2a0-87394df5939e. В уроке сохранены Pump Alpha 120/1250, Valve Bravo 135/1025, Motor Delta 0/пусто, Meter Echo 117/975, Rotor Hotel 185/525. Проверены 4 ключа. Три тренировочных примера явно задают свои числовые данные и проверяют перестановку столбцов.
- Скан с процентами, документ 2a38cfb8-b093-4b59-a287-585d18a3f1f4, исходная редакция утверждена без вопросов, задание 808158b3-7de9-4959-bd64-53feb9d0653c, черновик 0c8450f1-058d-4ccd-9d54-f1a7f2deaae8. В уроке сохранены Pump Alpha 120/12.50%, Valve Bravo 35/10.25%, Motor Delta 0/пусто, Meter Echo 17/9.75%, Rotor Hotel 85/5.25%. Проверены 4 ключа. В первом вопросе две записи одного числа, 12.50% и 12.5%, даны как разные варианты, но формулировка спрашивает о значении и не требует явно сохранить формат. Три остальных ключа однозначно подтверждены.
- Синтетическая инструкция, документ f4c9ecb2-81a3-4b2f-a71d-34f64099ba2c. В 9 разделах сохранены перекрёстные отсылки. Проверка дважды спросила про одно реальное уточнение, форму подтверждения для снятия карантина после неуспешного повтора. Подтверждён существующий порядок автора, который требует зарегистрированного подтверждения причины и сохранения карантина до его получения. Текст утверждён без изменения.

- Складской скан, документ 4a8b49b9-b401-4a57-9f10-878f48e35fe6. Luna сначала отнесла весь материал к служебному, несмотря на правило сверки. Методист выбрал тот же раздел штатным действием. Исходные 20 ячеек сохранены, утверждена редакция 29. Задание 9d41278f-1696-4895-9f6f-976253177807, черновик 76ec86a9-7e4d-4534-847e-df5fa03e2ae8. В уроке таблица целиком совпала со сканом, включая минус у A-017 и пустой порог при количестве 0 у C-104. Сверены все 4 однозначных ключа.
- Задание длинной инструкции 84c967ba-03ad-40c8-b485-fc305fd9b95a остановилось на 83% с сохранёнными 20 из 22 этапов и статусом generation_interrupted. Штатный resume принят по тому же ID без создания второго задания.
- Миграция 0195 прошла downgrade до 0194 и повторный upgrade в отдельной копии схемы на DEV. FORCE RLS сохранён, временная база удалена. Python quality baseline пакета прошёл после уточнения аннотаций в ветке кандидата.

- Длинная инструкция после штатного продолжения · 9 уроков, 35 вопросов, черновик 71ce93be-5ac9-4db4-a81a-feda836e0911. Полное время задания 20 мин 02 с с остановкой и ожиданием воркера. Сверены роли, порядок допуска, пределы M-31 12 мин / −0,8…+0,8 кПа и M-74 18 мин / −1,4…+1,4 кПа, единственный разрешённый повтор, обе записи, основания карантина и подписанный допуск. Правила сохранены в уроках. В первом вопросе урока о карантине приёмщику приписано оформление перевода, хотя решение и перевод закреплены за старшим смены. Рядом встречается формулировка «оставить модуль в карантине» без указания в условии, что его уже туда перевели. Ключи о передаче фото и запрете повтора соответствуют источнику, вводные к карточкам требуют редакторской правки.
- Фактический учёт успешных ответов генерации Luna 6 на точных ID. Складской скан 7 стадий, 106 644 входных / 8 741 выходных токенов. Целые пороги 8 стадий, 124 194 / 12 396. Проценты 7 стадий, 108 188 / 7 209. Длинная инструкция 27 стадий, 478 731 / 49 654. Во всех четырёх заданиях число уникальных сохранённых стадий совпало с числом валидированных ответов модели. Учёт касается валидированных ответов, неизвестные попытки в суммы не включались.
- Фактический учёт сохранённых ответов проверки источника Luna 6. Складской скан после выбора части 2 ответа, 21 603 / 306 токенов, первая неудачная классификация сохранена отдельно и не входит в эту сумму. Целые пороги 5 ответов, 57 334 / 1 140. Проценты 5 ответов, 57 283 / 1 372. Инструкция 3 ответа, 38 263 / 2 669.
- Решение. Сохранение текста и работа без эмбеддингов подтверждены. Все четыре черновика получены, сверены 12 уроков и 47 вопросов. Пакет 0.11.162 подготовлен локально. Production не переключён из-за неоднозначного числового вопроса и замечаний к карточкам о карантине. Контрольные документы очереди удалены через штатный API, получен 404 для обоих. Восстановлены исходные контейнеры API и воркера DEV, временный Docling остановлен, совместимая схема 0195 и четыре черновика сохранены в DEV.

## 2026-11-30 — Исправление формулировок карточек и исключения складского скана

- Сохранили исходные провалы выше. Повторная приёмка использует уже созданные уроки и закреплённый источник. Этапы построения плана и написания уроков исключены из запуска.
- Итоговый редактор V12 проверяет основания каждого задания отдельно от правильного ключа. Исполнитель, лицо, принимающее решение, получатель и автор записи сверяются с источником. Начальное состояние должно быть задано в карточке, если от него зависит следующий шаг. Эквивалентные проценты автоматически направляются в штатную адресную правку даже при пропуске редактора.
- Если классификатор исключил весь источник, проводится одна независимая проверка ролей по тем же сохранённым блокам. Переопределяются только роли и описание границ уже принятого разбиения. ID, диапазоны, исходные блоки и распознанные изображения сохраняются. Подтверждённое административное содержание по-прежнему не выбирается автоматически.
- CodeGraph в предыдущем изолированном снимке подтвердил, что production-генератор вызывает редактор V12, а подготовку документа вызывает штатная проверка источника. Перед правкой проверены те же связи в коде новой ветки. Два локальных теста воспроизвели пропуск эквивалентного ответа и отсутствие повторной оценки полностью исключённого документа. После исправления 116 целевых тестов и Python baseline прошли.
- Сохранённый ответ редактора по инструкции упомянул одну из двух карточек как дубль. Повторная проверка всего курса с дополненной инструкцией опять пропустила распределение ролей и начальное состояние, исправив другую дублирующую карточку. Этот результат сохранён со статусом NO-GO. Прогон эквивалентного процента и переклассификация склада на Luna 6 прошли. Исследовательский запуск процента с ошибкой обвязки успел получить 15 138 входных и 1 045 выходных токенов. Повторная принятая проверка процента: 15 139/954, правка 16 483/951. Склад: 10 553/222. Инструкция, непринятый первый проход: 31 922/7 015 и 29 694/1 651.
- После первого прогона добавлена отдельная проверка предпосылок. Она получает утверждённый источник и видимые карточки без уроков, объяснений и ключей. Её замечания поступают в ту же штатную адресную правку. При проверке на сохранённых черновиках уже полученный общий ответ редактора может быть использован повторно при точном совпадении отпечатка запроса.
- Отдельная проверка обнаружила неверную роль приёмщика. В другой карточке она зафиксировала отсутствие подтверждения, но приняла его за достаточное описание текущего состояния модуля. Следующая редакция проверяет противоположный случай для каждого варианта, который требует уже установленного статуса: остаются ли факты в условии верны, если этот статус ещё не наступил, и меняет ли это допустимое действие. Это проверка предпосылки действия по источнику без специальных правил для карантина.
- DEV на редакции 8cc80193. Независимый проход нашёл обе исходные ошибки, адресный редактор обновил шесть карточек. Все девять уроков совпали побайтово, прочие карточки сохранились. Сверка с §2 и §6 выявила ещё одну проблему в правке роли: приёмщик должен передать материалы старшему смены на этапе обнаружения несоответствия, а правка задала перевод в карантин как уже выполненный. Уточнение внесено в инструкцию адресного редактора. Для контрольного повторения этой правки сохранены и переиспользуются оба ответа проверяющих.
- Токены вход/выход на известных стадиях DEV. Проценты после отдельной проверки предпосылок 14 422/1 035 и 16 487/1 096. Инструкция, контроль исправления роли 26 972/5 656 и 30 636/1 973. Инструкция на 8cc80193 27 089/7 187 и 33 200/3 847. Проценты на 8cc80193 14 533/1 644 и 16 481/1 201. Показания относятся к валидным полученным ответам. Общий аудит переиспользован, итоговые количества не включают первую проверку по неподтверждённой обвязке потокового отчёта.
- Приёмка ea0ed002 на изолированном воркере DEV через Luna 6. Повторно использованы полные ответы обоих проверяющих с точным отпечатком входа. По длинной инструкции выполнена одна свежая адресная правка (33 262/4 349), сверены все шесть изменённых карточек. Перевод в карантин выполняет старший смены, приёмщик передаёт материалы. В вопросе о сохранении карантина явно сказано, что перевод состоялся и подтверждение ещё отсутствует. По процентной таблице одна правка (16 543/1 063), значение 12.50% с точностью из строки, равнозначного неверного варианта нет. Складской скан переклассифицирован в учебный с теми же двумя исходными блоками без повторного OCR и запроса изображений. Все десять уроков в двух проверяемых курсах совпали побайтово. Сохранённые черновики и утверждённые источники читались по исходным ID, правки проверены в памяти. Полная серия API 9 203 pass/1 skip на отдельной проверке предпосылок, 66 целевых проверок и release-contract PASS после окончательной правки.

## 2026-11-30 — Эмбеддинги без зависимости от ASUS Qwen

- В production 0.11.162 проверены фактические настройки воркера. Прежняя цепочка включала три модели Voyage 4, три адреса ASUS Qwen и Cohere. Все три адреса ASUS вернули HTTP 502. В изолированном DEV ключи Voyage и Cohere отсутствуют. Тестовый production-тенант использует отдельную цепочку и по-прежнему не получает общие ключи.
- С production-воркера выполнено по одному разрешённому синтетическому запросу штатными адаптерами. Voyage 4 Lite и Cohere Embed v4.0 вернули по одному вектору из 1024 чисел. Для существующего столбца в обоих случаях использовано дополнение до 4096. Идентификаторы пространств различны. Клиентский текст в пробах не использовался.
- ASUS Qwen отключён в настройках по умолчанию и в примере конфигурации. Для DEV с прежним явным значением требуется выставить `ASUS_EMBEDDINGS_ENABLED=false`. Генеративные модели отделены от этой настройки. Без доступной векторизации действует сохранение текста и поиск по нему из 0.11.162.
- Локальная проверка цепочки эмбеддингов, изоляции тестового тенанта и контракта релиза: 101 тест прошёл. В выпуске 0.11.163 сохраняется схема 0195.
- В DEV 0.11.162 с явно отключёнными эмбеддингами ASUS новый синтетический документ перешёл в `partial`. Сохранён один исходный блок с порогом 8 bar. По текстовому запросу найден этот блок, проверка под другим тенантом дала ноль совпадений. Контрольный документ удалён штатным способом с подтверждением HTTP 404.
- CodeGraph указал на отдельную инициализацию эмбеддингов для сохранённых заданий Evidence V2. При отсутствии провайдера этот маршрут теперь передаёт управление существующему режиму без векторов, сохраняя основную генерацию. Проверка охватывает и отсутствие провайдера, и отказ при выполнении запроса.

## 2026-11-30 — Локальный резерв эмбеддингов BGE-M3

- На VM126 сопоставили BGE-M3 INT8 и E5 Small на одном наборе из 44 прикладных запросов. BGE-M3 нашёл целевой фрагмент в первых трёх результатах в 44 случаях, E5 в 34. Все 16 новых запросов между русским и казахским прошли у BGE-M3, в том числе примеры с похожими правилами и разными ответственными.
- BGE-M3 доступен как последний провайдер после Voyage и Cohere. Для тестового production-тенанта используются только частные маршруты. 1024-мерные векторы BGE имеют отдельное происхождение. Несовместимый размер или недоступность сервиса оставляют механизм сохранения текста в силе.
- В изолированном DEV процесс на CPU вернул векторы для русского и казахского входов и отклонил пустой ввод. Порт доступен только внутри сети DEV. В локальном наборе, включая перебор доступности Voyage, Cohere и BGE, прошли 176 тестов.
- На фиксированной выборке Belebele из 220 казахских запросов к русским источникам BGE-M3 нашёл 210 целевых фрагментов в первых пяти результатах, E5 Small нашёл 176. Из 44 прежних пропусков E5 восстановлены 36. Два совпадения, которые E5 выдавал в первых пяти результатах, BGE-M3 в эту пятёрку не вернул. В прикладном наборе BGE-M3 давал первый результат в 41 из 44 случаев, E5 Small — в 29 из 44.
- Синтетические DEV-документы «Проверка гидравлики» (RU) и «Қойма қауіпсіздігі / Безопасность склада» (KK/RU) получили по два вектора BGE-M3. Оба запроса на другом языке вернули нужный фрагмент первым. На русском запросе к казахскому фрагменту проверен срок 48 часов. Сверены исходная редакция, хеш текста и изоляция тенантов.
- В DEV имитировали отказ Voyage и Cohere на локальных адресах. BGE-M3 вернул вектор. Затем остановили только DEV-сервис BGE и загрузили документ «Резервная проверка». Текст сохранился и находился поиском до появления вектора. После восстановления сервиса то же задание доиндексировало документ. При первом обычном прогоне без доступной для записи папки `/app/summaries` DEV сохранил текст, но завершил задание ошибкой `reindex_failed`. Подключили каталог и повторили индексацию того же документа.
- На двух CPU пакет из восьми русских и казахских фрагментов до 1000 символов занял 12,154 секунды. Пара одновременных запросов дала один успешный ответ и один HTTP 503. Превышение лимита ввода даёт HTTP 422. В языковом тесте пик RSS процесса составил около 1,05 ГиБ.
- Production 0.11.164 подтверждён на API и пяти воркерах. Цепочка начинается с Voyage 4 Lite, затем идут Voyage 4, Voyage 4 Large, Cohere и локальный BGE-M3. В тестовом production-тенанте новый двуязычный документ получил 2/2 вектора BGE-M3 и вернул нужный казахский фрагмент первым по русскому запросу. Внешних вызовов моделей в этой проверке не было. Тестовые документы удалены после проверки. Схема 0195 и образ отката 0.11.163 подтверждены. [Выпуск 0.11.164](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46392804623)

<a id="chg-evidence-retrieval-measurement"></a>

## 2026-12-01 — Диагностический замер поиска в сохранённых заданиях Evidence V2

- Предложено. Записи от 30.11.2026 сохраняют извлечённый источник при отказе эмбеддингов и подключают BGE-M3 для индексации. В штатном Evidence V2 остался отдельный синхронный замер recall. Он заново строит векторы фактов и запросов по плану курса. Найденные им факты не участвуют в составлении уроков и тестов. Его отказ может поставить черновику статус деградации.
- Для обычных заданий планируется пропустить только диагностический замер в `pipeline.py` и явно записать пропуск в результат `evidence_engine/application.py`. Режим замера сохраняется у существующих оценочных запусков. Факты, готовые ответы, контроль источника, критерии вопросов, индексация и порядок Voyage → Cohere → BGE-M3 сохраняются.
- Контрольные случаи. Сравнить уроки, тесты, факты и предупреждения на одном сохранённом наборе ответов с замером и без него, проверить существующий сценарий несовместимых векторов и подтвердить штатный вызов pipeline без разрешения провайдера эмбеддингов. Учитывать реальные вызовы и отделять экономию этого шага от стоимости всей генерации.
- 01.12.2026. Реализовано в `7b1b5c76bb828e39d66e14ee968a3c94e9c7c53d`. CodeGraph до и после правки подтвердил связь `_run_evidence_v2_generation → generate_evidence_course`. Неиспользование результатов измерения в авторском и тестовом маршрутах сверено по исходникам. Регрессии воспроизведены на базовом коде. После правки прошли 172 целевых теста и Python quality baseline. В первом полном запуске 18 тестов остановились на общей фикстуре, которая ещё подменяла удалённый импорт фабрики эмбеддингов в pipeline. Устаревшая подмена удалена.
- 01.12.2026. Пройдено сравнение `DEV-EVIDENCE-MEASUREMENT-COMPARE-20261201` на VM126, базовый production-код `1458a44d`, кандидат `7b1b5c76`, служебные контейнеры в сети DEV. Обе стороны использовали одни и те же синтетические ответы авторской модели. Хеши материалов и статусы качества совпали. Контроль с недоступным BGE подтвердил ложную деградацию обоих старых черновиков при тех же уроках и тестах. Повторная проверка использовала изолированную учётную конфигурацию после первого запуска с отсутствующим тестовым JWT. Клиентские данные, записи БД, рабочий DEV и production в сравнении не изменялись. [ENG-093](GENERATION_ENGINE_ERRORS.md#eng-093--a-retrieval-measurement-delays-course-generation-and-can-mislabel-a-draft)

| Контрольный документ | Старая диагностика BGE-M3 INT8, факты + запросы | Новая диагностика | Сравнение материала |
| --- | ---: | ---: | --- |
| Правила рассмотрения, синтетический текст | 2 + 1, 0,450–1,340 с | 0 | 1 урок, 1 вопрос, SHA-256 совпадает. Требование проверки теста сохранено |
| Коллекции и номенклатура, синтетическая таблица | 9 + 3, 1,021–1,062 с | 0 | 3 урока, 4 вопроса, SHA-256 совпадает. Статус черновика совпадает |

Числа показывают время только снятого шага на местном BGE-M3. Внешних запросов моделей и внешнего расхода в сравнении не было. После удаления устаревшей подмены полный API unit-набор показал 9 212 passed и 1 skipped. Ветка Evidence V3 проверяется отдельно. Роллаут в production не проводился.

## 2026-12-01 — Повторное использование проверенного хеша источника в Evidence V3

- Предложено. Маршрут нового курса V3/V12 вызывает `generate_simple_course → simple_course_artifacts → _pinned_spans`. После проверки полного утверждённого текста в `_source_context` прикрепление каждой ссылки урока заново кодирует и хеширует тот же полный документ. Прежнее исправление длинных ссылок проверяет доступную длину и хеш конкретного фрагмента. Повторный хеш полного текста является отдельной работой.
- Берём SHA-256 целого текста из уже проверенного пакета привязок. Для каждой ссылки сохраняются проверка документа, редакции и границ, а также независимый хеш фактически указанного диапазона. Формат сохранённых ссылок и запросы к модели прежние. Проверка на сохранённой фикстуре V12 с несколькими ссылками и двумя уроками, отдельная проверка изменённого исходника.
- 01.12.2026. Реализовано в `cc9f1c68333fdc6e2cd7b4e5c97a931bdbd37da4`. CodeGraph подтвердил путь материализации и единственного вызывающего `_pinned_spans`. По исходникам подтверждено, что `_source_context` проверяет отпечаток утверждённого текста по отпечатку пакета до передачи в ссылки. Новый тест воспроизвёл два лишних хеша на прежнем коде. После правки прошла 61 целевая проверка.
- 01.12.2026. Изолированный DEV на VM126, `DEV-V3-SOURCE-DIGEST-COMPARE-20261201`. Сравнили итоговый черновик с проставленными привязками V12 в базовом образе 0.11.164 и с изменённым файлом кандидата. Для документа в 264 541 байт и 24 ссылок удалено 24 повторных хеширования полного документа, суммарно 6 348 984 байта. SHA-256 всего результата совпал (`708335aa7d473df1003cbea159ccfa907df700620936fe522370b87aa8011507`), все хеши диапазонов проверены. Изменённый после утверждения текст отклонён в обоих вариантах. Модели и БД не вызывались.
- 01.12.2026. Итог обеих правок: 9 213 API unit-тестов прошли, 1 пропущен. Python quality baseline и контракт релиза прошли. Служебные контейнеры удалены. Кандидат сохранён в отдельной ветке. Рабочие среды используют 0.11.164.

### 2026-12-01 — Приёмка 0.11.165 в рабочем DEV

- План сравнения: загрузка одного и того же синтетического UTF-8 Markdown на старом DEV 0.11.164 и на кандидате 0.11.165, проверка и согласование источника через штатный API, затем новый курс с уроками и тестами в тестовом тенанте. Модель реальных запросов — управляемая Luna 6 HIGH. Исходник 31 767 байт, SHA-256 `3cee4801b01350e462e855b02c9efb0262a9d374828d2e0cd6df73aa7c28ded0`. Время проверки и генерации считаются отдельно по фактическим стадиям. Денежный расход отмечается только при наличии подтверждённой метрики. Идентификаторы, ответы и промежуточные результаты хранятся в приватных материалах приёмки. Старое и новое содержание проверяется отдельно от экономии.

#### Результат сравнения в рабочем DEV · 01.12.2026

Один синтетический регламент из 10 разделов, 31 767 байт. В обоих прогонах штатная загрузка и индексация сохранили 21 блок. Два согласования оставили одинаковый утверждённый текст, SHA-256 `75c7a0680302548cdf510e165b21185aa46b473a4b1c5d7de8e3be31ec57f6ad`. Сохранено три ответа стадии проверки источника на каждый прогон. Все запросы генерации шли через Luna 6 (`gpt-6-luna`, HIGH). Время проверки измерено от постановки проверки до сохранения анализа. Время генерации измерено от создания задания до записи курса, включая одно штатное продолжение каждого задания после 79%. Время ручного согласования в таблицу не входит.

| Показатель | 0.11.164 | 0.11.165 |
| --- | ---: | ---: |
| Проверка источника | 99,462 с | 141,749 с |
| Токены проверки (вход + выход) | 47 268 + 3 335 | 47 419 + 5 775 |
| Генерация | 1 421,497 с | 1 532,969 с |
| Токены генерации (вход + выход) | 679 872 + 70 438 | 711 634 + 77 481 |
| Сумма токенов | 800 913 | 842 309 |
| Уроки / тесты / вопросы | 11 / 11 / 42 | 12 / 12 / 47 |

База `1458a44d949af566800c3b7d8b573461b03288c7`: документ `453e8a15-a240-45ce-b720-a65beda0d55f`, согласование `2e5a58bc-f110-4b6b-8489-f951db8c80d1`, задание `6f9564e3-4e5c-4b1e-9158-1e333f966383`, курс `74cba79e-1d71-44bf-a1b1-df21d7584d1f`.

Кандидат `f4abea91123eb81e9e20f7428aa26d0d76d203a0`: рабочие DEV API и воркер на этом коде, схема `0195`, версия кабинета прежняя. Документ `e595f82f-378e-40ca-ac1c-3d743ff5b178`, согласование `352b85e8-fa08-4ce2-baf2-b8862098ef44`, задание `6c52badb-a196-40ca-b708-264153e53630`, черновик `0a2055ac-15e8-41de-8825-6a80f05b9127`. Штатное продолжение использовало те же 22 сохранённых ответа. В обоих прогонах по 33 завершённых модельных стадии курса с полными счётчиками. Сверены хеши всех диапазонов источника, 11 в базе и 12 у кандидата. Результат генерации и уроки кандидата открылись в кабинете методиста при ширинах 1 440 и 390 px. На точном коде прошли 217 целевых проверок и [CI 46577625564](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46577625564).

Генерация на кандидате заняла на 111,472 с больше (+7,84%) и использовала на 38 805 токенов больше (+5,17%). Общая разница 41 396 токенов (+5,17%). Получились разные наборы уроков и вопросов. По одной паре прогонов нельзя оценить стабильное влияние на время Luna 6. Изменения работают на хешировании ссылок после ответов модели и в маршруте Evidence V2. Измеримая экономия каждого шага подтверждена выше на одинаковых сохранённых ответах.

**Решение по выпуску: NO_GO.** Кандидат технически завершил работу, но сохранил девять групп вопросов, проверяющих те же решения. В уроке об осмотре помещения две пары карточек повторяют действия при воде и при сухом полу. В урок о ведении записей попал вопрос о ключах от щита, хотя это условие преподаётся в другом уроке. Базовый прогон тоже показал повторы, его редакторская проверка оставила явное замечание. У кандидата редактор заменил отмеченные повторы новыми и закрыл замечания без проверки итогового банка. Состояния карточек до и после подтверждены отпечатками сохранённого ответа, без дополнительных вызовов модели. [ENG-094](GENERATION_ENGINE_ERRORS.md#eng-094--редактор-заменяет-повторы-новыми-повторами).

Исходник и черновик кандидата сохранены в тестовом тенанте для повторной проверки редактора. Служебные доказательства в `.release-evidence/evidence-165`, результаты обоих прогонов, отклонённые группы `candidate-question-regression.json` и статус `dev-release-acceptance.json`. Версия 0.11.164 подтверждена в production. Пакет 0.11.165 в production не развёртывался.


### 2026-12-01 — Предотвращение повторов после редакторской правки тестов

- Предложено по ENG-094 и связанному ENG-089. Путь V12 дополнительно передаёт редактору соседние карточки и тексты уроков через `call_stage`; прежняя запись описывала только базовую сборку запроса V10. Проекция V12 сохраняет оба поля. Модель всё равно вернула повторы и закрыла замечания по факту изменения, а применение не сравнило новую карточку с итоговым банком.
- Матрица переноса. Уже сохранённые запросы и промежуточные ответы, прежние V10/V11, источник, уроки, цитаты, ключи, проверка полномочий на карточки и хранение результата сохраняют свои контракты. V12 проверяет новые замены по текущему полному банку. При повторе одна адресная правка получает точную конфликтующую пару, собственный урок и сохранённые соседние карточки. Сохраняет хорошие карточки и закрывает только действительно применённые правки. Неустранённый конфликт остаётся замечанием к черновику. Проверка не создаёт новый вопрос к источнику.
- Контрольные данные. Восстановленный банк до и после редактора из задания `6c52badb-a196-40ca-b708-264153e53630`, черновик `0a2055ac-15e8-41de-8825-6a80f05b9127`. Сравнить девять групп повторов, вопрос про ключи в чужом уроке, границы 2,4 бар, 20 и 60 секунд, 68 °C и 48 часов. Сначала локальный контроль на сохранённом ответе, затем рабочий DEV через Luna 6.

- Реализовано. Локальное воспроизведение вернуло все 10 конфликтующих замен из 9 групп на сохранённой паре банков. Сверены оригинальные отпечатки обеих редакций. Новые запросы к модели отсутствовали. Для адресной второй попытки проверяется цитата именно из текста своего урока, чужие карточки не применяются. Правила 2,3 и 2,4 бар остаются самостоятельными случаями.

- Рабочий DEV 0.11.166, исходник нового контрольного документа `0d323f33-44af-424c-8b25-73eff8e1385d`, согласование `5015c1c2-3e46-4530-acdf-493426647ce8`, задание `86b7ed2e-3410-4924-8cc5-a4d2229ee21f`, курс `3839ea29-98e8-4677-9413-fbd89862fd0d`. Проверка источника 43,336 с и 33 846 токенов по трём ответам, генерация 439,033 с и 238 950 токенов по 14 ответам Luna 6 HIGH. 4 урока, 4 теста, 16 вопросов и 7 сверенных ссылок. Черновик выявил отдельный дефект ENG-095. Сохранённый ответ редактора содержит четыре адресные правки и те же привязки в другом порядке. Прежний код отклонил весь пакет.
- ENG-095. В V12 нормализуется только порядок полных, побайтно совпадающих записей привязок по урокам. Порядок и значения ссылок внутри каждой записи строго проверяются. Дубли, пропуски, подмена ссылок и чужие уроки отклоняются прежним контролем. Для приёмки использовать сохранённый ответ 46c0958e68214f676dd48883670c33190a177d200bcb0d283307321494c0e0a3.

- ENG-094, адресный DEV-контроль `e96247a7-b40d-4c91-8b67-108fbf7e185a` на согласованном документе предыдущего прогона. Luna 6 HIGH, 127,350 с и 56 345 токенов, ответ `ae633e9dc87603dfce5602a0fde289f3c02e82eaf57af5bbd447081ddd39a289`. Один пригодный ответ из 10, остальные удержаны. Содержательно проверены случаи, где редактор цитировал исходник вместо фразы собственного урока и повторно выбрал уже проверяемое действие. Первая проба `5dc61e9c-7852-4009-85c1-c5631592126e` потеряла выдачу из-за лимита в 50 строк служебного readback. Её содержательный результат и расход неизвестны. Для следующей пробы результат сохранён в файле на DEV.
- Предложено. Адресная правка получает пронумерованные дословные фрагменты своих уроков, уже занятые проверяемые решения, исходные правила этих уроков и только относящиеся к её карточкам замечания. Выбранный фрагмент связывается с конкретной карточкой серверным идентификатором. Принятая форма исходника и адресные проверки результата сохраняются. Готовые уроки остаются прежними. Новая проба проверяет изменение разметки и контекста, а не повторяет прежний запрос.

- Контроль с фрагментами урока `9dabf6a0-1f00-4e7f-90b6-13a67566a956`, Luna 6 HIGH, 159,373 с, 50 024 токена, ответ `627363e616725d7cd6dbbcf2809a67313f6a7638984f33ad674dd026337478c0`. Из 10 замен предложена одна. В девяти случаях модель оценила старую карточку до неудачной правки и записала ALREADY_SATISFIED. В адресном запросе основной карточкой назначаем именно текущую конфликтующую замену, сохраняем её владельца и возвращаем краткую исходную причину замечания без рекомендации, которая могла породить новый повтор. Для неразрешимого конфликта отмечаем UNRESOLVED.

- Контроль `d801ae7d-e3b1-43b7-9c03-664ea6cc8296`, Luna 6 HIGH, 134,421 с, 49 749 токенов, ответ `a33e9dedc295490130daa7189a5a34bac04ba6a81c245836ff23e611243c927b`. Прежний алгоритм принял 10 из 10, но при чтении семь карточек проверяли ту же читаемость, время и соответствие записи наблюдению. Ссылки на разные разделы и номера форм скрыли повтор. Решение по выпуску приостановлено. Добавлена сверка замен между разделами с нормализацией номеров форм. Числовые условия и лимиты сохраняются. Вторая правка получает специфичные для своего урока фрагменты с приоритетом триггеров, исключений и допустимых действий. Повторная проверка использует тот же сохранённый курс без генерации готовых уроков.

- Контроль `1000c740-8052-4bf3-8eee-9f49def818cd`, Luna 6 HIGH, 132,315 с, 48 701 токен, ответ `c1eaa44557f1adbf5d75c2df089f998a5fab57fc755d68b3862314f6de66689e`. Во всех трёх предложенных заменах были допустимые ссылки на свой урок, но без квадратных скобок. При проверке распознаётся идентификатор с сохранением проверки принадлежности уроку и использования только одного фрагмента. Отдельный контроль всех 21 пар в группе семи повторов подтверждает распознавание общей проверяемой процедуры при разных источниках и перефразировке объяснения. Редактору разрешено выбрать самостоятельное практическое решение внутри уже проверяемой процедуры, когда конкретные условия или действия различаются. Иначе конфликт остаётся открытым. Скрытие замечаний и замена готовых уроков исключены.

- Контроль `b88d54a1-f12c-49e7-9910-297c67b8b528`, Luna 6 HIGH, 219,174 с, 53 597 токенов, ответ `64988af4807cb8a3f549accd80c4478336852849e20a2a4a51297d611ea9bcea`. Применены восемь замен без изменения 12 уроков. При чтении выявлены два варианта одного правила о пустом поле и повтор решения о времени передачи участка с добавленными часами примера. В результате осталось четыре открытых замечания. Этот результат не принят. Сохранён ответ целиком. Добавлены регрессии для обоих случаев. При подборе фрагментов движок учитывает перефразирование общего правила в разных уроках, а при сверке времени различает часы в примере и значение, заданное правилом. Целевые тесты учитывают границы, заданные источником.

- Контроль `4c550c1a-0d10-49f8-bc95-a539a04b403b`, Luna 6 HIGH, 115,710 с, 41 452 токена, ответ `e97db3ef1b1806ee62312c74c005a0644e92d8e9ee58e2856b8a9095dd1a6cd3`. Повтор сохранённого ответа обнаружил на рабочем DEV обе ранее пропущенные группы без вызова модели. Сохранили пять удачных замен, модель получила оставшиеся пять карточек, три прошли технические проверки. В полном банке одна новая карточка о времени передачи повторила карточку из другого урока, где к тому же действию добавлена проверка записи. Два других замечания остались открытыми. Новый узкий этап проверяет предложенные замены по конечному банку независимо от редактора. Он получает формулировки и правильные ответы, не может вносить правки и вызывается только после обнаруженного повтора и получения пригодной замены. Отказ или неполный ответ не закрывает замечание.

- Независимый контроль `dc83c487-900e-4c4e-bffd-5b4045f3c0ee`, Luna 6 HIGH, 61,688 с, 25 263 токена, ответ `625954de982fa33c91857356dcba67bbd2b12f0675bceefc13af18e8781fd8bf`. Повторная генерация отсутствовала. Проверяющий правильно нашёл повтор времени передачи и ошибочно объединил разные действия с удостоверением и разные условия повторного допуска. Замечание привязывается к проверяемому вопросу и реальной карточке из конечного банка. Вердикт о повторе должен подтверждаться пересечением правильных ответов. Разные необходимые условия и действия проверяются раздельно. Неадресный или неполный вердикт сохраняет замечание открытым.

- Рабочий DEV 0.11.166, исходный SHA `9b797b7baf576714eeeacb35e4c14868ddfa4293`. Повтор ответа проверки подтвердил верный отказ для дубликата времени передачи и сохранение двух разных решений. Вызовов модели в повторе не было. На сохранённом курсе удалось применить семь из десяти адресных замен, три конфликтующих случая остались открыты. Все 12 уроков и остальные карточки сохранены. Новый синтетический регламент медиатеки (12 148 байт), документ `c92930f1-faad-4e62-acf4-6f4042417fda`, согласование `98c70e85-180b-4aa2-abbb-399591f6aaee`, задание `8094a588-9b7c-4d7c-9550-d3112d5920ef`, черновик `203b8654-c883-4103-bb23-8c7089c1942b`. Проверка источника через Luna 6, 37 157 входных и 2 575 выходных токенов по 3 ответам, без правок текста и вопросов к источнику. Генерация 694,533 с, 370 862 входных и 33 854 выходных токена по 22 ответам Luna 6. 7 уроков, 7 тестов, 28 вопросов. Проверены содержание, однозначность ключей, принадлежность всех 28 цитат согласованному тексту и четыре адресные правки ролей и условий. Осталось штатное одобрение методистом. Результат и редактор открылись при ширинах 1440 и 390 px.

### 2026-12-01 — Выпуск 0.11.166 и проверка в production

- Пакет включает две доработки Evidence V2/V3, контроль повторов ENG-094 и обработку порядка привязок ENG-095. Прошли 179 целевых тестов, штатная проверка Python и точный [CI 46597491255](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46597491255). На итоговом коде сохранённый ответ ENG-095 применил четыре правки вопросов. Тексты уроков, исходный порядок привязок и 12 соседних вопросов сохранены.
- По [защищённому выпуску 46600169969](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46600169969) API и все пять воркеров работают на SHA `9b797b7baf576714eeeacb35e4c14868ddfa4293`, образ `ghcr.io/kamillalmscrm/kamilya-api@sha256:7d51b226b2be752ed63582df35c0e51c75b65c92f058ce564c37f5f41d10073d`, слот blue. CT125 остался на ревизии `0195`. Подтверждены публичный API, проверка работоспособности и откат на 0.11.164. Пробное восстановление зашифрованной копии успешно.
- Штатный сценарий production в тестовом тенанте. Документ `b96829ac-9b46-4508-b87c-87906c22ecf4`, согласование `a79daf23-d9fc-4e03-9b8a-7c6867f2bf3f`, задание `04a490ae-84f4-4793-8c51-a1158a4fa990`, черновик `bf93dad6-19bf-424e-b656-4342b9fe7a31`. Проверка источника через Luna 6 заняла 15,865 с и 31 376 токенов по трём ответам. Утверждённый текст совпал с загруженным по SHA-256. Генерация через Luna 6 заняла 106,365 с, 95 553 входных и 4 130 выходных токенов по семи ответам. Сверены один урок, тест, все четыре ключа и пояснения. Результат задания и редактор подтверждены при ширинах 1440 и 390 px. Тестовый черновик и документ удалены штатным API, удаление подтверждено в 12:47:58 по времени владельца.

Сквозные замеры медиатеки в DEV, складского теста в production и исходного сравнения 0.11.164/0.11.165 относятся к разным материалам. Экономия двух шагов Evidence подтверждена отдельными сравнениями на одинаковых сохранённых данных.

### 2026-12-01 — Основание ответа на вопрос о частично выполненной проверке

- Предложено по [ENG-094](GENERATION_ENGINE_ERRORS.md#eng-094--редактор-заменяет-повторы-новыми-повторами). Возвращён банк из 12 уроков и 47 вопросов с отпечатком `67b8d6a6cda429bb8419efa5ed445dfc5849c75b18115075368ca4732eea1e52`. Для карточки `question-ebec85a62354fdd53854998f` в уроке о предпусковом осмотре есть конкретный сценарий проверки помещения и правило отмечать только выполненное. Последнее повторяется в соседних уроках, поэтому текущая проекция исключает его из списка доступных оснований. Из одного сценария нельзя вывести правильный ответ о заполнении листа.
- Предлагается передавать повторяющийся фрагмент как дополнительное основание. Основное основание должно принадлежать целевому уроку и указывать на конкретный навык. Дополнительное основание также проверяется по этому уроку. Сохраняются проверка цитаты из утверждённого источника, сверка итогового банка, одна адресная попытка при повторе и независимая проверка замены. Проекция меняется только на пути уже обнаруженного повтора в V12. V10 и V11 сохраняют прежний запрос.
- Контрольные случаи: собственный основной и дополнительный фрагменты, дополнительный фрагмент другого урока и отсутствие основного фрагмента. Проверка на сохранённом курсе должна подтвердить неизменность всех 12 уроков и остальных карточек. Если самостоятельный вопрос по материалу урока отсутствует, замечание остаётся открытым.

- Реализовано локально. Общее правило доступно как одно необязательное дополнительное основание с проверкой принадлежности уроку. Основное основание обязательно. Пройдены 182 целевых теста, Ruff и штатная проверка Python. Git-отпечаток редактора `2d739dcd7317bf4779a614ef99437b20c5dbc9c1`, SHA-256 файла, загруженного в изолированный процесс, `41364b4f2002fa2d3c45d21b76b257a187824b9ae31ef71b8ec97d36a38ce3ee`. Действующая версия DEV и production — 0.11.166 (`9b797b7baf576714eeeacb35e4c14868ddfa4293`).
- DEV, адресная обработка сохранённого банка `191a5914-ef61-466d-a529-33765f5d826e`. Luna 6 HIGH, два свежих ответа. Правка 93,140 с, 34 208 входных и 4 813 выходных токенов, ответ `ee7e817c24be51c5f25f5f37e38ef1eb6062c172b5d8667ae72bdfd842bb6135`. Независимая сверка 33,729 с, 21 953 входных и 1 665 выходных токенов, ответ `bfb532f16f94d284aedb71c04b995d9d6026bac09172692800148b0a107e278a`. Итого 126,869 с и 62 639 токенов по двум этапам. Провайдер в уже оплаченном контуре, денежный расход и токены из кэша неизвестны. Новый итоговый хеш `e29b5df407080c8f60ab882001d2c0b4a8160fc3b80e2aa22c6699d8810211ea`. Ответы и результаты сохранены в приватной папке `.release-evidence/editor-cash`.
- Содержательный вердикт LIVE — автоматическая правка не принята. Для `question-ebec85a62354fdd53854998f` предложен доступ к выключателю, уже входящий в ключ соседнего вопроса о сухом полу. Проверяющий указал совпадение. Код пропустил его: короткий ключ содержал менее четырёх общих корней. Модель сослалась только на основное основание. Для `question-be1855f7d66e4657f1dc150f` модель отбросила самостоятельное решение о роли и месте фиксации осмотра. Для `question-1ebe8504adf594ca870a7a56` независимая сверка правильно отклонила повтор времени и сохранения предыдущей записи. Все 12 уроков и 44 соседние карточки совпали с архивом.
- DEV, повтор с проверенными вручную предложениями `252c5c08-7625-4672-b8a8-c7f590e29712`. Два разных решения: кто проводит первичный осмотр и в каком листе его оформляет, что разрешено отметить в листе при частично выполненном осмотре. Для второго случая проверены конкретный сценарий урока, дополнительное правило об отметках и дословная цитата согласованного источника. Оба предложения прошли штатные проверки и применение к копии банка. Содержательный вердикт в этом повторе дан вручную. Вызовов модели 0, 12 уроков и 44 соседние карточки совпали. Остался вопрос о пустом поле ОП-1: просмотренные варианты повторяют уже проверяемые правила. Хеш результата `551b9947b9e14dee18f305502bd3aef848165c42cd2e49a41b47f30cab567a30`. Курсы в базе не изменялись.

### 2026-12-01 — Иллюстрации и вопросы кассовой инструкции

- В [ранее принятом кассовом курсе](2026-11-08-production-original-documents-acceptance.md#источники-и-согласование) проверены все 10 изображений через API production 0.11.166 в тестовом тенанте. Все вернули 200 и совпали с исходным DOCX побайтно. Оригинал с заполненными формами не загружался повторно. В архивной приёмке оригинала понадобились правки четырёх уроков и двух вопросов. Это отдельная работа прежней версии, время методиста тогда не измерялось.
- DEV 0.11.166, синтетический DOCX по четырём видам иллюстраций, 138 438 байт, SHA-256 `30d5a833a2d1c07567dbfdeeb580df9605328ef22fd205160f205c29531ee898`. Источник `af0634c1-e849-4137-88ef-3773d087c8cf`, согласование `9b7c07ca-449e-4d4a-a58c-364d3ea5fa33`, утверждённый текст `00d5e797fb35fdf482c9e80a2dcec3ee52251410ecce303424584a68d9ad0187`. Luna 6 HIGH, 11 свежих ответов проверки источника, 122 733 входных и 4 211 выходных токенов, 128,228 с. Четыре изображения распознаны, открытых вопросов к источнику и автоматических правок нет. Подготовка SHA и подробные отметки этапов в `candidate-cash-visual.json` и `candidate-cash-visual-review-private.json`.
- Генерация `b9d219ff-33c5-44f6-8113-1bd7e0c77e04`, курс `f67e5084-0cb6-4e28-bcee-b91f0c0c4bf6`. Один свежий штатный прогон, 14 ответов Luna 6 HIGH, 243 244 входных и 21 669 выходных токенов, 447,411 с. Сумма измеренных стадий 575,639 с и 429 857 токенов, денежный расход неизвестен. Проверены 4 урока, 4 теста и все 14 вопросов с ключами. Редактор самостоятельно заменил повторяющийся вопрос с ложной предпосылкой о расходном ордере. Ручная доводка оставшихся карточек — две предпосылки в вопросах и одна грамматическая ошибка. Изменены только три формулировки в этом QA-черновике, ключи и варианты совпали. Ни один урок не потребовал правки.
- Предпросмотр методиста в Chrome на 1440 и 390 px. Экран кассы, приходный и расходный ордера, кассовая книга показаны каждый в своём уроке. Все изображения реально отрисованы, байты каждой картинки совпали с соответствующим PNG из DOCX. Сохранены `candidate-cash-visual-browser-readback.json`, `cash-original-live-assets.json`, `cash-methodologist-edits.json`. Новая проверка касается синтетического аналога. Замеры оригинала и аналога не подходят для расчёта ускорения.
- В последнем [сравнении на одинаковой утверждённой редакции](#результат-сравнения-в-рабочем-dev--01122026) 0.11.165 израсходовала 842 309 токенов против 800 913 у 0.11.164. Генерация заняла 1 532,969 с против 1 421,497 с. Для последующего исправления 0.11.166 замер полного прогона на той же редакции отсутствует. Три правки кассового черновика дают число ручных действий, общее время работы методиста по ним не измерялось.

### 2026-12-01 — Короткий ключ внутри ответа существующего вопроса

- Предложено по [ENG-094](GENERATION_ENGINE_ERRORS.md#eng-094--редактор-заменяет-повторы-новыми-повторами). В сохранённом прогоне банка с хешем `67b8d6a6cda429bb8419efa5ed445dfc5849c75b18115075368ca4732eea1e52` (контроль `191a5914-ef61-466d-a529-33765f5d826e`) проверяющий назвал точную соседнюю карточку и совпадающий ответ «доступ к выключателю». V12 вызвал `refine_repeat_edits` через `complete_card_review_v10`. `_audited_repeat` проигнорировал содержательную находку из-за порога в четыре общих корня.
- Проверить узкий случай в том же уроке: короткий ответ дословно входит в ключ указанного вопроса и прямо назван проверяющим, условия задачи сопоставимы и сохранили числовые значения. Общий порог для других сравнений, проверка источника и область правок сохраняются. Использовать точные сохранённые ответы правки и независимого проверяющего, два проверенных вручную варианта, а также отрицательные примеры с другим вопросом, уроком и числовым условием. Файлы `simple_postedit_distinct.py` и `test_simple_course_editor_v10.py`. Готовые уроки и соседние карточки повторно не обрабатываются.

- Реализовано локально. Короткий ключ должен уже встречаться в тексте вопроса, входить дословно в ключ соседней карточки того же урока и быть указан проверяющим. Дополнительно сверяются контекст и числовые условия. Исходная регрессия упала до правки, затем прошла вместе с шестью защитными случаями. Прошли 312 локальных тестов и штатная проверка Python. Отпечатки Git-объектов `d37801ee6347927eeae5ccda6b36d6e8cdafa525` и `3943b356946c38d466e5fd7693b0b241e797e7de`.
- DEV без новых вызовов модели. На прежнем коде контроль `78943b1c-b675-4bcc-a4fb-9a3858a8c1ea` снова принял повтор и получил итоговый хеш `e29b5df407080c8f60ab882001d2c0b4a8160fc3b80e2aa22c6699d8810211ea`. С теми же двумя сохранёнными ответами контроль `7257074c-9e7a-493c-893c-eb4758fa386d` отклонил повтор и оставил три замечания открытыми. Хеш всего банка совпал с архивом. Все 12 уроков и 44 соседние карточки совпали. Изолированный процесс на DEV, действующий образ 0.11.166.
- План живого контроля `a15fe0eb-3aa2-491a-b52c-be9c1878ad82`. Согласованный синтетический регламент `e595f82f-378e-40ca-ac1c-3d743ff5b178`, согласование `352b85e8-fa08-4ce2-baf2-b8862098ef44`, утверждённый текст `75c7a0680302548cdf510e165b21185aa46b473a4b1c5d7de8e3be31ec57f6ad`, банк `67b8d6a6cda429bb8419efa5ed445dfc5849c75b18115075368ca4732eea1e52`. Кандидат SHA-256 модуля `ae70879f2280c6a0b1e1bdaf9e63e8f437f4950fb6aadbab04d229f3e5a32fb1`. Один свежий ответ Luna 6 HIGH для независимой сверки двух уже сформулированных вариантов. Сохранены точные границы исходника и полный банк. Авторство заново не запускается, клиентские записи не меняются.
- Живой контроль `a15fe0eb-3aa2-491a-b52c-be9c1878ad82` завершён. Один новый ответ этапа `audit`, `gpt-6-luna` HIGH, 40,998 с, 21 861 входной и 2 053 выходных токенов. Отпечаток запроса `acff5a5d72f73c766674227a868fd5d3f19cbc9f0424c7c10e5aeec5c4bf3dea`, ответ `54dbe2c8ddce1f1583d26bb0e3044cb494501f7460937514f0a2dd1fd1d4de5e`. Расход денег и токены из кэша неизвестны. Обе предложенные формулировки независимо приняты. Вручную сверены правильные ответы, опоры на урок и отличие от уже имеющейся карточки со списком проверок при сухом полу. Итог `551b9947b9e14dee18f305502bd3aef848165c42cd2e49a41b47f30cab567a30` совпал с предыдущим контролем двух замен. Одна карточка ОП-1 осталась открыта. Сохранены 12 уроков и 44 соседних вопроса. Полный ответ и сравнение в `short-key-live-private.json`. Проверен кандидат в изолированном процессе DEV. Работающие версии DEV и production не переключались.

### 2026-12-01 — Приёмка 0.11.167 в штатном контуре

- План `DEV-167-LUNA-STOCK-SMOKE`, точный SHA `6bec48904731679f65edd21a58a463442b2d8015`, VM126, DEV API и штатный воркер, схема `0195`, кабинет `648c13c82d8158ac7310114bd4602aa3c0347767`. Отдельный синтетический регламент выдачи материалов, SHA-256 фиксируется перед загрузкой. Штатная проверка и генерация одного черновика через уже оплаченную Luna 6 HIGH. Отдельно на развёрнутом модуле проигрываются сохранённые ответы ENG-094, этот повтор не вызывает модель. Условие выпуска — ключи и цитаты свежего курса сверены, повтор отклонён, точные CI и откат подтверждены. Клиентские записи, настройки провайдеров и схема данных вне пакета.
- DEV API и воркер переключены на этот SHA, контроль развёрнутого модуля отклонил известный повтор. Загрузка того же регламента вернула 409 защиты от дублей. Используется существующий утверждённый документ `7a86f86b-7aea-43a4-b7db-0b5a68f33c67`, согласование `d10e8a98-1a55-43ad-9b6b-e8d6d4054981`, SHA `d910c60a2bd41e825badc59e711b243e25af6587016ba20786b81843836e0165`. Текст и идентичность совпали с ранее принятой редакцией. API отклонил первый запрос создания курса через 409, согласование и прежний курс сохранены. Для сравнения на том же тексте задаётся штатное подтверждение повторного использования в отдельном QA-черновике.
- Штатное задание `ad2d58e4-a928-4f9c-b97d-be01b934d29c` завершено на развёрнутом 0.11.167. Курс `53b031ee-7513-41d3-a738-c68e5280fa2a`, один урок, один тест, четыре вопроса. Luna 6, 7 сохранённых ответов, 97 790 входных и 7 177 выходных токенов, 158,536 с. Использована согласованная редакция, новых вызовов на проверку источника не было. Сумма в деньгах неизвестна. Сверены условия выдачи и отказа, частичная выдача и возврат. Все четыре ключа и цитаты подтверждены. Результат и редактор открылись на ширине 1440 и 390 px. Локально 312 тестов и проверка Python прошли. DEV GO.
- Первый CI `46621109215` отклонил выпуск. Граница версии в таблице релиз-контроллера заканчивалась на 0.11.166. Для 0.11.167 срабатывало старое правило 0191, тогда как текущий Alembic head — 0195. Воспроизведено локально проверкой Alembic и тестом релиз-контроллера. Граница для 0195 дополнена версией 0.11.167 с режимом без миграции. Артефакты и клиентские записи первоначального прогона сохранены.
- Исправленный SHA `810695692b48b3244a900056938cab9c813b7cdf`: 256 контрактных тестов, 8 подтестов, проверка схемы и [полный CI](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46621706719) прошли. Развёрнутый DEV отклонил повтор на сохранённом ответе. Прежний QA-курс открылся на 1440 и 390 px на этом SHA. Байты модуля и версии backend совпадают с принятым штатным прогоном DEV, повторный вывод того же курса не заказывался. Подписанное пробное восстановление копии CT125 прошло, временная база удалена. Первый пакет обновления контроллера `46623491277` отменён до применения из-за неверного ожидаемого хеша установленного контроллера. Проверенный пакет `46623647641` установлен; независимо подтверждено, что API и воркеры production по-прежнему работают на 0.11.166 перед переключением приложения.
- План живой приёмки `PROD-167-LUNA-CRATE-SMOKE`. После точного развёртывания в synthetic production сохранить один небольшой синтетический документ, проверить и согласовать его, создать один черновик с помощью уже оплаченной Luna 6. Использовать существующий маршрут тестового тенанта и локальную векторизацию. Проверить все уроки, тесты и ключи, затем удалить только созданные в этой попытке черновик и документ. SHA файла фиксируется до загрузки; клиентские записи и настройки провайдеров не меняются.
- [Выпуск production](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46623868433) прошёл. Публичный API и пять воркеров подтвердили `810695692b48b3244a900056938cab9c813b7cdf` и образ `sha256:3f02621b0ba2582692635318024afc1b1c29fa8799bc86270df34e0a7daeef91`, слот green. CT125 независимо вернул `0195`, откат на 0.11.166 сохранён, watchdog прошёл на новом SHA. В продовом контейнере повтор с коротким ответом отклонён, а отдельное решение сохранено, 0 вызовов модели.
- Источник теста production `71b8ff60-e26c-4749-a986-cd641ec6429e`, файл SHA-256 `a990a59114f926e9575ba60c064a9cb3aa54631f2187fa6f35cbde785fa86329`, согласование `3197a1ab-b74a-426c-8f6d-897d369401c2`, утверждённый текст `7513cd43883cbd4e1b9f23ca1e111284b429ecfbd6359a060d3e1c447b3cdbc5`. Различие хеша связано только с нормализацией завершающего перевода строки. Luna 6, три ответа проверки источника, 31 160 входных и 230 выходных токенов, вопросов к источнику и автоматических правок нет. Штатное задание `7c22b0a3-4bdc-4cb8-b32e-49204c50e9a6` принято.
- Живой production-контроль принят. Проверка источника заняла 20,805 с. Генерация заняла 101,247 с от приёмки запроса до первого подтверждения завершения. Семь ответов Luna 6, 95 709 входных и 4 145 выходных токенов, счётчики полные, денежный расход неизвестен. Курс `61eacac4-1dfe-46f7-87aa-25d4d6e07957`: один урок и четыре вопроса с подтверждёнными ключами и цитатами. Сверены обычная приёмка, расхождение номеров, разрешение на перенос ящика и сведения в журнале. Страницы результата и редактора открылись при 1440 и 390 px. Удалены только синтетический черновик и документ этого прогона, подтверждено в 15:17:18 по времени владельца.

### 2026-12-01 — Причина отклонения замены вопроса

- Предложено по [ENG-094](GENERATION_ENGINE_ERRORS.md#eng-094--редактор-заменяет-повторы-новыми-повторами). В V12 запись `repeat_repair` содержит пары до исправления, список удержанных вопросов и факт вызова независимой проверки. При отклонении новой версии итоговый журнал теряет конкретный результат независимой проверки. Из карточки ОП-1 или из примера с выключателем нельзя узнать, с какой действительной карточкой совпала новая попытка, пока вручную не найдёшь старый ответ модели.
- В уже существующей записи V12 сохранить статус отклонения и проверенные идентификаторы соседних карточек по конкретному замечанию. Не добавлять модельных этапов, не менять вопросы, исходник, пользовательский текст, причину открытого статуса и политику принятия. Сырые цитаты и текст ответа модели остаются в существующем защищённом хранилище. Файлы `simple_postedit_distinct.py` и `test_simple_course_editor_v10.py`. Контроли: подтверждённый повтор, непроверяемая ссылка, ошибочный вердикт о повторе и действительно новый вопрос.
- Реализовано в отдельной ветке. Git-отпечаток модуля `9303ad52cc74f659d3a73655f7f1326c93d4712b`. Локально 56 проверок и штатный Python quality baseline прошли. На исходных двух ответах ENG-094 в изолированном процессе рабочего DEV подтверждены четыре замечания по двум замещавшим карточкам и два точных соседних ID. В банк не попала ни одна из отвергнутых правок, хеш всех 12 уроков и 47 вопросов совпал с архивом. Модель не вызывалась. Изменение не входит в пакет 0.11.167.

### 2026-12-01 — Приёмка журнала редактора 0.11.168

- План `DEV-168-LUNA-WORKSHOP`. Пакет `a502cd6fc7521922899e4969cf13240c46dc5ced` развёрнут на DEV API и воркере, схема 0195. Один новый синтетический документ, SHA-256 `2666f6fba033c43deec63c423fbf2f3a194b18080a93f0b852eaa39530696162`. Проверка источника и генерация через существующую Luna 6. Повтор сохранённых ответов ENG-094 выполняется на развёрнутом модуле без новой генерации архива. Проверяется журнал отклонений и сохранность банка, затем урок и каждый ключ свежего теста.
- На развёрнутом модуле из двух сохранённых ответов получены четыре записи об отклонении и два подтверждённых вопроса-повтора. Хеш банка из 12 уроков и 47 вопросов совпал, новых вызовов модели не было. Локально 396 тестов, Python quality baseline и проверка Alembic `0195` прошли.
- DEV-документ `592d22b3-99cf-4523-85ec-f64b082973bc`, проверка 36,110 с, три ответа Luna 6, 31 384 входных и 930 выходных токенов. Выявлено одно реальное противоречие: при отсутствии отметки и расхождении номеров одновременно документ указывал два разных места хранения. Для синтетического регламента при согласовании задан приоритет полки проверки. Заявку без отметки возвращают и при расхождении номеров.
- DEV GO. Утверждённая редакция `c69c2f42-b049-4937-9062-b70b5c98a7f2`, SHA `ceba2edffb94033f2954ad4b890428f20b471754a372abd9e9a06712373a79a5`. Задание `36527c91-7a7d-44aa-9882-4366f0a2f4b9`, курс `6d1c8ab8-73f1-43bc-b465-0c685cd8f79f`. Один урок, один тест, четыре ключа и четыре цитаты сверены с утверждённым текстом. При двойном условии верный ответ сохраняет и размещение футляра на полке, и возврат заявки. 8 ответов Luna 6, 114 764 входных и 9 191 выходной токен, 200,107 с. Счётчики полные, деньги неизвестны. Страницы результата и редактора открылись при 1440 и 390 px.
- План `PROD-168-LUNA-WAREHOUSE-SMOKE`. После подтверждения защищённого выпуска проверить запись об отклонении и сохранение самостоятельного вопроса в развёрнутом воркере без новых модельных вызовов. Один отдельный синтетический документ в постоянном QA-тенанте, входной SHA-256 `f614fca83d9c08efb9a52202e762f327e1558325be5be091fb500852eaf84225`. Проверка, согласование и генерация через действующий тестовый маршрут Luna 6. Сверить урок, ключи и цитаты, подтвердить открытие черновика в браузере, удалить только тестовые данные этого прогона.

- PROD: выпуск и проверка журнала подтверждены, приёмка качества курса частичная. Версия 0.11.168, SHA `a502cd6fc7521922899e4969cf13240c46dc5ced`, образ `sha256:e2ec6b878e0319673b1a77b11b6ec90198a28be899b0c89a8d571c3bbf62f4f2`, активный blue. API и все пять воркеров на одном образе. CT125 остаётся на 0195. Восстановление зашифрованной резервной копии подтверждено изолированной проверкой. Сохранён откат 0.11.167 `810695692b48b3244a900056938cab9c813b7cdf`. Проверка watchdog прошла. [Protected deployment](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46637094386) · [Controller upgrade](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46636796011) · [CI](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46635014483)
- Рабочий воркер записал причину отклонения и идентификатор вопроса-повтора, сохранил исходную карточку и принял самостоятельный контрольный вариант. Новых вызовов модели в повторе не было.
- Отдельный штатный прогон в синтетическом тенанте production на Luna 6. Проверка и согласование исходника `e2ffd6eb-ddab-4923-a3d3-11095f6f7879`: 20,808 с, 3 ответа, 31 279 входных и 453 выходных токенов. Утверждённая редакция `aa7ee138-ee86-4422-b078-d3cf514b9ce1`. Генерация `4af071d0-1959-4b2c-a9ce-a96307fbf663`: 176,557 с, 10 ответов, 143 283 входных и 7 359 выходных токенов. Денежный расход не измерялся. Оба урока и восемь ключей с цитатами сверены. Все ключи верны, но два урока почти одинаковые, три пары вопросов проверяют те же решения. Причина зафиксирована в [ENG-096](GENERATION_ENGINE_ERRORS.md#eng-096--план-дважды-превращает-один-блок-в-урок). Страница результата и редактор открылись на 1440 и 390 px. Черновик `40fd526b-cede-4a80-9daa-b79efe2ba30a` и синтетический документ удалены через API в 16:40:30 по местному времени, отсутствие подтверждено. Клиентские материалы не участвовали.


### 2026-12-01 — Один урок при совпадающем основном фрагменте

- [ENG-096](GENERATION_ENGINE_ERRORS.md#eng-096--план-дважды-превращает-один-блок-в-урок). Повтор в исходном плане подтвердился до авторства. План ответа `478d768c363dc0d46146ffca0b995f2dedfd6a97b07de5d151c2270abcc16f25` назначил двум урокам одинаковый основной S2 и одинаковый вспомогательный S1. В контексте этого случая сохраняется один учебный раздел с общим названием. При разных основных или вспомогательных фрагментах разделы сохраняются.
- Применяется в V12 на входе в авторство. Версия правил закрепляется у нового задания, старые задания без отметки остаются на прежних планах. Протокол фиксирует сохранённый раздел и ID объединённых разделов. Число вызовов для уже готовых частей не увеличено. Перед штатной приёмкой нужно проверить восстановление задания новой версии при откате воркера: старый валидатор не распознаёт новую отметку.
- Сохранённый ответ свёрнут с двух разделов до одного в локальном и изолированном DEV-процессе с сохранением обоих фрагментов и без вызовов модели. Контроль с разными основными фрагментами сохранил два раздела. Локально прошли 90 разных тестов, включая транспорт V12 и возобновление с уже сохранёнными ответами, а также Python quality baseline. В рабочий DEV и в production кандидат не включён.
- Навигация по коду: CodeGraph в новой рабочей копии вернул NOT_READY из-за отсутствия локального runtime. Цепочка сохранённый план → проекция V12 → авторство подтверждена по точным исходникам и тесту штатного транспорта.

### 2026-12-01 — ENG-096: штатный откат DEV и повтор при разных отсылках

- Рабочий DEV, ровно тот же регламент и тот же хеш согласованного текста. Luna 6, задание `3e66aa05-105e-4ea5-93f0-b532c5b5929d`. Таймаут воспроизведён сразу после сохранения плана и авторского ответа. Воркер 0.11.170 сменён на 0.11.169, через API возобновлено то же задание. Два готовых запроса и ответа совпали по хешам. В журнале коннектора два вызова до паузы и пять разных после неё, идентификаторы не пересекаются. Один урок и четыре разных вопроса. Рабочий DEV возвращён на чистый 0.11.170. Локально 102 теста и Python quality baseline.
- Выпущен совместимый [0.11.169](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46646225178), затем [0.11.170](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46648979840). API и все пять воркеров на 0.11.170, откат 0.11.169, схема 0195, восстановление зашифрованной копии и watchdog подтверждены. В рабочем production-воркере точный сохранённый план ENG-096 свернулся из двух разделов до одного без Luna. Контроль с разными основными фрагментами сохранил два раздела.
- Живой сквозной прогон production 0.11.170 не принят по качеству. Отдельный синтетический документ `ecc6e0f5-caf6-49f8-96fd-89e379ee84e4`, задание `4a64b3cd-2888-48f2-88be-02e633e4d67a`, черновик `a529281d-7828-4055-ae2f-b912f2d37dee`. Два урока, два теста, восемь вопросов. Оба урока учат полной процедуре, есть повторы проверки совпадения номеров и передачи после исправленной накладной. В сохранённом плане обоим разделам выдан S2, но заголовок S1 добавлен только одному. Проверка равенства всех отсылок помешала объединить одинаковую основу. Десять ответов Luna 6, 146 061 входной и 9499 выходных токенов. Результат и редактор видны при ширинах 1440 и 390 px. Черновик и исходник этого прогона удалены через API после сохранения доказательств. Технический выпуск остаётся 0.11.170, содержательная приёмка ENG-096 открыта.

### 2026-12-01 — ENG-096: объединение отсылок и отдельный повтор карточек

- Правило 0.11.172 объединяет разделы с одним и тем же основным фрагментом, сохраняя все вспомогательные отсылки. Рабочий DEV подтвердил оба сохранённых плана 0.11.168 и 0.11.170. Они дали по одному разделу с S2 и S1 без новых вызовов модели. Контроль с разными основными фрагментами сохранил два раздела. Для задания версия правила закреплена при создании. 117 целевых тестов и Python quality baseline прошли.
- Повтор на штатном DEV через Luna 6 с той же утверждённой редакцией, задание `39e5bf74-519b-4793-9cf8-4364f0359321`. Откат воркера с 0.11.172 на совместимый 0.11.171 выполнили после сохранения плана и урока. Через штатное возобновление совпали исходные хеши двух ответов. Журнал Luna подтвердил отсутствие повторных обращений по этим этапам и шесть новых вызовов для остальных стадий. Рабочий DEV вернули на чистый 0.11.172.
- Один урок, один тест и четыре правильных ключа. Содержательная приёмка теста не пройдена. Вопрос «Какие сведения кладовщик записывает в журнал?» полностью проверяется соседним вопросом о порядке действий: один неверный вариант отличается только записью номера с бирки вместо обоих номеров. Классификатор пропускает пару из-за порога в три общих значимых основы ответа, здесь их две. Точная пара и ответы сохранены для регрессии ENG-094. Публикация 0.11.171/0.11.172 не выполнялась. Действующий production 0.11.170, доступная версия отката 0.11.169.
- Browser check on clean DEV 0.11.172: the result and editor opened at 1440 and 390 px. This verifies display of the audited draft.

### 2026-12-01 — ENG-096 и ENG-094: разные решения в коротком тесте

- Сначала проверены сохранённые ответы с предыдущих версий. Два плана с одним основным фрагментом дали один раздел со всеми отсылками. В сохранённом тесте короткий вопрос об обоих номерах уже проверялся неверным вариантом полного вопроса, где изменялись только записываемые номера. Перед сохранением удалён только подтверждённый повтор. Неизменённые карточки и урок сверены. Контроли с другой ситуацией, источником или иной ошибкой в варианте сохранили оба вопроса. Повторы прошли без новых обращений к модели. Локально 122 теста и Python quality baseline.
- DEV: тот же загруженный и утверждённый регламент, задание `c4f0115c-6999-474c-8604-92ffd45437a5`. При 0.11.172 сохранились план и авторский ответ. После имитации таймаута и физического отката воркера на совместимую 0.11.171 то же задание прошло оставшиеся этапы. Два готовых ответа совпали по хешам. По журналу Luna 6 старые этапы повторно не вызывались, пять вызовов сделаны для оставшихся этапов. Один урок, один тест, четыре самостоятельных решения. Результат и редактор проверены на ширинах 1440 и 390 px. Чистый DEV-воркер возвращён на 0.11.172.
- PROD: совместимая 0.11.171 принята на API и пяти воркерах, затем выпущена 0.11.172 `906acc524b0722bc7bc85ddf23ba26152fb105e7`, образ `sha256:fb83c2c719bc3592354ec8c3b1f3d82e05c75ae615afb7f4f52dbf35c76f6c06`. Предыдущая 0.11.171 `d1792f5c25937e832705e69f17cbdc9266e1982f` доступна для отката, схема CT125 остаётся 0195. Проверены восстановление резервной копии, watchdog и повтор сохранённых ответов непосредственно на новых воркерах. [Штатный выпуск 0.11.171](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46658330432) · [Штатный выпуск 0.11.172](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46661908217) · [CI 0.11.171](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46655665851) · [CI 0.11.172](https://github.com/KamillaLMSCRM/Kamilya-NEW/actions/runs/46659339824)
- OPS-012: контроль места перед 0.11.172. Удалена одна локальная копия API без ссылок от контейнеров, `sha256:a0d4d64cd57b781256e4b193f0834c27618d3803c46c01163f27f612e8ea7777`. Восстановимость проверена по манифесту и всем 14 blob реестра. Свободное место 8.83 → 9.36 ГиБ. Все 97 контейнеров и активный выпуск подтверждены после операции. Receipt SHA-256 `a313d0f6df41e040980be34f90cdcfdc196d2eff4a69ef889d2313ed4c7c1bee`.
- Свежий production-контроль на том же регламенте в синтетическом тенанте, Luna 6. Задание `1657abc6-afa3-48bb-a75e-283ed6f4cbae`, один урок и один тест, 4 разных вопросов. Все варианты, ключи и цитаты сверены. Проверка источника заняла 21.070 с, 3 ответов, 31179 входных и 229 выходных токенов. Генерация заняла 111.682 с, 7 ответов, 96323 входных и 4364 выходных токенов. Результат и редактор открылись на 1440 и 390 px. Составной заголовок урока дважды называет приёмку и расхождение. Текст урока, четыре вопроса и ключи сверены с исходником. Синтетический черновик и исходник удалены, отсутствие подтверждено.
### 2026-12-10 — Защита опубликованных тестов от перегенерации

- Предложено. В журнале не найден аналог по `regenerate_lesson` или `regenerate_module`. Эти legacy-маршруты ставят работу в очередь для любого своего курса. При сохранении воркер заменяет записи тестов. Старые попытки ссылаются на них с каскадным удалением, а опубликованная редакция и назначения используют прежние идентификаторы.
- Ограничить запуск и выполнение курсом в черновике без публикаций. Воркер проверяет статус под блокировкой строки курса, которую использует публикация, до работы с материалами. Сохранить штатный путь черновика и скрыть действия перегенерации в истории ранее опубликованного курса. Регрессия вызывает оба маршрута с опубликованным курсом и проверяет отсутствие постановки в очередь, не обращаясь к модели.


### 2026-12-10 — CHG-NATIVE-UNIT-REVIEW-REPLAY

Предложено. В задании 242e815c сохранился отклонённый ответ DeepSeek этапа review-unit:v9 под журналом V12. Повторяющийся внешний source_fingerprint совпадает с привязкой задачи. Во внутреннем отзыве обязательный source_fingerprint отсутствует. Предыдущие ENG-087/088 и ENG-090 охватывали повтор вызова или удержание управляемых ответов Luna, а не уже записанный текст ответа обычного нативного маршрута.

Проверить восстановление только для принадлежащего заданию ответа с совпадением этапа, запроса, профиля и утверждённого источника. Разрешить одинаковый дубликат только во внешней привязке и взять пропущенное внутреннее значение из той же проверенной привязки. Обычные проверки рецензии, ссылок, черновика, сохранённых этапов, владения доставкой и финализации сохраняются. Формат запроса модели сохраняется для совместимости со старыми ключами этапов. Первичная проверка на синтетическом аналоге сохранённой формы, затем на точном удержанном этапе. Внешние вызовы на этапе воспроизведения не предусмотрены.

DEV, 10 декабря. На снимке точного задания 242e815c в отдельной базе DEV PostgreSQL штатная постановка в очередь и захват доставки прошли под lms_app. Строгая проверка приняла сохранённую рецензию, журнал сохранил ответ и перешёл к первому ещё не выполненному уроку. Хеши шести прежних записей совпали. Внешних запросов и нового курса не было. Временная база удалена. Независимый прогон по утверждённой редакции выявил тот же следующий этап. Профильные тесты пройдены, состояние production будет сверено после выпуска.

### 2026-12-11 — CHG-NATIVE-CONTENT-REVIEW-ENVELOPE

Предложено. Новый остановленный V12 обработал 21 урок и дошёл до общей проверки содержания. DeepSeek вернул полные summary и source_notes на внешнем уровне результата; остальная рецензия находится в единственном results[0]. Исправления 0.11.208–0.11.211 уже восстанавливают привязку и отдельные форматы других этапов. Здесь проверить перенос существующих полей только для review-content:v9 одного конкретного конверта, без изменения значений, подсказок или ключей сохранённых этапов. При дубле, несовпадении привязки или неполной рецензии оставить штатную остановку. Проверки контракта, редакции и источника после переноса обязательны.

Локальная регрессия сначала воспроизвела отказ конверта. После правки прошли 95 API-тестов и проверка качества Python. На действующем production вход воспроизведён без записи и вызова модели. Все 43 готовых этапа совпали, контракт принял сохранённую рецензию и дошёл до следующего этапа правки. В изолированном VPS DEV с временной базой 0202 предыдущая версия остановилась на синтетическом ответе. Кандидат сохранил черновик и на повторной доставке использовал готовые этапы, внешних вызовов не было. Временная база удалена. Первое клиентское задание к моменту проверки уже оставлено прерванным через штатное действие, новое запущено клиентом.

### 2026-12-11 — CHG-COOPERATIVE-AUTOMATIC-CONTINUATION

Предложено. Сценарий 0.11.212 на 86% остановился после итоговой рецензии, перед новым обращением к модели. Сохранённые этапы и исходный резерв сохранены. В текущем пайплайне доказанная безопасная остановка перед новым запросом записывается как обычная пауза без автоматической постановки в очередь. Прежние правила захвата, удержания неизвестного ответа и ручного продолжения остаются опорными.

Передавать номер ещё не запущенного этапа только при исчерпании времени до захвата. Перепоставлять то же задание с новым идентификатором доставки. Проверять текущую доставку, тенант, статус, отсутствие неизвестного результата и повтор той же точки без прогресса. Сохранять исходный резерв, параметры и результаты. Отказ публикации очереди оставляет штатное состояние восстановления. Синтетический контроль должен провести одну генерацию через два воркера с теми же готовыми этапами, одним сохранённым черновиком и отклонением дублей.

Проверено. В синтетическом VPS DEV прежний код остановился после первого сохранённого этапа. Кандидат через существующий DEV Valkey опубликовал доставку того же задания. Отдельная PostgreSQL-сессия дождалась фиксации новой доставки и захватила её один раз. Старый и повторный захват отклонены. Смоделирован отказ брокера, транзакция поставки откатилась. Повтор той же точки без продвижения не поставил третью доставку. Продолжение использовало готовый ответ и сохранило один черновик с одним уроком, одним тестом и тремя вопросами. Внешних вызовов модели нет, временная база удалена. Профильные тесты и проверка качества Python пройдены.

### 0.11.214 — Восстановление первой итоговой проверки вопросов

Режим первой проверки определяется по запросу и его отпечатку. Если результат принадлежит этому запросу, движок восстанавливает пропущенную копию отпечатка источника. Сохранённый результат прошёл проверку формата и версии курса. Изолированный VPS DEV воспроизвёл отказ и восстановление на тех же байтах без обращений к модели. При проверке в режиме чтения 45 этапов использовались повторно.

### 0.11.215 — Восстановление ответа проверки условий в вопросах

Изолированный VPS DEV на сохранённом ответе подтвердил восстановление без обращения к модели и отказ при подмене ссылки или значимой цели. Воспроизведение задания в режиме чтения использовало 46 прежних этапов, приняло итоговый сохранённый ответ и собрало проект из 17 уроков, 17 тестов и 68 вопросов без нового запроса к модели.

### 0.11.216 — Привязки ответа совместного редактора

Изолированный VPS DEV проверил синтетический ответ и шесть отрицательных сценариев без вызовов модели. Фактический сохранённый ответ проверен в режиме чтения на точном запросе после повторного использования 47 готовых этапов. Никаких изменений текста или адресов правок.

### 0.11.217 — Восстановление плана с пустыми разделителями

Исходный сохранённый ответ принят прежним валидатором после восстановления. Проверено на изолированном VPS DEV без запроса к модели. Подмена каталога, неизвестные ссылки и пустые фрагменты в учебном содержании продолжают отклоняться.

### 2026-12-12 — ENG-098 · проверяемое сокращение теста и продолжение этапов

Предложено до начала правок на 0.11.222. ENG-094 и ENG-096 защищают от повтора решения, но проверка первой фразы simple_final_assessment различает не все условия. Пример для повторения — «түсіруден бұрын / кейін» при общем ключе и дистракторе. В simple_branch_consistency дословные короткие условия теряются до обращения к редактору. В pending_stage_journal сверить пути свежего и сохранённого ответа по журналу отклонений. Изменить только доказуемые случаи, оставить защиту источника, привязку попытки, человеческие решения, лимиты и архив. Синтетические пары с противоположным и одинаковым условием, короткие цитаты RU/KK, обрыв при сохранении и несовместимый архив проверяются раздельно. История незавершённых заданий остаётся совместимой. Сравнение с эталоном и проверка на VPS обязательны до выпуска.

Реализовано 12.12.2026. [ТЗ и приёмка](engine-reliability-20261212.md). SHA-256 восьми изменённых модулей API по отсортированным путям, NUL и содержимому — `eff421d05fd42ba3b7cbb59a684ebb3b8a9e40e42f8803d0c510e13408fb5c8a`. В первой версии OpenCode не сохранилась проверка дистрактора, в предложенной сверке транзакции отсутствие специальной области исправления ошибочно означало отказ. Оба варианта отклонены. После доработки и ручной интеграции проверяется совпадение фактов, сохраняется открытая цель, фиксируется охват исправлений. Только новое задание получает trace_branch_scope. Существующие запросы редактора используют прежнюю выборку. Общее восстановление ответов уже действует в normalize_retained_review и оставлено без изменений. Добавлено одно чтение после неопределённой фиксации свежего ответа. Прямое восстановление архива, неподтверждённый вызов и отмена остаются под прежней защитой. Никаких новых повторов провайдера.

LOCAL — 426 проверок, отдельно 40 проверок журнала и охвата с пересечением наборов, 126 проверок выпуска. На отдельном процессе VPS DEV первые 98 тестов прошли после комплектации временного pytest. Реальные запросы движка к моделям отсутствуют, расходы на них нулевые. Работа OpenCode с кодом через локальный DeepSeek учитывается отдельно от обработки документов. Сравнительная смысловая приёмка нового пути ещё не выполнена. Информация о выпуске подтверждается отдельно по SHA.

12.12.2026. CI 48926788354 на f34668795 обнаружил несовместимость. В старых путях review_final_lesson и owned-diversity-repair результат должен восстанавливаться отдельным чтением при следующем входе. 9409 тестов прошли, 2 упали, один пропущен. До выпуска предложено ограничить немедленную сверку только закреплённой политикой V12 и повторить обе проверки без их изменения. Первые 128 тестов на VPS и проверка на временной схеме PostgreSQL до этого проходили. После имитации потери подтверждения сессия перечитывала результат. В отдельном опыте после третьего этапа V12 из журнала восстановлены один урок и три вопроса, контрольный повтор без новых вызовов.

Уточнение реализовано. pending_stage_journal.py SHA-256 4ad675f310520af0e661e9a55834621eaa5cf6bb2667d0df23e21f836a03e1ea. Для немедленной сверки обязательна закреплённая V12. Обе исходные проверки и ещё 56 локальных проверок прошли без изменений старых тестов. Вывод полного CI и VPS фиксируется за итоговым коммитом.

### 2026-12-12 · 0.11.224 · Двусторонняя проверка по утверждённому тексту

Проверены ENG-098, раздел о проверенном хеше от 01.12 и старые RuleEntity. В V12 путь generate_simple_course → simple_course_artifacts восстанавливает координаты источников, однако в финале не сохранял двустороннюю карту фраз и вопросов. Первая поставка D1 добавляет только диагностический снимок после проверки read_draft_review и сокращения теста. Новых входных полей в закреплённой политике нет. Откат читает тот же контракт. Риск смешения организации, ссылки и версии проверен отрицательными примерами.

Первая версия OpenCode на локальном ASUS меняла порядок токенов и дважды учитывала проценты. Первый поиск при пустой области допускал поиск по всему пакету. Обе версии отклонены, запрошена доработка. После повторного ревью доработаны операции сравнения, счёт процентов, равные кандидаты, неполное совпадение и учёт бюджета. Варианты навигации CodeGraph и Graphify недоступны в чистой копии. Проверены цепочка вызовов, сохранение evidence_v3, координаты решений и штатные replay-тесты. Ограничения и статусы заданы в engine-reliability-20261212.md, D1.

Внешний агент отдельно подготовил восемь синтетических контрольных предложений после фиксации первого варианта 90d4b9f6a. Проверены изменённое условие и переформулировка. В двух случаях слова-числительные не распознаны, шесть переформулировок дали изменение признаков. Публикация остановлена до тега. Вторая доработка добавляет словарь числительных, неделю и проверку устойчивого окружения изменённого участка. Перестановка слов и неясная связь не подтверждают совпадение и не получают статус локального изменения. На тех же восьми примерах после настройки 8 из 8 изменений обнаружены, 7 переформулировок остались неопределёнными, одна без связи. Контроль после настройки нельзя считать слепым.

### 2026-12-12 · 0.11.225 · Независимая проверка вопросов

В V12 отдельная проверка предпосылок не требовала выбора варианта. D2 сохраняет первую проверку и дополняет вторую решением карточек. Подробности в engine-reliability-20261212.md. Код проекции и разбора получен через OpenCode на ASUS с DeepSeek, возвращён на доработку из-за риска смещения. При первой живой пробе модель потеряла идентификаторы. Добавлен явный шаблон на весь банк. Вторая проба дала три верных ответа и одну неопределённость. В отдельном синтетическом сравнении модель распознала пять ошибок и две эквивалентные формулировки. Эти семь случаев не оценивают частоту ошибок на документах клиентов.

Перед тегом живая проба OpenCode обнаружила, что lesson_sources содержал внутренние идентификаторы вместо SRC, потому что кодировщик не преобразует отдельно переданный список. Применили преобразование к целой записи для D2 и отдельное сопоставление к указателям D1. Явно пронумеровали варианты ответов, отделили неправильные варианты от ошибок в условии и распространили контроль исправлений ключей на совпадения с другими замечаниями. При наличии нескольких дословных вариантов оставляем решение на проверку.

## 2026-12-12 · 0.11.226 · Повторная проверка уроков

Для новых заданий V12 после последних правок независимо сверяем добавленные и изменённые уроки с исходной редакцией. Результат связан с текстом курса, источником и картой ссылок. Нет самостоятельного утверждения, второго цикла исправлений или повторов готовых этапов. При откате учитывать версию политики незавершённых заданий.

OPS-012 · VM126 · 2026-12-12. Под двумя блокировками и при отсутствии задач сняты семь локальных образов API без ссылок после подтверждения 48 уникальных слоёв в GHCR. До выпуска защищены 0.11.225, 0.11.224 и 0.11.223. Свободно 4 656 381 952 → 8 636 846 080 байт, занято 92% → 84%. Все 173 контейнера, подключения данных, сети и тома сохранены. SHA-256 отчёта cleanup.log c99b1174feec74fe77fd6923a0585071d34e7672ce30c579b9aae2fb1621d6a8. Остаток проверять по реальным зависимостям. Рабочий DEV использует каталоги более ранних сборок.

## CHG-QUEUES-227 · 2026-12-12 · Реализовано в кандидате

CHG-ASSISTANT112-SELECT и 0220 задают общий порядок, которого недостаточно для разных ролей. D3 в 0.11.226 перепроверяет без контекста редактора, но не выбирает отдельную модель. Добавить закрытые идентификаторы очередей, переменные развёртывания и управление в кабинете суперадмина. Проверить отсутствие ASUS с VM126, отказ до отправки, одиночный маршрут и восстановление. Воспроизвести синтетические сценарии 0.11.226 без клиентских данных.

| Участок | Сохранение поведения и проверка |
|---|---|
| model_routing, admin/providers | При отсутствии переопределения действует прежний глобальный порядок. Ревизии и права суперадмина сохраняются. Новое поле не меняет чтение прежней версии. |
| llm_client, provider_profile, pipeline | Выбор по этапу, отдельная идентичность маршрута. Не обходить привязку задания, QA Luna, настройки клиента, ограничения бюджета или неизвестный результат. |
| source_editorial_review | Подготовка, редактура, независимая проверка получают отдельные очереди с прежним журналом запросов. |
| simple_course_editor_v12 | План, совместная генерация урока и вопросов, проверки и правки остаются в том же порядке, без повторного создания готового. |


### CHG-QUEUES-227 · 0.11.227 · 2026-12-12

Локально прошли 496 проверок движка, 136 проверок маршрутов и профилей, 123 проверки выпуска, 10 тестов кабинета, ESLint, TypeScript и python_quality_baseline. Включены запрет неверных очередей, защита от потери настройки при конфликте, идентичность маршрута при повторе, недоступность ASUS и выбор одного провайдера. Для VPS отдельно обязательны проверка миграции 0220 → 0221 на временной базе, доступ lms_app и возврат к сохранённому этапу. Реальный запрос на платный резерв в этот набор не входит.


Дополнение к CHG-QUEUES-227. На изолированном VPS DEV прошли 352 теста, миграция 0220 → 0221, запрет записи для обычного пользователя, сохранение от суперадминистратора, 409 для старой ревизии. При имитации потери связи с ASUS проверены семь ролей V12 и отсутствие повторных обращений при восстановлении. С рабочей станции на синтетических примерах RU и KK три локальные модели выполнили подготовку, обнаружение внесённой ошибки, исправление и повторную проверку. Веб-проверку расширили до 11 тестов, включая доступ к настройкам сразу при открытии страницы. Серверный код не менялся после прогона DEV.
