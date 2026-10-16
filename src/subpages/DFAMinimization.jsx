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

  const handleSubmit = (event) => {
    event.preventDefault();

    const dfaInput = {
      states: states.split(",").map((state) => state.trim()).filter(Boolean),
      alphabet: alphabet
        .split(",")
        .map((symbol) => symbol.trim())
        .filter(Boolean),
      start_state: startState.trim(),
      final_states: finalStates
        .split(",")
        .map((state) => state.trim())
        .filter(Boolean),
      transitions: transitions
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean)
        .map((line) => {
          const [from, symbol, to] = line.split(",").map((item) => item.trim());
          return { from, symbol, to };
        }),
    };

    console.log("DFA input:", dfaInput);
    alert("DFA input captured. Backend integration will be added next.");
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
          Minimize a deterministic finite automaton by identifying
          equivalent states and constructing an equivalent DFA with
          the fewest possible states.
        </p>
      </section>

      <section className="tool-content">
        <div className="tool-description">
          <h2>Enter your DFA</h2>
          <p>
            Define the states, input alphabet, start state, final states,
            and transitions. Enter comma-separated values for lists.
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
              type="text"
              value={states}
              onChange={(event) => setStates(event.target.value)}
              placeholder="A,B,C,D"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="alphabet">Input Alphabet</label>
            <input
              id="alphabet"
              type="text"
              value={alphabet}
              onChange={(event) => setAlphabet(event.target.value)}
              placeholder="0,1"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="startState">Start State</label>
            <input
              id="startState"
              type="text"
              value={startState}
              onChange={(event) => setStartState(event.target.value)}
              placeholder="A"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="finalStates">Final States</label>
            <input
              id="finalStates"
              type="text"
              value={finalStates}
              onChange={(event) => setFinalStates(event.target.value)}
              placeholder="D"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="transitions">Transitions</label>
            <textarea
              id="transitions"
              value={transitions}
              onChange={(event) => setTransitions(event.target.value)}
              placeholder={"A,0,B\nA,1,C\nB,0,A"}
              rows={8}
              required
            />
          </div>

          <button type="submit" className="tool-button">
            Minimize DFA
          </button>
        </form>
      </section>
    </main>
  );
}

export default DFAMinimization;
