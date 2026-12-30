
import re
from itertools import combinations


EPSILON_SYMBOLS = {"", "ε", "ϵ", "epsilon", "EPSILON", "eps", "λ", "@"}


# ---------------------------------------------------------
# 1. SYMBOL AND GRAMMAR UTILITIES
# ---------------------------------------------------------

def is_non_terminal(symbol):
    """A, S, A', A'', etc. are non-terminals."""
    return bool(re.fullmatch(r"[A-Z]+'*", symbol))


def tokenize_rhs(rhs):
    """
    Tokenize grammar symbols correctly.

    ABCD  -> ('A', 'B', 'C', 'D')
    A'B   -> ("A'", 'B')
    aAB   -> ('a', 'A', 'B')
    """
    rhs = re.sub(r"\s+", "", rhs.strip())

    if rhs in EPSILON_SYMBOLS:
        return ()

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

        elif (
            (char.isascii() and char.islower())
            or char.isdigit()
        ):
            tokens.append(char)
            i += 1

        else:
            raise ValueError(
                f"Invalid grammar symbol {char!r} in {rhs!r}. "
                "Use uppercase non-terminals with optional primes "
                "and lowercase letters or digits for terminals."
            )

    return tuple(tokens)


def parse_grammar(productions):
    """
    Parse productions such as:
        S -> AB | a
        A -> a | epsilon
    """
    if not isinstance(productions, (list, tuple)) or not productions:
        raise ValueError("Provide at least one grammar production.")

    grammar = {}

    for line in productions:
        if not isinstance(line, str) or "->" not in line:
            raise ValueError(f"Invalid production: {line!r}")

        lhs, rhs_text = line.split("->", 1)
        lhs = lhs.strip()

        if not is_non_terminal(lhs):
            raise ValueError(
                f"Invalid left-hand non-terminal: {lhs!r}"
            )

        grammar.setdefault(lhs, set())

        for alternative in rhs_text.split("|"):
            grammar[lhs].add(tokenize_rhs(alternative))

    return grammar


def all_symbols(grammar):
    symbols = set(grammar)

    for alternatives in grammar.values():
        for rhs in alternatives:
            symbols.update(rhs)

    return symbols


def fresh_symbol(used_symbols):
    """Return a unique uppercase non-terminal."""
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        candidate = letter

        while candidate in used_symbols:
            candidate += "'"

        used_symbols.add(candidate)
        return candidate

    raise ValueError("Could not generate a fresh non-terminal.")


def format_rhs(rhs):
    return "".join(rhs) if rhs else "ε"


def format_grammar(grammar):
    """Format productions consistently for the frontend."""
    result = []

    for lhs in sorted(grammar):
        alternatives = sorted(
            grammar[lhs],
            key=lambda rhs: (len(rhs), rhs)
        )

        if alternatives:
            result.append(
                f"{lhs} -> "
                + " | ".join(format_rhs(rhs) for rhs in alternatives)
            )

    return result


# ---------------------------------------------------------
# 2. FIND NULLABLE NON-TERMINALS
# ---------------------------------------------------------

def nullable_symbols(grammar):
    nullable = set()
    changed = True

    while changed:
        changed = False

        for lhs, alternatives in grammar.items():
            if lhs in nullable:
                continue

            for rhs in alternatives:
                if not rhs or all(
                    is_non_terminal(symbol)
                    and symbol in nullable
                    for symbol in rhs
                ):
                    nullable.add(lhs)
                    changed = True
                    break

    return nullable


# ---------------------------------------------------------
# 3. ELIMINATE EPSILON PRODUCTIONS
# ---------------------------------------------------------

def eliminate_epsilon(grammar, start_symbol):
    """
    Eliminate epsilon productions except S0 -> epsilon,
    when the original language contains the empty string.
    """
    nullable = nullable_symbols(grammar)
    result = {lhs: set() for lhs in grammar}

    for lhs, alternatives in grammar.items():
        for rhs in alternatives:
            nullable_positions = [
                i for i, symbol in enumerate(rhs)
                if (
                    is_non_terminal(symbol)
                    and symbol in nullable
                )
            ]

            # Generate every combination of nullable symbols
            # that can be omitted from this RHS.
            for count in range(len(nullable_positions) + 1):
                for removed_positions in combinations(
                    nullable_positions, count
                ):
                    removed = set(removed_positions)

                    new_rhs = tuple(
                        symbol
                        for i, symbol in enumerate(rhs)
                        if i not in removed
                    )

                    if new_rhs:
                        result[lhs].add(new_rhs)
                    elif lhs == start_symbol:
                        result[lhs].add(())

    return result


# ---------------------------------------------------------
# 4. ELIMINATE UNIT PRODUCTIONS
# ---------------------------------------------------------

def eliminate_unit_productions(grammar):
    """Eliminate A -> B productions."""
    result = {lhs: set() for lhs in grammar}

    for start in grammar:
        closure = {start}
        pending = [start]

        while pending:
            current = pending.pop()

            for rhs in grammar.get(current, set()):
                if (
                    len(rhs) == 1
                    and is_non_terminal(rhs[0])
                    and rhs[0] in grammar
                    and rhs[0] not in closure
                ):
                    closure.add(rhs[0])
                    pending.append(rhs[0])

        for symbol in closure:
            for rhs in grammar.get(symbol, set()):
                is_unit = (
                    len(rhs) == 1
                    and is_non_terminal(rhs[0])
                    and rhs[0] in grammar
                )

                if not is_unit:
                    result[start].add(rhs)

    return result


# ---------------------------------------------------------
# 5. REMOVE USELESS SYMBOLS
# ---------------------------------------------------------

def remove_useless_symbols(grammar, start_symbol):
    """
    Remove non-generating symbols, then unreachable symbols.
    """
    generating = set()
    changed = True

    while changed:
        changed = False

        for lhs, alternatives in grammar.items():
            if lhs in generating:
                continue

            for rhs in alternatives:
                if all(
                    not is_non_terminal(symbol)
                    or symbol in generating
                    for symbol in rhs
                ):
                    generating.add(lhs)
                    changed = True
                    break

    if start_symbol not in generating:
        return {start_symbol: set()}

    # Remove productions containing non-generating symbols.
    grammar = {
        lhs: {
            rhs for rhs in alternatives
            if all(
                not is_non_terminal(symbol)
                or symbol in generating
                for symbol in rhs
            )
        }
        for lhs, alternatives in grammar.items()
        if lhs in generating
    }

    # Find reachable non-terminals.
    reachable = {start_symbol}
    pending = [start_symbol]

    while pending:
        current = pending.pop()

        for rhs in grammar.get(current, set()):
            for symbol in rhs:
                if (
                    is_non_terminal(symbol)
                    and symbol in grammar
                    and symbol not in reachable
                ):
                    reachable.add(symbol)
                    pending.append(symbol)

    return {
        lhs: grammar[lhs]
        for lhs in grammar
        if lhs in reachable
    }


# ---------------------------------------------------------
# 6. REPLACE TERMINALS IN LONG RHS PRODUCTIONS
# ---------------------------------------------------------

def replace_terminals(grammar, used_symbols):
    """
    In productions such as A -> aBC, replace terminals with
    helper non-terminals. Single-terminal productions remain intact.
    """
    result = {
        lhs: set()
        for lhs in grammar
    }

    terminal_helpers = {}

    for lhs, alternatives in grammar.items():
        for rhs in alternatives:
            if len(rhs) <= 1:
                result[lhs].add(rhs)
                continue

            converted = []

            for symbol in rhs:
                if is_non_terminal(symbol):
                    converted.append(symbol)
                else:
                    if symbol not in terminal_helpers:
                        helper = fresh_symbol(used_symbols)
                        terminal_helpers[symbol] = helper
                        result[helper] = {(symbol,)}

                    converted.append(terminal_helpers[symbol])

            result[lhs].add(tuple(converted))

    return result


# ---------------------------------------------------------
# 7. BINARIZE LONG PRODUCTIONS
# ---------------------------------------------------------

def binarize_productions(grammar, used_symbols):
    """
    Convert A -> BCD into:
        A -> BH
        H -> CD

    Convert A -> BCDE into:
        A  -> BH
        H  -> CI
        I  -> DE

    Build the result separately so existing productions are
    never accidentally overwritten.
    """
    result = {lhs: set() for lhs in grammar}

    for lhs, alternatives in grammar.items():
        for rhs in alternatives:

            if len(rhs) <= 2:
                result[lhs].add(rhs)
                continue

            current_lhs = lhs

            # Reserve one helper for each intermediate chain link.
            for i in range(len(rhs) - 2):
                helper = fresh_symbol(used_symbols)

                result.setdefault(current_lhs, set())
                result[current_lhs].add((rhs[i], helper))

                result.setdefault(helper, set())
                current_lhs = helper

            # The last production always has exactly two symbols.
            result[current_lhs].add(tuple(rhs[-2:]))

    return result


# ---------------------------------------------------------
# 8. VALIDATE CHOMSKY NORMAL FORM
# ---------------------------------------------------------

def validate_cnf(grammar, start_symbol):
    """
    Valid CNF forms:
        A -> BC
        A -> a
        S0 -> epsilon (only if the language contains epsilon)
    """
    for lhs, alternatives in grammar.items():
        for rhs in alternatives:

            if not rhs:
                if lhs != start_symbol:
                    raise ValueError(
                        f"Invalid CNF epsilon production: {lhs} -> ε"
                    )

            elif len(rhs) == 1:
                if is_non_terminal(rhs[0]):
                    raise ValueError(
                        f"Invalid unit production: "
                        f"{lhs} -> {format_rhs(rhs)}"
                    )

            elif len(rhs) == 2:
                if not all(is_non_terminal(s) for s in rhs):
                    raise ValueError(
                        f"Invalid binary production: "
                        f"{lhs} -> {format_rhs(rhs)}"
                    )

            else:
                raise ValueError(
                    f"Invalid CNF production: "
                    f"{lhs} -> {format_rhs(rhs)}"
                )


# ---------------------------------------------------------
# 9. COMPLETE CNF CONVERSION
# ---------------------------------------------------------

def convert_to_cnf(grammar, start_symbol):
    grammar = {
        lhs: set(alternatives)
        for lhs, alternatives in grammar.items()
    }

    if start_symbol not in grammar:
        raise ValueError(
            f"Start symbol {start_symbol!r} has no production."
        )

    used_symbols = all_symbols(grammar)

    # Create a fresh start symbol so it does not appear on any RHS.
    new_start = fresh_symbol(used_symbols)
    grammar[new_start] = {(start_symbol,)}
    start_symbol = new_start

    # Step 1: epsilon elimination
    grammar = eliminate_epsilon(grammar, start_symbol)

    # Step 2: unit-production elimination
    grammar = eliminate_unit_productions(grammar)

    # Step 3: remove useless symbols
    grammar = remove_useless_symbols(grammar, start_symbol)

    # Step 4: replace terminals in long productions
    grammar = replace_terminals(grammar, used_symbols)

    # Step 5: split long productions into binary productions
    grammar = binarize_productions(grammar, used_symbols)

    # Step 6: validate the output
    validate_cnf(grammar, start_symbol)

    return grammar, start_symbol


# ---------------------------------------------------------
# 10. PUBLIC API FOR FLASK
# ---------------------------------------------------------

def get_cnf(productions, start_symbol="S"):
    """
    Convert a CFG into CNF.

    The return fields are compatible with the existing ParseMind
    Flask endpoint and ChomskyNormalForm.jsx frontend.
    """
    original_grammar = parse_grammar(productions)

    if not is_non_terminal(start_symbol):
        raise ValueError(
            f"Invalid start symbol: {start_symbol!r}"
        )

    if start_symbol not in original_grammar:
        raise ValueError(
            f"Start symbol {start_symbol!r} has no production."
        )

    original_formatted = format_grammar(original_grammar)

    cnf_grammar, final_start = convert_to_cnf(
        original_grammar,
        start_symbol
    )

    non_terminals = sorted(cnf_grammar)

    terminals = sorted({
        rhs[0]
        for alternatives in cnf_grammar.values()
        for rhs in alternatives
        if len(rhs) == 1 and not is_non_terminal(rhs[0])
    })

    production_count = sum(
        len(alternatives)
        for alternatives in cnf_grammar.values()
    )

    return {
        "valid": True,
        "original_start_symbol": start_symbol,
        "start_symbol": final_start,
        "original_productions": original_formatted,
        "cnf_productions": format_grammar(cnf_grammar),
        "non_terminals": non_terminals,
        "terminals": terminals,
        "production_count": production_count,
    }
