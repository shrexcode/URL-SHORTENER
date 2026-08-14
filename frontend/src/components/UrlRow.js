import React from "react";

export default function UrlRow({ url, onDelete }) {
  return (
    <tr className={url.is_expired ? "expired-row" : ""}>
      <td>
        <a href={url.short_url} target="_blank" rel="noreferrer">
          {url.short_code}
        </a>
        {url.is_custom_alias && <span className="badge">custom</span>}
      </td>
      <td className="original-url-cell" title={url.original_url}>
        {url.original_url}
      </td>
      <td>{url.visit_count}</td>
      <td>{url.expires_at ? new Date(url.expires_at).toLocaleString() : "Never"}</td>
      <td>{url.is_expired ? <span className="badge expired">expired</span> : "Active"}</td>
      <td>
        <button className="small-button danger" onClick={() => onDelete(url.short_code)}>
          Delete
        </button>
      </td>
    </tr>
  );
}
