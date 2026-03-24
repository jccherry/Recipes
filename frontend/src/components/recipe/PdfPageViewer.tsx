const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000/api";

interface Props {
  pageNumber: number;
}

export function PdfPageViewer({ pageNumber }: Props) {
  return (
    <div style={{ textAlign: "center" }}>
      <img
        src={`${API_URL}/pdf/page/${pageNumber}/image`}
        alt={`Page ${pageNumber}`}
        style={{
          maxWidth: "100%",
          border: "1px solid var(--color-border)",
          borderRadius: 8,
          boxShadow: "0 2px 8px rgba(61, 43, 31, 0.08)",
        }}
      />
    </div>
  );
}
