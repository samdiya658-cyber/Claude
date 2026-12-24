// theme.ts - SAMDIYA brand tokens, taken from samdiya.com (computed styles) and the owner's logo.
// Components read these tokens and never hard-code a hex value.

export const colors = {
  accent: "#8C6D53", // the site's "Buy It Now" brown; logo rules and dots
  accentSoft: "rgba(140, 109, 83, 0.18)",
  onAccent: "#FFFFFF",
  background: "#FFFFFF",
  paper: "#F5F0EA", // warm panel behind product images on the site
  surface: "#FFFFFF",
  ink: "#1E1E1E", // headings and the "Add to Cart" button
  inkSoft: "#2B2B2B",
  inkMuted: "#6B6560",
  sale: "#E53935", // Sale / Combo Offers pills: offer scene only
  border: "rgba(30, 30, 30, 0.08)",
  shadowTint: "rgba(30, 30, 30, 0.22)",
} as const;

export const fonts = {
  display: "Playfair Display, Georgia, serif", // the site's h1
  editorial: "Playfair Display, Georgia, serif",
  ui: "Inter, system-ui, sans-serif", // the site's body
  mono: "ui-monospace, SFMono-Regular, Menlo, monospace",
} as const;

// The film is vertical (Reels / Shorts); `canvas` is what every composition uses.
export const canvas = { width: 1080, height: 1920 } as const;
export const canvasVertical = canvas;

export const blendHex = (a: string, b: string, t: number): string => {
  const channels = (hex: string) =>
    [hex.slice(1, 3), hex.slice(3, 5), hex.slice(5, 7)].map((h) => parseInt(h, 16));
  const [ar, ag, ab] = channels(a);
  const [br, bg, bb] = channels(b);
  return `#${[ar + (br - ar) * t, ag + (bg - ag) * t, ab + (bb - ab) * t]
    .map((n) => Math.round(n).toString(16).padStart(2, "0"))
    .join("")}`;
};
