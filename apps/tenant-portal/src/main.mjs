import config from "../app.config.mjs";
import { mountAppShell } from "../../../packages/app-shell/index.mjs";

if (typeof document !== "undefined") {
  mountAppShell(config, { document });
}
