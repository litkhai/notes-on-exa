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

export async function POST(request) {
  const raw = await request.text();
  const v = verify(raw, request.headers.get("exa-signature"), process.env.WEBHOOK_SECRET || "");
  let type = null;
  try { type = JSON.parse(raw).type; } catch {}
  return Response.json({ verified: v.ok, reason: v.reason, type, ageS: v.ageS, v1Count: v.v1Count, bytes: raw.length },
                       { status: v.ok ? 200 : 400 });
}
