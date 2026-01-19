""" a mathematical expression language"""
import re

from Evaluator import evaluate
from Parser import parse_program

# Token types
TOKEN_TYPES = {
    "SKIP": r'[ \t]+',
    "COMMENT": r'\#.*',
    "NUMBER": r'\d+(?:\.\d+)?',
    "IDENT": r'[A-Za-z_][A-Za-z0-9_]*',
    "PLUS": r'\+',
    "MINUS": r'\-',
    "MUL": r'\*',
    "DIV": r'/',
    "LPAREN": r'\(',
    "RPAREN": r'\)',
    "EQUAL": r'=',
    "COMMA": r',',
    "NEWLINE": r'\n'
    # 'SPACE': r' '
}

# Keywords
KEYWORDS = {
    'let': 'LET'
}


def tokenizer(text):
    tokens = []
    position = 0

    token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_TYPES.items())
    compiled = re.compile(token_regex)

    try:
        while position < len(text):
            match = compiled.match(text, position)
            if not match:
                raise SyntaxError(f"Unexpected character: {text[position]} at position {position}")
            type_ = match.lastgroup
            value = match.group(type_)

            # Numbers
            if type_ == 'NUMBER':
                num_val = float(value) if '.' in value else int(value)
                tokens.append((type_, num_val))

            # identifiers or keywords
            elif type_ == 'IDENT':
                if value in KEYWORDS:
                    tokens.append((KEYWORDS[value], value))
                else:
                    tokens.append(("IDENT", value))

            # Operators and punctuations
            elif type_ in ['PLUS', 'MINUS', 'MUL', 'DIV', 'LPAREN', 'RPAREN', 'EQUAL', 'COMMA']:
                tokens.append((type_, value))

            # Whitespace, comments, newlines
            elif type_ in ['SKIP', 'COMMENT', 'NEWLINE']:
                pass

            position = match.end()
    except Exception as err:
        print(f"CalcScript >> \033[91m{err}\033[0m")

    return tokens


if __name__ == "__main__":
    code = ''
    print("Welcome to CalcScript. A small language that can evaluate simple mathematical expression.\n"
          "Built in functions (sqrt, pow, log, cos, sin, tan).\n"
          "'run' to execute and 'exit/quit' to close the program\n" + "-------------------------"*5)

    while True:

        string = input("CalcScript >> ")
        if string.lower().strip() == "exit":
            break
        elif string.lower().strip() == "run" or string.lower().strip() == "quit":
            try:
                result = evaluate(parse_program(tokenizer(code)))
                print(f"CalcScript >> {result}")
                code = ''
            except Exception as e:
                print(f"CalcScript >> \033[91m{e}\033[0m")
            finally:
                code = ''
        else:
            code += string + '\n'
