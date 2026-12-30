from .chomsky_normal_form import (
    all_symbols,
    eliminate_epsilon,
    eliminate_unit_productions,
    format_grammar,
    format_rhs,
    fresh_symbol,
    is_non_terminal,
    parse_grammar,
    remove_useless_symbols,
)


def _substitute_leading(grammar, lhs, target):
    """Replace productions lhs -> target α with lhs -> γ α for each target -> γ."""
    updated = set()
    target_prods = grammar.get(target, set())

    for rhs in grammar.get(lhs, set()):
        if rhs and rhs[0] == target:
            tail = rhs[1:]
            for gamma in target_prods:
                if gamma:
                    updated.add(gamma + tail)
        else:
            updated.add(rhs)

    grammar[lhs] = updated


def _remove_direct_left_recursion(grammar, lhs, used_symbols):
    """
    Eliminate immediate left recursion for lhs:
        lhs -> lhs α | β
    becomes:
        lhs -> β | β B
        B   -> α | α B
    """
    recursive = []
    non_recursive = []

    for rhs in grammar.get(lhs, set()):
        if rhs and rhs[0] == lhs:
            alpha = rhs[1:]
            if alpha:
                recursive.append(alpha)
        else:
            non_recursive.append(rhs)

    if not recursive:
        return None

    helper = fresh_symbol(used_symbols)
    new_lhs = set()
    new_helper = set()

    for beta in non_recursive:
        new_lhs.add(beta)
        if beta:
            new_lhs.add(beta + (helper,))

    for alpha in recursive:
        new_helper.add(alpha)
        new_helper.add(alpha + (helper,))

    grammar[lhs] = new_lhs
    grammar[helper] = new_helper
    return helper


def _replace_trailing_terminals(grammar, used_symbols):
    """
    Ensure every terminal after index 0 is replaced by a helper non-terminal:
        A -> a b B   becomes   A -> a X B, X -> b
    """
    result = {lhs: set() for lhs in grammar}
    terminal_helpers = {}

    for lhs, alternatives in grammar.items():
        for rhs in alternatives:
            if len(rhs) <= 1:
                result[lhs].add(rhs)
                continue

            new_rhs = [rhs[0]]
            for symbol in rhs[1:]:
                if is_non_terminal(symbol):
                    new_rhs.append(symbol)
                else:
                    if symbol not in terminal_helpers:
                        helper = fresh_symbol(used_symbols)
                        terminal_helpers[symbol] = helper
                        result[helper] = {(symbol,)}
                    new_rhs.append(terminal_helpers[symbol])

            result[lhs].add(tuple(new_rhs))

    return result


def validate_gnf(grammar, start_symbol):
    """
    Valid GNF forms:
        A -> a α   (where a is a terminal and α is 0+ non-terminals)
        S0 -> ε    (only for the start symbol if the language contains ε)
    """
    for lhs, alternatives in grammar.items():
        for rhs in alternatives:
            if not rhs:
                if lhs != start_symbol:
                    raise ValueError(
                        f"Invalid GNF epsilon production: {lhs} -> ε"
                    )
                continue

            if is_non_terminal(rhs[0]):
                raise ValueError(
                    f"GNF production must start with a terminal: "
                    f"{lhs} -> {format_rhs(rhs)}"
                )

            if any(not is_non_terminal(sym) for sym in rhs[1:]):
                raise ValueError(
                    f"GNF trailing symbols must be non-terminals: "
                    f"{lhs} -> {format_rhs(rhs)}"
                )


def convert_to_gnf(grammar, start_symbol):
    grammar = {lhs: set(alts) for lhs, alts in grammar.items()}

    if start_symbol not in grammar:
        raise ValueError(
            f"Start symbol {start_symbol!r} has no production."
        )

    used_symbols = all_symbols(grammar)

    # Fresh start symbol so it never appears on any RHS
    new_start = fresh_symbol(used_symbols)
    grammar[new_start] = {(start_symbol,)}
    start_symbol = new_start

    # Step 1-3: Remove ε, unit productions, and useless symbols
    grammar = eliminate_epsilon(grammar, start_symbol)
    grammar = eliminate_unit_productions(grammar)
    grammar = remove_useless_symbols(grammar, start_symbol)

    # Step 4: Order non-terminals and enforce A_i -> a α | A_j α (j > i)
    ordered = sorted(grammar.keys())
    helpers = []

    for i, a_i in enumerate(ordered):
        for j in range(i):
            _substitute_leading(grammar, a_i, ordered[j])

        helper = _remove_direct_left_recursion(grammar, a_i, used_symbols)
        if helper is not None:
            helpers.append(helper)

    # Step 5: Back-substitute so every A_i starts with a terminal
    for i in range(len(ordered) - 1, -1, -1):
        a_i = ordered[i]
        for j in range(i + 1, len(ordered)):
            _substitute_leading(grammar, a_i, ordered[j])

    # Step 6: Ensure helper rules from left recursion also start with terminals
    for helper in helpers:
        changed = True
        while changed:
            changed = False
            current_prods = set(grammar.get(helper, set()))
            next_prods = set()

            for rhs in current_prods:
                if rhs and is_non_terminal(rhs[0]) and rhs[0] in grammar:
                    changed = True
                    tail = rhs[1:]
                    for gamma in grammar[rhs[0]]:
                        if gamma:
                            next_prods.add(gamma + tail)
                else:
                    next_prods.add(rhs)

            grammar[helper] = next_prods

    # Step 7: Replace terminals after index 0 with helper non-terminals
    grammar = _replace_trailing_terminals(grammar, used_symbols)

    # Step 8: Clean up any unreachable symbols left behind
    grammar = remove_useless_symbols(grammar, start_symbol)

    # Step 9: Validate strict GNF form
    validate_gnf(grammar, start_symbol)

    return grammar, start_symbol


def get_gnf(productions, start_symbol="S"):
    """
    Convert a CFG into GNF.
    Returns fields matching get_cnf() for ParseMind's Flask API and React UI.
    """
    original_grammar = parse_grammar(productions)

    if not is_non_terminal(start_symbol):
        raise ValueError(f"Invalid start symbol: {start_symbol!r}")

    if start_symbol not in original_grammar:
        raise ValueError(
            f"Start symbol {start_symbol!r} has no production."
        )

    original_formatted = format_grammar(original_grammar)

    gnf_grammar, final_start = convert_to_gnf(
        original_grammar,
        start_symbol,
    )

    non_terminals = sorted(gnf_grammar)
    terminals = sorted({
        sym
        for alts in gnf_grammar.values()
        for rhs in alts
        for sym in rhs
        if not is_non_terminal(sym)
    })

    production_count = sum(len(alts) for alts in gnf_grammar.values())

    return {
        "valid": True,
        "original_start_symbol": start_symbol,
        "start_symbol": final_start,
        "original_productions": original_formatted,
        "gnf_productions": format_grammar(gnf_grammar),
        "non_terminals": non_terminals,
        "terminals": terminals,
        "production_count": production_count,
    }