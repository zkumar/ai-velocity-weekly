"""Builds models.json for AI Velocity Weekly 15 (prices and scores read 11 December 2026).

Workload: 10,000 documents at 4,000 input and 500 output tokens.
  cost_no_cache = 40 * in + 5 * out                 (USD; prices are $ per million tokens)
  cost_cached   = 8 * in + 32 * cached + 5 * out    (80% of input served from cache)
Cache-write fees excluded. Same fields as issue 14's models.json, with "this_week" per row and
"read_on" at the top level. "aa" is the Artificial Analysis Intelligence Index (now v5.0.2),
best listed variant, from artificialanalysis.ai/leaderboards/models or, for releases AA marks
deprecated and hides from the default views, from the model page's embedded data. "med" is the
Healthcare & Medical Index from the index page's 30 default models or the model page.
"""
import json, os

def cost(p):
    c1 = round(40 * p["in"] + 5 * p["out"], 2)
    c2 = round(8 * p["in"] + 32 * p["cached"] + 5 * p["out"], 2) if p["cached"] is not None else None
    return c1, c2

R = lambda **k: k
OPENAI = "https://developers.openai.com/api/docs/pricing"
ANTH = "https://platform.claude.com/docs/en/about-claude/pricing"
GOOG = "https://aistudio.google.com/docs/pricing"
KIMI = "https://platform.kimi.ai/docs/pricing/chat"
XAI = "https://docs.grok.com/developers/pricing"
ALI = "https://www.alibabacloud.com/help/en/model-studio/qwen4-max"
DS = "https://api-docs.deepseek.com/quick_start/pricing/"
MIS = "https://docs.mistral.ai/models/mistral-large-4-0"
NEB = "https://tokenfactory.nebius.com/model-catalog.md"

ROWS = [
 R(model="Claude Haiku 5.5", id="claude-haiku-5-5", licence="closed", price={"in": 0.10, "out": 0.50, "cached": 0.01}, aa=37, med=37, verified=True, src=ANTH,
   note="unchanged; 5-minute cache write 0.125, 1-hour 0.20; prompts over 100,000 tokens pay 0.50/2.50/0.05; AA 37 (max, 36.54, up from 36 under v5.0.2); Healthcare & Medical 37 (37.50); HealthBench Professional 58.4%",
   this_week="price unchanged 0.10/0.50/0.01; 9 Dec: async tools on the Messages API, a tool_result may now carry status running; retirement not sooner than 7 Oct 2027; AA 37 and Med 37 unchanged; HealthBench Professional 58.4% unchanged"),
 R(model="GPT-6 Luna", id="gpt-6-luna", licence="closed", price={"in": 0.10, "out": 0.50, "cached": 0.01}, aa=28, med=35, verified=True, src=OPENAI,
   note="unchanged; 30m cache write 0.125, 12h 0.25; long context 0.20/0.75/0.02; Flex 0.05/0.25/0.005, and the page now says Flex 'remains available on the models listed here as we wind down the beta', with no retirement date yet; background windows 30%/40% below Standard; AA 28 (max, 27.86); Healthcare & Medical 35 (34.82); HealthBench Professional 61.9%",
   this_week="price unchanged; Flex wind-down footnote still printed; API changelog 2 to 6 Dec is SDKs, health alerts and the org Admin API, no model; AA 28 and Med 35 unchanged; still the cheapest HealthBench Professional run on AA's page ($0.0041)"),
 R(model="gpt-oss-120b on Nebius", id="gpt-oss-120b", licence="open, Apache 2.0", price={"in": 0.15, "out": 0.60, "cached": 0.10}, aa=4, med=6, verified=False, src=NEB,
   note="UNVERIFIED for a fourth week: tokenfactory.nebius.com returns 403 from Cloudflare, nebius.com/prices-ai-studio and /pricing 404, nebius.com/prices (200) prints no figure without a browser, docs.tokenfactory.nebius.com has no price page, api.tokenfactory.nebius.com/v1/models 401; 0.15/0.60/0.10 is carried; AA's providers page lists Nebius (Base) at 0.15/0.60 with no cache-hit price; not on the Token Factory 24 Dec deprecation list; AA 4 (High, 3.82); Healthcare & Medical 6 (5.79)",
   this_week="UNVERIFIED for a fifth week: tokenfactory.nebius.com 403, nebius.com/prices-ai-studio and /pricing 404, nebius.com/prices renders no figures without a browser, api 401; docs.tokenfactory.nebius.com now carries a December 2026 deprecation notice removing seven Serverless models on 21 December (last week's row said 24 Dec; the notice read today says 21), gpt-oss-120b not on it; AA's model page prints 0.15/0.60 with a 0.15 cache hit, so the carried 0.10 still has no live source; AA 4 and Med 6 unchanged"),
 R(model="DeepSeek V4.1 Flash", id="deepseek-flash", licence="open, MIT", price={"in": 0.30, "out": 1.20, "cached": 0.006}, aa=32, med=41, verified=True, src=DS,
   note="unchanged, peak rate; off-peak 0.15/0.60/0.003 ($9.00); peak hours 01:00-04:00 and 06:00-10:00 UTC weekdays; server-side search/fetch results billed as model tokens since 18 Nov; no DeepSeek news since 13 Nov (api-docs.deepseek.com/news/ itself returns 404, newest item news261113); AA 32 (max, 32.40, down from 33 under v5.0.2); Healthcare & Medical 41 (41.32); HealthBench Professional 50.7% (older 'V4.1 Flash (Max)' entry)",
   this_week="price unchanged, peak rate; change log still ends 13 Nov; AA 32 and Med 41 unchanged"),
 R(model="Mistral Large 4", id="mistral-large-4", licence="open weights, Mistral Ecosystem Open Weight License (v26.10)", price={"in": 0.70, "out": 2.10, "cached": 0.07}, aa=26, med=37, verified=True, src=MIS,
   note="unchanged on the docs model page (GA, 1,050B total / 52B active, 1M context); the licence cell now reads 'Mistral Ecosystem Open Weight License'; Mistral release notes newest entry is 30 Oct 2026 (managed search index), nothing dated 20-27 Nov; AA 26 (High, 26.12); Healthcare & Medical 37 (36.70)",
   this_week="price unchanged; changelog newest entries still 3 Dec; the catalogue now lists Z.ai GLM-5.4 as a third-party model, not a Mistral release; AA 26 and Med 37 unchanged"),
 R(model="Gemini 3.8 Flash", id="gemini-3.8-flash", licence="closed", price={"in": 0.75, "out": 3.75, "cached": 0.075}, aa=31, med=38, verified=True, src=GOOG,
   note="unchanged; 0.75/3.75/0.075 through 31 Dec 2026; 1.50/7.50/0.15 from 1 Jan 2027 ($97.50, $51.90); cache storage $0.50 per 1M tokens per hour through 31 Dec, $1.00 from 1 Jan; Batch and Flex 0.375/1.875/0.0375; AA marks it deprecated to gemini-4-hydrogen, scores from the model page: 31 (High, 30.70) and 38 (38.34 Medium, 38.26 High); HealthBench Professional 51.7%",
   this_week="price unchanged; the 1 Jan 2027 doubling to 1.50/7.50/0.15 ($97.50 / $51.90) is now three weeks out; deprecations page: gemini-3.7-flash now routes to gemini-3.8-flash; AA 31 and Med 38 unchanged"),
 R(model="GPT-6.1 Terra", id="gpt-6.1-terra", licence="closed", price={"in": 1, "out": 5, "cached": 0.05}, aa=51, med=45, verified=True, src=OPENAI,
   note="unchanged; 30m cache write 1.25, 12h 2.50; Fast 2/10/0.10; Flex 0.50/2.50/0.025 (beta winding down); background windows 30%/40% below Standard; AA 51 (max, 51.39); Healthcare & Medical 45 (44.72); not on HealthBench Professional",
   this_week="price unchanged; AA 51 and Med 45 unchanged; still no HealthBench Professional score"),
 R(model="Qwen4 Max", id="qwen4-max", licence="closed (AA: not open weights)", price={"in": 1.50, "out": 4.50, "cached": None}, aa=43, med=48, verified=True, src=ALI,
   note="unchanged; Model Studio page now 'Last Updated: Nov 25, 2026' and adds that qwen4-max-preview is retired, routed to qwen4-max at the standard rate with the preview discount withdrawn; Singapore (International) 1.5/4.5 with a 1M-token free quota for 90 days, 'Cache unit price' cell still blank, so no cached cost; Global deployments (Beijing, Hong Kong, Virginia, Frankfurt, Tokyo) 1.413/4.24; Batch File 0.707/2.12, Batch Chat 'limited-time 50% off'; AA's leaderboard shows a 0.075 cache-hit price, a third-party figure not on the vendor page; AA 43 (42.79); Healthcare & Medical 48 (48.23)",
   this_week="price unchanged; page 'Last Updated: Dec 11, 2026' with the same rows; cache cell still blank; AA 43 and Med 48 unchanged"),
 R(model="Gemini 4 Hydrogen", id="gemini-4-hydrogen", licence="closed", price={"in": 1.50, "out": 7.50, "cached": 0.075}, aa=54, med=53, verified=True, src=GOOG,
   note="unchanged; no scheduled change printed; free tier; Batch and Flex 0.75/3.75/0.0375; Priority 2.70/13.50/0.135; implicit caching only; AA 54 (Xhigh, 54.07); Healthcare & Medical 53 (53.34)",
   this_week="price unchanged; 4 Dec: Gemini 4 models can keep evicted implicit-cache prefixes in encrypted durable storage for up to 12 hours at no storage fee, ZDR projects excepted; a Contributor-tier tab at 0.75/3.75/0.0375 is printed; AA 54 and Med 53 unchanged"),
 R(model="Grok 4.7", id="grok-4.7", licence="closed", price={"in": 2, "out": 6, "cached": 0.50}, aa=35, med=47, verified=True, src=XAI,
   note="unchanged; requests of 200k tokens or more pay 4/12/1.00; batch 20% off; priority 2x; US regional endpoint 1.1x; the page now carries a 'Grok 4.7 Fast' section at 2x standard (4/1.00/12), available only in Cursor and Grok Build, not on the public API; grok-4.3 at 1.25/2.50/0.20 still has no release note and no AA score; release notes last updated 24 Nov, newest entry 19 Nov (grok-build-0.1 end of life); AA 35 (Xhigh, 35.37); Healthcare & Medical 47 (46.60); HealthBench Professional 55.8%",
   this_week="price unchanged; pricing and release-notes pages re-stamped 'Last updated December 8, 2026' with the newest entry still 19 Nov; grok-4.3 now shows a 1M context cell, still no release note or AA score; AA 35 and Med 47 unchanged"),
 R(model="Gemini 4 Carbon", id="gemini-4-carbon", licence="closed", price={"in": 4, "out": 20, "cached": 0.20}, aa=60, med=57, verified=True, src=GOOG,
   note="4/20/0.20 from 1 Dec 2026, the doubling the page announced; Standard '$4.00' / '$20.00' / '$0.20, implicit caching only' with no dated clause; Batch and Flex 2/10/0.10; Priority 7.20/36/0.36; routing target for gemini-4-argon from 15 Dec; AA 60 (High, 60.13), fourth; Healthcare & Medical 57 (56.79), fifth; no HealthBench Professional score",
   this_week="price unchanged at the 1 Dec doubled rate 4/20/0.20; routing target for gemini-4-argon from 15 Dec; 4 Dec durable implicit caching applies; AA 60 and Med 57 unchanged"),
 R(model="Kimi K3.1 Pro", id="kimi-k3.1-pro", licence="open weights, Kimi K3.1-Pro License", price={"in": 2, "out": 10, "cached": 0.20}, aa=47, med=52, verified=True, src=KIMI,
   note="unchanged, from the price page's embedded script data; 5-minute cache write 2, 1-hour 4; highspeed variant 4/20/0.20 (writes 4/8); batch at 60% of list; the platform changelog now has a November 2026 entry (privacy policy update, no day given), nothing on models or prices; AA 47 (46.55, up from 46 under v5.0.2), still the highest-ranked open-weights model; Healthcare & Medical 52 (51.62)",
   this_week="price unchanged; still AA's highest-ranked open-weights model at 47 of 137; AA 47 and Med 52 unchanged"),
 R(model="Claude Sonnet 5.5", id="claude-sonnet-5-5", licence="closed", price={"in": 2, "out": 10, "cached": 0.10}, aa=55, med=54, verified=True, src=ANTH,
   note="unchanged; 5-minute cache write 2.50, 1-hour 4; AA 55 (max, 54.73), seventh; Healthcare & Medical 54 (54.22), sixth; HealthBench Professional 63.0%, still fourth",
   this_week="price unchanged; 9 Dec async tools; retirement not sooner than 28 Sep 2027; AA 55 and Med 54 unchanged"),
 R(model="GPT-6.1 Sol", id="gpt-6.1-sol", licence="closed", price={"in": 2, "out": 10, "cached": 0.10}, aa=55, med=52, verified=True, src=OPENAI,
   note="unchanged; the page still prints 'GPT-5.6 Sol's promotional pricing is available until November 30, 2026' and lists gpt-5.6-sol at 4/20/0.40 and gpt-6-sol at 2/10/0.20 in the all-models data; AA marks GPT-6.1 Sol deprecated to gpt-6-2-sol, scores from the model page: 55 (max, 54.66) and 52 (52.03); HealthBench Professional 65.1%, third",
   this_week="price unchanged; gpt-6.1-sol-healthcare still 2/10/0.10 'at least through December 31, 2026'; AA 55 and Med 52 unchanged"),
 R(model="GPT-6.2 Sol", id="gpt-6.2-sol", licence="closed", price={"in": 2, "out": 10, "cached": 0.10}, aa=57, med=53, verified=True, src=OPENAI,
   note="unchanged (released 17 Nov); 30m cache write 2.50, 12h 5; Batch 1/5/0.05; Fast 4/20/0.20; Ultrafast 6/30/0.30 through 28 Feb 2027 then 12/60/0.60; background windows 30%/40% below Standard; 24 Nov: gpt-6.2-sol-healthcare configuration for the Responses API at the same 2/10/0.10 (Fast 4/20/0.20), promotional 'at least through December 31, 2026'; AA 57 (max, 57.26; xhigh 55.63, high 54.84, medium 52.43, low 40.55); Healthcare & Medical 53 (53.29); no HealthBench Professional score yet",
   this_week="price unchanged; Ultrafast 6/30/0.30 through 28 Feb 2027 then 12/60/0.60; gpt-6.2-sol-healthcare 2/10/0.10 'at least through December 31, 2026'; AA 57 and Med 53 unchanged"),
 R(model="Gemini 4 Argon", id="gemini-4-argon", licence="closed", price={"in": 4, "out": 20, "cached": 0.20}, aa=51, med=51, verified=True, src=GOOG,
   note="4/20/0.20 from 1 Dec 2026 and deprecated the same day: 'Effective December 15, 2026, it will no longer be available to select in Google AI Studio. API requests to gemini-4-argon will automatically route to Gemini 4 Carbon (gemini-4-carbon) at Gemini 4 Carbon rates'; Batch and Flex 2/10/0.10; Priority 7.20/36/0.36; Contributor tier 2/10/0.10 'does not transfer automatically through the redirect'; AA 51 (High, 50.51); Healthcare & Medical 51 (51.28); HealthBench Professional 55.1%",
   this_week="price unchanged; the 15 Dec redirect to gemini-4-carbon 'at Gemini 4 Carbon rates' is four days after this issue, Contributor tier does not transfer; AA 51 and Med 51 unchanged; last issue in the table"),
 R(model="Gemini 4 Neon", id="gemini-4-neon", licence="closed", price={"in": 3, "out": 15, "cached": 0.15}, aa=62, med=60, verified=True, src=GOOG,
   note="unchanged (GA 18 Nov); Standard 3/15/0.15 with no scheduled change printed; Batch and Flex 1.50/7.50/0.075; Priority 5.40/27/0.27; implicit caching only; not on the Free tier; AA 62 (Xhigh, 61.55, up from 61 under v5.0.2; high 59.82, medium 54.91, low 44.08), third; Healthcare & Medical 60 (60.11), second; not yet on HealthBench Professional",
   this_week="price unchanged; 4 Dec durable implicit caching applies; AA 62 and Med 60 unchanged, still third and second"),
 R(model="Kimi K3", id="kimi-k3", licence="open weights (moonshotai/Kimi-K3, 2.8T), Kimi K3 License per AA, text not read", price={"in": 3, "out": 15, "cached": 0.30}, aa=17, med=29, verified=True, src=KIMI,
   note="price unchanged, from the price page's embedded script data; 5-minute cache write 3, 1-hour 6; batch at 60% of list; AA marks Kimi K3 deprecated to kimi-k3-1-pro and keeps it off the default views; the model page's embedded data carries Kimi K3 (Low) at 17 (17.42) and Healthcare & Medical 29 (29.24), while Kimi K3 (Max) prints no index score but HealthBench Professional 53.2%",
   this_week="price unchanged; AA 17 and Med 29 unchanged (model page data, deprecated to K3.1 Pro)"),
 R(model="Claude Opus 5.5", id="claude-opus-5-5", licence="closed", price={"in": 4, "out": 20, "cached": 0.20}, aa=59, med=58, verified=True, src=ANTH,
   note="unchanged; 5-minute cache write 5, 1-hour 8; fast mode 8/40; 23 Nov release note deprecates Claude Opus 4.5 (retirement 22 Jan 2027) and recommends migrating to Opus 5.5; AA 59 (max, 59.12), fifth; Healthcare & Medical 58 (57.92), third; HealthBench Professional 59.9%",
   this_week="price unchanged; models overview now says to start with Opus 5.5 for most workloads; retirement not sooner than 22 Sep 2027; AA 59 and Med 58 unchanged"),
 R(model="Claude Fable 5.2", id="claude-fable-5-2", licence="closed", price={"in": 8, "out": 40, "cached": 0.20}, aa=65, med=65, verified=True, src=ANTH,
   note="unchanged; 5-minute cache write 10, 1-hour 16; fast mode 16/80; AA 65 (max, 64.77; xhigh 62.22, high 61.87, medium 56.32, low 53.89), still first; first on Healthcare & Medical at 65 (65.42) and on HealthBench Professional at 67.7% (max); requires 30-day retention; Mythos 5.2 at the same price for verified organisations; 23 Nov: Enterprise Frontier Safeguards (zero data retention with Sealed Safety Data in the customer's bucket) launched in beta for 'Claude's most capable models'",
   this_week="price unchanged; 9 Dec async tools and Managed Agents permission policies; retirement not sooner than 9 Nov 2027; AA 65 and Med 65 unchanged, still first on both and on HealthBench Professional (68.1% xhigh)"),
 R(model="GPT-6.2 Astra", id="gpt-6.2-astra", licence="closed", price={"in": 8, "out": 40, "cached": 0.40}, aa=62, med=57, verified=True, src=OPENAI,
   note="unchanged (released 17 Nov); 30m cache write 10, 12h 20; Batch 4/20/0.20; Fast 16/80/0.80; Ultrafast 24/120/1.20 through 28 Feb 2027 then 48/240/2.40; background windows 30%/40% below Standard; 24 Nov: gpt-6.2-astra-healthcare and gpt-6.2-astra-law configurations at the same 8/40/0.40 (healthcare Fast 16/80/0.80), promotional 'at least through December 31, 2026'; AA 62 (max, 62.19; xhigh 61.76, high 60.29, medium 57.05, low 45.65), second; Healthcare & Medical 57 (57.01), fourth; no HealthBench Professional score yet",
   this_week="price unchanged; Ultrafast 24/120/1.20 through 28 Feb 2027 then 48/240/2.40; healthcare and law configurations 8/40/0.40 'at least through December 31, 2026'; AA 62 and Med 57 unchanged"),
 R(model="Claude Fable 5.1", id="claude-fable-5-1", licence="closed", price={"in": 10, "out": 50, "cached": 0.25}, aa=50, med=51, verified=True, src=ANTH,
   note="unchanged, still under Additional models; 5-minute cache write 12.50, 1-hour 20; AA marks it deprecated to claude-fable-5-2; the model page's best variant is now Xhigh at 50.04 (Max 49.28, last week's Max read 49.16), so 50 under the best-variant rule; Healthcare & Medical 51 (51.17, Max); HealthBench Professional 57.8%",
   this_week="price unchanged under Additional models; AA 50 and Med 51 unchanged; still marked deprecated on AA"),
 R(model="GPT-6 Astra", id="gpt-6-astra", licence="closed", price={"in": 10, "out": 50, "cached": 1.00}, aa=57, med=54, verified=True, src=OPENAI,
   note="unchanged; 30m cache write 12.50, 12h 25; Batch and Flex 5/25/0.50; Fast 20/100/2.00 and Ultrafast 60/300/6.00 still printed; gpt-6-astra-healthcare and -law configurations added 24 Nov at 10/50/1.00; AA marks it deprecated to gpt-6-2-astra, scores from the model page: 57 (max, 56.85) and 54 (53.73); HealthBench Professional 66.0%, still second",
   this_week="price unchanged; healthcare and law configurations 10/50/1.00 'at least through December 31, 2026'; AA 57 and Med 54 unchanged"),
]

if __name__ == "__main__":
    out = []
    for r in ROWS:
        c1, c2 = cost(r["price"])
        out.append({**r, "cost_10k_docs_no_cache": c1, "cost_10k_docs_80pct_cached": c2})
    out.sort(key=lambda r: r["cost_10k_docs_no_cache"])
    doc = {"issue": 15, "week_ending": "2026-12-11", "prices_read": "2026-12-11", "read_on": "2026-12-11",
           "workload": "10,000 docs x (4,000 in + 500 out) tokens",
           "aa_index": "v5.0.2 (printed on every AA page read 11 Dec 2026: methodology, leaderboard, Healthcare & Medical index, HealthBench Professional and all 23 model pages); unchanged from 4 Dec; version history still ends at 'Version 5.0.2, November 2026 to current'; leaderboard now 137 models ranked, 56 open weights",
           "med_index": "Healthcare & Medical Index read 11 Dec 2026 from artificialanalysis.ai/indexes/healthcare-and-medical (AA-Omniscience v1.1 Health Accuracy 25%, AA-Briefcase v1.1 25%, MLCR-AA 15%, AutomationBench Support & Ops 15%, Health Non-Hallucination 10%, HLE-Diamond 10%); default view 30 of 132 models (was 28 of 126); no score changed to two decimals",
           "models": out}
    json.dump(doc, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models.json"), "w"), indent=1)
    print(f"{'model':28} {'in/out/cached':>20} {'AA':>4} {'med':>4} {'no cache':>10} {'80% cached':>11}  verified")
    for r in out:
        p = r["price"]
        cached = "n/a" if p["cached"] is None else f"{p['cached']:g}"
        c2 = "n/a" if r["cost_10k_docs_80pct_cached"] is None else f"${r['cost_10k_docs_80pct_cached']:.2f}"
        print(f"{r['model']:28} {p['in']:g}/{p['out']:g}/{cached:>6} {r['aa']:>4} {r['med']:>4} "
              f"${r['cost_10k_docs_no_cache']:>9.2f} {c2:>11}  {r['verified']}")
