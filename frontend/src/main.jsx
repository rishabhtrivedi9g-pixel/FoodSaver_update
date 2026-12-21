
import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App.jsx";
import { session } from "./api";
import { Login, NgoPortal } from "./Portals";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    {!session.token ? <Login /> : session.role === "ngo" ? <NgoPortal /> : <App />}
  </React.StrictMode>
);
