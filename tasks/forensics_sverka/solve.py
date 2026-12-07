#!/usr/bin/env python3
"""Forensics «Сверка пройдена» (forza_medium.zip) — воспроизводимый разбор.

Цепочка:
  1. распаковка, сверка SHA256SUMS, проверка Ed25519-подписи пакета;
  2. восстановление всех состояний справочника из SQLite WAL (кадры по коммит-меткам,
     плюс кадры после последней метки = незакоммиченная транзакция);
  3. сопоставление состояний с поколениями из sync.jsonl и с моментом первого чтения
     транзакции воркера, которая готовила сегмент с PAY-0005 (WAL-режим: снимок
     читателя фиксируется на первом чтении);
  4. распаковка gzip-записей transport_cache и поиск маркера сверки.

Запуск:  python3 solve.py forza_medium.zip
"""

import gzip
import json
import os
import re
import sqlite3
import struct
import subprocess
import sys
import tempfile
import zipfile

FLAG_RE = re.compile(rb'CTF365\{[^}]{1,200}\}')
TARGET_PAYMENT = 'PAY-0005'
TARGET_KEY = 'beneficiary/P12/vendor-0002'   # participant_id + beneficiary_ref из подписанного пакета


# ---------- 1. распаковка и целостность ----------

def unpack(zip_path, work):
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        z.extractall(work)
    print('[1] распаковано файлов: %d -> %s' % (len(names), work))


def verify_sums(work):
    out = subprocess.run(['sha256sum', '-c', 'SHA256SUMS'], cwd=work,
                         capture_output=True, text=True)
    ok = sum(1 for l in out.stdout.splitlines() if l.endswith(': OK'))
    bad = [l for l in out.stdout.splitlines() if 'FAILED' in l]
    warn = [l for l in (out.stdout + out.stderr).splitlines() if 'WARNING' in l or 'No such file' in l]
    print('[2] сверка SHA256SUMS: OK=%d, FAILED=%s, предупреждения=%s'
          % (ok, bad or 'нет', warn or 'нет'))


def verify_signature(work):
    d = os.path.join(work, 'rootfs/var/lib/settlement-adapter')
    pub = os.path.join(work, 'rootfs/etc/settlement-adapter/sender.pub.pem')
    r = subprocess.run(['openssl', 'pkey', '-pubin', '-in', pub, '-pubout'], capture_output=True)
    key = os.path.join(work, 'pub.pem')
    open(key, 'wb').write(r.stdout)
    r = subprocess.run(['openssl', 'pkeyutl', '-verify', '-pubin', '-inkey', key, '-rawin',
                        '-in', os.path.join(d, 'inbox/CLR-20261009-C7.json'),
                        '-sigfile', os.path.join(d, 'inbox/CLR-20261009-C7.sig')],
                       capture_output=True, text=True)
    print('[3] подпись пакета (Ed25519, signed_representation=inbox-file-bytes): %s'
          % (r.stdout.strip() or r.stderr.strip()))
    return r.returncode == 0


# ---------- 2. состояния справочника из WAL ----------

def wal_snapshots(db_path, outdir):
    main = bytearray(open(db_path, 'rb').read())
    wal = open(db_path + '-wal', 'rb').read()
    pgsz = struct.unpack('>I', wal[8:12])[0]
    hdr, fr = 32, 24
    n = (len(wal) - hdr) // (pgsz + fr)
    cur = bytearray(main)
    snaps = []
    open(os.path.join(outdir, 's0.db'), 'wb').write(bytes(main))
    snaps.append(('s0', 'main без WAL (последний чекпоинт)'))
    txn = 0
    for i in range(n):
        off = hdr + i * (pgsz + fr)
        pg, ntr = struct.unpack('>2I', wal[off:off + 8])
        data = wal[off + fr: off + fr + pgsz]
        if pg * pgsz > len(cur):
            cur += bytearray(pg * pgsz - len(cur))
        cur[(pg - 1) * pgsz:(pg - 1) * pgsz + pgsz] = data
        if ntr:
            txn += 1
            name = 's%d' % txn
            open(os.path.join(outdir, name + '.db'), 'wb').write(bytes(cur[:ntr * pgsz]))
            snaps.append((name, 'кадры 0..%d, коммит #%d' % (i, txn)))
    name = 's%d' % (txn + 1)
    open(os.path.join(outdir, name + '.db'), 'wb').write(bytes(cur))
    snaps.append((name, 'все %d кадров, включая после последнего коммита (незакоммиченная)' % n))
    print('[4] WAL: page_size=%d, кадров=%d, коммит-меток=%d -> состояний=%d'
          % (pgsz, n, txn, len(snaps)))
    return [s[0] for s in snaps]


def state_info(outdir, snap):
    con = sqlite3.connect(os.path.join(outdir, snap + '.db'))
    gen, cursor, mono = con.execute(
        'select generation, source_cursor, applied_mono_ns from cache_meta').fetchone()
    row = con.execute('select iban, source_revision, enabled from beneficiary_route '
                      'where participant_id=? and beneficiary_ref=?',
                      ('P12', 'vendor-0002')).fetchone()
    blob = con.execute('select payload from transport_cache where cache_key=?',
                       (TARGET_KEY,)).fetchone()
    con.close()
    rec = None
    if blob:
        p = blob[0]
        rec = json.loads((gzip.decompress(p) if p[:3] == b'\x1f\x8b\x08' else p).decode('utf-8'))
    return {'snap': snap, 'generation': gen, 'cursor': cursor.decode() if isinstance(cursor, bytes) else cursor,
            'applied_mono_ns': mono, 'route_iban': row[0], 'route_rev': row[1],
            'record_iban': rec and rec.get('iban'), 'review': rec and rec.get('review')}


# ---------- 3. что видела транзакция, готовившая PAY-0005 ----------

def jsonl(path):
    with open(path, encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]


def correlate(work, states):
    sync = jsonl(os.path.join(work, 'rootfs/var/log/settlement-adapter/sync.jsonl'))
    worker = jsonl(os.path.join(work, 'rootfs/var/log/settlement-adapter/worker.jsonl'))
    commits = {e['generation']: e['mono_ns'] for e in sync if e['event'] == 'sync.apply.commit'}
    begins = {(e['pid'], e['tx_no']): e['mono_ns'] for e in worker if e['event'] == 'db.tx.begin'}
    first_read = {}
    for e in worker:
        if e['event'] == 'db.read.done':
            k = (e['pid'], e['tx_no'])
            first_read.setdefault(k, e['mono_ns'])
    seg = next(e for e in worker if e['event'] == 'segment.prepared'
               and TARGET_PAYMENT in e['payment_ids'])
    key = (seg['pid'], seg['tx_no'])
    snap_ns = first_read.get(key, begins.get(key))
    live = max([g for g, m in commits.items() if m <= snap_ns], default=None)
    print('[5] сегмент %s готовился в транзакции pid=%s tx=%s' % (seg['segment'], seg['pid'], seg['tx_no']))
    print('    начало транзакции : %s' % _ms(begins.get(key)))
    print('    первое чтение     : %s  (WAL: снимок читателя фиксируется здесь)' % _ms(snap_ns))
    print('    ожидание бюджета  : %s' % _wait_span(worker, key))
    print('    segment.prepared  : %s, отправка: %s' % (_ms(seg['mono_ns']),
          _ms(next(e['mono_ns'] for e in worker if e['event'] == 'delivery.send'
                 and e['delivery_id'] == seg['delivery_id']))))
    print('    поколение, актуальное на момент первого чтения: gen=%s' % live)
    print('    поколение, актуальное на момент freeze: gen=%s' % max(commits))
    for st in states:
        mark = ' <== снимок транзакции' if st['generation'] == live else ''
        print('    %s gen=%-4s строка_БД=%s запись_кэша=%s %s%s'
              % (st['snap'], st['generation'], st['route_iban'], st['record_iban'],
                 'СОВПАДАЮТ' if st['route_iban'] == st['record_iban'] else 'РАСХОЖДЕНИЕ', mark))
    return live, states


def _wait_span(worker, key):
    w = [e for e in worker if e.get('pid') == key[0] and e.get('tx_no') == key[1]
         and e['event'] in ('work.wait', 'work.resume')]
    return ' -> '.join('%s %s' % (_ms(e['mono_ns']), e['event'].split('.')[1]) for e in w) or 'нет'


def _ms(mono_ns):
    return 'mono=%.3f с' % (mono_ns / 1e9) if mono_ns else '-'


# ---------- 4. поиск маркера сверки ----------

def sweep(outdir, snaps):
    print('[6] поиск CTF365{...} по распакованным gzip-записям кэша во всех состояниях')
    hits = []
    for snap in snaps:
        con = sqlite3.connect(os.path.join(outdir, snap + '.db'))
        for key, payload in con.execute('select cache_key, payload from transport_cache'):
            body = gzip.decompress(payload) if payload[:3] == b'\x1f\x8b\x08' else payload
            for m in FLAG_RE.findall(body):
                k = key.decode() if isinstance(key, bytes) else key
                hits.append((snap, k, m.decode()))
        con.close()
    uniq = sorted(set(h[2] for h in hits))
    for snap, key, flag in sorted(set(hits)):
        print('    %s  %s -> %s' % (snap, key, flag))
    print('    всего совпадений %d, уникальных флагов %d' % (len(hits), len(uniq)))
    return uniq


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else 'forza_medium.zip'
    work = tempfile.mkdtemp(prefix='forza_')
    outdir = os.path.join(work, 'snap')
    os.makedirs(outdir)
    print('исходник: %s' % src)
    unpack(src, work)
    verify_sums(work)
    verify_signature(work)
    d = os.path.join(work, 'rootfs/var/lib/settlement-adapter/directory.db')
    snaps = wal_snapshots(d, outdir)
    states = [state_info(outdir, s) for s in snaps]
    correlate(work, states)
    flags = sweep(outdir, snaps)
    print()
    print('[7] ФЛАГ: %s' % (flags[0] if len(flags) == 1 else flags))
    print('    рабочие файлы: %s' % work)


if __name__ == '__main__':
    main()
