# Privacy Policy

This privacy policy describes how the **Dotslug** plugin for Dify handles data.

## What the plugin sends

When a Dify Workflow, Chatflow, or Agent invokes a Dotslug tool (or validates credentials), the plugin sends HTTPS requests to the Dotslug API (`https://dotslug.com/api/v1/check`) containing:
- The candidate names, domains, TLDs, platform lists, and option flags provided as tool inputs
- Your Dotslug API key in the `Authorization` HTTP header, only if you configured one (the key is optional)

No other third party receives data from this plugin.

## What the plugin collects, stores, or logs

The plugin itself does not collect, store, persist, or log any user queries or personal data. It holds no local database and writes no files between invocations. If you configure an API key, Dify stores it as an encrypted provider credential.

## How Dotslug processes requests

Dotslug checks the requested names against domain registries and public platform profile endpoints and returns availability results with registrar price quotes. It records operational usage metadata (timestamp, units charged, API key or IP-based rate-limit counters) for quota enforcement, billing, and abuse prevention. See Dotslug's privacy policy at https://dotslug.com/privacy.

## Contact

Questions about this privacy policy: support@dotslug.com
