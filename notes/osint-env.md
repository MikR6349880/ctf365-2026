# OSINT-набор в Kali: состояние на 21.11.2026

Проверено фактическим запуском, а не списком пакетов.

| Инструмент | Версия | Источник | Статус |
|---|---|---|---|
| sherlock | 0.16.0 | apt | работает |
| maigret | 0.6.7 | pipx | работает |
| holehe | 1.61 | pipx | работает, флага `--version` нет |
| theHarvester | из apt | apt | работает, `--version` не поддерживает |
| subfinder | v2.17.0 | apt | работает |
| jq | 1.8.2 | apt | работает |
| exiftool, whois, dig | — | были в образе | работают |

Интернет-выход из VM подтверждён: `curl https://example.com` → HTTP 200 (Bridged, шлюз роутера).

## Что было сделано

- `apt-get install -y sherlock subfinder jq`
- `pipx install maigret`, `pipx install holehe`
- В `~/.zshenv` добавлена строка `export PATH=$HOME/.local/bin:$PATH` — иначе pipx-утилиты не видны в неинтерактивных SSH-командах (`~/.zshrc` при `ssh host cmd` не читается).

## Ложные срабатывания sherlock — обязательно помнить

Тестовый прогон на выдуманном нике:

```
sherlock qwen_smoke_9f3a2b --timeout 5 --print-found
→ 48 «найденных» профилей (omg.lol, opennet, phpRU, social.tchncs.de и др.)
```

Ни не существует, а 48 площадок ответили «страница есть» — они отдают HTTP 200 и на несуществующих пользователей. Вывод: **список sherlock — это кандидаты, а не находки**. Каждый адрес открывается глазами и сверяется с легендой задания: аватар, имя, дата регистрации, текст био. Иначе гонка по ложному следу и потерянное время на 60-часовом этапе.

## Как запускать с хоста

```bash
ssh kali "sherlock NICK --timeout 5 --print-found"
ssh kali "maigret NICK --top-sites 200 --timeout 10"
ssh kali "holehe EMAIL"
ssh kali "subfinder -d DOMAIN -silent"
ssh kali "theHarvester -d DOMAIN -b crtsh,duckduckgo"
```

Один запуск `sherlock` = по одному запросу на площадку, это не брутфорс одной цели. Повторять прогоны без причины не стоит: площадки банят, качество результатов падает.
