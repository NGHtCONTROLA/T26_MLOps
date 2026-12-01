# ЛР4. Сравнимые эксперименты в MLflow

- Tag: [`lr4-v1`](https://github.com/haiksarg/T26_MLOps/releases/tag/lr4-v1), commit `d0450e9` в `main`.
- Итоговый PR: [#34](https://github.com/haiksarg/T26_MLOps/pull/34), review @Sheremgato.
- Вариант задания: трек 6 «Стоимость жилья». Baseline — медиана цены train; варианты — линейная регрессия и случайный лес; 5 seed на вариант; метрика MAE.

## Распределение ролей

| Участник | Зона ответственности | Issue |
|---|---|---|
| @haiksarg | Журналирование в MLflow, baseline, стадия `train`, интеграция | [#31](https://github.com/haiksarg/T26_MLOps/issues/31) |
| @Sheremgato | ADR 0002, варианты моделей, доверенные типы skops | [#32](https://github.com/haiksarg/T26_MLOps/issues/32) |
| @icy07 | 15 запусков, сравнение, оценка разброса | [#33](https://github.com/haiksarg/T26_MLOps/issues/33) |

## Выполненная работа

| Участник | Что сделано | PR | Review |
|---|---|---|---|
| @haiksarg | `train.py` с `--mlflow`: теги `git_commit`, `data_sha256`, `dvc_md5`, `contract_version`, `seed`; сигнатура и модель skops; `reports/run.json`; стадия DVC `train`; CI | [#34](https://github.com/haiksarg/T26_MLOps/pull/34) | @Sheremgato |
| @Sheremgato | [ADR 0002](../adr/0002-metric-and-baseline.md) о метрике и baseline, линейная регрессия и случайный лес, доверенные типы skops | [#35](https://github.com/haiksarg/T26_MLOps/pull/35) → [#36](https://github.com/haiksarg/T26_MLOps/pull/36) | @haiksarg, @icy07 |
| @icy07 | `run_experiment`, `compare_runs` (`mlflow.search_runs`), 15 запусков, таблица в README | [#37](https://github.com/haiksarg/T26_MLOps/pull/37) → [#38](https://github.com/haiksarg/T26_MLOps/pull/38) | @haiksarg |

Evidence cards: [@haiksarg](../evidence/lr4-haiksarg.md), [@icy07](../evidence/lr4-icy07.md), [@Sheremgato](../evidence/lr4-Sheremgato.md).

## Результат

| Вариант | MAE, среднее ± σ, USD |
|---|---:|
| `random_forest` | 33767.4 ± 253.7 |
| `linear_regression` | 50026.1 ± 337.7 |
| `median_baseline` | 88635.1 ± 892.7 |

- Лес лучше обоих вариантов по критерию 2σ.
- Кандидат для следующих ЛР: `random_forest` (100 деревьев, глубина 12, seed 42, MAE 33411.2). Результат повторен на Windows и macOS.
- Таблица и выводы: [README](../../README.md#сравнение-запусков-лр4).

## Отклонения от задания

- Работа выполнена по версии задания «Сравнимые эксперименты в MLflow» (трек 6), выданной команде.
- В версии «Эксперименты и базовая оценка модели» из репозитория преподавателя отчет сравнения лежит в `reports/experiments/lr4-comparison.md`. У нас он в README.
