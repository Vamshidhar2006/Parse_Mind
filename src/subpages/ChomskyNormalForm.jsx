
import React, { useState } from "react";

const API_URL = "https://parse-mind.onrender.com/api/grammar/cnf";

function ChomskyNormalForm() {
  const [productions, setProductions] = useState(
    "S -> ABC\nA -> a\nB -> b\nC -> c"
  );
  const [startSymbol, setStartSymbol] = useState("S");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleConvert = async () => {
    const productionList = productions
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean);

    if (productionList.length === 0) {
      setError("Please enter at least one production.");
      setResult(null);
      return;
    }

    if (!startSymbol.trim()) {
      setError("Please enter a start symbol.");
      setResult(null);
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          productions: productionList,
          start_symbol: startSymbol.trim(),
        }),
      });

      const data = await response.json();

      if (!response.ok || data.valid === false) {
        throw new Error(
          data.error || "Unable to convert the grammar to CNF."
        );
      }

      if (!Array.isArray(data.cnf_productions)) {
        throw new Error(
          "The backend response does not contain CNF productions."
        );
      }

      setResult(data);
    } catch (err) {
      setError(
        err.message ||
          "Could not connect to the backend. Make sure Flask is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setProductions("");
    setStartSymbol("S");
    setResult(null);
    setError("");
  };

  // Expand formatted lines into individual production rules.
  const splitProductions = (lines) =>
    (lines || []).flatMap((line) => {
      const separatorIndex = line.indexOf("->");

      if (separatorIndex === -1) {
        return [line];
      }

      const lhs = line.slice(0, separatorIndex).trim();
      const rhs = line.slice(separatorIndex + 2);

      return rhs
        .split("|")
        .map((alternative) => alternative.trim())
        .filter(Boolean)
        .map((alternative) => `${lhs} -> ${alternative}`);
    });

  const cnfRules = splitProductions(result?.cnf_productions);
  const nonTerminals = result?.non_terminals || [];
  const terminals = result?.terminals || [];

  const originalCount = productions
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean).length;

  return (
    <main className="cnf-page">
      <header className="cnf-header">
        <h1>Chomsky Normal Form</h1>
        <p>
          Transform a context-free grammar into Chomsky Normal Form (CNF).
          Productions follow the forms A → BC or A → a. A fresh start
          symbol may produce ε when needed to preserve the empty string.
        </p>
      </header>

      <section className="cnf-form">
        <label className="cnf-label" htmlFor="cnf-productions">
          Grammar Productions
        </label>

        <textarea
          id="cnf-productions"
          className="cnf-textarea"
          value={productions}
          onChange={(event) => setProductions(event.target.value)}
          placeholder={"S -> ABC\nA -> a\nB -> b\nC -> c"}
          rows={8}
          spellCheck={false}
        />

        <label className="cnf-label" htmlFor="cnf-start-symbol">
          Start Symbol
        </label>

        <input
          id="cnf-start-symbol"
          className="cnf-input"
          type="text"
          value={startSymbol}
          onChange={(event) => setStartSymbol(event.target.value)}
          placeholder="S"
        />

        <div className="cnf-actions">
          <button
            type="button"
            className="cnf-convert-button"
            onClick={handleConvert}
            disabled={loading}
          >
            {loading ? "Converting..." : "Convert to CNF"}
          </button>

          <button
            type="button"
            className="cnf-reset-button"
            onClick={handleReset}
            disabled={loading}
          >
            Reset
          </button>
        </div>

        {error && (
          <div className="cnf-error" role="alert">
            {error}
          </div>
        )}
      </section>

      {result && (
        <section className="cnf-results">
          <div className="cnf-panel">
            <h2>Converted Grammar</h2>

            <p>
              Start Symbol:{" "}
              <strong className="cnf-stat">
                {result.start_symbol || startSymbol}
              </strong>
            </p>

            {cnfRules.length > 0 ? (
              <ul className="cnf-production-list">
                {cnfRules.map((rule, index) => (
                  <li key={`${rule}-${index}`}>{rule}</li>
                ))}
              </ul>
            ) : (
              <p>No CNF productions were returned.</p>
            )}
          </div>

          <div className="cnf-panel">
            <h2>Conversion Summary</h2>

            <p>
              Original production lines:{" "}
              <strong className="cnf-stat">{originalCount}</strong>
            </p>

            <p>
              Individual CNF rules:{" "}
              <strong className="cnf-stat">{cnfRules.length}</strong>
            </p>

            <p>
              Non-terminals:{" "}
              <strong className="cnf-stat">
                {nonTerminals.join(", ") || "None"}
              </strong>
            </p>

            <p>
              Terminals:{" "}
              <strong className="cnf-stat">
                {terminals.join(", ") || "None"}
              </strong>
            </p>
          </div>
        </section>
      )}
    </main>
  );
}

export default ChomskyNormalForm;
