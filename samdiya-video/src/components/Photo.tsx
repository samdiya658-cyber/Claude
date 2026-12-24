// Photo - a product photo filling its box (object-fit: cover) with an even
// drift in scale, so a held photo never sits dead still.

import { Img, interpolate, staticFile, useCurrentFrame } from "remotion";

export const Photo: React.FC<{
  src: string;
  from?: number; // scale at local frame 0
  to?: number; // scale at local frame `over`
  over?: number;
  start?: number;
  focus?: string; // object-position and transform-origin, e.g. "30% 50%"
  style?: React.CSSProperties;
}> = ({ src, from = 1, to = 1.08, over = 120, start = 0, focus = "50% 50%", style }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [start, start + over], [from, to], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div style={{ overflow: "hidden", position: "relative", ...style }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          objectPosition: focus,
          transform: `scale(${scale})`,
          transformOrigin: focus,
        }}
      />
    </div>
  );
};
