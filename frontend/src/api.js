// A tiny wrapper around fetch() so the rest of the app doesn't have to
// repeat headers / error-handling logic every time it talks to the API.

// If you deploy the backend somewhere else, change this URL
// (or set REACT_APP_API_URL when building the frontend).
export const API_URL = process.env.REACT_APP_API_URL || "http://localhost:8000";

function getToken() {
  return localStorage.getItem("token");
}

async function request(path, { method = "GET", body, auth = false } = {}) {
  const headers = { "Content-Type": "application/json" };

  if (auth) {
    const token = getToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  // 204 No Content has no JSON body to parse.
  if (response.status === 204) return null;

  let data = null;
  try {
    data = await response.json();
  } catch {
    // no JSON body, that's fine
  }

  if (!response.ok) {
    const message =
      (data && (data.detail || JSON.stringify(data))) || "Something went wrong";
    throw new Error(typeof message === "string" ? message : JSON.stringify(message));
  }

  return data;
}

export const api = {
  register: (username, email, password) =>
    request("/auth/register", { method: "POST", body: { username, email, password } }),

  login: (username, password) =>
    request("/auth/login", { method: "POST", body: { username, password } }),

  me: () => request("/auth/me", { auth: true }),

  createUrl: (original_url, custom_alias, expires_at) =>
    request("/urls", {
      method: "POST",
      auth: true,
      body: {
        original_url,
        custom_alias: custom_alias || undefined,
        expires_at: expires_at || undefined,
      },
    }),

  listMyUrls: () => request("/urls", { auth: true }),

  deleteUrl: (shortCode) =>
    request(`/urls/${shortCode}`, { method: "DELETE", auth: true }),

  getStats: (shortCode) => request(`/urls/${shortCode}/stats`, { auth: true }),
};
