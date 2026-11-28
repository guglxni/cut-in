import { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { arms, loadEvidence, type Evidence } from "./contracts/explorer";
import sample from "./contracts/controlled-selector.json";
import "./styles.css";

const labels = { full: "Full draft", selected: "Tested subset", clean: "Clean checkout" };
const groupNames: Record<string, string> = { g1: "label.py", g2: "sum.py" };

function Explorer({ data, controlled }: { data: Evidence; controlled: boolean }) {
  const recommended = data.variants.find((v) => v.variant_digest === data.chosen);
  const [groups, select] = useState<string[]>(recommended?.identity.group_ids ?? []);
  const variant = data.index.get(groups.join(","));
  const probes = [...new Set(data.variants.flatMap((v) => v.probes.map((p) => p.probe_id)))];
  return (
    <>
      {data.selection && (
        <section className="matrix" aria-labelledby="matrix-title">
          <h2 id="matrix-title">Visible probe results</h2>
          <fieldset>
            <legend>Include changes</legend>
            {data.groups.map((g) => (
              <label key={g}>
                <input
                  type="checkbox"
                  checked={groups.includes(g)}
                  onChange={(e) =>
                    select(e.target.checked ? [...groups, g].sort() : groups.filter((x) => x !== g))
                  }
                />
                {controlled ? (groupNames[g] ?? g) : g}
              </label>
            ))}
          </fieldset>
          <div aria-live="polite">
            <p>
              <strong>{variant?.state ?? "untested"}</strong>
              {variant?.variant_digest === data.chosen && " · Selected by the worker"}
            </p>
            <table>
              <thead>
                <tr>
                  <th scope="col">Probe</th>
                  <th scope="col">Result</th>
                </tr>
              </thead>
              <tbody>
                {probes.map((p) => (
                  <tr key={p}>
                    <th scope="row">{p}</th>
                    <td>{variant?.probes.find((v) => v.probe_id === p)?.result ?? "Unobserved"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <details>
              <summary>Checkpoint and evidence</summary>
              <dl>
                <dt>Checkpoint</dt>
                <dd>{data.selection.checkpoint_id}</dd>
                <dt>Variant</dt>
                <dd>{variant?.variant_digest ?? "No stored variant"}</dd>
                <dt>Matrix</dt>
                <dd>{data.selection.probe_matrix_digest}</dd>
                <dt>Selection</dt>
                <dd>
                  {data.selection.result.status === "abstained"
                    ? data.selection.result.reason
                    : data.chosen}
                </dd>
              </dl>
            </details>
          </div>
        </section>
      )}
      <section aria-labelledby="branch-title">
        <h2 id="branch-title">
          {data.selection ? "Independent continuation grades" : "Paired baseline grades"}
        </h2>
        {data.task && (
          <p>
            {data.task.task_id} · {data.task.task_digest}
          </p>
        )}
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th scope="col">Start</th>
                <th scope="col">Grade</th>
                <th scope="col">Router charges</th>
              </tr>
            </thead>
            <tbody>
              {[
                ...(data.selection ? arms : []),
                ...(data.attempts.some((a) => a.arm === "baseline") ? ["baseline" as const] : []),
              ].flatMap((arm) => {
                const rows =
                  arm === "baseline"
                    ? data.attempts.filter((a) => a.arm === arm)
                    : [data.branch.get(arm)];
                return rows.map((a) => (
                  <tr key={a?.attempt_id ?? arm}>
                    <th scope="row">{arm === "baseline" ? a?.model_config_id : labels[arm]}</th>
                    <td>
                      {a?.result.status === "terminal"
                        ? a.result.grade
                        : (a?.result.status ?? "No run recorded")}
                      {a && (
                        <details>
                          <summary>Attempt evidence</summary>
                          <p>
                            {a.attempt_id} · {a.observed_model ?? "Model unconfirmed"}
                          </p>
                        </details>
                      )}
                    </td>
                    <td>
                      {data.prices.some((p) => p.attempt_id === a?.attempt_id)
                        ? data.prices
                            .filter((p) => p.attempt_id === a?.attempt_id)
                            .map((p, i) => (
                              <div key={i}>
                                {p.price.status === "settled" ? (
                                  <details>
                                    <summary>
                                      {p.price.amount} {p.price.currency}
                                    </summary>
                                    {p.price.ledger_row_id} · {p.price.trace_id}
                                  </details>
                                ) : (
                                  p.price.status + " · " + p.price.reason
                                )}
                              </div>
                            ))
                        : "Unavailable"}
                    </td>
                  </tr>
                ));
              })}
            </tbody>
          </table>
        </div>
      </section>
      <section aria-labelledby="stage-title">
        <h2 id="stage-title">Staging decision</h2>
        {data.staging ? (
          <p>
            {data.staging.decision} · Revision {data.staging.revision} · Receipt{" "}
            {data.staging.receipt_ref ?? "unavailable"} · Report {data.staging.evidence_digest}
          </p>
        ) : (
          <p>No staging receipt in this report.</p>
        )}
      </section>
    </>
  );
}

function App() {
  const [report, setReport] = useState<{ data: Evidence; name: string; controlled: boolean }>();
  const [error, setError] = useState("");
  const sequence = useRef(0);
  async function open(file?: File) {
    const revision = ++sequence.current;
    try {
      if (file && file.size > 1024 * 1024) throw new Error("Choose a report smaller than 1 MiB");
      const data = await loadEvidence(file ? JSON.parse(await file.text()) : sample);
      if (revision === sequence.current) {
        setReport({ data, name: file?.name ?? "Hosted arithmetic fixture", controlled: !file });
        setError("");
      }
    } catch (e) {
      if (revision === sequence.current)
        setError(e instanceof Error ? e.message : "Could not open this report");
    }
  }
  useEffect(() => {
    void open();
  }, []);
  return (
    <>
      <header className="site-header">
        <a className="wordmark" href="/">
          Cut In
        </a>
        <a href="https://github.com/guglxni/cut-in/blob/main/docs/PATCH_HANDOFF.md">
          Experiment design
        </a>
      </header>
      <main>
        <section className="intro">
          <h1>Patch handoff explorer</h1>
          <p>Toggle a file to see which tests its changes fixed and which ones it broke.</p>
        </section>
        {report && (
          <p className="source">
            <strong>{report.name}</strong>
            {report.controlled && (
              <>
                {" "}
                · Controlled example ·{" "}
                <a href="https://github.com/guglxni/cut-in/actions/runs/46135199023">Hosted run</a>
              </>
            )}
          </p>
        )}
        <label className="upload">
          Open a worker report{" "}
          <input
            type="file"
            accept="application/json,.json"
            onChange={(e) => {
              const file = e.currentTarget.files?.[0];
              if (file) void open(file);
              e.currentTarget.value = "";
            }}
          />
        </label>
        {error && <p role="alert">{error}</p>}
        {report && (
          <Explorer
            key={
              report.name +
              (report.data.selection?.probe_matrix_digest ?? report.data.task?.task_digest)
            }
            data={report.data}
            controlled={report.controlled}
          />
        )}
      </main>
    </>
  );
}

const root = document.getElementById("root");
if (!root) throw new Error("Missing application root");
createRoot(root).render(<App />);
