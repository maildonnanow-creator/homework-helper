import { cp, mkdir, readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";

const root = process.cwd();
const source = resolve(root, "static");
const output = resolve(root, "www");

await mkdir(output, { recursive: true });
await cp(source, resolve(output, "static"), { recursive: true, force: true });
await cp(resolve(source, "index.html"), resolve(output, "index.html"));
await cp(resolve(source, "sw.js"), resolve(output, "sw.js"));

const configPath = resolve(output, "static", "native-config.js");
const config = await readFile(configPath, "utf8");
if (!config.includes("HOMEWORK_HELPER_API_BASE")) {
  throw new Error("Native API configuration file is missing or invalid.");
}
console.log("Prepared www/ for Capacitor. Set the HTTPS API base URL in static/native-config.js before building store apps.");
