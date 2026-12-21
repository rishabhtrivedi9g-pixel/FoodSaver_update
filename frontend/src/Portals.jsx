import { useCallback, useState } from "react";
import { request, session } from "./api";
import { Form, Note, useAction } from "./ui";

const when = (value) => value && new Date(value).toLocaleString("en-IN");
const noLoad = () => Promise.resolve();

export function Login() {
  const [register, setRegister] = useState(false);
  const { note, busy, run } = useAction(noLoad);

  function submit(data) {
    run(async () => {
      if (register) {
        await request("/auth/register-ngo", { method: "POST", body: data });
      } else {
        session.save(await request("/auth/login", { method: "POST", body: data }));
        window.location.reload();
      }
    }, register ? "Registered. Wait for mess staff approval, then sign in." : "Signed in.");
  }

  const fields = [
    ...(register ? [{ name: "name", label: "Organisation name" }, { name: "phone", label: "Phone" }] : []),
    { name: "email", label: "Email", type: "email" },
    { name: "password", label: "Password", type: "password", minLength: 8 },
  ];

  return (
    <main className="main">
      <h1>FoodSaver</h1>
      <Note note={note} />
      <Form key={String(register)} title={register ? "Register NGO" : "Sign in"}
        fields={fields} busy={busy} onSubmit={submit} />
      <button className="link-button" onClick={() => setRegister(!register)}>
        {register ? "Back to sign in" : "New NGO? Register"}
      </button>
    </main>
  );
}

export function NgoPortal() {
  const [data, setData] = useState({ listings: [], requests: [] });
  const load = useCallback(async () => {
    const [listings, requests] = await Promise.all([request("/ngo/listings"), request("/ngo/requests")]);
    setData({ listings, requests });
  }, []);
  const { note, busy, run, reload } = useAction(load);

  return (
    <main className="main">
      <h1>NGO Portal</h1>
      <button className="refresh-button" onClick={reload}>Refresh</button>{" "}
      <button className="secondary-button" onClick={session.logout}>Sign out</button>
      <Note note={note} />
      <h2>Available food</h2>
      {data.listings.length === 0 && <p>Nothing available right now.</p>}
      {data.listings.map((l) => (
        <Form key={l.id} busy={busy}
          title={`${l.food_name}: ${l.quantity_remaining} kg, expires ${when(l.expires_at)}`}
          fields={[{ name: "quantity", label: "Quantity (kg)", type: "number", step: "0.01",
            min: "0.01", max: l.quantity_remaining }]}
          onSubmit={({ quantity }) => run(() => request("/ngo/requests",
            { method: "POST", body: { listing_id: l.id, quantity } }), "Request sent.")} />
      ))}
      <h2>My requests</h2>
      <table><tbody>
        {data.requests.map((r) => (
          <tr key={r.id}>
            <td>{r.food_name}</td><td>{r.quantity} kg</td><td>{r.status}</td><td>{r.note}</td>
            <td>{["pending", "approved"].includes(r.status) && (
              <button className="secondary-button" disabled={busy}
                onClick={() => run(() => request(`/ngo/requests/${r.id}/cancel`, { method: "PATCH" }))}>
                Cancel
              </button>)}</td>
          </tr>
        ))}
      </tbody></table>
    </main>
  );
}

const empty = { foods: [], meals: [], items: [], surplus: [], requests: [], partners: [] };

export function MessActions() {
  const [data, setData] = useState(empty);
  const load = useCallback(async () => {
    const [foods, meals, surplus, requests, partners] = await Promise.all(
      ["/foods/", "/meals/", "/surplus/", "/requests", "/recipients/"].map((p) => request(p)));
    // items of the 9 most recent meals
    const items = (await Promise.all(meals.slice(0, 9).map(async (meal) =>
      (await request(`/meals/${meal.id}/items`)).map((item) => [
        `${meal.id}/${item.id}`,
        `${meal.meal_date} ${meal.meal_type}: ${foods.find((f) => f.id === item.food_id)?.name ?? item.food_id}`,
      ])))).flat();
    setData({ foods, meals, items, surplus, requests, partners });
  }, []);
  const { note, busy, run } = useAction(load);

  const meals = data.meals.slice(0, 9).map((m) => [m.id, `${m.meal_date} ${m.meal_type}`]);
  const send = (path, body, method = "POST") => run(() => request(path, { method, body }));
  const patch = (path, body) => send(path, body, "PATCH");
  const num = (name, label) => ({ name, label, type: "number", min: "0", step: "0.01" });
  const action = (text, onClick) => (
    <button className="secondary-button" disabled={busy} onClick={onClick}>{text}</button>);

  return (
    <>
      <Note note={note} />
      <Form title="1. Add food" busy={busy} fields={[{ name: "name", label: "Name" }]}
        onSubmit={(d) => send("/foods/", d)} />
      <Form title="2. Create meal" busy={busy} onSubmit={(d) => send("/meals/", d)} fields={[
        { name: "meal_date", label: "Date", type: "date" },
        { name: "meal_type", label: "Meal", options: ["breakfast", "lunch", "dinner"].map((m) => [m, m]) },
        { name: "expected_attendance", label: "Expected", type: "number", min: "0" }]} />
      <Form title="3. Add prepared food" busy={busy} fields={[
        { name: "meal", label: "Meal", options: meals },
        { name: "food_id", label: "Food", options: data.foods.map((f) => [f.id, f.name]) },
        num("prepared_quantity", "Prepared (kg)")]}
        onSubmit={({ meal, ...d }) => send(`/meals/${meal}/items`, d)} />
      <Form title="4. Actual attendance" busy={busy} fields={[
        { name: "meal", label: "Meal", options: meals },
        { name: "actual_attendance", label: "Attended", type: "number", min: "0" }]}
        onSubmit={({ meal, ...d }) => patch(`/meals/${meal}/attendance`, d)} />
      <Form title="5. Actual leftover" busy={busy} fields={[
        { name: "item", label: "Item", options: data.items }, num("actual_leftover", "Leftover (kg)")]}
        onSubmit={({ item, ...d }) => {
          const [meal, id] = item.split("/");
          patch(`/meals/${meal}/items/${id}/leftover`, d);
        }} />
      <Form title="6. List surplus (times in India time)" busy={busy} fields={[
        { name: "item", label: "Item", options: data.items }, num("quantity_available", "Quantity (kg)"),
        { name: "prepared_at", label: "Prepared at", type: "datetime-local" },
        { name: "expires_at", label: "Expires at", type: "datetime-local" }]}
        onSubmit={({ item, ...d }) => send("/surplus/", { ...d, meal_item_id: item.split("/")[1] })} />

      <section className="panel"><h3>7. Safety verification</h3>
        <table><tbody>
          {data.surplus.filter((s) => ["pending_verification", "available"].includes(s.status)).map((s) => (
            <tr key={s.id}>
              <td>{s.food_name}</td><td>{s.quantity_remaining} kg</td>
              <td>expires {when(s.expires_at)}</td><td>{s.status}</td>
              <td>{s.status === "pending_verification" ? <>
                {action("Safe", () => patch(`/surplus/${s.id}/verify`, { approved: true }))}
                {action("Reject", () => patch(`/surplus/${s.id}/verify`, { approved: false }))}
              </> : action("Withdraw", () => patch(`/surplus/${s.id}/cancel`))}</td>
            </tr>
          ))}
        </tbody></table>
      </section>

      <section className="panel"><h3>8. NGO requests</h3>
        <table><tbody>
          {data.requests.map((r) => (
            <tr key={r.id}>
              <td>{r.recipient}</td><td>{r.food_name}</td><td>{r.quantity} kg</td><td>{r.status}</td>
              <td>
                {r.status === "pending" && <>
                  {action("Approve", () => patch(`/requests/${r.id}/decision`, { approved: true }))}
                  {action("Reject", () => patch(`/requests/${r.id}/decision`, { approved: false }))}
                </>}
                {r.status === "approved" && <>
                  {action("Collected", () => patch(`/requests/${r.id}/collected`))}
                  {action("Cancel", () => patch(`/requests/${r.id}/cancel`))}
                </>}
              </td>
            </tr>
          ))}
        </tbody></table>
      </section>

      <section className="panel"><h3>NGO accounts</h3>
        <table><tbody>
          {data.partners.map((p) => (
            <tr key={p.id}>
              <td>{p.name}</td><td>{p.phone}</td><td>{p.is_active ? "Approved" : "Not approved"}</td>
              <td>{action(p.is_active ? "Suspend" : "Approve",
                () => patch(`/recipients/${p.id}/approval?active=${!p.is_active}`))}</td>
            </tr>
          ))}
        </tbody></table>
      </section>
    </>
  );
}
