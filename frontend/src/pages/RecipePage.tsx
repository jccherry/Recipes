import { useParams, Link } from "@tanstack/react-router";
import { useState } from "react";
import {
  Text,
  Button,
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbButton,
  BreadcrumbDivider,
  ToggleButton,
} from "@fluentui/react-components";
import {
  DocumentText24Regular,
  Image24Regular,
  ChevronLeft24Regular,
  ChevronRight24Regular,
} from "@fluentui/react-icons";
import { useRecipe } from "@/api/recipes";
import { RecipeContent } from "@/components/recipe/RecipeContent";
import { PdfPageViewer } from "@/components/recipe/PdfPageViewer";
import { RecipeActions } from "@/components/recipe/RecipeActions";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";

export function RecipePage() {
  const { recipeSlug } = useParams({ from: "/recipe/$recipeSlug" });
  const { data: recipe, isLoading } = useRecipe(recipeSlug);
  const [viewMode, setViewMode] = useState<"text" | "pdf">("text");

  if (isLoading) return <LoadingSpinner />;
  if (!recipe) return <Text>Recipe not found.</Text>;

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
          <BreadcrumbButton as="a" href={`/category/${recipe.category_slug}`}>
            {recipe.category_name}
          </BreadcrumbButton>
        </BreadcrumbItem>
        <BreadcrumbDivider />
        <BreadcrumbItem>
          <BreadcrumbButton current>{recipe.title}</BreadcrumbButton>
        </BreadcrumbItem>
      </Breadcrumb>

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "flex-start",
          flexWrap: "wrap",
          gap: "1rem",
          marginBottom: "1.5rem",
        }}
      >
        <h1 style={{ fontSize: "2rem" }}>{recipe.title}</h1>
        <RecipeActions slug={recipe.slug} />
      </div>

      <div style={{ display: "flex", gap: "0.5rem", marginBottom: "1.5rem" }}>
        <ToggleButton
          checked={viewMode === "text"}
          onClick={() => setViewMode("text")}
          icon={<DocumentText24Regular />}
          appearance={viewMode === "text" ? "primary" : "subtle"}
        >
          Text
        </ToggleButton>
        <ToggleButton
          checked={viewMode === "pdf"}
          onClick={() => setViewMode("pdf")}
          icon={<Image24Regular />}
          appearance={viewMode === "pdf" ? "primary" : "subtle"}
        >
          Original Page
        </ToggleButton>
      </div>

      <div
        style={{
          background: "white",
          borderRadius: 8,
          padding: "2rem",
          border: "1px solid var(--color-border)",
          marginBottom: "2rem",
        }}
      >
        {viewMode === "text" ? (
          <RecipeContent sections={recipe.content_json.sections} />
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
            {recipe.pages.map((page) => (
              <PdfPageViewer key={page.id} pageNumber={page.pdf_page_number} />
            ))}
          </div>
        )}
      </div>

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          padding: "1rem 0",
        }}
      >
        {recipe.prev ? (
          <Link to="/recipe/$recipeSlug" params={{ recipeSlug: recipe.prev.slug }}>
            <Button icon={<ChevronLeft24Regular />} appearance="subtle">
              {recipe.prev.title}
            </Button>
          </Link>
        ) : (
          <div />
        )}
        {recipe.next ? (
          <Link to="/recipe/$recipeSlug" params={{ recipeSlug: recipe.next.slug }}>
            <Button
              icon={<ChevronRight24Regular />}
              appearance="subtle"
              iconPosition="after"
            >
              {recipe.next.title}
            </Button>
          </Link>
        ) : (
          <div />
        )}
      </div>
    </div>
  );
}
