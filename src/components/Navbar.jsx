import { useState } from "react";
import { Link, NavLink } from "react-router-dom";

function Navbar() {
  const [activeDropdown, setActiveDropdown] = useState(null);

  const sections = [
    {
      name: "Finite Automata",
      path: "/finite-automata",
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
      path: "/grammar",
      topics: [
        { name: "Grammar Overview", path: "/grammar" },
        { name: "Context-Free Grammar", path: "/context-free-grammar" },
        { name: "Grammar Simplification", path: "/grammar-simplification" },
        { name: "Chomsky Normal Form", path: "/chomsky-normal-form" },
        { name: "Greibach Normal Form", path: "/greibach-normal-form" },
      ],
    },
    {
      name: "PDA & Turing Machines",
      path: "/pda-and-turing",
      topics: [
        { name: "Pushdown Automata", path: "/pushdown-automata" },
        { name: "PDA to CFG", path: "/pda-to-cfg" },
        { name: "Turing Machines", path: "/turing-machines" },
      ],
    },
  ];

  return (
    <nav className="navbar">
      <Link
        to="/"
        className="navbar-brand"
        onClick={() => setActiveDropdown(null)}
      >
        ParseMind
      </Link>

      <div className="navbar-links">
        <NavLink
          to="/"
          end
          className="navbar-link"
          onClick={() => setActiveDropdown(null)}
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
            <NavLink
              to={section.path}
              className={({ isActive }) =>
                `navbar-link dropdown-trigger ${
                  isActive ? "active" : ""
                }`
              }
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
            </NavLink>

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