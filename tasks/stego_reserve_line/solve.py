#!/usr/bin/env python3
"""Стеганография «Слева направо» (reserve_line.wav).

Скрытый кадр передан в противофазе стереоканалов: L = шум + s, R = шум - s.
Поэтому общий микс (L + R) даёт только шум, а полезный сигнал восстанавливается
вычитанием: s = (L - R) / 2. Получившаяся 8-битная дорожка — SSTV (Robot-подобный
режим, 150 мс на строку, синхронизация 1200 Гц, видео 1500-2300 Гц); её и собираем
в картинку.

Запуск: python3 solve.py [reserve_line.wav]
На выходе: hidden_track.wav, sstv_frame.pgm, sstv_flag.pgm + текстовые превью.
"""

import array
import sys
import wave
from bisect import bisect_left

RATE_EXPECT = 48000
SYNC_LO, SYNC_HI = 1140.0, 1260.0          # синхроимпульс 1200 Гц
BLACK, WHITE = 1500.0, 2300.0              # диапазон видео-тонов
LINE_MS = 150.0                            # длительность строки
VID_START, VID_END = 13.5, 110.5           # окно видеочасти строки, мс
PX = 320                                   # пикселей в строке
HYST = 16                                  # гистерезис подсчёта переходов


def read_stereo(path):
    with wave.open(path, 'rb') as w:
        assert w.getnchannels() == 2 and w.getsampwidth() == 2, 'нужен PCM 16-bit stereo'
        rate = w.getframerate()
        s = array.array('h')
        s.frombytes(w.readframes(w.getnframes()))
    return rate, s[0::2], s[1::2]


def hidden_track(L, R):
    """s = (L - R) / 2; по условию |L - R| <= 256, значит s умещается в int8."""
    d = [l - r for l, r in zip(L, R)]
    if max(abs(x) for x in d) > 256 or any(x % 2 for x in d):
        sys.exit('разность каналов не похожа на 8-битную нагрузку — перепроверьте файл')
    return [x // 2 for x in d]


def cycle_freqs(rate, s):
    """Частота каждого периода: 48000 / (число отсчётов между переходами вверх)."""
    pos, state = [], 0                      # 0 = ниже коридора, 1 = выше
    for i, v in enumerate(s):
        if state == 0 and v > HYST:
            state = 1
            pos.append(i)
        elif state == 1 and v < -HYST:
            state = 0
    f, span = [], []
    for a, b in zip(pos, pos[1:]):
        f.append(rate / (b - a))
        span.append((a, b))
    return f, span


def line_starts(rate, freqs, span):
    """Начала строк: подряд идущие периоды 1200 Гц длительностью >= 4 мс."""
    sync = [i for i, x in enumerate(freqs) if SYNC_LO <= x <= SYNC_HI]
    runs, cur = [], []
    for i in sync:
        if cur and i != cur[-1] + 1:
            runs.append(cur); cur = []
        cur.append(i)
    if cur:
        runs.append(cur)
    starts = [span[r[0]][0] for r in runs if span[r[-1]][1] - span[r[0]][0] >= 0.004 * rate]
    step = int(round(LINE_MS / 1000.0 * rate))
    return [a for a, b in zip(starts, starts[1:]) if 0.93 * step <= b - a <= 1.07 * step]


def decode(rate, s, starts):
    freqs, span = cycle_freqs(rate, s)
    mids = [(span[i][0] + span[i][1]) // 2 for i in range(len(span))]
    frame = []
    for st in starts:
        v0 = st + int(VID_START / 1000 * rate)
        v1 = st + int(VID_END / 1000 * rate)
        row = []
        for p in range(PX):
            a = v0 + (v1 - v0) * p // PX
            b = v0 + (v1 - v0) * (p + 1) // PX
            lo, hi = bisect_left(mids, a), bisect_left(mids, b)
            vals = sorted(freqs[lo:hi])
            if not vals:
                row.append(0)
                continue
            f = vals[len(vals) // 2]
            row.append(max(0, min(255, round((f - BLACK) / (WHITE - BLACK) * 255))))
        frame.append(row)
    return frame


def write_pgm(path, img):
    with open(path, 'wb') as f:
        f.write(b'P5\n%d %d\n255\n' % (len(img[0]), len(img)))
        f.write(bytearray(v for row in img for v in row))


def write_wav(path, rate, s):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        a = array.array('h', [max(-32768, min(32767, v * 128)) for v in s])
        w.writeframes(a.tobytes())


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else 'reserve_line.wav'
    rate, L, R = read_stereo(src)
    print('источник: %s, %d Гц, %d кадров, %.3f с' % (src, rate, len(L), len(L) / rate))
    s = hidden_track(L, R)
    print('скрытый трек: min %d max %d нулей %d (%.2f%%)'
          % (min(s), max(s), s.count(0), 100 * s.count(0) / len(s)))
    write_wav('hidden_track.wav', rate, s)

    freqs, span = cycle_freqs(rate, s)
    starts = line_starts(rate, freqs, span)
    print('строк SSTV (шаг %.0f мс): %d, передача кадра %.2f с'
          % (LINE_MS, len(starts), (starts[-1] - starts[0]) / rate))

    img = decode(rate, s, starts)
    write_pgm('sstv_frame.pgm', img)
    print('кадр: %dx%d -> sstv_frame.pgm (PNG: ffmpeg -i sstv_frame.pgm frame.png)'
          % (len(img[0]), len(img)))

    # Кадрирование по строке с кодом — визуальное: кадр открывают в просмотрщике.
    # Ниже — ориентир, чтобы не листать: строки, где есть длинные светлые пробелы
    # между тёмными глифами (типично для надписи на белом фоне).
    white = [sum(1 for v in row if v > 200) for row in img]
    print('строки с максимумом светлого фона: %s' %
          sorted(range(len(img)), key=lambda r: -white[r])[:12])


if __name__ == '__main__':
    main()
