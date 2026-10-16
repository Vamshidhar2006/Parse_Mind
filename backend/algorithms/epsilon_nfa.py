from collections import deque
from graphviz import Digraph


def epsilon_closure(states, transitions):
    """Find all states reachable using only epsilon transitions."""
    closure = set(states)
    stack = list(states)

    for_state = {}

    for transition in transitions:
        key = (transition["from"], transition["symbol"])
        for_state.setdefault(key, set()).add(transition["to"])

    while stack:
        state = stack.pop()

        for next_state in for_state.get((state, "ε"), set()):
            if next_state not in closure:
                closure.add(next_state)
                stack.append(next_state)

    return closure


def convert_epsilon_nfa_to_dfa(
    states, alphabet, start_state, final_states, transitions
):
    states = list(dict.fromkeys(states))
    alphabet = list(dict.fromkeys(alphabet))
    final_states = set(final_states)

    if not states:
        raise ValueError("States cannot be empty.")
    if start_state not in states:
        raise ValueError("Start state must belong to the states.")
    if not final_states.issubset(set(states)):
        raise ValueError("Final states must belong to the states.")
    if "ε" in alphabet or "epsilon" in alphabet:
        raise ValueError("Epsilon must not be included in the input alphabet.")

    transition_map = {}

    for transition in transitions:
        source = transition["from"]
        symbol = transition["symbol"]
        destination = transition["to"]

        if source not in states or destination not in states:
            raise ValueError("Transition contains an unknown state.")

        if symbol != "ε" and symbol not in alphabet:
            raise ValueError(f"Invalid input symbol: {symbol}")

        transition_map.setdefault((source, symbol), set()).add(destination)

    def closure(state_set):
        result = set(state_set)
        stack = list(state_set)

        while stack:
            state = stack.pop()
            for next_state in transition_map.get((state, "ε"), set()):
                if next_state not in result:
                    result.add(next_state)
                    stack.append(next_state)

        return frozenset(result)

    start_set = closure({start_state})
    queue = deque([start_set])
    discovered = {start_set}
    dfa_transitions = []

    while queue:
        current = queue.popleft()

        for symbol in alphabet:
            destinations = set()

            for state in current:
                destinations.update(
                    transition_map.get((state, symbol), set())
                )

            next_set = closure(destinations)

            dfa_transitions.append({
                "from": current,
                "symbol": symbol,
                "to": next_set,
            })

            if next_set not in discovered:
                discovered.add(next_set)
                queue.append(next_set)

    def name_state(state_set):
        if not state_set:
            return "∅"
        return "{" + ", ".join(
            state for state in states if state in state_set
        ) + "}"

    names = {item: name_state(item) for item in discovered}

    dfa_states = [names[item] for item in discovered]
    dfa_finals = [
        names[item] for item in discovered
        if item & final_states
    ]

    return {
        "states": dfa_states,
        "alphabet": alphabet,
        "start_state": names[start_set],
        "final_states": dfa_finals,
        "transitions": [
            {
                "from": names[item["from"]],
                "symbol": item["symbol"],
                "to": names[item["to"]],
            }
            for item in dfa_transitions
        ],
    }


def generate_epsilon_nfa_graph(automaton, title="Automaton"):
    graph = Digraph(
        format="svg",
        graph_attr={
            "rankdir": "LR",
            "bgcolor": "transparent",
            "label": title,
            "labelloc": "t",
            "fontcolor": "#c4b5fd",
        },
        node_attr={
            "shape": "circle",
            "style": "filled",
            "fillcolor": "#172554",
            "fontcolor": "white",
            "color": "#818cf8",
        },
        edge_attr={
            "color": "#67e8f9",
            "fontcolor": "white",
        },
    )

    graph.node("__start__", label="", shape="point")
    graph.edge("__start__", automaton["start_state"])

    for state in automaton["states"]:
        if state in automaton["final_states"]:
            graph.node(state, shape="doublecircle")
        else:
            graph.node(state)

    for transition in automaton["transitions"]:
        graph.edge(
            transition["from"],
            transition["to"],
            label=transition["symbol"],
        )

    return graph.pipe().decode("utf-8")