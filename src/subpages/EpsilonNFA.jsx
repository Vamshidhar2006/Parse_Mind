import { useState } from "react";
import { Link } from "react-router-dom";

function EpsilonNFA() {
  const [states, setStates] = useState("A, B, C");
  const [alphabet, setAlphabet] = useState("0, 1");
  const [startState, setStartState] = useState("A");
  const [finalStates, setFinalStates] = useState("C");

  const [transitions, setTransitions] = useState(
    "A, ε, B\nB, 0, B\nB, 1, C\nC, ε, A"
  );

  const [result, setResult] = useState(null);
  const [originalGraph, setOriginalGraph] = useState("");
  const [dfaGraph, setDfaGraph] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleConvert = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);
    setOriginalGraph("");
    setDfaGraph("");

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

          let symbol = parts[1];

          if (symbol.toLowerCase() === "epsilon" || symbol === "Ɛ") {
            symbol = "ε";
          }

          return {
            from: parts[0],
            symbol,
            to: parts[2],
          };
        });

      const response = await fetch(
        "https://parse-mind.onrender.com/api/epsilon-nfa/convert",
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
        throw new Error(data.error || "Epsilon-NFA conversion failed.");
      }

      setResult(data.result);
      setOriginalGraph(data.original_graph);
      setDfaGraph(data.dfa_graph);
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
        <span>Epsilon-NFA</span>
      </div>

      <header className="tool-header">
        <p className="section-label">FINITE AUTOMATA / CONVERSION</p>
        <h1>Epsilon-NFA to DFA</h1>
        <p className="tool-description">
          Transform an epsilon-NFA into an equivalent DFA using epsilon
          closures and subset construction. Explore how transitions without
          consuming input affect the resulting states.
        </p>
      </header>

      <section className="tool-content">
        <form className="dfa-form" onSubmit={handleConvert}>
          <div className="form-group">
            <label htmlFor="epsilon-states">States</label>
            <input
              id="epsilon-states"
              value={states}
              onChange={(e) => setStates(e.target.value)}
              placeholder="A, B, C"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="epsilon-alphabet">Input Alphabet</label>
            <input
              id="epsilon-alphabet"
              value={alphabet}
              onChange={(e) => setAlphabet(e.target.value)}
              placeholder="0, 1"
              required
            />
            <small>Do not include ε in the input alphabet.</small>
          </div>

          <div className="form-group">
            <label htmlFor="epsilon-start">Start State</label>
            <input
              id="epsilon-start"
              value={startState}
              onChange={(e) => setStartState(e.target.value)}
              placeholder="A"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="epsilon-finals">Final States</label>
            <input
              id="epsilon-finals"
              value={finalStates}
              onChange={(e) => setFinalStates(e.target.value)}
              placeholder="C"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="epsilon-transitions">Transitions</label>
            <textarea
              id="epsilon-transitions"
              value={transitions}
              onChange={(e) => setTransitions(e.target.value)}
              placeholder={"A, ε, B\nB, 0, B\nB, 1, C"}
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
            {loading ? "Converting..." : "Convert to DFA"}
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
              <h2>Conversion Complete</h2>
              <p>
                The equivalent DFA has{" "}
                <strong>{result.states.length}</strong> reachable states.
              </p>
            </div>

            <div className="result-graphs">
              <div className="result-graph">
                <h3>Original Epsilon-NFA</h3>
                <div
                  className="graph-visual"
                  dangerouslySetInnerHTML={{ __html: originalGraph }}
                />
              </div>

              <div className="result-graph">
                <h3>Converted DFA</h3>
                <div
                  className="graph-visual"
                  dangerouslySetInnerHTML={{ __html: dfaGraph }}
                />
              </div>
            </div>

            <div className="result-details">
              <h3>DFA Details</h3>
              <p>
                <strong>Start state:</strong> {result.start_state}
              </p>
              <p>
                <strong>Final states:</strong>{" "}
                {result.final_states.join(", ") || "None"}
              </p>

              <h3>Transition Table</h3>
              <div className="transition-list">
                <table>
                  <thead>
                    <tr>
                      <th>Current State</th>
                      {result.alphabet.map((symbol) => (
                        <th key={symbol}>{symbol}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {result.states.map((state) => (
                      <tr key={state}>
                        <td>
                          {state}
                          {state === result.start_state ? " (Start)" : ""}
                          {result.final_states.includes(state)
                            ? " (Final)"
                            : ""}
                        </td>
                        {result.alphabet.map((symbol) => {
                          const transition = result.transitions.find(
                            (item) =>
                              item.from === state &&
                              item.symbol === symbol
                          );

                          return (
                            <td key={symbol}>
                              {transition ? transition.to : "—"}
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </section>
        )}
      </section>
    </main>
  );
}

export default EpsilonNFA;