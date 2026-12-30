import { Link } from "react-router-dom";

const sections = [
  {
    number: "01",
    symbol: "FA",
    title: "Finite Automata",
    description:
      "Build and analyze finite-state machines with tools for conversions, minimization, string validation, and equivalence checking.",
    tools: "06 INTERACTIVE TOOLS",
    path: "/finite-automata",
  },
  {
    number: "02",
    symbol: "CFG",
    title: "Grammars",
    description:
      "Explore context-free grammars, simplify productions, and transform grammars into standard forms.",
    tools: "04 GRAMMAR TOOLS",
    path: "/grammar",
  },
  {
    number: "03",
    symbol: "PDA",
    title: "PDA & Turing Machines",
    description:
      "Understand stack-based automata, pushdown automata conversions, and the fundamentals of Turing machines.",
    tools: "03 COMPUTATION TOPICS",
    path: "/pda-and-turing",
  },
];

function Home() {
  return (
    <main className="home-page">
      {/* Hero */}
      <section className="hero">
        <div className="hero-content">
          <span className="hero-label">
            THEORY OF COMPUTATION · INTERACTIVE LAB
          </span>

          <h1>
            Explore the logic
            <br />
            behind <span>computation.</span>
          </h1>

          <p>
            Discover automata, visualize algorithms, and understand
            computational theory through interactive learning tools.
          </p>

          <div className="hero-actions">
            <Link to="/finite-automata" className="hero-button">
              Explore the platform <span>→</span>
            </Link>

            <span className="hero-note">
              03 learning sections · One learning space
            </span>
          </div>
        </div>

        <div className="hero-visual" aria-hidden="true">
          <div className="orbit orbit-one">
            <span className="state state-a">A</span>
            <span className="state state-b">B</span>
            <span className="state state-c">C</span>
            <span className="state state-d">D</span>
          </div>

          <div className="orbit orbit-two" />

          <div className="visual-center">
            <span>Σ</span>
            <small>FINITE STATE SYSTEM</small>
          </div>
        </div>
      </section>

      {/* Introduction */}
      <section className="home-intro">
        <div>
          <span className="section-label">YOUR LEARNING SPACE</span>
          <h2>From abstract theory to clear understanding.</h2>
        </div>

        <p>
          Choose a topic and learn at your own pace. Each section brings
          together focused computational tools to help you understand
          concepts through experimentation and visualization.
        </p>
      </section>

      {/* Main sections */}
      <section className="home-sections">
        <div className="home-sections-heading">
          <div>
            <span className="section-label">EXPLORE PARSEMIND</span>
            <h2>Choose your learning path.</h2>
          </div>

          <span className="home-section-count">03 SECTIONS</span>
        </div>

        <div className="home-sections-grid">
          {sections.map((section) => (
            <article className="home-section-card" key={section.number}>
              <div className="section-card-top">
                <div className="section-card-symbol">
                  {section.symbol}
                </div>

                <span className="section-card-number">
                  SECTION {section.number}
                </span>
              </div>

              <div className="home-section-info">
                <h3>{section.title}</h3>
                <p>{section.description}</p>
              </div>

              <div className="section-card-bottom">
                <span className="section-card-tools">
                  {section.tools}
                </span>

                <Link to={section.path} className="section-explore">
                  Explore section <span>↗</span>
                </Link>
              </div>
            </article>
          ))}
        </div>
      </section>

      {/* Statistics */}
      <section className="home-stats">
        <div>
          <span className="stat-value">03</span>
          <span className="stat-label">Learning sections</span>
        </div>

        <div>
          <span className="stat-value">13</span>
          <span className="stat-label">Planned topics and tools</span>
        </div>

        <div>
          <span className="stat-value">∞</span>
          <span className="stat-label">Ways to explore computation</span>
        </div>
      </section>
    </main>
  );
}

export default Home;