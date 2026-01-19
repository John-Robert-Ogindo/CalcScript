position = 0


def current(tokens):
    """Return current token or None"""
    return tokens[position] if position < len(tokens) else None


def consume(tokens, expected_type=None):
    """Consume current token and move forward."""
    global position
    tok = current(tokens)
    try:
        if tok is None:
            raise SyntaxError("Unexpected end of input")
        if expected_type and tok[0] != expected_type:
            raise SyntaxError(f'Expected {expected_type}, got {tok}')
    except Exception as e:
        return f"\033[91m{e}\033[0m"

    position += 1
    return tok


# ----------------
# program -> statement*
# statement -> LET IDENT '=' expression
#         | expression
# expression -> term ((PLUS|MINUS) term)*
# term       -> factor ((MUL|DIV) factor)*
# factor     -> NUMBER | IDENT | '('expression')'
# ---------------

def parse_program(tokens):
    """Parse multiple statements"""
    global position
    position = 0
    statements = []
    while position < len(tokens):
        tok = current(tokens)
        if tok and tok[0] == "COMMA":
            position += 1
            continue
        statements.append(parse_statement(tokens))
    return statements


def parse_statement(tokens):
    """Parse a statement"""
    tok = current(tokens)
    if tok and tok[0] == 'LET':
        return parse_assignment(tokens)
    # If the statement starts with IDENT and next token is EQUAL → invalid (no LET)
    if tok[0] == "IDENT":
        next_tok = tokens[position + 1] if (position + 1) < len(tokens) else None
        if next_tok and next_tok[0] == "EQUAL":
            raise SyntaxError(
                "Direct assignment without 'let' is not allowed. Use 'let variable = value'."
            )
    return parse_expression(tokens)


def parse_assignment(tokens):
    """"""
    consume(tokens, "LET")
    name = consume(tokens, "IDENT")[1]
    consume(tokens, "EQUAL")
    expr = parse_expression(tokens)
    return {"type": "assign", "name": name, "value": expr}


def parse_expression(tokens):
    node = parse_term(tokens)
    try:
        while True:
            tok = current(tokens)
            if tok and tok[0] in ['PLUS', 'MINUS']:
                op = consume(tokens)[1]
                right = parse_term(tokens)
                node = {"type": "binary", "op": op, "left": node, "right": right}
            else:
                break
    except Exception as e:
        return f"\033[91m{e}\033[0m"

    return node


def parse_term(tokens):
    """"""
    node = parse_factor(tokens)

    try:
        while True:
            tok = current(tokens)
            if tok and tok[0] in ['MUL', 'DIV']:
                op = consume(tokens)[1]
                right = parse_factor(tokens)
                node = {"type": "binary", "op": op, "left": node, "right": right}
            else:
                break
    except Exception as e:
        return f"\033[91m{e}\033[0m"
    return node


def parse_arguments(tokens):
    args = []

    # Empty argument list: ()
    if current(tokens)[0] == "RPAREN":
        return args

    # First argument
    args.append(parse_expression(tokens))

    # Additional args separated by commas
    while current(tokens) and current(tokens)[0] == "COMMA":
        consume(tokens, "COMMA")
        args.append(parse_expression(tokens))

    return args


def parse_factor(tokens):
    """"""
    tok = current(tokens)

    try:
        if tok is None:
            raise SyntaxError("Unexpected end of input in factor")
        # NUMBER
        if tok[0] == "NUMBER":
            consume(tokens)
            return {"type": "number", "value": tok[1]}
        # IDENTIFIER, FUNCTION
        elif tok[0] == "IDENT":
            name = tok[1]
            consume(tokens, "IDENT")

            # Check if function call: IDENT '('
            if current(tokens) and current(tokens)[0] == "LPAREN":
                consume(tokens, "LPAREN")
                args = parse_arguments(tokens)
                consume(tokens, "RPAREN")
                return {"type": "call", "name": name, "args": args}
            # Otherwise it's a variable
            return {"type": "variable", "name": name}
        # PARENTHESIS
        elif tok[0] == 'LPAREN':
            consume(tokens, "LPAREN")
            expr = parse_expression(tokens)
            consume(tokens, "RPAREN")
            return expr
        elif tok[0] == "MINUS":
            consume(tokens, "MINUS")
            factor = parse_factor(tokens)
            return {"type": "binary", "op": "*", "left": {"type": "number", "value": -1}, "right": factor}

        elif tok[0] == 'COMMA':
            raise SyntaxError("did it break")

        # else:
        #     raise SyntaxError(f'Unexpected token in factor: {tok}')
    except Exception as e:
        return f"\033[91m{e}\033[0m"
