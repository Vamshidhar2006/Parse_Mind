from flask import Flask, request, jsonify
from flask_cors import CORS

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


if __name__ == "__main__":
    app.run(debug=True, port=5000)