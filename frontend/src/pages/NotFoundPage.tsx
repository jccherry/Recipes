import { Link } from "@tanstack/react-router";
import { Button, Text } from "@fluentui/react-components";
import { Home24Regular } from "@fluentui/react-icons";

export function NotFoundPage() {
  return (
    <div style={{ textAlign: "center", padding: "4rem 0" }}>
      <h1
        style={{
          fontSize: "4rem",
          marginBottom: "1rem",
          color: "var(--color-terracotta)",
        }}
      >
        404
      </h1>
      <Text size={500} style={{ display: "block", marginBottom: "2rem" }}>
        This recipe seems to have gone missing from the cookbook.
      </Text>
      <Link to="/">
        <Button icon={<Home24Regular />} appearance="primary" size="large">
          Back to Home
        </Button>
      </Link>
    </div>
  );
}
