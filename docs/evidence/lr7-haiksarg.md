# Evidence card ЛР7 — @haiksarg

| Поле | Значение |
|---|---|
| Студент | Саргсян Айк Андраникович, группа Т26УПМО-Т.МО41, команда №4, GitHub [@haiksarg](https://github.com/haiksarg) |
| Командная версия | tag `lr7-v1`; образ ЛР6 `mlops-housing-price:lr6-59d8f9b` (`sha256:28d5e1d2527f…`); образ ЛР7 — `mlops-housing-price:lr7-6ca80e8` (`sha256:ed8741449867ccdc513f8ff19c89e0b87069a6ef0774fcd896b3b310ed7026e0`), в quality-стадии 382 passed, MAE 33411.2 |
| Роль | API contract engineer и интегратор. В ЛР6 — Image engineer (сборка образа), в ЛР7 — сам HTTP-контракт: схемы, коды ответов, request ID |
| Задача | [Issue #62](https://github.com/haiksarg/T26_MLOps/issues/62). Критерий: строка вместо целого и цель `median_house_value` в запросе дают 422; ни одна ошибка не возвращается со status 200; request ID в заголовке совпадает с телом |
| Личный артефакт | `PredictionRequest`, `PredictionResponse`, `ErrorResponse`, обработчики 404/405/422/500/503, request ID, `/metrics` ([`5cf872d`](https://github.com/haiksarg/T26_MLOps/commit/5cf872d)); [`tests/api/test_contract.py`](../../tests/api/test_contract.py) ([`f9eb310`](https://github.com/haiksarg/T26_MLOps/commit/f9eb310)); [docs/api.md](../api.md) с таблицами совместимости и рисков; закрепление `opentelemetry-api` ([#69](https://github.com/haiksarg/T26_MLOps/pull/69)) |
| Проверка PR участников | [#67](https://github.com/haiksarg/T26_MLOps/pull/67#issuecomment-7465088381), [#68](https://github.com/haiksarg/T26_MLOps/pull/68#issuecomment-7465087743), [#70](https://github.com/haiksarg/T26_MLOps/pull/70#issuecomment-7465087204): каждый PR проверен вместе с общей веткой и двумя другими PR — 383 passed, `--check` схемы 0, smoke 5/5, поврежденная модель — код 3 |
| Инженерное решение | `strict=True`: `"41"`, `true` и `41.0` в целом поле — 422. Альтернатива — мягкая конверсия Pydantic по умолчанию. Отклонена: она скрывает ошибки клиента, а разрешить конверсию позже можно совместимо, обратное — нет |
| Риск | Ошибку нельзя связать с логом: request ID теряется или не совпадает. Тесты сравнивают `X-Request-ID` с полем `request_id` во всех ответах, включая ошибки |
| Defect injection | В middleware удалена строка `response.headers[REQUEST_ID_HEADER] = request_id`. Заранее названный тест `tests/api/test_contract.py::test_valid_request_id_is_echoed`: ожидалось падение — фактически `3 failed`, `KeyError: 'X-Request-ID'`. Дефект удален |
| Диагностика | Без заголовка клиент получает 200, но `response.headers["X-Request-ID"]` отсутствует — `KeyError`. Причина: заголовок ставит только middleware, тело — обработчик |
| Совместимость | Добавление `/metrics` совместимо: новый endpoint не меняет существующие. Переименование `predicted_value` — нет: нужна новая версия API |
| Найденный внешний отказ | 04.12 вышел `opentelemetry-api` 1.46.0: `fastapi` 0.165 отвечает 500 на любой запрос. Воспроизвел в чистом окружении (1.46.0 → 500, 1.45.3 → 200, `fastapi` 0.165.1 тоже 500), закрепил 1.45.3 |
| Использование ИИ | Claude Code: написал код и тесты моей части, документацию, тексты проверок, воспроизвел отказ opentelemetry. Распределение ролей, строгость контракта и решение закрепить версию приняты мной; результаты проверок сверены по выводу команд |
