// Trust - the four promises from the site's announcement bar and product page, one per beat.

import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Stage } from "../components/Stage";
import { easings } from "../easings";
import { colors, fonts } from "../theme";
import { SCENES } from "../timing";

const S = SCENES.trust;
const B = 15;

const stroke = { stroke: colors.accent, strokeWidth: 2, fill: "none", strokeLinecap: "round", strokeLinejoin: "round" } as const;
const ICONS: Record<string, React.ReactNode> = {
  truck: (<><path d="M2 6h11v9H2zM13 9h4l4 3.5V15h-8z" {...stroke} /><circle cx="6.5" cy="17" r="1.8" {...stroke} /><circle cx="17" cy="17" r="1.8" {...stroke} /></>),
  cash: (<><rect x="2.5" y="6" width="19" height="12" rx="2" {...stroke} /><circle cx="12" cy="12" r="2.8" {...stroke} /><path d="M6 9v.01M18 15v.01" {...stroke} /></>),
  returns: (<><path d="M4 9h11a5 5 0 010 10H9" {...stroke} /><path d="M8 5L4 9l4 4" {...stroke} /></>),
  clock: (<><circle cx="12" cy="12" r="9" {...stroke} /><path d="M12 7v5l3.5 2" {...stroke} /></>),
};

const ROWS = [
  { icon: "truck", text: "Free delivery\nacross India" },
  { icon: "cash", text: "Cash on\ndelivery" },
  { icon: "returns", text: "Easy 7-day\nreturns" },
  { icon: "clock", text: "Ships in\n24–48 hours" },
];

const Row: React.FC<{ i: number }> = ({ i }) => {
  const frame = useCurrentFrame();
  const at = i * B;
  const p = i === 0 ? 1 : interpolate(frame, [at, at + 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: easings.slowInLand });
  const r = ROWS[i];
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 48, height: 300, borderTop: i ? `2px solid ${colors.border}` : undefined, opacity: p, transform: `translateX(${(1 - p) * 120}px)` }}>
      <div style={{ width: 150, height: 150, borderRadius: 999, background: colors.surface, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 14px 30px rgba(30,30,30,0.08)" }}>
        <svg width="84" height="84" viewBox="0 0 24 24">{ICONS[r.icon]}</svg>
      </div>
      <div style={{ fontFamily: fonts.ui, fontWeight: 600, fontSize: 64, lineHeight: 1.15, color: colors.ink, whiteSpace: "pre" }}>{r.text}</div>
    </div>
  );
};

export const Trust: React.FC = () => (
  <Stage
    duration={S.duration}
    background={colors.paper}
    enter={{ kind: "whip-left" }}
    camera={[{ frame: 0, scale: 1 }, { frame: S.duration - 9, scale: 1.03 }]}
    exit={{ kind: "push", from: 1.5 }}
  >
    <AbsoluteFill style={{ padding: "0 100px", justifyContent: "center" }}>
      {ROWS.map((_, i) => (
        <Row key={i} i={i} />
      ))}
    </AbsoluteFill>
  </Stage>
);
