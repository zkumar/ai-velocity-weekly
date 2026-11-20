"""Builds models.json for AI Velocity Weekly 12 and prints the section 2 table.

Workload: 10,000 clinical documents at 4,000 input and 500 output tokens.
  cost_no_cache = 40 * in + 5 * out                 (USD; prices are $ per million tokens)
  cost_cached   = 8 * in + 32 * cached + 5 * out    (80% of input served from cache)
Cache-write fees excluded. Prices are vendor list prices read on 20 November 2026 from the pages
in "src". AA is the Artificial Analysis Intelligence Index, still v5.0.1 (no methodology entry in
the changelog between 13 and 20 November; every AA page read today prints "Intelligence Index
v5.0.1"), best listed variant, read from artificialanalysis.ai/leaderboards/models and the model
pages on 20 November. Models that AA now marks deprecated (GPT-6 Astra, GPT-6.1 Sol, Claude Fable
5.1, Gemini 3.8 Flash, Kimi K3) are hidden from the default leaderboard view, so their scores come
from their model pages. v5.0.x scores are not comparable with the v4.3.2 scores in Issues 01 to 08.
"med" is the Artificial Analysis Healthcare & Medical Index read from
artificialanalysis.ai/indexes/healthcare-and-medical (28 default models) or, for models not in that
default set, from the model page's embedded data, on 20 November; it prints no version. "verified"
is False where the price could not be read on the vendor's own current price page on 20 November.
"""
import json


def cost(p):
    c1 = round(40 * p["in"] + 5 * p["out"], 2)
    c2 = round(8 * p["in"] + 32 * p["cached"] + 5 * p["out"], 2) if p["cached"] is not None else None
    return c1, c2


R = lambda **k: k
OPENAI = "https://developers.openai.com/api/docs/pricing"
ANTH = "https://platform.claude.com/docs/en/about-claude/pricing"
GOOG = "https://ai.google.dev/gemini-api/docs/pricing"
KIMI = "https://platform.kimi.ai/docs/pricing/chat"
XAI = "https://docs.x.ai/developers/pricing"
ALI = "https://www.alibabacloud.com/help/en/model-studio/qwen4-max"
ROWS = [
 R(model="GPT-6 Astra", id="gpt-6-astra", licence="closed", price={"in": 10, "out": 50, "cached": 1.00}, aa=57, med=54, verified=True,
   note="unchanged; 30m cache write 12.50, 12h 25; Fast 20/100/2.00 and Ultrafast 60/300/6.00 still printed; AA now marks it deprecated (released 3 Sep) and hides it from the default leaderboard, 57 and 54 read from the model page; HealthBench Professional 66.0%, still second; superseded on 17 Nov by GPT-6.2 Astra at 8/40/0.40", src=OPENAI),
 R(model="GPT-6.2 Astra", id="gpt-6.2-astra", licence="closed", price={"in": 8, "out": 40, "cached": 0.40}, aa=62, med=57, verified=True,
   note="new row, released 17 Nov (API changelog); 30m cache write 10, 12h 20; long context (over the short-context limit) 16/60/0.80; Batch 4/20/0.20; Fast 16/80/0.80; Ultrafast 24/120/1.20 'through February 28, 2027' and 48/240/2.40 'starting March 1, 2027 (Pacific time)'; background completion windows 30% (2h) and 40% (8h) below Standard; AA 62 at max and xhigh (high 60, medium 57, low 46), second on the Intelligence Index behind Fable 5.2; Healthcare & Medical 57 (57.0), fourth; no HealthBench Professional score yet; same list price as Fable 5.2 but a 0.40 cache read against 0.20", src=OPENAI),
 R(model="Claude Fable 5.1", id="claude-fable-5-1", licence="closed", price={"in": 10, "out": 50, "cached": 0.25}, aa=49, med=51, verified=True,
   note="unchanged, still under Additional models; 5-minute cache write 12.50, 1-hour 20; AA model page marks it deprecated and prints 49 (raw 49.16); Healthcare & Medical 51 (51.17) from the model page; HealthBench Professional 57.8%", src=ANTH),
 R(model="Claude Fable 5.2", id="claude-fable-5-2", licence="closed", price={"in": 8, "out": 40, "cached": 0.20}, aa=65, med=65, verified=True,
   note="unchanged; 5-minute cache write 10, 1-hour 16; fast mode 16/80; AA 65 at max (xhigh 62, high 62, medium 56, low 54), still first on the Intelligence Index; first on Healthcare & Medical at 65 (65.4) and on HealthBench Professional at 67.7% (max; 68.1% xhigh); GPT-6.2 Astra now matches the list price at 62/57; requires 30-day retention; Mythos 5.2 at the same price for verified organisations", src=ANTH),
 R(model="Claude Opus 5.5", id="claude-opus-5-5", licence="closed", price={"in": 4, "out": 20, "cached": 0.20}, aa=59, med=58, verified=True,
   note="unchanged; 5-minute cache write 5, 1-hour 8; fast mode 8/40; now fifth on the Intelligence Index (Fable 5.2 65, GPT-6.2 Astra 62, Neon 61, Carbon 60) and third on Healthcare & Medical (57.9) behind Fable 5.2 and Gemini 4 Neon; HealthBench Professional 59.9%", src=ANTH),
 R(model="Gemini 4 Neon", id="gemini-4-neon", licence="closed", price={"in": 3, "out": 15, "cached": 0.15}, aa=61, med=60, verified=True,
   note="new row, GA 18 Nov per the Gemini API changelog; Standard 3/15/0.15 with no scheduled change printed; Batch and Flex 1.50/7.50/0.075; Priority 5.40/27/0.27; implicit caching only; not on the Free tier; AA 61 at xhigh (high 60, medium 55, low 44), third on the Intelligence Index; Healthcare & Medical 60 (60.1), second behind Fable 5.2; AA's 18 Nov article: 'a small Intelligence gain over Gemini 4 Carbon at a ~17% lower Cost per Task'; not yet on HealthBench Professional", src=GOOG),
 R(model="Gemini 4 Carbon", id="gemini-4-carbon", licence="closed", price={"in": 2, "out": 10, "cached": 0.10}, aa=60, med=57, verified=True,
   note="unchanged: '$2.00 through November 30, 2026. $4.00 starting December 1, 2026' (output 10 then 20, cache 0.10 then 0.20), so 4/20/0.20 from 1 Dec ($260.00, $138.40); Batch 1/5/0.05 then 2/10/0.10; Priority 3.60/18/0.18 then 7.20/36/0.36; implicit caching only; now in the Gemini API changelog (GA 10 Nov); AA 60 (high), fourth; Healthcare & Medical 57 (56.8), fifth", src=GOOG),
 R(model="Kimi K3", id="kimi-k3", licence="open weights (moonshotai/Kimi-K3, 2.8T), Kimi K3 License per AA, text not read", price={"in": 3, "out": 15, "cached": 0.30}, aa=17, med=29, verified=True,
   note="price unchanged, from the price page's embedded script data; 5-minute cache write 3, 1-hour 6; batch at 60% of list; AA now marks Kimi K3 deprecated to kimi-k3-1-pro and keeps it off the default leaderboard; the model page's visible summary (Max) prints N/A, but its embedded data carries Kimi K3 (Low) at Intelligence Index 17 and Healthcare & Medical 29, recorded here for the first time (last week null); HealthBench Professional 53.2% (Max)", src=KIMI),
 R(model="Kimi K3.1 Pro", id="kimi-k3.1-pro", licence="open weights, Kimi K3.1-Pro License", price={"in": 2, "out": 10, "cached": 0.20}, aa=46, med=52, verified=True,
   note="unchanged, from the price page's embedded script data; 5-minute cache write 2, 1-hour 4; highspeed variant 4/20/0.20; batch at 60%; AA 46, still the highest-ranked open-weights model; Healthcare & Medical 52 (51.6); no Kimi platform changelog entry since October", src=KIMI),
 R(model="Claude Sonnet 5.5", id="claude-sonnet-5-5", licence="closed", price={"in": 2, "out": 10, "cached": 0.10}, aa=55, med=54, verified=True,
   note="unchanged; 5-minute cache write 2.50, 1-hour 4; AA 55; Healthcare & Medical 54 (54.2); HealthBench Professional 63.0%, still fourth", src=ANTH),
 R(model="GPT-6.1 Sol", id="gpt-6.1-sol", licence="closed", price={"in": 2, "out": 10, "cached": 0.10}, aa=55, med=52, verified=True,
   note="unchanged; the page still prints 'GPT-5.6 Sol's promotional pricing is available until November 30, 2026' and now also lists gpt-5.6-sol at 4/20/0.40 and gpt-6-sol at 2/10/0.20 in the all-models table; AA marks GPT-6.1 Sol deprecated (released 29 Sep) and hides it from the default leaderboard, 55 and 52 (52.0) read from the model page; HealthBench Professional 65.1%, third; GPT-6.2 Sol at the same price scores 57", src=OPENAI),
 R(model="GPT-6.2 Sol", id="gpt-6.2-sol", licence="closed", price={"in": 2, "out": 10, "cached": 0.10}, aa=57, med=53, verified=True,
   note="new row, released 17 Nov (API changelog); 30m cache write 2.50, 12h 5; long context 4/15/0.20; Batch 1/5/0.05; Fast 4/20/0.20; Ultrafast 6/30/0.30 through 28 Feb 2027 then 12/60/0.60; background windows 30%/40% below Standard; AA 57 at max (xhigh 56, high 55, medium 53, low 41); Healthcare & Medical 53 (53.3); no HealthBench Professional score yet; same list price as GPT-6.1 Sol", src=OPENAI),
 R(model="Gemini 4 Argon", id="gemini-4-argon", licence="closed", price={"in": 2, "out": 10, "cached": 0.10}, aa=50, med=51, verified=True,
   note="unchanged; 2/10/0.10 through 30 Nov 2026, 4/20/0.20 from 1 Dec ($260.00, $138.40); Batch 1/5/0.05; Priority 3.60/18/0.18; a Contributor tier at 1/5/0.05 is an invite-only private preview; implicit caching only; AA 50 (high; Medium evaluated 13 Nov at 48); Healthcare & Medical 51 (51.3) from the model page, not among the 28 default models on the index page; HealthBench Professional 55.1%", src=GOOG),
 R(model="Qwen4 Max", id="qwen4-max", licence="closed (AA: not open weights)", price={"in": 1.50, "out": 4.50, "cached": None}, aa=43, med=48, verified=True,
   note="new row; Alibaba Cloud Model Studio page (last updated 18 Nov) prints 1.5/4.5 for the Singapore (International) deployment with a 1M-token free quota for 90 days and leaves the 'Cache unit price' cell blank, so no cached cost; Global deployments (Virginia, Frankfurt, Tokyo, Hong Kong) 1.413/4.24; batch file 0.707/2.12; AA evaluated it 15 Nov (release date 16 Nov): Intelligence Index 43, Healthcare & Medical 48 (48.2); not on HealthBench Professional", src=ALI),
 R(model="Gemini 4 Hydrogen", id="gemini-4-hydrogen", licence="closed", price={"in": 1.50, "out": 7.50, "cached": 0.075}, aa=54, med=53, verified=True,
   note="unchanged; no scheduled change printed; Batch and Flex 0.75/3.75/0.0375; Priority 2.70/13.50/0.135; now in the Gemini API changelog (GA 12 Nov, free tier, default model for the Antigravity agent); AA 54 (xhigh); Healthcare & Medical 53 (53.3) read for the first time", src=GOOG),
 R(model="Grok 4.7", id="grok-4.7", licence="closed", price={"in": 2, "out": 6, "cached": 0.50}, aa=35, med=47, verified=True,
   note="unchanged; requests of 200k tokens or more pay 4/12/1.00; batch 20% off; priority 2x; US-only processing 1.1x; grok-4.3 at 1.25/2.50/0.20 still has no release note (release notes last updated 13 Nov, newest entry 2 Nov) and no AA score, so it is not a row; AA 35 (xhigh); Healthcare & Medical 47 (46.6); HealthBench Professional 55.8%", src=XAI),
 R(model="GPT-6.1 Terra", id="gpt-6.1-terra", licence="closed", price={"in": 1, "out": 5, "cached": 0.05}, aa=51, med=45, verified=True,
   note="unchanged; 30m cache write 1.25, 12h 2.50; Fast 2/10/0.10; Flex 0.50/2.50/0.025; background windows 30%/40% below Standard from 17 Nov; AA 51; Healthcare & Medical 45 (44.7)", src=OPENAI),
 R(model="Mistral Large 4", id="mistral-large-4", licence="open weights, Mistral Open Weight License v26.10", price={"in": 0.70, "out": 2.10, "cached": 0.07}, aa=26, med=37, verified=True,
   note="unchanged on the docs model page (GA 5 Nov); mistral.ai/pricing still has no per-model table and its FAQ example says 'Mistral Large costs $0.5 /M tokens in and $1.5 /M tokens out', which does not match the Large 4 page, so the docs page stays the source; AA 26 (high); Healthcare & Medical 37 (36.7); no Mistral news since 5 Nov", src="https://docs.mistral.ai/models/mistral-large-4-0"),
 R(model="Gemini 3.8 Flash", id="gemini-3.8-flash", licence="closed", price={"in": 0.75, "out": 3.75, "cached": 0.075}, aa=31, med=38, verified=True,
   note="unchanged; 0.75/3.75/0.075 through 31 Dec 2026; 1.50/7.50/0.15 from 1 Jan 2027; cache storage $0.50 per 1M tokens per hour through 31 Dec, $1.00 from 1 Jan; AA now marks the model deprecated (benchmarked every 18 hours), 31 and 38 (38.3, high) read from the model page; HealthBench Professional 51.7%", src=GOOG),
 R(model="DeepSeek V4.1 Flash", id="deepseek-flash", licence="open, MIT", price={"in": 0.30, "out": 1.20, "cached": 0.006}, aa=33, med=41, verified=True,
   note="unchanged, peak rate; off-peak 0.15/0.60/0.003 ($9.00); from 12:00 on 18 Nov (Beijing time) server-side search and web-fetch tool calls are no longer billed per call, their results are billed as model tokens; 13 Nov full-suite app API release (search, files, URL reading, safety, ASR, TTS); AA 33 (max); Healthcare & Medical 41 (41.3); HealthBench Professional 50.7% (older 'V4.1 Flash (Max)' entry)", src="https://api-docs.deepseek.com/quick_start/pricing/"),
 R(model="gpt-oss-120b on Nebius", id="gpt-oss-120b", licence="open, Apache 2.0", price={"in": 0.15, "out": 0.60, "cached": 0.10}, aa=4, med=6, verified=False,
   note="UNVERIFIED: nebius.com/prices-ai-studio now returns 404, tokenfactory.nebius.com (model catalogue, /organization/prices, home) returns 403 from Cloudflare, docs.tokenfactory.nebius.com has no price page and the models API needs a token, so 0.15/0.60/0.10 is carried from last week; AA's provider page lists Nebius (Base) at 0.15/0.60 with no cache price, a third-party reading; gpt-oss-120b is on neither the November nor the December Token Factory deprecation list (the 9 Nov notice is still in the future tense); AA 4 (high); Healthcare & Medical 6 (5.8, high) from the model page's embedded data, recorded for the first time", src="https://tokenfactory.nebius.com/model-catalog.md"),
 R(model="Claude Haiku 5.5", id="claude-haiku-5-5", licence="closed", price={"in": 0.10, "out": 0.50, "cached": 0.01}, aa=36, med=37, verified=True,
   note="unchanged; 5-minute cache write 0.125, 1-hour 0.20; prompts over 100,000 tokens pay 0.50/2.50/0.05; AA 36 (max); Healthcare & Medical 37 (37.5); HealthBench Professional 58.4%", src=ANTH),
 R(model="GPT-6 Luna", id="gpt-6-luna", licence="closed", price={"in": 0.10, "out": 0.50, "cached": 0.01}, aa=28, med=35, verified=True,
   note="unchanged; 30m cache write 0.125, 12h 0.25; long context 0.20/0.75/0.02; Flex 0.05/0.25/0.005; background windows 30%/40% below Standard from 17 Nov; AA 28 (max); Healthcare & Medical 35 (34.8); HealthBench Professional 61.9% at the lowest cost per task on that benchmark", src=OPENAI),
]

if __name__ == "__main__":
    out = []
    for r in ROWS:
        c1, c2 = cost(r["price"])
        out.append({**r, "cost_10k_docs_no_cache": c1, "cost_10k_docs_80pct_cached": c2})
    out.sort(key=lambda r: r["cost_10k_docs_no_cache"])
    doc = {"issue": 12, "week_ending": "2026-11-20", "prices_read": "2026-11-20",
           "workload": "10,000 docs x (4,000 in + 500 out) tokens",
           "aa_index": "v5.0.1 (since 3 Nov 2026; no methodology entry 13 to 20 Nov; every AA page read today prints v5.0.1; nine evaluations: AA-Briefcase v1.1 15%, AutomationBench-AA 5%, GDP.pdf 5%, FrontierCode 2.0 15%, Terminal-Bench 4.0 10%, Terminal-Bench-Science 0.1 15%, CritPt v2 Hard 10%, AA-Omniscience v1.1 15%, HLE-Diamond 10%), read 20 Nov 2026; not comparable with v4.3.2",
           "med_index": "Healthcare & Medical Index read 20 Nov 2026 from artificialanalysis.ai/indexes/healthcare-and-medical (AA-Omniscience v1.1 Health Accuracy 25%, AA-Briefcase v1.1 25%, MLCR-AA 15%, AutomationBench-AA Support and Operations 15%, AA-Omniscience v1.1 Health Non-Hallucination 10%, HLE-Diamond 10%; 28 of 122 models in the default view) and, for models outside that default view, from the model page's embedded data; no index version printed; HealthBench Professional is not a component",
           "models": out}
    json.dump(doc, open("models.json", "w"), indent=1)
    print(f"{'model':28} {'in/out/cached':>20} {'AA':>4} {'med':>4} {'no cache':>10} {'80% cached':>11}  verified")
    for r in out:
        p = r["price"]
        cached = "n/a" if p["cached"] is None else f"{p['cached']:g}"
        c2 = "n/a" if r["cost_10k_docs_80pct_cached"] is None else f"${r['cost_10k_docs_80pct_cached']:.2f}"
        med = "-" if r["med"] is None else str(r["med"])
        aa = "-" if r["aa"] is None else str(r["aa"])
        print(f"{r['model']:28} {p['in']:g}/{p['out']:g}/{cached:>6} {aa:>4} {med:>4} "
              f"${r['cost_10k_docs_no_cache']:>9.2f} {c2:>11}  {r['verified']}")
