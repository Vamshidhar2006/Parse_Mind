import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Navbar from "./components/Navbar";
import Home from "./components/Home";
import FiniteAutomata from "./pages/FiniteAutomata";

import DFAMinimization from "./subpages/DFAMinimization";
import NFAToDFA from "./subpages/NFAToDFA";
import EpsilonNFA from "./subpages/EpsilonNFA";
import DFAValidator from "./subpages/DFAValidator";
import RegexToNFA from "./subpages/RegexToNFA";
import DFAEquivalence from "./subpages/DFAEquivalence";

function ComingSoon({ title }) {
  return (
    <main className="tool-page">
      <section className="tool-header">
        <p className="section-label">PARSEMIND</p>
        <h1>{title}</h1>
        <p>This section is under development. Check back soon.</p>
      </section>
    </main>
  );
}

function App() {
  return (
    <BrowserRouter>
      <div className="app">
        <Navbar />

        <Routes>
          <Route path="/" element={<Home />} />

          <Route
            path="/finite-automata"
            element={<FiniteAutomata />}
          />

          <Route
            path="/dfa-minimization"
            element={<DFAMinimization />}
          />
          <Route
    path="/nfa-to-dfa"
    element={<NFAToDFA />}
  />

  <Route
    path="/epsilon-nfa"
    element={<EpsilonNFA />}
  />


<Route
  path="/dfa-validator"
  element={<DFAValidator />}
/>
          <Route
  path="/regex-to-nfa"
  element={<RegexToNFA />}
/>
<Route
  path="/dfa-equivalence"
  element={<DFAEquivalence />}
/>
          <Route
            path="/context-free-grammar"
            element={<ComingSoon title="Context-Free Grammar" />}
          />

          <Route
            path="/grammar-simplification"
            element={<ComingSoon title="Grammar Simplification" />}
          />

          <Route
            path="/chomsky-normal-form"
            element={<ComingSoon title="Chomsky Normal Form" />}
          />

          <Route
            path="/greibach-normal-form"
            element={<ComingSoon title="Greibach Normal Form" />}
          />

          <Route
            path="/pushdown-automata"
            element={<ComingSoon title="Pushdown Automata" />}
          />

          <Route
            path="/pda-to-cfg"
            element={<ComingSoon title="PDA to CFG" />}
          />

          <Route
            path="/turing-machines"
            element={<ComingSoon title="Turing Machines" />}
          />

          <Route
            path="*"
            element={<Navigate to="/" replace />}
          />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;