---
title: Граматика
description: Повний синтаксис Basil у формі EBNF.
---

У записі `{ x }` означає «нуль чи більше», `[ x ]` «необов'язково», `|` «або». `NL` це новий рядок або `;`. Коментар від `#` до кінця рядка пропускається.

```ebnf
program     = { NL } [ top { NL { NL } top } ] { NL } ;
top         = "ПІДКЛЮЧИ" STRING | test | statement ;
test        = "ТЕСТ" STRING "ТОДІ" body ;                 (* лише *.test.basil *)

statement   = "ЗМІННА" NAME "=" expr
            | NAME "=" expr
            | "ПЕРЕКОНАЙСЯ" expr [ "," expr ]
            | "ПОВЕРНИ" [ expr ]                          (* лише у функції *)
            | "ПЕРЕРВИ" | "ДАЛІ"                          (* лише в циклі *)
            | if | for | while | expr ;

block       = NL { NL } [ statement { NL { NL } statement } { NL } ] ;
body        = block "КІНЕЦЬ" | statement ;

if          = "ЯКЩО" expr "ТОДІ" branch
              { "А_ЯКЩО" expr "ТОДІ" branch }
              [ "ІНАКШЕ" ( statement | block ) ]
              [ "КІНЕЦЬ" ] ;
branch      = block | statement ;
(* Коли котрась із попередніх гілок була блоком, перед А_ЯКЩО, ІНАКШЕ та КІНЕЦЬ
   можуть стояти NL і після гілки з одним оператором. *)
(* КІНЕЦЬ потрібен, коли якась гілка є блоком; ІНАКШЕ з оператором
   у тому ж рядку закриває ЯКЩО без КІНЕЦЬ. *)

for         = "ДЛЯ" NAME "=" expr "ДО" expr [ "КРОК" expr ] "ТОДІ" body
            | "ДЛЯ" NAME "СЕРЕД" expr "ТОДІ" body ;
while       = "ПОКИ" expr "ТОДІ" body ;

expr        = and { "АБО" and } ;
and         = not { "ТА" not } ;
not         = "НЕ" not | comparison ;
comparison  = sum { ( "==" | "!=" | "<" | ">" | "<=" | ">=" ) sum } ;
sum         = term { ( "+" | "-" ) term } ;
term        = factor { ( "*" | "/" | "%" ) factor } ;
factor      = ( "+" | "-" ) factor | power ;
power       = call { "^" factor } ;
call        = atom { "(" [ expr { "," expr } ] ")" | "[" expr "]" } ;
atom        = INT | FLOAT | STRING | NAME
            | "ПРАВДА" | "НЕПРАВДА" | "НІЧОГО"
            | "(" expr ")" | "[" [ expr { "," expr } ] "]"
            | function ;
function    = "ФУНКЦІЯ" [ NAME ] "(" [ NAME { "," NAME } ] ")"
              ( "->" expr | block "КІНЕЦЬ" ) ;

INT         = digit { digit } ;
FLOAT       = digit { digit } "." { digit } ;
STRING      = '"' { char | "\n" | "\t" | '\"' | "\\" } '"' ;
NAME        = ( letter | "_" ) { letter | digit | "_" } ;  (* латинські й українські літери *)
```

```basil run
ФУНКЦІЯ ф(а) -> а + 1
ДРУКУЙ(ф(1) * -2 ^ 2)
```

```text
-8
```
