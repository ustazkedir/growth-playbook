# How to update this page

Public page (AI Daily Brief): https://ustazkedir.github.io/growth-playbook/

`index.html` is the shell with two tabs. Never edit it during a scheduled run.

| Tab | File | Who writes it |
|---|---|---|
| AI news (`#ai-news`, default) | `tabs/ai-news.html` | The Daily AI news brief scheduled task |
| History (`#history`) | `history/` | Automatic, never edit by hand |

## AI news tab

Each run REPLACES the whole file. It is an HTML fragment (no `<html>`, `<head>`, `<body>`, `<style>` or `<script>`) with exactly two parts:

- Line 1, one status line: `<p class="sub">Last brief: <Day Mon D> · <HH:MM> EAT</p>`
- Then exactly ONE `<article class="report">` block: the current brief. Never keep earlier briefs here.

```html
<article class="report">
  <h2>AI Brief · Thu Dec 24</h2>
  <p class="time">Thu Dec 24 · 08:03 EAT</p>
  <p class="lead">The biggest story in one sentence.</p>
  <h3>Section name</h3>
  <h4>Story headline</h4>
  <ul><li>Detail line</li></ul>
</article>
```

Keep the `<h2>` date in the form `Thu Dec 24` and keep the `lead` line: the archive reads both.

- Use `<span class="ok">` and `<span class="warn">` for confirmed and caution flags.
- Links: `<a href="https://...">source name</a>`. Escape `&`, `<` and `>` in text. Plain HTML only. No em-dashes.
- Touch only `tabs/ai-news.html`.
- Commit, then `git pull --rebase origin main`, then `git push origin HEAD:main`. If the push is rejected, pull --rebase and push once more. Never force push.

## History

When `tabs/ai-news.html` changes, the GitHub Action `archive-brief.yml` runs `scripts/archive.py`. It copies the brief to `history/<YYYY-MM-DD>.html`, deletes briefs more than 30 days older than the current one, and rebuilds `history/index.json`.
