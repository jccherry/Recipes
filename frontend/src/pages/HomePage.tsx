import { Link } from "@tanstack/react-router";
import { Card, CardHeader, Text, Badge } from "@fluentui/react-components";
import { useCategories } from "@/api/categories";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";

export function HomePage() {
  const { data: categories, isLoading } = useCategories();

  return (
    <div>
      <section style={{ textAlign: "center", padding: "3rem 0" }}>
        <h1 style={{ fontSize: "2.5rem", marginBottom: "0.5rem" }}>
          Grandma Elda's Recipes
        </h1>
        <p style={{ color: "var(--color-warm-gray)", fontSize: "1.125rem" }}>
          A collection of cherished family recipes, lovingly preserved
        </p>
      </section>

      {isLoading ? (
        <LoadingSpinner label="Loading categories..." />
      ) : (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))",
            gap: "1.5rem",
          }}
        >
          {categories?.map((cat) => (
            <Link
              key={cat.id}
              to="/category/$categorySlug"
              params={{ categorySlug: cat.slug }}
              style={{ textDecoration: "none" }}
            >
              <Card
                style={{
                  cursor: "pointer",
                  border: "1px solid var(--color-border)",
                  borderRadius: 8,
                  padding: "1.5rem",
                  height: "100%",
                  transition: "box-shadow 0.2s, transform 0.2s",
                }}
                onMouseEnter={(e) => {
                  (e.currentTarget as HTMLElement).style.boxShadow =
                    "0 4px 12px rgba(61, 43, 31, 0.1)";
                  (e.currentTarget as HTMLElement).style.transform = "translateY(-2px)";
                }}
                onMouseLeave={(e) => {
                  (e.currentTarget as HTMLElement).style.boxShadow = "none";
                  (e.currentTarget as HTMLElement).style.transform = "none";
                }}
              >
                <CardHeader
                  header={
                    <Text weight="semibold" size={500}>
                      {cat.name}
                    </Text>
                  }
                  description={
                    <Badge appearance="outline" color="brand" style={{ marginTop: 8 }}>
                      {cat.recipe_count} recipe{cat.recipe_count !== 1 ? "s" : ""}
                    </Badge>
                  }
                />
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
