import { useParams } from "@tanstack/react-router";
import {
  Text,
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbButton,
  BreadcrumbDivider,
} from "@fluentui/react-components";
import { useCategory } from "@/api/categories";
import { RecipeCard } from "@/components/recipe/RecipeCard";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";

export function CategoryPage() {
  const { categorySlug } = useParams({ from: "/category/$categorySlug" });
  const { data: category, isLoading } = useCategory(categorySlug);

  if (isLoading) return <LoadingSpinner />;
  if (!category) return <Text>Category not found.</Text>;

  return (
    <div>
      <Breadcrumb style={{ marginBottom: "1.5rem" }}>
        <BreadcrumbItem>
          <BreadcrumbButton as="a" href="/">
            Home
          </BreadcrumbButton>
        </BreadcrumbItem>
        <BreadcrumbDivider />
        <BreadcrumbItem>
          <BreadcrumbButton current>{category.name}</BreadcrumbButton>
        </BreadcrumbItem>
      </Breadcrumb>

      <h2 style={{ marginBottom: "1.5rem" }}>{category.name}</h2>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))",
          gap: "1rem",
        }}
      >
        {category.recipes.map((recipe) => (
          <RecipeCard key={recipe.id} title={recipe.title} slug={recipe.slug} />
        ))}
      </div>
    </div>
  );
}
