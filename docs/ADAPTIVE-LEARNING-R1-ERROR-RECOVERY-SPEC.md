# ADAPTIVE-LEARNING-R1 — Error Recovery, Independent Transfer & Spaced Repetition

**Тип:** техническое задание и план реализации (RU).  
**Статус:** PROPOSED / DOCUMENTED — не реализовано настоящим коммитом.  
**Целевой проект:** SAT / Knowledge Academy, ветка `feat/trilingual-learning-bank-r1`.  
**Baseline:** `72438c92d8dd9d4c877077216c39e50c5430c967`.  
**Область:** `simulator/` (локальный семейный тренажёр) и `mvc/` (Java 21, Spring Boot 4, Spring MVC, Thymeleaf, JPA, PostgreSQL/Flyway).  
**Переносимость:** предметно-независимый контракт для будущего применения в Certification Dojo (OCP/Spring); этот документ не изменяет его репозиторий или RM.  
**Ограничение:** feature freeze семейного релиза сохраняется; документ разрешён как проектирование, реализация — отдельными квалифицируемыми инкрементами после решения владельца.

## 1. Цель и ожидаемый результат

Не просто показывать ученику неверно решённое задание повторно, а доводить навык до доказанного самостоятельного применения. После ошибки тренажёр должен сохранить исходный результат, объяснить концепцию, предложить другой вопрос по тому же навыку, вернуться к исходной задаче с задержкой и затем проверить удержание знания. Повтор должен быть управляемым, а не бесконечным.

Целевые функциональные свойства: 100% валидных ошибочных учебных попыток отражены в реестре; ни одна ошибка не теряется из-за перезагрузки; повтор не завышает first-attempt accuracy; после подсказки не начисляется независимое mastery; экзамен не адаптируется по ошибкам; отдельные профили не видят чужую историю.

Это критерии системы, а не гарантия сдачи SAT/OCP или прогноз официального балла. Педагогический эффект оценивается отдельным пилотом.

## 2. Существующий baseline — переиспользовать, не дублировать

| Компонент | Уже имеется | Изменение по ТЗ |
|---|---|---|
| simulator/index.html | локальные профили, история, слабые навыки, reviewPlan, backup/restore | общий policy engine, объяснимый selector, статус восстановления |
| LearningAttempt / AttemptRepository | UUID, submissionId, банк, questionId, номер, правильность, firstAttempt, assistance, submittedAt | добавить версию контекста попытки, не менять исторические ответы |
| LearningHistory.submit | блокировка профиля, idempotency по submissionId, server-side check, фиксация подсказок | атомарно регистрировать учебное событие/контекст и связывать recovery |
| LearningProgress.schedule/queue | стадии 0–3, интервалы 1/3/7 дней, вывод due queue | заменить политику версионированной проекцией R1, сохранить старую историю и XP |
| MasteryService | independent first attempts, exact duplicate aliases, adaptive difficulty | отдельно вычислять recovery/retention; не переписывать first-attempt evidence |
| TutorService.recommend | приоритет ошибок того же навыка, новых задач, затем других ошибок | делегировать новому selector, исключить немедленное зацикливание |
| TransferService / TransferAttempt | авторский transfer, один ответ на parent attempt, проверка владельца | классифицировать как guided practice; независимый transfer — отдельный канонический ID |
| LearningController | /review, /knowledge, /history, /learn, nextActivity | добавить recovery dashboard и сессии, переиспользовать существующий flow |
| QuestionBank | стабильные IDs, skill, difficulty, языки, подсказки, extra lessons | canonical MicroSkill mapping и duplicate-group mapping, проверяемые на версии банка |

Обязательный preflight: сверить актуальное дерево и точные форматы localStorage, backup, registry, migration IDs, методы QuestionBank и контрольный тестовый inventory. Не считать описание в README доказательством runtime. Исторический README описывает 1 301 учебный ID; текущий фактический inventory пересчитать из canonical manifest при реализации.

## 3. Термины и идентичность

- `questionId`: стабильный ID исходной задачи, одинаковый для KK/RU/EN; номер, текст, порядок ответов и перевод не являются идентичностью.
- `bankVersion`: версия/хэш утверждённого банка, `policyVersion=ERROR_RECOVERY_V1`.
- `microSkillId`: утверждённый канонический навык. Если нормализация ещё не принята, ключ = bankId + rawSkill, статус PROVISIONAL; не объединять навыки по сходству названий.
- `exposureGroupId`: каноническая группа точных/семантически эквивалентных задач, только после редакционного утверждения. Перестановка вариантов, перевод, изменение чисел без самостоятельного содержательного варианта не доказывают transfer.
- `attempt`: фактическая завершённая попытка, а не открытие страницы, чтение объяснения или клик.
- `independent`: помощь явно равна 0, без показа решения/ответа до отправки; unknown/legacy не признаётся независимым доказательством.
- `independent transfer`: первая самостоятельная попытка на другом ранее не показанном ID и другой exposure group того же утверждённого навыка; не считать встроенный transferPrompt автоматически независимым.
- `review`: повтор для удержания знания. Повтор знакомой задачи может подтвердить recovery/retention, но не повышает original first-attempt score.

## 4. Режимы и неизменяемые инварианты

LEARNING: адаптивный подбор, progressive H1–H3, объяснение после ответа, H4 guided solution.  
ERROR_RECOVERY: работа над ошибками с ограниченным количеством попыток за сессию.  
SPACED_REPETITION: due/upcoming review.  
EXAM: фиксированная форма или отдельно утверждённый экзаменационный алгоритм, без error-driven подстановки, подсказок и раскрытия ответа до завершения. Экзаменационные ошибки становятся учебным backlog только после завершения и явного перехода к разбору; reserve/holdout IDs не выпускаются в обычное обучение без решения владельца.

Обязательные запреты: не изменять правильный ответ, original attempt, firstAttempt или существующий XP при повторе; не считать unknown assistance независимой; не переносить mastery между банками через непроверенные алиасы; не обещать защищённый экзамен в static simulator (ключи доступны в браузере); не публиковать ответы до submit в MVC DTO; не использовать ML/LLM для grading или определения причины ошибки. Причина ошибки = авторский distractor rationale либо UNKNOWN, а не догадка о мышлении ученика.

## 5. Состояния восстановления и переходы

На пару learner + bankId + questionId + bankVersion ведётся состояние:

| Состояние | Условие / переход |
|---|---|
| OPEN | ошибочный фактический ответ; зарегистрировать count и lastError |
| PRACTICE | ученик получил explanation/подсказку; планируется related unseen item |
| TRANSFER_PENDING | требуется самостоятельный вариант после необходимого интервала |
| REVIEW_DUE | подошёл срок повторения исходной задачи или утверждённого эквивалента |
| RECOVERED | исходный вопрос решён самостоятельно после минимальной задержки; transfer и retention ещё отдельны |
| CONSOLIDATING | достаточное независимое подтверждение transfer; интервальные проверки продолжаются |
| MASTERED | выполнены условия навыка из §8 и последний required review пройден |
| BLOCKED_NO_VARIANT | нет валидного независимого варианта; не симулировать mastery |
| STALE | удалённый ID, несовместимая ревизия или неразрешимый mapping; исключить из selector и показать причину |

Новая ошибка по этому вопросу возвращает в OPEN, сохраняет накопленную историю и сбрасывает только текущую цепочку recovery. Ошибка на другом ID создаёт собственный recovery item и ухудшает актуальный сигнал по навыку. Чтение ответа и assisted success дают учебный прогресс, но не закрывают независимое восстановление. Неудачная transfer-попытка не удаляет первую ошибку.

Для реализации хранить факты и вычислять статус из набора флагов (originalRecovered, transferVerified, retentionStage, nextDue, blockedReason); таблица состояний — UX-проекция, не допускающая противоречивых переходов. Порядок при равных timestamp — persisted event ID/sequence. Время — UTC Instant, календарные дни и streak — Asia/Almaty; Clock внедряется в policy для тестов.

## 6. Политика повторений R1 (конфигурируемая, versioned)

| Этап | Минимальная задержка | Задание | Что подтверждает |
|---|---|---|---|
| T0 | сразу после ответа | разбор, правило, пример, trap, mnemonic/recall если доступны | teaching only |
| T1 | после 3 других завершённых вопросов, предпочтительно 3–5 | новый вопрос того же microSkill и другой exposure group | независимый transfer, если не было помощи/экспозиции |
| T2 | после 10 других завершённых вопросов, предпочтительно 10–15; не ранее 15 минут после показа решения | исходная задача, варианты перемешаны с устойчивыми option IDs | восстановление исходной ошибки |
| T3 | 1 день после T2 success | самостоятельная проверка, вариант по навыку либо исходный вопрос | retention stage 1 |
| T4 | 3 дня после qualifying T3 success | проверка на сопоставимой сложности | retention stage 2 |
| T5 | 7 дней после T4 success | вариант/исходный вопрос | retention stage 3 |
| T6 | 14 дней после T5 success | контроль | retention stage 4 |
| T7 | 30 дней после T6 success | контроль | retention stage 5 |

Дни — elapsed 24h intervals от qualifying success (не абсолютные дни после ошибки). После stage 5 — 30-дневный maintenance, если включён. Не повышать stage при раннем повторе; ранний ответ остаётся attempt. При ошибке сброс в OPEN; assisted success не продвигает stage, сохраняет/назначает следующий review не ранее 1 дня. Не накапливать серию из пяти просроченных повторов за один день: один due item за навык/группу на текущий шаг, следующий интервал от фактического успеха.

Между сессиями сохранить число завершённых других вопросов; если T1/T2 не успели появиться, показать pending в следующей сессии. T2 может стать доступным через 1 день при коротких сессиях, но не сразу после решения. После 2 неудачных повторов одного ID за сессию — другой объясняющий пример, завершить текущую цепочку до следующей сессии. Перенос/пропуск не считается ошибкой и не меняет mastery. Отсутствие варианта — BLOCKED_NO_VARIANT, исходный review остаётся доступным. Все значения являются стартовыми параметрами пилота, не научно валидированной нормой.

## 7. AdaptiveQuestionSelector

Сессия N учебных вопросов (20/50/100 или 5/10/15 для короткой семейной миссии). Стартовые квоты: 50% новые, 30% error recovery/transfer, 20% due review. Детерминированное округление методом наибольшего остатка, tie-break по фиксированному порядку. Сумма = N. Режимы ERROR_RECOVERY и SPACED_REPETITION выбирают соответствующие очереди без обязательной квоты новых. Никакой quota не создаёт фиктивный вопрос при дефиците.

Алгоритм:
1. Собрать допустимый teaching pool выбранного предмета/банка, версии, языка; исключить reserve/exam, stale, дубликаты в текущей сессии и cooldown.
2. Вычислить отдельные очереди NEW, ERROR/TRANSFER, DUE. Один ID — одна очередь, приоритет DUE > ERROR > NEW. BLOCKED_NO_VARIANT остаётся видимым, но не выдаёт несуществующий вопрос.
3. Для ERROR и DUE ранжировать по overdue, числу ошибок (cap 5), дефициту независимых доказательств, доступному transfer и соответствию difficulty. Пример целочисленного score: 40*min(overdueDays,7)/7 + 25*min(errorCount,5)/5 + 20*gap + 15*transferNeed; gap и transferNeed в [0,1]. Использовать целочисленное округление, сортировку score DESC, dueAt ASC, questionId ASC. Не смешивать L1–L5 и drill difficulty без утверждённого mapping.
4. В error queue предпочесть unseen независимый вариант, когда T1 готов; T2 — отдельный исходный review. Сначала недостающие независимые доказательства, затем знакомые задачи.
5. Распределить квоты; если очередь исчерпана, заполнить допустимыми из других, записать reason QUOTA_REALLOCATED. Если кандидатов нет — завершить сессию с понятным сообщением.
6. Использовать persisted seed для порядка равноприоритетных новых вопросов и вариантов; одинаковый snapshot + seed + clock + version даёт одинаковый план.
7. На каждом новом фактическом submit обновлять очереди, сохраняя уже показанные IDs. Предыдущая ошибка не вызывает немедленную выдачу той же задачи.
8. Возвращать reason code (PREVIOUS_ERROR, SAME_SKILL_TRANSFER, DUE_REVIEW, NEW_COVERAGE, QUOTA_REALLOCATED), а не раскрывать correct key.

Пример: 20 заданий → 10 новых, 6 recovery, 4 due. Если due=2, распределить оставшиеся 2 в error queue, затем new. Возрастные стили меняют explanation, а не идентичность навыка или правила grading.

## 8. Mastery: три независимых показателя

1. **First-attempt knowledge**: существующая логика MasteryService — доля правильных первых самостоятельных ответов на разные exposure groups. Unknown/assisted отдельно. Сохранять историческое значение, не заменять повторными успехами.
2. **Recovery**: количество открытых/восстановленных ошибок, доля T2 success среди eligible items; assisted recovery отдельно. 0 denominator → N/A, не 100%.
3. **Retention/Transfer**: число уникальных самостоятельных новых вариантов, количество пройденных due checks, следующая дата, coverage gap.

Provisional mastery score для UX = independent first-attempt accuracy (0–100), только если n>=3. При n<3 статус INSUFFICIENT_EVIDENCE, показывать n. Пороги: <40 critical, 40–59 weak, 60–79 developing, 80–89 proficient, >=90 candidate mastered. MASTERED требует одновременно: score >=90, минимум 3 независимых правильных новых exposure groups в >=2 разных локальных календарных днях, хотя бы один независимый transfer после ошибки (если ошибки были), T5 retention success для восстановленных ошибок и нет открытой критической ошибки. Если первый score низок, сохранять historical score; current recovery mastery отображать отдельным статусом CONSOLIDATING/RECOVERED, не скрывать прогресс. Для повторной квалификации навыка предусмотреть новую независимую серию ещё не экспонированных задач (versioned assessment window); исторические first scores не перезаписываются. Если банка недостаточно, показать INSUFFICIENT_VARIANTS, а не автоматически понизить требования. Формулу и пороги версионировать, пилотно калибровать; не выдавать официальный экзаменационный readiness score.

## 9. Модель данных и persistence

История попыток — единственный authoritative источник. Новый ErrorRegistry/ReviewState — восстанавливаемая проекция. MVP сначала pure functions/replay, материализация только после замеров, чтобы не создавать две независимые истины.

| Logical record | Ключ / поля |
|---|---|
| AttemptContext | attemptId (unique), learnerId, questionId, bankVersion, microSkillId, exposureGroupId, mode, assistance, sessionId, sequence, reason, policyVersion |
| RecoveryState | learnerId + bankId + questionId + bankVersion; firstErrorAt, lastErrorAt, errorCount, originalRecoveredAt, stage, dueAt, transferEvidenceId, revision, status |
| TransferEvidence | recoveryItemId, independentAttemptId unique, source/destination questionId & group, microSkillId, bankVersion, exposedBefore, verifiedAt |
| AdaptiveSession | sessionId, learnerId, mode, scope, targetCount, seed, createdAt, policyVersion, bankVersion, state, revision |
| SessionItem | sessionId + ordinal unique, questionId, exposureGroupId, reason, issuedAt, submittedAttemptId unique nullable |

MVC: использовать существующий LearnerRepository.lockById и уникальность learner/submission. В транзакции сначала проверить profile+issued item+question/version+mode, затем idempotent submission, server-side answer check, записать immutable attempt и context. Для повторного submission с тем же payload вернуть ранее сохранённый результат; другой payload → 409, без изменений. Если есть материализованная проекция — та же транзакция или идемпотентный replay, без outbox до необходимости. FK ownership, UNIQUE и индекс (learner_id, due_at) для materialized due query, version для concurrent updates. Изменение схемы только новой Flyway migration после актуального V7+; не редактировать применённые. Nullable versioned context для исторических записей; неизвестные старые assistance сохранять как UNKNOWN. Existing AttemptRepository и XP не удалять. Новые поля не должны превращать исторические попытки в first independent.

Static simulator: сохранить действующие profile IDs и storage key; адаптер читает прежнюю историю, миграция добавляет optional versioned metadata без уничтожения старых полей. Состояние derivable; при обновлении сохранять один целостный snapshot, не начислять XP до успешной записи. Восстановление старого backup поддержать; unknown version, конфликт ID, invalid timestamps или quota failure → отказ без overwrite. Повторить existing backup/restore and multi-profile tests; concurrent tabs не объявлять безопасными без отдельного lock protocol. Без cross-device synchronization. Не собирать имя ребёнка или лишние персональные данные.

## 10. MVC интерфейсы и UI

Переиспользовать /review, /knowledge, /history, /learn. Предлагаемые маршруты (после сверки конфликтов):
- GET /recovery?bank=...&status=...&lang=ru|kk|en — список открытых, восстановленных, заблокированных ошибок и due.
- POST /adaptive/sessions — mode, scope, targetCount, csrf; создать сессию и redirect 303.
- GET /adaptive/sessions/{sessionId} — current item, reason, progress, без правильного ответа до submit.
- POST /adaptive/sessions/{sessionId}/attempt — submissionId, issuedItemId, answer, csrf; использовать LearningHistory; redirect на result.
- POST /adaptive/sessions/{sessionId}/defer — defer/skip без оценки, csrf.
- GET /knowledge — расширить данными coverage, first-attempt, recovery, retention, insufficient evidence.

BrowserLearner определяет learner server-side по существующей cookie; UUID из клиента не предоставляет доступ. CSRF на всех mutations, ownership на сессии/attempt/review, invalid scope/lang/ID → 400/404, conflict → 409, no-store для private data. Не обещать аккаунтную безопасность beyond current browser token модель. Static UI аналогичен: «Мои ошибки», «Повторить сегодня», «Проверить понимание», «Почему этот вопрос», «Следующее повторение». Языки KK/RU/EN, mobile, keyboard navigation, accessible status text (не только цвет), никакого штрафа за просрочку. Не раскрывать верный ответ до отправки учебной попытки, кроме явно выбранного guided solution с assistance=4.

## 11. План реализации и приёмка

| Пакет | Реализация | Exit criteria |
|---|---|---|
| R1A | Canonical mapping, versioned policy, JSON fixtures, pure replay | fixture parity JS/Java; duplicate groups, missing variants, unknown historical assistance |
| R1B | ErrorRegistry и derived ReviewState; scheduler 1/3/7/14/30 | все переходы и boundaries на fixed Clock, сохранность истории |
| R1C | Adaptive selector, quotas, cooldown, independent transfer | deterministic plan, no immediate repeat, no reserve leak, valid counts |
| R1D | Simulator integration + backup/restore | browser tests, профили/языки, reload, storage failure, unchanged first score |
| R1E | MVC integration + migration при необходимости | unit + real PostgreSQL qualification, transactions, idempotency, CSRF/ownership |
| R1F | UI/knowledge dashboard, reporting, exam isolation | KK/RU/EN, мобильные сценарии, exam frozen form, no answer leak |
| R1-RQ | Independent pedagogical review + Exact-SHA CI + family pilot | все обязательные checks green, fresh artifacts, no regression, pilot report |

R1A–R1C общие; R1D/R1E допускают независимую реализацию, но один versioned policy и один набор golden fixtures. Рекомендуемое размещение: docs/ (ТЗ), shared fixture JSON под tests/fixtures после проверки структуры, MVC package learning/; в simulator выделить pure functions без новых внешних зависимостей. Никакого отдельного ML сервиса, Redis/Kafka или cron на MVP. Due вычислять при запросе; будущий notification engine не входит в scope.

## 12. Обязательная тестовая матрица

| ID | Проверка |
|---|---|
| ER-01 | неверный ответ создаёт ровно одну OPEN запись; повтор submission не увеличивает count |
| ER-02 | same submission ID/different answer → conflict; original immutable |
| ER-03 | correct assisted и unknown не подтверждают независимое знание |
| ER-04 | 0/2/3 completed other questions: T1 только с третьего; 9/10 и 15min boundary T2 |
| ER-05 | due timestamps ровно перед/на/после срока; stage +1 только после due independent success |
| ER-06 | 1/3/7/14/30 + maintenance; late success планирует от фактического момента |
| ER-07 | repeated wrong сбрасывает streak, не историю, не original first score |
| ER-08 | same ID, translated ID, alias/exposure group, shuffled options не дают transfer credit |
| ER-09 | transfer valid unseen distinct group и правильный microSkill; отсутствие варианта блокирует mastery |
| ER-10 | одинаковый snapshot+seed → одинаковые IDs/reasons JS/Java; 20/50/100 quotas и short mission |
| ER-11 | дефицит очереди, нулевой банк, stale/removed ID, несовместимая версия, rollover языка |
| ER-12 | no reserve/holdout in learning; exam selection unaffected by prior errors, no hint/answer until allowed |
| ER-13 | first-attempt accuracy и historical XP сохраняются после 20 повторов |
| ER-14 | profile isolation; чужой session/attempt rejected; CSRF, malformed ID, lang, scope |
| ER-15 | race двух одинаковых/разных submissions, rollback, restart, projection rebuild equivalence |
| ER-16 | old backup compatibility, malformed restore, quota fault, reload, no silent overwrite |
| ER-17 | historical assistance NULL, future timestamp, ordering tie, timezone/calendar boundaries |
| ER-18 | keyboard/mobile KK/RU/EN, accessible labels, clear reason codes, no infinite loop |
| ER-19 | mastery n<3 и недостаток variants → insufficient; three groups/two days/T5 boundary |
| ER-20 | opening/defer/preview never creates attempt or XP; teacher explanation not scored |

Functional tests: минимум 20 перечисленных семейств, positive+negative cases, все existing tests сохранены. Реальная PostgreSQL migration и concurrency обязательны для MVC, реальные browser tests для simulator. Сохранять Git SHA, policyVersion, bankVersion, fixture digest, test result, ошибки/пропуски с причинами; зелёная компиляция не равна педагогической приёмке.

## 13. Pilot, показатели и release gate

Сравнить обычную practice и adaptive recovery на сопоставимых навыках/сложности (внутренний семейный пилот 2–4 недели, без избыточной нагрузки). Измерять отдельно first-attempt accuracy, eligible-error recovery rate, independent transfer accuracy, due completion, 7/14-day retention, attempts to recover, time-on-task, shortage of distinct variants и долю assisted. Показывать sample size и знаменатель; пустые выборки = N/A. Результаты не превращать в официальную шкалу SAT/OCP. Малый пилот описательный, не доказательство причинного эффекта. Не хранить личные данные детей в Git или CI evidence; только синтетические/обезличенные fixtures.

Предлагаемые engineering targets (проверить, а не объявлять достигнутыми): zero lost/duplicate attempts, 100% deterministic fixture parity, zero unapproved exam/duplicate exposure credit, все ER-01..20 PASS, existing regression suite PASS. Performance budget задать после baseline: selector для текущего банка и большой синтетической истории без квадратичного перебора; p95 <=200ms MVC server-side на согласованном тестовом стенде, browser interaction без заметной блокировки; результаты с hardware/sample count. Отдельный owner review, actual fresh Exact-SHA admission, backup recovery smoke и family UAT. Rollback: выключить adaptive selector feature flag, вернуть прежний learning navigation; сохранённые attempts остаются читаемыми; не удалять данные или применённые миграции.

## 14. Решения, требующие проверки в ходе реализации

- Стартовые quotas и интервалы — авторский проект политики, не утверждённая экзаменационная методика.
- Canonical MicroSkill/duplicate registry требует содержательной квалификации; автоматические совпадения — только кандидаты.
- Проверить доступность независимых вариантов по каждому навыку; дефицит становится отдельным контентным backlog, не расширять банк механически.
- Зафиксировать precise current simulator storage schema и test inventory до реализации; не выдумывать ключи или пути.
- Разделить учебные и независимые экзаменационные формы; reserve policy и защита browser answer keys ограничены архитектурой.
- Настоящее ТЗ не изменяет runtime, не создаёт новых branches, не меняет main и не заявляет готовность release.

**Следующий технический приоритет:** ADAPTIVE-LEARNING-R1A–B — Canonical Error Memory, Versioned Review Policy & Shared Java/JavaScript Qualification Fixtures. Реализация после завершения текущего release gate/feature freeze и решения владельца.
