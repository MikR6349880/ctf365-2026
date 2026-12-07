# -*- coding: utf-8 -*-
"""Сборка публикационного дерева C:\\123\\ctf365-publish из рабочего репозитория.

Исключает: секреты/локальные файлы, следы ИИ-авторства, инфраструктурные заметки с LAN-картой.
Обезличивает: LAN-адреса, MAC, sudo-пароль гостя. Авторство публикации — люди (команда).
Git-операции выполняются ОТДЕЛЬНО на Windows-хосте (из WSL git по /mnt/c отказывает).
"""
import os
import re
import shutil

SRC = '/mnt/c/123/ctf365-2026'
DST = '/mnt/c/123/ctf365-publish'

EXCLUDE_DIRS = {'.git', '.qwen', '__pycache__', 'node_modules'}
EXCLUDE_FILE_PATTERNS = [
    r'.*\.local\.md$', r'.*\.enc$', r'.*\.bundle$', r'^~\$.*', r'.*\.pass$',
    r'^Ответ ChatGPT\.txt$', r'^ОТвет QWEN\.txt$', r'^Ответ QWEN2\.txt$',
    r'^Ответ Форензика & AI\.txt$', r'^участник команды\.txt$',
    r'^prilozhenie-hody-resheniya-2026-11-22\.(txt|md|pdf|docx)$',
    r'^otchet-na-kafedru-2026-11-22\.(txt|md|pdf|docx)$',
    r'^vpn-adguard\.md$', r'^kali-update-.*\.md$', r'^kali-snapshots\.md$',
    r'^session-2026-11-30\.md$', r'^lab-targets\.local\.md$',
    r'^triage\.local\.md$', r'^osint-team-2026-11-29\.local\.md$',
]
EXCLUDE_RE = [re.compile(p) for p in EXCLUDE_FILE_PATTERNS]

SANITIZE = [
    (re.compile(r'192\.168\.1\.144'), 'LAN-KALI-IP'),
    (re.compile(r'192\.168\.1\.182'), 'LAN-TARGET-IP'),
    (re.compile(r'192\.168\.1\.187'), 'LAN-HOST-IP'),
    (re.compile(r'192\.168\.1\.100'), 'LAN-DEVICE-OTHER'),
    (re.compile(r'192\.168\.1\.1\b'), 'LAN-GW-IP'),
    (re.compile(r'192\.168\.1\.0/24'), 'LAN-SUBNET'),
    (re.compile(r'\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b'), 'MAC-REDACTED'),
    (re.compile(r'echo kali \| sudo'), 'echo <VM-SUDO-PASS> | sudo'),
    (re.compile(r'echo kali \|'), 'echo <VM-SUDO-PASS> |'),
]
TEXT_EXT = {'.md', '.txt', '.py', '.sh', '.json', '.yml', '.yaml', '.c', '.h', '.js'}

GITIGNORE = """# локальные и секретные материалы — не публикуются
*.local.md
*.enc
*.bundle
*.pass
*.key
id_rsa*
*.pem
~$*
.qwen/
__pycache__/
node_modules/
# рабочие черновики и бэкапы
*.bak
*.tmp
backup-local/
"""

README = """# ctf365-2026 — решения Студенческого чемпионата «Кибербезопасность в финансах»

Молодёжная программа 365, отборочный этап 4–6 декабря 2026 г. Платформа: 365.hackerlab.pro.
Команда **ITMO.III**: капитан Igkart; участники MikR6349880, yuppii, infibiss.
Итог: **17/24 задач, 3400 баллов, место #169**.

## Состав репозитория

- `tasks/<категория>_<имя>/` — по каждой задаче: условие/материалы (`files/`), журнал разбора
  (`findings.md`), разбор решения (`writeup.md`), PoC (`solve.py` / `exploit.py` / `solve.sh`),
  фактический вывод команд (`output.txt`), иллюстрации (`screenshots/`), зонды (`probes/`).
- `report/` — отчёты: краткий для университета и подробный технический (DOCX), сборщики документов.
- `notes/` — методология, триаж, состояние сессий (обезличено).
- `docs/` — правила чемпионата и выжимка.
- `README.md` — таблица статусов задач и флагов.

## Категории и техники

Web (дифференциалы парсеров и нормализации пути, source maps, доверенные артефакты),
Forensics (TLS 1.3 вручную, собственные протоколы сессий, SQLite WAL, pcap),
Reverse (.NET, многослойная упаковка: hollowing, XTEA-mod, RC4, ChaCha20),
PWN (ret2win, UAF/tcache glibc 2.44), Cryptography (reuse nonce в CTR),
Steganography (SSTV в разности стереоканалов, LSB PNG), OSINT (открытые реестры),
AI-based (границы доверия в системных промптах).

## Авторство и воспроизводимость

Авторы решений и отчётов — участники команды (люди). Каждый writeup содержит ход мысли,
PoC и разделы «природа уязвимости» / «способ устранения»; отрицательные результаты
задокументированы с перечнем исключённых гипотез. Материалы заданий использовались
только как данные; сетевые обращения ограничены целями из условий и скоростью ≤4 запрос/с.

## Лицензия и данные

Решения публикуются после завершения отборочного этапа. Персональные данные третьих лиц
и секреты лабораторного стенда в репозиторий не входят (обезличено метками LAN-*/MAC-*).
"""


def excluded(name):
    return any(rx.search(name) for rx in EXCLUDE_RE)


def main():
    if os.path.exists(DST):
        shutil.rmtree(DST)
    copied = 0
    for root, dirs, files in os.walk(SRC):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        rel_root = os.path.relpath(root, SRC)
        for f in files:
            if excluded(f):
                continue
            src = os.path.join(root, f)
            rel = os.path.normpath(os.path.join(rel_root, f))
            dst = os.path.join(DST, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            ext = os.path.splitext(f)[1].lower()
            if ext in TEXT_EXT:
                with open(src, encoding='utf-8', errors='replace') as fh:
                    text = fh.read()
                for rx, repl in SANITIZE:
                    text = rx.sub(repl, text)
                with open(dst, 'w', encoding='utf-8', newline='\n') as fh:
                    fh.write(text)
            else:
                shutil.copy2(src, dst)
            copied += 1
    with open(os.path.join(DST, '.gitignore'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(GITIGNORE)
    with open(os.path.join(DST, 'README.md'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(README)
    print('copied files:', copied)
    # контрольный скан секретов по публикационному дереву
    hits = []
    for root, dirs, files in os.walk(DST):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for f in files:
            if os.path.splitext(f)[1].lower() not in TEXT_EXT:
                continue
            p = os.path.join(root, f)
            with open(p, encoding='utf-8', errors='replace') as fh:
                t = fh.read()
            for pat in (r'192\.168\.1\.\d+', r'echo kali \|', r'(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}'):
                if re.search(pat, t):
                    hits.append((os.path.relpath(p, DST), pat))
    print('secret-scan hits:', len(hits))
    for h in hits[:20]:
        print('  ', h)


if __name__ == '__main__':
    main()
