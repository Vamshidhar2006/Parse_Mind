import { Link } from "react-router-dom";

const topics = [
  {
    number: "01",
    title: "Pushdown Automata",
    description:
      "Define stack-based automata, visualize transitions, and simulate string acceptance with a stack trace.",
    path: "/pushdown-automata",
  },
  {
    number: "02",
    title: "PDA to CFG",
    description:
      "Convert a pushdown automaton into an equivalent context-free grammar using the triple-variable construction.",
    path: "/pda-to-cfg",
  },
  {
    number: "03",
    title: "Turing Machines",
    description:
      "Build deterministic single-tape Turing machines and trace head movement step by step.",
    path: "/turing-machines",
  },
];

function PDATuring() {
  return (
    <main className="topic-page">
      <section className="topic-hero">
        <p className="section-label">SECTION 03 · COMPUTABILITY</p>
        <h1>PDA &amp; Turing Machines</h1>
        <p>
          Explore stack-based automata, PDA-to-CFG conversions, and single-tape
          Turing machines through interactive simulators.
        </p>
      </section>

      <section className="topic-grid">
        {topics.map((topic) => (
          <Link to={topic.path} className="topic-card" key={topic.path}>
            <span className="topic-number">{topic.number}</span>
            <h2>{topic.title}</h2>
            <p>{topic.description}</p>
            <span className="topic-explore">Explore topic</span>
          </Link>
        ))}
      </section>
    </main>
  );
}

export default PDATuring;