import { useColorScheme } from "react-native";

import { dark, light, type Colors } from "./colors";

export type { Colors };

export function useColors(): Colors {
  return useColorScheme() === "dark" ? dark : light;
}
