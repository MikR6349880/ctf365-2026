#!/usr/bin/env python3
r"""
Задача «Агент мониторинга GoodBank» (Reverse, Средний) — полное решение.

Цепочка, которую снимает этот скрипт (каждый шаг проверен на выданном файле):

  0. GoodBank_Monitor.exe — PE32+ x64, MSVC LTCG, самоподписанный сертификат
     «GoodBank Financial Technologies CJSC / Cyber Defense Operations», манифест
     GoodBank.Corporate.EndpointMonitor 2.4.1.108. Конфигурация в .rdata под XOR 0x5A:
     HKCU\Software\GoodBank\UpdateKey (16 байт), целевой процесс svchost.exe,
     ключ второго слоя GoodBank_RC4_Key.
  1. FUN_140001490 копирует 4096-байтный шаблон из .data (VA 0x14001da30), вшивает
     ключ в immediates стаба (смещения 0x12/0x20/0x29/0x30) и инжектирует в svchost.exe
     (VirtualAllocEx -> WriteProcessMemory -> CreateRemoteThread).
  2. Слой 1 — XTEA, но НЕ канонический: индекс ключа в первой половине раунда
     (sum >> 11) & 3, а во второй — sum & 3. Регион [0x200, 0x1000), блоки 8 байт LE.
  3. Слой 2 — RC4 с ключом «GoodBank_RC4_Key» по 0xc00 байт со смещения 0x200.
  4. Слой 3 — имплант: K32EnumProcesses + OpenProcess + K32GetModuleBaseNameA, имя
     приводится к нижнему регистру, считается MD5 имени и сравнивается с 16 байтами
     из пары movabs. Это MD5("ibank2.exe") = b93157ce490f0e3ee0b3bf94e33f3ff9 —
     цель перехвата: клиент «АйБанк» (отсюда эталон MD5 в условии).
  5. При совпадении имплант тем же RC4, ключом-именем процесса («ibank2.exe»),
     расшифровывает 37-байтный буфер из пяти movabs — ответ задачи.

Запуск:  python3 solve.py [путь_к_GoodBank_Monitor.exe]
Зависимости: pefile, capstone (обе — в Kali).
"""
import hashlib
import re
import struct
import sys

import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

EXE = sys.argv[1] if len(sys.argv) > 1 else 'GoodBank_Monitor.exe'
BLOB_VA = 0x14001DA30
REG_CONF = ((0x140019c30, 17, 'ключ реестра'), (0x140019c20, 9, 'имя значения'),
            (0x140019c10, 11, 'целевой процесс'), (0x140019c00, 16, 'ключ второго слоя'))
KEY_DWORDS = [0x11223344, 0x55667788, 0x99AABBCC, 0xDDEEFF00]
XTEA_SLOTS = (0x12, 0x20, 0x29, 0x30)
MASK = 0xFFFFFFFF
DELTA = 0x9E3779B9
SUM0 = 0xC6EF3720
BLOCKS = 0x1C0
ENC_OFF = 0x200
RC4_OFF = 0x200
RC4_LEN = 0xC00
TARGET = 'ibank2.exe'
FLAG_RE = rb'CTF365\{[^}]{1,200}\}'


def va_to_off(pe, va):
    for s in pe.sections:
        base = s.VirtualAddress + pe.OPTIONAL_HEADER.ImageBase
        if base <= va < base + max(s.Misc_VirtualSize, s.SizeOfRawData):
            return s.PointerToRawData + (va - base), s.Name.rstrip(b'\0').decode()
    raise ValueError('VA %#x не найден' % va)


def xor5a(pe, raw, va, length):
    off, _ = va_to_off(pe, va)
    return bytes(b ^ 0x5A for b in raw[off:off + length]).decode('latin-1')


def xtea_decrypt(v0, v1, key):
    """Копия цикла из стаба 0x68..0xd6, включая нестандартный индекс ключа во второй половине."""
    s = SUM0
    for _ in range(32):
        v1 = (v1 - (((((v0 << 4) & MASK) ^ (v0 >> 5)) + v0) ^ ((key[(s >> 11) & 3] + s) & MASK))) & MASK
        s = (s - DELTA) & MASK
        v0 = (v0 - (((((v1 << 4) & MASK) ^ (v1 >> 5)) + v1) ^ ((key[s & 3] + s) & MASK))) & MASK
    return v0, v1


def rc4(key, data):
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 0xFF
        S[i], S[j] = S[j], S[i]
    out = bytearray()
    i = j = 0
    for b in data:
        i = (i + 1) & 0xFF
        j = (j + S[i]) & 0xFF
        S[i], S[j] = S[j], S[i]
        out.append(b ^ S[(S[i] + S[j]) & 0xFF])
    return bytes(out)


def extract_secret_buffer(code):
    """
    Из кода импланта берём все (disp, imm64) пары вида «movabs rax, imm; mov [rsp+disp], rax».
    Эти qword-ы лежат на стеке подряд: первые — 37-байтный RC4-шифртекст, следом —
    16-байтный digest имени цели. Digest ищем по значению (MD5 имени), остальное — секрет.
    """
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    pend = None
    chunks = {}
    for ins in md.disasm(code, 0):
        if ins.mnemonic == 'movabs':
            m = re.match(r'rax, (0x[0-9a-f]+)$', ins.op_str)
            if m:
                pend = int(m.group(1), 16)
            continue
        if ins.mnemonic == 'mov' and pend is not None:
            m = re.match(r'qword ptr \[rsp \+ (0x[0-9a-f]+)\], rax$', ins.op_str)
            if m:
                chunks[int(m.group(1), 16)] = pend
                pend = None
    if not chunks:
        return None, None, None
    keys = sorted(chunks)
    packed = b''.join(struct.pack('<Q', chunks[k]) for k in keys)
    span = (keys[0], keys[-1] + 8)
    digest = hashlib.md5(TARGET.encode()).digest()
    pos = packed.find(digest)
    if pos < 0:
        return packed.rstrip(b'\0'), span, None
    secret = packed[:pos].rstrip(b'\0')
    return secret, span, digest


def main():
    raw = open(EXE, 'rb').read()
    pe = pefile.PE(EXE)
    print('[*] %s: %d байт, MD5 %s' % (EXE, len(raw), hashlib.md5(raw).hexdigest()))

    print('\n[1] конфигурация (.rdata, XOR 0x5A):')
    conf = {}
    for va, ln, label in REG_CONF:
        conf[label] = xor5a(pe, raw, va, ln)
        print('    %-18s = %r' % (label, conf[label]))

    off, sec = va_to_off(pe, BLOB_VA)
    blob = bytearray(raw[off:off + 0x1000])
    print('\n[2] шаблон: VA %#x -> файл %#x (секция %s), %d байт' % (BLOB_VA, off, sec, len(blob)))
    print('    immediates в слотах ключа: %s' %
          ', '.join('%#04x=%#010x' % (k, struct.unpack_from('<I', blob, k)[0]) for k in XTEA_SLOTS))

    enc = bytes(blob[ENC_OFF:ENC_OFF + BLOCKS * 8])
    layer1 = bytearray()
    for i in range(0, len(enc), 8):
        v0, v1 = struct.unpack_from('<II', enc, i)
        layer1 += struct.pack('<II', *xtea_decrypt(v0, v1, KEY_DWORDS))
    layer1 = bytes(layer1)
    # Признак правильного слоя 1: начало кода (mov [rsp+8],rbx; push rbp; mov rbp,rsp; sub rsp,0x30).
    # Строка «GoodBank_RC4_Key» непрерывного вхождения не имеет — код набирает её посимвольно.
    looks_like_code = layer1[:8] == bytes.fromhex('48895c240855488b')
    print('\n[3] слой 1 (XTEA): %d байт, начало %s' % (len(layer1), layer1[:16].hex()))
    print('    слой 1 начинается с ожидаемого пролога: %s' % looks_like_code)
    if not looks_like_code:
        print('    ! слой 1 не похож на ожидаемый код — дальнейшее неверно')
        return 1

    layer2 = rc4(b'GoodBank_RC4_Key', layer1[RC4_OFF:RC4_OFF + RC4_LEN])
    print('[4] слой 2 (RC4, ключ GoodBank_RC4_Key): %d байт, начало %s' % (len(layer2), layer2[:16].hex()))

    print('\n[5] цель по MD5 имени процесса:')
    print('    MD5(%r) = %s' % (TARGET, hashlib.md5(TARGET.encode()).hexdigest()))
    print('    эталон из условия            = b93157ce490f0e3ee0b3bf94e33f3ff9')

    secret, span, digest = extract_secret_buffer(layer2)
    if not secret:
        print('    ! буферы не извлечены')
        return 1
    print('    digest цели найден в коде (%s): %s' %
          ('да' if digest else 'нет', hashlib.md5(TARGET.encode()).hexdigest()))
    print('    извлечено из стековых слотов %#x..%#x: секрет %d байт, шифртекст %s' %
          (span[0], span[1], len(secret), secret.hex()))
    plain = rc4(TARGET.encode(), secret)
    printable = re.match(rb'[\x20-\x7e]+', plain)
    print('[6] слой 3 (RC4, ключ=%r): %r' % (TARGET, printable.group(0) if printable else plain))
    m = re.search(FLAG_RE, plain)
    if m:
        print('\n[+] ФЛАГ: %s' % m.group(0).decode())
        return 0
    print('\n[-] флаг не найден')
    return 1


if __name__ == '__main__':
    sys.exit(main())
