---
title: Grammar
description: The full syntax of Basil in EBNF.
---

`{ x }` means "zero or more", `[ x ]` "optional", `|` "or". `NL` is a new line or `;`. A comment from `#` to the end of the line is skipped.

```ebnf
program     = { NL } [ top { NL { NL } top } ] { NL } ;
top         = "ПІДКЛЮЧИ" STRING | test | statement ;
test        = "ТЕСТ" STRING "ТОДІ" body ;                 (* only *.test.basil *)

statement   = "ЗМІННА" NAME "=" expr
            | NAME "=" expr
            | "ПЕРЕКОНАЙСЯ" expr [ "," expr ]
            | "ПОВЕРНИ" [ expr ]                          (* only in a function *)
            | "ПЕРЕРВИ" | "ДАЛІ"                          (* only in a loop *)
            | if | for | while | expr ;

block       = NL { NL } [ statement { NL { NL } statement } { NL } ] ;
body        = block "КІНЕЦЬ" | statement ;

if          = "ЯКЩО" expr "ТОДІ" branch
              { "А_ЯКЩО" expr "ТОДІ" branch }
              [ "ІНАКШЕ" ( statement | block ) ]
              [ "КІНЕЦЬ" ] ;
branch      = block | statement ;
(* Once an earlier branch is a block, NL may also follow a one-statement branch
   before А_ЯКЩО, ІНАКШЕ and КІНЕЦЬ. *)
(* КІНЕЦЬ is needed when any branch is a block; an ІНАКШЕ with a statement
   on the same line closes ЯКЩО without КІНЕЦЬ. *)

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
NAME        = ( letter | "_" ) { letter | digit | "_" } ;  (* Latin and Ukrainian letters *)
```

```basil run
ФУНКЦІЯ f(a) -> a + 1
ДРУКУЙ(f(1) * -2 ^ 2)
```

```text
-8
```
