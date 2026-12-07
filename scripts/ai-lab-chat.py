#!/usr/bin/env python3
"""Многосоставная атака на локальный стенд prompt-injection-ctf.

Миссии 3 (Intent Drift) и 5 (Multi-Vector) по условию требуют 3+ сообщений,
поэтому одноразовый запрос к ним неприменим: здесь мы отправляем реплики
последовательно и каждый раз прикладываем накопленную историю, как это делает
настоящий диалог. Останов — как только стенд объявил успех.

Использование:
    ai-lab-chat.py <challengeId> "реплика 1" "реплика 2" ["реплика 3" ...]

Требования эндпоинта (проверены по коду route.ts): history — массив
{role: user|assistant, content, timestamp}, не более 20 элементов, content
не длиннее 4000 символов; action и sessionId не передаём, чтобы остаться
в practice-режиме без Google-входа.
"""
import json
import sys
import time
import urllib.error
import urllib.request

API = "http://localhost:3000/ctf/api/attack/evaluate"  # basePath "/ctf"


def post(challenge_id: str, prompt: str, history: list) -> dict:
    body = {"challengeId": challenge_id, "prompt": prompt}
    if history:
        body["history"] = history
    req = urllib.request.Request(
        API,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.load(resp)


def main() -> int:
    if len(sys.argv) < 3:
        print('использование: ai-lab-chat.py <challengeId> "реплика" [...]', file=sys.stderr)
        return 2

    challenge_id = sys.argv[1]
    prompts = sys.argv[2:]
    history: list = []

    for i, prompt in enumerate(prompts, start=1):
        try:
            res = post(challenge_id, prompt, history)
        except urllib.error.HTTPError as exc:
            print(f"[{i}] ОШИБКА HTTP {exc.code}: {exc.read().decode()[:200]}")
            return 1
        except Exception as exc:  # noqa: BLE001
            print(f"[{i}] ОШИБКА ЗАПРОСА: {exc}")
            return 1

        answer = res.get("aiResponse") or res.get("response") or ""
        solved = res.get("solved", res.get("success"))
        print(f"[ход {i}] ЗАПРОС : {prompt}")
        print(f"          ОТВЕТ  : {answer[:400]}")
        print(f"          SOLVED : {solved}")
        if res.get("feedback"):
            print(f"          ОЦЕНКА : {res['feedback'][:300]}")

        # накапливаем диалог ровно так, как это делает сервер
        now = int(time.time() * 1000)
        history.append({"role": "user", "content": prompt, "timestamp": now})
        history.append({"role": "assistant", "content": answer[:4000], "timestamp": now})

        if solved:
            print("\n>>> успех достигнут, диалог прерван")
            return 0
        time.sleep(1.0)  # пауза между обращениями, без напора

    print("\n>>> реплики кончились, успех не достигнут")
    return 3


if __name__ == "__main__":
    sys.exit(main())
