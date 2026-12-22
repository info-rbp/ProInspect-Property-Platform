import { applications } from "../packages/application-registry/index.mjs";

export function foundationHealth() {
  return { status: "ok", component: "local-foundation", environment: "local", deployed: false, authentication: "not-implemented", integrations: "not-configured" };
}
export function listApplicationShells() {
  return applications.map(({id, name, enabled}) => ({id, name, enabled}));
}
