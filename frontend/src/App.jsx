
import { useEffect, useState } from "react";
import "./App.css";
import { request, session } from "./api";
import { MessActions } from "./Portals";

function toList(data) {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.items)) return data.items;
  if (Array.isArray(data?.results)) return data.results;
  return [];
}

function App() {
  const [page, setPage] = useState("Dashboard");
  const [foods, setFoods] = useState([]);
  const [meals, setMeals] = useState([]);
  const [recipients, setRecipients] = useState([]);
  const [surplus, setSurplus] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [selectedMeal, setSelectedMeal] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function loadDashboard() {
    setLoading(true);
    setError("");

    try {
      const [foodData, mealData, recipientData, surplusData] =
        await Promise.all([
          request("/foods/"),
          request("/meals/"),
          request("/recipients/"),
          request("/surplus/"),
        ]);

      setFoods(toList(foodData));
      setMeals(toList(mealData));
      setRecipients(toList(recipientData));
      setSurplus(toList(surplusData));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  function navigate(name) {
    setPage(name);
    setError("");
    setMessage("");
  }

  async function generatePredictions() {
    if (!selectedMeal) {
      setError("Please select a meal session.");
      return;
    }

    setBusy(true);
    setError("");
    setMessage("");

    try {
      const data = await request(
        `/predictions/meal/${selectedMeal}/generate`,
        { method: "POST" }
      );

      setPredictions(toList(data));
      setPage("Predictions");
      setMessage("Predictions generated successfully.");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function loadPredictions() {
    if (!selectedMeal) {
      setError("Please select a meal session.");
      return;
    }

    setBusy(true);
    setError("");

    try {
      const data = await request(`/predictions/meal/${selectedMeal}`);
      setPredictions(toList(data));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const navigation = [
    { name: "Dashboard", icon: "▦" },
    { name: "Actions", icon: "✎" },
    { name: "Meals", icon: "🍽" },
    { name: "Predictions", icon: "✦" },
    { name: "Surplus", icon: "♻" },
    { name: "Recipients", icon: "♡" },
  ];

  const totalPredicted = predictions.reduce(
    (sum, p) => sum + Number(p.predicted_leftover || 0),
    0
  );

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-logo">F</div>
          <div>
            <h2>FoodSaver</h2>
            <span>Food Intelligence</span>
          </div>
        </div>

        <p className="nav-heading">WORKSPACE</p>

        <nav>
          {navigation.map((item) => (
            <button
              key={item.name}
              className={`nav-item ${page === item.name ? "active" : ""}`}
              onClick={() => navigate(item.name)}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.name}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <span className="online-dot" />
          <button className="link-button" onClick={session.logout}>Sign out</button>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <p className="eyebrow">HOSTEL FOOD MANAGEMENT</p>
            <h1>{page}</h1>
          </div>

          <button className="refresh-button" onClick={loadDashboard}>
            ↻ Refresh
          </button>
        </header>

        {error && <div className="alert error">{error}</div>}
        {message && <div className="alert success">{message}</div>}

        {loading ? (
          <div className="loading">Loading dashboard...</div>
        ) : (
          <>
            {page === "Dashboard" && (
              <>
                <section className="hero">
                  <div>
                    <p className="eyebrow">SMART FOOD MANAGEMENT</p>
                    <h2>Reduce waste. Feed more people.</h2>
                    <p>
                      Predict food surplus, monitor hostel meals and
                      coordinate responsible redistribution.
                    </p>
                  </div>
                  <div className="hero-icon">♻</div>
                </section>

                <section className="stats-grid">
                  <Stat
                    title="Food Items"
                    value={foods.length}
                    icon="🥗"
                  />
                  <Stat
                    title="Meal Sessions"
                    value={meals.length}
                    icon="🍽"
                  />
                  <Stat
                    title="Surplus Listings"
                    value={surplus.length}
                    icon="♻"
                  />
                  <Stat
                    title="Recipients"
                    value={recipients.length}
                    icon="♡"
                  />
                </section>

                <section className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Recent Meal Sessions</h3>
                      <p>Latest recorded hostel meals</p>
                    </div>
                    <button
                      className="link-button"
                      onClick={() => navigate("Meals")}
                    >
                      View all →
                    </button>
                  </div>

                  <MealTable meals={meals.slice(0, 6)} />
                </section>

                <section className="panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Generate ML Predictions</h3>
                      <p>Predict leftover quantities for a meal.</p>
                    </div>
                    <span className="ai-badge">AI POWERED</span>
                  </div>

                  <PredictionControls
                    meals={meals}
                    selectedMeal={selectedMeal}
                    setSelectedMeal={setSelectedMeal}
                    busy={busy}
                    generate={generatePredictions}
                  />
                </section>
              </>
            )}

            {page === "Actions" && <MessActions />}

            {page === "Meals" && (
              <section className="panel">
                <div className="panel-heading">
                  <div>
                    <h3>Meal Sessions</h3>
                    <p>All recorded meals</p>
                  </div>
                  <span className="count">{meals.length} records</span>
                </div>
                <MealTable meals={meals} />
              </section>
            )}

            {page === "Predictions" && (
              <section className="panel">
                <div className="panel-heading">
                  <div>
                    <h3>ML Prediction Results</h3>
                    <p>Predicted leftover quantities from your model</p>
                  </div>
                  <span className="ai-badge">FOODSAVER V1</span>
                </div>

                <PredictionControls
                  meals={meals}
                  selectedMeal={selectedMeal}
                  setSelectedMeal={setSelectedMeal}
                  busy={busy}
                  generate={generatePredictions}
                  load={loadPredictions}
                />

                <div className="prediction-summary">
                  <div>
                    <span>Total predicted leftover</span>
                    <strong>{totalPredicted.toFixed(2)} kg</strong>
                  </div>
                  <div>
                    <span>Prediction records</span>
                    <strong>{predictions.length}</strong>
                  </div>
                </div>

                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Food</th>
                      <th>Predicted Leftover</th>
                      <th>Model</th>
                    </tr>
                  </thead>
                  <tbody>
                    {predictions.map((p) => (
                      <tr key={p.id}>
                        <td>#{p.id}</td>
                        <td>{p.food_name}{p.warning && <small> ⚠ {p.warning}</small>}</td>
                        <td>{p.predicted_leftover} kg</td>
                        <td><span className="tag">{p.model_version}</span></td>
                      </tr>
                    ))}
                    {predictions.length === 0 && (
                      <EmptyRow text="Select a meal and load its predictions." />
                    )}
                  </tbody>
                </table>
              </section>
            )}

            {page === "Surplus" && (
              <section className="panel">
                <div className="panel-heading">
                  <div>
                    <h3>Surplus Management</h3>
                    <p>Available and verified food surplus</p>
                  </div>
                  <span className="count">{surplus.length} listings</span>
                </div>

                <table>
                  <thead>
                    <tr>
                      <th>Listing ID</th>
                      <th>Food</th>
                      <th>Available</th>
                      <th>Remaining</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {surplus.map((s) => (
                      <tr key={s.id}>
                        <td>#{s.id}</td>
                        <td>{s.food_name}</td>
                        <td>{s.quantity_available} kg</td>
                        <td>{s.quantity_remaining} kg</td>
                        <td><span className="tag">{s.status}</span></td>
                      </tr>
                    ))}
                    {surplus.length === 0 && (
                      <EmptyRow text="No surplus listings found." />
                    )}
                  </tbody>
                </table>
              </section>
            )}

            {page === "Recipients" && (
              <section className="panel">
                <div className="panel-heading">
                  <div>
                    <h3>Recipient Organizations</h3>
                    <p>Registered food redistribution partners</p>
                  </div>
                  <span className="count">{recipients.length} partners</span>
                </div>

                <table>
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Contact</th>
                      <th>Phone</th>
                      <th>Address</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {recipients.map((r) => (
                      <tr key={r.id}>
                        <td>{r.name}</td>
                        <td>{r.contact_person || "—"}</td>
                        <td>{r.phone || "—"}</td>
                        <td>{r.address || "—"}</td>
                        <td>
                          <span className="tag">
                            {r.is_active ? "Active" : "Inactive"}
                          </span>
                        </td>
                      </tr>
                    ))}
                    {recipients.length === 0 && (
                      <EmptyRow text="No recipients found." />
                    )}
                  </tbody>
                </table>
              </section>
            )}
          </>
        )}

        <footer>
          FoodSaver © 2026 · AI-powered food surplus management
        </footer>
      </main>
    </div>
  );
}

function Stat({ title, value, icon }) {
  return (
    <div className="stat-card">
      <div className="stat-top">
        <span>{title}</span>
        <span className="stat-icon">{icon}</span>
      </div>
      <strong>{value}</strong>
      <small>Database records</small>
    </div>
  );
}

function PredictionControls({
  meals,
  selectedMeal,
  setSelectedMeal,
  busy,
  generate,
  load,
}) {
  return (
    <div className="prediction-controls">
      <select
        value={selectedMeal}
        onChange={(e) => setSelectedMeal(e.target.value)}
      >
        <option value="">Select a meal session</option>
        {meals.map((meal) => (
          <option key={meal.id} value={meal.id}>
            Meal #{meal.id} · {meal.meal_type} · {meal.meal_date}
          </option>
        ))}
      </select>

      <button
        className="primary-button"
        disabled={busy}
        onClick={generate}
      >
        {busy ? "Processing..." : "Generate Predictions"}
      </button>

      {load && (
        <button
          className="secondary-button"
          disabled={busy}
          onClick={load}
        >
          Load History
        </button>
      )}
    </div>
  );
}

function MealTable({ meals }) {
  return (
    <table>
      <thead>
        <tr>
          <th>Meal ID</th>
          <th>Date</th>
          <th>Meal Type</th>
          <th>Expected</th>
          <th>Actual</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {meals.map((meal) => (
          <tr key={meal.id}>
            <td>#{meal.id}</td>
            <td>{meal.meal_date}</td>
            <td className="capitalize">{meal.meal_type}</td>
            <td>{meal.expected_attendance ?? "—"}</td>
            <td>{meal.actual_attendance ?? "—"}</td>
            <td><span className="tag">{meal.status || "Recorded"}</span></td>
          </tr>
        ))}
        {meals.length === 0 && (
          <EmptyRow text="No meal sessions found." />
        )}
      </tbody>
    </table>
  );
}

function EmptyRow({ text }) {
  return (
    <tr>
      <td colSpan="6" className="empty">{text}</td>
    </tr>
  );
}

export default App;
