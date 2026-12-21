import { useCallback, useEffect, useState } from "react";

export function useAction(load) {
  const [note, setNote] = useState(null);
  const [busy, setBusy] = useState(false);
  const reload = useCallback(
    () => load().catch((e) => setNote({ type: "error", text: e.message })), [load]);
  useEffect(() => { reload(); }, [reload]);
  async function run(action, done = "Saved.") {
    setBusy(true);
    try {
      await action();
      setNote({ type: "success", text: done });
      await reload();
    } catch (e) {
      setNote({ type: "error", text: e.message });
    } finally {
      setBusy(false);
    }
  }
  return { note, busy, run, reload };
}

export const Note = ({ note }) => note && <div className={`alert ${note.type}`}>{note.text}</div>;

export function Form({ title, fields, busy, onSubmit }) {
  function submit(event) {
    event.preventDefault();
    onSubmit(Object.fromEntries(new FormData(event.target)));
  }
  return (
    <section className="panel">
      <h3>{title}</h3>
      <form className="prediction-controls" onSubmit={submit}>
        {fields.map(({ name, label, options, ...props }) => (
          <label key={name}>
            {label}<br />
            {options ? (
              <select name={name} required>
                {options.map(([value, text]) => <option key={value} value={value}>{text}</option>)}
              </select>
            ) : <input name={name} required {...props} />}
          </label>
        ))}
        <button className="primary-button" disabled={busy}>Save</button>
      </form>
    </section>
  );
}
