# Непрерывная интеграция и quality gates (ЛР8)

Workflow `.github/workflows/ci.yml` проверяет каждый pull request и каждый push в `main`.
Его можно запустить и вручную: вкладка **Actions** → **CI** → **Run workflow**.

## Модель GitHub Actions

| Понятие | В нашем проекте |
|---|---|
| event | `pull_request`, push в `main`, `workflow_dispatch` |
| workflow | `.github/workflows/ci.yml`, имя `CI` |
| job | `quality`, `pipeline`, `container` — каждый на чистом runner |
| step | команда (`python -m ruff check .`) или action (`actions/checkout@v7`) |
| runner | `ubuntu-latest` |
| artifact | отчеты проверки данных, JUnit, OpenAPI, inspect и smoke |
| check | статус job в pull request; `quality` и `container` обязательны для `main` |

Файлы с ноутбука и из другого job runner не видит. Нужное передается через artifact или создается заново.

## События и права

- `pull_request` — каждый PR и каждый новый commit в нем, в том числе из forks участников.
- `push` только в `main` — проверка принятой истории. Push в рабочие ветки run не запускает: эти ветки проверяются через PR.
- `workflow_dispatch` — ручной запуск для демонстрации и диагностики.
- `pull_request_target` не используется: он выполняется в контексте базового репозитория, с секретами и токеном на запись. Код из fork так запускать нельзя.
- `permissions: contents: read` — токен только читает репозиторий. `actions/checkout` с `persist-credentials: false` не оставляет токен в `.git/config`, поэтому следующие steps не могут выполнить push.

## Concurrency

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

Новый commit в ту же ветку отменяет run предыдущего commit: старый run уже не говорит ничего о HEAD.
В `group` входит `github.ref`, поэтому runs разных веток и PR друг друга не отменяют.

## Порядок gates в `quality`

| № | Step | Команда | Почему здесь |
|---:|---|---|---|
| 1 | Checkout | `actions/checkout@v7` | — |
| 2 | Set up Python | `actions/setup-python@v7`, кэш pip | — |
| 3 | Install project | `pip install -e ".[dev,data,tracking]"` | — |
| 4 | Lint | `ruff check .` | секунды, ловит ошибки до запуска кода |
| 5 | Check formatting | `ruff format --check --diff .` | секунды, diff показывает, что поправить |
| 6 | Validate data contract | `validate_data` на образце → `reports/validation/ci.json` | данные проверяются раньше тестов и обучения |
| 7 | Run tests | `pytest` с JUnit XML → `reports/tests/ci.xml` | самый широкий gate |
| 8 | Export OpenAPI | `export_openapi.py --output` → `reports/openapi/ci-openapi.json`, затем `--check` `lr7-openapi.json` | схема кода попадает в artifact; сохраненная схема совпадает с кодом |
| 9 | Smoke training | `train --params params.smoke.yaml` | код обучения работает до дорогой сборки образа |
| 10 | Upload diagnostic reports | artifact `ci-reports-<run_id>`, `if: always()` | отчеты сохраняются и после падения |

Первый упавший step останавливает job. Steps с `if: always()` все равно выполняются и сохраняют уже созданные отчеты.

Smoke training обучает ту же модель на образце из 40 строк, но с 3 интервалами стратификации и 10 деревьями
([params.smoke.yaml](../params.smoke.yaml)). Это проверка кода, а не качества модели. Качество модели
проверяется на полном наборе в jobs `pipeline` и `container`.

## Jobs после `quality`

- `pipeline` (`needs: quality`) — DVC с нуля: `dvc update`, проверка, что `.dvc`-файл не изменился, `dvc repro`.
- `container` (`needs: quality`) — сборка образа, `docker compose up --wait`, inspect, smoke и contract smoke. Дорогая сборка начинается только после успешных проверок кода, данных и API.

## Diagnostic artifacts

Job `quality` последним step сохраняет один artifact **`ci-reports-${{ github.run_id }}`**.
`run_id` в имени связывает artifact с конкретным run: у каждого run свой набор отчетов, и при скачивании
видно, к какому commit и запуску он относится. Хранение — **14 дней** (`retention-days: 14`): этого хватает
на review и диагностику, после срока GitHub удаляет artifact сам.

Step с `if: always()` запускается и после падения gate. Artifact создается, если успел появиться хотя бы
один из перечисленных отчетов. Если файлов еще нет (например, после отказа Lint), `if-no-files-found: warn`
дает предупреждение без artifact; upload не становится дополнительной ошибкой.

| Файл | Step | Что смотреть при отказе |
|---|---|---|
| `reports/validation/ci.json` | Validate data contract | `passed` и правило с `"passed": false` в `checks`: имя (`type:housing_median_age`) и номер строки файла в `details` |
| `reports/tests/ci.xml` | Run tests | элементы `<failure>` и `<error>`: test node ID и assertion |
| `reports/openapi/ci-openapi.json` | Export OpenAPI | `info.version` и состав `paths`: схема кода этого commit |

Что нельзя класть в artifact: `.env`, токены и любые секреты, полный набор данных, тела запросов пользователей.
Artifact виден всем, у кого есть доступ к репозиторию, и скачивается целиком. Сейчас в нем только образец:
`ci.json` описывает проверку 40 строк `data/housing_sample.csv` (поле `rows`), сами значения в отчет не копируются.

Как скачать: Actions → нужный run → **Summary** → внизу раздел **Artifacts** → `ci-reports-<run_id>`.

## Container gate

Job `container` (`needs: quality`) собирает образ из того же commit, который проверили `quality`, и принимает его только по отчету inspect.

| Step | Что делает |
|---|---|
| Download full dataset | `dvc update`: полный набор по ссылке из `.dvc`-файла нужен для сборки |
| Set image variables | `IMAGE_TAG` и `SOURCE_COMMIT` = `${{ github.sha }}` в `$GITHUB_ENV` |
| Build immutable image tag | `docker build --tag mlops-housing-price:${{ github.sha }} --build-arg SOURCE_COMMIT=${{ github.sha }} .`: quality gate внутри Dockerfile (Ruff, pytest, validate, train) и runtime-образ |
| Start service and wait for healthy | `docker compose up --detach --wait --wait-timeout 120` **без** `--build`: Compose берет уже собранный образ с тем же тегом |
| Inspect image | `container_inspect.py --image mlops-housing-price:${{ github.sha }}`: пользователь не root, healthcheck на `/readyz`, метка `revision`, состав `/app` |
| Container smoke, API contract smoke | живые запросы к сервису в контейнере |
| Upload container reports | artifact `container-reports-${{ github.run_id }}`, хранится 14 дней |

**Почему `needs: quality`.** Сборка образа занимает минуты и скачивает полный набор данных. Ruff, формат, контракт данных, тесты, OpenAPI и smoke training занимают секунды или десятки секунд. При красном `quality` job `container` не стартует (GitHub помечает его как пропущенный), поэтому дорогая сборка не запускается на коде, который уже не прошел дешевые проверки.

**Почему полный SHA.** Тег образа должен однозначно указывать на проверенный код и не меняться:

- `latest` плавающий: после следующей сборки он указывает на другой образ, и по нему нельзя сказать, какой код проверялся;
- короткий SHA (7 символов) короче и допускает коллизии в большом репозитории; полные 40 символов тоже совпадают с `git rev-parse HEAD` и с меткой `org.opencontainers.image.revision`;
- в `pull_request` `github.sha` равен SHA merge-коммита `refs/pull/N/merge`, который GitHub собирает для проверки. Именно его `actions/checkout` выкачивает, поэтому `git rev-parse HEAD` в job дает то же значение, и `container_inspect.py` сверяет метку образа с ним.

Связь образа с commit видна в `reports/container/ci-inspect.txt` (artifact `container-reports-<run_id>`):

- строка `image: mlops-housing-price:<40 символов>`: тег содержит полный SHA;
- строка `commit: <40 символов>`: HEAD runner, совпадает с тегом;
- вывод `docker image inspect ... revision`: метка, записанная при сборке (`SOURCE_COMMIT`);
- `result: OK`: проверки пройдены. При нарушении скрипт завершается с кодом 1, и step `Inspect image` краснеет.

**Почему образ не публикуется в registry.** В ЛР8 цель CI это gate: доказать, что образ собирается и проходит проверки на проверяемом commit. Публикация потребовала бы права записи (`packages: write`) и учетные данные, а токен workflow намеренно только читает репозиторий (`permissions: contents: read`). Кроме того, образ из pull request это еще не принятый код, и опубликованный тег мог бы сойти за выпуск. Публикация образа, собранного из `main` и подписанного, остается следующим шагом зрелого pipeline.

## Защита `main`

Ruleset `main-protection`:

- изменения только через pull request, 1 одобрение, обсуждения разрешены до merge;
- обязательные checks `quality` и `container`;
- запрет force push и удаления `main`.

Ограничение учебного процесса: участники работают через forks и не являются коллабораторами.
Поэтому их одобрение GitHub не засчитывает как обязательное review, и итоговый PR в `main` мержит владелец
с правом обхода (bypass). Эквивалентный процесс:

- review участника, который не является автором, в каждом PR;
- зеленые `quality` и `container` на HEAD итогового PR;
- merge только после этого.

Обход не используется для merge с красным check.

Непредвиденный отказ при настройке: первый run PR #78 ([47890490969](https://github.com/haiksarg/T26_MLOps/actions/runs/47890490969)) упал в `container`.
Тесты smoke training внутри quality-стадии Docker не нашли `/build/params.smoke.yaml`: Dockerfile копировал только
`params.yaml`. Исправлено в `dc077e0` (`COPY params.yaml params.smoke.yaml ./`), run [47891422912](https://github.com/haiksarg/T26_MLOps/actions/runs/47891422912) зеленый.

## Диагностика красного run

1. Проверить event, ветку, commit SHA и не отменен ли run (concurrency).
2. Найти **первый** упавший step, а не последний пропущенный.
3. Прочитать команду и exit code.
4. Открыть аннотацию или отчет из artifact.
5. Воспроизвести команду локально.
6. Сформулировать причину одним проверяемым предложением.
7. Внести минимальное исправление отдельным commit.
8. Сопоставить новый run с исправляющим commit.

**Re-run** помогает при внешней нестабильности (сеть, PyPI). Детерминированный дефект он не исправляет: тот же commit даст тот же результат.

## Риски CI и supply chain

| Риск | Мера |
|---|---|
| токен с правом записи изменит репозиторий | `contents: read`, `persist-credentials: false` |
| код из fork получит секреты | `pull_request`, без `pull_request_target`; секретов в workflow нет |
| action подменят под тем же тегом | официальные actions `actions/*` с major-тегом. Major-тег (`@v7`) подвижен: владелец переносит его на новые версии. Полный commit SHA неизменяем — следующий шаг зрелого pipeline |
| новая версия зависимости сломает сборку | точные версии в `pyproject.toml`, транзитивные — по необходимости (пример: `opentelemetry-api==1.45.3`, PR #69) |
| в artifact попадут секреты или полный набор | в отчетах только образец, метрики и схемы; `.env` в Git и в build context не попадает |
| устаревший run выдаст себя за проверку HEAD | concurrency с `cancel-in-progress` |

## Контролируемые отказы участников

| Участник | Дефект | Ожидаемый step | Красный run | Исправление |
|---|---|---|---|---|
| @haiksarg | `API_VERSION  =  '0.3.0'` в `src/housing_price/api.py` | Check formatting | [47892294556](https://github.com/haiksarg/T26_MLOps/actions/runs/47892294556), commit `3c0fe76`: `1 file would be reformatted`, exit code 1; `container` и `pipeline` пропущены | `5dd381c`, [47892628552](https://github.com/haiksarg/T26_MLOps/actions/runs/47892628552) |
