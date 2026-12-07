# «Меридиан» (Web-логика, Сложный) — журнал разбора, 06.12.2026

Условие: последний расчётный цикл Meridian Clearing Network завершён без ошибок; документы
подписаны, архивы закрыты. Подсказка: **«Подпись верна. Совпадает ли подписанное с
исполняемым?»** Инстанс `http://89.108.127.99:8097/` (gunicorn, запущен ~18:1x МСК, 50:40).

## Поверхность (измерено)

- `GET /` — консоль Settlement Operations; `GET /api/batches` — 4 батча, `CLR-2610-071`
  «Awaiting reconciliation», у него XML-выгрузка.
- `GET /api/documents/CLR-2610-071.xml` — подписанный конверт MCL-XML/3.1:
  DOCTYPE SYSTEM `file:///app/private/clearing.dtd`; `ds:Reference URI="#INST-071-A"`,
  exc-c14n + RSA-SHA256; Instruction `INST-071-A` = reconcile / OPS-DAILY-01 / 0.00 PLN.
- `GET /api/documents/clearing-migration-note.txt`, `…/compatibility/manifest.json` →
  три артефакта: `resolver-2026-10.log`, `clearing-dtd.diff`, `route-review.txt` (все сохранены).
- DTD 2.4 добавляет SYSTEM-сущности `ledgerProfile` → `/app/private/ledger-mapping.txt`,
  `integrationCatalog` → `/app/private/integration-catalog.xml`.
- `POST /api/imports/preview|reconcile|commit` (Content-Type: application/xml);
  commit требует заголовок `X-Meridian-Reconciliation` (токен из reconcile);
  `GET /api/receipts/<id>`.
- Рейтлимит: чаще ~1 запроса/2 с → 429 «Слишком много запросов…». В скриптах пауза 2.5 с.

## XXE: чтение локальных файлов подтверждено

`preview` раскрывает SYSTEM-сущности в `m:Narrative`:
- `&ledgerProfile;` → текст mapping register: «Resolver reads the interchange 2.4 catalog…
  Historic authorizations are retained for audit replay; current posting is stored separately.»
- `&integrationCatalog;` → **ROUTE DIRECTORY: Lane RECONCILIATION (CLR-2610-071, OPS-DAILY-01,
  reconcile); Lane ARCHIVE (CLR-2610-071, ESCROW-AUDIT-71, release)**.
- Произвольный `file:///…` в внутренней подстановке читается, но если содержимое не XML —
  parse error с указанием имени файла и строки (оракул существования):
  **`file:///app/app.py` существует** (ошибка на строке 49), `main.py`/`server.py`/
  `authorization.json`/`archive.json`/`operations-register.json` — пусто (нет файлов).
  Исходник сервера читается, но ломает XML-разбор при вставке в элемент; эксфильтрация
  текста исходника через narrative не реализована (нужен атрибутный/обходной канал).

## Оракул reconcile/commit (все замеры с паузой 2.5 с)

| Вариант | Ответ |
|---|---|
| исходный документ | 422 «Historic authorization reference missing» |
| Version 2.4 / Destination ARCHIVE / NET-ARCHIVE / оба | то же «Historic authorization reference missing» |
| `<!ATTLIST m:Instruction Id ID #IMPLIED>` (system и internal) | то же |
| Operations = unsigned release, Extensions = signed | то же |
| Operations = signed + unsigned (любой порядок) | 422 «One active instruction is required» |
| Reference URI ≠ Id в Operations (`#INST-071-ARCHIVE`, `#INST-071-B`, `#CLR-2610-071`…) | 422 «Signature reference is ambiguous» |
| Reference URI пустой | 422 «Invalid reference URI» |
| два элемента с Id=INST-071-A (Ops + Extensions) | 422 «Signature reference is ambiguous» |
| commit без токена / с токеном от другого тела | 422 «Reconciliation proof expired or invalid» |
| cookie-сессия preview→reconcile | cookie не выдаются, результат тот же |

То есть: reconcile требует ровно один Instruction в Operations, Reference URI должен
совпадать с его Id, и затем ищет «historic authorization» — чего-то, чего нет в исходном
документе; заголовок/версия/назначение на это не влияют. Токен привязан к телу.

## Добор оракула (пауза 2.5 с)

- Изменение любого поля Instruction (Operation/Account/Amount) → 422 **«Reference digest
  mismatch»**: дайджест считается по НАШЕМУ элементу, значит подпись проверяется криптографически
  по импортированному телу, а не по архивной копии.
- Исходное тело (дайджест сходится) → «Historic authorization reference missing»: не хватает
  какого-то элемента/ссылки «исторической авторизации»; перебраны `m:AuthorizationRef`,
  `m:ArchiveRef`, `m:HistoricAuthorization`, `m:Replay` в Extensions — без эффекта.
- Вторая `ds:Signature` в Header → 422 «Invalid signature container».
- Реестры `/app/private/operations-register.xml`, `historic-authorizations.xml`,
  `archive-replay.xml`, `authorizations.xml` — не существуют (пустой narrative).
- HTTP-выдача исходника (`/static/app.py`, `/app.py`, `/api/documents/app.py`, …) — 404.
  `file:///app/app.py` существует, но вставка в элемент ломает XML-разбор; атрибутный канал
  и chunk-оракул не реализованы за отведённое время.

## Гипотезы на следующий проход

1. **Прочитать `/app/app.py` целиком** обходным каналом XXE (сущность в атрибуте, либо
   chunk-чтение через оракул ошибок, либо параметрическая сущность в DTD) — исходник
   точно скажет, что такое «historic authorization reference» и где лежит operations register.
2. Возможно, «historic authorization» = вторая `ds:Reference`/второй Signature на архивную
   запись, либо элемент `m:Extensions` с архивной ссылкой конкретного формата.
3. Дифференциал «подписанное ≠ исполняемое», вероятно, в том, что booking берёт инструкцию
   из operations register (Lane ARCHIVE: release / ESCROW-AUDIT-71), а верификатор — из
   подписанного Reference; нужно понять, как register пополняется (reconcile?).

Флаг НЕ получен; сабмитов не было. Артефакты и зонды — в этом каталоге (`probes/`).
