import { execFileSync } from "node:child_process";
import { readdirSync } from "node:fs";
import { join } from "node:path";

const srcDir = new URL("../src/", import.meta.url);
const files = readdirSync(srcDir).filter((f) => f.endsWith(".mjs"));

for (const file of files) {
  const fullPath = join(srcDir.pathname.replace(/^\/([A-Za-z]:)/, "$1"), file);
  execFileSync(process.execPath, ["--check", fullPath], { stdio: "inherit" });
}
console.log(`Syntax check passed for ${files.length} ES modules.`);
