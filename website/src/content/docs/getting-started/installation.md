---
title: Встановлення
description: Як встановити Basil з релізу на Linux, macOS і Windows або запустити з репозиторію.
---

Basil написаний на Python, тож збирати нічого не треба: завантажте файл зі [сторінки релізів](https://github.com/nub-project/Basil/releases). Файли, описані тут, є в релізах від версії 3.0.0. У їхніх назвах `X.Y.Z` означає номер версії.

## Вимоги

Потрібен Python 3.12 або новіший у `PATH`. **`PATH`** це список тек, у яких термінал шукає команди. Перевірте версію командою `python --version` на Windows або `python3 --version` на Linux і macOS. Жодних додаткових бібліотек Basil не потребує.

## Linux

Пакет для Debian, Ubuntu та похідних:

```bash
sudo apt-get install ./basil-vX.Y.Z-linux.deb
```

Пакет для Fedora та похідних:

```bash
sudo dnf install ./basil-vX.Y.Z-linux.rpm
```

Пакети вимагають системний `python3` версії 3.12 або новішої.

На інших дистрибутивах візьміть архів:

```bash
tar -xzf basil-vX.Y.Z-linux.tar.gz
sudo install -m 755 basil-vX.Y.Z-linux/basil.pyz /usr/local/bin/basil
```

## macOS

Системний `python3` може бути старішим за 3.12. Тоді спершу встановіть новіший Python, наприклад з [python.org](https://www.python.org/downloads/). Далі:

```bash
tar -xzf basil-vX.Y.Z-macos.tar.gz
sudo mkdir -p /usr/local/bin
sudo install -m 755 basil-vX.Y.Z-macos/basil.pyz /usr/local/bin/basil
```

## Windows

1. Розпакуйте `basil-vX.Y.Z-windows.zip` у постійну теку.
2. Додайте теку, де лежать `basil.cmd` і `basil.pyz`, до змінної `PATH`.
3. Відкрийте новий термінал.

`basil.cmd` викликає команду `python`, тож вона має бути в `PATH`.

## Лише `basil.pyz`

У релізі є й окремий файл `basil.pyz`. Він працює на кожній з цих систем без встановлення:

```bash
python basil.pyz програма.basil
```

На Linux і macOS пишіть `python3`.

## Перевірка

Збережіть цей рядок у файл `перевірка.basil`:

```basil title="перевірка.basil"
ДРУКУЙ("Готово")
```

Виконайте:

```bash
basil --version
```

```bash run
basil перевірка.basil
```

Перша команда покаже версію Basil, друга надрукує:

```text
Готово
```

## З репозиторію

```bash
git clone https://github.com/nub-project/Basil.git
cd Basil
python tools/basil.py test/run/hello_world.basil
```

Команда `python tools/basil.py` працює з кореня репозиторію.

Далі: [перша програма](/Basil/getting-started/first-program/). Якщо ви не встановлювали команду `basil`, а лише клонували репозиторій, пишіть `python tools/basil.py` там, де в документації стоїть `basil`.
