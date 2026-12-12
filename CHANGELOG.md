# Changelog

## [Unreleased]

## [0.11.227] - 2026-12-12

- Для каждого из 12 этапов подготовки документа, создания и проверки курса и перевода суперадминистратор может выбрать одну модель или порядок замены при недоступности. Без переопределений сохраняются прежние маршруты. Настройки находятся в разделе провайдеров.

## [0.11.226] - 2026-12-12

- Для новых курсов V12 движок отдельно сверяет исправленные и добавленные уроки с утверждённым источником. Если найдена ошибка или данных недостаточно, методист видит замечание к конкретному уроку. Изменение одних только вопросов не запускает эту сверку.

## [0.11.225] - 2026-12-12

- Для новых черновиков V12 добавлена независимая проверка вопросов без авторских ответов. Движок сверяет ключи с источником, исправляет подтверждённые расхождения и оставляет спорные вопросы на проверку методисту.

## [0.11.224] - 2026-12-12

- Для новых черновиков V12 добавлена диагностическая сверка фрагментов согласованного документа с уроками, вопросами и правильными ответами. Она не изменяет курс или правила его публикации.

## [0.11.223] - 2026-12-12

- При проверке коротких тестов сохраняются вопросы с разными условиями, в том числе на казахском языке. Вопросы с открытыми замечаниями остаются в тесте.
- Редактор учитывает короткие условия и связанные с правкой вопросы. При потере подтверждения записи движок сверяет сохранённый ответ перед продолжением.

## [0.11.222] - 2026-12-11

- ИИ-редактор получает язык курса для пояснений к правкам. Кабинет проверяет язык пояснения при показе и поддерживает проверенный перевод для сохранённых черновиков.

## [0.11.221] - 2026-12-11

- Сохранение маршрута с Luna 6 первой поддерживается в PostgreSQL. Действующий маршрут сохраняется до явного переключения.

## [0.11.220] - 2026-12-11

- Luna можно поставить первой в утверждённой очереди моделей. Для переключения нужна готовность коннектора, DeepSeek остаётся резервом.
- Из каталога курс открывается сразу на проверке. Замечания ИИ-редактора показаны раздельно, а для общей сверки требуется один итог.

## [0.11.219] - 2026-12-11

- Проверка раздела использует сохранённый ответ, если модель скопировала из схемы поле `additionalProperties: false`. Замечания, привязки и содержательные поля заново проходят исходную проверку.

## [0.11.218] - 2026-12-11

- Генерация передаёт очереди оставшуюся работу после сохранения этапов. Страховочный таймаут возобновляет только задание с подтверждённым прогрессом и без незавершённого запроса к модели.
- Сохранённый ответ редактора уроков и тестов восстанавливает пропущенные отпечатки только по точному запросу и заново проходит проверку перед сохранением.

## [0.11.217] - 2026-12-11

- Проверка плана сохраняет учебные разделы, если в списке исключений модель указала пустые разделители из исходного запроса.

## [0.11.216] - 2026-12-11

- Если ответ редактора пропустил отпечатки источника и черновика, движок восстанавливает их из проверенной схемы исходного запроса. Правки проходят прежнюю проверку адресов и ссылок.

## [0.11.215] - 2026-12-11

- Проверка условий в вопросах восстанавливает сохранённый ответ с лишней служебной меткой курса, если в ответе нет замечаний или вопросов к источнику.

## [0.11.214] - 2026-12-11

- Итоговая проверка вопросов восстанавливает пропущенный отпечаток источника из подтверждённого ответа. При продолжении задания движок использует сохранённую проверку.

## [0.11.213] - 2026-12-11

- Длинная генерация сама возвращается в очередь, если воркер исчерпал время между этапами. Следующий воркер продолжает то же задание с сохранённого места.

## [0.11.212] - 2026-12-11

- Генерация принимает завершённую итоговую рецензию, когда модель вернула резюме и замечания к источнику рядом с основным результатом. Поля проходят проверки исходника и редакции.

## [0.11.211] - 2026-12-10

- Итоговая сверка использует сохранённые ссылки уроков, если правка не добавляет ссылок. Задание с сохранённым ответом этой сверки можно довести до черновика без нового запроса к модели.

## [0.11.210] - 2026-12-10

- При проверке условий в вопросах движок берёт ссылки из ранее проверенных данных уроков. Сохранённый ответ этого этапа можно использовать при продолжении задания.

## [0.11.209] - 2026-12-10

- Движок восстанавливает пропущенное служебное поле и при итоговой проверке всех уроков. Сохранённый ответ этого этапа можно использовать при продолжении задания.

## [0.11.208] - 2026-12-10

- Генерация автоматически продолжает проверку урока, если получен полный ответ, а пропущенное служебное поле однозначно восстанавливается из параметров задания.
- В журнале отличаем ошибку формата завершённого ответа от случая, когда результат запроса к модели неизвестен.

## [0.11.207] - 2026-12-10

- При сохранении курса движок проверяет заключительную правку и прежние проверки по редакциям, к которым они относятся.
- Тестовое задание с сохранёнными результатами можно довести до черновика без новых обращений к модели.

## [0.11.206] - 2026-12-10

- В тестовом тенанте можно продолжить генерацию через Luna с одной незавершённой правки. Перед повтором движок проверяет и использует сохранённые этапы.

## [0.11.205] - 2026-12-10

- События «Ожидает сверки» входят в журнал ошибок генерации. Для ошибки формата ответа сохраняются этап, код и путь к полю без его значения.

## [0.11.204] - 2026-12-10

- Генерация может продолжиться с подтверждённой сохранённой рецензии без повторной подготовки готовых уроков.

## [0.11.203] - 2026-12-10

- Методист может сверить с оригиналом замечания без подтверждённой цитаты и сохранить решение в журнале.
- Экран генерации использует одну панель действий для задания, которое ожидает сверки.

## [0.11.202] - 2026-12-10

- Перегенерация уроков и тестов доступна только в черновиках без публикаций. Опубликованные редакции, задания сотрудников и результаты тестов защищены от замены.

## [0.11.201] - 2026-12-09

- После входа открывается исходная страница кабинета. Если сервер временно ограничил обновление сессии, кабинет ждёт и восстанавливает её.
- При возврате из курса и проверки документа восстанавливаются условия поиска. Из назначения можно вернуться в журнал и дальше к обзору обучения.

## [0.11.200] - 2026-12-09

- Проверка черновика ПОД/ФТ требует согласованную редакцию ПВК и точный раздел. Если в уроке осталась ссылка из примера, редактор открывает этот урок. В каталоге видны опубликованные курсы ПОД/ФТ без подтверждённого источника.
- Помощник кратко отвечает на приветствие. С исходником сверяет по запросу.
- При просмотре от имени методиста кабинет пропускает запрос личного профиля.

## [0.11.194] - 2026-12-08

- При просмотре урока от имени методиста ИИ-помощник ведёт диалог в открытой панели. Запрос больше не блокируется из-за попытки записать его в личную историю методиста.

## [0.11.193] - 2026-12-06

- Добавлены готовые шаблоны на русском и казахском по персональным данным, безопасному началу работы, пожарной безопасности и ПОД/ФТ для ломбардов и МФО. В каждом комплекте три урока и шесть ситуационных вопросов.

## [0.11.192] - 2026-12-06

- В готовых шаблонах появился курс «Локальные правила компании» на русском и казахском. Он содержит три урока и шесть практических вопросов.
- При подтверждении ознакомления в курсе отображаются названия и версии документов, закреплённых при публикации.

## [0.11.191] - 2026-12-05

- Кабинет методиста восстанавливает подготовку курса при повторном входе в том же браузере и показывает актуальный статус согласования выбранных исходников.
- Из истории генерации можно перейти в редактор, проверить тесты и открыть назначения с выбранным курсом. Ссылки возвращают к этому же курсу и заданию.
- После назначения показан итог по каждому сотруднику со ссылкой на запись в журнале. Если ответ потерялся, кабинет сверяет текущие назначения.

## [0.11.190] - 2026-12-04

- История заданий сохраняет поиск, фильтр и страницу при возвращении из задания или после обновления.
- Из задания можно вернуться к его исходным документам и согласованию. Форма создания восстанавливает исходный набор целиком.
- Экран прерванного задания показывает сохранённый этап и предлагает доступное действие. Можно открыть черновик, продолжить то же задание или проверить его статус.

## [0.11.189] - 2026-12-04

- Завершённый черновик и прерванное задание с недоступным черновиком больше не блокируют явное создание курса по тем же материалам. После согласования изменённой редакции можно начать отдельное задание. Незавершённые операции продолжают защищать от дублей.

## [0.11.188] - 2026-12-04

- Если сохранённый черновик недоступен, история и экран задания объясняют причину и предлагают открыть документы. Сервер отклоняет продолжение такого задания.

## [0.11.187] - 2026-12-04

- Если в сохранённом черновике требуется проверка вопросов, список заданий ведёт прямо к черновику.

## [0.11.186] - 2026-12-04

- История генерации ищет задания по названию или номеру и применяет фильтры ко всей истории. Статус обновляется для открытой страницы.
- Для прерванной генерации показано доступное продолжение. Если ответ провайдера требует сверки, открывается проверка статуса. Однозначная ссылка ведёт к проверке исходника.

## [0.11.185] - 2026-12-04

- Список заданий показывает создание курса, индексацию документов и повторную генерацию уроков и модулей. Видны названия, этапы, причины сбоев и переход к доступному действию.
- При включённом `AI_JOB_ACTIVITY_SSE_ENABLED` список обновляется одним SSE-потоком. При обрыве он обновляется опросом того же API.

## [0.11.184] - 2026-12-04

- Индексация документов и повторная генерация уроков и модулей показывают статус через SSE. При обрыве экран возвращается к опросу того же задания.
- Новый поток управляется флагом `AI_OPERATION_STATUS_SSE_ENABLED` и использует существующие уведомления PostgreSQL. Схема базы остаётся 0198.

## [0.11.183] - 2026-12-04

- Проверка документа показывает сохранённый статус через SSE и предлагает следующее действие. При обрыве экран возвращается к опросу.
- Для проверки документа действует независимый флаг `SOURCE_REVIEW_STATUS_SSE_ENABLED`. Миграция 0198 добавляет уведомления без изменения документов и журнала решений.

## [0.11.182] - 2026-12-04

- Восстановлено подключение потока статуса к PostgreSQL в production с настройками TLS, которые уже использует API.

## [0.11.181] - 2026-12-04

- Экран задания генерации получает обновления статуса и позиции в очереди через SSE. При обрыве связи экран восстанавливает состояние по штатному API.

## [0.11.180] - 2026-12-03

- На компьютере карточка сотрудника остаётся рядом со списком при прокрутке. Прогресс, сроки, баллы и сведения о сертификате видны в списке назначений.
- Из карточки можно открыть подразделение и вернуться к тому же сотруднику с прежними фильтрами. Дерево и данные выбранного подразделения расположены рядом. Архивные подразделения можно показать отдельно.
- При сбое загрузки структуры видны причина и кнопка повторной попытки.

## [0.11.179] - 2026-12-03

- Из Центра действий можно посмотреть распределение первых ответов и открыть проблемный вопрос в черновике для исправления.
- Проверка новой редакции регламента показывает затронутые уроки, тесты и назначения. По точно найденным изменениям можно создать отдельный черновик.
- В разделе циклов обучения появились два шаблона с предварительной проверкой получателей и сроков. Методист может назначить курс по должности или настроить повтор до истечения срока предыдущего прохождения.
- В карточке назначения доступны практические наблюдения. Назначенный наблюдатель отмечает критерии, а методист видит дату, результаты и комментарий.
- В тестах курсов и самостоятельных проверках можно выбрать число вопросов, указать темы и обязательные вопросы. Сервер сохраняет набор текущей попытки при повторном входе.

## [0.11.178] - 2026-12-02

- Центр действий в журнале показывает задачи и счётчики по выбранному сотруднику или назначению.

- Методист может создать план прямо в карточке выбранного назначения. Сервер показывает причину и проверяет её при сохранении, а новый план сразу появляется в работе.
- В карточке сотрудника видны число открытых действий и история завершений и отмен по выбранному назначению. Если данные для подтверждения результата недоступны, форма подсказывает, как зафиксировать результат вручную. Из напоминания и переназначения можно открыть операции по этому назначению прямо из карточки.

## [0.11.177] - 2026-12-02

- В карточке сотрудника видны открытые действия по выбранному назначению. Методист может зафиксировать результат, и закрытое действие сразу появляется в истории того же назначения.

## [0.11.176] - 2026-12-02

- В карточке назначения доступны завершённые действия с датой и пояснением. Возврат в журнал сохраняет страницу, фильтры и прокрутку, а фокус возвращается к выбранной записи.

## [0.11.175] - 2026-12-02

- Карточка сотрудника показывает сертификат перед историей тестов. Свежие попытки идут первыми, балл и результат видны до раскрытия ответов.

## [0.11.174] - 2026-12-02

- Загрузка документов и командная палитра доступны с клавиатуры. Вкладка «Мои курсы» сохраняется в ссылке, а сводка задач различает отсутствие задач и недоступные данные.

## [0.11.173] - 2026-12-02

- Кабинет различает пустую системную команду и сбой загрузки, показывает общий счётчик организаций и уточняет подпись фильтра незавершённых курсов.

## [0.11.172] - 2026-12-01

- Объединение одинаковой основы урока сохраняет все отсылки. При сохранении короткого теста движок убирает подтверждённые повторы одного и того же решения.

## [0.11.171] - 2026-12-01

- Совместимость воркера с закреплённым объединением отсылок.

## [0.11.170] - 2026-12-01

- Повтор одного и того же учебного фрагмента в компактном плане объединяется до написания уроков.

## [0.11.169] - 2026-12-01

- Совместимость воркера с закреплённой настройкой объединения уроков.

## [0.11.168] - 2026-12-01

### Fixed

- При отклонении исправленного вопроса журнал движка сохраняет причину и указывает, какой вопрос уже проверяет то же правило.

## [0.11.167] - 2026-12-01

### Fixed

- При адресной правке теста редактор учитывает общее правило, объяснённое в том же уроке. Проверка отклоняет короткий ответ, если этот пункт уже проверяется в соседнем вопросе.

## [0.11.166] - 2026-12-01

### Fixed

- Редактор курса сверяет новые вопросы с итоговым банком и исправляет конфликтующие замены отдельно.

## [0.11.165] - 2026-12-01

- Новый курс использует уже проверенный отпечаток утверждённого документа при сохранении ссылок. Цитаты и отдельные фрагменты сверяются с утверждённым текстом.
- Сохранённые задания Evidence V2 пропускают диагностическую векторизацию, результаты которой не используются при подготовке уроков и тестов.

## [0.11.164] - 2026-11-30

- Локальная модель BGE-M3 может достраивать семантический индекс, если Voyage и Cohere недоступны. Поиск по сохранённому тексту работает и при недоступности всех провайдеров.

## [0.11.163] - 2026-11-30

- Эмбеддинги через ASUS Qwen отключены по умолчанию. В production используется Voyage с резервом Cohere. При недоступности провайдеров извлечённый текст остаётся доступен для поиска и создания курса.

## [0.11.162] - 2026-11-30

- Текст загруженного документа становится доступен для поиска и работы с курсом после извлечения. Семантический индекс достраивается в фоне из сохранённых блоков и не занимает места в очереди генерации курса.

## [0.11.161] - 2026-11-26

- При проверке документа иллюстрации загружаются по мере прокрутки. API получает из базы только подходящие записи подготовки изображения.

## [0.11.160] - 2026-11-26

- Из Центра действий можно открыть карточку сотрудника сразу на нужном назначении. При возвращении сохраняются фильтры журнала. Срок назначения виден в списке, если он задан.

## [0.11.159] - 2026-11-26

- В редакторе сгенерированного курса виден следующий шаг до назначения. Подготовка обязательного перевода, сверка черновика и одобрение тестов показаны до одобрения курса.
- После согласования генерация загружает выбранные документы напрямую и показывает их перед формой загрузки.

## [0.11.158] - 2026-11-26

- Для синтетического тенанта проверки production добавлен выключенный по умолчанию режим с Luna 6 для проверки источника и генерации курса. Индексация в этом режиме использует частный Qwen.

## [0.11.157] - 2026-11-26

- Загруженный файл сразу выбирается для курса, а действие проверки доступно рядом с ним. Готовый черновик открывается на переходе к проверке. Если у сотрудника нет email, персональную ссылку и PIN можно выбрать рядом с кнопкой назначения. Подтверждение показывает сотрудников и способ доступа.

## [0.11.156] - 2026-11-25

- В «Задачах» виден следующий шаг согласования. После сохранения решения можно перейти к следующему вопросу или утверждению. Из редактора опубликованного курса и результата генерации открывается назначение с выбранным курсом.

## [0.11.155] - 2026-11-25

- Обновлены руководства и справка методиста для согласования документов, назначений и просмотра результатов сотрудника.

## [0.11.154] - 2026-11-25

- В карточке сотрудника доступны точное назначение и история, сохранённые ответы на тесты и самостоятельные проверки, сертификат и отдельный статус подтверждения.
- В журнале можно открыть карточку сотрудника и вернуться к исходным фильтрам. Прямые ссылки на историю и сертификат учитывают область ответственности методиста.
- В «Задачах» можно продолжить проверку документа и открыть нужное задание генерации. Форма назначения сохраняет курс и получателя из ссылки и показывает, какую загрузку нужно повторить.

## [0.11.153] - 2026-11-25

- Address large-course editorial findings in small groups of owned lessons and assessments while retaining prior checkpoints.
- Give the course editor related clauses from elsewhere in the approved document so it can preserve conditions, exceptions, and alternatives in the same lesson.
- Compact large editorial response schemas to fit the connector limit while validating the same source references and lesson ownership.
- Resolve a reference to a lesson paragraph against its owning lesson when applying an editorial finding.
- Compare likely omitted conditions and alternatives in a focused pass before the final question bank review.
- Allow explicitly acknowledged recovery of a stale owned text-review request using the same prepared document and completed responses.

## [0.11.152] - 2026-11-24

- Added one bounded replica each for AI and document processing on their existing queues; release cutover and rollback preserve the single operations/beat worker and restore the prior worker topology when rolling back to an older version.

## [0.11.151] - 2026-11-24

- Проверка документа сохраняет замечания, когда необязательные автоматические правки пересекаются или неприменимы.
- API и воркеры записывают идентификаторы запросов, документов и заданий, этапы, результаты и коды ошибок.

## [0.11.150] - 2026-11-24

- Resume document review from Courses, clarify keep decisions, archive drafts with retained history, and read embedded XLSX tables in DOCX.

## [0.11.149] - 2026-11-24

- Вход и демо-кабинет оформлены в цветах кабинета методиста. Способ входа можно выбрать с клавиатуры.
- Кнопки одобрения и публикации видны в шапке редактора. Рабочее место загружает документы при открытии соответствующего раздела.

## [0.11.148] - 2026-11-24

- Движок крупных каталогов сохраняет индекс строк и передаёт полные данные в пределах лимита запроса. Редактор сопоставляет вопросы по всей программе и адресно исправляет замечания.

## [0.11.147] - 2026-11-23

- В кабинете методиста обновлены навигация, типографика и действия в разделах. В «Курсах» и «Сотрудниках» вторичные действия собраны в «Ещё».
- В назначениях и журнале упрощены поиск и фильтры. На рабочем месте можно переключаться между подготовкой назначения и черновика курса.

## [0.11.145] - 2026-11-23

- В согласовании исходников можно искать замечания по цитате, пояснению и артикулу. Для подтверждённых строк таблицы можно уточнить фрагмент правки внутри строки.


## [0.11.144] - 2026-11-23

- В редакторе видеоурока сразу видно, доступны ли субтитры по таймкоду. Автоподбор сверяет ключ вопроса и обе языковые версии с фрагментом субтитров.

## [0.11.143] - 2026-11-23

- Каталог показывает утверждённые названия и описания на языке интерфейса. Поиск находит курс по утверждённому переводу.
- «Задания генерации» открывают историю с переходом к выбранному заданию.
- В редакторе урока Markdown доступен через «Ещё». Тип вопроса с одним правильным ответом отображается на языке интерфейса.

## [0.11.142] - 2026-11-23

- Поиск в назначениях находит сотрудников, которым курс уже назначен. Действующие назначения можно открыть прямо из результатов поиска.

## [0.11.141] - 2026-11-23

- Тест в предпросмотре методиста открывается на языке урока. При возврате к уроку язык курса сохраняется.

## [0.11.140] - 2026-11-23

- В предпросмотре курса можно выбрать утверждённый язык. Названия модулей и уроков переключаются вместе с содержанием, выбор сохраняется при открытии урока от лица обучающегося.
- «Найти в журнале» открывает записи выбранного сотрудника. Тот же фильтр применяется к сводке и CSV.
- В разделе «Сотрудники» уточнён охват подразделений, выровнены поля поиска и оформлена кнопка «Изменить».
- В назначениях можно фильтровать сотрудников по должности и учебной группе. Список групп открывается прямо из раздела «Назначения».

## [0.11.139] - 2026-11-22

- В редакторе урока можно дублировать блоки, отменять и повторять изменения в черновике.

## [0.11.138] - 2026-11-22

- В визуальном редакторе урока можно создавать и редактировать таблицы, добавлять и удалять строки и столбцы.

## [0.11.137] - 2026-11-21

- В визуальном редакторе урока можно добавить раскрывающуюся подсказку или пример. Сотрудник раскрывает их по заголовку прямо в уроке.

## [0.11.136] - 2026-11-21

- В редакторе урока методист может загрузить PNG или JPEG, добавить подпись и описание изображения и выбрать его место среди блоков.
- Сотрудник видит изображение из назначенной опубликованной редакции.

- Иллюстрации и их подписи переносятся при создании новой редакции курса по обновлённому источнику. Сохраняются переводы остального содержания.

Кандидат 0.11.135 проверен в DEV и заменён этим выпуском до переключения API и фронтенда в production.

## [0.11.134] - 2026-11-21

- Справка методиста показывает, как настроить тренажёр решений, выбрать языки курса и добавить вопросы на порядок действий и сопоставление пар.
- Два новых видео показывают тренажёр в редакторе и вопрос по таймкоду из файла субтитров.

## [0.11.133] - 2026-11-21

- В уроках появился двуязычный тренажёр решений с переходами и разбором выбора.
- Подбор вопроса по видео проверяет оба языка по субтитрам. Если YouTube не отдаёт субтитры, их можно добавить файлом SRT или VTT.

## [0.11.132] - 2026-11-21

### Added
- Сопоставление пар в тестах курса и самостоятельных проверках знаний. Методист задаёт пары, обучающийся выбирает соответствия. Баллы начисляются за полностью верное сопоставление.
- В новой попытке порядок вариантов меняется. При обновлении страницы сохраняются выбранные пары в курсе и сохранённые ответы в самостоятельной проверке.

## [0.11.131] - 2026-11-21

### Added
- Задания «Порядок действий» в тестах курса и самостоятельных проверках знаний. Баллы начисляются за точную последовательность шагов.
- Порядок показа меняется при пересдаче. При обновлении страницы в текущей попытке курса сохраняется выбранная последовательность. В самостоятельной проверке сохраняются ответы, записанные в черновик.

## [0.11.130] - 2026-11-21

### Added
- Методист может добавить вопрос для самопроверки в заданный момент видеоурока. Обучающийся может ответить или пропустить вопрос. Ответ сохраняет учебный характер и не влияет на оценку за тест.

## [0.11.129] - 2026-11-21

### Added
- После согласования новой редакции источника методист может подготовить черновик курса и проверить затронутые уроки и вопросы.
- При обновлении сохраняются предыдущая публикация, результаты обучающихся и переводы неизменённых частей курса.

## [0.11.127] - 2026-11-20

### Added
- Сотрудники подключённых компаний могут получать назначения и напоминания об обучении через общего Telegram-бота. Почтовые уведомления продолжают работать независимо.

## [0.11.126] - 2026-11-19

### Added
- Русская и казахская версии одного курса с единым назначением, результатами и сертификатом.
- Выбор языка курса обучающимся и двуязычное письмо для курса с двумя утверждёнными версиями.

### Changed
- В тестах курса и самостоятельных проверках знаний варианты ответа перемешиваются при новой попытке. Обновление страницы сохраняет порядок текущей попытки.

## [0.11.124] - 2026-11-19

### Changed
- The audited model selector supports Luna 6, checks the matching private
  connector before changing the active model, and preserves earlier receipts.
- DeepSeek key checks use the same effective model and timeout as application
  requests.
- Luna source vision fits one bounded raster per request.

## [0.11.123] - 2026-11-19

### Added
- Source review retains embedded PowerPoint screenshots and their slide references. The private Luna connector can accept bounded PNG/JPEG attachments for source review. The existing DEV Luna QA route selects Luna for both visual stages.

## [0.11.122] - 2026-11-18

### Changed
- Learner explanations use only the authenticated learner's recent dialogue for the current lesson, with complete current material. Newest exchanges and tied question/answer ordering are stable; earlier rows remain stored. API-only release, compatible with accepted frontend121.


## [0.11.121] - 2026-11-18

- Bind learner help/history to one accessible lesson, with complete text and no course-wide fallback.
- Permit request-local use of an already enabled Luna reserve without paid fallback or global route changes.
- Preserve accepted118 generation code and all learning data; no migration.


## [0.11.118] - 2026-11-18

### Fixed
- Проверка исходника сохраняет все повторные цитаты и разделяет одинаковые фрагменты разных строк таблицы.
- Согласованные изменения ограничены выбранной строкой, журналируются и полностью отменяются одним решением.
- Неподтверждённые машинные замечания перепроверяются адресно с сохранением готовых ответов и исходных признаков объекта.
- Продолжение проверки больших источников использует сохранённые ответы, лёгкий статус и освобождает потерянные блокировки.



## [0.11.117] - 2026-11-17

### Fixed

- Keep learning and supporting document parts in the initial source selection so reference catalogues remain available to review and generation. Preserve explicit selections, historical approvals and administrative exclusions.
- Plan catalogue-based training by coherent topics and skills, using relevant product rows as supporting sources rather than requiring a lesson for every article.
- Recognize spaced Markdown tables without changing source bytes, preserving row/header associations and separate table boundaries.
- Bind source-review questions and dismissal evidence to literal table rows and headers; keep dismissed findings in audit checkpoints and preserve independent issues on the same product. Offer an explicit review refresh for unapproved older table checks without discarding human text edits.
- Reuse exact completed JSON corrections across source-review continuations without consuming the single new format-reissue allowance. Preserve custody, usage and unknown-outcome fences on both normal and managed provider routes.
- Repair nonliteral source-question quotations once through the existing model route while freezing findings and source text. Require literal overlap with both the reported quote and owned row, retain original quotes/audit, and display the original source-entry identifier for human review.
- Prefer a unique literal source row over a conflicting known model reference and preserve reported references for audit. Reuse completed model replies when only the source projection changes.
- Compare the same object, property and scope during source review; distinguish component counts, collection background and missing detail from incompatible facts. Keep genuine ambiguities for human confirmation and reasons in the source language.
- Keep source-bound quotations within a finite safety limit without restarting semantic review merely because a literal quotation exceeds the requested display length. Fabricated or wrong-scope evidence remains unverified.
- Align bounded Luna request admission across client and receiver for full supported Unicode documents; preserve model, reasoning, output, ownership and execution restrictions.

## [0.11.116] - 2026-11-16

### Fixed

- Recover one fully received invalid JSON source-review response through the same format-only retry on normal and managed providers. Preserve completed replies, usage and original text; never retry unknown or timed-out requests automatically.

## [0.11.115] - 2026-11-16

### Fixed

- Require necessity and source-bound attachment evidence before accepting source grammar/spelling changes. Keep valid or unproved originals rather than treating all-positive preservation flags as sufficient.
- Withhold inflection changes that can discard an existing adjective/participle reading; preserve useful spelling, agreement and whitespace corrections. Keep rejected automatic proposals in the source-analysis journal without inventing human decisions.
- Version fresh source analysis independently from historical approvals/checkpoints. Preserve prior source editions, courses and employee results.

## [0.11.114] - 2026-11-15

### Added

- Standalone employee knowledge checks: manual choice-question authoring, published revisions, employee assignment, server-owned resumable attempts and retained results without creating a course or lesson.
- Separate author and learner views with saved answers, deadlines, retries and revision-preserving result history. Existing course quizzes and learning results remain unchanged.

### Database

- Additive migration0188 with tenant isolation, frozen assignment/attempt evidence, immutable completed attempts and explicit whole-tenant purge integration. Application rollback retains the new records; populated schema downgrade is refused.

## [0.11.113] - 2026-11-15

### Added

- Visual lesson composition on the existing Markdown save path: text, headings, source illustrations, key rules and process steps; explicit block ordering/deletion and retained Markdown editing.
- Lossless legacy-content round trips and shared author/learner rendering, with source-image selection and escaped image captions.

### Preserved

- Existing generation, source ownership, review/publication guards, questions, progress and history. Frontend-only release; no API/worker rollout, database migration, provider change or customer-course edits.

## [0.11.112] - 2026-11-15

### Changed

- Allow explicit Luna selection for whole-course review from the already enabled tenant route, without global routing changes or automatic provider fallback.
- Deduplicate verbatim assistant citations without clipping source or teaching content. Provide server-owned lesson/question inventory.
- Add explicit whole-course review with model adjudication of individual findings against the complete source and counterevidence. Keep rejected and unresolved findings distinct and retain explicit correction confirmation.
- Preserve full source pins and all course/test content. Reviewer discovery remains fallible; zero findings do not certify a defect-free course.

## [0.11.111] - 2026-11-14

### Changed

- Give the methodologist assistant complete lesson texts, course-bound quizzes with authored keys and explanations, and the immutable approved source edition. Distinguish source evidence from draft claims and retain the existing explicit correction review.
- Remove silent input clipping, reject incomplete model output, and show clear assistant errors. Use the existing audited editorial output budget without adding runtime settings or changing the database.


## [0.11.110] - 2026-11-14

### Fixed

- Show the selected methodologist video step immediately, including before the first Play, while preserving paused navigation and native playback.

## [0.11.109] - 2026-11-13

### Changed

- Refresh the methodologist video and self-contained text instruction against the current five-section workspace, source review, saved jobs, lesson/question editing, publication, staff import, recipient-first assignment and training history.
- Refresh six contextual help topics in Russian, Kazakh and English; preserve role boundaries and the distinction between link validity and completion time after first access.
- Add source-bound capture, per-cue resumable Qwen narration and media tooling, with a separate reviewer approval record. This is a frontend/instructional release; the deployed generation engine and database are unchanged.

## [0.11.108] - 2026-11-13

### Fixed

- Keep resolved model observations separate from blocking review findings. Read previously saved, exactly receipt-bound observations without rewriting source history, content or outstanding approval requirements. Validate the publication manifest before saving generated artifacts.

### Changed

- Show recorded course author and creation/update timestamps in the course catalog.
- Open course-context assignment directly on recipient selection, retain the exact course, and separate new assignments from current enrollment and recurring management.

## [0.11.107] - 2026-11-13

### Fixed

- Preserve multi-finding evidence custody across PostgreSQL JSONB key ordering without changing original model requests or learning content.
- Preserve receipt and replay history across successive recoveries; permit one explicitly acknowledged DEV QA retry of a lost V11 metadata-only result while keeping completed stages immutable.


## [0.11.106] - 2026-11-13

### Release status
- Superseded before production: immutable106 release failed packaging validation. Use107 with the same accepted engine code and corrected release identity.

## [0.11.105] - 2026-11-13

### Fixed
- Keep an owned source plan when a fragment is listed as both primary and supporting: V11 removes only the redundant supporting membership and preserves the exact raw plan and normalization receipt. Canonical compilation, source ownership, coverage, conflicts and within-list uniqueness remain strict.
- Reuse the same captured plan through the existing scoped response-recovery path. No repeat model request, new editor role or source-text correction is needed for reference redundancy.

## [0.11.104] - 2026-11-13

### Changed
- Preserve the semantic-unit topic alongside the authored title before lesson and question review; keep deliberate title edits available.
- Recover a structurally valid source plan with one bounded model allocation of omitted source slices, preserving its existing units and assignments.
- Review final lesson bodies and complete question cards as separate products; correct only material-target bodies or cards while preserving other text, media, identities and source navigation.
- Repair malformed source-evidence quotations by model selection of already cited source passages, without regenerating good learning content. Preserve original claims and failed evidence; no semantic approval is inferred.
- Accept whole-owned-field citation typography for V11 final evidence while retaining strict word, number, target, change and unrelated-finding boundaries. Existing stored policies retain their defaults and request identities.

## [0.11.103] - 2026-11-12

### Changed
- Review the final learner-visible question bank independently against the approved source after the existing lesson reviews and joint editor. Preserve frozen earlier policies and completed-stage requests.
- Apply at most one addressed correction to flagged complete cards. Preserve good lesson bodies, titles, illustrations, unrelated questions and source navigation.
- Preserve distinct unresolved findings and upstream source holds, revalidate prior correction evidence against the final fields, and retain unsolicited card-editor source suggestions as visible observations.
- Register the new stages through admission, transport, response custody, recovery and persistence; cover cold replay, interruption and invalid proposals locally.


## [0.11.102] - 2026-11-12

### Fixed
- Retain bounded authenticated connector rejection reasons with request, stage, route and response fingerprints, including capacity; keep unverified outcomes explicitly unknown.
- Allow one explicitly acknowledged recovery in the permanent DEV QA contour for an unfinished text stage. Preserve the original unknown attempt and replay every completed stage from an exact, server-owned inventory before issuing the remaining request.
- Reject recovery when prompts, route, source, output cap, stored results or ownership differ; preserve normal resume and production pending fences.

## [0.11.101] - 2026-11-12

### Fixed
- Account for unassigned literal line-break markup from verified document text without changing model-selected teaching units, source content or requests. Visual observations and missing meaningful text remain subject to strict source accounting.
- Reuse an exact owned V9 plan response through the existing authorized completed-response recovery path, preserving original delivery, source, route and request evidence instead of generating the plan again.

## [0.11.100] - 2026-11-12

### Changed
- Generate lessons from literal semantic units, then review actual teaching against each unit and perform one independent course review with coordinated addressed corrections.
- Keep accepted interpretations scoped to their recorded issue, preserve good text and media, and retain unresolved editorial findings instead of silently treating an applied edit as full resolution.
- Recover conflicting physical edit addresses with one explicit text-preserving address reconciliation; retain the original draft and warnings when a correction cannot be applied.
- Preserve raw model responses, null-normalization custody and completed-stage replay for the new policy while retaining historical generation contracts.

## [0.11.99] - 2026-11-12

- Read each semantic source unit and its literal dependencies before authoring, retaining grammatical referents and scoped conditions without transcribing the entire document into one reading.
- Compare actual source and draft applicability in the two existing addressed editors; preserve supported lessons, questions, illustrations and response custody.
- Bind new V8 reader and author checkpoints to both plan and unit, retaining frozen earlier-job requests and cold recovery. Native full-course quality remains a separate acceptance gate.

## [0.11.98] - 2026-11-12

- Read source actors, actions and scoped conditions independently before authoring; use that fallible reading alongside the approved original in per-unit authors and addressed editors.
- Keep correct question cards when similar, preserve stable identities, source illustrations and exact delta custody.
- Freeze new V7 stage identities while retaining prior V6 requests and owned recovery unchanged. Full native semantic acceptance is a separate release gate.
- Keep the VM cloud consumer alive when its optional private SSH bridge is unavailable; retain strict private identity/listener checks and bounded recovery without changing provider routes.

## 0.11.97 — Candidate

- Account for source slices explicitly linked as supporting context, preserving ownership and missing-source checks without forcing introductory material into assessed lessons.
- Permit exact owned V6 plan responses rejected by the old role counter to use existing scoped quarantine replay after current decoding; preserve original pending/source/request/route and audit guards.
- Keep V6 producer messages and schemas unchanged, so recovery does not repeat an already completed model request.

## 0.11.96 — Candidate

- Group approved source slices into coherent practical units with literal parent/table/reference context, then author one lesson and its questions per unit.
- Apply addressed teaching and card edits with stable identities, source-owned illustrations, ordinary pending custody and cold replay; retain original policies for existing jobs.
- Preserve typed image provenance and expose missing primary illustrations as editorial observations. Normalize addressed cloud responses through the same raw/normalized custody contract used by Luna.
- Local retained-course quality is accepted; fresh DEV and production acceptance remain separate gates.

## 0.11.95 — Candidate

- Preserve original and normalized addressed-editor responses through the real managed Luna decoder, including safe unknown-null normalization.
- Add real-envelope regressions for both separated editor roles to the required document-to-course journey.

## 0.11.94 — Candidate

- Apply addressed editorial text deltas atomically so a partial correction cannot silently replace an entire lesson snapshot.
- Separate teaching-text and question-card editing, with exact source/draft/identity/media custody and saved V1/V2/V3/V4 protocols.


All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


## [0.11.93] - 2026-11-11

### Changed

- New generation jobs group the approved literal source into meaningful units with explicit primary and supporting references, then prepare lessons/questions and apply ordinary editorial correction in three owned stages. Shared literal source is transmitted once per batch; old jobs retain their stored paths.
- Carry exact table headings and authenticated reference targets into each unit. Persist validated editor-proposed lesson provenance separately from broader input scope, preserve original media and identities, and cold-replay completed stages after interruption.
- Account for every source block through a compact producer-bound assignment vector. Normalize redundant owned support edges without another model call; foreign references and changed approval/source identities remain rejected. This is structural custody, not semantic approval.

## [0.11.92] - 2026-11-11

### Changed

- Separate source-to-prose review, existing key-blind option reading and explanation review before the addressed editor. Hide author keys, explanations and lesson bodies from the independent option reader while keeping the actual visible quiz title.
- Merge revisions only into reviewed domains/targets; preserve good peer content and original illustrations. Keep unresolved source-question dispositions, unsupported-scope findings and independent uncertainty as revision-bound ordinary editorial issues.
- Give generation only the current approved source and all interpretation reasons; keep replaced historical wording in the audit record. Existing jobs keep their recorded policy/checkpoints.

### Verification boundary

- Saved standards/PDF repair and supplied-observation cash repair passed independent local content review; cash blind-discovery controls failed and remain documented. No claim of automatic semantic approval. See `docs/testing/2026-11-11-engine-restoration.md` and history L92C–F.
- Full native DEV/DeepSeek/production acceptance is required separately. No migration, customer-course mutation, provider/plan or production frontend functionality change.

## [0.11.91] - 2026-11-11

### Changed

- New-course generation uses a separate direct-source author, one source-to-course curriculum review and an addressed editor. Preserve the approved document hierarchy rather than replacing it with a model-authored summary or invoking legacy semantic repair cascades. Existing jobs keep their recorded policies and checkpoints.
- The editorial brief covers operative actions and their scopes, question keys and guessing cues, exact instructional image markers and genuinely undecidable source questions. Retain approved source decisions and untouched good content; keep actual changed paths and the review separately from human approval.
- Use the ordinary journal and draft persistence, preserving original/normalized response custody, approved source spans and reviewed option order. Do not borrow the separate correction-tool prompt-size cap as a generation provenance limit or turn distant selected spans into one fabricated question quote.

### Verification boundary

- Local three-document component runs and retained-response editing are documented in `docs/testing/2026-11-11-simple-course-editor.md`. Full ordinary DEV-worker, paid DeepSeek and production acceptance are separate gates. Local substantive acceptance is not a deployment claim.
- No migration, customer-course mutation, provider-routing/plan change or production frontend deployment is part of this source change. Structural and ownership validation remains; a model-authored editorial result does not grant publication approval.

## [0.11.90] - 2026-11-11

### Fixed

- Serialize the practical-author custody receipt as JSON values before storing it. Its immutable in-memory tuple previously became an array in JSONB and failed the strict readback comparison, rolling back a valid author reply. Keep full raw/normalized custody and strict checkpoint equality.
- Resume a retained complete focused V36 author reply after failed checkpoint finalization through the existing owned replay protocol. Require the original claim, absent completed result, bound V36 policy, source, route, exact current request and response hashes, delivery authorization and one-use capability. Unknown or foreign outcomes remain held; no new author model request is made by replay.

### Verification boundary

- Four new local regressions first reproduced the JSON roundtrip failure, including empty and nonempty normalization receipts. The deployed DEV89 database SELECT-only codec check reproduces the failure and confirms JSON wire normalization without writes or hot patches. Exact DEV90 replay/full-course and protected production acceptance remain separate gates.

## [0.11.89] - 2026-11-10

### Fixed

- Accept only unknown null-valued annotation members in the registered practical-author response, preserving the complete original reply, normalized value, exact format and checked normalization receipt through owned checkpoints. Invalid declared values, non-null extras, duplicate keys and foreign references still fail. Escaped configured credentials cannot enter accepted custody or rejection quarantine.
- Carry approved source-decision rationales into the course editor with their original revision binding. Run the whole-source editor after question changes and preserve unresolved source findings and unchanged-target observations.
- Apply addressed editorial revisions only to their owned lesson text or question; preserve good peers, media and ordering. Support explicitly retained review observations bound to the exact source and course revision, with an honest origin label and no automatic semantic approval. Partial model replies no longer require copying the whole course, and receipts describe only changes actually applied.

### Verification boundary

- Saved null-extension replay changes only eight empty annotations in an8L31Q author reply. On the retained cash course, the model applies supplied observations in two addressed rounds (four model calls), including a separately detected omitted-signature requirement. Independent review accepts the final employee-recipient wording and narrowed principal-payout distractor; seven other lesson bodies and30peer questions remain identical. This does not establish blind rediscovery of the distractor ambiguity or automatic publication approval. Exact DEV/production acceptance is a separate gate.


## [0.11.88] - 2026-11-10

### Fixed

- Complete the immutable release package for the source-editor alias correction already verified in DEV at 0.11.87. Application runtime code is unchanged from that candidate. Preserve its published tag and failed protected workflow; the missing release-notes gate stopped before production mutation.

### Verification

- DEV API, Vercel frontend and the sole isolated VM worker independently matched de6234d05d4093b7b127b9d6d5f882eadc1ae895. A network-disabled image probe verified Unicode alias custody and unchanged raw data without a provider call. Exact 0.11.88 CI, runtime parity and protected production acceptance remain separate gates.

## [0.11.87] - 2026-11-10

### Fixed

- Canonicalize identifier-shaped Unicode labels from the source editor into deterministic server-owned ASCII aliases before strict compilation. Preserve original model replies and all source, proposal and supporting-quotation text. Existing valid ASCII aliases are unchanged; malformed labels, duplicates and collisions still fail closed. Independent semantic review remains required before any source edit.
- Report the two known compiler alias contract failures as invalid model responses rather than an unexplained analysis failure. Unrelated invariant failures retain their existing classification.

### Verification

- A retained production response that failed on one mixed-script label now compiles with only that label changed: 14 proposed edits and three unresolved items; no source edit, model call or database write. Focused review/custody tests and the full local unit suite passed. DEV continuation and production release are separate pending gates.

## [0.11.86] - 2026-11-10

### Fixed

- Recover ordinary author-session expiry on editor course, structure, lesson and post-save status reads. Reuse the existing session refresh once and fence dispatch, replay and results to the initiating author identity. Reuse a sibling's refreshed token for a delayed old-token response.
- Keep impersonated editor sessions from using the platform refresh cookie. An expired impersonation returns its original authentication failure without replacing the active identity or replaying a read. Save, publication, reorder and other mutations remain outside automatic retry.

### Verification

- The unmodified 0.11.85 engine completed a production synthetic course in 178 seconds: two lessons and seven questions accepted against the fixed source, published, assigned and fully completed through the ordinary browser, with matching certificate, public verification, PDF and training-log CSV. This frontend follow-up changes no engine logic or production schema.

## [0.11.85] - 2026-11-10

### Fixed

- Admit only the known additive 0186-to-0187 schema transition for release 0.11.84 and later; preserve older release epochs and reject unexpected current schema revisions. The published 0.11.84 release failed before production deployment and is not retagged.
- Close contextual menus on Escape, outside click, focus departure and navigation, with keyboard focus restoration. Keep course publication details compact without hiding source, unsaved-edit or missing-illustration warnings.
- Load dashboard sources independently, retry only failed sources and discard responses from stale sessions or tenants. Show bounded queues and unknown totals honestly, including training source truncation.
- Keep catalog and record actions usable on narrow screens while preserving methodologist publication gates and the focused v36 engine accepted in DEV.

## [0.11.84] - 2026-11-10

### Changed

- Fresh v36 course jobs use coherent source-based authoring, separate source/lesson relation readings, and scoped action and noun editors. Question editing and key-blind answer checks stay separate; actual unresolved question observations receive bounded model repairs that preserve other questions and lesson prose.
- Preserve usable pending course drafts without treating unverified lesson provenance as a new ambiguity of an already approved source. Current question uncertainties remain visible, tied to the current source/course/question revision; publication still requires explicit methodologist approval. Graph membership and model judgments do not grant automatic acceptance.
- Keep all older policy requests and checkpoints readable. New native stages require exact kind, stage, role, owner-bound journal, source/route/policy identity and protected media/question scope. Unknown outcomes do not trigger hidden retries.
- Use the existing audited runtime settings for revision and output budgets. Additive migration 0187 preserves overrides and audit history; no new provider, plan, resource or permission is introduced.

### Fixed

- Remove the legacy methodologist Tools menu from the sidebar while preserving secondary destinations in their course, employee, assignment and training-log sections. Keep contextual menus inside the available content area on narrow screens.
- Stack the native course outline below the xl breakpoint so the global workspace rail does not squeeze lesson text on tablet and narrow desktop screens.
- Preserve validated raw conversion fidelity from approved preparation without clearing missing/degraded-source holds.
- Retain current question-editor UNVERIFIED observations through later blind checks, merge their grounds without duplicate question issues, and invalidate stale evidence after edits.
- Match selected-head worksets to actual token-instance alignment across all retained origins; possible dictionary matches are not proof of equivalence.

## [0.11.83] - 2026-11-08

### Fixed

- Honor the audited source-preparation response-token setting on native DeepSeek requests while retaining the managed transport timeout, enabled reasoning and completed-response custody. The generic course profile no longer silently substitutes its smaller response limit.

## [0.11.82] - 2026-11-07

### Added

- Prepare source documents as ordered semantic parts, retain their native illustrations and visual readings, and bind the selected material to the existing source-review approval and generation snapshots.
- Deliver course illustrations through authenticated author, frozen learner-release and reviewer-attempt paths; retain the referenced source versions and image bytes.

### Fixed

- Read back historical page-range approvals with their original selection intact.
- Reuse completed image readings after interruption and preserve explicit unknown outcomes without repeating paid visual requests.
- Hand off verified source preparation to a separate bounded semantic-review turn; durably retain individual responses and usage, and require explicit acknowledgement before a new attempt after an unknown semantic outcome.

### Changed

- Extend the existing audited runtime settings catalog through additive migration 0186; no parallel settings or approval tables.

## [0.11.81] - 2026-11-07

### Fixed

- Correct a completed independent source-review reply once when it fails its response schema, supplying safe field-level validation feedback while retaining strict validation and counting the extra call.

## [0.11.80] - 2026-11-07

### Fixed

- Discard the independent source reviewer's unused `original` input echo before validating its findings. The recognized original and the strict finding and edit contracts remain authoritative.

## [0.11.79] - 2026-11-07

### Fixed

- Group duplicate source review findings when a table quote is missing only its closing row separator.

## [0.11.78] - 2026-11-06

### Changed

- Open a new course from the course catalog and keep existing generation jobs accessible separately.
- Search documents and keep the selected sources visible while browsing search results.
- Explain when document review is required, offer recovery from review failures, and allow optional PDF page selection.
- Support PowerPoint PPTX as a course source, including slide text, tables and speaker notes.
- Pause new SCORM imports while retaining access to previously imported courses.

## [0.11.77] - 2026-11-06

### Fixed

- Use the saved DeepSeek and Luna routing when checking course source documents in production.
- Remove local generation providers from production routing and from its model selection.

## [0.11.76] - 2026-11-06

### Changed

- Simplify headings and labels across the five methodologist sections.
- Give employee import its own screen and return to the roster or the selected unit.

## [0.11.75] - 2026-11-06

### Changed

- Group the methodologist workspace around tasks, courses, employees, assignments, and the training log, with details for the selected record.
- Open staff and training records from the roster, and create branches or nested organizational units with an explicit parent.

## [0.11.74] - 2026-11-06

### Added

- Review ambiguities in a document before starting course generation.
- Keep the original, the approved working edition, and the history of automatic and human edits.

## [0.11.73] - 2026-11-06

### Changed

- Guide methodologists from source review to the course's tests, approval, publication and assignment.
- Put course completion and the certificate together. Show documentary confirmation in a separate panel.
- Collapse the optional personal-link deadline fields and display the current values in the assignment form.

## [0.11.72] - 2026-11-05

### Fixed
- Give the managed DeepSeek editor more output and time on newly admitted
  ordinary courses. Previously admitted jobs keep their original request profile.
- Resume editorial generation using the same request identity after stored JSON
  is read back. Previously admitted jobs retain their original protocol.
- Select the editorial V3 workflow on the authenticated managed DEV Luna route,
  retaining historical jobs and paired source/transport checks through final save.

### Changed
- Integrate the whole-LMS visual and Narrow A workspace improvements with the
  editorial draft workflow, retaining source review and generation recovery.
- Protect unsaved module and lesson edits consistently, fence late generation
  responses, and keep one approval-policy control in the course editor.

### Changed
- Use the V3 editorial workflow for new courses: coherent course authoring, full-course
  source and assessment review, one addressed revision and blind answer checking.
  Preserve complete editable drafts and version-bound findings for human review.
- Retain protected lesson/question content during partial revisions; revised
  prose carries new source-reference proposals without inheriting old validation.

### Changed
- Separate lesson-prose coverage, independent answer validity and explanation
  correctness inside existing V3 review phases. Preserve historical checkpoints
  and restrict each confirmed correction to its owned question or lesson.
- Assess representative decision families instead of requiring a test per source
  sentence. Source prerequisites and material conditional branches remain explicit.


### Changed

- Establish source-only curriculum decisions before authoring and check their
  assessment against the complete blind question bank; arbitrate materiality
  before scoped edits while preserving uncertain or unowned review holds.
- Share repeated source inventories in the new review schema while retaining
  full source context and closed-reference validation.
- Adjudicate generation criticisms against the whole course before authorizing edits;
  retain unresolved source questions and reuse unchanged lesson reviews without losing open findings.
- Preserve authored question conditions across source links and check applicable
  exceptions through a concise whole-course editor with explicit answerability.
- Generate a coherent source-bound course, review questions independently, and
  repair only confirmed paragraphs or questions while retaining completed work.
- Show readable source locations in questions and group related source passages
  for full coverage review without duplicating every source block in responses.

### Added

- Source-grounded V3 course generation with logical source groups, explicit reference decisions, independent question review, and retained question quotations.
- Typed review and repair contracts, durable stage recovery, exact completed-source reuse, and explicit handling of unknown dispatch outcomes.

### Fixed

- Preserve partial repairs and review them against their exact source and question identities; do not repeat requests with unknown outcomes.
- Keep generation recovery within the original account and learning program; retain the current workspace design and session protections.
- Keep known quality defects reviewable instead of aborting the whole course; use measured feedback for focused answer repairs and pause before native requests that cannot finish within the worker delivery window.

## [0.11.70] - 2026-11-02

### Fixed

- Preserve learner outline selection in the URL across reload and history.
- Submit cumulative reviewer answers and label the score for the whole course; recover validated same-tab drafts per principal, attempt and snapshot.


## [0.11.69] - 2026-11-02

### Fixed

- Restore ordinary methodologist authentication for assigned course reviews, including session refresh. Keep link/PIN review capabilities isolated from ordinary account sessions.
- Fence review dispatch, refresh retries and responses to their original actor and authentication session; refuse a missing capability on the public review screen while preserving a completed decision receipt.
- Live production acceptance also identified a missing workflow encryption setting. Provisioned its root-only key after aggregate read-only checks confirmed no existing ciphertext; retained the API/worker image and feature settings.

## [0.11.68] - 2026-11-02

### Fixed

- Preserve stored legacy tenant plans when editing unrelated subscription settings. Display the actual stored plan and send only explicitly changed fields.
- Retain the learning workspace frontend from 0.11.67; production backend and generation engine are separate deployments.


### Historical DEV candidate: four bounded improvements (2026-10-19)

- Preserve an unsaved assignment dialogue when the next request supplies only
  the date. Default model budgets are DeepSeek30s, ChatGPT40s, fallback8s within
  one90s request; routing activation/order is unchanged.
- Add31 allowlisted non-secret runtime settings with bounded typed validation,
  revision checks, superadmin history/revert and operation-consistent snapshots.
  Revert uses a controlled explicit confirmation dialog rather than native confirm.
- Add optional DEV staff schema/roster and explicit preview/confirm transfers,
  preserving existing learning, audit and authorization policy. Archived units
  remain discoverable; archive uses a controlled confirmation dialog.
- Persist corrected import previews and preserve current linked department on
  qualification restore. Permit harmless UPDATE through locked validation while
  retaining HR, placement and reactivation guards. Cancelled/superseded history
  no longer suppresses a new required enrollment; completed history still does.
  Generic branch import now reports accurate created/updated branch counters;
  historical committed receipts are not rewritten.
- Bound impact history to affected employees and aggregate workspace counts
  linearly in the bounded hierarchy. The25,000 relevant-row safety ceiling still
  fails closed. Production deployment is not part of this candidate approval.


### Security

- Refresh exact security pins after blocking release-time audits: source-map-js
  1.2.2 and multidict6.9.1. Preserve whole-graph blocking audits and existing
  application/framework versions; no advisory exemptions or provider changes.

### Added

- Implement an optional manual ChatGPT reserve using the official pinned Codex CLI
  and managed ChatGPT login, with superadmin readiness/confirmation/revision-checked
  activation and emergency disable. Add an authenticated bounded private connector,
  isolated runtime and fixed-destination network edge; no default or migration
  enables the reserve. Synthetic local container failover passed with the current
  subscription. This is not a production deployment or vendor hosted-use approval;
  no paid API, raw subscription-token form or automatic activation is introduced.

- Add strict V5 DEV activation packets for lesson correction, exact schema0178
  evidence and independent workbench/document/correction flags. All nine flag
  inventories precede writes; new keys use single-key idempotent writes with
  immediate readback and stop on first failure. Legacy V1-V4 are unchanged.
  This is deployment tooling, not a new public activation or production release.
- Add opt-in synthetic learner-history proof around actual correction application:
  completed release-bound enrollment/attempt and active certificate, all-column
  preservation across apply/replay/refusal, exact catalog-bound local FKs and35
  critical source bindings. Original default verifier contours are unchanged;
  owned synthetic runtime27 and local independent149 are accepted, while public
  activation/browser/provider semantics remain separately gated.
- Add correction-owned durable estimate accounting and bounded metadata maintenance
  in additive0178: separate admission/pre-provider/result commits, exact original
  UTC-month refunds, conservative interrupted-outcome reconciliation, unexecuted
  preview retention24h after expiry and application-receipt retention90days.
  The pre-provider marker is not actual invocation or spend evidence. Local
  implementation remains default-disabled; no public migration or activation.
  Derive interrupted-outcome receipts from freshly locked accounting state,
  rather than the maintenance candidate snapshot, including concurrent start markers.
- Add an independently disabled, confirmed AI lesson correction panel in the draft
  course editor: server-owned revision/seal, before/after and source references,
  explicit review consent, receipt-first uncertain-result recovery and exact-seal
  retry. Preserve later manual edits and historical receipts; block editor writes
  during application. RU/KK/EN help explains renewed source/quiz/course review.
  This is local UI integration, not public activation or semantic-quality proof.
- Add independently disabled confirmed draft lesson correction application:
  one transaction coordinates lesson/quiz review invalidation, approval
  supersession, course review reset and an immutable digest receipt. Replay
  returns the historical receipt without overwriting later authorized edits.
  Approval NOWAIT prelocks refuse contention before writes. Additive0177 and
  exact-tenant purge ordering remain unactivated in public. Isolated DEV application
  transactions passed24 checks; public integration/browser/release gates remain
  open. No publication, assignments, learner history or provider calls on apply.
- Return a fixed, non-cached busy conflict when confirmed draft correction cannot
  acquire a row lock within its existing limit. The losing caller rolls back;
  receipt lookup and an explicit same-seal replay recover the durable result
  without a second correction. No longer waiting or automatic retry is added.
- Add a separately disabled source-grounded draft lesson correction preview:
  exact original-document fact identity, bounded validated AI proposal, owned
  immutable reloadable before/after plan and idempotent budget admission.
  Additive migration0176 remains unapplied to public; separately validated apply/UI
  seams do not imply publication, learner-history change, voice or production activation.
  Preserve existing release snapshot callers while allowing explicit fresh reads
  for correction seals; refuse stale context, role loss and wrong-month refunds.
- Add explicit free-text assignment interpretation with editable course,
  department, date/time and notification fields. Reuse the existing tenant-aware
  provider route, then the server-owned preview and human confirmation path.
  Owned-plan corrections, cancellation/late-response safeguards and bounded
  admission are included; no voice, autonomous execution or new provider resource.
  Local/owned DEV evidence does not imply live-model or production acceptance.
- Add DB-owned successful execution timestamps and a bounded, tenant-scoped
  dry-run/apply function for workbench metadata retention (24h after preview expiry,
  90d after execution). Preserve legacy receipts without reliable timestamps and
  all learning/assignment history. No scheduler or public migration is enabled.
- Default-disabled methodologist workbench for a bounded text command assigning
  an existing published course once to the current members of a department:
  server-owned preview, explicit timezone/deadline, confirmation and atomic receipt.
- Reject stale membership/content and preserve existing assignments; replay a
  confirmed plan without duplicate enrollments or notification dispatch.
- Isolated Supabase DEV migration/RLS/rollback/concurrent-confirmation gate.
  General AI interpretation, voice input and production enablement are not included.
- Restore owned workbench previews and committed receipts by opaque plan URL,
  without automatic confirmation or browser-stored instructions/employee data.
- Extend isolated DEV coverage to notification atomicity/replay and overlapping
  manual assignments without dispatching mail or altering existing deadlines.
- Validate atomic activation-link preparation for existing never-activated learners,
  valid invitation reuse/expired supersession and silent assignments in the owned
  DEV schema; exclude public search-path fallback and require owned table resolution.
- Validate explicit employee placement, opt-in department descendants and stale
  plans after organization changes, including an observed concurrent employee move,
  in the disposable DEV schema. Add catalog-only RLS preflight; the existing
  unscoped pending-invitation exception remains an enablement blocker, not fixed.

### Fixed

- Repair Evidence V2 learner presentation: recover corroborated plain-text
  section headings without losing one-word commands, keep explicit source
  authoring/QA metadata traceable but outside teaching evidence, and preserve
  narrative topics in both grounded restoration and provider-outage fallback.
  Server-owned explanations use localized learner guidance while retaining
  exact selected claims, answer keys, choices and evidence references; numerical
  amounts are not mislabeled as deadlines and definitions are not called actions.
  Local offline regressions are separate from provider/runtime release gates.

- Reconstruct lesson-correction provenance through the generator's shared fact
  admission and canonical identity contract, retaining exact source/locator/hash
  checks. Structured preview refusals now differ from lost responses in RU/KK/EN;
  uncertain outcomes still retry only the same request after explicit action.

- Keep newly selected document sources after restoring an owned draft preview;
  isolate the six editable candidate fields from persisted generation metadata.
- Preserve the actual indexing failure message instead of replacing it with an
  unrelated upload timeout in the new document-draft workbench.
- Restore transaction-local tenant/user RLS context before recording an AI queue
  dispatch failure after admission commit; preserve the admitted job for replay.
- Keep course publication/unpublication, assignment recomputation, audit and
  keyed replay receipt atomic in one transaction. Build the response before
  commit clears tenant context; serialize same-course replay and return409 for
  conflicting keys without committing partial state.
- Resolve candidate resource names with a single paired outer quote wrapper
  after an exact miss, preserving literal quoted-name priority, tenant ownership,
  ambiguity and explicit confirmation. Legacy exact commands stay unchanged.
- Update workbench contextual help in RU/KK/EN for free-description interpretation,
  editable proposals, deadline clarification and fresh preview after corrections.
- Enforce the positive monthly budget on the first usage INSERT as well as the
  conflict UPDATE, with PostgreSQL integer-typed parameters. Preserve historical
  zero/default behavior and existing provider/settings values.
- Normalize edited HTML times to HH:MM:SS, disable incomplete assignment
  candidates and invalidate old confirmation after edits or reinterpretation.
- Add compatible bounded tenant bootstrap reads and server-owned creation context
  before local migration0172 removes broad tenant access and forces own-ID RLS.
  Preserve existing login/registration/demo behavior and validated platform access.
  Two-tenant synthetic DEV isolation proof passed; public migration/deployment
  and full neighboring FK/trigger/browser acceptance remain gated.
- Replace the broad pending-invitation SELECT policy in the local migration
  candidate0170 with an exact public-token scope usable only without tenant context.
  Share the scoped lookup across public view and activation; clear it before
  tenant reads, preserve terminal link reasons and existing OTP requirements.
  Synthetic two-tenant DEV proof PASS; public migration/deployment not performed.

## [0.11.67] - 2026-11-02

### Frontend

- Prepare the learning workspace for course authoring, assignments, learner
  navigation, evidence confirmation and scoped training results.
- Preserve session boundaries across authoring and learner workflows while
  retaining work through ordinary token refresh.

This candidate is frontend-only. The production API and workers remain on
version 0.11.66; no backend runtime, database, model or provider change is
included. Release and live acceptance remain pending.

## [0.11.66] - 2026-10-27

### Fixed

- Apply the minimum security updates required by current production audits:
  Next/eslint-config15.5.28, follow-redirects1.16.1, certifi2026.10.19,
  Pillow13.0.0 and pypdf6.21.2; retain blocking audit thresholds.

- Make employee name/personnel-number search case-insensitive for Russian and
  Kazakh text under the existing database collation. Preserve tenant/access/
  placement filters, literal wildcard escaping and server pagination.
- Search surname fragments automatically, retain query/position after reload,
  expose scope/removable filters, normalize stale position links and suppress
  stale rows/counts. Offer whole-company search and readable responsive columns.
- Isolate this staff-only release from the unfinished generation-engine candidate.
  No migration, employee-data change, new feature flag or model-routing change.

## [0.11.65] - 2026-10-19

### Changed

- Version/docs-only activation successor to the independently deployed64
  foundation: no-migration0183 and staff workspaceON after exact CI/DEV/artifact
  gates. Marker-aware64 is the backend rollback; old62 remains native UI rollback
  only after markers exist. No application/migration logic or model-route change.
- Production backend/native65 and ordinary synthetic live acceptance completed:
  date-only real-model assignment,31 audited runtime settings with controlled
  Cancel/revert, staff schema/guarded transfers and persistent import corrections/
  accurate counters/qualification placement. Existing QA history preserved.
  Narrow approved failed63 local image cleanup clears critical disk90→88%;
  warning remains, watchdog success/timers active and thresholds unchanged.

## [0.11.64] - 2026-10-19

### Fixed

- Repair the fresh0183 staff migration precondition for its actual non-BYPASS,
  FORCE-RLS table owner: exclusively lock the three participants, use the existing
  transactional owner-maintenance visibility pattern for the integrity check,
  and restore FORCE before feature DDL. Preserve the named failure contract,
  legacy data, policies and permanent schema; no external unforced window or
  privilege expansion. A populated-owner DEV regression covers valid
  links and four corrupt-link cases, with owned schema/role cleanup.
- Carry forward the same four bounded product improvements from63. The immutable
  version63 release failed before migration commit or service switch and was
  never production-deployed. Version64 supersedes it; production acceptance is
  separately required. DEV already at0183 does not replay the precondition;
  isolated populated-owner migration evidence proves the fresh upgrade seam.

## [0.11.63] - 2026-10-19

### Added

- Optional staff schema/roster and reviewed employee/subtree transfers, with
  preserved previous learning, immutable receipts and explicit impact preview.
- 31 typed, audited non-secret operational settings in the superadmin UI; next
  operations use new values without a release, existing operations keep a snapshot.

### Fixed

- Date-only assignment follow-ups preserve the previously supplied course and
  department. Default budgets30/40/8s fit the90s total without route activation.
- Runtime revert uses a controlled dialog with cancel/no write, frozen revision,
  pending guards and stale-session/revision recovery instead of native confirm.
- Corrected generic/legacy import names persist, linked qualification placement
  survives restore, and branch create/update counters match persisted changes.

### Delivery and preservation

- Explicit coordinated staff flags require version63 and additive schema0183;
  protected backend/native packets retain legacy shapes and current model routes.
  Apply0182+0183 only after backup/restore and isolation gates; retain additive
  schema/audit on binary rollback. No voice/iSpring/ASUS/1C or paid-resource change.

## [0.11.62] - 2026-10-19

### Added

- Configure a tenant's course-completion and individual-test PDF forms using a
  closed field catalog, required identity/course/outcome fields and a real preview.
- Download a configured test result immediately after submission and again from
  attempt history after reload, before completing the entire course. Bind each
  document to the exact attempt and its snapshotted template; preserve legacy,
  complete audit, public export and tenant/assignment boundaries.

### Fixed

- Align enrolled-test availability with the existing zero-day deadline guard;
  a completed lesson with zero deferral expires immediately in both views.
- Print separate-test identity once with default-selected fields; preserve
  mandatory exact test/attempt identification when optional title is deselected.

- Replay an existing result without rebuilding it from current template settings;
  check assignment scope before classifying form availability; avoid a false local
  list ordinal on a single-attempt PDF. Persist validated quiz deferral settings,
  including zero, without changing attempts or bypassing historical edit guards.

### Scope

- Selected package from production master only. No unrelated DEV iSpring, staff
  workspace, assistant/model/reserve, schema, infrastructure or billing changes.
  User instructions updated; production execution and live acceptance are gated
  separately and are not established by this release-note entry.

## [0.11.61] - 2026-10-18

### Fixed

- Staff-import review source-cell columns follow the actual workbook/CSV header
  mapping, including reordered/custom headers and separate first/last names,
  instead of assuming a historical fixed column layout. Missing fields no longer
  invent coordinates. Matching, identities, import modes and writes are unchanged.
  Original-cell row provenance for merged/forward-filled values is not changed.
- Recognize the same parent by its stable key when a repeat file omits the optional
  parent display name, instead of falsely requiring a reviewed transfer. Keep
  canonical and compatibility preview actions synchronized, and apply staff match
  actions using the actual stable key.
- Block Excel import matches to deactivated staff in preview and recheck locked
  identities before any commit writes. A file cannot silently undo offboarding,
  including when an account was deactivated after preview approval.

## [0.11.60] - 2026-10-18

### Fixed

- Restore source-owner choice/clear, stable reader navigation and role-scoped
  progress/evidence, route-filter synchronization, program date/audience state,
  competency-course linking and typed canonical organization-unit selection.
- Harden approval/resume and ordinary module actions; refuse native publication
  when the current reviewer/learner clients have no renderable lesson or test.
- Prefer workplace actions and critical stop conditions over source-authoring
  metadata in generated tests; preserve legitimate operational/legal rules and
  existing question-density limits. Retain multipart document-answer completeness.
- Surface unavailable WhatsApp status with retry, translate gateway failures and
  prevent status-object-driven immediate polling. No channel is activated.

No schema migration, model-route/reserve/voice change, optional advanced editor,
staff-workspace rollout, provider tier/resource or customer-data mutation.

## [0.11.59] - 2026-10-16

### Added

- Publish the approved male-Qwen methodologist video guide: eight processes,
  69 step controls, Russian subtitles and downloadable MP4s. Keep the link directly
  below the methodologist menu logo and retain the screenshot/text guide.
  Frontend-only release; API, database, voice input and reserve settings unchanged.

## [0.11.58] - 2026-10-16

### Fixed

- Preserve all requested dimensions in document-content answers through validated
  private answer parts, server-owned assembly and per-part evidence. A missing
  part is rejected rather than silently accepted as a complete answer. Compare
  opposing source positions within the same part; preserve explicit missing facts
  and genuine conflicts without changing the public answer/history contract.
  Conservative RU/KK/EN actor/record-retention hints do not infer an action
  duration from a record-retention question. No extra inference, retry, provider
  configuration, schema, voice or reserve activation is introduced.

## [0.11.57] - 2026-10-15

### Fixed

- Balance document-dialogue retrieval across selected sources and use substantive
  opening text instead of a heading-only fallback. Allocate up to sixteen exact
  evidence windows within the same24000-character ceiling, so short chunks do not
  hide later rules. Preserve all source/tenant/revision/hash checks. Clarify source selection and
  supported negative comparisons without rewriting model statuses after the fact.
  Keep conflict status scoped to the requested facts and distinguish unresolved
  contradictory text from proof that both rules are in force. No public response
  shape, migration, voice, reserve or provider-routing change.
- Re-evaluate repeated document questions against fresh source evidence without
  feeding their own earlier answer back into model recall; preserve the visible
  archive and other contextual turns. Distinguish a period's start event or the
  responsible role from an unasked duration when classifying conflicts.

## [0.11.56] - 2026-10-15

### Added

- Add separate content-question mode to saved document dialogues: grounded answers,
  contextual follow-ups, missing/conflicting evidence, verified source quotes,
  excerpt opening and authenticated original download. Questions never edit the
  course brief or execute generation/publication/assignment. Preserve private
  history, exact request recovery and source/index reauthorization. No migration,
  voice change, reserve activation or provider-resource change. Runtime acceptance
  remains separately gated; old55 cannot render new answered histories on rollback.

## [0.11.55] - 2026-10-15

### Added

- Save private, source-bound document-preparation dialogues for methodologists:
  recent tasks, explicit parameter saving, bounded conversation history and
  read-only restoration after reload/reopening. Contextual follow-ups refine
  the current course brief without automatically starting generation.
- Add additive0181 actor/tenant-isolated task and exchange archives with FORCE
  RLS, durable request keys, pending/interrupted recovery and immutable terminal
  exchanges. Existing document plans and generation jobs remain the sole
  execution/receipt owners; changed drafts invalidate old ready previews.

### Fixed

- Restore a linked generation job when reopening its saved document task; retain
  opaque recovery locators after ambiguous responses. Settle cancelled admission
  commits before compensation and distinguish source, budget, storage and provider
  failures. Legacy document fingerprints remain unchanged.

Voice and reserve activation are excluded. Deployment and real-provider acceptance
are separate gates recorded in the release notes, not inferred from this entry.

## [0.11.54] - 2026-10-15

### Fixed

- Repair production-only Cyrillic name lookup in assignment previews: expression-
  local ICU lowercase on both bound operands replaces mixed SQL/Python lowercase.
  No schema/global locale/provider change. Add C-collated actual service regressions
  on owned Supabase DEV tables, alongside RU/KK/quoted-name SQL-contract checks.
  ChatGPT reserve remains OFF; voice and completed learning are untouched.

## [0.11.53] - 2026-10-15

### Added

- Optional manual ChatGPT reserve through the pinned official Codex CLI and
  managed ChatGPT login. Superadmin readiness, explicit activation confirmation,
  revision-checked routing and emergency disable; default and installed route OFF.
- Credential-free connector image build/provenance and isolated private runtime,
  fixed-destination ingress/egress, bounded subprocess lifecycle and sanitized
  failures. No paid API, voice or automatic fallback activation is introduced.
- Additive schema0180 expands the routing catalog without changing its saved row.
  Release controller binds version53 to exact179->180; existing51/52 contracts
  remain179. Isolated DEV migration/RLS and exact runtime acceptance are separate
  deployment gates; local CLI success is not a production or vendor entitlement claim.

### Included

- The previously DEV-tested, not production-released0.11.52 assignment-dialogue
  package below, including bounded provider failover and same-plan recovery.

## [0.11.52] - 2026-10-15

### Added

- Continue one department assignment through bounded user-only dialogue: supply
  missing details, edit the candidate, inspect the existing authoritative preview,
  then explicitly confirm. Owned ready plans exclude stale client drafts.
- Open course assignments from a server receipt, including after reload; existing
  receipts gain computed course metadata without a storage rewrite or migration.

### Fixed

- Bound each assignment-intent provider attempt to8seconds within the existing
  whole30second deadline so a slow primary cannot starve configured fallback.
  One transport attempt per enabled provider, no semantic retry; other AI callers,
  provider/model order, BYOK isolation and shared configuration are unchanged.

- Preserve unknown confirmation ownership and opaque plan locator across reload,
  recover by same-ID reads/reconfirmation only, and distinguish typed known409
  rejection from a network-unknown result. No automatic repeat or assignment.
- Keep rejected subgroup/relative-date drafts from silently widening or guessing
  a later proposal; support bounded explicit whole-department corrections. Long
  current requests remain accepted without silently truncating follow-up context.
- Clear local dialogue on language/session/tenant changes without discarding an
  unresolved confirmation. Voice, roles, providers, billing, schema and enrollment
  ownership are unchanged. Release/real-provider acceptance is tracked separately.

## [0.11.51] - 2026-10-14

- Save private selected-lesson assistant dialogue and restore it after reload.
  Separate actor/tenant/course/lesson/language archives, paged reads and bounded
  server-owned recall; archived proposals are passive, unverified text.
- Reconcile lost responses through read-only history without another model call;
  return completed same-key replies, block pending requests, report interruption.
- Add compatible schema0179 with FORCE RLS, current ownership checks and terminal
  exchange guards. Revalidate and briefly lock ownership after inference; preserve
  connection release during inference and existing guarded tenant cleanup.
- Keep source preview/consent/application independent; no automatic lesson edits,
  provider/model/tier changes, voice, assignments or learning-history rewrites.
- Bind protected correction-enabled releases to the known version51 schema179
  epoch, preserving legacy39..50 schema178, exact backup/rollback and explicit flags.
  Installation uses the separate protected release-plane upgrade, not an app bypass.

## [0.11.50] - 2026-10-14

- Keep lesson save/discard controls reachable on laptop-width screens with
  a wider editor, wrapping toolbars and properties moved below until wider layouts.

- Explicitly send an eligible plain-text assistant follow-up for source review
  after a selected-lesson proposal; never silently reuse the earlier card or
  automatically apply a dialogue answer.

### Added

- Stage a selected lesson's unverified chat proposal in the existing source-owned
  correction panel, without a request or direct PATCH. Preview/source review/
  consent/sealed application/receipt remain explicit. Guard dirty/pending/unknown
  and stale context; recover the same key/plan without creating a new generation.
  Course/module legacy behavior and manual lesson editing are preserved.

## [0.11.49] - 2026-10-14

### Added

- Authenticated current-source document downloads from AI lesson correction,
  readable filenames, per-document actions, localized errors and explicit warning:
  fragment hashes do not prove historical file version. Manual download only.
- Bounded completed editor dialogue, including proposed lesson text. Ephemeral,
  scope/language-bound untrusted history; current server context stays authoritative.
  Last4 whole exchanges/32000 code points; no intros/errors/authority metadata.

### Fixed

- Exclude refusals and replay-ineligible quoted-instruction prose from history
  so they do not poison later legitimate questions. Honor validated RU/KK/EN language.
- Acknowledge complete selected-lesson proposals without a misleading empty-answer
  label; localized review/manual-apply wording, unchanged fail-closed guards.
- Cancel source preparation on context replacement, clean owned Blob URLs and
  retain only one lazy prepared file; no embedded file execution or automatic download.
- Bind editor chat to course/focus/actor/tenant/session/language; discard stale
  replies, errors, busy changes and apply callbacks. Guard one pending Apply;
  client abort is not server rollback.

## [0.11.48] - 2026-10-13

### Added

- Add a standalone Russian methodologist guide with 24 production screenshots,
  numbered interactive highlights, offline HTML download, print and eight steps
  from source upload through lesson/test review, publication, assignment and
  results. Only synthetic QA data; no administrator actions or external rendering
  dependencies. Pin its link below the cabinet logo for the active methodologist
  role; preserve other roles and existing navigation.
- Bound desktop guide navigation to the viewport so download/reset controls stay
  reachable; keep mobile layout single-column and progress text accessible.

### Release boundary

- Frontend-only candidate. Production API/workers remain on accepted 0.11.47;
  no runtime backend, database migration, flags, customer-data or provider changes.

## [0.11.47] - 2026-10-13

### Fixed

- Align contextual help with actual role/page workflows in RU/KK/EN: add
  announcements, surveys, reviewer and course reader/editor/template/quiz-preview
  topics; retain legacy-page owners with exact dynamic-route matching. Explain
  campaign launch, program audience, explicit course completion, certificate
  download/statuses and distinct platform operation consequences.
- Follow actual DEV controls: fill survey fields before Create, warn that selecting
  a learner rating submits immediately, place passing-score verification in the
  quiz editor and use displayed certificate status labels. Failed approval reads
  no longer appear as an empty successful history or permit request creation.
- Fix tenant-admin approval loading without granting course authoring or
  requester writes: dedicated tenant-scoped metadata catalog, existing audit-read
  permission for request history, read-only status actions and active-context
  stale-response isolation. API-first rollout, no migration or permission-table
  change. Real owned Supabase DEV route/SQL/RLS proof includes two tenants,
  empty/foreign context, denied active roles and cleanup/public-neutral readback.

## [0.11.46] - 2026-10-12

### Fixed

- Preserve ruled digital-PDF table relationships after lightweight conversion.
  Cross-check each cell against the same original PDF's stroked grid and unique
  converted text; restore only verified tables, preserve surrounding prose and
  fail closed on ambiguous or incomplete recovery instead of text-only fallback.
  No converter-service deployment, dependency, model, budget or schema change.
- Preserve source list numbers in the shared author/learner lesson renderer,
  including headings between steps and non-consecutive markers.
- Let methodologists start a new course from a saved assessment-review draft
  without cancelling that job or changing the retained draft. Other active,
  resumable and failed-generation cancellation behavior is unchanged.
- Download certificates through the already-authorized API with `direct=true`,
  including Supabase-backed DEV. Preserve legacy signed-URL redirects by default
  and the existing integrity/tenant/learner checks; do not widen browser CSP.
- Validate the canonical DEV evidence root before constructing provider access or
  executing a release. A receipt-path error must never follow provider mutations.

### Verification boundary

- Multiformat production baseline retains TXT, Markdown and complex-rule source
  meanings, but its identical-source PDF loses all three table mappings. That
  original PDF draft remains unpublished and unassigned. Local exact-converter
  replay restores all six missing table cells; DEV and production acceptance of
  the candidate remain pending until recorded in the release notes.
- Synthetic timing is not a measured comparison with a human methodologist.

## [0.11.45] - 2026-10-12

### Fixed

- Preserve dashboard enrollment scope while computing lesson resume links.
  Ordinary students see certificate totals across all own assignments;
  personal-link sessions remain restricted to the exact enrollment. Add a
  regression and an isolated Supabase DEV service/SQL gate with tenant/user
  negatives and owned-schema cleanup. No migration or frontend rebuild.

## [0.11.44] - 2026-10-12

### Changed

- Preserve complete FAQ answers, numbered procedures, prose/table source order
  and labelled values across chunk boundaries. Keep table-question alternatives
  bound to the exact source identity and both independent review gates.
- Correct conflict/prohibition questions only for unambiguous source rules;
  retain conditional exceptions. Use the existing one semantic repair for
  answer-length feedback and stop unchanged repairs without another paid judgement.
- Keep automatic course density source-adaptive rather than cap it at the
  lightweight storage estimate; persist the bounded ceiling for resumed jobs.
  No model, repair-budget, billing, schema or historical-course changes.
- Add frozen synthetic sources, independent gold, real-provider timing/usage
  receipts, searchable PDF variants and an explicit paired-human protocol.
  Preserve source-bound assessment repair identities, fail-closed malformed or
  unresolved sources and the source-role fallback across consecutive tables.
- Accepted real DEV draft has10 lessons/20 questions; separately released
  production44 real draft has10 lessons/18 questions. Both retain23/23 reviewed
  source meanings and27/27 labelled table cells. Production browser checks every
  lesson and question/key form; normal cleanup independently leaves0rows in116
  tables and0owned source files, permanent QA unchanged. Current state and bounded
  limits are recorded in PRODUCTION_READINESS.md. No universal quality or measured
  human-efficiency claim; generic tenant purge is not repaired by this package.

## [0.11.43] - 2026-10-10

### Fixed

- Preserve plain-text source headings and operational facts while excluding
  narrowly identified authoring/QA metadata from learner material. Use
  source-owned lesson headings and answer explanations rather than internal
  document/answer-position language. Preserve immutable assessment keys,
  source grounding and fail-closed publication gates. No schema change.
- Keep complete categorical action prohibitions ending in «запрещено» aligned
  with a source-owned admissibility question and binary opposite. Do not recast
  a prohibition as a positive-action answer or blindly invert negated, mixed or
  quoted rules; numeric context does not make prohibition guidance a value label.

## [0.11.42] - 2026-10-08

### Security

- Update Next.js and its matching ESLint config15.5.24 ->15.5.27 to clear
  GHSA-4jqv-mc3x-m676 and GHSA-mcj8-r9mp-w47p reported by the native release
  audit. Keep the15.5 branch, blocking audit and existing Node/React versions.

### Verification

- Use the manager's enrollment-assignment endpoint, not self-enrollment, in the
  database-backed PIN boundary test; assert the exact learner and course first.
- Supersede the undeployed0.11.41 candidate without changing its immutable tag.

## [0.11.41] - 2026-10-08

Status: blocked before deployment by dependency audit and a test-harness route
error; immutable tag retained. Superseded by0.11.42.

### Fixed

- Keep course-PIN programme actions within the exact enrollment scope; explain
  account sign-in for other courses instead of offering links that return404.
  Programme reads in personal-link sessions no longer materialize other courses.
- Prevent accidental manual submission of incomplete quizzes while retaining
  timed automatic submission and accurate answered counts after deselection.
- Wrap My courses filters on narrow screens and update programme audience counts
  from authoritative assignment readback, excluding cancelled assignments.

### Release boundary

- API and three workers plus native frontend; no migration from existing0178,
  no feature-flag activation, voice, antivirus, landing or provider/billing change.

## [0.11.40] - 2026-10-07

### Fixed

- Restore the importing tenant's transaction-local context after a durable staff
  import commit, before the ordinary inline assignment-rule recalculation. The
  caller-controlled no-commit path is unchanged.
- Include tenant-owned positions in ordinary superadmin tenant deletion, after
  dependent users/rules and before departments. No broader deletion authority,
  database migration, antivirus activation or frontend functionality is added.

### Security

- Update the repository's Sharp override and matching frozen dependency graph
  to0.35.5 after GHSA-wq5f-xc86-pv6w blocked CI. This release targets backend
  services only; the existing production frontend is not republished or patched.

## [0.11.39] - 2026-10-06

### Added

- Source-grounded AI correction of one draft lesson: editable instruction,
  reloadable before/after proposal, original-source references, explicit human
  confirmation and immutable application receipt. Applying marks the lesson,
  related quiz and course for renewed review; it never publishes or assigns them.
- Conservative same-request and same-seal recovery preserves later manual edits
  and does not add a second admission charge. Correction metadata retention and
  accounting are tenant-owned in additive schema0176–0178; learner history stays.
- Protected backend schema2 and native packet4/build-config3 bind explicit
  workbench/document/correction flags to the exact image/artifact. Four-process
  effective settings readback, compatible old-image OFF behavior, and rollback
  preserve existing workbench/document capabilities without editing runtime.env.

### Fixed

- Reconstruct generated source references through the shared admission and
  normalization seam, not raw fact IDs; retain source ownership/hash/locator and
  uniqueness checks. Structured authoritative4xx refusals allow deliberate new
  submission; uncertain transport/server outcomes retain same-key recovery.

### Security

- Refresh blocking security pins source-map-js1.2.2 and multidict6.9.1 without
  advisory exemptions, plan/resource changes or framework upgrades.

Release candidate only until exact CI/artifact/protected deployment and bounded
production acceptance are recorded in PRODUCTION_READINESS. DEV27a bounded live
correction is accepted; voice, autonomous execution and whole-product quality are
not included. Earlier Unreleased foundation entries retain implementation-time
boundaries and do not override the current release verdict.

## [0.11.38] - 2026-10-05

### Added

- Document-draft workbench: document upload/indexing, editable text interpretation,
  reviewed course purpose, immutable source/version preview and human confirmation
  linked to exactly one existing evidence_v2 generation job. Reload and confirmation
  replay preserve the original job. Additive schema0175 enforces FORCE RLS, actor
  ownership, source freshness and DB-owned admission time.
- Explicit compatible DEV V4 and native schema3 activation packets with two typed
  feature flags and digest-bound build-config2. The privileged eight-field frontend
  manifest and existing generation/assignment routes are unchanged.

### Fixed

- Detect lesson-level answer-length shortcuts before assessment acceptance and
  use the existing single repair pass without changing source-owned keys. Failed
  repair or a shortcut exposed by final deduplication requires explicit review.
- Match complete inflected duration units rather than prefixes such as
  «частичная», «деньги» or «дневник» in source and assessment classifiers.
- Localize document-workbench controls in RU/KK/EN without aborting in-flight
  upload or command requests when switching interface language.
- Describe the document-to-draft workflow, source indexing, editable parameters,
  preview expiry and same-job reopening in contextual help for RU/KK/EN.
- Preserve upload/indexing and the ready source catalogue when a methodologist
  edits the instruction or course parameters during upload.
- Supply the document interpreter with the exact candidate JSON schema, including
  enum and length constraints; keep strict rejection of prose/translated enum values.
- Restored document interpretation cannot overwrite the methodologist's current
  source selection with stale generation parameters.
- Release checks reject incomplete provider inventories and missing configuration
  evidence before deployment. Document activation requires workbench activation.

### Scope

- This is a release candidate until exact DEV/provider/worker/browser acceptance
  and production readback pass. Voice, lesson corrections, autonomous publication
  and assignment changes are not part of this release.

## [0.11.37] - 2026-10-04

### Added

- Free-description assignment interpretation, editable proposals and contextual
  deadline correction, followed by a fresh server preview and explicit human
  confirmation. No voice input or autonomous action is enabled.

### Fixed

- Resolve one paired outer quote wrapper after an exact catalogue miss, with
  literal-name priority, tenant isolation and ambiguity preserved.
- Clarify workbench help in RU/KK/EN and normalize edited HTML time fields.
- Commit course publish/unpublish and their replay receipts atomically; avoid
  postcommit tenant-context reads and duplicate transitions on same-key races.
- Preserve existing positive monthly AI budget enforcement on first insert.

### Verification

- Exact DEV41e6849f CI all7SUCCESS; ordinary browser correction/confirmation/
  receipt reload, independent ordinary API readback, real publication/replay and
  scoped persisted-state/deadline checks PASS. Disposable tenant removed by the
  guarded API, ten-table absence PASS; retained QA remains2users/2courses/
  2assignments. Version37 packaging and protected production gates remain separate.

## [0.11.36] - 2026-10-03

### Fixed

- Keep superadmin tenant-update response reads inside the original transaction
  and return only after a successful commit, avoiding false failures after a
  durable RLS-scoped update.
- Reload training-log parent readiness after signed-copy review so PDF/ZIP
  export controls appear without manual navigation; preserve review errors.
- Use provider-neutral invitation email status text in Russian, Kazakh and
  English. Permanent synthetic QA stands are no longer demo-limited; existing
  provider plans, tenant settings and completed learning history are preserved.

### Added

- Verify the real public invitation request-code/accept endpoints with captured
  synthetic mail and real OTP creation/consumption. Database, Redis and transport
  persistence remain explicitly simulated; no production receipt is claimed.

## [0.11.35] - 2026-10-03

### Fixed

- Remove an exact duplicate first lesson title only in the learner reader; keep
  authoring previews, other headings and stored course content unchanged.
- Name the best saved quiz score explicitly in Russian, Kazakh and English.
- Show quiz-specific learner help instead of generic course instructions.
- Label completed dashboard courses as opening the result, not continuing study.

## [0.11.34] - 2026-10-03

### Fixed

- Keep the native Linux/musl frontend bundle within the approved capacity by
  excluding only incompatible optional GNU SWC/Skia binary files. Preserve musl
  binaries, package metadata/links, security audits and extracted-bundle smoke.
- Include the canvas PDF/dependency fixes from33, which was published but stopped
  before production mutation at the capacity gate. No helper/runtime/plan changes.

## [0.11.33] - 2026-10-03

### Fixed

- Render both admin template PDF previews with a locally bundled PDF.js canvas
  renderer instead of relying on a browser's native PDF iframe. Use the already
  fetched, MIME/signature-validated bytes; preserve original PDF download, cancel
  obsolete work and provide visible loading/error states plus accessible text.
- Restore the global restrictive frame policy and ordinary Next sidebar navigation;
  the two blob-frame exceptions introduced in32 are no longer needed.
- Refresh production frontend dependencies after a fresh blocking advisory audit:
  Next.js15.5.24, Axios1.20.0, Sharp0.35.4; PDF.js5.5.207 is pinned to the audited
  Node20-compatible, unaffected branch. No audit exemption or native helper change.

## [0.11.32] - 2026-10-03

### Fixed

- Allow validated local PDF previews only on the two exact admin template routes,
  retaining the global framing/object/security policy; reject wrong MIME/signature
  before creating a preview URL and cancel obsolete automatic preview requests.
- Remove inaccessible student catalog navigation and route quiz-empty guidance to
  assigned courses; use the canonical refreshed API for My Courses with visible
  load failure/retry and stale-response guards after session loss.
- Keep training-log course titles read-only for the active admin role; preserve
  methodologist navigation in both mobile and desktop layouts.
- Split mandatory-training/training-log help and correct audit filter guidance
  in Russian, Kazakh and English to match actual controls and permissions.

## [0.11.31] - 2026-10-03

### Fixed

- Cancel tenant-wizard Next's native default action and separate its button from
  the final submit control. Advancing the company step must not trigger native
  administrator-field validation; retain explicit final-submit mock regression.
- Route the missed operations-page consumer through existing cookie-refresh API,
  preserving `/v1` paths, preview bodies and confirmation-only mutations.

## [0.11.30] - 2026-10-03

### Fixed

- Make contextual help follow actual role-specific controls and prerequisites,
  including assignment previews, program recurrence, source actuality,
  candidate campaigns, competency/rule registries and approval boundaries.
- Distinguish empty document catalogs from search/filter/lifecycle results and
  provide an explicit return to active documents.
- Give course, quiz, AI-generation, staff and training-log fields accessible
  names; reject blank/whitespace quiz titles and label configured quiz time limits.
- Localize workbench controls without claiming multilingual command parsing;
  start with a blank command and retain explicit preview/confirmation semantics.
- Preserve nested resource navigation, clarify program-cycle prerequisites and
  separate deadline-change history from learning periods.
- Name AI-chat controls, contain keyboard focus and support Escape/restore focus;
  remove the duplicate public login skip link.
- Reuse session-refresh-aware transport on platform tenant/provider/model screens;
  validate tenant-wizard prerequisites, label platform forms, and suppress first-
  tenant onboarding for loading, failed or nonempty organization lists.

### Changed

- Require justified bounded CodeGraph navigation for shared-source investigation,
  with source-verified relations, explicit stale/unavailable fallbacks and measured
  startup/index overhead. Preserve Graphify for unresolved relationships.

## [0.11.29] - 2026-10-02

### Fixed

- Permit exact superadmin tenant row locks by the non-bypass purge-function
  owner under forced RLS. Keep real owner updates rejected and runtime grants
  unchanged. Add isolated non-bypass regression and bounded173-to174 DEV gate.
- Persist sanitized native frontend controller timeouts and bound artifact
  downloads separately from ordinary commands; preserve exact artifact identity.

## [0.11.28] - 2026-10-02

### Added

- Private methodologist-workbench navigation is controlled by the same literal
  build flag for sidebar, command palette and direct routes; other roles and
  manual assignment navigation remain unchanged.
- Explicit native release packet schema2 binds a typed workbench flag to the
  immutable build configuration, both inspections and bridge evidence. Default
  OFF/schema1 remains compatible; enabled artifacts require version0.11.28+.
- Existing DEV release controller adds a bounded prepare phase for exactly the
  API, worker and frontend flags, gated by final0172 schema evidence, successful
  exact-source CI and the existing Free/Hobby targets. Provider configuration
  observations are not runtime or product acceptance.

### Release status

- Candidate only. Supabase DEV public schema0172 and retained QA readback PASS;
  enabled exact-source DEV rollout/live acceptance and production B remain gated.
  No voice, general LLM interpretation, new provider resource or billing change.

## [0.11.27] - 2026-10-02

### Fixed

- Restore native frontend compatibility with the installed exact eight-field
  deployment manifest. Keep explicit workbench-OFF build evidence in a separate
  artifact/manifest digest-bound attestation, checked before staging and recorded
  in technical evidence. No production helper, privilege or Proxmox change.
- Reject missing, malformed, duplicate-key, mismatched or enabled compatibility
  build evidence; repeat validation during execution. Failed immutable0.11.26
  artifacts and their evidence remain unchanged.

## [0.11.26] - 2026-10-02

### Added

- Prepare the compatible expand phase for the bounded methodologist workbench:
  migration0169 installs tenant bootstrap helpers before compatible API/worker
  rollout, with the workbench explicitly disabled until final0172 acceptance.
- Source-bound isolated Supabase validation of existing policies, foreign keys,
  triggers and function privileges with assignment/invitation/retention journeys.
- Fail-closed staged DEV schema gate and exact permanent-QA revision assertions;
  no stand recreation, notification dispatch or retention scheduler activation.

Public rollout and feature enablement are not yet accepted. General AI intent,
document generation and voice remain outside this compatibility release.

## [0.11.25] - 2026-10-01

### Fixed

- Stack the native course outline above lesson content on narrow screens instead
  of squeezing both into desktop columns; protect content from horizontal overflow.
- Preserve desktop course navigation and all assignment, quiz and completion behavior.
- Initialize tenant AI form cancellation safely before the first Save click;
  abort old requests on token changes without leaving the new form stuck busy.

## [0.11.24] - 2026-10-01

### Fixed

- Restore the same bounded personal-assignment student after a full page reload,
  without selecting a previously logged-in methodologist or platform account.
- Keep assignment JWT expiry, exact enrollment, credential revocation and access
  deadlines unchanged; an invalid session stays unauthenticated on retry.
- Persist only a host-scoped HttpOnly browser credential, never a token or PIN in
  Web Storage; serialize credentialed PIN entry with existing session refresh.
- Clear limited assignment context on deliberate ordinary account login/logout;
  prohibit role switching or impersonation exit from limited assignment context.

## [0.11.23] - 2026-10-01

### Fixed

- Disable learner quiz selection, submission, automatic timed submission and retry
  when the attempt limit is exhausted or attempt history cannot be verified.
- Show the exhaustion/unavailable reason and a safe return-to-course link; retain
  confirmed quiz results when refreshing attempt history fails.
- Wait for both asynchronously rendered learner occurrences in the existing
  mobile-assignment regression without weakening its expected count or layout.

## [0.11.22] - 2026-09-30

### Security

- Pin PyJWT to2.15.1 consistently in Poetry/lock/requirements after the fresh
 2.14.0 audit finding; retain blocking SCA, algorithm/issuer/audience validation.
- Regress malformed NumericDate and deeply nested signed inputs through the real
  auth dependency:401 before any database lookup rather than an uncaught error.

### Fixed

- Carry forward0.11.21's mobile assignment layout correction, which was not
  production-deployed because fresh audit and duplicate journal ID gates failed.
- Assign a unique incident ID and verify the complete local release contract.

## [0.11.21] - 2026-09-30

### Fixed

- Keep assignment cards and native course selectors within narrow mobile screens;
  retain horizontal scrolling inside the enrollment table rather than the page.
- Document the release controller's existence-lock preflight and preserve both
  empty/nonempty locks without runtime mutation in regression tests.

## [0.11.20] - 2026-09-30

### Security

- Pin urllib3 to 2.8.0 in the Poetry production image and pip requirements,
  addressing the three advisories reported against 2.7.0 by the blocking audit.
  Preserve the fail-closed audit and verify all dependency pin surfaces.

### Changed

- Carry forward the daily-learning improvements prepared in 0.11.19, which
  was not production-deployed because its fresh dependency audit failed.

## [0.11.19] - 2026-09-30

### Added

- Add methodologist drill-down from failed/exhausted assessment counters to
  enrollment-scoped journal filters, consistently shared by rows, summary and CSV.
- Add a learner next-step card with actual assignment deadline, assignment reason
  and a bounded resume destination. Non-canonical overlapping assignments remain
  visible but cannot launch misleading continuation.

### Changed

- Label reminder and reassignment actions as plans rather than delivered work;
  link to the existing course-assignment workflow without automatic commands.
- Preserve browser-only action focus when journal filters change; keep that
  navigation metadata out of reporting and export API contracts.
- Share the existing cycle/deadline read projection between reporting and learner
  dashboard reads without database migrations or changes to delivery engines.

### Fixed

- Point methodologist assignment-operation links at the canonical `/assignments`
  route, retaining the selected course and enrollment context.
- Resolve pass-after-fail assessment drill-down consistently and count exhausted
  attempts per quiz rather than combining limits across quizzes.

### Security

- Pin PyJWT to 2.14.0 consistently in Poetry, its lock and requirements to address
  the blocking 2.13.0 dependency audit; retain the fail-closed SCA workflow.

## [0.11.18] - 2026-09-29

### Added

- Add a centralized, versioned privacy-processing policy for covered employee,
  tenant-team and training-report operations, with value-free append-only audit
  records tied to the business transaction.

### Changed

- Make the runtime audit ledger append-only by revoking direct update and delete
  privileges from the application database role while preserving the bounded
  tenant-purge path.

### Security

- Honor each tenant's configured AI provider in methodology chat, audience
  recommendations, learner assistance, question editing and job-description
  workflows instead of silently falling back to the platform provider chain.

## [0.11.17] - 2026-09-29

### Changed

- Preserve second-level precision when a methodologist reviews or changes an
  individual recurring-learning deadline, and refresh an already-open event
  history immediately after saving.
- Keep archived employee identity visible in recurring course and program
  history, rule cards and attention actions, including personnel number and
  active-state disclosure.

### Fixed

- Preserve a still-valid bounded superadmin tenant preview across full-page
  reloads without converting it into a renewable tenant session.
- Keep tenant identity and preview controls usable on narrow superadmin screens.
- Bound the combined Render DEV API/worker connection pools below the Supabase
  session-mode cap so browser acceptance and maintenance tasks do not fail with
  intermittent HTTP 503 responses.

### Security

- Store the existing 15-minute impersonation token only in an auth-path,
  HttpOnly, Secure cookie; validate platform actor, tenant, role and original
  expiry on restoration, and clear it atomically when leaving tenant preview.

## [0.11.16] - 2026-09-29

### Added

- Add complete recurring-learning occurrence history for native courses and
  learning programs, including stable sequence numbers, frozen content-release
  identity and original versus effective participant deadlines.
- Add reason-required participant deadline changes with append-only tenant
  history and a methodologist workflow in Russian, Kazakh and English.

### Changed

- Use effective recurring deadlines consistently in the training journal and
  reminder projection while preserving original occurrence dates.
- Reschedule only reminders that have never entered a delivery attempt; sent,
  failed and delivery-uncertain records remain immutable history.
- Bind program certificates to the exact program-assignment enrollment rather
  than another completion of the same course.

### Fixed

- Allow source-actuality mutations during bounded superadmin tenant support
  without storing the platform operator in a tenant-owned author foreign key;
  the real operator remains in the audit trail.
- Report overdue active program occurrences consistently with course
  occurrences and the training journal.

### Security

- Add FORCE RLS and read/insert-only runtime access for participant deadline
  events, revoke runtime deletion of course occurrences, and reject malformed
  legacy occurrence/release anchors during migration.

## [0.11.15] - 2026-09-28

### Fixed

- Restore superadmin tenant deletion when a tenant contains source-actuality
  policies or document-change reviews by purging those records before their
  referenced documents and users.
- Make the exact-SHA DEV release controller resumable after provider build
  failures, and remove Render DEV's unused Uvicorn hot-reload extra.
- Keep deletion limited to the exact active tenant and an authenticated
  superadmin session; ordinary methodologists retain no delete permission on
  source-actuality history.

### Security

- Add DELETE-only RLS policies for the two source-actuality tables, scoped to
  `lms_app`, the exact `app.tenant_id`, and `app.is_superadmin=true`.
- Split the former permissive tenant `FOR ALL` policies into SELECT, INSERT and
  UPDATE policies so their OR semantics cannot authorize ordinary tenant
  deletion after the bounded DELETE grant is introduced.

## [0.11.14] - 2026-09-28

### Added

- Add tenant-scoped source ownership and review dates, immutable revision impact
  analysis, and explicit methodologist decisions for controlled course updates.
- Add a documents-page workflow in Russian, Kazakh and English that shows the
  latest source revision, affected learning content and reviewable next actions.

### Changed

- Create a separate reviewable draft for accepted source changes while
  preserving published releases, completed learning history and assignments.
- Require the latest active source revision and production-shaped direct-source
  conversion before impact analysis; no generative provider call is required.

### Fixed

- Keep impacted lessons and quizzes in their existing review-state contracts,
  including course-level provenance, and materialize trigger-updated review data
  before async API serialization.
- Preserve an absent review date as empty instead of inventing a browser-local
  timestamp.

### Security

- Enforce FORCE RLS, active same-tenant methodologist ownership and immutable
  resolved decisions for source-actuality records.

## [0.11.13] - 2026-09-28

### Added

- Add a deterministic corporate-readiness acceptance runner and a
  machine-readable journey contract for assignment, completion, signed-copy,
  evidence-export and reassignment verification on synthetic contours.

### Changed

- Make DEV responsibility checks load their explicit environment before API
  imports, keeping test execution independent from ambient process state.

### Fixed

- Recover a provable historical assignment window when a retained access
  policy has an absolute deadline but no relative duration, while preserving
  immutable predecessor evidence and remaining fail-closed for unprovable
  policies.
- Show the canonical API error message first in the course-assignment UI so a
  methodologist receives the actionable reassignment reason.

### Security

## [0.11.12] - 2026-09-28

### Added

- Add a read-only product-state reconciler that classifies exact runtime
  alignment, legitimate split ancestry and unknown production drift across the
  published source release, API health and native frontend health.

### Changed

- Make the AI course critical-journey gate execute the accepted four-interface
  source, plan, lesson and assessment regressions instead of relying only on
  older generic upload and persistence checks.

### Fixed

- Count all active and problematic course-generation jobs on the methodologist
  dashboard while still limiting the detailed list to five rows.

### Security

## [0.11.11] - 2026-09-27

### Added

- Add deterministic, digest-bound controllers for routine DEV releases and
  native CT137 release packets, including exact-SHA provider reconciliation,
  terminal evidence and focused contract tests.

### Changed

- Route the Release Runner through the deterministic release controllers on
  the normal success path instead of rereading broad project context and
  reconstructing mechanical provider operations through an LLM.
- Run release-controller syntax and contract checks in the canonical CI gate.

### Fixed

- Resolve policy from the packet's exact checkout and keep DEV-only releases
  out of the unrelated CT137 and SSH paths, preventing stale-checkout access
  failures and large repeated context reads.

## [0.11.10] - 2026-09-27

### Fixed

- Show the due date and the authenticated methodologist owner on open learning
  actions so an operational follow-up does not lose its deadline after saving.

## [0.11.9] - 2026-09-26

### Fixed

- Keep mandatory-training list and summary available when retained legacy data
  contains independent current enrollment chains for one employee and course.
  The read model selects the latest occurrence deterministically without
  rewriting or deleting training-log and evidence history.

## [0.11.8] - 2026-09-26

### Added

- Allow a methodologist to be assigned as the training-report owner for an
  organization unit subtree or employee group.

### Changed

- Restrict mandatory-training and training-log rows, summaries and CSV exports
  to an explicitly assigned methodologist audience while preserving tenant-wide
  reporting for administrators and unassigned methodologists.
- Show a clear scoped-reporting notice when a methodologist sees only assigned
  organization units and employee groups.

### Fixed

- Populate the employee-group responsibility selector with active
  methodologists instead of accidentally filtering the list as learners.
- Replace the unsupported Render Free pre-deploy migration assumption with an
  explicit fail-closed Supabase DEV public-schema gate.

### Security

- Enforce same-tenant, active-methodologist ownership for employee groups in
  both the API and the database trigger, with isolated Supabase DEV RLS and
  migration upgrade/downgrade verification.

## [0.11.7] - 2026-09-26

### Added

### Changed

### Fixed

- Classify the exact source claim selected for an assessment question instead
  of inheriting an unrelated deadline or rule label from another sentence in
  the same evidence paragraph.
- Keep expected course-generation acknowledgement responses out of the browser
  error console while preserving real generation failures as errors.

### Security

## [0.11.6] - 2026-09-26

### Added

### Changed

- Prefer distinct source entities before additional attributes when allocating
  the bounded three-question budget for a tabular lesson, without padding small
  or unassessable lessons.
- Generate deterministic, source-grounded teaching explanations that identify
  the tested entity and characteristic or rule instead of repeating the correct
  answer verbatim.

### Fixed

- Replace raw generation job stages and opaque IDs on the methodologist
  dashboard with localized stage text, a human-readable fallback title and a
  short secondary request reference.
- Clarify that the completed onboarding card describes workspace setup only,
  not the absence of current learning or generation problems.
- Give the demo-tenant banner explicit high-contrast light and dark colors.

### Security

## [0.11.5] - 2026-09-25

### Changed

- Treat a question axis rejected by the bounded semantic review as an explicit
  audited omission even when another axis in the same source block survives;
  weak questions are removed without quota padding while provider failures,
  unassessed lessons and incomplete audits still fail closed.

### Fixed

- Split an oversized source-only lesson fallback at fact boundaries instead of
  failing the entire course after a model response cannot satisfy the lesson
  contract.
- Bind local GitHub authentication to the canonical main-checkout `.env` from
  any managed worktree and remove higher-precedence ambient account tokens.
- Add bounded, sanitized production job error-type diagnostics without exposing
  raw logs or tenant payloads.

### Security

## [0.11.4] - 2026-09-25

### Changed

- Make Evidence V2 the only course-assessment implementation in the source
  tree, move the still-used Markdown-table parser behind a neutral shared
  module and replace the stale fixed-question documentation with the active
  adaptive evidence-axis policy.

### Fixed

- Prevent engineering snapshots and architecture checks from silently
  traversing retired assessment generators, and add offline replay diagnostics
  for coverage omissions, per-lesson cap saturation, order stability and the
  residual generic-token heuristic.
- Allow a platform superadmin to restore the `is_demo` marker on an existing
  synthetic tenant through the audited tenant-update API.
- Restore real asynchronous DEV acceptance with an isolated free Render Celery
  consumer, and preserve current machine-readable API error codes in the
  acceptance report instead of collapsing them to `unknown`.

### Security

## [0.11.3] - 2026-09-25

### Fixed

- Allow the production Celery control plane enough time to return the
  `registered` and `active_queues` inventories, so the superadmin operations
  dashboard no longer marks three healthy worker roles as unavailable.

### Security

## [0.11.2] - 2026-09-25

### Added

- Show host RAM pressure and independent `fast`, `documents` and `ai` Celery
  role health in the existing superadmin operational console without exposing
  worker identities, infrastructure details or tenant data.

### Changed

- Route routine CT137 native frontend releases through one digest-bound,
  fail-closed controller that verifies exact source, CI, artifact, host inventory,
  rollback and capacity before ordered deployment and technical readback.
- Keep the operations page usable during an API-first rollout or coordinated
  rollback by treating missing additive runtime fields as unavailable.

### Fixed

- Fail closed when Celery task registration is reachable but active queue
  topology cannot be inspected, instead of reporting a misleading available
  control plane.
- Isolate destructive cleanup integration tests from persistent shared DEV
  tenants with a unique per-test server-enforced prefix.
- Install SQLAlchemy's async runtime explicitly in Render and block releases
  when its independent requirements file drifts from declared API dependencies.

### Security

## [0.11.1] - 2026-09-24

### Added

### Changed

- Replace the methodologist's decorative dashboard with an operational learning
  overview built around current risks, training health, owned actions and
  unfinished course work.
- Use the action-center read model as the dashboard's single source of learning
  status, and keep onboarding below the operational overview.
- Turn supported dashboard health metrics and priority assignments into exact,
  keyboard-accessible training-log links with URL-restored filters and a safe
  return to the learning overview.

### Fixed

- Keep the impersonated tenant top bar inside tablet and narrow-desktop
  viewports by wrapping actions and deferring redundant wide controls.
- Make sidebar section headings visibly larger and blue while keeping ordinary
  navigation items at their established size and strengthening nested-item
  indentation.
- Make the Release Runner fail closed on checkout/executor drift and require a
  visible five-field handoff for every received packet, including early blocks.

### Security

## [0.11.0] - 2026-09-24

### Added

- Add a methodologist action center that turns current learner issues and
  privacy-safe weak-question signals into owned, dated actions with durable
  baseline and outcome snapshots.
- Add explicit observed, manual and cancelled closure paths with append-only
  event history and explanations for manual outcomes or cancellation.

### Changed

- Restrict course question analytics to the current enrollment occurrence so
  predecessor attempts remain historical evidence without changing the active
  cohort.
- Keep multiple action types available for one issue while preventing duplicate
  open actions of the same type.

### Fixed

- Distinguish an attempted quiz with no passing attempt from a quiz that has
  already been passed when classifying learner attention signals.
- Preserve an empty department scope as an empty analytics cohort and visibly
  warn when a bounded action-center result is partial.
- Keep the canonical API pytest wrapper from splitting a single selector into
  individual characters.

### Security

- Enforce tenant ownership for action targets, owners, creators and event actors
  with FORCE RLS, restricted runtime grants and cross-tenant negative checks.

## [0.10.2] - 2026-09-23

### Added

- Add a synthetic four-seam course-quality corpus and bounded local probe for checking document conversion, source mapping, lessons and questions without tenant data or database writes.

### Changed

- Bind lessons and questions more closely to the source's semantic blocks and labelled spreadsheet facts; keep assessment length proportional to independently testable material.
- Make Evidence V2 the only executable course-generation engine; retire queued
  jobs created for older engines instead of silently replaying them.
- Apply the requested lesson ceiling to Evidence V2 without padding small
  sources or dropping admitted source facts.
- Group repeated worksheet attributes under one learner-facing heading and
  prefer distinct tabular attributes when selecting bounded quiz questions.

### Fixed

- Keep a sole title-matching narrative section as teachable material, and classify a small named nomenclature sheet as supporting when a stronger learning sheet is present.
- Prevent unlabelled or mismatched workbook values in lessons, duplicate short rules, unsupported lesson metadata, off-topic answer choices and misleading question premises.
- Keep the DEV course-quality acceptance fixture pinned to the committed expanded workbook and derive collection focus terms from its current primary-sheet layout.
- Drop repeated worksheet questions with the same attribute and correct answer
  instead of regenerating or padding the quiz.
- Validate DEV course generation from the exact Evidence V2 state instead of
  obsolete architect/writer path counters, and avoid treating a one-question
  quiz as vulnerable to a fixed-position answering strategy.
- Add a fail-closed local API pytest runner that always uses the canonical
  project environment and API working directory, never ambient Poetry.

### Security

## [0.10.1] - 2026-09-22

### Added

- Show clearer learning-cycle statuses and contextual help so a methodologist
  can distinguish recurring rules, corrective assignments and current learner
  outcomes without knowing the internal data model.
- Show real employee and course limits in the superadmin tenant view instead of
  placeholder denominators.

### Changed

- Restore an interrupted AI-generation job only for the signed-in user who
  started it, and clear a stale completed result when a new generation starts.
- Display complete organization-unit breadcrumbs in staff selectors, including
  nested units with the same local name.

### Fixed

- Reject generated multiple-choice distractors that belong to a different
  scenario than the question and stop padding a quiz merely to reach a target
  question count.
- Restore the superadmin identity atomically when leaving tenant preview and
  prevent the tenant profile route from exposing a misleading impersonated
  profile during the transition.
- Deduplicate organization units by their full hierarchy path instead of their
  leaf name, so legitimate same-named units in different branches remain
  selectable.
- Keep AI-generation progress and retry state consistent after reload, account
  switching and a new run.

### Security

- Scope resumable AI jobs to the authenticated user as well as the tenant.
- Fail closed on the tenant profile endpoint while a superadmin preview token is
  active; no new database migration, secret, provider or billing change is
  required.

## [0.10.0] - 2026-09-22

### Added

- Let a methodologist explicitly assign the same course again with a required
  reason while preserving the learner's previous completion and quiz history.
- Add current/history switching to the training journal and expose failed,
  exhausted-attempt, repeated, cancelled-history and superseded-history counts
  on the main methodologist dashboard.

### Changed

- Treat every manual repeat as a new enrollment occurrence bound to the current
  published course release. Attempt limits start again only for that new
  occurrence.
- Keep operational assignment lists and statistics on the current occurrence;
  retained predecessors appear only in the explicit history view.
- Bind lesson progress, quiz availability, SCORM activity and certificates to
  the new occurrence while preserving legacy one-time progress in place.
- Reissue the predecessor's delivery mode for the new occurrence: durable email
  notification or a fresh protected-link secret, with equivalent relative
  access-window durations.

### Fixed

- Prevent cancelled, superseded or completed predecessor rows from inflating
  current training totals after a repeat assignment.
- Prevent a repeated course from inheriting or overwriting lesson progress from
  the previous occurrence.
- Scope SCORM activity to the exact enrollment occurrence in the training log.
- Keep learning-path progress scoped to its path enrollment after centralizing
  occurrence selection.

### Security

- Validate predecessor, learner, course and methodologist ownership in both the
  API transaction and a tenant-aware database trigger under FORCE RLS.
- Reject rule-owned and stale historical assignments from the manual repeat
  workflow.

## [0.9.2] - 2026-09-22

### Added

- Let methodologists and superadmins answer draft quiz questions in an explicit
  preview route without creating learner attempts, progress or completion data.
- Show selected and correct choices plus the authoring explanation after a
  non-persistent preview submission.

### Changed

- Load the complete generated lesson before editing instead of treating the
  shortened course-preview excerpt as editable source text.
- Keep a generated course proportional to meaningful source material and reject
  lessons whose only purpose is a quiz, test or learner acknowledgement.

### Fixed

- Reject quiz previews whose questions have no valid answer key instead of
  accepting an empty selection as a correct answer.
- Keep privileged quiz previews free of learner timers, access-window checks and
  course-completion actions.
- Keep answer keys and answer-review code out of the learner quiz route.

### Security

- Privileged quiz preview remains tenant-scoped and restricted to authoring roles. It uses
  the same scoring rules as learner submission but performs no evidence writes.
- No database migration, secret, billing, DNS, storage or provider-route changes.

## [0.9.1] - 2026-09-22

### Fixed

- Protect an unsaved lesson draft when a methodologist leaves the course editor
  through global tenant navigation, including the persistent sidebar.

### Security

- No database migration, secret, billing, DNS, storage or tenant-isolation
  boundary changes.

## [0.9.0] - 2026-09-22

### Added

- Add a full-page course authoring workspace with a persistent lesson outline,
  readable Markdown preview and a learner-view shortcut.
- Add a dedicated learning-cycle operations screen for recurring course and
  program rules, latest-period status, reminders and corrective assignments.
- Show the effective assignment deadline and certificate validity in the
  training journal and CSV export.

### Changed

- Load all available published courses and active learners in learning-cycle
  selectors instead of silently truncating them at the first API page.
- Keep immutable recurring-cycle deadline reporting separate from a one-time
  assignment deadline.

### Fixed

- Protect unsaved lesson edits when leaving through the course title,
  approvals, another lesson or learner preview.
- Select the latest issued certificate deterministically when a certificate
  was reissued for the same enrollment.

### Security

- All new reporting joins remain tenant-scoped and read-only. Database
  migrations, new secrets, billing changes and provider changes are not
  required.

## [0.8.2] - 2026-09-21

### Fixed

- Apply an explicit `lang` parameter when the public demo-role page is opened
  directly, not only after visiting another localized page first.
- Preserve the selected language on the demo-role page links back to sign-in
  and forward to tenant registration.

### Security

- No database migration, secret, billing, DNS, storage or tenant-isolation
  boundary changes.

## [0.8.1] - 2026-09-21

### Fixed

- Keep the selected language on every exit from the public learning example,
  including registration, demo workspace, sign-in and the Kamilya logo link.
- Synchronize the public example language with the global accessibility copy so
  the skip-to-content link is shown in English on the English route.

### Security

- No database migration, secret, billing, DNS, storage or tenant-isolation
  boundary changes.

## [0.8.0] - 2026-09-21

### Added

- Add English as a supported language across the public landing pages and the
  primary tenant, learner, authentication, demo and superadmin workflows.
- Preserve the selected language through login, registration, invitations,
  public access links and campaign-to-trial transitions.

### Changed

- Keep advertising attribution parameters when a visitor moves from the
  landing page to tenant registration or the demo cabinet.
- Present generated course content in a wide editor with a localized,
  learner-facing Markdown preview.
- Localize the current staff hierarchy, position qualification, course
  assignment, assessment and AI-generation workflows without removing their
  production behavior.

### Fixed

- Make the public learner demo resilient when no prepared learner account is
  available, while preserving tenant isolation and synthetic-only demo data.
- Keep direct-source course generation usable when an embedding provider is
  unavailable and report the selected compatibility mode to the methodologist.
- Preserve recurring-reminder controls and organization-hierarchy behavior
  during the localization merge.

### Security

- No new secret, billing, DNS, storage or tenant-isolation boundary is
  introduced. Database migrations are not required.

## [0.7.7] - 2026-09-19

### Fixed

- Describe the source-based lesson count as an approximate planning guideline,
  not as a hard maximum that the authoritative full-source analysis must obey.

## [0.7.6] - 2026-09-19

### Changed

- Limit generated assessment density to at most three retained questions per
  learner-visible lesson, selected fairly across its semantic source blocks.
- Treat questions that still fail the bounded quality-review cycle as explicit
  audited omissions instead of padding the test or blocking an otherwise safe
  course.

### Fixed

- Reject sentence-shaped distractors when the source-owned answer is a concise
  categorical value, and normalize bare numeric answer choices so formatting
  cannot reveal the correct option.
- Keep lightweight upload admission estimates advisory in the production-shaped
  acceptance runner; the worker-owned source passport remains authoritative.
- Report derived source axes separately from axes actually sent for assessment
  generation, so progress and usage evidence are not inflated.

### Security

## [0.7.5] - 2026-09-19

### Changed

- Bind every generated test item to one server-owned source axis and preserve an
  explicit retained, omitted, unassessable or uncovered outcome for every
  assessable source claim.
- Treat assessment volume as a consequence of useful source material: unsafe,
  redundant and low-value questions are omitted without filling a numeric quota.

### Fixed

- Reject answer options copied from a different source function, a different
  clause of the same compound fact or an unrelated attribute, even when each
  option is independently true in the source.
- Exclude OCR unreadability markers, unfinished answer keys and internal
  placeholder prompts from learner-visible courses and tests.
- Require an explicit methodologist-review result when the assessment audit is
  incomplete or a source topic remains uncovered.

## [0.7.4] - 2026-09-19

### Fixed

- Preserve executable Git modes for the production-equivalent Docling preflight
  and capture helpers so the repository shell-policy gate can execute them.

## [0.7.3] - 2026-09-19

### Added

- Add development-only semantic assessment and objective-alignment evaluators
  for replaying generated courses without sending tenant documents to TypeSafe.

### Changed

- Generate course tests from coherent source blocks, retaining conditions and
  exceptions instead of using unrelated source statements as answer options.
- Adapt lesson and test volume to available information without a minimum quota.
- Derive safe binary checks from explicit source rules and bind every generated
  question to one assessed source axis before accepting model-written options.

### Fixed

- Review every generated answer option for relevance and ambiguity, repair a
  rejected question once within its original topic, and omit invalid questions.
- Preserve a course as an accessible draft when no valid test questions remain;
  do not report successful completion or offer to resume that saved review outcome.
- Reject dependent sentence fragments, cross-topic distractors, unsupported
  exclusions and semantically duplicated questions without padding a quota.
- Keep valid categorical alternatives when a broad model review incorrectly
  collapses distinct styles, materials, colours or mechanisms into one error.
- Require the production-equivalent Docling route for live local PDF acceptance
  instead of silently substituting a different converter.

### Security

## [0.7.2] - 2026-09-18

### Changed

- Build narrative courses in source order with section-preserving lesson groups
  bounded by both evidence count and source-word volume, so large regulations
  remain editable without padding small sources to a fixed lesson quota.
- Use supporting catalogue worksheets to enrich the primary curriculum without
  letting their row count inflate the number of lessons.

### Fixed

- Reject implausible or invalid deterministic course plans before embedding or
  content-provider calls instead of spending provider capacity on a draft that
  cannot pass final validation.
- Preserve authoritative numbered headings while keeping sentence-like numbered
  list items inside their real source section.
- Remove low-value identifier and dimension recall questions, answer-revealing
  subjects, repeated attribute-answer pairs, and overlapping answer options
  without generating artificial replacements.
- Keep the input reservation for Evidence V2 large enough for the accepted
  content-derived course plan while retaining bounded provider requests.

## [0.7.1] - 2026-09-17

### Fixed

- Build the organization-unit response before committing create and update
  requests, preserving the transaction-local tenant RLS context and preventing
  a false HTTP 500 after the database write has already succeeded.
- Add route-level regression coverage for create and update readback ordering,
  closing the gap between migration/service tests and the production HTTP path.

## [0.7.0] - 2026-09-17

### Added

- Add organization structures of arbitrary practical depth with explicit unit
  types for organizations, branches, management units, divisions, departments,
  sectors, teams and other tenant-defined levels.
- Add an explicit central-office marker, recursive structure search and
  breadcrumbs, and a server-validated move preview that reports affected units,
  positions and employees before a subtree is moved.
- Add a generic hierarchy import contract while preserving the existing
  branch/department spreadsheet adapter.

### Changed

- Keep an employee's required position independent from their optional
  organization-unit placement, so one position profile can be used in several
  branches or by an employee without a department.
- Resolve training rules, learning-program audiences, qualification inheritance,
  AI audience suggestions, training-log filters and evidence paths through the
  complete active organization subtree.
- Replace branch/department-specific structure rendering with one recursive tree
  that supports creation, editing, movement and archival at every level.

### Fixed

- Reject direct database moves that would keep the moved root within the depth
  limit while pushing one of its existing descendants below the limit.
- Keep explicit empty employee placement from being silently restored through a
  legacy position-to-department hint.

### Security

- Enforce tenant ownership, cycle prevention, maximum depth, one active root
  central office, restricted runtime grants, RLS and FORCE RLS for the expanded
  organization hierarchy and employee placement.

## [0.6.3] - 2026-09-17

### Fixed

- Show all existing positions immediately in the manual employee modal instead
  of hiding them until a department is selected. Selecting a department-linked
  position fills its department automatically, while positions and newly
  created employees may remain without a department.
- Stop creating an empty department record when a manual employee is assigned
  to an existing or new department-free position.

## [0.6.2] - 2026-09-17

### Fixed

- Allow a tenant administrator to create a new department and its required new
  position directly while adding an employee. The position field remains
  available for the new-department path, and the employee, department and
  position are submitted together through the existing atomic staff endpoint.

## [0.6.1] - 2026-09-16

### Fixed

- Ensure employees can download a complete printable course-confirmation form
  for training completions recorded before printable form snapshots were
  introduced. The learner PDF uses the tenant's current template only when the
  immutable historical event has no saved template; newer completions remain
  pinned to their completion-time template.

## [0.6.0] - 2026-09-16

### Added

- Allow a learner to download a course-level confirmation form, return a signed
  PDF/JPEG/PNG copy, and see its review state without sending the document
  outside Kamilya LMS.
- Allow a methodologist to attach a copy received through another channel,
  inspect it, accept it or request a replacement with a reason.
- Add tenant-level settings and a real PDF preview for the printable course
  completion form, with the effective form settings snapshotted at completion.
- Include accepted signed copies and their hashes in the private evidence ZIP.

### Changed

- Record lesson progress automatically when the learner moves forward, after a
  required quiz is passed, and when the final course action is completed.
- Use one assignment deadline across course lessons and required tests instead
  of asking the learner to confirm each lesson manually.
- Keep the server-side all-lessons gate while presenting one final **Complete
  course** action to the learner.

### Fixed

- Keep migration 0160 compatible with both the previous application's
  `received` scan status and the new `uploaded_pending_review` status so an
  application rollback remains operational.

### Security

- Make returned-copy reviews append-only and tenant-scoped with forced RLS,
  ownership validation, bounded file types and size, magic-byte validation,
  content hashes and impersonation denial.
- Exclude signed copies from public evidence shares; only private authorized
  evidence packages can contain an accepted returned copy.

## [0.5.56] - 2026-09-16

### Fixed

- Preserve ordinary numbered sections from plain-text documents when the source
  has no Markdown heading metadata, instead of collapsing the whole document
  into one lesson.
- Build an adaptive number of lessons from the actual volume and section
  structure without padding small sources to a fixed quota.
- Split prose into independently traceable facts so response times and similar
  values can produce source-grounded questions with unambiguous alternatives.
- Remove repeated questions that assess the same normalized value elsewhere in
  the course, and add a section question only when two safe source distractors
  exist.
- Exercise the active Evidence V2 production seam with the exact plain-text
  regression fixture, production chunking and empty methodologist guidance.

## [0.5.55] - 2026-09-16

### Fixed

- Apply the anti-collapse lesson floor in automatic sizing when a prose source
  has enough distinct, non-repetitive teachable material; genuinely small or
  highly repetitive sources remain eligible for a single lesson.
- Validate course-structure actions against ordinary prose source chunks when
  no worksheet headings exist, preventing grounded plans from being rejected
  because the permitted-text set was accidentally empty.
- Run bounded focused question recovery when a failed batch used any valid
  evidence ID and at least three evidence fragments are available, instead of
  requiring the malformed batch itself to cover three different fragments.

## [0.5.54] - 2026-09-16

### Fixed

- Keep a confidently classified source with several independent topics from
  collapsing into one catch-all lesson, while preserving source-derived upper
  limits and avoiding artificial lesson padding.
- Recover a minimum useful set of three distinct, evidence-bound questions
  when a model's first broad assessment is rejected, using bounded one-fact
  retries; retain an empty assessment when safe recovery is not possible.

## [0.5.53] - 2026-09-16

### Fixed

- Reject source-meta questions such as “what does the lesson material state”
  before a generated test can be saved; invalid questions are removed without
  padding the test to a quota.
- Retry lesson realization when provider output leaks internal question-writing
  instructions that are absent from the cited source facts.
- Keep the learner in the assignment session after the final quiz by returning
  to the course through client-side navigation instead of a full page reload.
- Require an explicit approved database URL for database-backed local tests;
  unit-only runs no longer attempt to connect to an invented localhost database.

## [0.5.52] - 2026-09-15

### Fixed

- Reject and neutralize marketplace comparisons that insert a short noun phrase
  between `compact` and `from a marketplace`, including the exact wording found
  during the production lesson-content acceptance of 0.5.51.
- Keep ordinary factual statements about marketplace publication unchanged.

## [0.5.51] - 2026-09-15

### Fixed

- Apply ambiguous-answer and learner-language checks to the active evidence-first
  V2 generation path before its single persistence boundary.
- Drop ambiguous source-owned questions without quota padding and retain an empty
  lesson assessment when no safe question remains.
- Reject model-authored sales-style phrases, neutralize the same known phrases
  when a provider outage requires a source-only fallback, and run a final
  publishability check over every learner-visible field.
- Version persisted V2 lesson and assessment quality metadata independently from
  the generation-engine identifier.

## [0.5.50] - 2026-09-15

### Fixed

- Drop a generated question when an incorrect option repeats the same attribute
  answer as the keyed option with different descriptive qualifiers.
- Keep unprofessional sales phrasing such as mixed-language `look`,
  “not toy-sized”, and “not from a marketplace” out of learner-visible lessons
  and answer options.
- Revalidate restored lesson and assessment checkpoints against the updated
  quality policies before they can be reused.

## [0.5.49] - 2026-09-15

### Added

- Generate a complete editable draft course and grounded tests from large or
  structurally complex source documents through the evidence-first V2 engine.
- Record exact lesson-stage progress while the course is being generated.
- Show the active embedding provider and explicit failover attempt beside exact
  indexing/generation progress.

### Changed

- Use the evidence available in the source to determine course scope instead of
  padding the draft to a fixed lesson or question count.
- Use the managed multilingual Voyage V4 embedding family first, with compatible
  model and private Qwen fallbacks; course generation remains available when
  semantic measurement is temporarily degraded.

### Fixed

- Batch lesson-search embeddings and keep document/query vectors in the same
  verified semantic space, preventing provider rate-limit storms and invalid
  cross-model similarity comparisons.
- Reject incomplete, generic, duplicate or unsupported course results before the
  existing transactional save instead of reporting a partially generated draft.
- Retry idempotent quota and AI-budget cleanup for already-cancelled generation
  jobs after transient failures.
- Mark deterministic source-only fallback lessons as `needs_review` and render
  source-controlled Markdown markers as inert text.

## [0.5.48] - 2026-09-14

### Fixed

- Remove Markdown table delimiters from lesson previews even when the API
  truncates a table row before its closing delimiter.

## [0.5.47] - 2026-09-14

### Fixed

- Render lesson summaries as readable preview text: remove Markdown editing
  markers, avoid repeating the lesson title, and flatten table rows without
  changing the editable lesson source.

## [0.5.46] - 2026-09-14

### Fixed

- Allow the normal source-reuse confirmation request immediately after the
  preliminary `409` response without returning `429` from the same user action.
- Keep direct-source quiz questions within the current authored lesson topic;
  grounded facts from neighboring source sections are deleted without quota
  replacement.

## [0.5.45] - 2026-09-14

### Changed

- Build one lesson per named collection when the primary worksheet is a
  characteristic-by-collection comparison matrix, without forcing a larger
  lesson count from a supporting catalogue.
- Show exact completed and total lesson counts during generation and preserve
  the final saved count after completion.

### Fixed

- Keep similarly named collection columns such as `Чикаго Нео` and
  `Чикаго Стрит` separate throughout lesson generation and assessment.
- Prevent a supporting worksheet title from invalidating a legitimate course
  title assembled from primary collection names.
- Reject questions that assess another collection's attribute or turn a
  compatibility relation into an inclusion claim; invalid questions are
  deleted without quota replacement.
- Preserve enough complete peer-row evidence for useful distractors while
  binding each question and correct answer to the lesson's named collection.
- Make a failed final assessment audit a typed resumable interruption with
  completed lesson checkpoints and a bounded diagnostic reason.
- Clear an expired in-memory tenant context after a forced refresh fails, so the
  interface returns to normal authentication instead of retaining stale access.

## [0.5.44] - 2026-09-14

### Fixed

- Keep article, collection and numerical properties bound to the same source row
  when generating lessons from structured catalogues.
- Surface conflicting source values for the same identified item instead of
  silently selecting one; the draft asks the methodologist to verify the original.
- Independently compare numerical question options by period, unit, calculation
  base and conditions, and remove ambiguous questions without generating quota
  replacements.
- Treat question counts as evidence-sized ceilings for every document size. A
  lesson may retain fewer or no questions when the source cannot support distinct
  useful checks.
- Evaluate test coverage across the entire course and report exact missing learning
  objectives separately for lesson content and assessments.

## [0.5.43] - 2026-09-14

### Fixed

- Independently solve generated questions against their original sources without
  exposing the answer key; remove ambiguous answers and course-wide repeated facts.
- Attempt uncovered learning objectives once without rebuilding lessons or padding
  counts. Retain named coverage-review advisories and pause recoverably if final
  assessment review cannot return a valid result.
- Keep independently valid questions from prose sources without retrying solely
  to fill a requested count. Preserve lessons with no surviving questions and
  explicitly list them as requiring a test before publication.
- Recognize equivalent Russian selection wording in the requested course goal
  without weakening source, worksheet or factual-grounding checks.
- Use the grounded lesson writer for an audience- or goal-specific course instead
  of replacing composite lessons with incomplete reference cards from a table.
- Include scanned-percentage handling instructions only when the selected source
  actually contains the corresponding uncertainty marker.

## [0.5.42] - 2026-09-14

### Fixed

- Recalculate course size from the primary learning material after reading the
  source, so a large supporting catalogue does not dictate extra lessons.
- Repair unambiguous worksheet references without making unrelated catalogue
  lessons appear grounded in a primary worksheet.
- Remove repeated or explicitly contradictory assessment questions without
  generating replacements solely to meet a question count.
- Preserve complete evidence sentences and reject unsupported numerical claims
  and visibly incomplete formula explanations in generated lessons.
- Show omitted topics and source-reading warnings on the saved draft. Label exact
  progress counts with their current stage rather than implying overall progress.
- Cross-check percentages in scanned PDFs locally. Values not confirmed by the
  page check remain explicitly uncertain and require review against the original;
  digital documents and office-format text retain their normal conversion route.

## [0.5.41] - 2026-09-14

### Fixed

- Pause a course-generation job when every configured generation provider is
  temporarily unavailable instead of terminally discarding its recovery path.
- Preserve completed lesson checkpoints and let the methodologist continue the
  same logical job from the first missing lesson without another quota charge.
- Keep the existing finite provider retry/failover budget; continuation remains
  an explicit user action and never loops indefinitely.

## [0.5.40] - 2026-09-14

### Fixed

- Remove only a source-unsupported recommendation or relationship fragment
  from an otherwise grounded lesson, then rerun the complete deterministic
  lesson-quality gate before accepting the remainder.
- Keep weak or empty remainders fail-closed and preserve existing bounded model
  repair attempts, course usefulness threshold, source grounding and checkpoint
  semantics.

## [0.5.39] - 2026-09-14

### Fixed

- Deterministically compact an overlong model-written source-map summary within
  its existing character/content budget instead of failing the whole course.
- Preserve every parsed topic anchor while keeping oversized JSON responses and
  topic arrays fail-closed under the existing hard size budgets.

## [0.5.38] - 2026-09-14

### Fixed

- Remove the arbitrary per-batch topic-count ceiling from source mapping;
  detailed regulatory and catalog sources are now bounded by the existing
  response, content, serialized-JSON, token and final-overview budgets.
- Invalidate prior source-map checkpoints after the protocol change so resumed
  jobs cannot mix responses produced under different validation contracts.

## [0.5.37] - 2026-09-14

### Fixed

- Retry a transient DeepSeek connection failure on the same provider before
  failing over, so one interrupted concurrent source-map batch no longer
  aborts an otherwise healthy course-generation job.
- Keep the existing finite provider retry budget and fallback order; permanent
  failures still terminate without an unbounded retry loop.

## [0.5.36] - 2026-09-14

### Fixed

- Compact the final course structure to the lessons actually accepted from a
  source before matching generated assessments and saving the draft.
- Preserve original plan coordinates only for durable checkpoint recovery;
  omitted lessons no longer remain in the separate structure used by the
  persistence layer.

## [0.5.35] - 2026-09-14

### Fixed

- Preserve each accepted lesson's original plan identity after weaker planned
  lessons are omitted, so review and question generation checkpoint the lesson
  that is actually being processed instead of a compacted neighbour.
- Persist quality-rejected lessons as terminal omissions with sanitized reason
  codes; resumed jobs skip them without inventing filler or requiring review and
  assessment checkpoints for content that will not be saved.
- Keep completed assessments mapped through the same original-to-compacted
  identity when a generation resumes after interruption.

### Security

- Retain tenant-scoped RLS/FORCE RLS and owner-guarded leases for terminal
  omissions; the new database state does not relax runtime table privileges.

## [0.5.34] - 2026-09-14

### Fixed

- Recalculate the source-excerpt allowance when a deterministic lesson-quality
  check asks the model for a corrected version, so the correction instructions
  and grounded source remain inside the same strict provider prompt limit.
- Preserve document identity, headings and source references on every retry;
  oversized or otherwise unrepresentable metadata still fails before a
  provider call.

## [0.5.33] - 2026-09-14

### Fixed

- Accept up to 24 distinct navigation topics from one large source-map batch,
  instead of failing a grounded course when the model returns 17 to 24 concise
  topics within every response and architect-overview budget.
- Keep source coverage server-owned and continue to reject empty topic lists,
  more than 24 topics, overlong topics and over-budget serialized output.

## [0.5.32] - 2026-09-14

### Fixed

- Keep a single large scanned-document excerpt within the lesson-writer prompt
  budget by using an exact, source-grounded prefix instead of rejecting the
  whole course before the first lesson.
- Preserve document identity, headings and source references for the bounded
  excerpt while continuing to reject unrepresentable course metadata and
  multi-document requests that cannot include every source without truncation.
- Validate production release correlation IDs and rollback identity formats
  before starting the immutable API image build.

## [0.5.31] - 2026-09-14

### Changed

- Treat an architect's requested lesson count as a quality ceiling: after three
  failed grounded rewrites, omit that lesson and continue the remaining course
  instead of padding the count or failing all useful work.
- Require an adaptive useful core before saving: at least half of the planned
  lessons, capped at five and never below one, must still pass every grounding
  and quality rule.

### Fixed

- Report the number of accepted lessons to the review and assessment stages so
  progress and question generation follow the course that is actually saved.

## [0.5.30] - 2026-09-14

### Fixed

- Do not treat the Markdown heading that exactly repeats an already validated
  lesson title as a new unsupported factual relationship.
- Keep lesson grounding strict by excluding that heading from source-anchor,
  minimum-content and repetition measurements; the lesson body must still pass
  every quality rule.
- Continue to reject any other invented causal, prescriptive or sales-oriented
  heading before a course or its questions can be saved.

## [0.5.29] - 2026-09-13

### Fixed

- Keep the document-compatibility and course-submission requests bounded by
  using persisted source metadata instead of converting a large original a
  second time before its background generation job can be queued.
- Continue to verify, convert and inspect the immutable original inside the
  generation worker, preserving source-grounding and fail-closed behavior.

## [0.5.28] - 2026-09-13

### Fixed

- Convert legacy binary Word `.doc` sources with a request-isolated LibreOffice
  user profile, instead of failing before conversion under the non-root service
  account.
- Ensure the lesson editor's 1400-pixel desktop width overrides the shared
  dialog's narrow default, while retaining the responsive mobile layout.

## [0.5.27] - 2026-09-13

### Added

- Show a live, safely rendered lesson preview beside the source editor, including
  headings, lists and tables without visible Markdown control characters.

### Changed

- Expand the lesson editor to use the available desktop workspace while keeping
  a responsive single-column layout on smaller screens.

### Fixed

- Restore OCR for scanned PDF sources by supplying Docling's headless OpenCV
  runtime and a writable persistent model cache.
- Keep the Docling service and the document worker on the same protected API key
  so conversion requests fail closed without breaking authorized indexing.

## [0.5.26] - 2026-09-13

### Fixed

- Apply the structured-source drop-without-padding policy to flattened Excel
  evidence written as `field — value`, not only to Markdown table rows.
- Prevent the assessment stage from making five provider retries and failing a
  whole course when the remaining invalid questions came from flattened rows.

### Changed

- Treat requested lesson and question counts as ceilings for structured source
  material. Invalid or duplicate questions are removed without regeneration;
  useful surviving questions and lessons remain intact.

## [0.5.25] - 2026-09-13

### Changed

- Treat every deterministically invalid question from a structured source as
  removable after the first parseable provider response. Keep only independently
  valid questions and never regenerate replacements to satisfy a target count.

### Fixed

- Prevent a structured-source course from failing after repeated assessment
  quality retries when the model cannot produce enough valid questions. A lesson
  may contain fewer questions or no quiz when its useful source facts are exhausted.

## [0.5.24] - 2026-09-13

### Fixed

- Drop structured-source questions that ask how the source is worded, omit the
  concrete subject of an attribute, or use a deictic collection reference.
- Drop interrogative answer fragments and multi-item answer lists instead of
  presenting them as single-choice answers.
- Recognize inflected Russian collection names as the same source-backed subject
  while excluding sentence-initial question words from named-entity evidence.

## [0.5.23] - 2026-09-13

### Fixed

- Keep a structured-source lesson without a quiz when every generated question
  fails the quality gate, instead of retrying weak questions and failing the
  entire course.
- Restore an intentionally empty assessment checkpoint without calling the model
  again after a worker restart.

## [0.5.22] - 2026-09-13

### Changed

- Treat requested lesson and assessment counts as upper bounds: weak structured-source
  questions are removed without regeneration or quota padding.

### Fixed

- Reject spreadsheet questions that refer only to "the description" or another
  source location without naming the collection or subject being tested.
- Reject questions that reveal the correct answer in their own wording, including
  partial answer leakage in longer Russian phrases.

## [0.5.21] - 2026-09-13

### Fixed

- Drop a repeated structured-source claim even when one correct answer adds a
  useful qualification around the same distinctive phrase. The later question
  is removed without a quota-filling model call.

## [0.5.20] - 2026-09-13

### Changed

- Structured-course assessment counts remain ceilings when two answers express
  the same useful claim across different spreadsheet rows. The first grounded
  question is kept and the paraphrased repeat is dropped without padding.

### Fixed

- Detect conservative cross-row answer overlap such as "one platform for the
  whole apartment" versus "a constructor for the whole apartment" while
  preserving equal wording that belongs to different source subjects.

## [0.5.19] - 2026-09-13

### Changed

- The requested number of assessment questions remains a ceiling across the
  whole generated course. A rejected duplicate or weak question is removed
  without a replacement request made only to restore the nominal count.

### Fixed

- Detect repeated facts across different lessons when one correct answer is a
  concise form of the other with only a short descriptive prefix.
- Reject structured-source questions that refer only to a generic collection,
  item or element without naming the subject being tested.
- Reject low-information answer sets whose options differ at only one position,
  including short three-word spreadsheet-derived variants.
- Preserve structured cell identity when a Markdown table row is split from its
  trailing delimiter during sentence extraction.

## [0.5.18] - 2026-09-13

### Changed

- The requested question count is now a ceiling for structured lessons. Invalid
  duplicates and ambiguous questions are removed without asking the model to pad
  the test back to a nominal size.
- A short source-backed test is accepted when the lesson contains only a small
  number of independent assessable facts.

### Fixed

- Detect two differently worded questions that target the same spreadsheet cell,
  including answers that differ only by a short introductory preposition.
- Reject an incorrect option when it is also supported by the same source cell as
  the marked correct answer.
- Keep opaque compact spreadsheet shorthand out of learner-visible options unless
  the question explicitly asks for a code, model or article.
- Native frontend release preflight now reports invalid or missing CLI parameters
  as bounded usage errors instead of exposing a raw assertion traceback.

## [0.5.17] - 2026-09-13

### Changed

- Production embedding routing now uses three independent private Qwen3 replicas
  before Voyage and Cohere. All replicas share one canonical semantic-space
  identity while retaining route-specific names and API model IDs for failover
  diagnostics.
- A readable uploaded source remains available for direct-source course generation
  when every semantic embedding provider is temporarily unavailable. The document
  is shown as partially ready without claiming that its search index exists.

### Fixed

- Restore the inactive private embedding relay and add independently verified
  gx10-12 and gx10-4 relay paths. The gx10-4 adapter uses its actual unnamespaced
  `Qwen3-Embedding-8B` API model ID instead of the rejected namespaced identifier.
- Document upload and reindex jobs no longer fail the whole source after the Qwen,
  Voyage and Cohere embedding chain is exhausted. They complete with a stable
  `embedding_providers_unavailable` degraded status, zero indexed chunks and an
  explicit source-ready result.
- Unexpected converter, storage and malformed-vector failures remain terminal and
  are not hidden by the provider-outage recovery path.

## [0.5.16] - 2026-09-13

### Added

- The course-generation page shows numeric document-indexing progress, percentage,
  processed and total fragments, and an estimated remaining time while the job is
  active.

### Changed

- Lesson duration now includes both reading time and the expected time for answering
  its generated questions, so the saved course duration reflects the actual learning
  workload instead of a fixed two-minute placeholder.
- Structured primary tables with three real comparison subjects produce three
  source-grounded answer options. The system no longer invents a fourth option just
  to satisfy the generic model prompt.
- Deterministic table assessments no longer wait for the external-model rate-limit
  delay when no provider request was made.

### Fixed

- Preserve the orientation of primary worksheet matrices when the course writer
  renders them as lesson cards. Questions now ask about the collection and its
  attribute, rather than reversing the collection and attribute labels.
- Keep auxiliary catalog worksheets out of the lesson plan when the primary
  collection worksheet contains the authoritative training structure.
- Reject questions that contain their own correct answer, reuse the same atomic
  source fact, or refer to how information appears in a source, table, lesson, or
  section.
- Avoid over-broad duplicate suppression: the same words may remain valid answers
  for genuinely different source facts, while an already-assessed source fact cannot
  be repeated in another lesson.
- Stop terminal document-indexing jobs from being polled indefinitely and refresh the
  document catalog once when indexing completes.

## [0.5.15] - 2026-09-13

### Fixed

- After reviewing a completed AI-generated course, methodologists can start a
  new course from the same page. The action clears only the finished workflow
  and its persisted browser context, then returns to a clean document-selection
  step without signing the user out.
- Generated tests reject questions that describe facts through the source
  container (for example, “how the source material describes ...”) instead of
  asking the learner about the fact itself.
- Restored assessment checkpoints are revalidated against the current lesson
  source and quality contract; invalid saved questions are regenerated.

## [0.5.14] - 2026-09-13

### Changed

- Generated multiple-choice tests distribute correct answers across saved
  positions instead of using one predictable position throughout a quiz.
- On a repeat attempt, learners see multiple-choice options in a different
  order while the stable choice identifiers and grading contract stay intact.
- Multi-module courses generated directly from structured tables use
  source-grounded topic ranges in module titles instead of numbered placeholders.
- Structured-table lessons use peer values from the same primary worksheet to
  build deterministic distractors without promoting auxiliary catalog rows.

### Fixed

- Reject contextless comparison questions, invented named entities in
  distractors, and mechanically repeated answer variants before a generated
  assessment can be saved.
- Keep duplicate-fact detection active even when another distractor-quality
  issue is present, so retries receive the complete corrective feedback.
- Extend the course-quality acceptance gate with blind fixed-position and
  longest-answer baselines plus generic-module-title detection.
- Resolve the canonical workspace credential file from the primary repository
  when protected operations run from a linked release worktree; reject malformed
  or noncanonical Git metadata instead of consulting a neighbouring directory.

## [0.5.13] - 2026-09-12

### Changed

- Large-document indexing sends Qwen embedding requests in conservative
  16-fragment batches and allows up to 30 seconds per request.

### Fixed

- A transient slow Qwen batch is retried in the same embedding space instead
  of discarding an almost completed large-document indexing attempt.
- Full-workbook indexing remains provider-atomic: fallback providers start a
  separate complete attempt and their vectors are never mixed with Qwen.

## [0.5.12] - 2026-09-12

### Changed

- Generated lesson tests now reject mechanically repeated answer frames that
  change only the final word; shared wording must be moved into the question.
- Assessment prompts explicitly require a positive category answer for
  category, collection, line, and type questions.

### Fixed

- Reject duplicate facts that reuse one source excerpt and a lexically
  equivalent correct answer with only introductory wording changed.
- Reject negative non-answers such as "not the Chicago line" when the question
  asks which line or category an item belongs to.

## [0.5.11] - 2026-09-12

### Changed

- Production web and API security policies no longer trust the retired legacy
  LMS/CDN hostnames.
- Deployment documentation now describes the native CT137 frontend and the KZ
  VM126/CT125 backend path instead of the superseded Render/Vercel topology.

### Fixed

- The production frontend release now includes the exact generation progress
  from `63ed5fd8` and long-running document polling from the accepted 0.5.x
  release history, which were not present in the previous CT137 frontend
  deployment (`a507e17b`).

### Security

- Removed the obsolete `lms.kml.kz` and `cdn.lms.kml.kz` origins from active
  Content Security Policy and image-host configuration.
- Production browser connections are restricted to `api.kml.kz`; the isolated
  DEV build derives its own API origin instead of broadening production CSP.

## [0.5.10] - 2026-09-12

### Changed

- The Qwen 3.8 generation fallback now uses the private KZ WireGuard route
  instead of an ASUS LAN address that VM126 could not reach directly.
- Removed the obsolete public legacy-Qwen defaults from application settings.

### Fixed

- The configured second generation provider is now a verified operational
  fallback: model discovery and a real chat completion pass from VM126.

### Security

- Qwen generation and document embeddings no longer require public model
  hostnames.

## [0.5.9] - 2026-09-12

### Changed

- Production document indexing now reaches the dedicated Qwen embedding model
  through the private KZ WireGuard hub instead of a public embedding hostname.
- The provider uses the exact model identifier published by the private vLLM
  endpoint.

### Fixed

- Future exact-image deployments retain the verified private embedding route
  as their default instead of silently reverting to the former public gateway.

## [0.5.8] - 2026-09-12

### Changed

- Reserved source tag; superseded by 0.5.9 before production deployment.

### Fixed

- Release metadata was corrected in 0.5.9 before production deployment.

## [0.5.7] - 2026-09-12

### Fixed

- Restored the production-reachable Qwen embedding gateway as the first
  document-indexing provider. The unverified direct ASUS route is no longer
  selected by default from the production worker.

## [0.5.6] - 2026-09-12

### Added

- Document indexing and course generation now report completed units, total
  units and a measured remaining-time estimate in the tenant interface.

### Changed

- Managed embedding fallbacks use provider-safe larger batches and bounded
  retries, reducing the number and worst-case duration of requests for large
  spreadsheet sources.
- Document status polling respects server backoff and remains available for
  long-running indexing instead of silently stopping after two minutes.

### Fixed

- Provider failover restarts exact progress for the new attempt without
  exposing provider names to tenant users.
- Local quality checks consistently use their active Python environment, and
  migration source tests no longer depend on the shell working directory.

## [0.5.5] - 2026-09-12

### Changed

- Structured lessons now receive a question count proportional to their actual
  source facts, avoiding padded or repetitive tests for compact material.
- Large comparison worksheets can be split across bounded chunks and assembled
  back into one coherent, source-grounded course structure.

### Fixed

- Very wide Excel rows, including unusually long cells or labels, no longer
  exceed the indexing chunk limit or silently lose their table meaning.
- Source-note rows are no longer rendered as lesson topics or learner content.
- Local critical-journey checks no longer attempt to use workstation PostgreSQL;
  database verification is explicitly separated into CI and Supabase DEV paths.

## [0.5.4] - 2026-09-12

### Fixed

- Complex spreadsheet planning now allows supporting catalog facts to enrich a
  lesson grounded in the main learning material, without allowing the catalog to
  become a standalone lesson subject.
- Mixed and large learning worksheets are no longer classified as supporting
  solely because they contain price, identifier or other reference columns.

## [0.5.3] - 2026-09-12

### Added

- Multi-sheet spreadsheet sources now receive a bounded document passport that
  distinguishes the main learning material from supporting reference sheets.
- The course-generation screen explains that an optional course description can
  steer the result, while generation remains available without one.

### Changed

- Automatic course scope now follows the amount and structure of teachable
  source content instead of turning large supporting lists into the curriculum.
- Structured spreadsheet lessons preserve source entities, attributes, and
  relationships while grouping them into a concise, reviewable course.

### Fixed

- Generated tests reject generic, presentation-driven, repeated, or
  unsupported questions and keep answer options grounded in the lesson source.
- Course generation keeps worksheet provenance and lesson-quality policy
  identity across resumable checkpoints.

## [0.5.2] - 2026-09-11

### Fixed

- An already-open browser tab now closes the signed-in session at the absolute
  eight-hour deadline without waiting for the user to make another request.
- Browser sessions issued before this release are revalidated after their
  short-lived access token expires and receive the same proactive deadline.

### Security

- Access-token refresh and role switching preserve the original login time;
  selecting another role cannot extend the browser-session lifetime.
- Role switching now accepts only an active, allowlisted refresh session owned
  by the same user and organization.

## [0.5.1] - 2026-09-11

### Fixed

- A course-generation worker time limit now preserves the job as resumable
  instead of reporting a terminal failure after completed lessons, reviews, or
  tests have already been checkpointed.
- Jobs affected by the previous timeout classification can be continued only
  when their exact timeout marker and valid saved generation checkpoints are
  both present; ordinary failed jobs remain terminal.

## [0.5.0] - 2026-09-11

### Added

- Interrupted course generation can continue from the last saved lesson without
  charging the tenant for a second course-generation attempt.

### Changed

- Course scope and estimated learning duration now adapt to the usable amount of
  source material instead of padding small sources or deriving study time from
  technical document fragments.
- Password-based browser sessions now require a new sign-in after at most eight
  hours, even when a page remains open and background requests continue.

### Fixed

- A structurally invalid first course plan receives one bounded correction
  attempt while module limits, lesson limits, and source-document coverage remain
  strictly enforced.
- Completed lessons, reviews, and tests are checkpointed so a worker interruption
  no longer discards all successful generation work.

### Security

- Refresh-token rotation preserves the original login time and cannot extend a
  browser session beyond the configured absolute lifetime.

## [0.4.4] - 2026-09-10

### Fixed

- Large Excel catalogs now reserve the final course-planning map capacity before
  accepting generated topic labels, preventing valid per-part responses from
  overflowing the complete map and stopping course creation.
- An oversized topic batch receives one bounded shortening attempt while all
  source references and distinct subject areas remain preserved.

## [0.4.3] - 2026-09-10

### Fixed

- Generated quiz answers must use a short exact excerpt from their lesson evidence;
  topic-word overlap no longer admits invented properties or changed numeric values.
- Quiz explanations quote the selected lesson evidence without adding a second
  model-authored factual claim. Existing review and question-quality checks remain.

## [0.4.2] - 2026-09-10

### Fixed

- Course generation from large Excel catalogs processes source topics throughout
  the document and handles long spreadsheet headings when writing lessons.
- Invalid navigation-map formatting receives one bounded retry; already validated
  batches can be reused within that same generation job.
- Generated lesson headings, lists and simple tables are displayed as readable
  content, with source HTML remaining inert text.

## [0.4.1] - 2026-09-10

### Fixed

- Large spreadsheet course sources no longer exhaust the topic-map batch budget because identical source metadata is repeated per fragment. Exact source content, provenance, coverage validation, and existing request limits are preserved.
- An overlong but otherwise valid navigation-map response gets one bounded shortening attempt before failing; source-ID groups, deadlines and output validation remain enforced.

## [0.4.0] - 2026-09-10

### Added

- Organization administrators can configure their own course/test generation and document-indexing providers separately, with encrypted write-only keys and tenant-scoped settings.

### Changed

- Course generation can use verified original source material when a compatible semantic index is unavailable; available semantic excerpts remain bound to the selected source documents.

### Fixed

- Assessment repair includes actionable answer-length feedback, caps recovered questions to the requested count, and rejects repeated questions with the same evidence and normalized correct answer.
- Large-source fallback selects whole excerpts within the request budget while retaining every document requested for the lesson.
- Semantic document search keeps query instructions separate from source material, validates vector-to-fragment ordering, and prevents mixing incompatible embedding spaces during provider fallback.

### Security

## [0.3.1] - 2026-09-09

### Fixed

- Course approval settings now load their saved server state when opening or switching courses, instead of displaying an unchecked default. Failed reads show a retry action rather than an incorrect disabled policy.
- Publication conflicts explain the required approval action in Russian, Kazakh, and English in the course list, editor, and AI-generation result screen. Separate approval remains off by default and is enforced when explicitly enabled.

## [0.3.0] - 2026-09-08

### Added

- Tenant-scoped course approval and review: methodologists can send a course to
  internal or guest reviewers, collect decisions and comments, and retain the
  review context before publication.
- Learning Insights for methodologists: inspect incorrect learner answers from
  immutable attempt evidence, compare first and latest answers, view aggregate
  question statistics, and record a follow-up status without automated actions
  or LLM calls.
- Recurring learning programs with cycle deadlines, overdue visibility, CSV
  reporting, reminder settings and delivery-status history. Global reminder
  delivery remains disabled until a separately accepted rollout.
- A public RU/KK/EN interactive learning example and a methodologist dashboard
  with real training-summary counts and clear starting paths for materials or
  ready course foundations.
- Document provenance showing the tenant-local uploader and creation time, plus
  the existing feature-gated YouTube-caption source flow.

### Changed

- AI-generated assessments require explicit methodologist review before course
  publication and keep concise answers separate from supporting excerpts.
- Public trial registration is passwordless; verified owners return through an
  email code while existing password accounts remain compatible.
- Staff-related navigation is grouped under one expandable section, and the
  public login no longer advertises a separate superadmin entry point.
- Tenant assistant responses are constrained to the tenant learning context and
  do not disclose model, provider, configuration or secret operational details.

### Fixed

- Course-generation cancellation is serialized with course persistence and is
  checked between assessment retries, preventing a cancelled job from leaving
  an unlinked course or reporting unfinished work as complete.
- New generation forms no longer reopen an old failed or cancelled job, and
  valid assessment questions can be recovered across bounded retries.
- Course approval navigation, guest-review credentials, pagination, action
  confirmations and response serialization now preserve the intended reviewer
  and tenant context.
- Browser refresh requests are serialized across tabs, responsive navigation no
  longer shifts the application shell, and learner program navigation remains
  available for active recurring programs.
- Reminder workers own their asynchronous database lifecycle, while recurring
  learning and assignment outboxes remain usable under non-bypass database
  ownership without weakening tenant boundaries.

### Security

- SCORM package intake and progress commits reject unsafe archives, XML entity
  expansion, decompression bombs, invalid fields and oversized cumulative state
  before persistent writes.
- Browser-session mutations enforce trusted origins, Fetch Metadata, secure
  same-site cookies, JSON-only production requests and symmetric token deletion.

## [0.2.0] - 2026-08-31

### Added

- Authenticated question-editor assistant preview endpoint with server-derived
  tenant/actor authority, explicit impersonation rejection, and bounded typed
  error responses.
- Product versioning foundation: `VERSION` file, `CHANGELOG.md`,
  `docs/releases/` documentation, release-note template, deterministic
  version-consistency validation script and focused tests.
- Multi-document course generation with a five-source limit, aggregate source
  budget, topic and language preflight, order-insensitive duplicate admission,
  and explicit mixed-language confirmation.
- Feature-flagged YouTube caption import: validated YouTube URLs are processed
  by a bounded worker, persisted as ordinary documents, deduplicated per
  tenant, and handed to the existing document indexing pipeline.
- Reusable Russian-language guide for introducing product versioning into
  agent-managed projects.

### Changed

- Document library can offer a YouTube source flow with RU, KK, and EN caption
  preference when the backend feature flag is enabled.
- Methodologist navigation now follows the operational sequence from source
  documents and course creation through assignment, employees, and results;
  employee structure and employee groups are adjacent, and the staff menu item
  remains active across structure and import tabs.
- Self-service trial owners now start in the methodologist workspace while
  retaining a separate administrator role for tenant configuration.
- Financial-sector course blueprints are visible only to tenants explicitly
  classified as financial organizations by a platform superadmin.
- Contextual help no longer repeats its purpose block, and retention help now
  reflects the methodologist's read-only policy view instead of suggesting
  unavailable policy mutations.

### Fixed

### Security

[Unreleased]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.15...HEAD
[0.11.15]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.14...v0.11.15
[0.11.14]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.13...v0.11.14
[0.11.13]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.12...v0.11.13
[0.11.12]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.11...v0.11.12
[0.11.11]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.10...v0.11.11
[0.11.10]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.9...v0.11.10
[0.11.9]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.8...v0.11.9
[0.11.8]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.7...v0.11.8
[0.11.7]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.6...v0.11.7
[0.11.6]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.5...v0.11.6
[0.11.5]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.4...v0.11.5
[0.11.4]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.3...v0.11.4
[0.11.3]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.2...v0.11.3
[0.11.2]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.1...v0.11.2
[0.11.1]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.11.0...v0.11.1
[0.11.0]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.10.2...v0.11.0
[0.10.2]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.10.1...v0.10.2
[0.10.1]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.10.0...v0.10.1
[0.10.0]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.9.2...v0.10.0
[0.9.2]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.9.1...v0.9.2
[0.9.1]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.9.0...v0.9.1
[0.9.0]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.8.2...v0.9.0
[0.8.2]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.8.1...v0.8.2
[0.8.1]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.8.0...v0.8.1
[0.8.0]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.7.7...v0.8.0
[0.7.7]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.7.6...v0.7.7
[0.7.6]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.7.5...v0.7.6
[0.7.5]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.7.4...v0.7.5
[0.7.2]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.7.1...v0.7.2
[0.5.56]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.5.55...v0.5.56
[0.5.55]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.5.54...v0.5.55
[0.5.54]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.5.53...v0.5.54
[0.5.53]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.5.52...v0.5.53
[0.5.48]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.5.47...v0.5.48
[0.5.47]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.5.46...v0.5.47
[0.5.46]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.5.45...v0.5.46
[0.4.3]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.4.2...v0.4.3
[0.4.2]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.4.1...v0.4.2
[0.4.1]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/KamillaLMSCRM/Kamilya-NEW/compare/v0.2.0...v0.3.0
