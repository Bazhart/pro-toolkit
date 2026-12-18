# Marketing, events and compliance

Show the product to the outside world (trade shows, newsletters, LinkedIn posts, ads, customer reports) while staying inside the company's quality and legal rules.

## When you need this

- A trade show or conference is coming and you help with the booth, demos or briefing.
- You write a product newsletter or announce new features.
- You need a LinkedIn post, a carousel or a small ad campaign.
- You run on-site trainings or visits and need clean notes and follow-ups.
- A customer fills a questionnaire and expects an analysis report.
- You are about to publish a number, a claim, or anything about a regulated product.
- A customer complains and you need to know the official process.

## Tools by job (tool-agnostic)

| Job | What I used at the last company (generic) | Works with (alternatives) | Minimum version |
|---|---|---|---|
| Event concept note | Wiki page: theme, pillars, partners, demo plan | Confluence, Notion, Google Docs, Word | One page |
| Booth team briefing | One-page product briefing for staff | Claude artifact, Google Docs, PDF | One page: products, key messages, approved claims |
| Newsletter | Branded page/email built from a template | Brevo, Mailchimp, HubSpot, Pardot, Substack | Template + checklist |
| LinkedIn visuals and carousels | Draft studio + brand rules + inspiration screenshots | Canva, Figma, PowerPoint, Adobe Express | 1080×1080 frames, PDF carousel |
| Paid ads | `paid-ads` skill | LinkedIn Campaign Manager, Google Ads, Meta | One campaign brief |
| Email campaigns | `email-marketing` skill | Any email platform | One sequence brief |
| Short explainer video | `explainer-film` skill | Synthesia, Vyond, Loom, Descript | One idea per video |
| Brand rules | `brand-kit` skill | Brand book, slide master | Colours, fonts, logo |
| Quality and legal rules | Folder of procedures (communication, complaints, sales, service, purchasing, privacy) | SharePoint, Drive, QMS tool, wiki | The communication procedure + who approves |
| Field notes | `field-notes` skill | Notes app, Notion, OneNote, voice memos | One summary per visit |
| Questionnaire → report | `field-notes` (questionnaire mode) → Word report | Word, Google Docs, Forms, Typeform | Questionnaire + report template |
| Ask the procedures | A knowledge graph of the procedure PDFs | Claude Project with the PDFs, wiki search | Searchable folder |

## Workflows

### 1. Prepare a trade show booth
1. Read the event concept note (theme, pillars, partners, demos).
2. Read the team's event plan, booth experience and talking points.
3. Write a one-page booth briefing for staff: what we show, who to send where, approved claims only.
4. Get clinical, legal or technical wording approved by partners and compliance (see Compliance & approvals).
5. Plan the demo: a live try, plus a takeaway with a QR code (sign-up or demo request).
6. Announce demo slots in the newsletter.
7. After the event, write a short debrief while it's fresh: leads, sign-ups, quotes, what to change. Use `field-notes` for booth conversations.

### 2. Write a product newsletter
1. Gather new features, fixes and event dates.
2. Load `brand-kit` for colours and fonts.
3. Write it: one headline per item, the user benefit first, a link to the tutorial.
4. Run the "before you publish" checklist below.
5. Send through the email tool in the Stack map (see `email-marketing` for timing and subject lines).

### 3. LinkedIn post, carousel or ad
1. Collect 3 to 7 inspiration screenshots you like. Note why (one background, two colours, one font, progress dots, logo only at the end).
2. Load `brand-kit`. Use `prototype` to see 3 options.
3. Draft the text and frames. Leave the "proof" field empty if you have no approved number. Never invent a stat.
4. Run the "before you publish" checklist.
5. For paid campaigns, follow `paid-ads`.

### 4. Before you publish (checklist)
1. Every number has a source and an approval (see Compliance & approvals for who approves).
2. Product names and regulatory mentions are exactly as in the official list.
3. No customer names, logos, quotes or photos without written permission.
4. No personal or sensitive data (see "Data that must never leave the company").
5. Words from the Voice & tone "never use" list are absent.
6. If using an AI avatar or cloned voice, check transparency rules first.
7. The right person said yes, in writing.

### 5. Check a quality rule
1. Open the right procedure (communication, complaints, purchasing, sales, service, privacy).
2. Or ask Claude with the procedure PDFs loaded.
3. Never edit a controlled document yourself. A new version goes through the quality team.
4. A customer complaint follows the complaint procedure, not your inbox.

### 6. On-site training or visit → notes → follow-ups
1. During the visit, take raw notes (voice memo, phone notes, paper photo).
2. Run `field-notes`. It writes a per-person summary (engagement, blockers, next step), overall sentiment and a follow-up list.
3. Remove anything sensitive before sharing with the team.
4. Send follow-ups within 48 hours.

### 7. Customer questionnaire → analysis → Word report
1. Use `field-notes` in questionnaire mode to build a branded questionnaire for the client (their logo, project name).
2. The client fills one questionnaire per unit (site, team, machine).
3. Run `field-notes` again with the filled questionnaires plus any reference values.
4. It computes the agreed results and writes a Word report. Money figures are "indicative only" and labelled so.
5. No recommendations section unless your manager says so (the client writes their own plan).

## What works well together

- Concept note + booth briefing + newsletter: the booth, what the team says, and the demo announcement.
- `brand-kit` + inspiration screenshots + `prototype`: fast on-brand visuals.
- Any draft content + communication procedure: no number or claim without approval.
- Placing on the market + sales + service + complaints: the full customer cycle on the quality side.
- Purchasing procedure + partner register (see market intel playbook): same supplier cycle.
- `field-notes` + `email-marketing`: visit notes become personal follow-up emails.
- Usage data (see `impact-report`) feeds event KPIs and newsletter proof points, once approved.

## Rules learned the hard way

- **No public number without compliance approval.** Not on a slide, not in a post, not in a newsletter. Leave the proof empty rather than invent one.
- **Find the official product mentions file early.** We searched for it and never found it. Ask the quality team on day 1 and keep it next to the procedures.
- **Never change a controlled document's reference or content yourself.** New versions go through quality.
- **Write the event debrief while it's fresh.** We never wrote one; leads, sign-ups and photos were lost in people's phones.
- **API keys never go in a chat or a plain file.** One was pasted in clear and had to be rotated. Use the system's secret store.
- **AI avatars and cloned voices can carry transparency duties.** Check before investing.
- **Inspiration is inspiration.** Copy the structure (one background, two colours, logo at the end), not the content.
- **Test the tools you install.** A questionnaire tool sat unused for months. Try it on a fake client first.
- **Personal emails beat newsletters** for at-risk or important accounts.

## Set up at a new company

**Day 1**
- Fill Brand, Voice & tone and Compliance & approvals in the company profile.
- Ask: where are the procedures? Who approves public claims? Is there an official product mentions file?
- Ask: what events are planned this year, and who owns them?

**Week 1**
- Read the communication procedure and the complaint procedure. Write the "before you publish" checklist for this company.
- Fill `brand-kit` from the company deck (15 minutes).
- Collect 5 inspiration posts or carousels you like.

**Month 1**
- Ship one newsletter or one post through the full checklist.
- Use `field-notes` after every visit or training.
- Draft the briefing template for the next event.
- If customers fill questionnaires, build the questionnaire → report flow once on a fake client.

## Prompts to paste

1. "Read the event concept note `<path>` and the team plan `<path>`. Write a one-page booth briefing: what we show, key messages, who handles what, and approved claims only. Mark anything that needs approval."
2. "Write this month's product newsletter from these updates: `<list>`. Use `brand-kit`. User benefit first, one link per item. End with the 'before you publish' checklist filled in."
3. "Make a 6-frame LinkedIn carousel about `<topic>`. Use `brand-kit`. Structure like the inspiration: one background, two colours, one font, progress dots, logo only at the end. Leave the proof field empty unless I give you an approved number."
4. "Here are my raw notes from today's training at `<account code>`: `<notes>`. Use `field-notes`. Per person: engagement, blockers, next step. Then overall sentiment and follow-ups with owners and dates. Remove anything sensitive."
5. "Check this draft against our communication procedure `<path>` and Compliance & approvals in the company profile. List every claim, number or product mention that needs approval, and who should approve it."
6. "Use `field-notes` questionnaire mode: build a branded questionnaire for `<client>` / `<project>` with these sections `<list>`. Keep it to 4 pages. No personal data fields."

## Example (from a past role)

For a national congress, our team built a booth around a few "impact" pillars, with partner demos and a live product try. I helped with the product briefing for staff and the newsletter announcing demo slots, and drafted LinkedIn carousels in a small content studio that was built never to invent statistics: if no approved number existed, the proof field stayed empty. Every clinical sentence went through the quality team, following the written communication procedure. What went wrong: nobody wrote the post-event debrief, and the official file of product mentions was never found. At the next company, I'll ask for both in week 1.
