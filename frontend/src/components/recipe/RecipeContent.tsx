import type { RecipeSection } from "@/api/recipes";
import { HandwrittenNote } from "./HandwrittenNote";

interface Props {
  sections: RecipeSection[];
}

export function RecipeContent({ sections }: Props) {
  return (
    <div>
      {sections.map((section, i) => (
        <div key={i} style={{ marginBottom: "1.5rem" }}>
          {section.type !== "body" && (
            <h3
              style={{
                textTransform: "capitalize",
                marginBottom: "0.5rem",
                color: "var(--color-terracotta)",
              }}
            >
              {section.type}
            </h3>
          )}
          <div style={{ lineHeight: 1.8 }}>
            {section.segments.map((seg, j) =>
              seg.type === "handwritten" ? (
                <HandwrittenNote key={j} text={seg.text} />
              ) : (
                <span key={j}>{seg.text} </span>
              )
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
