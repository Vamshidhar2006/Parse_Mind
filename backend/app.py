from flask import Flask, request, jsonify
from flask_cors import CORS
from algorithms.cfg import (
    get_cfg_info,
    check_string_cyk,
)
from algorithms.grammar_simplification import (
    get_grammar_simplification,
)
from algorithms.chomsky_normal_form import (
    get_cnf,
)
from algorithms.greibach_normal_form import (
    get_gnf,
)
from algorithms.pda import (
    simulate_pda,
    generate_pda_graph,
)
from algorithms.pda_to_cfg import convert_pda_to_cfg
from algorithms.turing_machine import (
    simulate_turing_machine,
    generate_tm_graph,
)
from algorithms.minimization import (
    minimize_dfa,
    generate_dfa_graph,
)
from algorithms.nfa_to_dfa import (
    convert_nfa_to_dfa,
    generate_nfa_dfa_graph,
)
from algorithms.epsilon_nfa import (
    convert_epsilon_nfa_to_dfa,
    generate_epsilon_nfa_graph,
)
from algorithms.dfa_validator import validate_dfa
from algorithms.regex_to_nfa import (
    convert_regex_to_nfa,
    generate_regex_nfa_graph,
)
from algorithms.dfa_equivalence import check_dfa_equivalence


app = Flask(__name__)
CORS(app)


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "Backend is running"})


@app.route("/api/dfa/minimize", methods=["POST"])
def minimize_dfa_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request must contain JSON data."
            }), 400

        result = minimize_dfa(
            states=data["states"],
            alphabet=data["alphabet"],
            start_state=data["start_state"],
            final_states=data["final_states"],
            transitions=data["transitions"],
        )

        original_graph = generate_dfa_graph({
            "states": result["states"],
            "alphabet": result["alphabet"],
            "start_state": result["start_state"],
            "final_states": result["final_states"],
            "transitions": result["transitions"],
        }, "Original DFA")

        minimized_graph = generate_dfa_graph(
            result["minimized"],
            "Minimized DFA"
        )

        return jsonify({
            "success": True,
            "result": result,
            "original_graph": original_graph,
            "minimized_graph": minimized_graph,
        })

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    except Exception:
        app.logger.exception("DFA minimization failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while minimizing the DFA."
        }), 500


@app.route("/api/nfa/convert", methods=["POST"])
def nfa_to_dfa_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request must contain JSON data."
            }), 400

        nfa = {
            "states": data["states"],
            "alphabet": data["alphabet"],
            "start_state": data["start_state"],
            "final_states": data["final_states"],
            "transitions": data["transitions"],
        }

        result = convert_nfa_to_dfa(**nfa)

        return jsonify({
            "success": True,
            "result": result,
            "original_graph": generate_nfa_dfa_graph(
                nfa, "Original NFA"
            ),
            "dfa_graph": generate_nfa_dfa_graph(
                result, "Converted DFA"
            ),
        })

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    except Exception:
        app.logger.exception("NFA-to-DFA conversion failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while converting the NFA."
        }), 500


@app.route("/api/epsilon-nfa/convert", methods=["POST"])
def epsilon_nfa_to_dfa_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request must contain JSON data."
            }), 400

        epsilon_nfa = {
            "states": data["states"],
            "alphabet": data["alphabet"],
            "start_state": data["start_state"],
            "final_states": data["final_states"],
            "transitions": data["transitions"],
        }

        result = convert_epsilon_nfa_to_dfa(**epsilon_nfa)

        return jsonify({
            "success": True,
            "result": result,
            "original_graph": generate_epsilon_nfa_graph(
                epsilon_nfa, "Original Epsilon-NFA"
            ),
            "dfa_graph": generate_epsilon_nfa_graph(
                result, "Converted DFA"
            ),
        })

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    except Exception:
        app.logger.exception("Epsilon-NFA conversion failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while converting the Epsilon-NFA."
        }), 500


@app.route("/api/dfa/validate", methods=["POST"])
def validate_dfa_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request must contain JSON data."
            }), 400

        result = validate_dfa(
            states=data["states"],
            alphabet=data["alphabet"],
            start_state=data["start_state"],
            final_states=data["final_states"],
            transitions=data["transitions"],
        )

        return jsonify({
            "success": True,
            "result": result,
        })

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    except Exception:
        app.logger.exception("DFA validation failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while validating the DFA."
        }), 500


@app.route("/api/regex/to-nfa", methods=["POST"])
def regex_to_nfa_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request must contain JSON data."
            }), 400

        regex = data.get("regex")

        if not isinstance(regex, str) or not regex.strip():
            return jsonify({
                "success": False,
                "error": "Please provide a regular expression."
            }), 400

        regex = regex.strip()
        result = convert_regex_to_nfa(regex)

        nfa_graph = generate_regex_nfa_graph(
            result, f"Regex to NFA: {regex}"
        )

        return jsonify({
            "success": True,
            "regex": regex,
            "result": result,
            "nfa_graph": nfa_graph,
        })

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    except Exception:
        app.logger.exception("Regex-to-NFA conversion failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while converting the regex."
        }), 500


@app.route("/api/dfa/equivalence", methods=["POST"])
def dfa_equivalence_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request must contain JSON data."
            }), 400

        dfa1 = data.get("dfa1")
        dfa2 = data.get("dfa2")

        if not isinstance(dfa1, dict) or not isinstance(dfa2, dict):
            return jsonify({
                "success": False,
                "error": "Please provide both DFA 1 and DFA 2."
            }), 400

        required_fields = [
            "states",
            "alphabet",
            "start_state",
            "final_states",
            "transitions",
        ]

        for name, dfa in (("DFA 1", dfa1), ("DFA 2", dfa2)):
            missing = [
                field for field in required_fields
                if field not in dfa
            ]

            if missing:
                return jsonify({
                    "success": False,
                    "error": f"{name} is missing fields: {', '.join(missing)}"
                }), 400

        result = check_dfa_equivalence(
            states1=dfa1["states"],
            alphabet1=dfa1["alphabet"],
            start_state1=dfa1["start_state"],
            final_states1=dfa1["final_states"],
            transitions1=dfa1["transitions"],
            states2=dfa2["states"],
            alphabet2=dfa2["alphabet"],
            start_state2=dfa2["start_state"],
            final_states2=dfa2["final_states"],
            transitions2=dfa2["transitions"],
        )

        return jsonify({
            "success": True,
            "result": result,
        })

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    except Exception:
        app.logger.exception("DFA equivalence checking failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while checking DFA equivalence."
        }), 500


# --------------------------------------------------
# CONTEXT-FREE GRAMMAR
# --------------------------------------------------

@app.route("/api/grammar/cfg", methods=["POST"])
def cfg_info_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request must contain JSON data."
            }), 400

        productions = data.get("productions")
        start_symbol = data.get("start_symbol")

        if not isinstance(productions, list) or not productions:
            return jsonify({
                "success": False,
                "error": "Please provide production rules."
            }), 400

        if not isinstance(start_symbol, str) or not start_symbol.strip():
            return jsonify({
                "success": False,
                "error": "Please provide a start symbol."
            }), 400

        result = get_cfg_info(
            productions=productions,
            start_symbol=start_symbol.strip(),
        )

        return jsonify({
            "success": True,
            "result": result,
        })

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("CFG processing failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while processing the grammar."
        }), 500


# --------------------------------------------------
# CFG STRING MEMBERSHIP CHECK
# --------------------------------------------------

@app.route("/api/grammar/cfg/check-string", methods=["POST"])
def cfg_check_string_route():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request must contain JSON data."
            }), 400

        productions = data.get("productions")
        start_symbol = data.get("start_symbol")
        input_string = data.get("input_string")

        if not isinstance(productions, list) or not productions:
            return jsonify({
                "success": False,
                "error": "Please provide production rules."
            }), 400

        if not isinstance(start_symbol, str) or not start_symbol.strip():
            return jsonify({
                "success": False,
                "error": "Please provide a start symbol."
            }), 400

        if not isinstance(input_string, str):
            return jsonify({
                "success": False,
                "error": "Please provide an input string. Use an empty string to test ε."
            }), 400

        grammar = get_cfg_info(
            productions=productions,
            start_symbol=start_symbol.strip(),
        )["grammar"]

        result = check_string_cyk(
            grammar=grammar,
            start_symbol=start_symbol.strip(),
            input_string=input_string,
        )

        return jsonify({
            "success": True,
            "result": result,
        })

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("CFG string membership check failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred while checking the string."
        }), 500


@app.route("/api/grammar/simplify", methods=["POST"])
def simplify_grammar():
    try:
        data = request.get_json(silent=True) or {}

        productions = data.get("productions", [])
        start_symbol = data.get("start_symbol", "S")

        result = get_grammar_simplification(
            productions,
            start_symbol
        )

        return jsonify(result), 200

    except ValueError as error:
        return jsonify({
            "valid": False,
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("Grammar simplification failed")

        return jsonify({
            "valid": False,
            "error": "An internal error occurred during grammar simplification."
        }), 500


@app.route("/api/grammar/cnf", methods=["POST"])
def convert_grammar_to_cnf():
    try:
        data = request.get_json(silent=True) or {}

        productions = data.get("productions", [])
        start_symbol = data.get("start_symbol", "S")

        result = get_cnf(productions, start_symbol)

        return jsonify(result), 200

    except ValueError as error:
        return jsonify({
            "valid": False,
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("CNF conversion failed")

        return jsonify({
            "valid": False,
            "error": "An internal error occurred during CNF conversion."
        }), 500


@app.route("/api/grammar/gnf", methods=["POST"])
def convert_grammar_to_gnf():
    try:
        data = request.get_json(silent=True) or {}

        productions = data.get("productions", [])
        start_symbol = data.get("start_symbol", "S")

        result = get_gnf(productions, start_symbol)

        return jsonify(result), 200

    except ValueError as error:
        return jsonify({
            "valid": False,
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("GNF conversion failed")

        return jsonify({
            "valid": False,
            "error": "An internal error occurred during GNF conversion."
        }), 500
# --------------------------------------------------
# PUSHDOWN AUTOMATA
# --------------------------------------------------

@app.route("/api/pda/simulate", methods=["POST"])
def pda_simulate_route():
    try:
        data = request.get_json(silent=True) or {}

        result = simulate_pda(
            states=data.get("states", []),
            input_alphabet=data.get("input_alphabet", []),
            stack_alphabet=data.get("stack_alphabet", []),
            start_state=data.get("start_state", ""),
            start_stack=data.get("start_stack", "Z"),
            final_states=data.get("final_states", []),
            transitions=data.get("transitions", []),
            input_string=data.get("input_string", ""),
            acceptance_mode=data.get("acceptance_mode", "final_state"),
        )

        pda_graph = generate_pda_graph(result, "Pushdown Automaton")

        return jsonify({
            "success": True,
            "result": result,
            "pda_graph": pda_graph,
        }), 200

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    except Exception:
        app.logger.exception("PDA simulation failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred during PDA simulation."
        }), 500


# --------------------------------------------------
# PDA TO CFG
# --------------------------------------------------

@app.route("/api/pda/to-cfg", methods=["POST"])
def pda_to_cfg_route():
    try:
        data = request.get_json(silent=True) or {}

        result = convert_pda_to_cfg(
            states=data.get("states", []),
            input_alphabet=data.get("input_alphabet", []),
            stack_alphabet=data.get("stack_alphabet", []),
            start_state=data.get("start_state", ""),
            start_stack=data.get("start_stack", "Z"),
            final_states=data.get("final_states", []),
            transitions=data.get("transitions", []),
            acceptance_mode=data.get("acceptance_mode", "empty_stack"),
        )

        return jsonify({"success": True, "result": result}), 200

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    except Exception:
        app.logger.exception("PDA-to-CFG conversion failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred during PDA-to-CFG conversion."
        }), 500


# --------------------------------------------------
# TURING MACHINES
# --------------------------------------------------

@app.route("/api/turing/simulate", methods=["POST"])
def tm_simulate_route():
    try:
        data = request.get_json(silent=True) or {}

        result = simulate_turing_machine(
            states=data.get("states", []),
            input_alphabet=data.get("input_alphabet", []),
            tape_alphabet=data.get("tape_alphabet", []),
            blank_symbol=data.get("blank_symbol", "_"),
            start_state=data.get("start_state", ""),
            accept_states=data.get("accept_states", []),
            reject_states=data.get("reject_states", []),
            transitions=data.get("transitions", []),
            input_string=data.get("input_string", ""),
            max_steps=int(data.get("max_steps", 500)),
        )

        tm_graph = generate_tm_graph(result, "Turing Machine")

        return jsonify({
            "success": True,
            "result": result,
            "tm_graph": tm_graph,
        }), 200

    except (ValueError, KeyError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400

    except Exception:
        app.logger.exception("Turing machine simulation failed")
        return jsonify({
            "success": False,
            "error": "An internal error occurred during Turing machine simulation."
        }), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)