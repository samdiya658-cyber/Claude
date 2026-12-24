// Categories - four rooms, three beats each. Each photo arrives with a short
// slide from the right on its beat; the room's name rises under it.

import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Photo } from "../components/Photo";
import { Stage } from "../components/Stage";
import { Title } from "../components/Title";
import { easings } from "../easings";
import { colors, fonts } from "../theme";
import { SCENES } from "../timing";

const S = SCENES.categories;
const EACH = Math.round(S.duration / 4);

const ROOMS = [
  { src: "img/shoe.png", name: "Shoe racks", focus: "30% 55%" },
  { src: "img/wardrobe.png", name: "Wardrobes", focus: "38% 50%" },
  { src: "img/kids.png", name: "Kids' storage", focus: "42% 50%" },
  { src: "img/juicer.png", name: "Kitchen", focus: "30% 60%" },
];

const CARD = { w: 920, h: 1180, top: 250 };

const Room: React.FC<{ i: number }> = ({ i }) => {
  const frame = useCurrentFrame();
  const start = i * EACH;
  const local = frame - start;
  if (local < 0 || local >= EACH + 8) return null;
  const r = ROOMS[i];
  // entrance: from 18% right, at speed, settling (first room is on the cut already)
  const enterX = i === 0 ? 0 : interpolate(local, [0, 10], [CARD.w * 0.18, 0], { easing: easings.slowInLand, extrapolateRight: "clamp" });
  // exit (not for the last room): accelerate left over the last 8 frames, overlapping the next entrance
  const exitX = i === ROOMS.length - 1 ? 0 : interpolate(local, [EACH - 2, EACH + 8], [0, -1200], { easing: Easing.in(Easing.cubic), extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const blur = Math.min(8, Math.abs(exitX) / 60 + (i === 0 ? 0 : Math.max(0, 4 - local)));
  return (
    <AbsoluteFill style={{ transform: `translateX(${enterX + exitX}px)`, filter: blur > 0.3 ? `blur(${blur}px)` : undefined }}>
      <Photo
        src={r.src}
        from={1.0}
        to={1.1}
        over={EACH + 8}
        start={start}
        focus={r.focus}
        style={{ position: "absolute", left: (1080 - CARD.w) / 2, top: CARD.top, width: CARD.w, height: CARD.h, borderRadius: 36, boxShadow: `0 40px 80px ${colors.shadowTint}` }}
      />
      <div style={{ position: "absolute", left: (1080 - CARD.w) / 2, top: CARD.top + CARD.h + 56 }}>
        <Title
          key={i}
          text={r.name}
          enterAt={i === 0 ? undefined : start + 2}
          exit="none"
          style={{ fontFamily: fonts.display, fontWeight: 600, fontSize: 104, color: colors.ink }}
        />
      </div>
    </AbsoluteFill>
  );
};

export const Categories: React.FC = () => (
  <Stage
    duration={S.duration}
    background={colors.paper}
    enter={{ kind: "push" }}
    camera={[{ frame: 0, scale: 1 }, { frame: S.duration - 9, scale: 1.03 }]}
    exit={{ kind: "whip-left" }}
  >
    <AbsoluteFill>
      {ROOMS.map((_, i) => (
        <Room key={i} i={i} />
      ))}
    </AbsoluteFill>
  </Stage>
);
