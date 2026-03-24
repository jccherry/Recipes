import { Outlet } from "@tanstack/react-router";
import { Header } from "./Header";
import { Footer } from "./Footer";

export function AppShell() {
  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <Header />
      <main style={{ flex: 1, maxWidth: 1200, margin: "0 auto", padding: "2rem 1.5rem", width: "100%" }}>
        <Outlet />
      </main>
      <Footer />
    </div>
  );
}
