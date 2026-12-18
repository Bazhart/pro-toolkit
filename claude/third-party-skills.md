# Third-party and generic skills

Skills I use that came from other people or are not tied to any company. The toolkit does not rewrite them. The installer copies them from where they live today (`~/.claude/skills/<name>`, or the toolkit's `vendor-skills/` copy if present) into `~/.claude/skills/` on the new computer. It never overwrites a skill you already have.

Career skills are left out on purpose: they stay in your personal setup, not in a work toolkit.

## The list

| Skill | What it is for (plain words) | Where it lives today | Needs | Used? |
|---|---|---|---|---|
| `prototype` | Makes several different HTML mock-ups of an idea side by side, checks them in the browser, recommends one | `~/.claude/skills/prototype` | A browser pane | Yes |
| `watch` | "Watches" a video (link or file): pulls captions and key frames, then answers questions about it. Good for competitor demos and webinars | `~/.claude/skills/watch` | Python, `yt-dlp`, `ffmpeg`; a speech-to-text API key only if the video has no captions (store it in the OS keychain). MIT licence | Yes |
| `commit-push-pr` | Runs the project's checks, commits, pushes and opens a GitHub pull request | `~/.claude/skills/commit-push-pr` | `git`, GitHub CLI `gh` logged in | Rarely |
| `pr-shepherd` | Keeps your open pull requests moving: fixes failing checks, conflicts and review comments | `~/.claude/skills/pr-shepherd` | `git`, `gh`; only touches your own PRs | Rarely |
| `design-audit` | Finds interface changes that shipped without a designer, and suggests a better version | `~/.claude/skills/design-audit` | `gh`, a `config.json` made from `config.example.json` (repos, designer handles) | Not yet configured |
| `explainer-film` | Turns a topic into a short explainer video with sound and captions, plus the source to re-render it | `~/.claude/skills/explainer-film` | Video tooling it sets up itself; any voice API key goes in the OS keychain | Not yet used |
| `email-toolkit` | One toolkit for hands-on email work: deliverability, SPF/DKIM/DMARC, warm-up, bounces, sequences, cold outreach, copy, A/B tests, compliance. Many small skills merged into `modules/` | `~/.claude/skills/email-toolkit` | Nothing | Yes |
| `email-marketing` | Deeper email / CRM marketing strategy: lifecycle, segmentation, measurement, choosing an email tool | `~/.claude/skills/email-marketing` | Internet to read its public knowledge wiki | Yes |
| `paid-ads` | Plans and tunes paid campaigns (Google, Meta, LinkedIn, X, TikTok): targeting, budget, bids, retargeting | `~/.claude/skills/paid-ads` | Python for its small calculators. MIT licence | Not yet used |
| `opensource-pipeline` | Prepares a private project for public release: fork → remove secrets and internal names → package. Use for a portfolio | `~/.claude/skills/opensource-pipeline` | Its 4 agents (below). Has its own licence file | Occasionally |
| `graphify` | Turns a folder (chats, docs, code, PDFs, videos) into a knowledge graph you can query and explore | `~/.claude/skills/graphify` | The `graphify` program: `uv tool install graphifyy` (or `pip install --user graphifyy`), then `graphify install` (Windows: `--platform windows`). Python 3.10+ | Yes |

### Agents used by `opensource-pipeline`

| Agent | What it does | Where it lives today |
|---|---|---|
| `opensource-forker` | Copies the project, strips secrets, replaces internal references with placeholders, makes `.env.example` | `~/.claude/agents/opensource-forker.md` |
| `opensource-sanitizer` | Scans the copy again for keys, personal data and internal references. Says PASS / FAIL | `~/.claude/agents/opensource-sanitizer.md` |
| `opensource-packager` | Writes README, licence, contributing guide, setup script | `~/.claude/agents/opensource-packager.md` |
| `python-reviewer` | Reviews Python code (style, safety, speed). Also useful on its own | `~/.claude/agents/python-reviewer.md` |

## Rules for third-party skills
- **Read before installing.** Ask Claude to read the whole skill first: licence, scripts, what it downloads, what it sends over the network. Then say yes.
- **Never install a hook from someone else** that logs, uploads or forwards your sessions. Read every hook line by line.
- **Archive, don't delete.** Unused skills go to `~/.claude/skills-archive/`. Cloned sources go to `~/.claude/skill-sources/`.
- **Merge small skills** into one toolkit with a `modules/` folder (like `email-toolkit`). Fewer skills = they actually get used.
- **Keys** a skill needs go in the OS keychain (Windows Credential Manager / macOS Keychain), never in the skill folder.
- **Company plugins** (brand, CRM schema) come with the company's Claude organisation account. Don't copy them to the next job.
- **Mac note:** skills that call `python3` work as is. On Windows use `py -3` if `python3` is not found.
