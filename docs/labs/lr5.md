# ЛР5. Тестирование данных, модели и pipeline

- Tag: [`lr5-v1`](https://github.com/haiksarg/T26_MLOps/releases/tag/lr5-v1), commit `5b036c8` в `main`.
- Итоговый PR: [#43](https://github.com/haiksarg/T26_MLOps/pull/43), review @icy07.
- С ЛР5 в команде четыре участника: добавился Комлев Кирилл (@NGHtCONTROLA).

## Распределение ролей

| Участник | Роль | Issue |
|---|---|---|
| @haiksarg | Integration engineer, Quality reviewer | [#39](https://github.com/haiksarg/T26_MLOps/issues/39) |
| @NGHtCONTROLA | Data test engineer | [#40](https://github.com/haiksarg/T26_MLOps/issues/40) |
| @icy07 | Model test engineer | [#41](https://github.com/haiksarg/T26_MLOps/issues/41) |
| @Sheremgato | Evaluation test engineer | [#42](https://github.com/haiksarg/T26_MLOps/issues/42) |

## Выполненная работа

| Участник | Что сделано | PR | Review |
|---|---|---|---|
| @haiksarg | Слои `tests/data`, `evaluation`, `model`, `api`, `pipeline`; `conftest.py`; bundle (`build_bundle`, `load_bundle`); smoke-тест `validate → train → load → predict`; JUnit XML; таблица рисков | [#43](https://github.com/haiksarg/T26_MLOps/pull/43) | @icy07 |
| @NGHtCONTROLA | Параметризованные тесты контракта, проверка числа полей в строке (`row_shape`) | [#49](https://github.com/haiksarg/T26_MLOps/pull/49) → [#50](https://github.com/haiksarg/T26_MLOps/pull/50) | @haiksarg |
| @icy07 | Тесты bundle, предсказания и детерминированности | [#44](https://github.com/haiksarg/T26_MLOps/pull/44) → [#47](https://github.com/haiksarg/T26_MLOps/pull/47) | @Sheremgato |
| @Sheremgato | Предусловия метрик, отказ при постоянной цели | [#45](https://github.com/haiksarg/T26_MLOps/pull/45) → [#48](https://github.com/haiksarg/T26_MLOps/pull/48) | @icy07 |

Evidence cards: [@haiksarg](../evidence/lr5-haiksarg.md), [@NGHtCONTROLA](../evidence/lr5-NGHtCONTROLA.md),
[@icy07](../evidence/lr5-icy07.md), [@Sheremgato](../evidence/lr5-Sheremgato.md).

## Результат

- 195 тестов. Отчет `lr5-pass.xml` приложен к Release `lr5-v1`.
- Таблица «риск — тест — ожидаемый отказ» и фрагмент отрицательного отчета: [docs/testing.md](../testing.md).
- Defect injection выполнил каждый участник. Описание — в его карточке.

## Адаптация задания

Классификация заменена регрессией: вместо `predict_proba` и ROC AUC используются `predict`, MAE и RMSE; вместо отказа при одном классе — отказ при постоянной цели. Подробнее — в [docs/testing.md](../testing.md#адаптация-задания).
