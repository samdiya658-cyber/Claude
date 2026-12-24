// Hook - a calm, ordered entryway fills the frame; the promise rises over it on the first beat.

import { AbsoluteFill } from "remotion";
import { Photo } from "../components/Photo";
import { Stage } from "../components/Stage";
import { Title } from "../components/Title";
import { colors, fonts } from "../theme";
import { BEATS, SCENES } from "../timing";
import { sceneBeats } from "../scene-frames";

const S = SCENES.hook;
const beats = sceneBeats(BEATS, S);

export const Hook: React.FC = () => (
  <Stage
    duration={S.duration}
    background={colors.ink}
    camera={[{ frame: 0, scale: 1 }, { frame: S.duration, scale: 1.06 }]}
    exit={{ kind: "whip-left" }}
  >
    <AbsoluteFill>
      <Photo src="img/shoe.png" from={1.12} to={1.0} over={S.duration} focus="28% 50%" style={{ width: "100%", height: "100%" }} />
      <AbsoluteFill
        style={{ background: "linear-gradient(180deg, rgba(0,0,0,0) 45%, rgba(20,16,12,0.72) 100%)" }}
      />
      <div style={{ position: "absolute", left: 80, right: 80, bottom: 260 }}>
        <Title
          text={"A place for\neverything."}
          enterAt={beats[1]}
          style={{ fontFamily: fonts.display, fontWeight: 600, fontSize: 132, lineHeight: 1.05, color: "#FFFFFF" }}
        />
      </div>
    </AbsoluteFill>
  </Stage>
);
