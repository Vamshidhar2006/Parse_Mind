from collections import deque
from graphviz import Digraph


def convert_nfa_to_dfa(states, alphabet, start_state, final_states, transitions):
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

    transition_map = {}

    for transition in transitions:
        source = transition["from"]
        symbol = transition["symbol"]
        destination = transition["to"]

        if source not in states or destination not in states:
            raise ValueError("Transition contains an unknown state.")

        if symbol not in alphabet:
            raise ValueError(f"Invalid symbol: {symbol}")

        transition_map.setdefault((source, symbol), set()).add(destination)

    # Start DFA state is the set containing the NFA start state.
    start_set = frozenset([start_state])
    queue = deque([start_set])
    discovered = {start_set}
    dfa_transitions = []

    while queue:
        current_set = queue.popleft()

        for symbol in alphabet:
            next_set = set()

            for state in current_set:
                next_set.update(transition_map.get((state, symbol), set()))

            next_frozen = frozenset(next_set)
            dfa_transitions.append({
                "from": current_set,
                "symbol": symbol,
                "to": next_frozen,
            })

            if next_frozen not in discovered:
                discovered.add(next_frozen)
                queue.append(next_frozen)

    def name_state(state_set):
        if not state_set:
            return "∅"
        return "{" + ", ".join(
            state for state in states if state in state_set
        ) + "}"

    named_states = {
        state_set: name_state(state_set)
        for state_set in discovered
    }

    dfa_states = [named_states[state_set] for state_set in discovered]
    dfa_start = named_states[start_set]

    dfa_finals = [
        named_states[state_set]
        for state_set in discovered
        if state_set & final_states
    ]

    named_transitions = [
        {
            "from": named_states[t["from"]],
            "symbol": t["symbol"],
            "to": named_states[t["to"]],
        }
        for t in dfa_transitions
    ]

    return {
        "states": dfa_states,
        "alphabet": alphabet,
        "start_state": dfa_start,
        "final_states": dfa_finals,
        "transitions": named_transitions,
    }


def generate_nfa_dfa_graph(automaton, title="Automaton"):
    graph = Digraph(
        format="svg",
        graph_attr={
            "rankdir": "LR",
            "bgcolor": "transparent",
            "label": title,
            "labelloc": "t",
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
    graph.node("__start__", shape="point")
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