# ЛР9 — оркестрация обучения

Для проекта California Housing используется Prefect flow `housing-price-training`.
Вместо ROC AUC у регрессии порог максимального MAE. Smoke на 40 строках проверяет
связность стадий, качество модели на полном наборе оценивается отдельно.

## Запуск

Из корня репозитория в активном окружении Python 3.12:

```bash
python -m pip install -e ".[dev,orchestration]"
prefect version
python -m housing_price.orchestration --data data/housing_sample.csv --contract data/contract.json --run-dir reports/prefect/lr9-success-01 --n-estimators 10 --max-depth 12 --random-state 42 --maximum-mae 100000
```

Команда в одну строку подходит и для PowerShell. Prefect поднимет локальный API,
если сервер заранее не настроен. Для повторного запуска измените суффикс каталога.

| Task | Вход | Результат |
|---|---|---|
| `validate` | CSV, контракт | `01-validation.json` |
| `preprocess` | CSV, результат validate | `prepared.csv`, `02-preprocessing.json` |
| `train` | Подготовленные данные и настройки | Bundle модели, `03-training.json` |
| `evaluate` | Подготовленные данные и bundle | `04-evaluation.json` с MAE, RMSE, baseline MAE и MAE skill |

`preprocess` нормализует состав и порядок столбцов CSV. Импутация, кодирование
и масштабирование обучаются внутри sklearn pipeline только на train. `evaluate`
восстанавливает тот же split по сохранённым параметрам. При успешном завершении
`run-summary.json` связывает Prefect run, Git, два хеша данных, параметры, путь
и хеш модели и результат оценки.

- `--params-path` выбирает YAML с настройками разбиения и подготовки.
  `--model` задаёт отдельный выходной путь. По умолчанию bundle в каталоге run.
- `--simulate-transient-failure` один раз вызывает `OSError(EAGAIN)` на preprocess.
  Разрешены две повторные попытки, только для временных ошибок ввода.
- `--maximum-mae 0` воспроизводит детерминированный отказ на учебном наборе.
  Сначала создаётся отчёт с `passed=false`, затем падает task и весь flow.
- У каждого запуска собственный каталог. JSON и CSV публикуются атомарно,
  модель публикуется без перезаписи существующей. Cache отключён, совпадение
  входов и seed проверяется по хешу подготовленных данных и метрикам.
- В CI job `quality` выполняет полный flow smoke и сохраняет JSON.
  В отчёты для Git входят только выбранные результаты на публичном образце.

## Карточки участников

Используйте [шаблон](evidence/lr9-evidence-card.md). В персональном PR должны
быть изменения кода или тестов, JSON своего запуска и сама карточка.
