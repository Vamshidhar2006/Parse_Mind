import { useState } from "react";
import { Link } from "react-router-dom";

const API_URL = "https://parse-mind.onrender.com/api/nfa/convert";

function NFAToDFA() {
  const [states, setStates] = useState("A,B,C");
  const [alphabet, setAlphabet] = useState("0,1");
  const [startState, setStartState] = useState("A");
  const [finalStates, setFinalStates] = useState("C");
  const [transitions, setTransitions] = useState(
    "A,0,A\nA,0,B\nA,1,A\nB,1,C\nC,0,C\nC,1,C"
  );

  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const transitionList = transitions
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean)
        .map((line) => {
          const parts = line.split(",").map((item) => item.trim());

          if (parts.length !== 3 || parts.some((item) => !item)) {
            throw new Error(
              "Each transition must use the format: source,symbol,destination"
            );
          }

          const [from, symbol, to] = parts;
          return { from, symbol, to };
        });

      const payload = {
        states: states.split(",").map((s) => s.trim()).filter(Boolean),
        alphabet: alphabet.split(",").map((s) => s.trim()).filter(Boolean),
        start_state: startState.trim(),
        final_states: finalStates
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        transitions: transitionList,
      };

      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(data.error || "NFA conversion failed.");
      }

      setResult(data);
    } catch (err) {
      setError(
        err instanceof TypeError
          ? "Cannot connect to Flask. Check that the backend is running."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  };

  const graphUrl = (svg) =>
    `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;

  return (
    <main className="tool-page">
      <div className="tool-breadcrumb">
        <Link to="/">Home</Link>
        <span>/</span>
        <Link to="/finite-automata">Finite Automata</Link>
        <span>/</span>
        <span>NFA to DFA</span>
      </div>

      <section className="tool-header">
        <p className="section-label">FINITE AUTOMATA</p>
        <h1>NFA to DFA Conversion</h1>
        <p>
          Convert a nondeterministic finite automaton into an equivalent
          deterministic finite automaton using subset construction.
        </p>
      </section>

      <section className="tool-content">
        <div className="tool-description">
          <h2>Define your NFA</h2>
          <p>
            Enter the states and alphabet as comma-separated values.
            An NFA can have multiple destinations for the same state
            and input symbol.
          </p>
          <p>
            Enter one transition per line using:
            <strong> source,symbol,destination</strong>
          </p>
        </div>

        <form className="dfa-form" onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="nfa-states">States</label>
            <input
              id="nfa-states"
              value={states}
              onChange={(e) => setStates(e.target.value)}
              placeholder="A,B,C"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="nfa-alphabet">Input Alphabet</label>
            <input
              id="nfa-alphabet"
              value={alphabet}
              onChange={(e) => setAlphabet(e.target.value)}
              placeholder="0,1"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="nfa-start">Start State</label>
            <input
              id="nfa-start"
              value={startState}
              onChange={(e) => setStartState(e.target.value)}
              placeholder="A"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="nfa-finals">Final States</label>
            <input
              id="nfa-finals"
              value={finalStates}
              onChange={(e) => setFinalStates(e.target.value)}
              placeholder="C"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="nfa-transitions">Transitions</label>
            <textarea
              id="nfa-transitions"
              value={transitions}
              onChange={(e) => setTransitions(e.target.value)}
              rows={9}
              placeholder={"A,0,A\nA,0,B\nB,1,C"}
              required
            />
          </div>

          <button
            type="submit"
            className="tool-button"
            disabled={loading}
          >
            {loading ? "Converting..." : "Convert NFA to DFA"}
          </button>
        </form>

        {error && (
          <p className="tool-error" role="alert">
            {error}
          </p>
        )}

        {result && (
          <section className="tool-results">
            <h2>Conversion Results</h2>

            <div className="result-summary">
              <p>
                DFA states: {result.result.states.length}
              </p>
              <p>
                DFA final states: {result.result.final_states.length}
              </p>
            </div>

            <div className="result-graphs">
              <div className="result-graph">
                <h3>Original NFA</h3>
                {result.original_graph ? (
                  <img
                    src={graphUrl(result.original_graph)}
                    alt="Original NFA state diagram"
                  />
                ) : (
                  <p>Original NFA diagram was not returned by the backend.</p>
                )}
              </div>

              <div className="result-graph">
                <h3>Converted DFA</h3>
                <img
                  src={graphUrl(result.dfa_graph)}
                  alt="Converted DFA state diagram"
                />
              </div>
            </div>

            <div className="result-details">
              <h3>DFA States</h3>
              <p>{result.result.states.join(", ")}</p>

              <h3>Start State</h3>
              <p>{result.result.start_state}</p>

              <h3>Final States</h3>
              <p>{result.result.final_states.join(", ") || "None"}</p>

              <h3>DFA Transitions</h3>
              <div className="transition-list">
                {result.result.transitions.map((t, index) => (
                  <p key={`${t.from}-${t.symbol}-${index}`}>
                    {t.from} on {t.symbol} goes to {t.to}
                  </p>
                ))}
              </div>
            </div>
          </section>
        )}
      </section>
    </main>
  );
}

export default NFAToDFA;