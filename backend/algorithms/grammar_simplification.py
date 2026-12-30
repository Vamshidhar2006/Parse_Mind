
import re
from collections import defaultdict, deque


EPSILON_SYMBOLS = {"ε", "ϵ", "epsilon", "EPSILON", "eps", "λ", "@"}


def is_non_terminal(symbol):
    """Recognize a single uppercase non-terminal, optionally primed."""
    return bool(re.fullmatch(r"[A-Z]+'*", symbol))



def tokenize_rhs(rhs):
    """Tokenize a RHS into individual grammar symbols."""
    rhs = rhs.strip()

    if rhs in EPSILON_SYMBOLS or rhs == "":
        return ()

    tokens = re.findall(r"[A-Z]'*|[a-z0-9]", rhs)

    if "".join(tokens) != rhs:
        raise ValueError(
            f"Invalid right-hand side: '{rhs}'. "
            "Use uppercase non-terminals and single-character terminals."
        )

    return tuple(tokens)


def parse_grammar(productions, start_symbol):
    """Parse production strings into a dictionary of RHS sets."""
    if not isinstance(productions, list) or not productions:
        raise ValueError("Provide at least one production.")

    if not isinstance(start_symbol, str) or not start_symbol.strip():
        raise ValueError("Start symbol cannot be empty.")

    start_symbol = start_symbol.strip()

    if not is_non_terminal(start_symbol):
        raise ValueError(
            "Start symbol must be an uppercase non-terminal, such as S."
        )

    grammar = defaultdict(set)

    for line in productions:
        if not isinstance(line, str) or "->" not in line:
            raise ValueError(
                f"Invalid production: {line!r}. Expected A -> a."
            )

        lhs, rhs_text = line.split("->", 1)
        lhs = lhs.strip()

        if not is_non_terminal(lhs):
            raise ValueError(
                f"Invalid non-terminal on left-hand side: '{lhs}'."
            )

        alternatives = rhs_text.split("|")

        for alternative in alternatives:
            grammar[lhs].add(tokenize_rhs(alternative))

    if start_symbol not in grammar:
        raise ValueError(
            f"Start symbol '{start_symbol}' has no production."
        )

    return dict(grammar), start_symbol


def get_symbols(grammar):
    """Return the non-terminals and terminals in a grammar."""
    non_terminals = set(grammar)

    for alternatives in grammar.values():
        for rhs in alternatives:
            for symbol in rhs:
                if is_non_terminal(symbol):
                    non_terminals.add(symbol)

    terminals = {
        symbol
        for alternatives in grammar.values()
        for rhs in alternatives
        for symbol in rhs
        if not is_non_terminal(symbol)
    }

    return non_terminals, terminals


def format_rhs(rhs):
    """Format a right-hand side for display."""
    return "".join(rhs) if rhs else "ε"


def format_grammar(grammar):
    """Convert a grammar dictionary into readable production strings."""
    result = []

    for lhs in sorted(grammar):
        alternatives = sorted(
            grammar[lhs],
            key=lambda rhs: (len(rhs), format_rhs(rhs))
        )

        if alternatives:
            result.append(
                f"{lhs} -> "
                + " | ".join(format_rhs(rhs) for rhs in alternatives)
            )

    return result


def fresh_start_symbol(grammar, start_symbol):
    """Create a fresh start symbol that does not already exist."""
    used_symbols = set(grammar)

    for alternatives in grammar.values():
        for rhs in alternatives:
            used_symbols.update(rhs)

    candidate = start_symbol + "'"

    while candidate in used_symbols:
        candidate += "'"

    return candidate


def remove_epsilon_productions(grammar, start_symbol):
    """Remove epsilon productions while preserving the generated language."""
    grammar = {
        lhs: set(alternatives)
        for lhs, alternatives in grammar.items()
    }

    # Find nullable non-terminals.
    nullable = set()
    changed = True

    while changed:
        changed = False

        for lhs, alternatives in grammar.items():
            if lhs in nullable:
                continue

            for rhs in alternatives:
                if not rhs or all(
                    is_non_terminal(symbol) and symbol in nullable
                    for symbol in rhs
                ):
                    nullable.add(lhs)
                    changed = True
                    break

    # A nullable start symbol requires a fresh start symbol to preserve ε.
    preserve_epsilon = start_symbol in nullable

    if preserve_epsilon:
        new_start = fresh_start_symbol(grammar, start_symbol)
        grammar[new_start] = {(start_symbol,), ()}
        start_symbol = new_start

    result = defaultdict(set)

    for lhs, alternatives in grammar.items():
        for rhs in alternatives:
            if not rhs:
                continue

            # Enumerate combinations of keeping or omitting nullable symbols.
            variants = {()}

            for symbol in rhs:
                next_variants = set()

                for prefix in variants:
                    next_variants.add(prefix + (symbol,))

                    if (
                        is_non_terminal(symbol)
                        and symbol in nullable
                    ):
                        next_variants.add(prefix)

                variants = next_variants

            for variant in variants:
                if variant:
                    result[lhs].add(variant)

    if preserve_epsilon:
        result[start_symbol].add(())

    return dict(result), start_symbol


def remove_unit_productions(grammar):
    """Remove unit productions such as A -> B."""
    non_terminals, _ = get_symbols(grammar)
    result = defaultdict(set)

    for lhs in grammar:
        closure = {lhs}
        queue = deque([lhs])

        # Find every non-terminal reachable through unit productions.
        while queue:
            current = queue.popleft()

            for rhs in grammar.get(current, set()):
                if len(rhs) == 1 and rhs[0] in non_terminals:
                    target = rhs[0]

                    if target not in closure:
                        closure.add(target)
                        queue.append(target)

        # Copy every non-unit production from the closure.
        for symbol in closure:
            for rhs in grammar.get(symbol, set()):
                if not (
                    len(rhs) == 1
                    and rhs[0] in non_terminals
                ):
                    result[lhs].add(rhs)

    return {
        lhs: alternatives
        for lhs, alternatives in result.items()
        if alternatives
    }


def remove_useless_symbols(grammar, start_symbol):
    """Remove non-generating and unreachable non-terminals."""
    grammar = {
        lhs: set(alternatives)
        for lhs, alternatives in grammar.items()
    }

    # Phase 1: find generating non-terminals.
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
        return {}, start_symbol

    # Remove productions containing non-generating non-terminals.
    grammar = {
        lhs: {
            rhs
            for rhs in alternatives
            if all(
                not is_non_terminal(symbol)
                or symbol in generating
                for symbol in rhs
            )
        }
        for lhs, alternatives in grammar.items()
        if lhs in generating
    }

    # Phase 2: find non-terminals reachable from the start symbol.
    reachable = {start_symbol}
    queue = deque([start_symbol])

    while queue:
        current = queue.popleft()

        for rhs in grammar.get(current, set()):
            for symbol in rhs:
                if (
                    is_non_terminal(symbol)
                    and symbol in grammar
                    and symbol not in reachable
                ):
                    reachable.add(symbol)
                    queue.append(symbol)

    return {
        lhs: alternatives
        for lhs, alternatives in grammar.items()
        if lhs in reachable
    }, start_symbol


def simplify_grammar(productions, start_symbol="S"):
    """
    Simplify a context-free grammar by removing:
    1. Epsilon productions, preserving ε when required.
    2. Unit productions.
    3. Non-generating symbols.
    4. Unreachable symbols.
    """
    original, original_start = parse_grammar(
        productions, start_symbol
    )

    original_formatted = format_grammar(original)

    grammar, new_start = remove_epsilon_productions(
        original, original_start
    )

    grammar = remove_unit_productions(grammar)

    grammar, new_start = remove_useless_symbols(
        grammar, new_start
    )

    non_terminals, terminals = get_symbols(grammar)

    return {
        "valid": True,
        "original_start_symbol": original_start,
        "start_symbol": new_start,
        "original_productions": original_formatted,
        "simplified_productions": format_grammar(grammar),
        "non_terminals": sorted(non_terminals),
        "terminals": sorted(terminals),
        "production_count": sum(
            len(alternatives)
            for alternatives in grammar.values()
        ),
    }


def get_grammar_simplification(productions, start_symbol="S"):
    """Public function used by the Flask API."""
    return simplify_grammar(productions, start_symbol)
