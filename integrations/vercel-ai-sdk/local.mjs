// Local check before deploying: loads ../../.env and calls the handler once.
// 배포 전 로컬 확인: ../../.env 를 읽어 핸들러를 한 번 부른다.
import { readFileSync } from "node:fs";
for (const l of readFileSync(new URL("../../.env", import.meta.url), "utf8").split("\n")) {
  const m = l.match(/^([A-Z_]+)=(.*)$/); if (m && !process.env[m[1]]) process.env[m[1]] = m[2].trim().replace(/^["']|["']$/g, "");
}
process.env.LAB_TOKEN = "local";
const { GET } = await import("./api/search.mjs");
const res = await GET(new Request(`http://local/api/search?q=${encodeURIComponent(process.argv[2])}`, { headers: { "x-lab-token": "local" } }));
const j = await res.json(); delete j.text; console.log(res.status, JSON.stringify(j));
