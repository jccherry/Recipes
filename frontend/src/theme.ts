import { createLightTheme } from "@fluentui/react-components";
import type { BrandVariants } from "@fluentui/react-components";

const warmBrand: BrandVariants = {
  10: "#1C0F08",
  20: "#3D2B1F",
  30: "#5C3D2E",
  40: "#7A5140",
  50: "#965F4A",
  60: "#B07050",
  70: "#C4784A",
  80: "#D08A5C",
  90: "#DC9C70",
  100: "#E6AE86",
  110: "#EEBF9C",
  120: "#F4D0B4",
  130: "#F8E0CC",
  140: "#FBEDE0",
  150: "#FDF6F0",
  160: "#FFFCFA",
};

export const theme = {
  ...createLightTheme(warmBrand),
  fontFamilyBase: "'Lora', Georgia, serif",
};
