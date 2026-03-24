import { useNavigate } from "@tanstack/react-router";
import { useState } from "react";
import { Button, Input } from "@fluentui/react-components";
import { Search24Regular, ArrowDownload24Regular } from "@fluentui/react-icons";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000/api";

export function Header() {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      navigate({ to: "/search", search: { q: query.trim() } });
    }
  };

  return (
    <header
      style={{
        background: "var(--color-brown)",
        color: "var(--color-cream)",
        padding: "1rem 1.5rem",
      }}
    >
      <div
        style={{
          maxWidth: 1200,
          margin: "0 auto",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          flexWrap: "wrap",
          gap: "1rem",
        }}
      >
        <a
          href="/"
          onClick={(e) => {
            e.preventDefault();
            navigate({ to: "/" });
          }}
          style={{ color: "var(--color-cream)", textDecoration: "none" }}
        >
          <h1
            style={{
              fontFamily: "'Playfair Display', Georgia, serif",
              fontSize: "1.5rem",
              margin: 0,
            }}
          >
            Grandma Elda's Recipes
          </h1>
        </a>

        <div style={{ display: "flex", gap: "0.75rem", alignItems: "center" }}>
          <form onSubmit={handleSearch} style={{ display: "flex", gap: "0.5rem" }}>
            <Input
              placeholder="Search recipes..."
              value={query}
              onChange={(_, data) => setQuery(data.value)}
              contentBefore={<Search24Regular />}
              style={{ minWidth: 220 }}
            />
          </form>
          <Button
            as="a"
            href={`${API_URL}/pdf/full/download`}
            icon={<ArrowDownload24Regular />}
            appearance="subtle"
            style={{ color: "var(--color-cream)" }}
          >
            Download Cookbook
          </Button>
        </div>
      </div>
    </header>
  );
}
