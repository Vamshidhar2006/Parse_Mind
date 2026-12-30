import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Navbar from "./components/Navbar";
import Home from "./components/Home";

import FiniteAutomata from "./pages/FiniteAutomata";
import Grammar from "./pages/Grammar";
import PDATuring from "./pages/PDATuring";

import DFAMinimization from "./subpages/DFAMinimization";
import NFAToDFA from "./subpages/NFAToDFA";
import EpsilonNFA from "./subpages/EpsilonNFA";
import DFAValidator from "./subpages/DFAValidator";
import RegexToNFA from "./subpages/RegexToNFA";
import DFAEquivalence from "./subpages/DFAEquivalence";
import CFG from "./subpages/CFG";
import GrammarSimplification from "./subpages/GrammarSimplification";
import ChomskyNormalForm from "./subpages/ChomskyNormalForm";
import GreibachNormalForm from "./subpages/GreibachNormalForm";
import PushdownAutomata from "./subpages/PushdownAutomata";
import PDAToCFG from "./subpages/PDAToCFG";
import TuringMachines from "./subpages/TuringMachines";

function App() {
  return (
    <BrowserRouter>
      <div className="app">
        <Navbar />

        <Routes>
          {/* Home */}
          <Route path="/" element={<Home />} />

          {/* Finite Automata */}
          <Route path="/finite-automata" element={<FiniteAutomata />} />
          <Route path="/dfa-minimization" element={<DFAMinimization />} />
          <Route path="/nfa-to-dfa" element={<NFAToDFA />} />
          <Route path="/epsilon-nfa" element={<EpsilonNFA />} />
          <Route path="/dfa-validator" element={<DFAValidator />} />
          <Route path="/regex-to-nfa" element={<RegexToNFA />} />
          <Route path="/dfa-equivalence" element={<DFAEquivalence />} />

          {/* Grammar Section */}
          <Route path="/grammar" element={<Grammar />} />
          <Route path="/context-free-grammar" element={<CFG />} />
          <Route
            path="/grammar-simplification"
            element={<GrammarSimplification />}
          />
          <Route
            path="/chomsky-normal-form"
            element={<ChomskyNormalForm />}
          />
          <Route
            path="/greibach-normal-form"
            element={<GreibachNormalForm />}
          />

          {/* PDA & Turing Machines Section */}
          <Route path="/pda-and-turing" element={<PDATuring />} />
          <Route path="/pushdown-automata" element={<PushdownAutomata />} />
          <Route path="/pda-to-cfg" element={<PDAToCFG />} />
          <Route path="/turing-machines" element={<TuringMachines />} />

          {/* Unknown Routes */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;