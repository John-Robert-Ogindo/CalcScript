import math

# from CalcScript import BUILTIN_FUNCTIONS
# Built-In Function
BUILTIN_FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "abs": abs,
    "pow": math.pow
}

variables = {}  # variable storage.


def evaluate(ast_list):
    """Evaluate a list of AST statements. Returns the value of the last expression"""
    last_value = None
    for node in ast_list:
        last_value = eval_node(node, variables)
    return last_value


def eval_node(node, env):
    node_type = node["type"]

    try:
        # NUMBER
        if node_type == "number":  # the AI used variable as a node type but in the parser we used number
            return node["value"]

        # VARIABLE
        if node_type == "variable":
            name = node["name"]
            if name not in env:
                raise NameError(f"Undefined variable: {name}")
            return env[name]

        # ASSIGNMENT
        if node_type == "assign":
            value = eval_node(node["value"], env)
            env[node["name"]] = value
            return value

        # BINARY OPERATIONS
        if node_type == "binary":
            left = eval_node(node["left"], env)
            right = eval_node(node["right"], env)
            op = node["op"]

            if op == "+":
                return left + right
            if op == "-":
                return left - right
            if op == "*":
                return left * right
            if op == "/":
                return left / right
            raise RuntimeError(f'Unknown operator: {op}')

        # BUILT_IN FUNCTIONS
        if node_type == "call":
            func_name = node["name"]
            if func_name not in BUILTIN_FUNCTIONS:
                raise NameError(f"unknown function {func_name}")
            func = BUILTIN_FUNCTIONS[func_name]
            # evaluate the arguments
            args = [eval_node(arg, env) for arg in node["args"]]
            try:
                return func(*args)
            except TypeError:
                raise TypeError(f"Invalid arguments for function '{func_name}': {args}")

        raise RuntimeError(f"Unknown node type: {node_type}")
    except Exception as e:
        return f"\033[91m{e}\033[0m"
