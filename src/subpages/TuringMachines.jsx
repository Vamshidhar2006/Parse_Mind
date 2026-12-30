import { useState } from "react";
import { Link } from "react-router-dom";

const API_URL = "https://parse-mind.onrender.com/api/turing/simulate";

function TuringMachines() {
  const [states, setStates] = useState("q0, q1, qaccept");
  const [inputAlphabet, setInputAlphabet] = useState("0, 1");
  const [tapeAlphabet, setTapeAlphabet] = useState("0, 1, _");
  const [blankSymbol, setBlankSymbol] = useState("_");
  const [startState, setStartState] = useState("q0");
  const [acceptStates, setAcceptStates] = useState("qaccept");
  const [rejectStates, setRejectStates] = useState("");
  const [inputString, setInputString] = useState("1011");
  const [maxSteps, setMaxSteps] = useState(500);
  // Default example: flip every 0->1 and 1->0, then accept on blank
  const [transitions, setTransitions] = useState(
    "q0, 0, q0, 1, R\nq0, 1, q0, 0, R\nq0, _, qaccept, _, S"
  );

  const [result, setResult] = useState(null);
  const [tmGraph, setTmGraph] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSimulate = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    setTmGraph("");

    try {
      const transitionList = transitions
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean)
        .map((line, index) => {
          const parts = line.split(",").map((p) => p.trim());
          if (parts.length !== 5) {
            throw new Error(
              `Transition line ${index + 1} must use: from, read, to, write, move`
            );
          }
          return {
            from: parts[0],
            read: parts[1],
            to: parts[2],
            write: parts[3],
            move: parts[4].toUpperCase(),
          };
        });

      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          states: states.split(",").map((s) => s.trim()).filter(Boolean),
          input_alphabet: inputAlphabet.split(",").map((s) => s.trim()).filter(Boolean),
          tape_alphabet: tapeAlphabet.split(",").map((s) => s.trim()).filter(Boolean),
          blank_symbol: blankSymbol.trim(),
          start_state: startState.trim(),
          accept_states: acceptStates.split(",").map((s) => s.trim()).filter(Boolean),
          reject_states: rejectStates.split(",").map((s) => s.trim()).filter(Boolean),
          transitions: transitionList,
          input_string: inputString,
          max_steps: Number(maxSteps) || 500,
        }),
      });

      const data = await response.json();
      if (!response.ok || !data.success) {
        throw new Error(data.error || "Turing machine simulation failed.");
      }

      setResult(data.result);
      setTmGraph(data.tm_graph);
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

  const renderTape = (tapeCells, relativeHead) =>
    tapeCells
      .map((cell, idx) => (idx === relativeHead ? `[${cell}]` : ` ${cell} `))
      .join("");

  return (
    <main className="tool-page">
      <div className="tool-breadcrumb">
        <Link to="/">Home</Link>
        <span>/</span>
        <span>PDA &amp; Turing Machines</span>
        <span>/</span>
        <span>Turing Machines</span>
      </div>

      <header className="tool-header">
        <p className="section-label">SECTION 03 · COMPUTABILITY</p>
        <h1>Turing Machines</h1>
        <p className="tool-description">
          Simulate a deterministic single-tape Turing Machine step by step and
          inspect the tape, head position, and state diagram. Default example
          computes the bitwise complement of a binary string.
        </p>
      </header>

      <section className="tool-content">
        <form className="dfa-form" onSubmit={handleSimulate}>
          <div className="form-group">
            <label htmlFor="tm-states">States</label>
            <input
              id="tm-states"
              value={states}
              onChange={(e) => setStates(e.target.value)}
              placeholder="q0, q1, qaccept"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="tm-input-alphabet">Input Alphabet</label>
            <input
              id="tm-input-alphabet"
              value={inputAlphabet}
              onChange={(e) => setInputAlphabet(e.target.value)}
              placeholder="0, 1"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="tm-tape-alphabet">Tape Alphabet</label>
            <input
              id="tm-tape-alphabet"
              value={tapeAlphabet}
              onChange={(e) => setTapeAlphabet(e.target.value)}
              placeholder="0, 1, _"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="tm-blank">Blank Symbol</label>
            <input
              id="tm-blank"
              value={blankSymbol}
              onChange={(e) => setBlankSymbol(e.target.value)}
              placeholder="_"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="tm-start">Start State</label>
            <input
              id="tm-start"
              value={startState}
              onChange={(e) => setStartState(e.target.value)}
              placeholder="q0"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="tm-accept">Accept States</label>
            <input
              id="tm-accept"
              value={acceptStates}
              onChange={(e) => setAcceptStates(e.target.value)}
              placeholder="qaccept"
            />
          </div>

          <div className="form-group">
            <label htmlFor="tm-reject">Reject States (optional)</label>
            <input
              id="tm-reject"
              value={rejectStates}
              onChange={(e) => setRejectStates(e.target.value)}
              placeholder="qreject"
            />
          </div>

          <div className="form-group">
            <label htmlFor="tm-transitions">Transitions</label>
            <textarea
              id="tm-transitions"
              value={transitions}
              onChange={(e) => setTransitions(e.target.value)}
              rows={7}
              required
            />
            <small>One per line: from, read, to, write, move (L, R, or S)</small>
          </div>

          <div className="form-group">
            <label htmlFor="tm-input">Input String</label>
            <input
              id="tm-input"
              value={inputString}
              onChange={(e) => setInputString(e.target.value)}
              placeholder="1011"
            />
          </div>

          <div className="form-group">
            <label htmlFor="tm-max-steps">Max Steps</label>
            <input
              id="tm-max-steps"
              type="number"
              min="1"
              max="5000"
              value={maxSteps}
              onChange={(e) => setMaxSteps(e.target.value)}
            />
          </div>

          <button type="submit" className="tool-button" disabled={loading}>
            {loading ? "Simulating..." : "Run Turing Machine"}
          </button>
        </form>

        <div className="tool-description">
          <h2>How to Enter Transitions</h2>
          <p>
            Each line follows: <strong>from, read, to, write, move</strong>.
          </p>
          <p>
            Move direction can be <code>L</code> (left), <code>R</code> (right),
            or <code>S</code> (stay).
          </p>
          <p>
            In the trace table, brackets like <code>[1]</code> mark the current
            head position on the tape.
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
                  {result.status.toUpperCase()}
                </span>
              </p>
              <p>
                <strong>Final Tape:</strong> {result.final_tape} ({result.steps} steps)
              </p>
            </div>

            <p style={{ marginBottom: "20px" }}>{result.message}</p>

            {tmGraph && (
              <div className="result-graph" style={{ marginBottom: "24px" }}>
                <h3>Turing Machine Diagram</h3>
                <div
                  className="graph-visual"
                  dangerouslySetInnerHTML={{ __html: tmGraph }}
                />
              </div>
            )}

            <div className="result-details">
              <h3>Tape Execution Trace</h3>
              <div className="transition-list" style={{ display: "block" }}>
                <table>
                  <thead>
                    <tr>
                      <th>Step</th>
                      <th>State</th>
                      <th>Tape ([head])</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.trace.map((row) => (
                      <tr key={row.step}>
                        <td>{row.step}</td>
                        <td>{row.state}</td>
                        <td style={{ fontFamily: "Consolas, monospace" }}>
                          {renderTape(row.tape, row.relative_head)}
                        </td>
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

export default TuringMachines;