from graphviz import Digraph


def minimize_dfa(states, alphabet, start_state, final_states, transitions):
    states = list(dict.fromkeys(states))
    alphabet = list(dict.fromkeys(alphabet))
    final_states = set(final_states)

    if not states:
        raise ValueError("States cannot be empty.")

    if not alphabet:
        raise ValueError("Alphabet cannot be empty.")

    if start_state not in states:
        raise ValueError("Invalid start state.")

    if not final_states.issubset(set(states)):
        raise ValueError("Invalid final states.")

    # Create transition table
    transition_map = {}

    for transition in transitions:
        source = transition["from"]
        symbol = transition["symbol"]
        destination = transition["to"]

        if source not in states or destination not in states:
            raise ValueError("Transition contains an unknown state.")

        if symbol not in alphabet:
            raise ValueError(f"Invalid symbol: {symbol}")

        key = (source, symbol)

        if key in transition_map:
            raise ValueError(f"Duplicate transition: {source}, {symbol}")

        transition_map[key] = destination

    # Validate complete DFA
    for state in states:
        for symbol in alphabet:
            if (state, symbol) not in transition_map:
                raise ValueError(
                    f"Missing transition from {state} on {symbol}"
                )

    # Remove unreachable states
    reachable = {start_state}
    stack = [start_state]

    while stack:
        state = stack.pop()

        for symbol in alphabet:
            destination = transition_map[(state, symbol)]

            if destination not in reachable:
                reachable.add(destination)
                stack.append(destination)

    states = [state for state in states if state in reachable]
    final_states &= reachable

    transition_map = {
        key: value
        for key, value in transition_map.items()
        if key[0] in reachable
    }

    # Initial partition: final and non-final states
    partitions = []

    non_final_states = set(states) - final_states

    if final_states:
        partitions.append(final_states)

    if non_final_states:
        partitions.append(non_final_states)

    # Refine partitions until stable
    while True:
        state_to_partition = {
            state: index
            for index, group in enumerate(partitions)
            for state in group
        }

        refined_partitions = []

        for group in partitions:
            groups_by_signature = {}

            for state in group:
                signature = tuple(
                    state_to_partition[transition_map[(state, symbol)]]
                    for symbol in alphabet
                )

                groups_by_signature.setdefault(signature, set()).add(state)

            refined_partitions.extend(groups_by_signature.values())

        if len(refined_partitions) == len(partitions):
            partitions = refined_partitions
            break

        partitions = refined_partitions

    # Name each minimized state by its original member states
    partitions.sort(
        key=lambda group: min(states.index(state) for state in group)
    )

    group_names = {
        frozenset(group): "{" + ", ".join(
            state for state in states if state in group
        ) + "}"
        for group in partitions
    }

    state_mapping = {
        state: group_names[frozenset(group)]
        for group in partitions
        for state in group
    }

    minimized_states = [
        group_names[frozenset(group)] for group in partitions
    ]

    minimized_start = state_mapping[start_state]

    minimized_finals = list(dict.fromkeys(
        state_mapping[state] for state in states if state in final_states
    ))

    minimized_transitions = []

    for group in partitions:
        representative = next(iter(group))
        source = state_mapping[representative]

        for symbol in alphabet:
            destination = transition_map[(representative, symbol)]

            minimized_transitions.append({
                "from": source,
                "symbol": symbol,
                "to": state_mapping[destination],
            })

    return {
        "states": states,
        "alphabet": alphabet,
        "start_state": start_state,
        "final_states": list(final_states),
        "transitions": [
            {
                "from": state,
                "symbol": symbol,
                "to": transition_map[(state, symbol)],
            }
            for state in states
            for symbol in alphabet
        ],
        "minimized": {
            "states": minimized_states,
            "alphabet": alphabet,
            "start_state": minimized_start,
            "final_states": minimized_finals,
            "transitions": minimized_transitions,
        },
    }


def generate_dfa_graph(dfa, title="DFA"):
    graph = Digraph(
        format="svg",
        graph_attr={"rankdir": "LR", "bgcolor": "transparent"},
        node_attr={
            "shape": "circle",
            "style": "filled",
            "fillcolor": "#172554",
            "fontcolor": "white",
            "color": "#818cf8",
        },
        edge_attr={"color": "#67e8f9", "fontcolor": "white"},
    )

    graph.attr(label=title, labelloc="t", fontcolor="#c4b5fd")
    graph.node("__start__", label="", shape="point")

    for state in dfa["states"]:
        if state in dfa["final_states"]:
            graph.node(state, shape="doublecircle")
        else:
            graph.node(state)

    graph.edge("__start__", dfa["start_state"])

    for transition in dfa["transitions"]:
        graph.edge(
            transition["from"],
            transition["to"],
            label=transition["symbol"],
        )

    return graph.pipe().decode("utf-8")