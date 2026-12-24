// Logo - the icon is on the cut; the wordmark and tagline wipe in on the music's lift.

import { AbsoluteFill, Img, staticFile } from "remotion";
import { MaskReveal } from "../components/MaskReveal";
import { Stage } from "../components/Stage";
import { colors } from "../theme";
import { beatInScene, SCENES } from "../timing";

const S = SCENES.logo;
const LIFT = beatInScene(8, S);

export const Logo: React.FC = () => (
  <Stage
    duration={S.duration}
    background={colors.background}
    enter={{ kind: "whip-left" }}
    camera={[{ frame: 0, scale: 1 }, { frame: S.duration - 10, scale: 1.05, ease: "rampIn" }]}
    exit={{ kind: "push", from: 1.6 }}
  >
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <Img src={staticFile("img/logo-icon.png")} style={{ width: 230, marginBottom: 70 }} />
      <MaskReveal startFrame={LIFT} duration={16} direction="left-to-right">
        <Img src={staticFile("img/logo-word.png")} style={{ width: 900 }} />
      </MaskReveal>
    </AbsoluteFill>
  </Stage>
);
