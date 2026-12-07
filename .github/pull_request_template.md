## Связанная задача

Closes #

<!--
PR в main: «Closes #N» — issue закроется автоматически после слияния.
PR из форка в ветку участника (adreyil, mourberg, komlev): пишите «Refs #N»,
потому что Closes срабатывает только при слиянии в main.
-->

## Что изменено

-

## Как проверить

```bash
python -m ruff check .
python -m ruff format --check .
python -m housing_price.validate_data --data data/housing_sample.csv --contract data/contract.json --report reports/validation/ci.json
python -m pytest -q
python scripts/export_openapi.py --check reports/openapi/lr7-openapi.json
python -m housing_price.train --params params.smoke.yaml --validation-report reports/validation/ci.json
```

Те же gates выполняет job `quality` (docs/ci.md). Smoke training перезаписывает `models/model.joblib`;
вернуть модель полного набора: `dvc checkout models/model.joblib`.

## Чек-лист автора

- [ ] Ветка создана от актуального `main`
- [ ] Проверены `git status` и `git diff`: в PR только файлы этой задачи
- [ ] Нет секретов, `.env`, `.venv`, кэшей, моделей и данных
- [ ] Команды выше проходят локально; checks `quality` и `container` зеленые
- [ ] Reviewer — участник команды, который не является автором изменения
