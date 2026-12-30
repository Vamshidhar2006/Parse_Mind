from collections import deque
from graphviz import Digraph

EPSILON_SYMBOLS = {"", "ε", "ϵ", "epsilon", "EPSILON", "eps", "λ"}


def _normalize_epsilon(symbol):
    s = (symbol or "").strip()
    return "ε" if s in EPSILON_SYMBOLS else s


def _validate_pda(states, input_alphabet, stack_alphabet, start_state, start_stack, final_states, transitions):
    states = list(dict.fromkeys(s.strip() for s in states if s.strip()))
    input_alphabet = list(dict.fromkeys(s.strip() for s in input_alphabet if s.strip()))
    stack_alphabet = list(dict.fromkeys(s.strip() for s in stack_alphabet if s.strip()))
    final_states = list(dict.fromkeys(s.strip() for s in final_states if s.strip()))
    start_state = (start_state or "").strip()
    start_stack = (start_stack or "").strip()

    if not states:
        raise ValueError("States cannot be empty.")
    if start_state not in states:
        raise ValueError(f"Start state '{start_state}' must be in states.")
    if not start_stack:
        raise ValueError("Initial stack symbol cannot be empty.")
    if start_stack not in stack_alphabet:
        raise ValueError(f"Initial stack symbol '{start_stack}' must be in stack alphabet.")
    for fs in final_states:
        if fs not in states:
            raise ValueError(f"Final state '{fs}' is not in states.")

    normalized_transitions = []
    for i, t in enumerate(transitions, start=1):
        src = (t.get("from") or "").strip()
        inp = _normalize_epsilon(t.get("input"))
        pop = _normalize_epsilon(t.get("pop"))
        dst = (t.get("to") or "").strip()
        push_raw = (t.get("push") or "").strip()
        push = "" if push_raw in EPSILON_SYMBOLS else push_raw

        if src not in states or dst not in states:
            raise ValueError(f"Transition {i}: unknown state '{src}' or '{dst}'.")
        if inp != "ε" and inp not in input_alphabet:
            raise ValueError(f"Transition {i}: input symbol '{inp}' not in input alphabet.")
        if pop != "ε" and pop not in stack_alphabet:
            raise ValueError(f"Transition {i}: stack pop symbol '{pop}' not in stack alphabet.")
        for ch in push:
            if ch not in stack_alphabet:
                raise ValueError(f"Transition {i}: stack push symbol '{ch}' not in stack alphabet.")

        normalized_transitions.append({
            "from": src,
            "input": inp,
            "pop": pop,
            "to": dst,
            "push": push,
        })

    return states, input_alphabet, stack_alphabet, start_state, start_stack, final_states, normalized_transitions


def simulate_pda(
    states,
    input_alphabet,
    stack_alphabet,
    start_state,
    start_stack,
    final_states,
    transitions,
    input_string="",
    acceptance_mode="final_state",
    max_steps=1000,
):
    """
    Simulate a (possibly nondeterministic) Pushdown Automaton using BFS.
    Top of stack is index 0 of the stack tuple.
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

    if acceptance_mode not in ("final_state", "empty_stack"):
        raise ValueError("acceptance_mode must be 'final_state' or 'empty_stack'.")

    input_string = input_string if isinstance(input_string, str) else ""
    for ch in input_string:
        if ch not in input_alphabet:
            raise ValueError(f"Input string contains symbol '{ch}' not in input alphabet.")

    by_state = {}
    for t in norm_transitions:
        by_state.setdefault(t["from"], []).append(t)

    final_set = set(final_states)
    start_stack_tuple = (start_stack,)
    initial_trace = [
        {
            "step": 0,
            "state": start_state,
            "remaining_input": input_string if input_string else "ε",
            "stack": "".join(start_stack_tuple) if start_stack_tuple else "ε",
            "action": "Initial configuration",
        }
    ]

    queue = deque([(start_state, 0, start_stack_tuple, initial_trace)])
    visited = {(start_state, 0, start_stack_tuple)}
    steps_explored = 0
    best_trace = initial_trace

    while queue and steps_explored < max_steps:
        state, idx, stack, trace = queue.popleft()
        steps_explored += 1

        if len(trace) >= len(best_trace):
            best_trace = trace

        at_end = idx == len(input_string)
        if at_end:
            if (acceptance_mode == "final_state" and state in final_set) or (
                acceptance_mode == "empty_stack" and len(stack) == 0
            ):
                return {
                    "accepted": True,
                    "input": input_string,
                    "acceptance_mode": acceptance_mode,
                    "message": f"Input accepted by {acceptance_mode.replace('_', ' ')}.",
                    "trace": trace,
                    "states": states,
                    "input_alphabet": input_alphabet,
                    "stack_alphabet": stack_alphabet,
                    "start_state": start_state,
                    "start_stack": start_stack,
                    "final_states": final_states,
                    "transitions": norm_transitions,
                    "steps_explored": steps_explored,
                }

        for t in by_state.get(state, []):
            # Match input symbol
            if t["input"] == "ε":
                next_idx = idx
            elif idx < len(input_string) and input_string[idx] == t["input"]:
                next_idx = idx + 1
            else:
                continue

            # Match stack pop
            if t["pop"] == "ε":
                rest_stack = stack
            elif stack and stack[0] == t["pop"]:
                rest_stack = stack[1:]
            else:
                continue

            # Push new symbols (leftmost becomes top of stack)
            pushed = tuple(t["push"]) if t["push"] else ()
            next_stack = pushed + rest_stack

            # Guard against unbounded stack growth in invalid/looping PDAs
            if len(next_stack) > len(input_string) + 30:
                continue

            config = (t["to"], next_idx, next_stack)
            if config in visited:
                continue
            visited.add(config)

            push_label = t["push"] if t["push"] else "ε"
            next_trace = trace + [
                {
                    "step": len(trace),
                    "state": t["to"],
                    "remaining_input": input_string[next_idx:] if next_idx < len(input_string) else "ε",
                    "stack": "".join(next_stack) if next_stack else "ε",
                    "action": f"δ({state}, {t['input']}, {t['pop']}) → ({t['to']}, {push_label})",
                }
            ]
            queue.append((t["to"], next_idx, next_stack, next_trace))

    limit_hit = steps_explored >= max_steps and bool(queue)
    return {
        "accepted": False,
        "input": input_string,
        "acceptance_mode": acceptance_mode,
        "message": (
            f"Search limit ({max_steps} steps) reached without accepting."
            if limit_hit
            else "Input rejected — no accepting computation path found."
        ),
        "trace": best_trace,
        "states": states,
        "input_alphabet": input_alphabet,
        "stack_alphabet": stack_alphabet,
        "start_state": start_state,
        "start_stack": start_stack,
        "final_states": final_states,
        "transitions": norm_transitions,
        "steps_explored": steps_explored,
    }


def generate_pda_graph(pda, title="Pushdown Automaton"):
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
    graph.edge("__start__", pda["start_state"])

    for state in pda["states"]:
        if state in pda["final_states"]:
            graph.node(state, shape="doublecircle")
        else:
            graph.node(state)

    edge_labels = {}
    for t in pda["transitions"]:
        push_label = t["push"] if t["push"] else "ε"
        label = f"{t['input']}, {t['pop']} → {push_label}"
        edge_labels.setdefault((t["from"], t["to"]), []).append(label)

    for (src, dst), labels in edge_labels.items():
        graph.edge(src, dst, label="\\n".join(labels))

    return graph.pipe().decode("utf-8")