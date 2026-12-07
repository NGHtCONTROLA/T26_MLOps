# ЛР7. Сервис предсказаний и контракт API

- Tag: [`lr7-v1`](https://github.com/haiksarg/T26_MLOps/releases/tag/lr7-v1), итоговый PR [#66](https://github.com/haiksarg/T26_MLOps/pull/66), review @NGHtCONTROLA.
- API версии 0.3.0, контракт — [docs/api.md](../api.md). Образ `mlops-housing-price:lr7-6ca80e8`, `sha256:ed8741449867…`.

## Распределение ролей

| Участник | Роль в ЛР7 | Роль в ЛР6 | Issue |
|---|---|---|---|
| @haiksarg | API contract engineer, интегратор | Image engineer | [#62](https://github.com/haiksarg/T26_MLOps/issues/62) |
| @NGHtCONTROLA | OpenAPI engineer | Model artifact engineer | [#63](https://github.com/haiksarg/T26_MLOps/issues/63) |
| @icy07 | HTTP contract smoke engineer | Runtime security engineer | [#64](https://github.com/haiksarg/T26_MLOps/issues/64) |
| @Sheremgato | Model lifecycle engineer | Smoke-test engineer | [#65](https://github.com/haiksarg/T26_MLOps/issues/65) |

## Выполненная работа

| Участник | Что сделано | PR | Review |
|---|---|---|---|
| @haiksarg | Строгий `PredictionRequest`, `PredictionResponse`, единый `ErrorResponse` (404, 405, 422, 500, 503), `X-Request-ID` в заголовке и теле, `/metrics`, contract tests, таблицы совместимости и рисков; закрепление `opentelemetry-api` ([#69](https://github.com/haiksarg/T26_MLOps/pull/69)) | [#66](https://github.com/haiksarg/T26_MLOps/pull/66) | @NGHtCONTROLA |
| @NGHtCONTROLA | `scripts/export_openapi.py` (`--output`, `--check`), `reports/openapi/lr7-openapi.json`, тесты схемы, проверка схемы в CI | [#70](https://github.com/haiksarg/T26_MLOps/pull/70) → [#71](https://github.com/haiksarg/T26_MLOps/pull/71) | @icy07 |
| @icy07 | `scripts/api_contract_smoke.py` (5 cases), отчет `lr7-contract-smoke.json`, шаг в CI job `container`; нашел отказ `opentelemetry-api` 1.46.0 | [#68](https://github.com/haiksarg/T26_MLOps/pull/68) → [#72](https://github.com/haiksarg/T26_MLOps/pull/72) | @Sheremgato |
| @Sheremgato | Lifespan: нет модели — 503 `not_ready`, поврежденная — отказ запуска (код 3); тесты готовности, раздел «Жизненный цикл модели» | [#67](https://github.com/haiksarg/T26_MLOps/pull/67) → [#73](https://github.com/haiksarg/T26_MLOps/pull/73) | @NGHtCONTROLA |

Evidence cards: [@haiksarg](../evidence/lr7-haiksarg.md), [@NGHtCONTROLA](../evidence/lr7-NGHtCONTROLA.md),
[@icy07](../evidence/lr7-icy07.md), [@Sheremgato](../evidence/lr7-Sheremgato.md).

## Результат

- 383 теста, Ruff без замечаний.
- [OpenAPI-схема](../../reports/openapi/lr7-openapi.json) совпадает с кодом: проверяется тестом и шагом CI `--check`.
- [HTTP contract smoke](../../reports/api/lr7-contract-smoke.json) на контейнере: valid 200, age_out_of_range, unknown_field, wrong_type, missing_field — 422.

## Адаптация задания

- Вместо `dep_hour` и `is_weekend` — 9 признаков района; вместо `delay_probability`, `delayed` и `threshold` — `predicted_value` в USD.
- «Признак будущего» — цель `median_house_value`: в запросе она дает 422.
- `hour_out_of_range` заменен на `age_out_of_range` (`housing_median_age=53`).
