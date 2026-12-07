# Матрица инструментов Kali по категориям CTF365

Проверено 21.11.2026 командой `command -v` и фактическим запуском, а не списком пакетов. Актуальный снапшот: `full-tools-2026-11-21`.

| Категория | Инструмент | Статус | Как зовётся команда |
|---|---|---|---|
| Web | sqlmap, ffuf, nuclei, hydra, nmap, curl | есть | — |
| Web | Burp Suite | GUI | человек, консоль VM |
| Reverse | radare2 | есть | `r2` |
| Reverse | Ghidra | есть | `ghidra` (не `ghidraRun`), GUI |
| Reverse | gdb | есть | — |
| Reverse | objdump | есть | — |
| PWN | pwntools | есть | `pwn`; checksec = `pwn checksec` |
| PWN | ROPgadget | есть | pipx |
| Forensics | tshark, tcpdump | есть | — |
| Forensics | Wireshark | GUI | человек |
| Forensics | volatility3 | есть | **`vol` и `volshell`**, не `volatility3` |
| Forensics | chainsaw (evtx) | есть | — |
| Forensics | foremost, photorec, binwalk | есть | — |
| Stego | exiftool, steghide, stegseek, zsteg | есть | zsteg — `gem install zsteg` |
| Stego | **outguess** | **НЕТ** | в apt отсутствует; только сборка из исходников |
| Stego | stegsolve | GUI | jar, человек |
| Crypto | sympy | есть | 1.14.0 |
| Crypto | SageMath | есть | 10.10 |
| Crypto | openssl | есть | — |
| OSINT | sherlock, maigret, holehe, theHarvester, subfinder, jq | есть | см. `osint-env.md` |
| AI-based | методика, не пакеты | — | — |

## Ловушка с импортом Crypto

`python3-pycryptodome` из Kali импортируется как **`Cryptodome`**, а не `Crypto`. Пакета `python3-crypto` (дававшего пространство `Crypto`) в репозитории **нет**. Почти все готовые CTF-скрипты и разборы пишут:

```python
from Crypto.Cipher import AES
```

и в системном Python Kali это `ModuleNotFoundError`. Решение — отдельное venv, уже созданное в госте:

```bash
/home/kali/ctf-venv/bin/python solve.py
# внутри: from Crypto.Cipher import AES, import z3, import pwn — всё работает
```

Venv собран с `--system-site-packages`, поэтому видит системные `pwntools`/`sympy`, а сверху даёт `pycryptodome` (пространство `Crypto`) и `z3-solver`. Проверено импортом.

## Как запускать скрипты решений

- Crypto/PWN-скрипты — через `/home/kali/ctf-venv/bin/python`, иначе `Crypto` и `z3` не найдутся.
- Остальное — системный `python3` годится.
- Тяжёлые GUI (Ghidra, Burp, Wireshark, stegsolve, Sonic Visualiser) — только человек в консоли VM.

## Что доказано сквозными тестами (не только `--version`)

| Инструмент | Тест | Результат |
|---|---|---|
| steghide | встроить текст в JPEG 256x256 (plasma) и извлечь обратно | вернул `CTF365_roundtrip` |
| binwalk | PNG 64x64 с дописанным ZIP | нашёл `PNG image` + `Zip archive data` на смещении 300 |
| sherlock | прогон на выдуманном нике | 48 кандидатов (см. `osint-env.md`) |
| SageMath | `sage -c 'print(10**20+231)'` | `100000000000000000231` |
| ctf-venv | `from Crypto.Cipher import AES; import z3, pwn` | импортируются вместе |
| gdb | `--batch -ex 'file /bin/ls' -ex 'info proc'` | отработал в batch-режиме |
| poppler | `pdftotext` на двух PDF правил | текст извлечён, файлы в `docs/` |
| ssh/scp | передача файла туда-обратно | работает, ключевой вход |

Остальные проверены только запуском с версией (`radare2 6.0.5`, `sqlmap 1.10.10`, `ffuf 2.3.0`, `tshark 4.6.9`, `exiftool 13.55`, `chainsaw 2.17.1`, `vol 2.28.2`, `ROPgadget 7.7`, `nuclei`, `subfinder`, `stegseek`, `zsteg`, `foremost`, `hydra`, `nmap`) — на реальных артефактах задач их ещё не гоняли.

**Не проверено вообще:** Ghidra (установлен, GUI не запускался), Burp Suite и Wireshark (только человек в консоли VM), `vol` на реальном дампе памяти, `chainsaw` на реальном evtx, `stegsolve` (jar). **Не установлено:** `outguess` (нет в apt), `IDA` и `x64dbg` (проприетарная/Windows-утилита из списка навыков Reverse).

## Место на диске

После установки: 27G занято из 52G, свободно 22G. Основной прирост — SageMath (~тяжелейшая тысяча зависимостей) и Ghidra.
