def validate_dfa(states, alphabet, start_state, final_states, transitions):
    errors = []
    warnings = []

    # Remove duplicate state and alphabet entries for validation
    state_list = list(dict.fromkeys(states))
    alphabet_list = list(dict.fromkeys(alphabet))
    state_set = set(state_list)
    alphabet_set = set(alphabet_list)

    # 1. Check basic inputs
    if not state_list:
        errors.append("The DFA must contain at least one state.")

    if not alphabet_list:
        errors.append("The input alphabet must contain at least one symbol.")

    if len(state_list) != len(states):
        errors.append("Duplicate states were found.")

    if len(alphabet_list) != len(alphabet):
        errors.append("Duplicate symbols were found in the alphabet.")

    # 2. Check start state
    if start_state not in state_set:
        errors.append(
            f"Start state '{start_state}' does not exist in the states list."
        )

    # 3. Check final states
    final_state_set = set(final_states)

    for state in final_state_set:
        if state not in state_set:
            errors.append(
                f"Final state '{state}' does not exist in the states list."
            )

    # 4. Check transitions
    transition_map = {}
    seen_transitions = set()

    for index, transition in enumerate(transitions, start=1):
        source = transition.get("from")
        symbol = transition.get("symbol")
        destination = transition.get("to")

        if source not in state_set:
            errors.append(
                f"Transition {index}: source state '{source}' does not exist."
            )
            continue

        if destination not in state_set:
            errors.append(
                f"Transition {index}: destination state '{destination}' does not exist."
            )
            continue

        if symbol not in alphabet_set:
            errors.append(
                f"Transition {index}: symbol '{symbol}' is not in the input alphabet."
            )
            continue

        transition_key = (source, symbol)

        if transition_key in seen_transitions:
            errors.append(
                f"State '{source}' has multiple transitions for input '{symbol}'. "
                "A DFA must have exactly one destination for each state-input pair."
            )
        else:
            seen_transitions.add(transition_key)

        transition_map.setdefault(transition_key, []).append(destination)

    # 5. Check that every state has exactly one transition per symbol
    for state in state_list:
        for symbol in alphabet_list:
            destinations = transition_map.get((state, symbol), [])

            if len(destinations) == 0:
                errors.append(
                    f"Missing transition: state '{state}' has no transition "
                    f"for input '{symbol}'."
                )

    # 6. Check unreachable states (warning only)
    if start_state in state_set:
        reachable = {start_state}
        stack = [start_state]

        while stack:
            current = stack.pop()

            for symbol in alphabet_list:
                for destination in transition_map.get((current, symbol), []):
                    if destination not in reachable:
                        reachable.add(destination)
                        stack.append(destination)

        unreachable = [
            state for state in state_list
            if state not in reachable
        ]

        if unreachable:
            warnings.append(
                "Unreachable states: " + ", ".join(unreachable)
            )

    return {
        "valid": len(errors) == 0,
        "message": (
            "The automaton is a valid DFA."
            if not errors
            else "The automaton is not a valid DFA."
        ),
        "errors": errors,
        "warnings": warnings,
        "state_count": len(state_list),
        "alphabet_size": len(alphabet_list),
        "transition_count": len(transitions),
    }