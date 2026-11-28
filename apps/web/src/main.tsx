import { createRoot } from "react-dom/client";
import "./styles.css";

const startingPoints = [
  {
    title: "Full draft",
    description: "Give the stronger model all the changes from the cheap attempt.",
  },
  {
    title: "Tested subset",
    description: "Keep the change groups that restore visible behavior and preserve existing behavior.",
  },
  {
    title: "Clean checkout",
    description: "Start the stronger model from the original code with the same remaining budget.",
  },
];

function App() {
  return (
    <>
      <header className="site-header">
        <a className="wordmark" href="/">
          <span className="wordmark-mark" aria-hidden="true" />
          Cut In
        </a>
        <a className="text-link" href="https://github.com/guglxni/cut-in/blob/main/docs/PATCH_HANDOFF.md">
          Experiment design
        </a>
      </header>
      <main>
        <section className="intro" aria-labelledby="page-title">
          <h1 id="page-title">What should the stronger model inherit?</h1>
          <p>
            Start a real Python fix with a cheap model. Test its patch in parts, then
            compare what happens when the same stronger model takes over.
          </p>
        </section>

        <section aria-labelledby="starts-title">
          <h2 id="starts-title">Three starting points</h2>
          <ol className="starts">
            {startingPoints.map(({ title, description }) => (
              <li key={title}>
                <h3>{title}</h3>
                <p>{description}</p>
              </li>
            ))}
          </ol>
        </section>

        <p className="evidence">
          A separate hidden test suite grades the finished patches. Nasiko Router
          provides the actual charges for each path.
        </p>
      </main>
    </>
  );
}

const root = document.getElementById("root");
if (!root) {
  throw new Error("Missing application root");
}

createRoot(root).render(<App />);
