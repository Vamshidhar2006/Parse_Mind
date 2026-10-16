from graphviz import Digraph


class RegexToNFA:
    def __init__(self):
        self.state_count = 0
        self.transitions = []

    def new_state(self):
        state = f"q{self.state_count}"
        self.state_count += 1
        return state

    def add_transition(self, source, symbol, destination):
        self.transitions.append({
            "from": source,
            "symbol": symbol,
            "to": destination,
        })

    def insert_concatenation(self, regex):
        result = ""

        for i, char in enumerate(regex):
            result += char

            if i + 1 < len(regex):
                next_char = regex[i + 1]

                if (
                    (char.isalnum() or char == ")" or char == "*")
                    and (next_char.isalnum() or next_char == "(")
                ):
                    result += "."

        return result

    def to_postfix(self, regex):
        precedence = {
            "|": 1,
            ".": 2,
            "*": 3,
        }

        output = []
        operators = []

        for char in regex:
            if char.isalnum() or char == "ε":
                output.append(char)

            elif char == "(":
                operators.append(char)

            elif char == ")":
                while operators and operators[-1] != "(":
                    output.append(operators.pop())

                if not operators:
                    raise ValueError("Mismatched parentheses in regex.")

                operators.pop()

            elif char in precedence:
                while (
                    operators
                    and operators[-1] != "("
                    and precedence.get(operators[-1], 0) >= precedence[char]
                ):
                    output.append(operators.pop())

                operators.append(char)

            else:
                raise ValueError(f"Unsupported character: '{char}'")

        if "(" in operators:
            raise ValueError("Mismatched parentheses in regex.")

        while operators:
            output.append(operators.pop())

        return output

    def build_nfa(self, postfix):
        stack = []

        for char in postfix:
            if char.isalnum() or char == "ε":
                start = self.new_state()
                end = self.new_state()

                symbol = "ε" if char == "ε" else char

                self.add_transition(start, symbol, end)
                stack.append((start, end))

            elif char == ".":
                if len(stack) < 2:
                    raise ValueError("Invalid concatenation expression.")

                nfa2 = stack.pop()
                nfa1 = stack.pop()

                self.add_transition(nfa1[1], "ε", nfa2[0])
                stack.append((nfa1[0], nfa2[1]))

            elif char == "|":
                if len(stack) < 2:
                    raise ValueError("Invalid union expression.")

                nfa2 = stack.pop()
                nfa1 = stack.pop()

                start = self.new_state()
                end = self.new_state()

                self.add_transition(start, "ε", nfa1[0])
                self.add_transition(start, "ε", nfa2[0])
                self.add_transition(nfa1[1], "ε", end)
                self.add_transition(nfa2[1], "ε", end)

                stack.append((start, end))

            elif char == "*":
                if not stack:
                    raise ValueError("Invalid Kleene star expression.")

                nfa = stack.pop()

                start = self.new_state()
                end = self.new_state()

                self.add_transition(start, "ε", nfa[0])
                self.add_transition(start, "ε", end)
                self.add_transition(nfa[1], "ε", nfa[0])
                self.add_transition(nfa[1], "ε", end)

                stack.append((start, end))

        if len(stack) != 1:
            raise ValueError("Invalid regular expression.")

        return stack.pop()

    def convert(self, regex):
        regex = "".join(regex.split())

        if not regex:
            raise ValueError("Regular expression cannot be empty.")

        self.state_count = 0
        self.transitions = []

        regex = self.insert_concatenation(regex)
        postfix = self.to_postfix(regex)
        start, end = self.build_nfa(postfix)

        states = [f"q{i}" for i in range(self.state_count)]

        alphabet = sorted({
            transition["symbol"]
            for transition in self.transitions
            if transition["symbol"] != "ε"
        })

        return {
            "states": states,
            "alphabet": alphabet,
            "start_state": start,
            "final_states": [end],
            "transitions": self.transitions,
        }


def convert_regex_to_nfa(regex):
    converter = RegexToNFA()
    return converter.convert(regex)


def generate_regex_nfa_graph(automaton, title="Regex to NFA"):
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