import React, { useEffect, useState } from "react";
import { api } from "../api";
import UrlRow from "./UrlRow";

export default function Dashboard() {
  const [urls, setUrls] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [originalUrl, setOriginalUrl] = useState("");
  const [customAlias, setCustomAlias] = useState("");
  const [expiresAt, setExpiresAt] = useState("");
  const [formError, setFormError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function loadUrls() {
    setLoading(true);
    try {
      const data = await api.listMyUrls();
      setUrls(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadUrls();
  }, []);

  async function handleCreate(e) {
    e.preventDefault();
    setFormError("");
    setSubmitting(true);
    try {
      const expiresIso = expiresAt ? new Date(expiresAt).toISOString() : undefined;
      await api.createUrl(originalUrl, customAlias, expiresIso);
      setOriginalUrl("");
      setCustomAlias("");
      setExpiresAt("");
      await loadUrls();
    } catch (err) {
      setFormError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDelete(shortCode) {
    if (!window.confirm(`Delete short link "${shortCode}"?`)) return;
    try {
      await api.deleteUrl(shortCode);
      setUrls((prev) => prev.filter((u) => u.short_code !== shortCode));
    } catch (err) {
      alert(err.message);
    }
  }

  return (
    <div>
      <div className="card">
        <h2>Create a new short link</h2>
        <form onSubmit={handleCreate}>
          <label>Long URL</label>
          <input
            type="url"
            placeholder="https://example.com/some/very/long/path"
            value={originalUrl}
            onChange={(e) => setOriginalUrl(e.target.value)}
            required
          />

          <label>Custom alias (optional)</label>
          <input
            placeholder="my-cool-link"
            value={customAlias}
            onChange={(e) => setCustomAlias(e.target.value)}
          />

          <label>Expires at (optional)</label>
          <input
            type="datetime-local"
            value={expiresAt}
            onChange={(e) => setExpiresAt(e.target.value)}
          />

          {formError && <p className="error">{formError}</p>}

          <button type="submit" disabled={submitting}>
            {submitting ? "Creating..." : "Create short link"}
          </button>
        </form>
      </div>

      <div className="card">
        <h2>Your links</h2>
        {loading && <p>Loading...</p>}
        {error && <p className="error">{error}</p>}
        {!loading && urls.length === 0 && <p>You haven't created any links yet.</p>}
        {!loading && urls.length > 0 && (
          <table className="url-table">
            <thead>
              <tr>
                <th>Short code</th>
                <th>Original URL</th>
                <th>Visits</th>
                <th>Expires</th>
                <th>Status</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {urls.map((url) => (
                <UrlRow key={url.short_code} url={url} onDelete={handleDelete} />
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
