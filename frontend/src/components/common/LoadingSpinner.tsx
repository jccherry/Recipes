import { Spinner, Text } from "@fluentui/react-components";

interface Props {
  label?: string;
}

export function LoadingSpinner({ label = "Loading..." }: Props) {
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", padding: "3rem", gap: "1rem" }}>
      <Spinner size="large" />
      <Text>{label}</Text>
    </div>
  );
}
