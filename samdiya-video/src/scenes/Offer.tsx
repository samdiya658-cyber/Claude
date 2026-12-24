// Offer - the store's live combo: buy one, two gifts drop in beside it on the beat.

import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Photo } from "../components/Photo";
import { Stage } from "../components/Stage";
import { Title } from "../components/Title";
import { colors, fonts } from "../theme";
import { SCENES } from "../timing";

const S = SCENES.offer;
const B = 15;
const GIFT1 = 2 * B;
const GIFT2 = 3 * B;

const Tag: React.FC<{ text: string; bg: string }> = ({ text, bg }) => (
  <div style={{ position: "absolute", left: 24, top: 24, background: bg, color: "#fff", fontFamily: fonts.ui, fontWeight: 800, fontSize: 34, letterSpacing: 2, padding: "10px 22px", borderRadius: 999 }}>
    {text}
  </div>
);

const Gift: React.FC<{ at: number; left: number; src: string; focus: string }> = ({ at, left, src, focus }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - at, fps, config: { damping: 13, stiffness: 160 } });
  if (frame < at) return null;
  return (
    <div style={{ position: "absolute", left, top: 1250, width: 440, height: 440, transform: `translateY(${(1 - p) * 180}px) scale(${0.85 + p * 0.15})`, opacity: Math.min(1, p * 2) }}>
      <Photo src={src} from={1.05} to={1.0} over={60} start={at} focus={focus} style={{ width: "100%", height: "100%", borderRadius: 32, boxShadow: "0 30px 60px rgba(0,0,0,0.35)" }} />
      <Tag text="FREE" bg={colors.sale} />
    </div>
  );
};

export const Offer: React.FC = () => (
  <Stage
    duration={S.duration}
    background={colors.ink}
    enter={{ kind: "push" }}
    camera={[{ frame: 0, scale: 1 }, { frame: S.duration - 9, scale: 1.04 }]}
    exit={{ kind: "whip-left" }}
  >
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 80, top: 150 }}>
        <Title text={"Buy 1"} style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 150, lineHeight: 1, color: "#fff" }} />
      </div>
      <Photo src="img/kids.png" from={1.0} to={1.08} over={S.duration} focus="42% 50%" style={{ position: "absolute", left: 80, top: 360, width: 920, height: 720, borderRadius: 36 }} />
      <div style={{ position: "absolute", left: 80, top: 1110 }}>
        <Title text={"Get 2 FREE"} enterAt={GIFT1 - 4} style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 110, lineHeight: 1, color: "#fff" }} />
      </div>
      <Gift at={GIFT1} left={80} src="img/massager.png" focus="50% 60%" />
      <Gift at={GIFT2} left={560} src="img/juicer.png" focus="30% 60%" />
    </AbsoluteFill>
  </Stage>
);
