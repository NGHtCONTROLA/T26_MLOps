# Индивидуальная карточка сдачи ЛР8 — Шереметов Мурат

- **Студент, группа, команда, GitHub:** Шереметов Мурат Олегович, Т26УПМО-Т.МО41, команда №4, @Sheremgato.
- **Версии:** база `upstream/mourberg` — `f4d7857869767b4ba2406954b71250b473a3d7c4`; код работы — `ff4a0e206a3ceee074e08e52a65127bab929b366`. Работа и карточка находятся в [PR #79](https://github.com/haiksarg/T26_MLOps/pull/79): `feat/issue-77-ci-contract` → `haiksarg:mourberg`.
- **Роль и отличие от ЛР7:** ревьюер контракта и безопасности CI. В ЛР7 изменял жизненный цикл модели; в ЛР8 проверяю настройки GitHub Actions до выполнения дорогих jobs.
- **Issue и критерий:** [#77](https://github.com/haiksarg/T26_MLOps/issues/77), [пошаговая инструкция](https://github.com/haiksarg/T26_MLOps/issues/77#issuecomment-7491935401). Изменение инварианта workflow должно останавливать `quality` на шаге `Run tests`; корректная версия должна проходить CI.
- **Личный артефакт:** `tests/test_ci_contract.py`: 28 параметризованных случаев. YAML разбирается через `yaml.safe_load`; ключ `on` учитывается также как `True`. Проверяется декларация workflow, а не поведение GitHub Actions; реальный run служит отдельным доказательством.
- **Поддержка Docker:** workflow копируется в quality-стадию, поскольку она тоже запускает эти тесты. В `.dockerignore` разрешён только `.github/workflows/ci.yml`; другие файлы `.github` исключены. Runtime workflow не получает. Проверки build context обновлены для отрицаний `!`.
- **Локальные проверки:** исходная версия — **386 passed**; первоначальные проверки CI — **416 passed**; после интеграции container gate и трёх новых проверок — **419 passed**. Ruff lint и проверка форматирования пройдены. Проверка контракта образца, соответствие сохранённой OpenAPI-схемы и smoke training первоначальной версии пройдены; MAE на образце **53722.5** не является оценкой качества на полном наборе. Одно прежнее предупреждение MLflow/SQLAlchemy сохранено.
- **Docker quality-сборка:** успешно выполнена из рабочих файлов перед commit кода. Внутри — **415 passed, 1 skipped**, Ruff и проверка полного набора пройдены, MAE **33411.2**. Пропущен только `tests/api/test_openapi.py:86`: в build context исключён `reports/openapi/lr7-openapi.json`; локальный полный прогон и отдельная проверка схемы этот случай покрывают. Все новые проверки CI в образе прошли. Образ `mlops-housing-price:lr8-ci-contract-check`, ID `sha256:34bf853bb4a2c2438afd07f2ea914ca193d07a50d80921412133df5ed279dd49`.
- **Локальная проверка чувствительности:** в отдельных копиях тесты отклонили удаление concurrency, статическую строку `github.ref`, замену на `github.ref_name`, право `contents: write`, сохранение checkout credentials и новый job с небезопасным checkout. Это не negative run GitHub Actions; рабочий workflow не изменялся.

## Заранее выбранный negative run

До внесения дефекта зафиксирован план:

1. Получить зелёный `pull_request` run рабочего PR.
2. Отдельным commit удалить весь блок `concurrency` из `.github/workflows/ci.yml`.
3. Ожидаемый первый упавший job — `quality`, step — **Run tests**.
4. Ожидаемый node ID — `tests/test_ci_contract.py::test_concurrency_groups_runs_by_ref`. Дополнительно должен упасть `tests/test_ci_contract.py::test_concurrency_cancels_stale_runs`.
5. Ожидаемый exit code pytest — **1**; `pipeline` и `container` должны быть пропущены из-за `needs: quality`.
6. Дождаться завершённого красного run, сохранить его URL, числовой ID, SHA и первую полезную ошибку. До этого исправление не отправлять: concurrency может отменить проверку.
7. Отдельным commit выполнить `git revert` дефекта, получить новый зелёный run.

**Фактические доказательства:** пока не получены. После публикации PR здесь будут ссылки и ID исходного зелёного, красного и исправленного зелёного runs, commit дефекта/исправления и полезный фрагмент лога. SHA PR head и проверяемый GitHub merge SHA будут указаны раздельно, если различаются.

## Риски и проверки

| Риск | Проверка в `tests/test_ci_contract.py` |
|---|---|
| Неподходящее событие запуска или код из fork в привилегированном контексте | `test_workflow_has_expected_events`, `test_push_runs_only_on_main`, `test_pull_request_target_is_forbidden` |
| Токен получает запись в репозиторий | `test_workflow_token_only_reads_contents`, `test_jobs_cannot_grant_write_permissions` |
| Checkout оставляет учётные данные следующим steps | `test_checkout_does_not_persist_credentials` |
| Разные PR отменяют друг друга или старый run продолжает занимать runner | `test_concurrency_groups_runs_by_ref`, `test_concurrency_cancels_stale_runs` |
| Дорогая операция начинается до ранних проверок | `test_quality_gates_run_in_order`, `test_expensive_jobs_require_quality` |
| При падении теряется созданный отчёт | `test_reports_are_uploaded_even_after_failure` |
| Образ незаметно меняется под тегом `latest` | `test_image_references_do_not_use_latest` |
| Собранный образ нельзя связать с проверяемым commit | `test_container_build_tags_image_with_commit_sha` |
| Container-отчёт не связан с запуском или хранится дольше заданного срока | `test_container_artifact_names_include_run_id`, `test_container_artifacts_are_retained_for_14_days` |

**Инженерное решение и альтернатива:** тесты проверяют структуру YAML и имена шагов, а не полное равенство текстов. Поэтому перестановка ключей или комментарии не ломают контракт. Альтернатива с поиском строк не отличала бы декларацию от комментария. Реальная работа команд подтверждается запуском CI.

**Ограничение supply chain:** запрет `latest` не закрепляет digest базового образа и SHA actions. Используемые major-теги actions остаются подвижными; статические тесты также не доказывают отсутствие всех возможных утечек секретов.

## Artifact, интеграция и review

- **Интеграция container gate:** `upstream/mourberg` на commit `75e8d3bb92fa40375144b12651007c59a909f121` влит локальным merge `31a4973a70f5283e3b2586c8c4996fa17203e632`. Три проверки добавлены commit `6abafed4f86a185342434fd21011d98d507bbb86`: образ `mlops-housing-price:${{ github.sha }}` в `Build immutable image tag`, container artifact с `${{ github.run_id }}` и хранением 14 дней. SHA в `pull_request` — проверяемый merge commit GitHub, он может отличаться от head ветки.
- Container artifact теперь называется `container-reports-${{ github.run_id }}`, `retention-days: 14`. Quality пока использует отдельные `validation-report` и `test-report`, pipeline — `pipeline-reports`; срок для них явно не задан. Проверенные файлы собственного нового run будут указаны после скачивания.
- Проверки quality artifact `ci-reports-${{ github.run_id }}` добавляются после сообщения лида об интеграции #81. В текущую версию они намеренно не включены.
- **Review:** проверен [PR Кирилла #81](https://github.com/haiksarg/T26_MLOps/pull/81), head `51d4bfebc447fed2c53507aaa04cae464cd3c9c7`. Локально **386 passed**, Ruff lint/format без замечаний. В [зелёном run 48103374405](https://github.com/haiksarg/T26_MLOps/actions/runs/48103374405) все три jobs успешны; скачанный `ci-reports-48103374405` содержит `validation/ci.json` (`passed=true`, 40 строк), `tests/ci.xml` (386 тестов, 0 failures/errors), `openapi/ci-openapi.json` (0.3.0, совпадает с snapshot). В [красном run 48099079404](https://github.com/haiksarg/T26_MLOps/actions/runs/48099079404) первым упал `Validate data contract`, дорогие jobs пропущены; artifact содержит только JSON с `passed=false` и нарушением `type:housing_median_age`. Хранение 14 дней подтверждено настройкой и сроком истечения artifact. [Опубликованное Approve](https://github.com/haiksarg/T26_MLOps/pull/81#pullrequestreview-6264851572), [комментарий к docs/ci.md:72](https://github.com/haiksarg/T26_MLOps/pull/81#discussion_r4860064467): `always()` запускает upload, но без созданных отчётов artifact не появляется. Мой PR проверяет @icy07.
- **Использование ИИ и проверка:** ИИ использовался как вспомогательный инструмент при реализации и тестировании. Локальные результаты подтверждены pytest, Ruff и Docker; результаты CI фиксируются отдельно.

## Воспроизведение локальных проверок

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest -q tests/test_ci_contract.py tests/container/test_runtime_restrictions.py
python -m pytest -q
docker build --target quality --tag mlops-housing-price:lr8-ci-contract-check .
```

`dvc.lock`, данные и модель в состав работы не входят. Локальный образ проверяет рабочие файлы до commit; его тег не является доказательством GitHub commit.
