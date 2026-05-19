# Chronicle Curator

A personal weekly curation brief that researches events and opportunities tailored to specific interests, then outputs a formatted HTML email. Runs as a cron job every Thursday.

## What It Does

- Searches across 4 categories (local, regional, online, growth) using DuckDuckGo
- Deduplicates results and limits to 12 items max
- Outputs a dark-theme HTML email with categorized cards
- Falls back gracefully when search results are empty

## Setup

```bash
pip install ddgs
# Configure SMTP in your environment or cron wrapper
# EMAIL_SMTP_HOST, EMAIL_SMTP_PORT, EMAIL_ADDRESS, EMAIL_PASSWORD, EMAIL_HOME_ADDRESS
```

## Usage

```bash
python3 curator.py
# Outputs HTML to stdout — pipe this to your email sender
```

## Design

Dark theme (`#0f0f1a` background, `#161625` container) with accent colors per category. Cards have colored left borders and category labels. Designed for email clients — inline styles only, no external dependencies, no JavaScript.

## Why I Built This

I wanted a weekly digest of things actually worth my time — events, hackathons, exhibitions — but tired of manually checking 8 different sites. This runs autonomously every Thursday at 8pm and filters through everything so I don't have to.

## License

MIT
