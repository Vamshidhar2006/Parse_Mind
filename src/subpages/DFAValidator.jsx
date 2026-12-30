import { useState } from "react";
import { Link } from "react-router-dom";

function DFAValidator() {
  const [states, setStates] = useState("A, B, C");
  const [alphabet, setAlphabet] = useState("0, 1");
  const [startState, setStartState] = useState("A");
  const [finalStates, setFinalStates] = useState("C");

  const [transitions, setTransitions] = useState(
    "A, 0, B\nA, 1, A\nB, 0, C\nB, 1, A\nC, 0, C\nC, 1, B"
  );

  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleValidate = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const stateList = states
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean);

      const alphabetList = alphabet
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean);

      const finalStateList = finalStates
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean);

      const transitionList = transitions
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean)
        .map((line) => {
          const parts = line.split(",").map((item) => item.trim());

          if (parts.length !== 3 || parts.some((part) => !part)) {
            throw new Error(
              `Invalid transition: "${line}". Use From, Symbol, To.`
            );
          }

          return {
            from: parts[0],
            symbol: parts[1],
            to: parts[2],
          };
        });

      const response = await fetch(
        "https://parse-mind.onrender.com/api/dfa/validate",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            states: stateList,
            alphabet: alphabetList,
            start_state: startState.trim(),
            final_states: finalStateList,
            transitions: transitionList,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(data.error || "DFA validation failed.");
      }

      setResult(data.result);
    } catch (err) {
      setError(
        err instanceof TypeError
          ? "Could not connect to the backend. Make sure Flask is running on port 5000."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="tool-page">
      <div className="tool-breadcrumb">
        <Link to="/">Home</Link>
        <span>/</span>
        <Link to="/finite-automata">Finite Automata</Link>
        <span>/</span>
        <span>DFA Validator</span>
      </div>

      <header className="tool-header">
        <p className="section-label">FINITE AUTOMATA / VALIDATION</p>
        <h1>DFA Validator</h1>
        <p className="tool-description">
          Verify whether your automaton satisfies the rules of a
          Deterministic Finite Automaton. Check transitions, states,
          alphabet symbols, and reachability.
        </p>
      </header>

      <section className="tool-content">
        <form className="dfa-form" onSubmit={handleValidate}>
          <div className="form-group">
            <label htmlFor="validator-states">States</label>
            <input
              id="validator-states"
              value={states}
              onChange={(e) => setStates(e.target.value)}
              placeholder="A, B, C"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="validator-alphabet">Input Alphabet</label>
            <input
              id="validator-alphabet"
              value={alphabet}
              onChange={(e) => setAlphabet(e.target.value)}
              placeholder="0, 1"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="validator-start">Start State</label>
            <input
              id="validator-start"
              value={startState}
              onChange={(e) => setStartState(e.target.value)}
              placeholder="A"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="validator-finals">Final States</label>
            <input
              id="validator-finals"
              value={finalStates}
              onChange={(e) => setFinalStates(e.target.value)}
              placeholder="C"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="validator-transitions">Transitions</label>
            <textarea
              id="validator-transitions"
              value={transitions}
              onChange={(e) => setTransitions(e.target.value)}
              placeholder={"A, 0, B\nA, 1, A\nB, 0, C"}
              rows={8}
              required
            />
            <small>One transition per line: From, Symbol, To</small>
          </div>

          <button
            className="tool-button"
            type="submit"
            disabled={loading}
          >
            {loading ? "Validating..." : "Validate DFA"}
          </button>
        </form>

        {error && (
          <div className="tool-error" role="alert">
            {error}
          </div>
        )}

        {result && (
          <section className="tool-results">
            <div className="result-summary">
              <h2>
                {result.valid
                  ? "✓ Valid DFA"
                  : "✕ Invalid DFA"}
              </h2>

              <p>{result.message}</p>

              <p>
                <strong>States:</strong> {result.state_count}
                {" · "}
                <strong>Alphabet symbols:</strong>{" "}
                {result.alphabet_size}
                {" · "}
                <strong>Transitions:</strong>{" "}
                {result.transition_count}
              </p>
            </div>

            {result.errors?.length > 0 && (
              <div className="result-details">
                <h3>Validation Errors</h3>
                <ul>
                  {result.errors.map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}
                </ul>
              </div>
            )}

            {result.warnings?.length > 0 && (
              <div className="result-details">
                <h3>Warnings</h3>
                <ul>
                  {result.warnings.map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}
                </ul>
              </div>
            )}

            {result.valid && result.warnings?.length === 0 && (
              <div className="result-details">
                <h3>All Checks Passed</h3>
                <p>
                  Every state has exactly one transition for each
                  alphabet symbol, and no unreachable states were found.
                </p>
              </div>
            )}
          </section>
        )}
      </section>
    </main>
  );
}

export default DFAValidator;