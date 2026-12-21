const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api/v1";

export const session = {
  get token() { return sessionStorage.getItem("token"); },
  get role() { return sessionStorage.getItem("role"); },
  save(data) {
    sessionStorage.setItem("token", data.access_token);
    sessionStorage.setItem("role", data.role);
  },
  logout() { sessionStorage.clear(); window.location.reload(); },
};

export async function request(path, { body, ...options } = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(session.token && { Authorization: `Bearer ${session.token}` }),
    },
    ...(body && { body: JSON.stringify(body) }),
  });
  if (response.status === 401 && session.token) session.logout();
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = Array.isArray(data.detail) ? data.detail.map((d) => d.msg).join(", ") : data.detail;
    throw new Error(detail || `Error ${response.status}`);
  }
  return data;
}
