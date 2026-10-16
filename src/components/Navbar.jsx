import { useState } from "react";
import { Link, NavLink } from "react-router-dom";

function Navbar() {
  const [activeDropdown, setActiveDropdown] = useState(null);

  const sections = [
    {
      name: "Finite Automata",
      topics: [
        { name: "NFA to DFA", path: "/nfa-to-dfa" },
        { name: "Epsilon-NFA", path: "/epsilon-nfa" },
        { name: "DFA Minimization", path: "/dfa-minimization" },
        { name: "DFA Validator", path: "/dfa-validator" },
        { name: "Regex to NFA", path: "/regex-to-nfa" },
        { name: "DFA Equivalence", path: "/dfa-equivalence" },
      ],
    },
    {
      name: "Grammars",
      topics: [
        { name: "Context-Free Grammar", path: "/context-free-grammar" },
        { name: "Grammar Simplification", path: "/grammar-simplification" },
        { name: "Chomsky Normal Form", path: "/chomsky-normal-form" },
        { name: "Greibach Normal Form", path: "/greibach-normal-form" },
      ],
    },
    {
      name: "PDA & Turing Machines",
      topics: [
        { name: "Pushdown Automata", path: "/pushdown-automata" },
        { name: "PDA to CFG", path: "/pda-to-cfg" },
        { name: "Turing Machines", path: "/turing-machines" },
      ],
    },
  ];

  return (
    <nav className="navbar">
      <Link to="/" className="navbar-brand">
        ParseMind
      </Link>

      <div className="navbar-links">
        <NavLink
          to="/"
          end
          className="navbar-link"
        >
          Home
        </NavLink>

        {sections.map((section) => (
          <div
            className="navbar-dropdown"
            key={section.name}
            onMouseEnter={() => setActiveDropdown(section.name)}
            onMouseLeave={() => setActiveDropdown(null)}
          >
            <button
              type="button"
              className="navbar-link dropdown-trigger"
              onClick={() =>
                setActiveDropdown(
                  activeDropdown === section.name
                    ? null
                    : section.name
                )
              }
              aria-expanded={activeDropdown === section.name}
            >
              {section.name}
            </button>

            {activeDropdown === section.name && (
              <div className="dropdown-menu">
                {section.topics.map((topic) => (
                  <Link
                    key={topic.path}
                    to={topic.path}
                    className="dropdown-item"
                    onClick={() => setActiveDropdown(null)}
                  >
                    {topic.name}
                  </Link>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </nav>
  );
}

export default Navbar;
