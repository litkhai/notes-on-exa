import json, sys
# Generates hyperdx/exa-agent-dashboard.json:  python3 hyperdx/gen_dashboard.py hyperdx/exa-agent-dashboard.json
# Chart tiles need non-Nullable Float/Int value columns (Decimal and Nullable are not plotted), hence the casts.
T0 = "fromUnixTimestamp64Milli({startDateMilliseconds:Int64})"
T1 = "fromUnixTimestamp64Milli({endDateMilliseconds:Int64})"
# one row per costed run (unique run_id), from the ClickStack copy of the spans
R = f"""runs AS (
  SELECT SpanId AS span_id, Timestamp AS ts0,
         SpanAttributes['exa.job'] AS job, SpanAttributes['exa.effort'] AS effort,
         SpanAttributes['exa.stopReason'] AS stop_reason,
         toFloat64OrZero(SpanAttributes['exa.cost_total']) AS usd,
         toFloat64OrNull(SpanAttributes['exa.cost_search']) AS usd_search,
         toFloat64OrNull(SpanAttributes['exa.cost_agentCompute']) AS usd_compute,
         toFloat64OrNull(SpanAttributes['exa.usage_searches']) AS searches,
         toFloat64OrNull(SpanAttributes['exa.usage_agentComputeUnits']) AS compute_units,
         toFloat64OrNull(SpanAttributes['exa.citations']) AS citations,
         nullIf(SpanAttributes['exa.grounding_level'], '') AS grounding_level,
         Duration / 1e9 AS wall_s
  FROM otel.otel_traces
  WHERE ServiceName = 'exa-agent-runs' AND SpanName = 'exa.agent.run'
    AND SpanAttributes['exa.cost_counted'] = 'true'
    AND Timestamp >= {T0} AND Timestamp < {T1})"""
S = """sc AS (
  SELECT observation_id,
         anyIf(toNullable(value), name = 'grounded_high_ratio') AS grounded_high,
         anyIf(toNullable(value), name = 'null_fields') AS null_fields,
         anyIf(toNullable(value), name = 'uncited_fields') AS uncited_fields,
         anyIf(toNullable(value), name = 'found_ratio') AS found_ratio
  FROM langfuse.scores FINAL GROUP BY observation_id)"""
W = lambda body, scores=False: f"WITH {R}" + (f",\n{S}" if scores else "") + "\n" + body
BUCKET = "toStartOfInterval(ts0, INTERVAL {intervalSeconds:Int64} second)"
usd4 = {"output": "currency", "currencySymbol": "$", "mantissa": 4}
pct = {"output": "percent", "mantissa": 1}
sec = {"output": "number", "mantissa": 1}
tiles = [
 # row 0: KPIs (w4 x 6)
 ("Agent cost", 0,0,4,3,"number", W("SELECT round(sum(usd), 4) AS cost_usd FROM runs"), usd4,
  "Sum of costDollars.total. One copy per run_id, so it equals the key's ledger."),
 ("Runs", 4,0,4,3,"number", W("SELECT count() AS runs FROM runs"), None, "Runs that carry cost (unique run_id)."),
 ("Cost per run", 8,0,4,3,"number", W("SELECT round(avg(usd), 4) AS cost_per_run FROM runs"), usd4, "Average costDollars.total per run."),
 ("schema_satisfied", 12,0,4,3,"number", W("SELECT countIf(stop_reason = 'schema_satisfied') / count() AS ratio FROM runs"), pct,
  "Share of runs whose stopReason is schema_satisfied."),
 ("p50 wall time (s)", 16,0,4,3,"number", W("SELECT round(quantile(0.5)(wall_s), 1) AS p50_s FROM runs"), sec,
  "Server createdAt -> completedAt when known, else client wall time."),
 ("Searches", 20,0,4,3,"number", W("SELECT toFloat64(sum(ifNull(searches, 0))) AS searches FROM runs"), None, "usage.searches summed over runs."),
 # row 1
 ("Cost by effort over time", 0,3,16,6,"stacked_bar",
  W(f"SELECT {BUCKET} AS ts, effort, sum(usd) AS usd FROM runs GROUP BY ts, effort ORDER BY ts"), None, "USD per bucket, stacked by effort."),
 ("stopReason", 16,3,8,6,"pie", W("SELECT stop_reason, count() AS runs FROM runs GROUP BY stop_reason ORDER BY runs DESC"), None, "How runs ended."),
 # row 2
 ("Runs by stopReason over time", 0,9,12,6,"stacked_bar",
  W(f"SELECT {BUCKET} AS ts, stop_reason, count() AS runs FROM runs GROUP BY ts, stop_reason ORDER BY ts"), None,
  "Run count per bucket, stacked by how the run ended."),
 ("Cost split: search vs agent compute", 12,9,12,6,"bar",
  W("SELECT effort, round(sum(ifNull(usd_search, 0)), 4) AS search_usd, round(sum(ifNull(usd_compute, 0)), 4) AS agent_compute_usd\nFROM runs WHERE usd_search IS NOT NULL GROUP BY effort ORDER BY effort"), None,
  "costDollars.search vs costDollars.agentCompute, for runs whose record kept the split."),
 # row 3
 ("Wall time by effort (s)", 0,15,8,6,"bar",
  W("SELECT effort, round(quantile(0.5)(wall_s), 1) AS p50_s, round(quantile(0.9)(wall_s), 1) AS p90_s FROM runs GROUP BY effort ORDER BY p50_s"), None,
  "p50 and p90 wall time per effort."),
 ("Searches and citations per run", 8,15,8,6,"bar",
  W("SELECT effort, round(ifNull(avg(searches), 0), 1) AS searches_per_run, round(ifNull(avg(citations), 0), 1) AS citations_per_run FROM runs GROUP BY effort ORDER BY searches_per_run"), None,
  "usage.searches and citation count per run, by effort. Citations only where the record kept them."),
 ("Grounding level", 16,15,8,6,"pie",
  W("SELECT ifNull(grounding_level, 'not recorded') AS grounding_level, count() AS runs FROM runs GROUP BY grounding_level ORDER BY runs DESC"), None,
  "Granularity of the grounding the run returned (per field, per row, whole list)."),
 # row 4
 ("By effort: cost, time, quality", 0,21,24,5,"table",
  W("""SELECT effort, count() AS runs, round(sum(usd), 4) AS cost_usd, round(avg(usd), 4) AS cost_per_run,
       round(quantile(0.5)(wall_s), 1) AS p50_wall_s, round(avg(searches), 1) AS searches_per_run,
       round(avg(sc.grounded_high), 3) AS grounded_high_ratio, round(avg(sc.found_ratio), 3) AS found_ratio,
       round(avg(sc.null_fields), 2) AS null_fields, round(avg(sc.uncited_fields), 2) AS uncited_fields
FROM runs LEFT JOIN sc ON sc.observation_id = runs.span_id
GROUP BY effort ORDER BY cost_usd DESC
SETTINGS join_use_nulls = 1""", True), None,
  "Scores are the Langfuse run scores (empty where the record had nothing to score)."),
 # row 5
 ("Top jobs by cost", 0,26,12,7,"table",
  W("SELECT job, count() AS runs, round(sum(usd), 4) AS cost_usd, round(quantile(0.5)(wall_s), 1) AS p50_wall_s FROM runs GROUP BY job ORDER BY cost_usd DESC LIMIT 15"), None,
  "Job = one result file (Langfuse trace)."),
 ("Slowest runs", 12,26,12,7,"table",
  W("SELECT job, effort, stop_reason, round(wall_s, 1) AS wall_s, round(usd, 4) AS cost_usd FROM runs ORDER BY wall_s DESC LIMIT 15"), None,
  "Longest runs first."),
 # row 6
 ("Recent runs", 0,33,24,8,"table",
  W("""SELECT ts0 AS started, job, effort, stop_reason, round(usd, 4) AS cost_usd, round(wall_s, 1) AS wall_s,
       searches, citations, grounding_level,
       sc.grounded_high AS grounded_high_ratio, sc.found_ratio AS found_ratio, sc.null_fields AS null_fields
FROM runs LEFT JOIN sc ON sc.observation_id = runs.span_id
ORDER BY started DESC LIMIT 50
SETTINGS join_use_nulls = 1""", True), None, "Last 50 runs with their summary numbers. No result bodies are stored."),
]
out = []
for name,x,y,w,h,disp,sql,fmt,desc in tiles:
    cfg = {"displayType": disp, "configType": "sql", "connectionId": "$CONNECTION_ID", "sqlTemplate": sql}
    if fmt: cfg["numberFormat"] = fmt
    out.append({"name": name, "x": x, "y": y, "w": w, "h": h, "description": desc, "config": cfg})
json.dump({"name": "Exa Agent runs", "tags": ["exa", "agent"], "tiles": out}, open(sys.argv[1], "w"), indent=2)
print(len(out), "tiles")
