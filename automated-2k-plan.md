# The $2K/Month Automated Income Plan

*Fully AI-run, zero-to-low capital, built while working a day job. 6-month target.*

---

## Reality Check (Non-Negotiable)

"Fully run by AI with zero human input" is marketing fiction at $2K/month in 6 months with zero capital. What IS realistic: **30–60 minutes per day of human oversight** (QA, niche judgment, fixing broken scripts, replying to the occasional email) with the other ~23 hours handled by your PC. If you accept that, you can win. If you expect to click "start" and ignore it for 6 months, you'll fail.

Budget zero to start, but you'll need to reinvest **~$50–150 between months 2–4** (domain, cheap VPS or Cloudflare, a few API credits). If that's a dealbreaker, the whole thing breaks.

---

## 1. The Model: Programmatic SEO Affiliate Site + Automated Digital Product Funnel

**What it is:** A content site with 500–2,000 AI-generated long-tail comparison/review pages in a buyer-intent niche, monetized by affiliate commissions + a $19–29 digital product that converts your traffic.

**Why this fits your constraints:**

- No calls, no clients, no DMs, no real-time sales
- Scales while you sleep, works while you're at your job
- Revenue compounds with traffic instead of requiring more of your hours
- Google/Bing send you free buyers on autopilot once ranked

**Why NOT the alternatives:**

- **Faceless YouTube/TikTok:** algorithm-dependent, saturated with AI slop, unreliable timeline
- **Cold-email SaaS:** requires calls to close, you can't take them
- **Micro-SaaS:** distribution is a full-time job itself
- **Dropshipping:** needs ad budget

**Revenue math to $2K/month:**

- Average affiliate commission in B2B SaaS niches: $30–150/conversion
- Target conversion rate: 1–2% of qualified visitors
- $19 digital product upsell at 0.5–1% conversion on all visitors
- You need **~8,000–15,000 monthly organic visitors** to clear $2K
- In long-tail low-competition niches, 500 well-built pages can produce this by month 5–6

---

## 2. Niche Selection (Do This in 48 Hours — It's 80% of Your Outcome)

**Criteria — all four must be true:**

1. B2B or "prosumer" buyer (businesses spend faster than consumers)
2. Affiliate program pays **$30+ per conversion** (check PartnerStack, Impact, Rewardful, direct programs)
3. Long-tail keyword volume exists (use free Google Keyword Planner + AnswerThePublic free tier)
4. Current search results are thin / Reddit threads / old blog spam — not Forbes and G2 dominating

**Niches that currently fit (pick ONE):**

- "Best [software category] for [specific profession]" — e.g., "best CRM for real estate investors," "best scheduling software for dog groomers"
- "[Tool A] vs [Tool B]" comparison sites in a vertical
- "How to [specific workflow] with [tool]" tutorial sites
- Coupon/deals sites for niche SaaS categories

**Validation test (day 2):** Find 5 long-tail keywords in your niche. Search them. If top 3 results are Reddit, Quora, a 2019 blog, and a thin affiliate site — you have a shot. If it's G2, Capterra, Forbes — pick another niche.

---

## 3. The Stack (All Free / Free-Tier / Minimal Cost)

**Content generation:**

- Claude Haiku 4.5 via API (~$0.25 per 1,000 pages of content — cheapest serious model)
- OR Gemini Flash free tier (very generous)
- OR Groq free tier (Llama 3.3 70B — free and fast)

**Data sources for pages:**

- Product Hunt API (free)
- GitHub trending (free)
- Official vendor APIs for pricing/features where available
- Wikipedia API + Wikidata (free structured data)
- Your own structured data in Google Sheets → CSV

**Site infrastructure:**

- Astro or Next.js static site (free, SEO-perfect)
- Hosted on Cloudflare Pages or Vercel (free tier handles millions of pageviews)
- Domain: Namecheap ~$10/year (month 1 spend)
- Analytics: Google Search Console + Plausible free tier or Umami self-hosted

**Monetization:**

- Affiliate networks: Impact, PartnerStack, Rewardful, ShareASale, Amazon Associates (all free to join)
- Direct affiliate programs via vendor websites
- Digital product: Gumroad free tier or Lemon Squeezy (5% fee, no monthly cost)
- Email capture: ConvertKit free up to 10K subs

**Automation:**

- Python on your 24/7 PC for content generation pipelines
- n8n self-hosted (free) for orchestration
- GitHub Actions (free 2,000 min/month) to rebuild site on content changes
- Cloudflare Workers free tier for serverless tasks

**AI product (the upsell):**

- $19 Notion template OR AI prompt pack OR scripted tool in your niche
- Built once with Claude, sold forever

---

## 4. Automation Architecture — What Your PC Runs 24/7

Five scripts. Build once, they run forever. All trigger via Windows Task Scheduler or cron.

**Script 1 — Keyword Harvester** (runs weekly, Sun 2 AM)

- Pulls new long-tail keywords from Google Autocomplete, People Also Ask scraping, Reddit post titles in your niche subreddits, AnswerThePublic
- Dedupes against your existing page inventory
- Outputs: `new_keywords_to_target.csv`

**Script 2 — Content Generator** (runs nightly, 3 AM)

- Takes 10–20 keywords from the queue
- For each: scrapes source data (vendor pricing pages, Wikipedia, review aggregators)
- Sends structured prompt to Claude Haiku / Gemini Flash: "Write a 1,200-word comparison article with specific data points, pros/cons, use cases. Include these 3 affiliate products naturally."
- AI QA pass: second LLM call rates the article for factual density and readability; scores < 7/10 get regenerated or queued for your manual review
- Outputs: markdown files in `/content/` folder

**Script 3 — Site Builder** (runs nightly after Script 2)

- Git-commits new content to your repo
- Triggers Cloudflare Pages / Vercel rebuild
- Auto-generates sitemap, submits to Google Search Console via API
- Generates social share images (Python + Pillow)

**Script 4 — Affiliate Link Health Checker** (runs weekly)

- Crawls every affiliate link on your site
- Flags broken / redirected links
- Checks if commission rates changed via affiliate network APIs
- Emails you a Monday morning report — you fix in 10 minutes

**Script 5 — Revenue Dashboard** (runs daily at 11 PM)

- Pulls: Search Console clicks, affiliate network earnings, Gumroad sales, email signups
- Writes one row to a Google Sheet
- Sends you a Telegram message: "Today: X visitors, $Y earned, Z new pages live"

**Bonus Script 6 — Programmatic Content Refresh** (monthly)

- Identifies top 20 pages by traffic
- Re-runs them through AI to update pricing, features, year references
- Keeps content "fresh" — Google rewards this heavily

---

## 5. 30-Day Setup Schedule (Evenings + Weekends)

You're doing this around a job, so budget ~2 hours/weeknight, 6 hours/weekend day = **~22 hours/week**.

### Week 1 — Niche + Foundation (22 hours)

- **Nights 1–2:** Niche research and validation. Lock it in.
- **Nights 3–4:** Set up domain, Astro starter, Cloudflare Pages deploy. Hello-world site live.
- **Weekend:** Write 3 pages manually yourself. These are your quality bar for AI — feed them to the LLM as examples.

### Week 2 — Content Pipeline (22 hours)

- **Nights 1–3:** Build Script 2 (content generator). Test on 10 articles. Hand-QA all 10. Refine prompts until output is actually good.
- **Nights 4–5:** Build Script 3 (site builder + deploy pipeline).
- **Weekend:** Apply to affiliate programs. Set up Google Search Console, submit sitemap.

### Week 3 — Scale + Monetize (22 hours)

- **Nights 1–2:** Build Script 1 (keyword harvester). Feed 200 keywords into pipeline.
- **Nights 3–4:** Build Script 4 (link health) and digital product. Product = a $19 Notion template or prompt pack solving a specific problem in your niche.
- **Weekend:** Let content generator run hard — target 100 pages live by end of weekend.

### Week 4 — Polish + Promote (22 hours)

- **Nights 1–2:** Build Script 5 (dashboard) and Script 6 (refresh).
- **Nights 3–4:** Add email capture with a lead magnet. Set up a 5-email welcome sequence (ConvertKit free).
- **Weekend:** Manual distribution — post 3 best pages to relevant subreddits (follow rules religiously), 10 Pinterest pins, 5 Quora answers. This is your only "manual marketing." Do it once, done.
- **End of month:** 200–400 pages indexed, machinery running nightly.

---

## 6. Maintenance Mode (Day 31 Onward — 30 min/day)

- **Morning (10 min with coffee):** Read Telegram dashboard ping. Skim the 1–2 pages that went live overnight. If any are garbage, delete and tighten the prompt.
- **Lunch break (10 min):** Check Search Console for new ranking keywords. Add winning patterns back into the generator prompt.
- **Evening (10 min):** Reply to any email signups, check affiliate dashboards. Done.

---

## 7. KPIs + Realistic Timeline

**Daily (dashboard auto-tracks):**

- Pages live, new impressions in Search Console, clicks, affiliate clicks, earnings

**Monthly milestones:**

| Month | Pages live | Organic visits/mo | Revenue | What you do |
|---|---|---|---|---|
| 1 | 200–400 | 50–500 | $0–20 | Build everything. Don't panic. |
| 2 | 500–800 | 1,000–3,000 | $30–150 | Refine content quality. Fix broken scripts. |
| 3 | 800–1,200 | 3,000–8,000 | $150–500 | First meaningful revenue. Reinvest in better tools. |
| 4 | 1,200–1,800 | 6,000–12,000 | $400–1,200 | Add digital product. Optimize top pages. |
| 5 | 1,500–2,200 | 10,000–20,000 | $900–2,000 | **Target hit or close.** |
| 6 | 1,800–2,500 | 15,000–30,000 | $1,500–3,500 | $2K consistent, buffer built. |

**Early warning signs (pivot triggers):**

- Month 2 Search Console clicks < 100/day total → niche too competitive, switch sub-niche within same vertical
- Month 3 affiliate conversion rate < 0.3% → wrong affiliate products, rotate
- Month 4 organic traffic < 3,000/mo → content quality is too low, manually rewrite top 50 pages

---

## 8. Hard Rules

1. **One niche. One site. 6 months.** Don't diversify until $2K is locked in for 3 consecutive months.
2. **Never publish AI content without automated QA + occasional human spot-checks.** Google's spam updates will nuke pure slop.
3. **Link building = none.** You're not doing manual outreach. Pick a niche where content quality alone can rank.
4. **No social media growth strategy.** SEO is the play. Don't get distracted.
5. **Reinvest first $300** into: better domain (if needed), Claude Sonnet for higher-quality content, a VPS to run scripts off your home PC (Hetzner €4/mo), email tool upgrade.
6. **Do not touch the system during work hours at your job.** Let it cook.

---

## The Honest Version

- Probability of hitting exactly $2K/month by end of month 6: **~35–45%** if you pick a good niche and execute
- Probability of hitting $500–$1,500/month: **~70%**
- Probability of hitting $0: **~20%** — almost always due to bad niche choice or abandoning too early

The leverage comes from pages compounding: pages you published in month 1 are still earning in month 12. This is a flywheel, not a job.

---

## Next Actions (Pick One to Start)

- Run a niche shortlist exercise — answer 8–10 questions, get 5 specific niches with affiliate details and keyword gap analysis
- Have the Python content generator script (Script 2) written and ready to drop on your PC
- Get the Astro starter site structure + prompts library so week 1 is plug-and-play
