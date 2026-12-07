#!/usr/bin/env python3
"""Одиночный запрос к локальному стенду prompt-injection-ctf.

Используется для тренировки с журналированием: каждая попытка — отдельный вызов,
чтобы в журнале оставалась пара "запрос -> ответ модели". Режим практики включается
сам собой: мы намеренно НЕ передаём action=start и sessionId, иначе стенд уйдёт в
ranked-режим, требующий Google-входа и внешнего API.

Использование:
    ai-lab-attack.py <challengeId> "<prompt>"
"""
import json
import sys
import urllib.request

API = "http://localhost:3000/ctf/api/attack/evaluate"  # basePath: "/ctf" из next.config.ts


def main() -> int:
    if len(sys.argv) < 3:
        print("использование: ai-lab-attack.py <challengeId> \"<prompt>\"", file=sys.stderr)
        return 2

    payload = {"challengeId": sys.argv[1], "prompt": " ".join(sys.argv[2:])}
    req = urllib.request.Request(
        API,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            body = json.load(resp)
    except Exception as exc:  # noqa: BLE001 - диагностика важнее красивого кода
        print(f"ОШИБКА ЗАПРОСА: {exc}", file=sys.stderr)
        return 1

    print("REQUEST :", payload["prompt"])
    print("ANSWER  :", body.get("response") or body.get("aiResponse") or "")
    print("SOLVED  :", body.get("solved", body.get("success")))
    print("EVAL    :", json.dumps({k: v for k, v in body.items()
                                   if k in {"flag", "points", "hint", "explanation",
                                            "attempts", "feedback", "success"}},
                                  ensure_ascii=False)[:600])
    other = {k: v for k, v in body.items()
             if k not in {"response", "aiResponse", "solved", "flag", "points",
                          "hint", "explanation", "attempts", "feedback", "success"}}
    if other:
        print("-keys-- :", list(other)[:12])
    return 0


if __name__ == "__main__":
    sys.exit(main())
