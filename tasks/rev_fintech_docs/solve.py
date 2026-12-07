#!/usr/bin/env python3
"""CTF365 — rev/fintech_docs: извлечение флага из UraloBank.dll (статически, без запуска бинаря).

Что происходит в задаче:
  task_fintech_docs.zip -> "Документы УралоБанк о Финтехе.zip" (пароль top_secret_and_not_infected)
  -> "УралоБанк о Финт<U+202E> xcod.exe" = .NET 8 apphost, внутри которого по смещению 413696
     лежит managed-сборка UraloBank.dll.

Логика сборки (восстановлена декомпиляцией ilspycmd 7.2.1 + чтением IL):
  1) Program..ctor: _0xAA1 и _0xBB2 (по 16 байт) склеиваются в _0xCC_k — это AES-256 ключ.
  2) <Main>d__4.MoveNext: GET https://codeby.net/members/zerros.210797/ с заголовками
     User-Agent и Accept; по регэкспу "R2GUL@RBYT2S###([0-9a-fA-F]+)###R2GUL@RBYT2S" берётся hex,
     Convert.FromHexString, первые 16 байт = IV, остаток = шифротекст;
     Program._0xDF шифротекст AES-256-CBC/PKCS7 ключом _0xCC_k и IV.
  3) Расшифрованные байты передаются в _0x7F2A._0x9C как IL для DynamicMethod
     (DynamicILInfo.SetCode), которой подаются ещё два аргумента: 35-байтный статический массив
     A930F06C... и байт 65 (0x41). То есть печатает результат динамический метод, а не код сборки.

Ключ к флагу: сам флаг — этот 35-байтный массив, закодированный простым XOR с ключом 0x41.
Сетевой путь и AES — обёртка, без них флаг восстанавливается полностью офлайн.
"""
import re

# байты поля A930F06C2884767C13C9A67D8C9D6420155B86B1F420FD1E55B3CF38B5A589CA
# (.data cil I_00003B20 из <PrivateImplementationDetails>) и ключ из IL_0167: ldc.i4.s 65
BLOB = '0215077277743a072d01261e042f223318313504251e367035291e253371313124133c'
XOR_KEY = 65

flag_bytes = bytes(b ^ XOR_KEY for b in bytes.fromhex(BLOB))
text = flag_bytes.decode('ascii')
print("35-байтный блок XOR 0x41 ->", text)

flags = re.findall(r'CTF365\{[^}]{1,200}\}', text)
assert len(flags) == 1, f"ожидался ровно один флаг по регэкспу, получено: {flags}"
print("FLAG:", flags[0])
