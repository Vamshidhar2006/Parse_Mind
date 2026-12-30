import { useState } from "react";
import { Link } from "react-router-dom";

const createDefaultDFA = (prefix) => ({
  states: prefix === "A" ? "A,B" : "X,Y",
  alphabet: "0,1",
  start_state: prefix,
  final_states: prefix === "A" ? "B" : "Y",
  transitions:
    prefix === "A"
      ? [
          { from: "A", symbol: "0", to: "A" },
          { from: "A", symbol: "1", to: "B" },
          { from: "B", symbol: "0", to: "A" },
          { from: "B", symbol: "1", to: "B" },
        ]
      : [
          { from: "X", symbol: "0", to: "X" },
          { from: "X", symbol: "1", to: "Y" },
          { from: "Y", symbol: "0", to: "X" },
          { from: "Y", symbol: "1", to: "Y" },
        ],
});

function DFAEquivalence() {
  const [dfa1, setDfa1] = useState(() => createDefaultDFA("A"));
  const [dfa2, setDfa2] = useState(() => createDefaultDFA("X"));
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const updateDFA = (number, field, value) => {
    const setter = number === 1 ? setDfa1 : setDfa2;

    setter((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const updateTransition = (number, index, field, value) => {
    const setter = number === 1 ? setDfa1 : setDfa2;

    setter((previous) => ({
      ...previous,
      transitions: previous.transitions.map((transition, i) =>
        i === index
          ? { ...transition, [field]: value }
          : transition
      ),
    }));
  };

  const addTransition = (number) => {
    const setter = number === 1 ? setDfa1 : setDfa2;

    setter((previous) => ({
      ...previous,
      transitions: [
        ...previous.transitions,
        { from: "", symbol: "", to: "" },
      ],
    }));
  };

  const removeTransition = (number, index) => {
    const setter = number === 1 ? setDfa1 : setDfa2;

    setter((previous) => ({
      ...previous,
      transitions: previous.transitions.filter(
        (_, i) => i !== index
      ),
    }));
  };

  const prepareDFA = (dfa, name) => {
    const states = dfa.states
      .split(",")
      .map((value) => value.trim())
      .filter(Boolean);

    const alphabet = dfa.alphabet
      .split(",")
      .map((value) => value.trim())
      .filter(Boolean);

    const final_states = dfa.final_states
      .split(",")
      .map((value) => value.trim())
      .filter(Boolean);

    const start_state = dfa.start_state.trim();

    if (!states.length || !alphabet.length || !start_state) {
      throw new Error(
        `${name}: Enter the states, alphabet, and start state.`
      );
    }

    if (
      dfa.transitions.some(
        (transition) =>
          !transition.from.trim() ||
          !transition.symbol.trim() ||
          !transition.to.trim()
      )
    ) {
      throw new Error(
        `${name}: Complete or remove empty transitions.`
      );
    }

    return {
      states,
      alphabet,
      start_state,
      final_states,
      transitions: dfa.transitions.map((transition) => ({
        from: transition.from.trim(),
        symbol: transition.symbol.trim(),
        to: transition.to.trim(),
      })),
    };
  };

  const checkEquivalence = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const first = prepareDFA(dfa1, "DFA 1");
      const second = prepareDFA(dfa2, "DFA 2");

      const response = await fetch(
        "https://parse-mind.onrender.com/api/dfa/equivalence",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            dfa1: first,
            dfa2: second,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(
          data.error || "Failed to check DFA equivalence."
        );
      }

      setResult(data.result);
    } catch (err) {
      setError(
        err.message ||
          "Could not connect to the Flask backend."
      );
    } finally {
      setLoading(false);
    }
  };

  const renderDFAForm = (dfa, number, title) => (
    <section className="dfa-form" key={number}>
      <h2>{title}</h2>

      <div className="form-group">
        <label>States (comma-separated)</label>
        <input
          value={dfa.states}
          onChange={(e) =>
            updateDFA(number, "states", e.target.value)
          }
          placeholder="A,B,C"
        />
      </div>

      <div className="form-group">
        <label>Alphabet (comma-separated)</label>
        <input
          value={dfa.alphabet}
          onChange={(e) =>
            updateDFA(number, "alphabet", e.target.value)
          }
          placeholder="0,1"
        />
      </div>

      <div className="form-group">
        <label>Start State</label>
        <input
          value={dfa.start_state}
          onChange={(e) =>
            updateDFA(number, "start_state", e.target.value)
          }
          placeholder="A"
        />
      </div>

      <div className="form-group">
        <label>Final States (comma-separated)</label>
        <input
          value={dfa.final_states}
          onChange={(e) =>
            updateDFA(number, "final_states", e.target.value)
          }
          placeholder="B,C"
        />
      </div>

      <div className="form-group">
        <label>Transitions</label>

        <div className="transition-list">
          <table>
            <thead>
              <tr>
                <th>From</th>
                <th>Symbol</th>
                <th>To</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {dfa.transitions.map((transition, index) => (
                <tr key={index}>
                  {["from", "symbol", "to"].map((field) => (
                    <td key={field}>
                      <input
                        aria-label={`${title} ${field} ${index + 1}`}
                        value={transition[field]}
                        onChange={(e) =>
                          updateTransition(
                            number,
                            index,
                            field,
                            e.target.value
                          )
                        }
                      />
                    </td>
                  ))}

                  <td>
                    <button
                      type="button"
                      className="tool-button"
                      onClick={() =>
                        removeTransition(number, index)
                      }
                    >
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <button
          type="button"
          className="tool-button"
          onClick={() => addTransition(number)}
        >
          + Add Transition
        </button>
      </div>
    </section>
  );

  return (
    <div className="tool-page">
      <div className="tool-breadcrumb">
        <Link to="/">Home</Link>
        {" / "}
        <Link to="/finite-automata">Finite Automata</Link>
        {" / DFA Equivalence"}
      </div>

      <header className="tool-header">
        <h1>DFA Equivalence Checker</h1>
        <p className="tool-description">
          Compare two deterministic finite automata to determine
          whether they accept exactly the same language.
        </p>
      </header>

      <form onSubmit={checkEquivalence}>
        <div className="tool-content">
          <div className="result-graphs">
            {renderDFAForm(dfa1, 1, "DFA 1")}
            {renderDFAForm(dfa2, 2, "DFA 2")}
          </div>

          <button
            type="submit"
            className="tool-button"
            disabled={loading}
          >
            {loading ? "Checking..." : "Check Equivalence"}
          </button>
        </div>
      </form>

      {error && (
        <div className="tool-error">{error}</div>
      )}

      {result && (
        <section className="tool-results">
          <h2>Equivalence Result</h2>

          <div className="result-summary">
            <h3>
              {result.equivalent
                ? "The DFAs are equivalent"
                : "The DFAs are not equivalent"}
            </h3>

            <p>{result.message}</p>
          </div>

          {!result.equivalent && (
            <div className="result-details">
              <h3>Counterexample String</h3>
              <p>
                <strong>
                  {result.counterexample === ""
                    ? "ε (empty string)"
                    : result.counterexample ?? "Not provided"}
                </strong>
              </p>
              <p>
                This string distinguishes the two DFAs: one accepts
                it and the other rejects it.
              </p>
            </div>
          )}
        </section>
      )}
    </div>
  );
}

export default DFAEquivalence;