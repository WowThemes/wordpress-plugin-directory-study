# WordPress.org plugin directory study (December 2026)

The data behind [We Analysed All 83,511 Plugins in the WordPress.org Directory](https://www.wow-themes.com/blog/wordpress-org-plugin-directory-study-2026), by Wow Themes.

On 18 December 2026 we downloaded the public record of every plugin listed in the WordPress.org plugin directory (83,511 plugins). We measured:
- how fast the directory grew in 2026;
- how many plugins are maintained;
- how installs and support are spread;
- which WordPress and PHP versions plugins declare;
- how many depend on WooCommerce.

The companion study of the theme directory is at [WowThemes/wordpress-theme-directory-study](https://github.com/WowThemes/wordpress-theme-directory-study).

## Key findings

| Finding | Figure |
|---|---|
| Plugins added in 2026 (to 18 Dec) and still listed | 25,611 (31% of the directory; 5,970 in 2025) |
| Plugins added in 2026 with fewer than 10 active installs | 78.9% |
| Plugins not updated in more than 2 years | 35,392 (42.4%) |
| Plugins not updated in 2 years that still report 10,000+ installs | 144 |
| WooCommerce add-ons added in 2026 | 7,880 (1,339 in 2025) |
| Plugins updated in the last 12 months that declare a minimum PHP below 7.4 | 16.5% (themes: 69.8%) |
| Plugins that say they were tested with WordPress 7.2 (the current release) | 13.9% |
| Share of all active installs held by the top 10 plugins | 22.6% |
| Plugins with fewer than 100 active installs | 80.1% |
| Plugins with no ratings | 62.1% |

## Files

- `data/wporg-plugins-2026-12-18.csv`: one row per plugin with these columns:
  - identity: slug, name, version, author (WordPress.org profile);
  - usage: active installs, downloads;
  - dates: last updated, date added;
  - requirements: Requires at least (WordPress), Tested up to, Requires PHP, Requires Plugins;
  - feedback: number of ratings, rating (0-100), support threads and threads resolved (last two months);
  - tags.
- `scripts/fetch.py`: downloads a fresh copy from the WordPress.org plugins API (Python 3, standard library only): `python3 scripts/fetch.py data`.
- `scripts/analyse.py`: recomputes every figure above from a CSV: `python3 scripts/analyse.py data/wporg-plugins-2026-12-18.csv 2026-12-18`.
- `scripts/charts.py` and `charts/`: the three charts used in the article. The chart script has the figures written into it.

## Method and limits

- Source: `https://api.wordpress.org/plugins/info/1.2/`, action `query_plugins`, `browse=new`, 250 per page. `browse=popular` returned 79,456 plugins, so it leaves some out.
- Active installs are rounded down by WordPress.org into steps (10, 20 ... 100, 200 ... 10,000,000+), so totals are minimums.
- "Date added" covers only plugins still listed on the snapshot date. Closed or removed plugins are not in the data, so earlier years are undercounted.
- Support thread counts cover the last two months only, as the API reports them.
- WooCommerce add-ons are plugins that list `woocommerce` under Requires Plugins or carry the `woocommerce` tag. AI-related plugins carry one of these tags: `ai`, `openai`, `chatgpt`, `gpt`, `artificial-intelligence`, `claude`, `gemini` or `llm`. Authors set both, so these counts are lower bounds.
- "Tested up to" and "Requires PHP" are what authors declare, not test results.
- The directory changes every day. These figures describe 18 December 2026.

## Using this data

You're welcome to use the CSV, the charts and the figures, including in articles. Please credit "Wow Themes" and link to the [article](https://www.wow-themes.com/blog/wordpress-org-plugin-directory-study-2026) or this repository. Our compilation, charts and write-up are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The scripts are under the MIT License. The underlying plugin records come from WordPress.org's public API.

Questions or corrections: open an issue, or write to us through [wow-themes.com/contact](https://www.wow-themes.com/contact).
