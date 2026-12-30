import re


EPSILON_SYMBOLS = {"ε", "ϵ", "epsilon", "EPSILON", "λ"}


def parse_productions(productions):
    """
    Convert production rules into a dictionary.

    Accepted examples:
        S -> AB
        S -> a
        S -> AB | a
        A -> a | b

    Productions can be supplied as a list of strings.
    """
    if not isinstance(productions, list) or not productions:
        raise ValueError("Production rules must be a non-empty list.")

    grammar = {}

    for rule in productions:
        if not isinstance(rule, str) or "->" not in rule:
            raise ValueError(
                f"Invalid production rule: {rule!r}. Use 'A -> ...'."
            )

        left, right = rule.split("->", 1)
        left = left.strip()
        right = right.strip()

        if not left or not re.fullmatch(r"[A-Z][A-Za-z0-9_]*", left):
            raise ValueError(
                f"Invalid non-terminal on the left side: {left!r}."
            )

        if not right:
            raise ValueError(
                f"Production for {left} cannot be empty. Use ε explicitly."
            )

        alternatives = [part.strip() for part in right.split("|")]

        if any(not part for part in alternatives):
            raise ValueError(
                f"Empty alternative in production: {rule!r}."
            )

        grammar.setdefault(left, []).extend(alternatives)

    return grammar



def validate_cfg(grammar, start_symbol):
    """
    Validate a context-free grammar.

    Grammar format:
        {
            "S": ["AB", "a"],
            "A": ["a"],
            "B": ["b"]
        }

    Convention:
        - Uppercase-leading symbols are non-terminals.
        - Lowercase characters and digits may be terminals.
        - Epsilon must appear as a standalone production.
    """
    if not isinstance(grammar, dict) or not grammar:
        raise ValueError("Grammar must contain production rules.")

    if not isinstance(start_symbol, str) or start_symbol not in grammar:
        raise ValueError("The start symbol must be a defined non-terminal.")

    non_terminals = set(grammar.keys())
    errors = []
    production_count = 0

    # Validate left-hand sides and production lists.
    for lhs, alternatives in grammar.items():
        if not isinstance(lhs, str) or not re.fullmatch(
            r"[A-Z][A-Za-z0-9_]*", lhs
        ):
            errors.append(f"Invalid non-terminal: {lhs!r}.")
            continue

        if not isinstance(alternatives, list) or not alternatives:
            errors.append(f"{lhs} must have at least one production.")
            continue

        for rhs in alternatives:
            production_count += 1

            if not isinstance(rhs, str) or not rhs.strip():
                errors.append(f"{lhs} has an empty production.")
                continue

            rhs = rhs.strip()

            # Epsilon is permitted only as a complete alternative.
            if rhs in EPSILON_SYMBOLS:
                continue

            if any(symbol in rhs for symbol in EPSILON_SYMBOLS):
                errors.append(
                    f"Use an epsilon symbol alone in {lhs} -> {rhs}."
                )
                continue

            # Remove known non-terminals before checking remaining symbols.
            remaining = rhs

            for non_terminal in sorted(
                non_terminals, key=len, reverse=True
            ):
                remaining = remaining.replace(non_terminal, " ")

            # Reject uppercase-leading symbols not defined in the grammar.
            undefined = re.findall(
                r"[A-Z][A-Za-z0-9_]*",
                remaining
            )

            if undefined:
                errors.append(
                    f"Undefined non-terminal(s) in {lhs} -> {rhs}: "
                    + ", ".join(undefined)
                    + "."
                )

    if errors:
        raise ValueError(" ".join(errors))

    # Collect terminals after validation.
    terminals = set()

    for alternatives in grammar.values():
        for rhs in alternatives:
            rhs = rhs.strip()

            if rhs in EPSILON_SYMBOLS:
                continue

            remaining = rhs

            for non_terminal in sorted(
                non_terminals, key=len, reverse=True
            ):
                remaining = remaining.replace(non_terminal, "")

            terminals.update(remaining)

    return {
        "valid": True,
        "start_symbol": start_symbol,
        "non_terminals": sorted(non_terminals),
        "terminals": sorted(terminals),
        "production_count": production_count,
    }


def grammar_to_list(grammar):
    """
    Convert a grammar dictionary into readable production strings.
    """
    return [
        f"{lhs} -> {' | '.join(alternatives)}"
        for lhs, alternatives in grammar.items()
    ]


def get_cfg_info(productions, start_symbol):
    """
    Parse and validate a CFG, returning its details.
    """
    grammar = parse_productions(productions)
    info = validate_cfg(grammar, start_symbol)

    return {
        "grammar": grammar,
        "productions": grammar_to_list(grammar),
        **info,
    }



def check_string_cyk(grammar, start_symbol, input_string):
    """Check string membership using CYK for CNF grammars."""

    if not isinstance(grammar, dict) or not grammar:
        raise ValueError("Grammar must contain production rules.")

    if start_symbol not in grammar:
        raise ValueError("The start symbol must be a defined non-terminal.")

    if not isinstance(input_string, str):
        raise ValueError("Input string must be a string.")

    if any(not isinstance(lhs, str) or not isinstance(rhs_list, list)
           for lhs, rhs_list in grammar.items()):
        raise ValueError("Grammar must map non-terminals to lists of strings.")

    non_terminals = set(grammar)

    # Match the naming convention used by chomsky_normal_form.py.
    def tokenize_rhs(rhs):
        rhs = rhs.strip()

        if rhs in EPSILON_SYMBOLS:
            return []

        tokens = []
        i = 0

        while i < len(rhs):
            char = rhs[i]

            if char.isascii() and char.isupper():
                symbol = char
                i += 1

                while i < len(rhs) and rhs[i] == "'":
                    symbol += "'"
                    i += 1

                tokens.append(symbol)

            else:
                tokens.append(char)
                i += 1

        return tokens

    terminal_rules = {}
    binary_rules = {}
    allows_epsilon = False

    for lhs, alternatives in grammar.items():
        for rhs in alternatives:
            if not isinstance(rhs, str):
                raise ValueError(f"Production for {lhs} must be a string.")

            rhs = rhs.strip()

            if rhs in EPSILON_SYMBOLS:
                if lhs == start_symbol:
                    allows_epsilon = True
                continue

            tokens = tokenize_rhs(rhs)

            if len(tokens) == 1 and tokens[0] not in non_terminals:
                terminal_rules.setdefault(tokens[0], set()).add(lhs)

            elif len(tokens) == 2 and all(
                symbol in non_terminals for symbol in tokens
            ):
                binary_rules.setdefault(tuple(tokens), set()).add(lhs)

            else:
                raise ValueError(
                    f"Production {lhs} -> {rhs} is not in CNF. "
                    "Use A -> BC or A -> a."
                )

    if input_string == "":
        return {
            "accepted": allows_epsilon,
            "input": input_string,
            "message": (
                "The empty string is accepted."
                if allows_epsilon
                else "The empty string is rejected."
            ),
        }

    n = len(input_string)
    table = [[set() for _ in range(n + 1)] for _ in range(n)]

    for i, terminal in enumerate(input_string):
        table[i][1] = terminal_rules.get(terminal, set()).copy()

    for length in range(2, n + 1):
        for start in range(n - length + 1):
            for split in range(1, length):
                left_symbols = table[start][split]
                right_symbols = table[start + split][length - split]

                for left_symbol in left_symbols:
                    for right_symbol in right_symbols:
                        parents = binary_rules.get(
                            (left_symbol, right_symbol), set()
                        )
                        table[start][length].update(parents)

    accepted = start_symbol in table[0][n]

    return {
        "accepted": accepted,
        "input": input_string,
        "message": (
            "The string belongs to the language."
            if accepted
            else "The string does not belong to the language."
        ),
    }
