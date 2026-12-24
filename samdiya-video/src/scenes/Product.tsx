// Product - the store's real mobile product page (captured from samdiya.com)
// in a phone. It scrolls to the buy box, "Add to Cart" is tapped on a beat,
// the cart badge turns to 1 and a confirmation slides in.

import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Stage } from "../components/Stage";
import { Title } from "../components/Title";
import { easings } from "../easings";
import { colors, fonts } from "../theme";
import { SCENES } from "../timing";

const S = SCENES.product;
const B = 15; // frames per beat at 120 BPM, 30 fps

// Screenshot: 1200 x 4800 px (400 CSS px at 3x). Positions measured from the capture.
const SHOT = { w: 1200, h: 4800, headerH: 330, atc: { x: 789, y: 4340 }, badge: { x: 1101, y: 209, r: 30 } };
const PHONE = { w: 760, h: 1560, bezel: 22, radius: 96, top: 300 };
const SCREEN = { w: PHONE.w - PHONE.bezel * 2, h: PHONE.h - PHONE.bezel * 2 };
const K = SCREEN.w / SHOT.w; // screenshot px -> screen px
const MAX_SCROLL = SHOT.h - SCREEN.h / K;

const SCROLL_START = 2 * B;
const SCROLL_END = 5 * B;
const TAP = 6 * B; // on a beat
const ADDED = TAP + 6;

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const Product: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scroll = interpolate(frame, [SCROLL_START, SCROLL_END], [0, MAX_SCROLL], { ...clamp, easing: easings.standard });

  // tap target in screen px
  const tx = (SHOT.atc.x + 218) * K; // right end of the button, clear of its label
  const ty = (SHOT.atc.y - MAX_SCROLL) * K;
  // finger: glides in during the scroll's settle, presses on the beat
  const fingerIn = interpolate(frame, [SCROLL_END - 12, TAP - 2], [0, 1], { ...clamp, easing: easings.slowInLand });
  const press = interpolate(frame, [TAP - 3, TAP, TAP + 5], [1, 0.82, 1], clamp);
  const fingerOut = interpolate(frame, [TAP + 8, TAP + 18], [1, 0], clamp);
  const ripple = interpolate(frame, [TAP, TAP + 14], [0, 1], clamp);
  const buttonDim = interpolate(frame, [TAP - 2, TAP, TAP + 6], [0, 0.25, 0], clamp);

  const badgePop = spring({ frame: frame - ADDED, fps, config: { damping: 9, stiffness: 180 } });
  const toast = spring({ frame: frame - ADDED - 2, fps, config: { damping: 15, stiffness: 140 } });

  return (
    <Stage
      duration={S.duration}
      background={colors.paper}
      enter={{ kind: "whip-left" }}
      camera={[{ frame: 0, scale: 1 }, { frame: TAP, scale: 1.04, y: -20 }, { frame: S.duration - 9, scale: 1.07, y: -30, ease: "rampIn" }]}
      exit={{ kind: "push", from: 1.5 }}
    >
      <AbsoluteFill>
        <div style={{ position: "absolute", left: 0, right: 0, top: 120 }}>
          <Title
            text={"Order in one tap."}
            align="center"
            style={{ fontFamily: fonts.display, fontWeight: 600, fontSize: 96, color: colors.ink }}
          />
        </div>

        {/* phone */}
        <div
          style={{
            position: "absolute",
            left: (1080 - PHONE.w) / 2,
            top: PHONE.top,
            width: PHONE.w,
            height: PHONE.h,
            borderRadius: PHONE.radius,
            background: "#111",
            boxShadow: "0 60px 120px rgba(30,30,30,0.28), 0 0 0 3px #2a2a2a inset",
          }}
        >
          <div
            style={{
              position: "absolute",
              left: PHONE.bezel,
              top: PHONE.bezel,
              width: SCREEN.w,
              height: SCREEN.h,
              borderRadius: PHONE.radius - PHONE.bezel,
              overflow: "hidden",
              background: "#fff",
            }}
          >
            {/* page */}
            <Img
              src={staticFile("ui/product-mobile.png")}
              style={{ position: "absolute", left: 0, top: -scroll * K, width: SCREEN.w }}
            />
            {/* button press shade */}
            <div
              style={{
                position: "absolute",
                left: 555 * K,
                top: (4268 - scroll) * K,
                width: 468 * K,
                height: 144 * K,
                borderRadius: 999,
                background: `rgba(255,255,255,${buttonDim})`,
              }}
            />
            {/* pinned header (the site's header is sticky) */}
            <div style={{ position: "absolute", left: 0, top: 0, width: SCREEN.w, height: SHOT.headerH * K, overflow: "hidden", boxShadow: scroll > 10 ? "0 6px 18px rgba(0,0,0,0.08)" : undefined }}>
              <Img src={staticFile("ui/product-mobile.png")} style={{ position: "absolute", left: 0, top: 0, width: SCREEN.w }} />
              {frame >= ADDED && (
                <div
                  style={{
                    position: "absolute",
                    left: (SHOT.badge.x - SHOT.badge.r) * K,
                    top: (SHOT.badge.y - SHOT.badge.r) * K,
                    width: SHOT.badge.r * 2 * K,
                    height: SHOT.badge.r * 2 * K,
                    borderRadius: 999,
                    background: colors.accent,
                    color: "#fff",
                    fontFamily: fonts.ui,
                    fontWeight: 700,
                    fontSize: 24,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    transform: `scale(${0.4 + badgePop * 0.6})`,
                  }}
                >
                  1
                </div>
              )}
            </div>
            {/* confirmation */}
            <div
              style={{
                position: "absolute",
                left: 28,
                right: 28,
                top: SHOT.headerH * K + 18,
                transform: `translateY(${(1 - toast) * -140}px)`,
                opacity: frame >= ADDED ? Math.min(1, toast * 1.5) : 0,
                background: colors.ink,
                color: "#fff",
                borderRadius: 26,
                padding: "26px 30px",
                display: "flex",
                alignItems: "center",
                gap: 22,
                fontFamily: fonts.ui,
                boxShadow: "0 20px 40px rgba(0,0,0,0.25)",
              }}
            >
              <div style={{ width: 54, height: 54, borderRadius: 999, background: colors.accent, display: "flex", alignItems: "center", justifyContent: "center" }}>
                <svg width="28" height="28" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" stroke="#fff" strokeWidth="3" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
              </div>
              <div>
                <div style={{ fontWeight: 700, fontSize: 32 }}>Added to cart</div>
                <div style={{ fontSize: 24, opacity: 0.75, marginTop: 4 }}>Kids Wardrobe – Blue Bear</div>
              </div>
            </div>
            {/* finger */}
            <div
              style={{
                position: "absolute",
                left: tx - 32,
                top: ty - 32 + (1 - fingerIn) * 260,
                width: 64,
                height: 64,
                borderRadius: 999,
                background: "rgba(255,255,255,0.55)",
                border: "3px solid rgba(255,255,255,0.95)",
                boxShadow: "0 10px 30px rgba(0,0,0,0.3)",
                transform: `scale(${press})`,
                opacity: fingerIn * fingerOut,
              }}
            />
            {frame >= TAP && ripple < 1 && (
              <div
                style={{
                  position: "absolute",
                  left: tx - 32 - ripple * 50,
                  top: ty - 32 - ripple * 50,
                  width: 64 + ripple * 100,
                  height: 64 + ripple * 100,
                  borderRadius: 999,
                  border: `4px solid rgba(255,255,255,${1 - ripple})`,
                }}
              />
            )}
          </div>
        </div>
      </AbsoluteFill>
    </Stage>
  );
};
