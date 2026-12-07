#!/usr/bin/env python3
"""
Задача «Квитанция» (Stego, Лёгкий) — полное решение.

Суть носителя: подрядчик выдал два экземпляра одной квитанции (для банка и для расчётного
центра). Реквизиты, суммы, номера и даже «контрольная отметка» как картинка выглядят
одинаково, но отметки нарисованы ПСЕВДОСЛУЧАЙНЫМ шумом, а флаг спрятан в их РАЗЛИЧИИ:
модули, где два экземпляра расходятся, складываются в читаемую надпись.
По отдельности ни один файл ответа не содержит — это классическая «визуальная криптография»
в два слоя.

Что делает скрипт:
  1. дешёвый проход (strings -a / strings -el, grep по регэкспу флага) — фиксруем, что
     открытого текста и дописанных контейнеров нет;
  2. pngcheck / обход чанков — проверяем, что данные не спрятаны в служебных чанках;
  3. zbarimg и zxing-cpp — проверяем гипотезу «это настоящий штрихкод/DataMatrix»;
  4. строим попиксельную разницу, находим области различий;
  5. рендерим маску различий и читаем флаг (при наличии tesseract — подтверждаем OCR).

Запуск:  python3 solve.py [каталог с bank_copy.png и clearing_copy.png]
"""
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

FLAG_RE = re.compile(rb'CTF365\{[^}]{1,200}\}')
DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
A_PATH = os.path.join(DIR, 'bank_copy.png')
B_PATH = os.path.join(DIR, 'clearing_copy.png')


def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


def cheap_pass():
    print('=== 1. дешёвый проход (до всякого LSB и масок) ===')
    for p in (A_PATH, B_PATH):
        print('  %s: strings -a -> %s' % (
            os.path.basename(p),
            sh("strings -a -n 6 '%s' | grep -aoE 'CTF365\\{[^}]{1,200}\\}' | head -1" % p) or 'нет'))
        print('  %s: strings -el -> %s' % (
            os.path.basename(p),
            sh("strings -el '%s' | grep -aoE 'CTF365\\{[^}]{1,200}\\}' | head -1" % p) or 'нет'))


def chunk_check():
    print('\n=== 2. чанки PNG (служебные данные, дописанное после IEND) ===')
    for p in (A_PATH, B_PATH):
        out = sh("pngcheck -v '%s' 2>/dev/null | grep -aE 'chunk|errors'" % p)
        print('  %s:' % os.path.basename(p))
        for line in out.splitlines():
            print('     %s' % line.strip())


def barcode_check():
    print('\n=== 3. гипотеза «это штрихкод» — штатными декодерами ===')
    for p in (A_PATH, B_PATH):
        r = sh("zbarimg -q --raw '%s' 2>&1 | head -2" % p)
        print('  zbarimg %s -> %s' % (os.path.basename(p), r or 'ничего (0 символов)'))
    try:
        import zxingcpp
        for p in (A_PATH, B_PATH):
            res = zxingcpp.read_barcodes(Image.open(p))
            print('  zxing-cpp %s -> %s' % (os.path.basename(p),
                                            [r.text for r in res] or 'ничего'))
    except ImportError:
        print('  zxing-cpp недоступен в этом окружении')


def find_bands():
    print('\n=== 4. попиксельная разница ===')
    a = np.asarray(Image.open(A_PATH).convert('L'), dtype=np.uint8)
    b = np.asarray(Image.open(B_PATH).convert('L'), dtype=np.uint8)
    print('  размеры: %s vs %s' % (a.shape, b.shape))
    d = (a != b)
    print('  различных пикселей всего: %d (%.2f%%)' % (d.sum(), 100.0 * d.mean()))
    rows = np.nonzero(d.any(axis=1))[0]
    bands, start, prev = [], rows[0], rows[0]
    for r in rows[1:]:
        if r > prev + 5:
            bands.append((start, prev))
            start = r
        prev = r
    bands.append((start, prev))
    for y0, y1 in bands:
        xs = np.nonzero(d[y0:y1 + 1].any(axis=0))[0]
        print('  полоса y %4d..%4d, x %4d..%4d, пикселей %d' % (y0, y1, xs.min(), xs.max(),
                                                                int(d[y0:y1 + 1].sum())))
    return d, bands


def render_mask(d, bands, out='diff_mask.png'):
    print('\n=== 5. маска различий ===')
    big = max(bands, key=lambda b: int(d[b[0]:b[1] + 1].sum()))
    y0, y1 = big
    xs = np.nonzero(d[y0:y1 + 1].any(axis=0))[0]
    # поле обязательно: без него OCR съедает крайние знаки (проверено: без поля читает
    # «tw8_c0pl3s», с полем — правильное «tw0_c0p13s»)
    PAD_Y, PAD_X = 8, 12
    y0 = max(0, y0 - PAD_Y)
    y1 = min(d.shape[0] - 1, y1 + PAD_Y)
    x0 = max(0, int(xs.min()) - PAD_X)
    x1 = min(d.shape[1] - 1, int(xs.max()) + PAD_X)
    m = d[y0:y1 + 1, x0:x1 + 1].astype(np.uint8)
    im = Image.fromarray((1 - m) * 255)
    im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
    im.save(out)
    print('  сохранена %s (область y %d..%d, x %d..%d, с полем %d/%d)'
          % (out, y0, y1, x0, x1, PAD_Y, PAD_X))
    return out


def read_flag(mask_path):
    print('\n=== 6. чтение флага ===')
    wl = 'CTF365{}abcdefghijklmnopqrstuvwxyz0123456789_'
    best = None
    for psm in (8, 13, 7, 6):
        r = subprocess.run(['tesseract', mask_path, '-', '--psm', str(psm),
                            '-c', 'tessedit_char_whitelist=' + wl],
                           capture_output=True, text=True)
        txt = r.stdout.strip().replace('\n', ' ')
        m = re.search(r'CTF365\{[^}\s]{1,200}\}', txt)
        print('  tesseract psm=%-3s -> %r' % (psm, txt[:80]))
        if m and (best is None or len(m.group(0)) > len(best)):
            best = m.group(0)
    if best:
        print('\n[+] ФЛАГ (OCR): %s' % best)
    else:
        print('\n[-] OCR не дал флага — маску надо читать глазами (приложен файл)')
    return best


def main():
    cheap_pass()
    chunk_check()
    barcode_check()
    d, bands = find_bands()
    mask = render_mask(d, bands)
    flag = read_flag(mask)
    return 0 if flag else 1


if __name__ == '__main__':
    sys.exit(main())
