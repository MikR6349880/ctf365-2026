#!/usr/bin/env python3
"""CTF365 — crypto/izi: AES-256-CTR с повторным nonce (keystream reuse) + known plaintext.

Зацепки из capture.json:
  cipher = AES-256-CTR, frame_bytes = 256, четыре записи (heartbeat/settlement/
  reconciliation/receipt), у всех ОДИН nonce c5adaff4723689ea, один counter_start = 1
  и один key_id RC-1042/relay-02.  =>  поток выделения (keystream) одинаков для всех
  четырёх фреймов; это ровно та слабость, которая описана в ctf-crypto (п. 4, CTR/GCM).

Дополнительно выдан образец открытого текста канала heartbeat (samples/heartbeat.json).

Схема:
  ks = C_heartbeat XOR P_heartbeat                       (восстановление keystream)
  M_i = C_i XOR ks                                       (расшифровка остальных каналов)

Никакого подбора ключа не требуется: ключ AES так и остаётся неизвестным.
Запуск: /home/kali/ctf-venv/bin/python solve.py   (или любой python3 с pycryptodome)
"""
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
cap = json.loads((BASE / "capture.json").read_text(encoding="utf-8"))
sample = json.loads((BASE / "samples" / "heartbeat.json").read_text(encoding="utf-8"))

frame = cap["frame_bytes"]
recs = cap["records"]
hx = lambda v: bytes.fromhex(v)
xor = lambda a, b: bytes(x ^ y for x, y in zip(a, b))


def pkcs7(data: bytes, size: int) -> bytes:
    pad = size - len(data)
    return data + bytes([pad]) * pad


# 1) Проверка уязвимости: nonce/счётчик/ключ у всех записей совпадают.
assert len({r["nonce"] for r in recs}) == 1, "nonce различаются — схема другая"
assert len({r["counter_start"] for r in recs}) == 1
assert len({r["key_id"] for r in recs}) == 1
assert all(len(hx(r["ciphertext"])) == frame for r in recs)
print(f"[+] повтор nonce {recs[0]['nonce']} и counter_start {recs[0]['counter_start']} "
      f"во всех {len(recs)} записях -> один keystream на все фреймы")

# 2) Известный открытый текст: heartbeat-образец, ровно в том виде, в каком он лежит
#    в архиве (отступ 2, ensure_ascii=False), дополненный PKCS#7 до frame_bytes.
p1 = json.dumps(sample, ensure_ascii=False, indent=2).encode("utf-8")
known = pkcs7(p1, frame)
assert len(known) == frame
print(f"[+] известный открытый текст: {len(p1)} Б + паддинг {frame - len(p1)} Б = {frame} Б")

# 3) Восстановление keystream и расшифровка остальных каналов.
ks = xor(hx(recs[0]["ciphertext"]), known)
plain = {}
for r in recs:
    block = xor(hx(r["ciphertext"]), ks)
    # каналы дополнены пробелами до 255 Б, затем байт 0x32 и 23 байта 0x18;
    # для флага это не важно — режем не-JSON хвост
    text = block.decode("utf-8", "replace")
    start, end = text.find("{"), text.rfind("}") + 1
    plain[r["channel"]] = text[start:end]
    print(f"\n=== seq {r['seq']} / канал {r['channel']} ===\n{plain[r['channel']]}")

(BASE / "decrypted.json").write_text(
    json.dumps(plain, ensure_ascii=False, indent=2), encoding="utf-8")

flags = []
for ch, txt in plain.items():
    flags += [(ch, m) for m in re.findall(r"CTF365\{[^}]{1,200}\}", txt)]

print("\n[+] совпадения со строгим регэкспом CTF365\\{...\\}:")
for ch, f in flags:
    print(f"    канал {ch}: {f}")
assert len(flags) == 1, f"ожидался ровно один флаг, получено {flags}"
print("\nFLAG:", flags[0][1])
