export function Spinner() {
  return (
    <div
      aria-label="Loading"
      role="status"
      style={{
        width: "40px",
        height: "40px",
        border: "4px solid #dbe3ee",
        borderTop: "4px solid #2563eb",
        borderRadius: "50%",
        animation: "ha-spin 0.9s linear infinite",
      }}
    >
      <style>{`@keyframes ha-spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  );
}

export default function Loading() {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        minHeight: "100vh",
        gap: "14px",
        color: "#475569",
        fontFamily: "Arial, Helvetica, sans-serif",
      }}
    >
      <Spinner />
      <p style={{ margin: 0 }}>Loading...</p>
    </div>
  );
}
