import { Link } from "react-router-dom";
function FiniteAutomata() {
  const topics = [
    {
      title: "NFA to DFA",
      description:
        "Convert a nondeterministic finite automaton into an equivalent deterministic finite automaton.",
      path: "/nfa-to-dfa",
      number: "01",
    },
    {
      title: "Epsilon-NFA",
      description:
        "Understand epsilon transitions and compute epsilon closures to process automata.",
      path: "/epsilon-nfa",
      number: "02",
    },
    {
      title: "DFA Minimization",
      description:
        "Reduce the number of states in a DFA while preserving its accepted language.",
      path: "/dfa-minimization",
      number: "03",
    },
    {
      title: "DFA Validator",
      description:
        "Test input strings against a DFA and determine whether they are accepted.",
      path: "/dfa-validator",
      number: "04",
    },
    {
      title: "Regex to NFA",
      description:
        "Construct a nondeterministic finite automaton from a regular expression.",
      path: "/regex-to-nfa",
      number: "05",
    },
    {
      title: "DFA Equivalence",
      description:
        "Check whether two deterministic finite automata recognize the same language.",
      path: "/dfa-equivalence",
      number: "06",
    },
  ];

  return (
    <main className="topic-page">
      <section className="topic-hero">
        <p className="section-label">THEORY OF COMPUTATION</p>

        <h1>Finite Automata</h1>

        <p>
          Explore finite automata through interactive tools and
          step-by-step transformations. Build, analyze, and understand
          automata with ParseMind.
        </p>
      </section>

      <section className="topic-grid">
        {topics.map((topic) => (
          <Link
            to={topic.path}
            className="topic-card"
            key={topic.path}
          >
            <span className="topic-number">{topic.number}</span>

            <h2>{topic.title}</h2>

            <p>{topic.description}</p>

            <span className="topic-explore">
              Explore topic
            </span>
          </Link>
        ))}
      </section>
    </main>
  );
}

export default FiniteAutomata;
