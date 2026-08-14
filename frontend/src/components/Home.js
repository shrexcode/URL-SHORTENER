import React, { useState } from "react";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function Home() {
  const [originalUrl, setOriginalUrl] = useState("");
  const [customAlias, setCustomAlias] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const { user } = useAuth();

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setResult(null);
    setSubmitting(true);
    try {
      const data = await api.createUrl(originalUrl, customAlias);
      setResult(data);
      setOriginalUrl("");
      setCustomAlias("");
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  function copyToClipboard() {
    if (result) navigator.clipboard.writeText(result.short_url);
  }

  return (
    <div className="card">
      <h2>Shorten a URL</h2>
      {!user && (
        <p className="hint">
          You're not logged in — this link will be created anonymously. Log in to
          manage your links later.
        </p>
      )}
      <form onSubmit={handleSubmit}>
        <label>Long URL</label>
        <input
          type="url"
          placeholder="https://example.com/some/very/long/path"
          value={originalUrl}
          onChange={(e) => setOriginalUrl(e.target.value)}
          required
        />

        <label>Custom alias (optional{user ? "" : ", requires login to manage later"})</label>
        <input
          placeholder="my-cool-link"
          value={customAlias}
          onChange={(e) => setCustomAlias(e.target.value)}
        />

        {error && <p className="error">{error}</p>}

        <button type="submit" disabled={submitting}>
          {submitting ? "Shortening..." : "Shorten"}
        </button>
      </form>

      {result && (
        <div className="result-box">
          <p>Your short link:</p>
          <div className="short-link-row">
            <a href={result.short_url} target="_blank" rel="noreferrer">
              {result.short_url}
            </a>
            <button onClick={copyToClipboard} className="small-button">
              Copy
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
