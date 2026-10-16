from collections import deque


def check_dfa_equivalence(
    states1,
    alphabet1,
    start_state1,
    final_states1,
    transitions1,
    states2,
    alphabet2,
    start_state2,
    final_states2,
    transitions2,
):
    """
    Check whether two DFAs are equivalent.

    Returns whether both DFAs accept exactly the same language.
    If they are not equivalent, returns a counterexample string.
    """

    states1 = set(states1)
    states2 = set(states2)
    alphabet1 = set(alphabet1)
    alphabet2 = set(alphabet2)
    final_states1 = set(final_states1)
    final_states2 = set(final_states2)

    # Both DFAs must use the same alphabet.
    if alphabet1 != alphabet2:
        raise ValueError("Both DFAs must have the same alphabet.")

    alphabet = sorted(alphabet1)

    # Validate states and start states.
    if not states1 or not states2:
        raise ValueError("Both DFAs must contain at least one state.")

    if start_state1 not in states1 or start_state2 not in states2:
        raise ValueError("Each start state must belong to its DFA.")

    if not final_states1.issubset(states1):
        raise ValueError("DFA 1 contains an invalid final state.")

    if not final_states2.issubset(states2):
        raise ValueError("DFA 2 contains an invalid final state.")

    def build_transition_map(states, transitions):
        transition_map = {}

        for transition in transitions:
            source = transition.get("from")
            symbol = transition.get("symbol")
            destination = transition.get("to")

            if source not in states or destination not in states:
                raise ValueError(
                    "A transition references an unknown state."
                )

            if symbol not in alphabet:
                raise ValueError(
                    f"Invalid transition symbol: {symbol}"
                )

            key = (source, symbol)

            if key in transition_map:
                raise ValueError(
                    f"Multiple transitions found for state "
                    f"'{source}' and symbol '{symbol}'."
                )

            transition_map[key] = destination

        return transition_map

    transition_map1 = build_transition_map(states1, transitions1)
    transition_map2 = build_transition_map(states2, transitions2)

    # BFS over pairs of states.
    initial_pair = (start_state1, start_state2)

    queue = deque([(initial_pair, "")])
    visited = {initial_pair}

    while queue:
        (state1, state2), word = queue.popleft()

        # If only one state is final, the DFAs differ.
        if (state1 in final_states1) != (state2 in final_states2):
            return {
                "equivalent": False,
                "counterexample": word,
                "message": (
                    "The DFAs are not equivalent. "
                    "A counterexample string was found."
                ),
            }

        for symbol in alphabet:
            next_state1 = transition_map1.get((state1, symbol))
            next_state2 = transition_map2.get((state2, symbol))

            # Missing transitions are treated as transitions
            # to implicit, non-final dead states.
            if next_state1 is None:
                next_state1 = None

            if next_state2 is None:
                next_state2 = None

            next_pair = (next_state1, next_state2)

            if next_pair in visited:
                continue

            visited.add(next_pair)

            # An implicit dead state remains dead for every symbol.
            if next_state1 is None or next_state2 is None:
                queue.append((next_pair, word + symbol))
            else:
                queue.append((next_pair, word + symbol))

    return {
        "equivalent": True,
        "counterexample": None,
        "message": "The two DFAs are equivalent.",
    }