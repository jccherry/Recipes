import { Button } from "@fluentui/react-components";
import {
  ArrowDownload24Regular,
  Share24Regular,
  Print24Regular,
} from "@fluentui/react-icons";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000/api";

interface Props {
  slug: string;
}

export function RecipeActions({ slug }: Props) {
  const handleShare = async () => {
    const url = window.location.href;
    if (navigator.share) {
      await navigator.share({ url });
    } else {
      await navigator.clipboard.writeText(url);
    }
  };

  return (
    <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
      <Button
        as="a"
        href={`${API_URL}/recipes/${slug}/pdf`}
        icon={<ArrowDownload24Regular />}
        appearance="subtle"
      >
        Download Recipe
      </Button>
      <Button icon={<Share24Regular />} appearance="subtle" onClick={handleShare}>
        Share
      </Button>
      <Button
        icon={<Print24Regular />}
        appearance="subtle"
        onClick={() => window.print()}
      >
        Print
      </Button>
    </div>
  );
}
