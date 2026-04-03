import { useEffect, useState } from "react";
import axios from "axios";

const API = "http://127.0.0.1:8000";

interface UnitStat {
  unit_name: string;
  cost: number;
  games_played: number;
  win_rate: number;
  avg_placement: number;
}

interface UnitDelta {
  unit_name: string;
  cost: number;
  current_win_rate: number;
  previous_win_rate: number;
  delta: number;
  current_games: number;
  current_avg_placement: number;
}

const COST_COLORS: Record<number, string> = {
  1: "#808080",
  2: "#22c55e",
  3: "#3b82f6",
  4: "#a855f7",
  5: "#f59e0b",
};

export default function App() {
  const [tab, setTab] = useState<"current" | "compare">("current");
  const [stats, setStats] = useState<UnitStat[]>([]);
  const [deltas, setDeltas] = useState<UnitDelta[]>([]);
  const [loading, setLoading] = useState(true);
  const [costFilter, setCostFilter] = useState<number | null>(null);
  const [sortBy, setSortBy] = useState<"win_rate" | "avg_placement" | "games_played">("win_rate");
  const [deltaSortBy, setDeltaSortBy] = useState<"delta" | "current_win_rate">("delta");

  useEffect(() => {
    const params: Record<string, string> = { min_games: "10" };
    if (costFilter) params.cost = String(costFilter);
    setLoading(true);

    if (tab === "current") {
      axios.get(`${API}/stats/current`, { params }).then((res) => {
        setStats(res.data);
        setLoading(false);
      });
    } else {
      axios.get(`${API}/stats/compare`, { params }).then((res) => {
        setDeltas(res.data);
        setLoading(false);
      }).catch(() => {
        setDeltas([]);
        setLoading(false);
      });
    }
  }, [costFilter, tab]);

  const sortedStats = [...stats].sort((a, b) => {
    if (sortBy === "avg_placement") return a.avg_placement - b.avg_placement;
    if (sortBy === "games_played") return b.games_played - a.games_played;
    return b.win_rate - a.win_rate;
  });

  const sortedDeltas = [...deltas].sort((a, b) => {
    if (deltaSortBy === "current_win_rate") return b.current_win_rate - a.current_win_rate;
    return Math.abs(b.delta) - Math.abs(a.delta);
  });

  return (
    <div style={styles.page}>
      {/* Header */}
      <div style={styles.header}>
        <span style={styles.title}>PatchTactics</span>
        <span style={styles.subtitle}>TFT Challenger Stats</span>
        <div style={styles.tabs}>
          <button
            onClick={() => setTab("current")}
            style={{ ...styles.tab, ...(tab === "current" ? styles.tabActive : {}) }}
          >
            Current Patch
          </button>
          <button
            onClick={() => setTab("compare")}
            style={{ ...styles.tab, ...(tab === "compare" ? styles.tabActive : {}) }}
          >
            Patch Compare
          </button>
        </div>
      </div>

      {/* Controls */}
      <div style={styles.controls}>
        <div style={styles.controlGroup}>
          <span style={styles.label}>Cost</span>
          {[null, 1, 2, 3, 4, 5].map((c) => (
            <button
              key={c}
              onClick={() => setCostFilter(c)}
              style={{
                ...styles.filterBtn,
                background: costFilter === c ? "#1a1a1a" : "#f0f0f0",
                color: costFilter === c ? "#fff" : "#333",
              }}
            >
              {c === null ? "All" : `${c}★`}
            </button>
          ))}
        </div>

        {tab === "current" && (
          <div style={styles.controlGroup}>
            <span style={styles.label}>Sort by</span>
            {(["win_rate", "avg_placement", "games_played"] as const).map((s) => (
              <button
                key={s}
                onClick={() => setSortBy(s)}
                style={{
                  ...styles.filterBtn,
                  background: sortBy === s ? "#1a1a1a" : "#f0f0f0",
                  color: sortBy === s ? "#fff" : "#333",
                }}
              >
                {s === "win_rate" ? "Win Rate" : s === "avg_placement" ? "Avg Place" : "Games"}
              </button>
            ))}
          </div>
        )}

        {tab === "compare" && (
          <div style={styles.controlGroup}>
            <span style={styles.label}>Sort by</span>
            {(["delta", "current_win_rate"] as const).map((s) => (
              <button
                key={s}
                onClick={() => setDeltaSortBy(s)}
                style={{
                  ...styles.filterBtn,
                  background: deltaSortBy === s ? "#1a1a1a" : "#f0f0f0",
                  color: deltaSortBy === s ? "#fff" : "#333",
                }}
              >
                {s === "delta" ? "Biggest Change" : "Win Rate"}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Content */}
      {loading ? (
        <div style={styles.loading}>Loading...</div>
      ) : tab === "current" ? (
        <div style={styles.tableWrapper}>
          <table style={styles.table}>
            <thead>
              <tr>
                <th style={styles.th}>Unit</th>
                <th style={styles.th}>Cost</th>
                <th style={styles.th}>Win Rate</th>
                <th style={styles.th}>Avg Placement</th>
                <th style={styles.th}>Games</th>
              </tr>
            </thead>
            <tbody>
              {sortedStats.map((unit, i) => (
                <tr key={unit.unit_name} style={i % 2 === 0 ? styles.rowEven : styles.rowOdd}>
                  <td style={styles.td}>{unit.unit_name}</td>
                  <td style={styles.td}>
                    <span style={{ ...styles.costBadge, background: COST_COLORS[unit.cost] || "#888" }}>
                      {unit.cost}★
                    </span>
                  </td>
                  <td style={styles.td}>
                    <span style={{
                      ...styles.winRate,
                      color: unit.win_rate >= 55 ? "#16a34a" : unit.win_rate <= 40 ? "#dc2626" : "#333",
                    }}>
                      {unit.win_rate}%
                    </span>
                  </td>
                  <td style={styles.td}>{unit.avg_placement.toFixed(2)}</td>
                  <td style={styles.td}>{unit.games_played}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div style={styles.tableWrapper}>
          {sortedDeltas.length === 0 ? (
            <div style={styles.empty}>
              No comparison data yet. Run the ingestion script on a second patch to compare.
            </div>
          ) : (
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Unit</th>
                  <th style={styles.th}>Cost</th>
                  <th style={styles.th}>Current</th>
                  <th style={styles.th}>Previous</th>
                  <th style={styles.th}>Change</th>
                  <th style={styles.th}>Games</th>
                </tr>
              </thead>
              <tbody>
                {sortedDeltas.map((unit, i) => (
                  <tr key={unit.unit_name} style={i % 2 === 0 ? styles.rowEven : styles.rowOdd}>
                    <td style={styles.td}>{unit.unit_name}</td>
                    <td style={styles.td}>
                      <span style={{ ...styles.costBadge, background: COST_COLORS[unit.cost] || "#888" }}>
                        {unit.cost}★
                      </span>
                    </td>
                    <td style={styles.td}>{unit.current_win_rate}%</td>
                    <td style={styles.td}>{unit.previous_win_rate}%</td>
                    <td style={styles.td}>
                      <span style={{
                        ...styles.delta,
                        color: unit.delta > 0 ? "#16a34a" : "#dc2626",
                      }}>
                        {unit.delta > 0 ? "▲" : "▼"} {Math.abs(unit.delta)}%
                      </span>
                    </td>
                    <td style={styles.td}>{unit.current_games}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  page: {
    fontFamily: "'Helvetica Neue', Arial, sans-serif",
    background: "#f5f5f5",
    minHeight: "100vh",
    margin: 0,
  },
  header: {
    background: "#0f172a",
    padding: "16px 32px",
    display: "flex",
    alignItems: "center",
    gap: 16,
  },
  title: {
    fontSize: 18,
    fontWeight: 700,
    color: "#fff",
    letterSpacing: "0.02em",
  },
  subtitle: {
    fontSize: 13,
    color: "#94a3b8",
    flex: 1,
  },
  tabs: {
    display: "flex",
    gap: 4,
  },
  tab: {
    padding: "8px 16px",
    borderRadius: 6,
    border: "none",
    cursor: "pointer",
    fontSize: 13,
    fontWeight: 500,
    background: "transparent",
    color: "#94a3b8",
  },
  tabActive: {
    background: "#1e293b",
    color: "#fff",
  },
  controls: {
    padding: "16px 32px",
    display: "flex",
    gap: 32,
    background: "#fff",
    borderBottom: "1px solid #e5e7eb",
  },
  controlGroup: {
    display: "flex",
    alignItems: "center",
    gap: 8,
  },
  label: {
    fontSize: 12,
    color: "#888",
    textTransform: "uppercase" as const,
    letterSpacing: "0.05em",
    marginRight: 4,
  },
  filterBtn: {
    padding: "6px 12px",
    borderRadius: 6,
    border: "1px solid transparent",
    cursor: "pointer",
    fontSize: 13,
    fontWeight: 500,
  },
  tableWrapper: {
    padding: "24px 32px",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
    background: "#fff",
    borderRadius: 8,
    overflow: "hidden",
    border: "1px solid #e5e7eb",
  },
  th: {
    textAlign: "left" as const,
    padding: "12px 16px",
    fontSize: 12,
    fontWeight: 600,
    color: "#888",
    textTransform: "uppercase" as const,
    letterSpacing: "0.05em",
    background: "#f9fafb",
    borderBottom: "1px solid #e5e7eb",
  },
  td: {
    padding: "12px 16px",
    fontSize: 14,
    color: "#1a1a1a",
  },
  rowEven: { background: "#fff" },
  rowOdd: { background: "#fafafa" },
  costBadge: {
    padding: "2px 8px",
    borderRadius: 12,
    color: "#fff",
    fontSize: 12,
    fontWeight: 600,
  },
  winRate: { fontWeight: 600 },
  delta: { fontWeight: 600 },
  loading: {
    padding: 32,
    textAlign: "center" as const,
    color: "#888",
  },
  empty: {
    padding: 32,
    textAlign: "center" as const,
    color: "#888",
    background: "#fff",
    borderRadius: 8,
    border: "1px solid #e5e7eb",
  },
};