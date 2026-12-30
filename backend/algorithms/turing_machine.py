from graphviz import Digraph


def _validate_tm(
    states,
    input_alphabet,
    tape_alphabet,
    blank_symbol,
    start_state,
    accept_states,
    reject_states,
    transitions,
):
    states = list(dict.fromkeys(s.strip() for s in states if s.strip()))
    input_alphabet = list(dict.fromkeys(s.strip() for s in input_alphabet if s.strip()))
    tape_alphabet = list(dict.fromkeys(s.strip() for s in tape_alphabet if s.strip()))
    blank_symbol = (blank_symbol or "_").strip()
    start_state = (start_state or "").strip()
    accept_states = list(dict.fromkeys(s.strip() for s in accept_states if s.strip()))
    reject_states = list(dict.fromkeys(s.strip() for s in reject_states if s.strip()))

    if not states:
        raise ValueError("States cannot be empty.")
    if not blank_symbol:
        raise ValueError("Blank symbol cannot be empty.")
    if blank_symbol not in tape_alphabet:
        tape_alphabet.append(blank_symbol)
    for sym in input_alphabet:
        if sym not in tape_alphabet:
            tape_alphabet.append(sym)
    if start_state not in states:
        raise ValueError(f"Start state '{start_state}' must be in states.")
    for st in accept_states:
        if st not in states:
            raise ValueError(f"Accept state '{st}' is not in states.")
    for st in reject_states:
        if st not in states:
            raise ValueError(f"Reject state '{st}' is not in states.")
    if set(accept_states) & set(reject_states):
        raise ValueError("Accept and reject states must be disjoint.")

    transition_map = {}
    norm_transitions = []
    for i, t in enumerate(transitions, start=1):
        src = (t.get("from") or "").strip()
        read = (t.get("read") or "").strip()
        dst = (t.get("to") or "").strip()
        write = (t.get("write") or "").strip()
        move = (t.get("move") or "").strip().upper()

        if src not in states or dst not in states:
            raise ValueError(f"Transition {i}: unknown state '{src}' or '{dst}'.")
        if read not in tape_alphabet:
            raise ValueError(f"Transition {i}: read symbol '{read}' not in tape alphabet.")
        if write not in tape_alphabet:
            raise ValueError(f"Transition {i}: write symbol '{write}' not in tape alphabet.")
        if move not in ("L", "R", "S"):
            raise ValueError(f"Transition {i}: move must be 'L', 'R', or 'S'.")
        if (src, read) in transition_map:
            raise ValueError(f"Duplicate TM transition for ({src}, '{read}').")

        item = {"from": src, "read": read, "to": dst, "write": write, "move": move}
        transition_map[(src, read)] = item
        norm_transitions.append(item)

    return (
        states,
        input_alphabet,
        tape_alphabet,
        blank_symbol,
        start_state,
        accept_states,
        reject_states,
        norm_transitions,
        transition_map,
    )


def _format_tape(tape_dict, head, blank_symbol):
    if not tape_dict:
        return [blank_symbol], 0
    min_idx = min(min(tape_dict.keys()), head)
    max_idx = max(max(tape_dict.keys()), head)
    cells = [tape_dict.get(i, blank_symbol) for i in range(min_idx, max_idx + 1)]
    return cells, head - min_idx


def simulate_turing_machine(
    states,
    input_alphabet,
    tape_alphabet,
    blank_symbol,
    start_state,
    accept_states,
    reject_states,
    transitions,
    input_string="",
    max_steps=500,
):
    """
    Simulate a deterministic single-tape Turing Machine.
    """
    (
        states,
        input_alphabet,
        tape_alphabet,
        blank_symbol,
        start_state,
        accept_states,
        reject_states,
        norm_transitions,
        transition_map,
    ) = _validate_tm(
        states,
        input_alphabet,
        tape_alphabet,
        blank_symbol,
        start_state,
        accept_states,
        reject_states,
        transitions,
    )

    input_string = input_string if isinstance(input_string, str) else ""
    for ch in input_string:
        if ch not in input_alphabet:
            raise ValueError(f"Input string contains symbol '{ch}' not in input alphabet.")

    tape = {i: ch for i, ch in enumerate(input_string)}
    if not tape:
        tape[0] = blank_symbol

    head = 0
    current_state = start_state
    accept_set = set(accept_states)
    reject_set = set(reject_states)

    cells, rel_head = _format_tape(tape, head, blank_symbol)
    trace = [
        {
            "step": 0,
            "state": current_state,
            "head": head,
            "relative_head": rel_head,
            "tape": cells,
            "action": "Initial configuration",
        }
    ]

    status = "timeout"
    message = f"Execution stopped after reaching the {max_steps}-step limit."

    for step in range(1, max_steps + 1):
        if current_state in accept_set:
            status = "accepted"
            message = f"Input accepted in state '{current_state}'."
            break
        if current_state in reject_set:
            status = "rejected"
            message = f"Input rejected in state '{current_state}'."
            break

        read_symbol = tape.get(head, blank_symbol)
        transition = transition_map.get((current_state, read_symbol))

        if transition is None:
            status = "halted"
            message = f"No transition defined for ({current_state}, '{read_symbol}'). Machine halted."
            break

        tape[head] = transition["write"]
        prev_state = current_state
        current_state = transition["to"]

        if transition["move"] == "L":
            head -= 1
        elif transition["move"] == "R":
            head += 1

        cells, rel_head = _format_tape(tape, head, blank_symbol)
        trace.append(
            {
                "step": step,
                "state": current_state,
                "head": head,
                "relative_head": rel_head,
                "tape": cells,
                "action": f"δ({prev_state}, {read_symbol}) → ({current_state}, {transition['write']}, {transition['move']})",
            }
        )
    else:
        # Final check right at max_steps
        if current_state in accept_set:
            status = "accepted"
            message = f"Input accepted in state '{current_state}'."
        elif current_state in reject_set:
            status = "rejected"
            message = f"Input rejected in state '{current_state}'."

    final_cells, _ = _format_tape(tape, head, blank_symbol)
    final_tape_str = "".join(final_cells).strip(blank_symbol) or blank_symbol

    return {
        "status": status,
        "accepted": status == "accepted",
        "input": input_string,
        "final_state": current_state,
        "final_tape": final_tape_str,
        "steps": len(trace) - 1,
        "message": message,
        "trace": trace,
        "states": states,
        "input_alphabet": input_alphabet,
        "tape_alphabet": tape_alphabet,
        "blank_symbol": blank_symbol,
        "start_state": start_state,
        "accept_states": accept_states,
        "reject_states": reject_states,
        "transitions": norm_transitions,
    }


def generate_tm_graph(tm, title="Turing Machine"):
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
    graph.edge("__start__", tm["start_state"])

    for state in tm["states"]:
        if state in tm["accept_states"]:
            graph.node(state, shape="doublecircle", color="#4ade80")
        elif state in tm["reject_states"]:
            graph.node(state, shape="circle", color="#fb7185")
        else:
            graph.node(state)

    edge_labels = {}
    for t in tm["transitions"]:
        label = f"{t['read']} → {t['write']}, {t['move']}"
        edge_labels.setdefault((t["from"], t["to"]), []).append(label)

    for (src, dst), labels in edge_labels.items():
        graph.edge(src, dst, label="\\n".join(labels))

    return graph.pipe().decode("utf-8")