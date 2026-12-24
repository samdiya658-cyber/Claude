// Finale - the full logo on white, then where to buy, rising on the next beat.

import { AbsoluteFill, Img, staticFile } from "remotion";
import { Stage } from "../components/Stage";
import { Title } from "../components/Title";
import { colors, fonts } from "../theme";
import { SCENES } from "../timing";

const S = SCENES.finale;
const B = 15;

export const Finale: React.FC = () => (
  <Stage
    duration={S.duration}
    background={colors.background}
    enter={{ kind: "push" }}
    camera={[{ frame: 0, scale: 1 }, { frame: S.duration, scale: 1.04 }]}
  >
    <AbsoluteFill style={{ alignItems: "center" }}>
      <Img src={staticFile("img/logo-full.png")} style={{ position: "absolute", top: 520, width: 800 }} />
      <div style={{ position: "absolute", top: 1060, left: 0, right: 0 }}>
        <Title text={"Shop now at\nsamdiya.com"} enterAt={B} align="center" exit="none" style={{ fontFamily: fonts.display, fontWeight: 600, fontSize: 104, lineHeight: 1.1, color: colors.ink }} />
      </div>
    </AbsoluteFill>
  </Stage>
);
