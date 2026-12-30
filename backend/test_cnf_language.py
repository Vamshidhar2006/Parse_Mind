
from itertools import product

from algorithms.chomsky_normal_form import get_cnf, parse_grammar


GRAMMAR = [
    "S -> ABCD | X | epsilon",
    "A -> aA | a | epsilon",
    "B -> bB | b | epsilon",
    "C -> cC | c",
    "D -> EF | dD | d",
    "E -> e | epsilon",
    "F -> fF | f",
    "X -> Y",
    "Y -> x",
    "G -> gG | g",
    "H -> H",
    "I -> J",
    "J -> I",
]


def accepts(grammar, start_symbol, word):
    """
    Earley-style CFG membership test.
    This tests a grammar directly, including epsilon and recursion.
    """
    n = len(word)
    chart = [set() for _ in range(n + 1)]

    # Use a unique internal augmented-start symbol.
    augmented = "\0START"
    while augmented in grammar:
        augmented += "\0"

    rules = {
        lhs: set(alternatives)
        for lhs, alternatives in grammar.items()
    }
    rules[augmented] = {(start_symbol,)}

    chart[0].add((augmented, (start_symbol,), 0, 0))

    for i in range(n + 1):
        # Revisit chart[i] until prediction and completion reach
        # a fixed point. This handles nullable recursive rules.
        changed = True

        while changed:
            before = len(chart[i])

            for lhs, rhs, dot, origin in list(chart[i]):
                if dot < len(rhs):
                    symbol = rhs[dot]

                    if symbol in rules:
                        # Predictor: try every production for symbol.
                        for production in rules[symbol]:
                            chart[i].add(
                                (symbol, production, 0, i)
                            )

                    elif i < n and symbol == word[i]:
                        # Scanner: consume one terminal.
                        chart[i + 1].add(
                            (lhs, rhs, dot + 1, origin)
                        )

                else:
                    # Completer: advance items that expected lhs.
                    for parent_lhs, parent_rhs, parent_dot, parent_origin in list(
                        chart[origin]
                    ):
                        if (
                            parent_dot < len(parent_rhs)
                            and parent_rhs[parent_dot] == lhs
                        ):
                            chart[i].add(
                                (
                                    parent_lhs,
                                    parent_rhs,
                                    parent_dot + 1,
                                    parent_origin,
                                )
                            )

            changed = len(chart[i]) != before

    return (
        augmented,
        (start_symbol,),
        1,
        0,
    ) in chart[n]


def main():
    original = parse_grammar(GRAMMAR)

    result = get_cnf(GRAMMAR, "S")
    converted = parse_grammar(result["cnf_productions"])
    converted_start = result["start_symbol"]

    terminals = sorted({
        symbol
        for alternatives in original.values()
        for rhs in alternatives
        for symbol in rhs
        if symbol not in original
    })

    max_length = 5
    tested = 0
    mismatches = []

    for length in range(max_length + 1):
        for symbols in product(terminals, repeat=length):
            word = "".join(symbols)

            original_accepts = accepts(original, "S", word)
            converted_accepts = accepts(
                converted, converted_start, word
            )

            tested += 1

            if original_accepts != converted_accepts:
                mismatches.append(
                    (
                        word if word else "ε",
                        original_accepts,
                        converted_accepts,
                    )
                )

                # Report only the first 20 counterexamples.
                if len(mismatches) >= 20:
                    break

        if len(mismatches) >= 20:
            break

    print("Start symbol:", converted_start)
    print("Terminal alphabet:", terminals)
    print("Maximum tested string length:", max_length)
    print("Strings tested:", tested)

    if mismatches:
        print("\nLANGUAGE MISMATCHES FOUND:")
        for word, original_result, converted_result in mismatches:
            print(
                f"{word}: original={original_result}, "
                f"converted={converted_result}"
            )
        print(
            "\nFAIL: The grammars differ on at least one tested string."
        )
    else:
        print(
            "\nPASS: No language mismatch found among the tested strings."
        )
        print(
            "Note: This bounded test does not prove full "
            "language equivalence."
        )


if __name__ == "__main__":
    main()
