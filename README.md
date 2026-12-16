# Dotslug Dify Plugin

Official Dify tool plugin for **[Dotslug](https://dotslug.com)**, the instant domain and username availability checker for project and brand names.

Check one name or a short list across 30 curated TLDs (or any ICANN TLD) and 30 handle/username platforms (GitHub, X, npm, PyPI, YouTube, Bluesky, Discord, Hugging Face, and more) inside your Dify Workflows, Chatflows, and Agents. Available domains come with direct price quotes from 7 registrars (Cloudflare, Porkbun, Spaceship, Dynadot, Namecheap, Name.com, GoDaddy), including first-year, renewal, and 3-year totals, with zero affiliate links. Every item keeps an honest three-state verdict: `available`, `taken`, or `uncertain`.

## Included Tools

1. **Check Name (`check_name`)**: domains and handles for one name, with `tld_preset` / `tlds` and `handle_preset` / `handles` options.
2. **Check Domains (`check_domains`)**: domains only for one name or explicit domain (for example `launchgrid.store`), with registrar quotes and the lowest 3-year total.
3. **Check Handles (`check_handles`)**: handles/usernames only for one name across up to 30 platforms.
4. **Check Batch (`check_batch`)**: several comma- or newline-separated names in one call.

Presets:
- `tld_preset`: `core` (10 TLDs), `brand`, `tech`, `creator`, `all` (30 TLDs, API key required)
- `handle_preset`: `core`, `dev`, `creator`, `social`, `all` (API key required)

Each tool returns a short text summary plus the full JSON response from `POST https://dotslug.com/api/v1/check`. Treat `uncertain` as unknown and verify it before registering.

## Setup & Authentication

1. Install **Dotslug** from Dify Marketplace.
2. The API key is optional. Without a key, each IP gets 15 Core units per 24 hours and batches of up to 3 names.
3. For more volume, sign in at https://dotslug.com/account and create a free API key (`dsl_live_...`, 100 units, batches of up to 5). Prepaid packs on https://dotslug.com/pricing allow batches of up to 50 names, the `all` presets, and Deep Social checks (Product Hunt, Instagram, Reddit, LinkedIn).
4. Open **Authorize** on the Dotslug plugin in Dify and paste your key, or leave it empty. When a key is provided, Dify validates it with one minimal Core check (`dotslug.com` only, no handles, 1 unit). An empty key is not validated and spends nothing.

Quota and plan errors (HTTP 401, 402, 429) are returned as text with the API message, an agent hint, and the upgrade link.

## Connection & Links

- **Source Repository:** https://github.com/dotslug/dify-plugin-dotslug
- **Dotslug:** https://dotslug.com
- **API Docs:** https://dotslug.com/docs
- **Pricing:** https://dotslug.com/pricing
- **Privacy:** https://dotslug.com/privacy
- **Support Contact:** support@dotslug.com

## License

[MIT](LICENSE)
