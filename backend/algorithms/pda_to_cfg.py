from collections import deque
from itertools import product
from .pda import _validate_pda


def _triple(p, symbol, q):
    return f"[{p},{symbol},{q}]"


def convert_pda_to_cfg(
    states,
    input_alphabet,
    stack_alphabet,
    start_state,
    start_stack,
    final_states,
    transitions,
    acceptance_mode="empty_stack",
):
    """
    Convert a Pushdown Automaton to an equivalent Context-Free Grammar
    using the standard triple-variable construction [p, A, q].

    If acceptance_mode is 'final_state', a fresh drain state is added
    to convert final-state acceptance to empty-stack acceptance first.
    """
    (
        states,
        input_alphabet,
        stack_alphabet,
        start_state,
        start_stack,
        final_states,
        norm_transitions,
    ) = _validate_pda(
        states, input_alphabet, stack_alphabet, start_state, start_stack, final_states, transitions
    )

    # Convert final-state acceptance into empty-stack acceptance if requested
    if acceptance_mode == "final_state":
        if not final_states:
            raise ValueError("Provide at least one final state for final-state acceptance mode.")
        drain = "q_empty"
        while drain in states:
            drain += "_"
        states = states + [drain]
        extra = []
        for fs in final_states:
            for sym in stack_alphabet:
                extra.append({"from": fs, "input": "ε", "pop": sym, "to": drain, "push": ""})
        for sym in stack_alphabet:
            extra.append({"from": drain, "input": "ε", "pop": sym, "to": drain, "push": ""})
        norm_transitions = norm_transitions + extra

    # Check if any transition pushes more than 2 symbols (standard 3-tuple rule can explode)
    for t in norm_transitions:
        if t["pop"] == "ε":
            raise ValueError(
                f"Transition δ({t['from']}, {t['input']}, ε) must pop a stack symbol "
                "for direct PDA-to-CFG conversion."
            )
        if len(t["push"]) > 3:
            raise ValueError(
                f"Push string '{t['push']}' is too long for triple construction; "
                "split transitions so each pushes at most 3 symbols."
            )

    raw_rules = {}  # lhs -> set of tuples of symbols
    start_symbol = "S"

    def add_rule(lhs, rhs_tuple):
        raw_rules.setdefault(lhs, set()).add(rhs_tuple)

    # Start rules: S -> [q0, Z0, q] for every state q
    for q in states:
        add_rule(start_symbol, (_triple(start_state, start_stack, q),))

    # Production rules from PDA transitions
    for t in norm_transitions:
        p = t["from"]
        a = t["input"]
        pop = t["pop"]
        q = t["to"]
        push = t["push"]

        if len(push) == 0:
            # δ(p, a, A) ∋ (q, ε)  ==>  [p, A, q] -> a
            rhs = (a,) if a != "ε" else ()
            add_rule(_triple(p, pop, q), rhs)
        else:
            # δ(p, a, A) ∋ (q, B1 B2 ... Bk)
            # For every r1, ..., rk in states:
            #   [p, A, rk] -> a [q, B1, r1] [r1, B2, r2] ... [r_{k-1}, Bk, rk]
            k = len(push)
            for state_seq in product(states, repeat=k):
                lhs = _triple(p, pop, state_seq[-1])
                rhs = []
                if a != "ε":
                    rhs.append(a)
                prev = q
                for idx, sym in enumerate(push):
                    nxt = state_seq[idx]
                    rhs.append(_triple(prev, sym, nxt))
                    prev = nxt
                add_rule(lhs, tuple(rhs))

    # Remove non-generating non-terminals
    non_terminals = set(raw_rules.keys())
    generating = set()
    changed = True
    while changed:
        changed = False
        for lhs, alts in raw_rules.items():
            if lhs in generating:
                continue
            for rhs in alts:
                if all((sym not in non_terminals and not sym.startswith("[")) or sym in generating for sym in rhs):
                    generating.add(lhs)
                    changed = True
                    break

    filtered = {
        lhs: {
            rhs for rhs in alts
            if all((sym not in non_terminals and not sym.startswith("[")) or sym in generating for sym in rhs)
        }
        for lhs, alts in raw_rules.items()
        if lhs in generating
    }

    # Remove unreachable non-terminals
    reachable = set()
    if start_symbol in filtered:
        queue = deque([start_symbol])
        reachable.add(start_symbol)
        while queue:
            cur = queue.popleft()
            for rhs in filtered.get(cur, set()):
                for sym in rhs:
                    if sym in filtered and sym not in reachable:
                        reachable.add(sym)
                        queue.append(sym)

    final_grammar = {lhs: filtered[lhs] for lhs in filtered if lhs in reachable}

    # Format productions with start symbol first
    ordered_lhs = ([start_symbol] if start_symbol in final_grammar else []) + sorted(
        k for k in final_grammar if k != start_symbol
    )

    formatted_productions = []
    production_count = 0
    for lhs in ordered_lhs:
        alts = sorted(final_grammar[lhs], key=lambda r: (len(r), r))
        if alts:
            rhs_strings = ["".join(r) if r else "ε" for r in alts]
            formatted_productions.append(f"{lhs} -> " + " | ".join(rhs_strings))
            production_count += len(alts)

    terminals = sorted({
        sym
        for alts in final_grammar.values()
        for rhs in alts
        for sym in rhs
        if not sym.startswith("[") and sym != start_symbol and sym != "ε"
    })

    return {
        "valid": True,
        "start_symbol": start_symbol,
        "acceptance_mode": acceptance_mode,
        "cfg_productions": formatted_productions,
        "non_terminals": ordered_lhs,
        "terminals": terminals,
        "production_count": production_count,
        "raw_rule_count": sum(len(v) for v in raw_rules.values()),
    }