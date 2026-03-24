import { Link } from "@tanstack/react-router";
import { Card, CardHeader, Text } from "@fluentui/react-components";

interface Props {
  title: string;
  slug: string;
  categoryName?: string;
}

export function RecipeCard({ title, slug, categoryName }: Props) {
  return (
    <Link to="/recipe/$recipeSlug" params={{ recipeSlug: slug }} style={{ textDecoration: "none" }}>
      <Card
        style={{
          cursor: "pointer",
          border: "1px solid var(--color-border)",
          borderRadius: 8,
          padding: "1rem",
          transition: "box-shadow 0.2s, transform 0.2s",
        }}
        onMouseEnter={(e) => {
          (e.currentTarget as HTMLElement).style.boxShadow = "0 4px 12px rgba(61, 43, 31, 0.1)";
          (e.currentTarget as HTMLElement).style.transform = "translateY(-2px)";
        }}
        onMouseLeave={(e) => {
          (e.currentTarget as HTMLElement).style.boxShadow = "none";
          (e.currentTarget as HTMLElement).style.transform = "none";
        }}
      >
        <CardHeader
          header={<Text weight="semibold" size={400}>{title}</Text>}
          description={
            categoryName ? (
              <Text size={200} style={{ color: "var(--color-warm-gray)" }}>
                {categoryName}
              </Text>
            ) : undefined
          }
        />
      </Card>
    </Link>
  );
}
