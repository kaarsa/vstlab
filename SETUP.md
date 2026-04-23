# Setup Checklist

## Completed
- [x] Python pipeline (Jobs 1–6 + deals updater)
- [x] Astro v6 site with content collection routing
- [x] Keyword queue seeded (75 keywords across 10 clusters)
- [x] Affiliate products database (8 products)
- [x] Gemini 2.5 Flash API connected and tested
- [x] First article generated and building to HTML
- [x] Deals/sales cluster + current-deals page

## Operator must do (in order)

### 1. Choose a domain name (pick one, check availability at Namecheap)
- vstpick.com
- pluginpick.com
- pluginlab.com
- vstlab.com
- plugindex.com
- synthpick.com
- vstbase.com
- pluginranker.com

### 2. Create GitHub repo
1. Go to github.com/new
2. Name: <your-chosen-domain-without-tld> (e.g. `vstpick`)
3. Private repo
4. Then run in D:/prokkis:
```bash
git remote add origin https://github.com/kaarsa/<repo-name>.git
git branch -M main
git add -A
git commit -m "chore: initial scaffold"
git push -u origin main
```

### 3. Connect Cloudflare Pages
1. cloudflare.com → Pages → Create project → Connect to Git
2. Select your repo
3. Build command: `npm run build`
4. Build output directory: `dist`
5. Root directory: `site`
6. Add env var: `SITE_URL=https://yourdomain.com`

### 4. Update .env with your domain
Edit D:/prokkis/.env:
- `SITE_URL=https://yourdomain.com`
- `GITHUB_REPO=kaarsa/<repo-name>`

### 5. Register Windows scheduled tasks
Run as Administrator in PowerShell:
```powershell
powershell -ExecutionPolicy Bypass -File D:\prokkis\pipeline\schedule_windows.ps1
```

### 6. Apply to affiliate programs (takes 1-3 days approval)
- Plugin Boutique: pluginboutique.com/affiliates
- Native Instruments: native-instruments.com/affiliate
- iZotope: izotope.com/affiliate (via Impact)
- Waves: waves.com/affiliate
- Arturia: arturia.com/affiliate

Once approved, add your affiliate IDs to .env and update products.json affiliate URLs.

### 7. Set up Telegram bot for dashboard pings
1. Message @BotFather on Telegram → /newbot
2. Copy the token → add to .env as TELEGRAM_BOT_TOKEN
3. Get your chat ID: message @userinfobot
4. Add to .env as TELEGRAM_CHAT_ID

### 8. Google Search Console
1. search.google.com/search-console → Add property
2. Verify via DNS TXT record (Cloudflare makes this easy)
3. Submit sitemap: yourdomain.com/sitemap-index.xml

## Daily operator routine (30 min/day)
- Morning: Read Telegram dashboard ping
- Check if any articles landed in human_review_queue.json → spot-check 1-2
- Weekend: Run keyword harvester manually if queue drops below 50 keywords
