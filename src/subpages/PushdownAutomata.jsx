import { useState } from "react";
import { Link } from "react-router-dom";

const API_URL = "https://parse-mind.onrender.com/api/pda/simulate";

function PushdownAutomata() {
  const [states, setStates] = useState("q0, q1, q2");
  const [inputAlphabet, setInputAlphabet] = useState("a, b");
  const [stackAlphabet, setStackAlphabet] = useState("Z, A");
  const [startState, setStartState] = useState("q0");
  const [startStack, setStartStack] = useState("Z");
  const [finalStates, setFinalStates] = useState("q2");
  const [acceptanceMode, setAcceptanceMode] = useState("final_state");
  const [inputString, setInputString] = useState("aabb");
  // Format: from, input, pop, to, push
  const [transitions, setTransitions] = useState(
    "q0, a, Z, q0, AZ\nq0, a, A, q0, AA\nq0, b, A, q1, ε\nq1, b, A, q1, ε\nq1, ε, Z, q2, Z"
  );

  const [result, setResult] = useState(null);
  const [pdaGraph, setPdaGraph] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSimulate = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    setPdaGraph("");

    try {
      const transitionList = transitions
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean)
        .map((line, index) => {
          const parts = line.split(",").map((p) => p.trim());
          if (parts.length !== 5) {
            throw new Error(
              `Transition line ${index + 1} must use: from, input, pop, to, push`
            );
          }
          return {
            from: parts[0],
            input: parts[1],
            pop: parts[2],
            to: parts[3],
            push: parts[4],
          };
        });

      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          states: states.split(",").map((s) => s.trim()).filter(Boolean),
          input_alphabet: inputAlphabet.split(",").map((s) => s.trim()).filter(Boolean),
          stack_alphabet: stackAlphabet.split(",").map((s) => s.trim()).filter(Boolean),
          start_state: startState.trim(),
          start_stack: startStack.trim(),
          final_states: finalStates.split(",").map((s) => s.trim()).filter(Boolean),
          transitions: transitionList,
          input_string: inputString,
          acceptance_mode: acceptanceMode,
        }),
      });

      const data = await response.json();
      if (!response.ok || !data.success) {
        throw new Error(data.error || "PDA simulation failed.");
      }

      setResult(data.result);
      setPdaGraph(data.pda_graph);
    } catch (err) {
      setError(
        err instanceof TypeError
          ? "Could not connect to Flask. Make sure the backend is running on port 5000."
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
        <span>PDA &amp; Turing Machines</span>
        <span>/</span>
        <span>Pushdown Automata</span>
      </div>

      <header className="tool-header">
        <p className="section-label">SECTION 03 · STACK AUTOMATA</p>
        <h1>Pushdown Automata</h1>
        <p className="tool-description">
          Define a Pushdown Automaton (PDA), visualize its transition diagram,
          and simulate string acceptance with a step-by-step stack trace.
          Default example recognizes aⁿbⁿ (n ≥ 1).
        </p>
      </header>

      <section className="tool-content">
        <form className="dfa-form" onSubmit={handleSimulate}>
          <div className="form-group">
            <label htmlFor="pda-states">States</label>
            <input
              id="pda-states"
              value={states}
              onChange={(e) => setStates(e.target.value)}
              placeholder="q0, q1, q2"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="pda-input-alphabet">Input Alphabet</label>
            <input
              id="pda-input-alphabet"
              value={inputAlphabet}
              onChange={(e) => setInputAlphabet(e.target.value)}
              placeholder="a, b"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="pda-stack-alphabet">Stack Alphabet</label>
            <input
              id="pda-stack-alphabet"
              value={stackAlphabet}
              onChange={(e) => setStackAlphabet(e.target.value)}
              placeholder="Z, A"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="pda-start-state">Start State</label>
            <input
              id="pda-start-state"
              value={startState}
              onChange={(e) => setStartState(e.target.value)}
              placeholder="q0"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="pda-start-stack">Initial Stack Symbol</label>
            <input
              id="pda-start-stack"
              value={startStack}
              onChange={(e) => setStartStack(e.target.value)}
              placeholder="Z"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="pda-final-states">Final States</label>
            <input
              id="pda-final-states"
              value={finalStates}
              onChange={(e) => setFinalStates(e.target.value)}
              placeholder="q2"
            />
          </div>

          <div className="form-group">
            <label htmlFor="pda-mode">Acceptance Mode</label>
            <select
              id="pda-mode"
              value={acceptanceMode}
              onChange={(e) => setAcceptanceMode(e.target.value)}
            >
              <option value="final_state">Final State</option>
              <option value="empty_stack">Empty Stack</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="pda-transitions">Transitions</label>
            <textarea
              id="pda-transitions"
              value={transitions}
              onChange={(e) => setTransitions(e.target.value)}
              rows={7}
              required
            />
            <small>One per line: from, input, pop, to, push (use ε for epsilon)</small>
          </div>

          <div className="form-group">
            <label htmlFor="pda-input-string">Input String</label>
            <input
              id="pda-input-string"
              value={inputString}
              onChange={(e) => setInputString(e.target.value)}
              placeholder="aabb"
            />
          </div>

          <button type="submit" className="tool-button" disabled={loading}>
            {loading ? "Simulating..." : "Simulate PDA"}
          </button>
        </form>

        <div className="tool-description">
          <h2>How to Enter Transitions</h2>
          <p>
            Each line follows: <strong>from, input, pop, to, push</strong>.
          </p>
          <p>
            For example, <code>q0, a, Z, q0, AZ</code> means: in state{" "}
            <code>q0</code>, reading <code>a</code> with <code>Z</code> on top
            of the stack, transition to <code>q0</code>, pop <code>Z</code>, and
            push <code>AZ</code> (<code>A</code> becomes the new top).
          </p>
          <p>
            Use <code>ε</code> (or <code>epsilon</code>) for no input consumed,
            no pop, or empty push.
          </p>
        </div>

        {error && (
          <div className="tool-error" role="alert">
            {error}
          </div>
        )}

        {result && (
          <section className="tool-results" aria-live="polite">
            <div className="result-summary">
              <p>
                <strong>Status:</strong>{" "}
                <span className={result.accepted ? "cfg-valid" : "cfg-invalid"}>
                  {result.accepted ? "✓ Accepted" : "✕ Rejected"}
                </span>
              </p>
              <p>
                <strong>Steps Explored:</strong> {result.steps_explored}
              </p>
            </div>

            <p style={{ marginBottom: "20px" }}>{result.message}</p>

            {pdaGraph && (
              <div className="result-graph" style={{ marginBottom: "24px" }}>
                <h3>PDA State Diagram</h3>
                <div
                  className="graph-visual"
                  dangerouslySetInnerHTML={{ __html: pdaGraph }}
                />
              </div>
            )}

            <div className="result-details">
              <h3>Execution &amp; Stack Trace</h3>
              <div className="transition-list" style={{ display: "block" }}>
                <table>
                  <thead>
                    <tr>
                      <th>Step</th>
                      <th>State</th>
                      <th>Remaining Input</th>
                      <th>Stack (top → bottom)</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.trace.map((row) => (
                      <tr key={row.step}>
                        <td>{row.step}</td>
                        <td>{row.state}</td>
                        <td>{row.remaining_input}</td>
                        <td>{row.stack}</td>
                        <td>{row.action}</td>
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

export default PushdownAutomata;