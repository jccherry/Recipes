import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "./client";

export interface Recipe {
  id: number;
  title: string;
  slug: string;
  sort_order: number;
  category_name: string;
  category_slug: string;
}

export interface RecipeSegment {
  type: "typed" | "handwritten";
  text: string;
  confidence?: number;
}

export interface RecipeSection {
  type: string;
  segments: RecipeSegment[];
}

export interface RecipeDetail extends Recipe {
  content_json: { sections: RecipeSection[] };
  plain_text_all: string;
  plain_text_typed: string;
  plain_text_handwritten: string;
  pages: RecipePage[];
  prev: { slug: string; title: string } | null;
  next: { slug: string; title: string } | null;
}

export interface RecipePage {
  id: number;
  recipe_id: number;
  pdf_page_number: number;
  page_image_path: string;
  sort_order: number;
}

export function useRecipes(category?: string) {
  const params = category ? `?category=${encodeURIComponent(category)}` : "";
  return useQuery({
    queryKey: ["recipes", category],
    queryFn: () => apiFetch<Recipe[]>(`/recipes${params}`),
  });
}

export function useRecipe(slug: string) {
  return useQuery({
    queryKey: ["recipe", slug],
    queryFn: () => apiFetch<RecipeDetail>(`/recipes/${slug}`),
    enabled: !!slug,
  });
}
