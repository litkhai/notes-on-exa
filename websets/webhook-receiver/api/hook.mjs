// Websets 06: a webhook receiver that verifies Exa-Signature (HMAC SHA256 over `${t}.${rawBody}`,
// as the Exa docs describe it, read 2026-12-15). It answers with what it found, and Exa records that
// answer in the webhook's delivery attempts. Deployed for the run only, then removed.
// Websets 06: Exa-Signature 를 검증하는 웹훅 수신처. 찾은 결과로 응답하고, Exa 는 그 응답을
// 전달 시도 기록에 남긴다. 실행 동안만 배포하고 지운다.
import crypto from "node:crypto";

export function verify(raw, header, secret) {
  const pairs = (header || "").split(",").map((p) => p.split("="));
  const t = pairs.find(([k]) => k === "t")?.[1];
  const sigs = pairs.filter(([k]) => k === "v1").map(([, v]) => v);
  if (!t || !sigs.length) return { ok: false, reason: "no t or v1 in Exa-Signature" };
  const want = crypto.createHmac("sha256", secret).update(`${t}.${raw}`).digest("hex");
  const ok = sigs.some((s) => s.length === want.length && crypto.timingSafeEqual(Buffer.from(s, "hex"), Buffer.from(want, "hex")));
  return { ok, reason: ok ? null : "signature mismatch", ageS: Math.floor(Date.now() / 1000) - Number(t), v1Count: sigs.length };
}

// WEBHOOK_SECRET may hold several secrets separated by commas (one per webhook or monitor);
// a delivery passes if any of them verifies it. Each delivery is also logged as one JSON line,
// for senders such as Monitors that keep no attempt history.
// WEBHOOK_SECRET 에 쉼표로 여러 secret 을 둘 수 있다(웹훅·모니터마다 하나). 하나라도 맞으면 통과.
// 전달마다 JSON 한 줄을 로그로 남긴다(Monitors 처럼 전달 기록을 두지 않는 쪽을 위해).
export async function POST(request) {
  const raw = await request.text();
  const header = request.headers.get("exa-signature");
  const secrets = (process.env.WEBHOOK_SECRET || "").split(",").filter(Boolean);
  let v = { ok: false, reason: "no secret configured" }, which = null;
  for (const [i, s] of secrets.entries()) {
    v = verify(raw, header, s);
    if (v.ok) { which = i; break; }
  }
  let body = {};
  try { body = JSON.parse(raw); } catch {}
  const d = body.data || {};
  const out = { verified: v.ok, reason: v.reason, type: body.type ?? null, secretIndex: which,
                ageS: v.ageS, v1Count: v.v1Count, bytes: raw.length,
                monitorId: d.monitorId ?? null, runId: d.monitorId ? d.id : null, status: d.status ?? null,
                results: Array.isArray(d.output?.results) ? d.output.results.length : null,
                contentType: d.output ? typeof d.output.content : null };
  console.log("exa-delivery " + JSON.stringify(out));
  return Response.json(out, { status: v.ok ? 200 : 400 });
}
