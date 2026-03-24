import { useSearch as useRouteSearch } from "@tanstack/react-router";
import { Text } from "@fluentui/react-components";
import { useSearch } from "@/api/search";
import { RecipeCard } from "@/components/recipe/RecipeCard";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";

export function SearchPage() {
  const { q } = useRouteSearch({ from: "/search" });
  const { data: results, isLoading } = useSearch(q);

  return (
    <div>
      <h2 style={{ marginBottom: "1.5rem" }}>
        Search results for &ldquo;{q}&rdquo;
      </h2>

      {isLoading ? (
        <LoadingSpinner label="Searching..." />
      ) : !results?.length ? (
        <Text>No recipes found matching your search.</Text>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          {results.map((result) => (
            <div key={result.id}>
              <RecipeCard
                title={result.title}
                slug={result.slug}
                categoryName={result.category_name}
              />
              {result.snippet && (
                <Text
                  size={200}
                  style={{
                    color: "var(--color-warm-gray)",
                    padding: "0.5rem 1rem",
                    display: "block",
                  }}
                >
                  <span dangerouslySetInnerHTML={{ __html: result.snippet }} />
                </Text>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
