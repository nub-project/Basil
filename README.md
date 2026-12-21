# Basil

<p align='center'>
  <img src='assets/icon/icon.png' alt='Basil icon' style="width:50%">
</p>

**_Programming language Basil_** is a simple and uncomplicated open source programming language created by modifying the code of another educational project called [py-myopl-code] (https://github.com/davidcallanan/py-myopl-code).

Its syntax is deliberately made as simple and concise as possible, without unnecessary complexity. The goal of Basil is to return to the roots of programming and to remember how to program without frameworks and libraries, using only standard constructs of conditional statements, loops, and simple functions.

**_Due to its basic nature and tribute to the past, code in Basil is traditionally written in the PascalCase style._**

**_Quick transition between sections:_**

## Programming language Basil

### Installation

To start the Basil interpreter, you will need to do one of the following:

**_1. Compile the interpreter_** (this will give you more options in the future)

**_2. Run the interpreter without compiling_** (this is also suitable if you just want to try the Basil language and do not want to install or compile files)

**_1. Compile the interpreter_**.

Compiling the interpreter is necessary to get the basil executable. To do this, follow these steps:

1. Clone the repository from GitHub:

```bash
git clone https://github.com/nub-project/Basil.git
```

2. Change to the project folder:

```bash
cd Basil/'Programming Language'/src
```

3. Install the package pyinstaller:

```bash
pip install pyinstaller
```

4. Run the compilation:

```bash
pyinstaller -F -n basil shell.py
```

After compilation is complete, the basil executable file will be created in the project folder. After initialization, this file can be used to run programs in the Basil language from any folder.

**_2. Run the interpreter without compilation_**

To run the interpreter without compiling, run the following command in the project folder:

1. Clone the repository from GitHub:

```bash
git clone https://github.com/nub-project/Basil.git
```

2. Change to the project folder:

```bash
cd Basil/'Programming Language'/src
```

3. Run the interpreter

```bash
python shell.py
```

This command will start the Basil interpreter in the project folder. You can write and run the program without compiling the interpreter.

#### Initialization

Initializing the Basil interpreter is necessary to be able to use it from any folder on your computer. To do this, do the following:

1. Open the compiled interpreter file

```bash
./basil
```

2. Use the following command:

```python
ІНІЦІАЛІЗАЦІЯ
```

3. Shut down the interpreter:

```python
ВИХІД
```

After the interpreter is initialized, the basil file will be copied to the folder with other utilities, which will make it possible to use it to run programs in the Basil language from any folder.

#### Denialization

You need to deinitialize the Basil interpreter if you no longer plan to use it. To do this, follow these steps:

1. Open the interpreter

```bash
basil
```

2. Use the following command:

```python
ДЕІНІЦІАЛІЗАЦІЯ
```

3. Shut down the interpreter:

```python
ВИХІД
```

This will remove Basil from the utilities folder, but leave it in the project folder, so you can use it later if you want to.

### Syntax.

I've tried to make the Basil syntax simple and easy to understand for beginners, but powerful and flexible for advanced developers. So let's get down to business with the language.

**_Creating comments_**

```python
# This is a comment, the interpreter does not see it
```

**_Display text on the screen_**

```python
# Plain text output
ДРУК("Привіт, Світ!")

# Outputting a variable
ЗМІННА А = 10
ДРУК(А)
```

**_Declaration of variables_**

```python
# Integer variable
ЗМІННА А = 10

# Float variable
ЗМІННА Б = 10.5

# String variable
ЗМІННА В = "Рядок"

# Boolean variable
ЗМІННА Г = правда

```

**_User input_**

```python
# The string is written
ЗМІННА А = ВВІД()

# The number is written
ЗМІННА Б = ввід_числа()
```

**_Оголошення масивів_**

```python
# Declaring an array of integers
ЗМІННА А = [0, 1]

# Declaring an array of real numbers
ЗМІННА Б = [0.5, 1.001]

# Declaring an array of strings
ЗМІННА В = ["привіт", "світ"]

# Declaring an array of Boolean expressions
ЗМІННА Г = [правда, правда, брехня]

```

**_If, else if, and else conditions_**

```python
# Condition if the record is in one line
ЯКЩО А < 5 ТОДІ; ДРУК("А < 5")

# Condition if full record
ЯКЩО А < 5 ТОДІ
    ДРУК("А < 5")

# If-else condition record in one line
ЯКЩО А < 5 ТОДІ; ДРУК("А < 5")  ІНАКШЕ ДРУК("А > 8")

# If-else condition full record
ЯКЩО А < 5 ТОДІ
    ДРУК("А < 5")
ІНАКШЕ ДРУК("А > 8")

# If-else_if-else record in one line
ЯКЩО А < 5 ТОДІ; ДРУК("А < 5") ІНАКШЕ_ЯКЩО А > 5 також А < 8 ТОДІ; ДРУК("А < 5 і А > 8") ІНАКШЕ ДРУК("А > 8")

# Condition if_elif_else full record
ЯКЩО А < 5 ТОДІ
    ДРУК("А < 5")
ІНАКШЕ_ЯКЩО А > 5 також А < 8 ТОДІ
    ДРУК("А < 5 і А > 8")
ІНАКШЕ ДРУК("А > 8")
```

**_Declaring a while loop_**

```python
# An example of a while loop in a single-line version
ЗМІННА Лічильник = 0
ПОКИ Лічильник < 10 ТОДІ ЗМІННА Лічильник = Лічильник + 1; ДРУК(Лічильник)

# An example of a while loop in a scheduled version
ЗМІННА Лічильник = 0
ПОКИ Лічильник < 10 ТОДІ
    ЗМІННА Лічильник = Лічильник + 1
    ДРУК(Лічильник)
КІНЕЦЬ
```

**\*Declaring a for loop**

```python
# An example of a for loop in the version for one line
ДЛЯ Лічильника = 0 ДО 10 ТОДІ ДРУК(л)

# An example of a for loop in the painted version
ДЛЯ Лічильника = 0 ДО 10 ТОДІ
    ДРУК("Привіт, Світ!")
КІНЕЦЬ
```

**_Declaring a function_**

```python
# The simplest functions that can be written in one line are written like this:
ФУНКЦІЯ Привіт_світ() -> ДРУК("Привіт, світ!")

# Functions that cannot be written in one line are written like this:
ФУНКЦІЯ ПривітСвіт()
	ЗМІННА Рази = ввід_числа()
	ДРУК(Рази)
	ДЛЯ Лічильник = 0 ДО Рази ТОДІ
		ДРУК("Привіт, Світ!")
	КІНЕЦЬ
КІНЕЦЬ
```

### Code examples

**_Guess the Number mini-game in which the user guesses the number that the program has guessed. The number of attempts is set by the user._**

```python
ФУНКЦІЯ Гра(КількістьСпроб, ВиграшнеЧисло)
    ДЛЯ спроба = 0 ДО КількістьСпроб ТОДІ
        ДРУК("Введіть будь ласка число від 1 до 10:")
        ЗМІННА КористувацькеЧисло = ввід_числа()
        ЯКЩО КористувацькеЧисло < ВиграшнеЧисло ТОДІ
            ДРУК("Переможне число більше")
        ІНАКШЕ_ЯКЩО КористувацькеЧисло > ВиграшнеЧисло ТОДІ
            ДРУК("Переможне число менше")
        ІНАКШЕ_ЯКЩО КористувацькеЧисло == ВиграшнеЧисло ТОДІ
            ДРУК("Ви виграли!")
            ПОВЕРНУТИ 0
        ІНАКШЕ ПРОДОВЖУВАТИ
    КІНЕЦЬ
    ДРУК("Ви програли")
    ДРУК("Виграшне число: ")
    ДРУК(ВиграшнеЧисло)
КІНЕЦЬ

ДРУК("Скільки ви хочете спроб:")
ЗМІННА КількістьСпроб = ввід_числа()
Гра(КількістьСпроб, 4)
```

**_The simplest possible console calculator that performs arithmetic operations. The user selects an operation, enters numbers, and gets the result. The program asks the user if he or she wants to continue the calculation._**

```python
ФУНКЦІЯ Калькулятор()
    ДРУК("Введіть перше число: ")
    ЗМІННА А = ввід_числа()
    ДРУК("Введіть дію (0 - додавання; 1 - віднімання; 2 - множення; 3 - ділення; 4 - степінь): ")
    ЗМІННА Дія = ввід_числа()
    ДРУК("Введіть друге число: ")
    ЗМІННА Б = ввід_числа()

    ЯКЩО Дія == 0 ТОДІ
        ЗМІННА Результат = А + Б
    ІНАКШЕ_ЯКЩО Дія == 1 ТОДІ
        ЗМІННА Результат = А - Б
    ІНАКШЕ_ЯКЩО Дія == 2 ТОДІ
        ЗМІННА Результат = А * Б
    ІНАКШЕ_ЯКЩО Дія == 3 ТОДІ
        ЗМІННА Результат = А / Б
    ІНАКШЕ_ЯКЩО Дія == 4 ТОДІ
        ЗМІННА Результат = А ^ Б
    ІНАКШЕ ДРУК("Схоже я не знаю такої дії, вибачте")

    ДРУК("Результат: ")
    ДРУК(Результат)

    ДРУК("Натисніть Enter щоб продовжити...")
    ВВІД()
    КІНЕЦЬ

ЗМІННА ЧиПрацює = 1

ПОКИ ЧиПрацює > 0 ТОДІ
    ДРУК("------------------------------------------------------")
    ДРУК("-----------------Простий Калькулятор------------------")
    ДРУК("------------------------------------------------------")
    ДРУК("-Для використання калькулятора виберіть одну з команд-")
    ДРУК("------------------------------------------------------")
    ДРУК("[0 - Обчислити вираз]")
    ДРУК("[1 - Вихід]")
    ДРУК("------------------------------------------------------")
    ДРУК("")
    ДРУК("Ваш вибір: ")
    ЗМІННА ВвідКористувача = ввід_числа()
    ЯКЩО ВвідКористувача == 0 ТОДІ
        Калькулятор()
    ІНАКШЕ_ЯКЩО ВвідКористувача == 1 ТОДІ
        ЗМІННА ЧиПрацює = 0
        ПОВЕРНУТИ 0
    ІНАКШЕ ДРУК("Не вірне число")
    ДРУК("")
    КІНЕЦЬ
```

### Interpreter commands

- **_ДОПОМОГА_** - shows all available commands for the interpreter terminal and the basic syntax of the language

- **_ЗАПУСК_** - runs the .basil file (example of use: **_ЗАПУСК("приклад.basil")_**)

- **_ЦТ_** - this folder. Shows the path to the current folder

- **_ЛФ_** - a list of files. Shows the contents of the current folder

- **_ЗТ_** - change folder. Changes the current folder

- **_СФ_** - create file. Creates a file in the current folder (example of use: **_СФ приклад.txt_**, if the extension is not specified, it will be set to .basil by default)

- **_ст_** - create folder. Creates a folder in the current one (example of use: ***СТ тестова*тека\_**)

- **_ОЧИСТИТИ_** - clears the interpreter terminal

- **_ВИХІД_** - closes the interpreter

- **_ВЕРСІЯ_** - shows the current version of Basil installed on your PC

- **_БАЗА_** - displays basic information about the state of the Basil

## Useful links

**_Custom IDE:_** [https://github.com/NikitaBerezhnyj/NUB_IDE](https://github.com/NikitaBerezhnyj/NUB_IDE)

**_Extensions for VS code:_** [https://github.com/nub-project/Basil_Language_Support_for_VS_Code](https://github.com/nub-project/Basil_Language_Support_for_VS_Code)

**_Project documentation:_** [https://nub-project-docs.netlify.app](https://nub-project-docs.netlify.app)
