import { bindings, defineConfig, triggers } from "cf/config";
import * as entrypoint from "./src/index.mjs" with { type: "cf-worker" };

/**
 * Copy this file to `cloudflare.config.ts` and replace `YOUR_D1_DATABASE_ID`
 * with the UUID returned by `npx cf d1 create office-coordinator-db`.
 */
export default defineConfig({
  worker: {
    name: "office-coordinator-ai",
    compatibilityDate: "2026-12-23",
    entrypoint,
    workersDev: true,
    observability: {
      enabled: true,
      logs: { enabled: true },
      traces: { enabled: true, headSamplingRate: 0.25 },
      issues: { enabled: true },
    },
    triggers: [
      triggers.scheduled({ schedule: "*/5 * * * *" }),
    ],
    env: {
      DB: bindings.d1({
        name: "office-coordinator-db",
        id: "00000000-0000-0000-0000-000000000000",
      }),
    },
  },
});
