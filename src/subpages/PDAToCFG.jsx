import { useState } from "react";
import { Link } from "react-router-dom";

const API_URL = "https://parse-mind.onrender.com/api/pda/to-cfg";

function PDAToCFG() {
  const [states, setStates] = useState("q0, q1");
  const [inputAlphabet, setInputAlphabet] = useState("a, b");
  const [stackAlphabet, setStackAlphabet] = useState("Z, A");
  const [startState, setStartState] = useState("q0");
  const [startStack, setStartStack] = useState("Z");
  const [finalStates, setFinalStates] = useState("");
  const [acceptanceMode, setAcceptanceMode] = useState("empty_stack");
  const [transitions, setTransitions] = useState(
    "q0, a, Z, q0, AZ\nq0, a, A, q0, AA\nq0, b, A, q1, ε\nq1, b, A, q1, ε\nq1, ε, Z, q1, ε"
  );

  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleConvert = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);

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
          acceptance_mode: acceptanceMode,
        }),
      });

      const data = await response.json();
      if (!response.ok || !data.success) {
        throw new Error(data.error || "PDA to CFG conversion failed.");
      }

      setResult(data.result);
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
        <span>PDA to CFG</span>
      </div>

      <header className="tool-header">
        <p className="section-label">SECTION 03 · CONVERSION</p>
        <h1>PDA to CFG</h1>
        <p className="tool-description">
          Convert a Pushdown Automaton into an equivalent Context-Free Grammar
          using the triple-variable construction <code>[p, A, q]</code>.
          Non-generating and unreachable rules are automatically pruned.
        </p>
      </header>

      <section className="tool-content">
        <form className="dfa-form" onSubmit={handleConvert}>
          <div className="form-group">
            <label htmlFor="p2c-states">States</label>
            <input
              id="p2c-states"
              value={states}
              onChange={(e) => setStates(e.target.value)}
              placeholder="q0, q1"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="p2c-input-alphabet">Input Alphabet</label>
            <input
              id="p2c-input-alphabet"
              value={inputAlphabet}
              onChange={(e) => setInputAlphabet(e.target.value)}
              placeholder="a, b"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="p2c-stack-alphabet">Stack Alphabet</label>
            <input
              id="p2c-stack-alphabet"
              value={stackAlphabet}
              onChange={(e) => setStackAlphabet(e.target.value)}
              placeholder="Z, A"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="p2c-start-state">Start State</label>
            <input
              id="p2c-start-state"
              value={startState}
              onChange={(e) => setStartState(e.target.value)}
              placeholder="q0"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="p2c-start-stack">Initial Stack Symbol</label>
            <input
              id="p2c-start-stack"
              value={startStack}
              onChange={(e) => setStartStack(e.target.value)}
              placeholder="Z"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="p2c-mode">Acceptance Mode</label>
            <select
              id="p2c-mode"
              value={acceptanceMode}
              onChange={(e) => setAcceptanceMode(e.target.value)}
            >
              <option value="empty_stack">Empty Stack</option>
              <option value="final_state">Final State</option>
            </select>
          </div>

          {acceptanceMode === "final_state" && (
            <div className="form-group">
              <label htmlFor="p2c-final-states">Final States</label>
              <input
                id="p2c-final-states"
                value={finalStates}
                onChange={(e) => setFinalStates(e.target.value)}
                placeholder="q1"
                required
              />
            </div>
          )}

          <div className="form-group">
            <label htmlFor="p2c-transitions">Transitions</label>
            <textarea
              id="p2c-transitions"
              value={transitions}
              onChange={(e) => setTransitions(e.target.value)}
              rows={7}
              required
            />
            <small>One per line: from, input, pop, to, push (must pop a stack symbol)</small>
          </div>

          <button type="submit" className="tool-button" disabled={loading}>
            {loading ? "Converting..." : "Convert PDA to CFG"}
          </button>
        </form>

        <div className="tool-description">
          <h2>Conversion Notes</h2>
          <p>
            Each variable <strong>[p, A, q]</strong> represents deriving a string
            that moves the PDA from state <code>p</code> to state <code>q</code>{" "}
            while popping <code>A</code> from the stack.
          </p>
          <p>
            Transitions must pop a stack symbol (no <code>ε</code> pop) and push
            at most 3 symbols per transition.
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
                <strong>Start Symbol:</strong> {result.start_symbol}
              </p>
              <p>
                <strong>Productions (after pruning):</strong>{" "}
                {result.production_count} (from {result.raw_rule_count} raw rules)
              </p>
            </div>

            <div className="result-details">
              <h3>Generated CFG Productions</h3>
              {result.cfg_productions.length > 0 ? (
                <div className="grammar-production-list" style={{ marginTop: "14px" }}>
                  {result.cfg_productions.map((rule, index) => (
                    <code key={`${rule}-${index}`}>{rule}</code>
                  ))}
                </div>
              ) : (
                <p>No generating productions remain (the PDA accepts the empty language).</p>
              )}

              <h3>Terminals</h3>
              <p>{result.terminals.join(", ") || "None"}</p>

              <h3>Non-Terminals ({result.non_terminals.length})</h3>
              <p>{result.non_terminals.join(", ") || "None"}</p>
            </div>
          </section>
        )}
      </section>
    </main>
  );
}

export default PDAToCFG;