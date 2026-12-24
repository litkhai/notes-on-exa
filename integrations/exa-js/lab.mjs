// Integrations 06: exa-js against plain HTTP. Every SDK call goes through a fetch spy that records
// the body the SDK actually sent; the same body is then sent with plain fetch, and the two
// responses are compared (URLs, costDollars, characters). Prints one JSON document to stdout.
// Run through `python3 integrations/labs.py 06`, which loads EXA_API_KEY and keeps the ledger.
// Integrations 06: exa-js 대 일반 HTTP. SDK 호출은 fetch 스파이를 거쳐 실제로 보낸 본문을 남기고,
// 같은 본문을 일반 fetch 로 다시 보내 두 응답(URL, costDollars, 글자 수)을 비교한다.
import { readFileSync } from "node:fs";
import Exa from "exa-js";

// The installed version, not a typed-in one. 적어 둔 값이 아니라 설치된 버전.
const VERSION = JSON.parse(readFileSync(new URL("./node_modules/exa-js/package.json", import.meta.url))).version;

const KEY = process.env.EXA_API_KEY;
const sent = [];
const spy = async (url, init = {}) => {
  const h = Object.fromEntries(Object.entries(init.headers || {}).map(([k, v]) => [k.toLowerCase(), v]));
  sent.push({ url: String(url), method: init.method, body: init.body ? JSON.parse(init.body) : null,
              headerNames: Object.keys(h).sort(), userAgent: h["user-agent"] ?? null });
  return fetch(url, init);
};
const exa = new Exa(KEY, { fetch: spy });

async function raw(path, body) {
  const t0 = Date.now();
  const r = await fetch("https://api.exa.ai" + path, { method: "POST", body: JSON.stringify(body),
    headers: { "content-type": "application/json", "x-api-key": KEY } });
  return { ms: Date.now() - t0, status: r.status, json: await r.json() };
}
const chars = (rs) => (rs || []).reduce((n, x) => n + (x.text || "").length +
  (x.highlights || []).join("").length + (x.summary || "").length, 0);
const sum = (j) => ({ cost: j.costDollars?.total ?? null, results: (j.results || []).length,
  urls: (j.results || []).map((x) => x.url), chars: chars(j.results),
  answerChars: typeof j.answer === "string" ? j.answer.length : null,
  citations: (j.citations || []).length });

const Q = "How does ClickHouse implement lightweight deletes?";
const cases = [
  ["search, SDK defaults", () => exa.search(Q), "/search"],
  ["search, contents: false", () => exa.search(Q, { contents: false }), "/search"],
  ["search, 5 results + highlights", () => exa.search(Q, { numResults: 5, contents: { highlights: true } }), "/search"],
  ["getContents, text", () => exa.getContents(["https://exa.ai/docs/search/highlights",
    "https://en.wikipedia.org/wiki/Search_engine"], { text: true }), "/contents"],
  ["answer", () => exa.answer("Which Redis version introduced vector sets?"), "/answer"],
];
const out = { exaJs: VERSION, node: process.version, cases: [] };
for (const [name, call, path] of cases) {
  const t0 = Date.now();
  const n0 = sent.length;
  const r = await call();
  const ms = Date.now() - t0;
  const req = sent[n0];
  const plain = await raw(path, req.body);
  const a = sum(r), b = sum(plain.json);
  out.cases.push({ name, path, sdkBody: req.body, sdkHeaders: req.headerNames, userAgent: req.userAgent,
    sdkCalls: sent.length - n0, sdk: { ms, ...a }, plain: { ms: plain.ms, status: plain.status, ...b },
    sameUrls: JSON.stringify(a.urls) === JSON.stringify(b.urls),
    sameUrlSet: JSON.stringify([...a.urls].sort()) === JSON.stringify([...b.urls].sort()),
    sdkKeys: Object.keys(r).sort(), plainKeys: Object.keys(plain.json).sort() });
}
console.log(JSON.stringify(out));
