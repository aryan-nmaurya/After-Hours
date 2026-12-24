import type { CapacitorConfig } from "@capacitor/cli";

const config: CapacitorConfig = {
  appId: "io.github.aryannmaurya.afterhours",
  appName: "After Hours",
  webDir: "out",
  backgroundColor: "#140d22",
  // "DARK" means the bars sit on a dark background, so their icons are light.
  plugins: { SystemBars: { style: "DARK" } },
};

export default config;
