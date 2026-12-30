import { useState } from "react";
import { Link } from "react-router-dom";

function RegexToNFA() {
  const [regex, setRegex] = useState("(a|b)*abb");
  const [result, setResult] = useState(null);
  const [nfaGraph, setNfaGraph] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleConvert = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);
    setNfaGraph("");

    try {
      const response = await fetch(
        "https://parse-mind.onrender.com/api/regex/to-nfa",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ regex }),
        }
      );

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(data.error || "Regex conversion failed.");
      }

      setResult(data.result);
      setNfaGraph(data.nfa_graph);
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
        <span>Regex to NFA</span>
      </div>

      <header className="tool-header">
        <p className="section-label">FINITE AUTOMATA / CONVERSION</p>
        <h1>Regular Expression to NFA</h1>
        <p className="tool-description">
          Transform regular expressions into equivalent nondeterministic
          finite automata using Thompson's construction. Explore how
          union, concatenation, and Kleene star create transitions.
        </p>
      </header>

      <section className="tool-content">
        <form className="dfa-form" onSubmit={handleConvert}>
          <div className="form-group">
            <label htmlFor="regex-input">Regular Expression</label>

            <input
              id="regex-input"
              type="text"
              value={regex}
              onChange={(event) => setRegex(event.target.value)}
              placeholder="Example: (a|b)*abb"
              required
            />

            <small>
              Supported: symbols, | (union), * (Kleene star),
              parentheses, concatenation, and ε.
            </small>
          </div>

          <button
            className="tool-button"
            type="submit"
            disabled={loading}
          >
            {loading ? "Converting..." : "Convert to NFA"}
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
                Regular expression: <strong>{regex}</strong>
              </p>
              <p>
                States: <strong>{result.states.length}</strong>
                {" · "}
                Alphabet symbols: <strong>{result.alphabet.length}</strong>
                {" · "}
                Transitions: <strong>{result.transitions.length}</strong>
              </p>
            </div>

            <div className="result-graphs">
              <div className="result-graph">
                <h3>Generated NFA</h3>

                <div
                  className="graph-visual"
                  dangerouslySetInnerHTML={{ __html: nfaGraph }}
                />
              </div>
            </div>

            <div className="result-details">
              <h3>Automaton Details</h3>

              <p>
                <strong>Start state:</strong> {result.start_state}
              </p>

              <p>
                <strong>Final state(s):</strong>{" "}
                {result.final_states.join(", ")}
              </p>

              <p>
                <strong>Alphabet:</strong>{" "}
                {result.alphabet.join(", ") || "None"}
              </p>

              <h3>Transition Table</h3>

              <div className="transition-list">
                <table>
                  <thead>
                    <tr>
                      <th>From</th>
                      <th>Input</th>
                      <th>To</th>
                    </tr>
                  </thead>

                  <tbody>
                    {result.transitions.map((transition, index) => (
                      <tr key={index}>
                        <td>{transition.from}</td>
                        <td>{transition.symbol}</td>
                        <td>{transition.to}</td>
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

export default RegexToNFA;