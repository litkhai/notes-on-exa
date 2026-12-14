// Integrations 04: Exa web search in the AI SDK (@exalabs/ai-sdk) from a Vercel function.
// GET /api/search?q=... with header x-lab-token. Deployed for the run only, then removed.
// Integrations 04: Vercel 함수에서 AI SDK(@exalabs/ai-sdk)로 Exa 검색. 실행 동안만 배포하고 지운다.
import { generateText, stepCountIs } from "ai";
import { anthropic } from "@ai-sdk/anthropic";
import { webSearch } from "@exalabs/ai-sdk";

export async function GET(request) {
  if (!process.env.LAB_TOKEN || request.headers.get("x-lab-token") !== process.env.LAB_TOKEN) {
    return new Response("unauthorized", { status: 401 });
  }
  const q = new URL(request.url).searchParams.get("q") || "";
  if (!q) return Response.json({ error: "q is required" }, { status: 400 });
  const t0 = Date.now();
  const r = await generateText({
    model: anthropic("claude-opus-5-5"),
    system: "Use web search once. Answer in under 80 words and cite the URLs you used.",
    prompt: q,
    tools: { webSearch: webSearch({ numResults: 5, contents: { text: { maxCharacters: 1000 } } }) },
    stopWhen: stepCountIs(3),
  });
  const results = r.steps.flatMap((s) => s.toolResults || []);
  return Response.json({
    ms: Date.now() - t0,
    region: process.env.VERCEL_REGION || "local",
    model: r.response?.modelId,
    finishReason: r.finishReason,
    steps: r.steps.length,
    searches: results.length,
    queries: r.steps.flatMap((s) => (s.toolCalls || []).map((c) => c.input?.query)),
    exaCost: results.map((t) => t.output?.costDollars?.total ?? null),
    exaSearchTimeMs: results.map((t) => t.output?.searchTime ?? null),
    resultChars: results.map((t) => (t.output?.results || []).reduce((n, x) => n + (x.text || "").length, 0)),
    urls: results.flatMap((t) => (t.output?.results || []).map((x) => x.url)),
    usage: r.totalUsage,
    text: r.text,
  });
}
