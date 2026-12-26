# TODO

## refactor: python package

- [x] refactor: move the interpreter into a basil package
  - Do: `src/basil/` (`__init__.py` з `__version__ = "3.0.0.dev0"`, `__main__.py`, окремі модулі для лексера, вузлів, парсера, значень, вбудованих функцій, інтерпретатора, помилок), `tools/basil.py`, як в `../Udav`. PEP 8. Файли читати в UTF-8 (BOM дозволено). `test/п_*.basil` перетворити на `test/run/<зрозуміла_назва>.basil` з `.expected` і `.stdin`; `test/test_run.py` запускає кожну підпроцесом; `test/__init__.py` обов'язковий, інакше `test` знаходиться у стандартній бібліотеці. Мову не змінювати; виправляти лише те, без чого програми не запускаються.
  - Done when: усі приклади проходять на Windows, старих `src/*.py` немає.
  - Check: `python -m unittest test.test_run`
- [x] feat: add the family command line
  - Do: `cli.py` та `repl.py` за SPEC, розділ "Інструменти", без `format`, `test`, `lsp`. Файл виконується напряму, а не через згенерований `ЗАПУСК(...)`; зайвий `0` не друкується. Прибрати ініціалізацію, файлові команди, банер, `colorama`, обов'язковий `readline`.
  - Done when: тести покривають коди виходу, stderr, шлях з `\` і кирилицею, інтерактивний режим через stdin.
  - Check: `python -m unittest test.test_cli`

## fix: lexer and parser

- [x] fix: read comments, strings and separators correctly
  - Do: SPEC, розділ "Текст програми". Токени зберігають коментарі й відрізняють `;` від нового рядка. `ПРОДОВЖИТИ` працює.
  - Done when: тести покривають коментар в останньому рядку й після коду, екранування, незакритий рядок, `\r\n`.
  - Check: `python -m unittest test.test_lexer`
- [x] fix: report the real syntax error and require closed blocks
  - Do: прибрати відкат `try_register`, що губить помилку. Правила блоків з SPEC, розділ "Керування" (зокрема виняток для `ІНАКШЕ` на тому ж рядку). `ПЕРЕРВИ`/`ДАЛІ` поза циклом і `ПОВЕРНИ` поза функцією (поки що за старими словами) є синтаксичними помилками; приклад калькулятора виправити. `ЯКЩО`, `ДЛЯ`, `ПОКИ` стають операторами без значення. Виклики ланцюжаться. Незавершене введення в інтерактивному режимі продовжується.
  - Done when: тести перевіряють повідомлення, рядок і колонку для типових помилок.
  - Check: `python -m unittest test.test_syntax_errors`

## feat: language 3.0

- [x] feat: rename the words to match Udav
  - Do: таблиця зі SPEC, розділ "Слова мови", в одному місці коду; старі слова без псевдонімів. `ПІДКЛЮЧИ` замість `ОТРИМАТИ`/`ЗАПУСК` стає оператором за SPEC, розділ "Імпорт". `ЦІЛЕ`, `ДІЙСНЕ`, `РЯДОК`, `ВИПАДКОВЕ`, `ДОВЖИНА` для рядків. Оновити `test/run/` і тести. `СЕРЕД` і `ПЕРЕКОНАЙСЯ` лише резервуються: їхню поведінку додає задача про цикли.
  - Done when: тести покривають кожне слово й вбудовану назву, повторне, вкладене та циклічне підключення.
  - Check: `python -m unittest test.test_words`
- [x] feat: add booleans and python-like logic
  - Do: SPEC, розділ "Значення": логічний тип, істинність, `ТА`/`АБО`/`НЕ`, пріоритет, `==` для всіх значень, порівняння рядків, допустимі типи операторів (`-` і `*` для списків прибрати, `+` не змінює оригінал), `%`.
  - Done when: тести покривають таблицю типів і коротке обчислення.
  - Check: `python -m unittest test.test_values`
- [x] feat: add lexical scope and assignment
  - Do: SPEC, розділ "Змінні та область видимості".
  - Done when: тести покривають замикання, зміну зовнішньої змінної, присвоєння неоголошеній.
  - Check: `python -m unittest test.test_scope`
- [x] feat: add indexing and the for-each loop
  - Do: `х[і]` замість `список / індекс`, `ДЛЯ х СЕРЕД`, крок 0 є помилкою, `ПЕРЕКОНАЙСЯ`.
  - Done when: тести покривають списки, рядки, від'ємний і хибний індекс, `ПЕРЕРВИ`/`ДАЛІ` в обох циклах.
  - Check: `python -m unittest test.test_loops`
- [x] fix: never show a python traceback
  - Do: SPEC, розділ "Помилки": хибні типи й аргументи всіх операторів і вбудованих, степінь нуля, рекурсія (щонайменше 1000 викликів Basil), переповнення, кінець вводу, Ctrl+C. Функція без `ПОВЕРНИ` повертає `НІЧОГО`, значення 0 повертається й перериває виконання.
  - Done when: тести проходять перелічені випадки й перевіряють, що в stderr немає `Traceback (most recent call last)`.
  - Check: `python -m unittest test.test_errors`

## feat: tooling

- [x] feat: add the formatter
  - Do: `basil format` за SPEC, розділ "Форматер"; `editorconfig.py` з `../Udav`.
  - Done when: тести покривають ідемпотентність, незмінність дерева на всіх `test/run/`, коментарі, `--check`, `--stdout`, `-`.
  - Check: `python -m unittest test.test_format`
- [x] feat: add test blocks and basil test
  - Do: SPEC, розділ "Тести"; за взірцем `../Udav/src/udav/runner.py`.
  - Done when: тести покривають вивід, `--filter`, коди виходу, відмову запускати й підключати тестовий файл.
  - Check: `python -m unittest test.test_blocks`
- [x] feat: add a language server
  - Do: `basil lsp` за SPEC, розділ "Мовний сервер"; обрамлення протоколу за взірцем `../Udav/src/udav/lsp.py`. Імпорт модуля лише для цієї команди.
  - Done when: тести ведуть діалог через stdin/stdout для кожної можливості, колонки в одиницях UTF-16.
  - Check: `python -m unittest test.test_lsp`

## docs: basil 3.0

- [x] docs: rewrite the readme and the site for 3.0
  - Do: README, CONTRIBUTING, `website/` і `website/basil.tmLanguage.json`. Читач, людина чи AI, має зрозуміти з сайту все про користування Basil, не заглядаючи в код. Обидві мови (корінь українською, `en/`).
  - Do: структура й бічна панель як у `../Udav/website` та `../Nickel/website`: `getting-started/` (index, installation, first-program, tutorial, command-line), `language/` (index, values-and-types, operators, strings, control-flow, functions, lists, modules), `tools/` (running, testing, format, errors, editors), `reference/` (keywords, built-ins, grammar, differences з переходом з 2.0, limitations, compatibility). Старі сторінки `start/`, `guide/` прибрати.
  - Do: перша сторінка `index.mdx` така ж, як у Udav і Nickel: `template: splash`, `hero` з tagline, логотипом і двома кнопками (почати, встановити з releases), приклад коду, його вивід і чотири картки `CardGrid`.
  - Do: кожне слово, вбудована назва (аргументи, результат, помилки), оператор, команда, параметр і код виходу описані з прикладом; факти брати з поведінки `src/basil/`, а не лише зі SPEC. Розширення VS Code для 3.0 ще немає: `tools/editors` описує `basil lsp` і каже це прямо. У README лишити подяку `py-myopl-code`: код походить від нього. Favicon і логотип відповідають `assets/`. `test/test_docs.py` перевіряє приклади коду, як у `../Udav/test/test_docs.py`.
  - Done when: усі перелічені сторінки є обома мовами; у документації немає старих слів поза сторінкою переходу; сайт збирається (`npm --prefix website run build`).
  - Check: `python -m unittest test.test_docs`

## chore: release 3.0.0

- [ ] chore: add release packaging for 3.0.0
  - Do: `tools/build.py`, `tools/basil.cmd`, `nfpm.yaml`, `pyproject.toml`, `.gitattributes`, `.github/workflows/release.yml` за взірцем `../Udav`; перевірки на одному Linux-раннері. Версія `3.0.0`. `test/test_build.py`, як в `../Udav`.
  - Done when: `dist/basil.pyz` запускає програму й тести; тести перевіряють вміст архівів і запуск програми через `.pyz`.
  - Check: `python -m unittest test.test_build`
