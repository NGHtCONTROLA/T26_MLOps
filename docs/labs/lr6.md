# ЛР6. Контейнеризация и управление средой

- Tag: [`lr6-v1`](https://github.com/haiksarg/T26_MLOps/releases/tag/lr6-v1), итоговый PR [#55](https://github.com/haiksarg/T26_MLOps/pull/55), review @icy07.
- Образ: `mlops-housing-price:lr6-59d8f9b`, image ID `sha256:28d5e1d2527fb5c05073a865872601ea52757ab32fe5d5ebd7c79caaea13c0be`.

## Распределение ролей

Роль каждого участника отличается от его роли в ЛР5.

| Участник | Роль в ЛР6 | Роль в ЛР5 | Issue |
|---|---|---|---|
| @haiksarg | Image engineer | Integration engineer | [#51](https://github.com/haiksarg/T26_MLOps/issues/51) |
| @NGHtCONTROLA | Model artifact engineer | Data test engineer | [#52](https://github.com/haiksarg/T26_MLOps/issues/52) |
| @icy07 | Runtime security engineer, Quality reviewer | Model test engineer | [#53](https://github.com/haiksarg/T26_MLOps/issues/53) |
| @Sheremgato | Smoke-test engineer | Evaluation test engineer | [#54](https://github.com/haiksarg/T26_MLOps/issues/54) |

## Выполненная работа

| Участник | Что сделано | PR | Review |
|---|---|---|---|
| @haiksarg | HTTP API (`/healthz`, `/readyz`, `/predict`), многостадийный `Dockerfile` (`quality` → `runtime`), базовый `compose.yaml`, `scripts/container_inspect.py`, CI job `container`, [docs/container.md](../container.md) | [#55](https://github.com/haiksarg/T26_MLOps/pull/55) | @icy07 |
| @NGHtCONTROLA | Тесты готовности: 503 на `/readyz` и `/predict` при отсутствующей, пустой, поврежденной или несовместимой модели; проверка переноса модели в runtime | [#58](https://github.com/haiksarg/T26_MLOps/pull/58) → [#61](https://github.com/haiksarg/T26_MLOps/pull/61) | @Sheremgato |
| @icy07 | `read_only`, `tmpfs /tmp`, `cap_drop: ALL`, `no-new-privileges` в Compose; `.dockerignore`; тесты ограничений; таблица рисков | [#57](https://github.com/haiksarg/T26_MLOps/pull/57) → [#60](https://github.com/haiksarg/T26_MLOps/pull/60) | @NGHtCONTROLA |
| @Sheremgato | `scripts/container_smoke.py`: ожидание `/readyz`, запрос `/predict`, отчет `lr6-smoke.json`; шаг smoke в CI; тесты без Docker | [#56](https://github.com/haiksarg/T26_MLOps/pull/56) → [#59](https://github.com/haiksarg/T26_MLOps/pull/59) | @icy07 |

Evidence cards: [@haiksarg](../evidence/lr6-haiksarg.md), [@NGHtCONTROLA](../evidence/lr6-NGHtCONTROLA.md),
[@icy07](../evidence/lr6-icy07.md), [@Sheremgato](../evidence/lr6-Sheremgato.md).

## Результат

- Стадия `quality` проверяет SHA-256 полного набора, затем запускает Ruff, pytest, проверку контракта и обучение. Любая ошибка останавливает сборку.
- Стадия `runtime` содержит только зависимости, пакет и модель (владелец модели — root). Процесс работает от `10001:10001`, `HEALTHCHECK` проверяет `/readyz`.
- Compose без поля `version`. Без `IMAGE_TAG` он не запускается, `latest` не используется.
- Отчеты: [lr6-inspect.txt](../../reports/container/lr6-inspect.txt) (image ID, размер, пользователь, healthcheck, revision) и [lr6-smoke.json](../../reports/container/lr6-smoke.json) (ответ `/predict`).
- Таблица «риск — ограничение — проверка» и отрицательные сценарии: [docs/container.md](../container.md).

## Адаптация задания

- Образ называется `mlops-housing-price`, а не `mlops-flight-delay`.
- `/predict` возвращает стоимость (`predicted_value`), а не вероятность задержки.
- HTTP API заранее добавлен в ЛР6, иначе нечего проверять по `/readyz` и smoke test. Контракт API развивается в ЛР7.
