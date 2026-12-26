"""basil format: rewrite the white space between tokens, keeping every line break."""

from dataclasses import dataclass

from .lexer import (
    TT_COMMA,
    TT_COMMENT,
    TT_EOF,
    TT_FLOAT,
    TT_IDENTIFIER,
    TT_INT,
    TT_KEYWORD,
    TT_LPAREN,
    TT_LSQUARE,
    TT_MINUS,
    TT_NEWLINE,
    TT_PLUS,
    TT_RPAREN,
    TT_RSQUARE,
    TT_STRING,
    Lexer,
)
from .parser import BLOCK_ENDS, Parser

_VALUE_TYPES = (TT_IDENTIFIER, TT_INT, TT_FLOAT, TT_STRING, TT_RPAREN, TT_RSQUARE)
# КІНЕЦЬ closes an anonymous function, which is a value too.
_VALUE_WORDS = ("ПРАВДА", "НЕПРАВДА", "НІЧОГО", "КІНЕЦЬ")


@dataclass
class Options:
    indent: str = "    "
    end_of_line: str = "\n"
    insert_final_newline: bool = True
    trim_trailing_whitespace: bool = True


def format_source(name, source, options):
    """Return the formatted text and None, or None and the syntax error.

    The lines of the source must end with "\\n".
    """
    tokens, error = Lexer(name, source).make_tokens()
    if not error:
        error = Parser([tok for tok in tokens if tok.type != TT_COMMENT]).parse()[1]
    if error:
        return None, error

    out = []
    previous = None
    unary = False
    for atom in _atoms(tokens):
        breaks = min(atom.pos_start.ln - previous.pos_start.ln, 3) if previous else 0
        if breaks or not previous:
            out.append("\n" * breaks + options.indent * atom.depth)
        elif atom.type == TT_COMMENT:
            out.append("  ")
        elif not unary and _space(previous, atom):
            out.append(" ")
        text = atom.pos_start.ftxt[atom.pos_start.idx : atom.pos_end.idx]
        if atom.type == TT_COMMENT and options.trim_trailing_whitespace:
            text = text.rstrip()
        out.append(text)
        unary = atom.type in (TT_PLUS, TT_MINUS) and (
            bool(breaks) or not previous or not _ends_value(previous)
        )
        previous = atom
    if out and options.insert_final_newline:
        out.append("\n")
    return "".join(out).replace("\n", options.end_of_line), None


def _atoms(tokens):
    """Return what gets printed, with the comments placed in their blocks."""
    for tok, following in zip(tokens, tokens[1:]):
        if tok.type == TT_COMMENT:
            tok.depth = following.depth
    atoms = [
        tok
        for tok in tokens
        if tok.type != TT_EOF and (tok.type, tok.value) != (TT_NEWLINE, "\n")
    ]
    # A comment before the end of a block belongs outside unless it was indented deeper.
    closer = None
    for atom in reversed(atoms):
        if atom.type != TT_COMMENT:
            ends = atom.type == TT_KEYWORD and atom.value in BLOCK_ENDS
            closer = atom if ends else None
        elif closer and atom.pos_start.col <= closer.pos_start.col:
            atom.depth = closer.depth
    return atoms


def _ends_value(tok):
    if tok.type == TT_KEYWORD:
        return tok.value in _VALUE_WORDS
    return tok.type in _VALUE_TYPES


def _space(previous, atom):
    closing = atom.type in (TT_RPAREN, TT_RSQUARE, TT_COMMA)
    if closing or (atom.type, atom.value) == (TT_NEWLINE, ";"):
        return False
    if previous.type in (TT_LPAREN, TT_LSQUARE):
        return False
    if atom.type in (TT_LPAREN, TT_LSQUARE):
        anonymous = (previous.type, previous.value) == (TT_KEYWORD, "ФУНКЦІЯ")
        return not (anonymous or _ends_value(previous))
    return True
