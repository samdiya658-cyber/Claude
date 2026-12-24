// The film's scenes in order. Master and Root both read this list.
import { Categories } from "./Categories";
import { Hook } from "./Hook";
import { Logo } from "./Logo";
import type { SceneName } from "../timing";

export const SCENE_LIST: { name: SceneName; id: string; component: React.FC }[] = [
  { name: "hook", id: "Scene-Hook", component: Hook },
  { name: "logo", id: "Scene-Logo", component: Logo },
  { name: "categories", id: "Scene-Categories", component: Categories },
];
