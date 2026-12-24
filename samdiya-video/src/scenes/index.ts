// The film's scenes in order. Master and Root both read this list.
import type { SceneName } from "../timing";
import { Categories } from "./Categories";
import { Finale } from "./Finale";
import { Hook } from "./Hook";
import { Logo } from "./Logo";
import { Offer } from "./Offer";
import { Product } from "./Product";
import { Trust } from "./Trust";

export const SCENE_LIST: { name: SceneName; id: string; component: React.FC }[] = [
  { name: "hook", id: "Scene-Hook", component: Hook },
  { name: "logo", id: "Scene-Logo", component: Logo },
  { name: "categories", id: "Scene-Categories", component: Categories },
  { name: "product", id: "Scene-Product", component: Product },
  { name: "offer", id: "Scene-Offer", component: Offer },
  { name: "trust", id: "Scene-Trust", component: Trust },
  { name: "finale", id: "Scene-Finale", component: Finale },
];
