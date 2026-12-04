# Kashyyyk Wiki

A game master's slice of the [Kashyyyk Vault](https://github.com/Doghouse-Mike/kashyyyk-vault)
(an offline Obsidian copy of Wookieepedia) published as a website with
[Quartz](https://quartz.jzhao.xyz/), in the [Amber Cathode](https://github.com/bkindler/amber-cathode) theme.

**Site:** https://doghouse-mike.github.io/kashyyyk-wiki/

Content is from [Wookieepedia](https://starwars.fandom.com/)'s contributors, licensed under
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The Quartz code is MIT
(see `LICENSE.txt`). Unofficial fan project, not affiliated with Lucasfilm, Disney or Fandom.

## Why only a slice

The vault holds about 262,000 notes. Built with Quartz, that would be roughly 20 GB
and 11 hours of build time, against GitHub Pages' 1 GB limit and Actions' 6-hour job
limit, and the search index alone would be ~500 MB. So the site publishes:

- the planet cheatsheets (Canon and Legends),
- Canon planets and species,
- the Planets and Species Bases (Planet lookup only works in Obsidian's sidebar).

Every link to a note outside that slice points at the article on Wookieepedia instead.
To publish a different slice, change `FOLDERS` and `BASES` in `tools/make-slice.py`;
keep the built site under ~950 MB (the deploy checks).

## How it works

This repo holds only Quartz and its config. `.github/workflows/deploy.yml` checks out the
vault repo, runs `tools/make-slice.py vault content` to copy the slice into `content/` and
rewrite outside links, builds and deploys to GitHub Pages. Social preview images are
off (they doubled the site's size). Page dates come from each note's `archived` date.

The site rebuilds when something is pushed to this repo (branch `v5`), when the workflow
is run by hand, every night at 04:17 UTC, or on a `vault-updated` `repository_dispatch`
from the vault repo.

## Differences from upstream Quartz (keep these on upgrade)

| What | Where | Why |
| --- | --- | --- |
| `.bases-table { position: static }` | `quartz/styles/custom.scss` | The theme layer ships Obsidian's Bases CSS, whose `position: absolute` (for virtual scrolling) makes every Base table invisible. |
| Explorer scroll fix | `quartz/plugins/emitters/componentResources.ts` (`Fork (swrpg-quartz)` comment, inherited from the SWRPG site) | `@quartz-community/explorer` 1.1.1 `scrollIntoView`s the active note on first load, which scrolls the whole page down on deep links. |

Upgrade with `npx quartz upgrade` (pulls upstream `v5`), then re-check both patches.

## Building locally

```bash
git clone --depth 1 https://github.com/Doghouse-Mike/kashyyyk-vault vault
python3 tools/make-slice.py vault content
npm ci && npx quartz plugin install
npx quartz build --serve     # http://localhost:8080
```

A full build of the ~11,400 notes takes about 4 minutes.
