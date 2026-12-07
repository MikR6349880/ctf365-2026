#!/usr/bin/env python3
"""
Задача «Тихий маршрут» (Forensics, Лёгкий) — полное решение.

Цепочка, которую восстанавливает скрипт:
  1. DNS: все внутренние сервисы клиринга (executor/policy/time/ocsp/metrics/ntp/crl/replay)
     резолвятся на один адрес 203.0.113.26 — признак подставного резолвера/прокси.
  2. HTTP POST /v1/clearing/batches/CLR-20261008-A3/execute содержит 12 поручений.
     Сверка с approved_registry.csv: суммы и approval_ref совпадают везде, а
     beneficiary_iban изменён ровно в одном — TRX-734208.
  3. Ответ 202 queued, затем статус held/operator_stop — платёж остановлен уже после
     отправки изменённых реквизитов.
  4. DNS-экфильтрация: имена вида <часть>-<долей>.<base32>.trx-<id>.snap.edge-diag.example.
     Части склеиваются по номеру, декодируются base32 (алфавит RFC4648 в нижнем регистре,
     padding не нужен — длины кратны 8) и дают JSON с incident_marker.

Запуск:  python3 solve.py [каталог с gateway_capture.pcap и approved_registry.csv]
Нужен tshark из PATH (Kali).
"""
import base64
import binascii
import csv
import json
import os
import re
import subprocess
import sys

DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
PCAP = os.path.join(DIR, 'gateway_capture.pcap')
REG = os.path.join(DIR, 'approved_registry.csv')
FLAG_RE = re.compile(r'CTF365\{[^}]{1,200}\}')


def fields(names, yfilter=None):
    cmd = ['tshark', '-r', PCAP, '-T', 'fields']
    for n in names:
        cmd += ['-e', n]
    if yfilter:
        cmd += ['-Y', yfilter]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    rows = []
    for line in out.splitlines():
        if line.strip():
            rows.append(line.split('\t'))
    return rows


def step_dns_redirect():
    print('=== 1. DNS: куда резолвятся сервисы клиринга ===')
    ips = {}
    for r in fields(['dns.qry.name', 'dns.a'], 'dns.flags.response==1'):
        name = r[0] if r else ''
        a = r[1] if len(r) > 1 else ''
        if a:
            ips.setdefault(a, set()).add(name)
    for ip, names in ips.items():
        print('  %-16s <- %s' % (ip, ', '.join(sorted(names))))
    return ips


def step_registry_diff():
    print('\n=== 2. сверка POST /execute с утверждённым реестром ===')
    body = None
    for r in fields(['http.request.method', 'http.file_data'], 'http.request.method=="POST"'):
        if len(r) > 1 and r[1]:
            body = binascii.unhexlify(r[1]).decode()
    post = json.loads(body)
    reg = {}
    with open(REG, newline='') as f:
        for row in csv.DictReader(f):
            reg[row['instruction_id']] = row
    print('  batch_id=%s, dispatch_mode=%s, инструкций: POST %d / реестр %d'
          % (post['batch_id'], post['dispatch_mode'], len(post['instructions']), len(reg)))
    diffs = []
    for ins in post['instructions']:
        iid = ins['instruction_id']
        r = reg.get(iid)
        if not r:
            diffs.append((iid, 'instruction_id', None, iid))
            continue
        pairs = [('amount_pln', r['amount_pln'], ins['amount_pln']),
                 ('beneficiary_iban', r['beneficiary_iban'], ins['destination_iban']),
                 ('approval_ref', r['approval_ref'], ins['approval_ref'])]
        for field, approved, sent in pairs:
            if str(approved) != str(sent):
                diffs.append((iid, field, approved, sent))
    for iid, field, approved, sent in diffs:
        print('  РАСХОЖДЕНИЕ %s / %s' % (iid, field))
        print('     утверждено: %s' % approved)
        print('     отправлено: %s' % sent)
    if not diffs:
        print('  расхождений нет')
    return diffs


def step_statuses():
    print('\n=== 3. статусы транзакции в HTTP-ответах ===')
    for r in fields(['frame.number', 'frame.time_relative', 'http.response.code', 'http.file_data'],
                    'http.response.code'):
        body = ''
        if len(r) > 3 and r[3]:
            body = binascii.unhexlify(r[3]).decode('utf-8', 'replace')
        print('  кадр %s t=%s HTTP %s %s' % (r[0], r[1], r[2], body))


def step_dns_exfil():
    print('\n=== 4. DNS-экфильтрация: сборка частей и base32 ===')
    parts = {}
    for r in fields(['dns.qry.name'], 'dns.flags.response==0'):
        n = r[0]
        m = re.match(r'^(\d{2})-(\d{2})\.([a-z2-7]+)\.(trx-\d+)\.snap', n, re.I)
        if m:
            idx, total, b32, trx = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4)
            parts.setdefault(trx, {})[idx] = (b32, total)
    flags = []
    for trx in sorted(parts):
        got = parts[trx]
        total = next(iter(got.values()))[1]
        missing = sorted(set(range(1, total + 1)) - set(got))
        blob = ''.join(got[i][0] for i in sorted(got))
        print('  %s: частей %d/%d%s, base32 %d симв' %
              (trx, len(got), total, (' (нет: %s)' % missing) if missing else '', len(blob)))
        if missing:
            print('     не хватает частей — декодирование невозможно')
            continue
        try:
            dec = base64.b32decode(blob.upper())
        except binascii.Error as e:
            print('     b32decode: %s' % e)
            continue
        print('     декод: %s' % dec.decode('utf-8', 'replace').strip())
        for f in FLAG_RE.findall(dec.decode('utf-8', 'replace')):
            print('     !!! ФЛАГ: %s' % f)
            flags.append(f)
    return flags


def main():
    step_dns_redirect()
    diffs = step_registry_diff()
    step_statuses()
    flags = step_dns_exfil()
    print('\n=== ИТОГ ===')
    print('  подменённых полей: %d' % len(diffs))
    print('  найденных флагов: %d' % len(flags))
    for f in flags:
        print('  ФЛАГ: %s' % f)
    return 0 if flags else 1


if __name__ == '__main__':
    sys.exit(main())
