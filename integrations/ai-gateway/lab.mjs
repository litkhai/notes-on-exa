// Integrations 21: Exa search through Vercel AI Gateway (gateway.tools.exaSearch, AI SDK).
// Usage: node lab.mjs <model>   (AI_GATEWAY_API_KEY or VERCEL_OIDC_TOKEN in the environment)
// Prints one JSON document: credits before and after, every HTTP call to the gateway, each run's
// tool calls, Exa results and cost as the gateway returns them, and the gateway's generation info.
// 통합 21: Vercel AI Gateway 의 gateway.tools.exaSearch 로 Exa 검색. 결과는 JSON 하나로 출력.
import { gateway, generateText, stepCountIs } from "ai";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const MODEL = process.argv[2] || "anthropic/claude-opus-5-5";
const Q = "Which ClickHouse release added lightweight UPDATE statements, and when was it released? Answer in two sentences and give the source URL.";

const calls = [];
const realFetch = globalThis.fetch;
globalThis.fetch = async (input, init = {}) => {
  const url = typeof input === "string" ? input : input.url;
  const t0 = Date.now();
  const res = await realFetch(input, init);
  let body = null;
  try { body = init.body ? JSON.parse(init.body) : null; } catch { body = String(init.body).slice(0, 200); }
  const headers = {};
  for (const [k, v] of res.headers) if (!/cookie|authorization/i.test(k)) headers[k] = v;
  calls.push({ url: url.replace(/\?.*/, ""), method: init.method || "GET", status: res.status, ms: Date.now() - t0,
    requestBody: body, responseHeaders: headers });
  return res;
};

const credits = async () => { try { return await gateway.getCredits(); } catch (e) { return { error: String(e.message || e) }; } };

async function run(label, tool) {
  const t0 = Date.now();
  try {
    const r = await generateText({ model: MODEL, prompt: Q, tools: { exa_search: tool }, stopWhen: stepCountIs(3) });
    const steps = r.steps.map((s) => ({
      finishReason: s.finishReason, usage: s.usage,
      toolCalls: s.content.filter((c) => c.type === "tool-call").map((c) => ({ name: c.toolName, input: c.input, providerExecuted: c.providerExecuted })),
      toolResults: s.content.filter((c) => c.type === "tool-result").map((c) => {
        const o = c.output || {};
        return { name: c.toolName, requestId: o.requestId, searchType: o.searchType, resolvedSearchType: o.resolvedSearchType,
          costDollars: o.costDollars, error: o.error, message: o.message,
          results: (o.results || []).map((x) => ({ url: x.url, title: x.title, publishedDate: x.publishedDate,
            textChars: x.text ? x.text.length : 0, highlights: (x.highlights || []).length,
            highlightChars: (x.highlights || []).join("").length })) };
      }),
      gateway: s.providerMetadata?.gateway ?? null,
    }));
    const ids = steps.map((s) => s.gateway?.generationId).filter(Boolean);
    const info = [];
    for (const id of ids) { try { info.push(await gateway.getGenerationInfo({ id })); } catch (e) { info.push({ id, error: String(e.message || e) }); } }
    return { label, seconds: (Date.now() - t0) / 1000, answer: r.text, totalUsage: r.totalUsage, steps, generationInfo: info };
  } catch (e) {
    return { label, seconds: (Date.now() - t0) / 1000, error: String(e.message || e), data: e.data ?? e.responseBody ?? null };
  }
}

const before = await credits();
const runs = [];
runs.push(await run("defaults: gateway.tools.exaSearch()", gateway.tools.exaSearch()));
runs.push(await run("configured: type auto, numResults 3, highlights", gateway.tools.exaSearch({ type: "auto", numResults: 3, contents: { highlights: true } })));
await new Promise((r) => setTimeout(r, 5000));
const after = await credits();
const auth = process.env.AI_GATEWAY_API_KEY ? "AI_GATEWAY_API_KEY" : process.env.VERCEL_OIDC_TOKEN ? "VERCEL_OIDC_TOKEN (vercel env pull)" : "none";
console.log(JSON.stringify({
  model: MODEL, question: Q, auth,
  versions: { ai: require("ai/package.json").version, "@ai-sdk/gateway": require("@ai-sdk/gateway/package.json").version },
  node: process.version, creditsBefore: before, creditsAfter: after, runs, calls,
}, null, 1));
