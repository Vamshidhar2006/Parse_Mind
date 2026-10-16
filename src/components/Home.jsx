import { Link } from "react-router-dom";

function Home() {
  return (
    <div className="home-page">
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
              Enter Finite Automata <span>→</span>
            </Link>

            <span className="hero-note">
              06 tools · One learning space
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

      <section className="home-intro">
        <div>
          <span className="section-label">YOUR LEARNING SPACE</span>
          <h2>From abstract theory to clear understanding.</h2>
        </div>

        <p>
          Work through core concepts with dedicated tools for conversions,
          state minimization, string recognition, and equivalence checking.
          Each tool is designed to make the underlying logic easier to follow.
        </p>
      </section>

      <section className="home-section-card">
        <div className="section-card-symbol">FA</div>

        <div className="home-section-info">
          <span className="section-label">SECTION 01</span>
          <h2>Finite Automata</h2>
          <p>
            Build and analyze finite-state machines using six focused
            computational tools.
          </p>
        </div>

        <Link to="/finite-automata" className="section-explore">
          Explore section <span>↗</span>
        </Link>
      </section>

      <section className="home-stats">
        <div>
          <span className="stat-value">06</span>
          <span className="stat-label">Interactive tools planned</span>
        </div>

        <div>
          <span className="stat-value">01</span>
          <span className="stat-label">Unified learning space</span>
        </div>

        <div>
          <span className="stat-value">∞</span>
          <span className="stat-label">Ways to explore computation</span>
        </div>
      </section>
    </div>
  );
}

export default Home;