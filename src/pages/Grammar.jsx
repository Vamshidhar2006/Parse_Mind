import { Link } from "react-router-dom";

const grammarTools = [
  {
    number: "01",
    title: "Context-Free Grammar",
    description:
      "Define production rules, inspect terminals and non-terminals, and test whether strings belong to the generated language.",
    path: "/context-free-grammar",
    icon: "λ",
    tag: "CFG",
  },
  {
    number: "02",
    title: "Grammar Simplification",
    description:
      "Simplify grammars by eliminating epsilon productions, unit productions, and useless symbols.",
    path: "/grammar-simplification",
    icon: "G",
    tag: "SIMPLIFICATION",
  },
  {
    number: "03",
    title: "Chomsky Normal Form",
    description:
      "Transform context-free grammars into Chomsky Normal Form for formal language analysis.",
    path: "/chomsky-normal-form",
    icon: "CNF",
    tag: "NORMAL FORM",
  },
  {
    number: "04",
    title: "Greibach Normal Form",
    description:
      "Transform context-free grammars into Greibach Normal Form, where productions begin with terminals.",
    path: "/greibach-normal-form",
    icon: "GNF",
    tag: "NORMAL FORM",
  },
];

function Grammar() {
  return (
    <main className="tool-page grammar-page">
      {/* Page Header */}
      <header className="tool-header grammar-header">
        <span className="section-label">SECTION 02 · FORMAL LANGUAGES</span>

        <h1>Grammar Tools</h1>

        <p>
          Explore formal grammars, analyze production rules, and transform
          context-free grammars into standard forms through interactive tools.
        </p>

        <div className="grammar-header-meta">
          <span>04 LEARNING TOOLS</span>
          <span className="grammar-meta-divider">/</span>
          <span>FORMAL LANGUAGE THEORY</span>
        </div>
      </header>

      {/* Grammar Tools Grid */}
      <section className="grammar-tools-section">
        <div className="grammar-section-heading">
          <div>
            <span className="section-label">EXPLORE THE TOPICS</span>
            <h2>Build your understanding.</h2>
          </div>

          <span className="grammar-tool-count">04 TOOLS</span>
        </div>

        <div className="grammar-tools-grid">
          {grammarTools.map((tool) => (
            <Link
              to={tool.path}
              className="grammar-tool-card"
              key={tool.path}
            >
              <div className="grammar-card-top">
                <div className="grammar-tool-icon">{tool.icon}</div>

                <span className="grammar-tool-number">{tool.number}</span>
              </div>

              <span className="grammar-tool-tag">{tool.tag}</span>

              <h3>{tool.title}</h3>

              <p>{tool.description}</p>

              <div className="grammar-card-footer">
                <span>Explore tool</span>
                <span className="grammar-card-arrow">↗</span>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Bottom Information */}
      <section className="grammar-info-panel">
        <div className="grammar-info-symbol">Σ</div>

        <div>
          <h3>Understand how languages are generated.</h3>
          <p>
            Start with Context-Free Grammar to define production rules and
            test strings. Then explore simplification and normal-form
            transformations.
          </p>
        </div>

        <Link to="/context-free-grammar" className="grammar-info-link">
          Start with CFG <span>→</span>
        </Link>
      </section>
    </main>
  );
}

export default Grammar;