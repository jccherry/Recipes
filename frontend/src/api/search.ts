import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "./client";

export interface SearchResult {
  id: number;
  title: string;
  slug: string;
  category_name: string;
  category_slug: string;
  snippet: string;
}

export function useSearch(query: string) {
  return useQuery({
    queryKey: ["search", query],
    queryFn: () =>
      apiFetch<SearchResult[]>(`/search?q=${encodeURIComponent(query)}`),
    enabled: query.length > 0,
  });
}
