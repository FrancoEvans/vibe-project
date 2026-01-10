import { useEffect, useState } from "react";
import {
  getPosts,
  createPost,
  publishPost,
  deletePost,
  setToken,
} from "./api";

export default function Dashboard({ token }) {
  const [posts, setPosts] = useState([]);
  const [text, setText] = useState("");
  const [scheduledAt, setScheduledAt] = useState(""); // datetime-local string
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setToken(token);
  }, [token]);

  async function load() {
    try {
      setLoading(true);
      const data = await getPosts();
      setPosts(Array.isArray(data) ? data : []);
    } catch (e) {
      console.error(e);
      alert("Error cargando posts");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  function toIsoFromDatetimeLocal(dtLocal) {
    // dtLocal: "2026-01-10T01:23"
    // Convertimos a ISO con zona local; backend lo parsea como datetime.
    const d = new Date(dtLocal);
    return d.toISOString();
  }

  async function onSchedule() {
    const content = text.trim();
    if (!content) return alert("Escribí algo.");
    if (content.length > 280) return alert("Máximo 280 caracteres.");

    // Si no elige fecha, por defecto +1 min
    const iso = scheduledAt
      ? toIsoFromDatetimeLocal(scheduledAt)
      : new Date(Date.now() + 60_000).toISOString();

    try {
      setLoading(true);
      const res = await createPost({ content, scheduled_time: iso });

      // Si backend devolvió error en JSON, lo mostramos
      if (res?.detail) {
        alert(res.detail);
        return;
      }

      setText("");
      setScheduledAt("");
      await load();
    } catch (e) {
      console.error(e);
      alert("Error creando post");
    } finally {
      setLoading(false);
    }
  }

  async function onPublish(id) {
    try {
      setLoading(true);
      const res = await publishPost(id);
      if (!res.ok) {
        alert(await res.text());
      }
      await load();
    } catch (e) {
      console.error(e);
      alert("Error publicando");
    } finally {
      setLoading(false);
    }
  }

  async function onDelete(id) {
    try {
      setLoading(true);
      const res = await deletePost(id);
      if (!res.ok) {
        alert(await res.text());
      }
      await load();
    } catch (e) {
      console.error(e);
      alert("Error eliminando");
    } finally {
      setLoading(false);
    }
  }

  const pending = posts.filter((p) => p.status === "pending");
  const published = posts.filter((p) => p.status === "published");
  const failed = posts.filter((p) => p.status === "failed");

  return (
    <div style={{ maxWidth: 900, margin: "24px auto", padding: 16 }}>
      <h2 style={{ marginBottom: 8 }}>Dashboard</h2>

      <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
        <input
          style={{ flex: 1, padding: 8 }}
          placeholder="Escribí el tweet..."
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <button onClick={onSchedule} disabled={loading}>
          Programar
        </button>
      </div>

      <div style={{ marginTop: 8, display: "flex", gap: 8, alignItems: "center" }}>
        <label style={{ fontSize: 14 }}>Fecha/hora (opcional):</label>
        <input
          type="datetime-local"
          value={scheduledAt}
          onChange={(e) => setScheduledAt(e.target.value)}
        />
        <span style={{ fontSize: 12, opacity: 0.8 }}>
          (si lo dejás vacío, programa +1 min)
        </span>
      </div>

      <div style={{ marginTop: 16, display: "flex", gap: 16, flexWrap: "wrap" }}>
        <Stat label="Pendientes" value={pending.length} />
        <Stat label="Publicados" value={published.length} />
        <Stat label="Fallidos" value={failed.length} />
        <button onClick={load} disabled={loading}>
          Refresh
        </button>
      </div>

      <Section title="Pendientes">
        {pending.length === 0 ? (
          <p style={{ opacity: 0.8 }}>No hay posts pendientes.</p>
        ) : (
          <ul>
            {pending.map((p) => (
              <li key={p.id} style={{ marginBottom: 10 }}>
                <PostLine p={p} />
                <div style={{ display: "flex", gap: 8, marginTop: 6 }}>
                  <button onClick={() => onPublish(p.id)} disabled={loading}>
                    Publish
                  </button>
                  <button onClick={() => onDelete(p.id)} disabled={loading}>
                    Delete
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </Section>

      <Section title="Publicados">
        {published.length === 0 ? (
          <p style={{ opacity: 0.8 }}>Todavía no hay publicados.</p>
        ) : (
          <ul>
            {published.map((p) => (
              <li key={p.id} style={{ marginBottom: 10 }}>
                <PostLine p={p} />
                <div style={{ marginTop: 6, fontSize: 13, opacity: 0.85 }}>
                  ✓ Publicado (no se puede borrar en este MVP)
                </div>
              </li>
            ))}
          </ul>
        )}
      </Section>

      <Section title="Fallidos">
        {failed.length === 0 ? (
          <p style={{ opacity: 0.8 }}>No hay fallidos.</p>
        ) : (
          <ul>
            {failed.map((p) => (
              <li key={p.id} style={{ marginBottom: 10 }}>
                <PostLine p={p} />
                <div style={{ display: "flex", gap: 8, marginTop: 6 }}>
                  <button onClick={() => onDelete(p.id)} disabled={loading}>
                    Delete
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </Section>
    </div>
  );
}

function Stat({ label, value }) {
  return (
    <div
      style={{
        border: "1px solid rgba(255,255,255,0.15)",
        padding: "8px 12px",
        borderRadius: 8,
      }}
    >
      <div style={{ fontSize: 12, opacity: 0.8 }}>{label}</div>
      <div style={{ fontSize: 18, fontWeight: 600 }}>{value}</div>
    </div>
  );
}

function Section({ title, children }) {
  return (
    <div style={{ marginTop: 18 }}>
      <h3 style={{ marginBottom: 8 }}>{title}</h3>
      {children}
    </div>
  );
}

function PostLine({ p }) {
  const when = p.scheduled_time ? new Date(p.scheduled_time).toLocaleString() : "—";
  return (
    <div>
      <div>
        <strong>#{p.id}</strong> — {p.content} <span style={{ opacity: 0.8 }}>[{p.status}]</span>
      </div>
      <div style={{ fontSize: 12, opacity: 0.8 }}>
        Scheduled: {when}
      </div>
    </div>
  );
}
