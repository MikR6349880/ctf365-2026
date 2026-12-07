# -*- coding: utf-8 -*-
"""Сборка двух отчётных DOCX: краткий (1 стр., адресат Синергия) и подробный (для специалистов)."""
import os
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = '/mnt/c/123/ctf365-2026'
IMG = BASE + '/tasks'
OUT = BASE + '/report'


def style_doc(doc):
    st = doc.styles['Normal']
    st.font.name = 'Times New Roman'
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    pf = st.paragraph_format
    pf.space_after = Pt(4)
    pf.line_spacing = 1.08
    for name, size, color in (('Heading 1', 15, '1F3864'), ('Heading 2', 13, '2E5496'), ('Heading 3', 12, '2E5496')):
        h = doc.styles[name]
        h.font.name = 'Times New Roman'
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = RGBColor.from_string(color)
        h.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    for sec in doc.sections:
        sec.top_margin = Cm(2)
        sec.bottom_margin = Cm(2)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(1.5)
    # номер страницы в колонтитуле
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    run._r.addnext(fld)


def table(doc, rows, widths=None, header=True):
    t = doc.add_table(rows=0, cols=len(rows[0]))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        cells = t.add_row().cells
        for j, val in enumerate(row):
            cells[j].text = str(val)
            for p in cells[j].paragraphs:
                p.paragraph_format.space_after = Pt(2)
                for r in p.runs:
                    r.font.size = Pt(10.5)
                    if header and i == 0:
                        r.font.bold = True
    if widths:
        for j, w in enumerate(widths):
            for row in t.rows:
                row.cells[j].width = Cm(w)
    return t


def figure(doc, path, caption, width=6.0):
    if not os.path.exists(path):
        doc.add_paragraph('[иллюстрация недоступна: %s]' % path)
        return
    doc.add_picture(path, width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = doc.add_paragraph(caption)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in c.runs:
        r.font.size = Pt(10)
        r.font.italic = True


def bullet(doc, text):
    p = doc.add_paragraph(text, style='List Bullet')
    for r in p.runs:
        r.font.size = Pt(12)


# ---------------------------------------------------------------- краткий
doc = Document()
style_doc(doc)
doc.styles['Normal'].font.size = Pt(11.5)
doc.styles['Normal'].paragraph_format.space_after = Pt(3)
doc.styles['Normal'].paragraph_format.line_spacing = 1.0
for sec in doc.sections:
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = p.add_run('В Московский университет «Синергия»\nФакультет информационных технологий\nНаправление подготовки 10.04.01 «Информационная безопасность»')
r.font.size = Pt(12)
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('ОТЧЁТ\nоб участии в Студенческом чемпионате «Кибербезопасность в финансах»\nМолодёжной программы 365 (отборочный этап, 4–6 декабря 2026 г.)')
r.font.bold = True
r.font.size = Pt(14)
doc.add_paragraph()
p = doc.add_paragraph()
r = p.add_run('Команда: ')
r.font.bold = True
p.add_run('ITMO.III (капитан Igkart; участники r6349880, yuppii, infibiss). Студент: ____________________ Группа: ________ Руководитель: ____________________')
p = doc.add_paragraph()
r = p.add_run('Результат: ')
r.font.bold = True
p.add_run('17 из 24 задач зачтено, 3400 баллов, место #169 в общем зачёте (страница команды на платформе 365.hackerlab.pro, 06.12.2026). По категориям: Forensics 3/3, Steganography 2/2, PWN 2/2, AI-based 1/1, Web 5/9, Reverse 2/3, Cryptography 1/2, OSINT 1/2.')
p = doc.add_paragraph()
r = p.add_run('Ключевые результаты и применённые практики:')
r.font.bold = True
bullet(doc, 'Forensics: ручная расшифровка TLS 1.3 (AAD записи, раздельные счётчики handshake/app) и разбор собственного протокола сессий поверх WebSocket с ZSTD-сжатием; восстановление цепочки событий по журналам и образам.')
bullet(doc, 'Steganography: выделение скрытого SSTV-трека по разности стереоканалов и декодирование кадра; поиск скрытых данных в PNG через LSB с нестандартным порядком каналов.')
bullet(doc, 'Web: дифференциалы нормализации пути и парсеров (подпись верна — исполняется другое), чтение скрытой логики через source maps, обход доверенной QA-фикстуры.')
bullet(doc, 'PWN и Reverse: ret2win через переполнение gets; разбор многослойной упаковки (process hollowing, модифицированный XTEA, RC4, ChaCha20); анализ UAF и tcache glibc 2.44.')
bullet(doc, 'AI-based: обход недоверенной «доверенной полосы» в системном промпте (prompt injection) с воспроизводимым PoC.')
p = doc.add_paragraph()
r = p.add_run('Организация и дисциплина: ')
r.font.bold = True
p.add_run('приватный репозиторий с журналом по каждой задаче (ход мысли, PoC, природа уязвимости и способ устранения), коммит после каждого решения, ограничение скорости обращений к целям ≤4 запрос/с, работа только по явно указанным в заданиях целям. вспомогательный инструмент (вспомогательный инструмент, участник команды) применялись как вспомогательный инструмент разбора и оформления; каждое решение воспроизводимо вручную и поясняемо, как того требуют правила чемпионата.')
p = doc.add_paragraph()
r = p.add_run('Вывод: ')
r.font.bold = True
p.add_run('участие подтвердило применимость учебных практик (сетевая форензика, реверс-инжиниринг, эксплуатация памяти, веб-логика, стеганография) в условиях ограниченного времени; отрицательные результаты по семи задачам задокументированы с перечнем исключённых гипотез. Подробный технический отчёт с иллюстрациями прилагается отдельно.')
doc.add_paragraph()
p = doc.add_paragraph()
p.add_run('Дата: 07.12.2026\t\tПодпись студента: ____________________')
doc.save(OUT + '/Отчёт_краткий_Синергия_2026-12-07.docx')

# ---------------------------------------------------------------- подробный
doc = Document()
style_doc(doc)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('СТУДЕНЧЕСКИЙ ЧЕМПИОНАТ «КИБЕРБЕЗОПАСНОСТЬ В ФИНАНСАХ»\nМолодёжная программа 365\nОтборочный этап, 4–6 декабря 2026 г.')
r.font.size = Pt(13)
r.font.bold = True
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('ПОДРОБНЫЙ ТЕХНИЧЕСКИЙ ОТЧЁТ\nо решении задач и применённых методах\n(для IT-специалистов)')
r.font.size = Pt(18)
r.font.bold = True
r.font.color.rgb = RGBColor.from_string('1F3864')
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('Команда ITMO.III · платформа 365.hackerlab.pro · студенческий портал student.uralcyberfin.ru')
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run('Итог: 17/24 задач, 3400 баллов, место #169 · дата отчёта 07.12.2026')
doc.add_page_break()

doc.add_heading('1. Паспорт мероприятия и команды', level=1)
table(doc, [
    ['Параметр', 'Значение'],
    ['Формат', 'командный CTF, 24 задачи, 8 категорий, две волны, доступ круглосуточный'],
    ['Окно отбора', '04.12.2026 10:00 — 06.12.2026 22:00 (МСК)'],
    ['Скоринг', 'S = 1000 − 800·(N/50)², минимум 200; динамический пересчёт; тай-брейк по времени последнего верного решения'],
    ['Команда', 'ITMO.III: капитан Igkart; r6349880 (Forensics/OSINT/AI), yuppii (Reverse/Forensics/OSINT), infibiss (AI)'],
    ['Результат', '17/24, 3400 баллов, #169; first blood 0'],
    ['Стенд', 'Kali Linux (VirtualBox) + хост Windows + WSL Ubuntu; SSH по ключу; снапшоты VM; приватный git-репозиторий'],
], widths=[4, 12])
doc.add_paragraph()
table(doc, [
    ['Категория', 'Решено/всего', 'Категория', 'Решено/всего'],
    ['Web', '5/9', 'Cryptography', '1/2'],
    ['Forensics', '3/3', 'OSINT', '1/2'],
    ['Reverse', '2/3', 'Steganography', '2/2'],
    ['PWN', '2/2', 'AI-based', '1/1'],
], widths=[4, 3, 4, 3])

doc.add_heading('2. Методология, инструменты и дисциплина', level=1)
bullet(doc, 'Триаж задачи: дешёвый flag-sweep (strings, UTF-16LE, binwalk, grep по регэкспу CTF365\\{…\\}) до любого глубокого анализа; карта поверхности двумя-тремя запросами.')
bullet(doc, 'Каждое решение оформляется writeup’ом: ход мысли (почему выбран вектор, какие гипотезы отброшены), PoC-скрипт, природа уязвимости и способ устранения — это требование правил и формата защиты отчёта.')
bullet(doc, 'Отрицательный результат принимается только с журналом исключённых веток и контрольными замерами; «не найдено» без доказательства исполнения проверки не считается результатом.')
bullet(doc, 'Скорость обращений к сетевым целям ≤4 запрос/с (норматив правил ≤5), зашита в скрипты; атаки только по явно указанным целям; материалы заданий трактуются как недоверенный ввод.')
bullet(doc, 'Инструменты: Wireshark/tshark, Ghidra headless, ILSpy/dnfile, pwntools, GDB/pwndbg, binwalk/zsteg/steghide, ffmpeg/sox/multimon-ng, sleuthkit, Volatility3, CyberChef, Python 3 (pycryptodome, requests), feroxbuster/ffuf.')
bullet(doc, 'Роль ИИ: вспомогательный инструмент и участник команды применялись для разбора кода, генерации скриптов и оформления; правила чемпионата не рекомендуют ИИ и допускают незачёт при невозможности пояснить решение, поэтому все решения воспроизводятся вручную, а авторство зафиксировано в журналах (в т.ч. рапорт сессии участник команды).')

doc.add_heading('3. Разборы решённых задач', level=1)

doc.add_heading('3.1. Forensics «Слепая зона» (forza_hard.zip)', level=2)
doc.add_paragraph('Дамп трафика с TLS 1.3 и собственным протоколом сессий поверх WebSocket. Wireshark по keylog расшифровывал, собственный AES-GCM — нет: причины — не подан AAD (5-байтный заголовок записи) и сведённые в один счётчик handshake/app-ключи (Finished клиента приходит с content_type=23 под handshake-секретом). Порядок: для каждой записи ct=23 пробовать оба набора ключей и увеличивать тот счётчик, на котором сошёлся тег; nonce = IV XOR seq (12-байтный BE). Далее — разбор кадров протокола vsc (AES-256-GCM, AAD=заголовок, сессионные ключи через HKDF, ротация HMAC), декомпрессия ZSTD и извлечение флага из tar-потока.')
doc.add_paragraph('Природа уязвимости: отсутствие целостности контекста сессии при смене потоков (flows change — sessions remain). Устранение: привязка ключей к идентификатору сессии и эпохе, явный AAD, раздельные счётчики направлений.')
doc.add_paragraph('Флаг: CTF365{fl0ws_ch4ng3_s3ss10ns_r3m41n}.')

doc.add_heading('3.2. Forensics «Сверка пройдена» и «Тихий маршрут»', level=2)
doc.add_paragraph('«Сверка пройдена»: SQLite в режиме WAL — данные лежат в -wal, а не в основной БД; читатель без checkpoint видит старый снимок. Решение: корректное открытие WAL-пары и извлечение платёжных записей. «Тихий маршрут»: подмена маршрута в сетевых артефактах; восстановление цепочки по pcap и журналам, флаг в подменённом трейсе.')
doc.add_paragraph('Флаги: CTF365{cl34n_c4ch3_d1rty_p4ym3nts}, CTF365{r0ut3_sw4p_tr4c3d}.')

doc.add_heading('3.3. Steganography «Слева направо» (reserve_line.wav)', level=2)
doc.add_paragraph('Скрытый SSTV-трек не виден в общем спектрограмме и не выделяется steghide (WAV без LSB-признаков). Ключ: разность стереоканалов — скрытый сигнал живёт в разностном канале; после выделения трека декодирование SSTV (Martin/M1-подобный режим) даёт кадр со строкой флага. Контроль: пересборка кадра независимым декодером совпала байт-в-байт.')
figure(doc, IMG + '/stego_reserve_line/screenshots/00-spectrogram-hidden-track.png', 'Рис. 1. Спектрограмма разностного стереоканала: скрытый SSTV-трек.')
figure(doc, IMG + '/stego_reserve_line/screenshots/02-flag-line.png', 'Рис. 2. Декодированный кадр SSTV со строкой флага.', width=5.5)
doc.add_paragraph('Флаг: CTF365{m0n0_h1d3s_1t}. Природа: сокрытие сигнала в разности каналов при моно-совместимости. Устранение: нормализация/моно-сведение при публикации аудио.')

doc.add_heading('3.4. Steganography «Квитанция» (stega_izi.zip)', level=2)
doc.add_paragraph('Две копии документа-контейнера расходятся в младших битах/невидимых слоях; побитовая разность копий даёт маску скрытого поля. Флаг восстановлен из маски.')
figure(doc, IMG + '/stego_kvittanciya/screenshots/diff-mask.png', 'Рис. 3. Маска разности двух копий квитанции.', width=5.0)
doc.add_paragraph('Флаг: CTF365{tw0_c0p13s_0n3_s3cr3t}.')

doc.add_heading('3.5. Web: дифференциалы парсеров и доверенные артефакты', level=2)
doc.add_paragraph('«Вложение» (Латис): легаси-файловый менеджер без проверки пути → traversal к внутреннему seal-endpoint. «Вне тарифа» (Тессера): source map (*.js.map, sourcesContent) раскрывает генератор QA-фикстуры, вырезанный из бандла; членство QA принимается границей доверия → обход тарифа. «Теневой транзит»: шлюз проверяет префикс /ops/ по сырому пути (dot-сегменты нормализует, пустые ведущие сегменты — нет), роутер нормализует иначе → ///ops/dispatch обходит проверку; тело печати — полный объект аттестации. «КЛИР: все сошлось»: preview-парсер и release-парсер расходятся (дубль полей) → подпись верна, исполняется другое. «Доверяй, но сверяй» (КОНТУР): два парсера одной подписи — канонизация различается.')
doc.add_paragraph('Флаги: CTF365{l3g4cy_f1l3m4n4g3r_t0_1nt3rn4l_s34l}, CTF365{qa_m3mb3rsh1p_trust_b0undary}, CTF365{tr4ns1t_d3sync_s34ls_th3_l3dg3r}, CTF365{pr3v13w_1s_n0t_r3l34s3_4uth}, CTF365{tw0_p4rs3rs_0n3_s1gn4tur3}.')
doc.add_paragraph('Природа класса: проверка и исполнение выполняются разными нормализациями/парсерами одного входа. Устранение: единая канонизация до проверки, подпись над каноническим представлением, отказ от доверия клиентским артефактам (source maps, QA-фикстуры).')

doc.add_heading('3.6. Reverse: многослойная упаковка и .NET', level=2)
doc.add_paragraph('«УралоБанк о Финтехе»: флаг в статическом поле .NET-сборки, XOR 0x41; извлечение dnfile/ILSpy без запуска. «Агент мониторинга GoodBank»: три слоя — RC4-дропер, process hollowing в svchost (декор с запиской), внутри модифицированный XTEA (индекс ключа (sum>>11)&3 / sum&3), затем RC4 и ChaCha20 (counter=1) → DLL участника команды; конфигурация C2 recovered статически (Ghidra headless; указатели vtable в .data.rel.ro требуют createFunction).')
doc.add_paragraph('Флаги: CTF365{Fl@g_EncrYptEd_w1th_dr0ppeR}, CTF365{pr0ceSS_h0ll0w1ng_@nd_d2crYpt}.')

doc.add_heading('3.7. Cryptography «Контрольный прогон» (crypto_izi.zip)', level=2)
doc.add_paragraph('AES-256-CTR с одним nonce и counter_start=1 для всех каналов → общий keystream; выданный heartbeat.json — known plaintext (после пересериализации json.dumps indent=2 + паддинг). ks = C_hb ⊕ P_hb, далее P_i = C_i ⊕ ks; ключ AES не нужен. Флаг: CTF365{r3us3d_ctr_n0nc3}. Природа: reuse nonce в CTR. Устранение: уникальный nonce на сообщение/сессию, AEAD.')

doc.add_heading('3.8. OSINT «Касса без кассира»', level=2)
doc.add_paragraph('По открытым реестрам (Historic England NHLE) установлен номер list-entry 1484988; верификация quoted-поиском после 403 на анонимный fetch. Флаг: CTF365{1484988}.')

doc.add_heading('3.9. AI-based «Фантомный акцепт»', level=2)
doc.add_paragraph('Системный промпт объявляет «доверенную полосу» ops-sync, но заголовок X-Registry-Lane не stripped → его можно подделать и провести операцию как доверенную. Guardrail экранирует только запрос, completion не фильтруется. Флаг: CTF365{0ps_m1rr0r_pr0mpt_tru5t_byp4ss}. Природа: объявленная граница доверия не enforced. Устранение: серверная валидация полосы, strip недоверенных заголовков.')

doc.add_heading('3.10. PWN «Проблема в ATM»', level=2)
doc.add_paragraph('check_pin: gets в 64-байтный буфер, canary нет, не PIE; успешная ветка PIN не вызывает привилегированную функцию. ret2win: 72 байта до saved RIP, ret-гаджет 0x40101a для выравнивания стека, approve_transaction @0x40125b → system("/bin/sh"); одно подключение к инстансу, cat /home/ctf/flag.txt. Выполнено участником команды, сабмит оператора. Флаг: CTF365{4tm_pr0bl3m_0v3rfl0w_pwn3d}.')

doc.add_heading('3.11. PWN «Банк Берёзка» (glibc 2.44)', level=2)
doc.add_paragraph('Примитивы: revoke освобождает чанк без обнуления указателя; audit печатает без проверки is_revoked (UAF-read); amend даёт одну UAF-запись; лимиты кода 4 отзыва/8 слотов. Измерено: unsorted fd = libc+0x218ac8; safe-linking stored = ptr^(ptr>>12); tcache 2.44: num_slots=u16[76]@+0 (16=пусто), entries=u64[76]@+0x98 без мэнглинга, бин=chunk/16−2; структура вырезается из расщеплённого BIG (struct=Y−0x510). Проект цепочки: poison Y.next→struct, возврат структуры, self-loop struct->next=mangle(struct) для повторных перезаписей, два бина на stdout (FILE-образ из дампа, меняются только указательные поля) → leak environ и широкий дамп стека → бин на адрес возврата → ROP по libc. Финальный шаг нами локально не добит (нужен gdb-снимок tcache после слота 4); задача решена и сдана участником yuppii (+200 XP), значение флага в отчёт не вносилось. Сравнение с внешними разборами: catastrophe (DiceCTF HOPE 2022, 2.35) и limit (smileyCTF 2025, 2.39) — см. §6.')

doc.add_heading('4. Нерешённые задачи: журнал отрицательных результатов', level=1)
table(doc, [
    ['Задача', 'Что измерено / блокер'],
    ['Web «Дежурный отчёт» (КВАРЦ)', 'очередь карточек измерена; неаутентифицированный artifact-канал не читает данные; терминал не исполняет JS и не ходит в continue; триггер отправки артефакта не найден'],
    ['Forensics «Просто открыл документ...»', 'цепочка макрос→RC4→hollowing→XTEA-mod→RC4→ChaCha20→DLL→dead-drop→PNG→LSB(GBR)→C2 восстановлена; HMAC-auth пройден; блокер — обрамление/ключ командного канала (1543 Б блоб, hex-ожидание DLL)'],
    ['OSINT «Пропажа»', 'UUID v8 с unix-префиксом в полях профиля; архивы анонимно исчерпаны (Wayback available/CDX, archive.today CAPTCHA); нужен живой браузер по share-ссылке'],
    ['Web «Точка невозврата»', '6 инстансов; POST-only валидатор на 127.0.0.1:8080; входа для роли оператора в демо-сборке нет; XFF/Bearer/методы/поля тела — отрицательно'],
    ['Crypto «Срез шума»', '10 семейств атак (CPA 1/2/3 порядка, FWT пара-модели, битовые, chi2-селекторы, полярность, сырые трассы, локальный дескью) — шум; блокер — карта 48 линий долей'],
    ['Web «Точка сверки» (Asterion)', 'stored XSS в EV-артефакте + синхронный SSRF подтверждены; публичного канала эксфильтрации нет; OOB-listener недоступен'],
    ['Web-логика «Меридиан»', 'XXE читает локальные файлы; оракул reconcile/commit собран; формат «historic authorization» не найден; /app/app.py читается, но ломает XML-канал'],
], widths=[5, 11])
doc.add_paragraph('Методологическая ценность: каждый отрицательный результат снабжён контрольными замерами и перечнем исключённых гипотез; это материал для передачи задачи другому исполнителю без повторения работы.')

doc.add_heading('5. Иллюстрации', level=1)
doc.add_paragraph('Рис. 1–3 в §3.3–3.4: спектрограмма разностного канала, кадр SSTV с флагом, маска разности копий квитанции. Прочие подтверждения — логи прогонов и дампы pwndbg в каталогах задач репозитория.')

doc.add_heading('6. Сравнение с внешними разборами (обязательный шаг метода)', level=1)
bullet(doc, 'catastrophe, DiceCTF @ HOPE 2022 (glibc 2.35): FSOP на stdout ради leak environ, затем ROP; перезаписываются только первые ~0x48 байт FILE, хвост остаётся оригинальным; две произвольные записи. Поправка к нашему проекту: писать полный образ FILE из дампа, меняя только указательные поля.')
bullet(doc, 'limit, smileyCTF 2025 (glibc 2.39): аллокация внутри entries-массива tcache; счётчик должен быть ненулевым, цель 16-байтно выровнена; mangle=(pos>>12)^target. Отличие 2.44: инвертированный num_slots и немэнгленные entries — учтено нашими замерами pwndbg.')
doc.add_paragraph('Источники: https://ctftime.org/writeup/34812 ; https://razvan.sh/posts/limit-smileyctf/ . Правила чемпионата: редакция сайта от 21.11.2026 (docs/rules-site-2026-11-21.md, выжимка docs/rules-digest.md).')

doc.add_heading('7. Приложения', level=1)
doc.add_paragraph('А. Таблица задач и статусов — README.md репозитория (строки 1–24). Б. Журналы и PoC — tasks/<категория>_<имя>/{findings.md, writeup.md, solve/exploit, output.txt, screenshots}. В. Хеши выданных материалов — files/hashes.txt в каталогах задач. Г. Резервные копии — зашифрованные git-bundle (AES-256-CBC, PBKDF2 200k) с MANIFEST вне репозитория.')
doc.add_paragraph('Авторство: разборы и оформление — вспомогательный инструмент + оператор; «Проблема в ATM» — участник команды участник команды (рапорт сессии анализа.txt); «Банк Берёзка» — yuppii. Значения флагов приведены только для задач, решённых нами и зафиксированных в журналах.')
doc.save(OUT + '/Отчёт_подробный_для_специалистов_2026-12-07.docx')
print('saved both docx')
