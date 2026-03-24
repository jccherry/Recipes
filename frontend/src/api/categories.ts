import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "./client";

export interface Category {
  id: number;
  name: string;
  slug: string;
  sort_order: number;
  recipe_count: number;
}

export interface CategoryDetail extends Category {
  recipes: { id: number; title: string; slug: string; sort_order: number }[];
}

export function useCategories() {
  return useQuery({
    queryKey: ["categories"],
    queryFn: () => apiFetch<Category[]>("/categories"),
  });
}

export function useCategory(slug: string) {
  return useQuery({
    queryKey: ["category", slug],
    queryFn: () => apiFetch<CategoryDetail>(`/categories/${slug}`),
    enabled: !!slug,
  });
}
