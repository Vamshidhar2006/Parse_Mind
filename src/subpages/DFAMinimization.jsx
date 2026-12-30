
import { useState } from "react";
import { Link } from "react-router-dom";

function DFAMinimization() {
  const [states, setStates] = useState("A,B,C,D");
  const [alphabet, setAlphabet] = useState("0,1");
  const [startState, setStartState] = useState("A");
  const [finalStates, setFinalStates] = useState("D");
  const [transitions, setTransitions] = useState(
    "A,0,B\nA,1,C\nB,0,A\nB,1,D\nC,0,D\nC,1,A\nD,0,C\nD,1,B"
  );

  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setResult(null);

    const stateList = states.split(",").map((s) => s.trim()).filter(Boolean);
    const alphabetList = alphabet.split(",").map((s) => s.trim()).filter(Boolean);
    const finalStateList = finalStates.split(",").map((s) => s.trim()).filter(Boolean);

    if (
      new Set(stateList).size !== stateList.length ||
      new Set(alphabetList).size !== alphabetList.length
    ) {
      setError("States and alphabet symbols must not contain duplicates.");
      return;
    }

    if (!stateList.length || !alphabetList.length) {
      setError("Enter at least one state and one input symbol.");
      return;
    }

    if (!stateList.includes(startState.trim())) {
      setError("The start state must be included in the states list.");
      return;
    }

    if (finalStateList.some((s) => !stateList.includes(s))) {
      setError("Every final state must be included in the states list.");
      return;
    }

    const transitionLines = transitions
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean);

    const parsedTransitions = [];

    for (let i = 0; i < transitionLines.length; i++) {
      const parts = transitionLines[i].split(",").map((item) => item.trim());

      if (parts.length !== 3 || parts.some((item) => !item)) {
        setError(
          `Transition line ${i + 1} must use the format: source, symbol, destination.`
        );
        return;
      }

      const [from, symbol, to] = parts;

      if (!stateList.includes(from) || !stateList.includes(to)) {
        setError(`Transition line ${i + 1} contains an undefined state.`);
        return;
      }

      if (!alphabetList.includes(symbol)) {
        setError(`Transition line ${i + 1} contains a symbol outside the alphabet.`);
        return;
      }

      parsedTransitions.push({ from, symbol, to });
    }

    const transitionKeys = parsedTransitions.map(
      (t) => `${t.from}\u0000${t.symbol}`
    );

    if (new Set(transitionKeys).size !== transitionKeys.length) {
      setError("A state cannot have multiple transitions for the same input symbol in a DFA.");
      return;
    }

    const dfaInput = {
      states: stateList,
      alphabet: alphabetList,
      start_state: startState.trim(),
      final_states: finalStateList,
      transitions: parsedTransitions,
    };

    setLoading(true);

    try {
      const response = await fetch("https://parse-mind.onrender.com/api/dfa/minimize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(dfaInput),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.error || data.message || "DFA minimization failed."
        );
      }

      if (data.valid === false || data.success === false) {
        throw new Error(data.error || data.message || "DFA minimization failed.");
      }

      setResult(data);
    } catch (err) {
      setError(
        err.message ||
          "Could not connect to the backend. Check that the backend is running and the API URL is configured."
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
        <span>DFA Minimization</span>
      </div>

      <section className="tool-header">
        <p className="section-label">FINITE AUTOMATA TOOL</p>
        <h1>DFA Minimization</h1>
        <p>
          Minimize a deterministic finite automaton by identifying equivalent
          states and constructing an equivalent DFA with the fewest possible
          states.
        </p>
      </section>

      <section className="tool-content">
        <div className="tool-description">
          <h2>Enter your DFA</h2>
          <p>
            Define the states, input alphabet, start state, final states, and
            transitions. Enter comma-separated values for lists.
          </p>
          <p>
            For each transition, use one line in the format:
            <strong> source state, input symbol, destination state</strong>.
          </p>
        </div>

        <form className="dfa-form" onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="states">States</label>
            <input
              id="states"
              value={states}
              onChange={(e) => setStates(e.target.value)}
              placeholder="A,B,C,D"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="alphabet">Input Alphabet</label>
            <input
              id="alphabet"
              value={alphabet}
              onChange={(e) => setAlphabet(e.target.value)}
              placeholder="0,1"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="startState">Start State</label>
            <input
              id="startState"
              value={startState}
              onChange={(e) => setStartState(e.target.value)}
              placeholder="A"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="finalStates">Final States</label>
            <input
              id="finalStates"
              value={finalStates}
              onChange={(e) => setFinalStates(e.target.value)}
              placeholder="D"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="transitions">Transitions</label>
            <textarea
              id="transitions"
              value={transitions}
              onChange={(e) => setTransitions(e.target.value)}
              placeholder={"A,0,B\nA,1,C\nB,0,A"}
              rows={8}
              required
            />
          </div>

          <button type="submit" className="tool-button" disabled={loading}>
            {loading ? "Minimizing..." : "Minimize DFA"}
          </button>
        </form>

        {error && (
          <div className="tool-error" role="alert">
            <strong>Unable to minimize DFA:</strong> {error}
          </div>
        )}

        {result && (
          <section className="tool-results" aria-live="polite">
            <h2>Minimization Results</h2>

            <div className="result-summary">
              <p>
                <strong>Original reachable states:</strong>{" "}
                {result.result.states.length}
              </p>
              <p>
                <strong>Minimized states:</strong>{" "}
                {result.result.minimized.states.length}
              </p>
            </div>

            <div className="result-graphs">
              <div className="result-graph">
                <h3>Original DFA</h3>
                <div
                  className="graph-visual"
                  dangerouslySetInnerHTML={{ __html: result.original_graph }}
                />
              </div>

              <div className="result-graph">
                <h3>Minimized DFA</h3>
                <div
                  className="graph-visual"
                  dangerouslySetInnerHTML={{ __html: result.minimized_graph }}
                />
              </div>
            </div>

            <div className="result-details">
              <h3>Start State</h3>
              <p>{result.result.minimized.start_state}</p>

              <h3>Final States</h3>
              <p>{result.result.minimized.final_states.join(", ") || "None"}</p>

              <h3>Minimized Transitions</h3>
              <div className="transition-list">
                {result.result.minimized.transitions.map((t, index) => (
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

export default DFAMinimization;