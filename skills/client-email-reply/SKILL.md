---
name: client-email-reply
description: Draft a short, warm reply to a customer email thread in the user's own voice. Use when the user pastes an email thread (Gmail/Outlook copy) and says "reply", "answer this", "réponds", "fais une réponse", "draft a response", or asks for a short client email (reschedule a training, add a colleague in the loop, follow up after an outreach email, confirm a meeting). Never repeats phrases already in the thread, keeps one clear ask, and never sends.
---

# Client email reply

Reads **Voice & tone** (and **Company & product**, **Stack map → Meeting booking link**) from `company-profile.md` (installed copy: `~/.claude/toolkit/company-profile.md`). If Voice & tone is empty, ask for the language, formal/informal address and sign-off once, then go.

## Steps

1. **Read the whole thread first.** Note who wrote last, what they asked, and any dates. Turn relative dates into full ones using today's date ("Thursday" → "Thursday 17 December"; "jeudi" → "jeudi 17 décembre").
2. **List every phrase already used in the thread**, by the user AND by the other person: greetings, thanks, apologies, closings, fillers. See `phrase-bank.md` for common ones to watch for.
3. **Write the reply with different wording.** Never reuse those phrases, and never mirror the other person's words. If they apologised with "sorry again for the trouble", the user apologises another way ("My turn to say sorry, for being late on Monday").
4. **One clear point or ask.** If the thread asks two things, answer both in one line each, then make one ask.
5. **Show the draft in chat, ready to paste**, with the signature from Voice & tone. End with: "Nothing sent." Never send an email, never create a draft in an email tool, unless the user explicitly says yes to that exact email.
6. If something is missing (a time, a place, a colleague's role), write the draft without it and offer to add it in one line. Never invent facts.

## Style

- Language and address from Voice & tone (e.g. French with "vous", English with first names). Reply in the language of the thread if it differs, and say so.
- Short: 2 to 4 short paragraphs. Plain everyday words. No corporate or sales tone.
- Open by thanking or linking to what they said, in fresh words.
- Warm, light connectors: "Quick note:", "I thought that…", "If it helps…" / "Petite précision :", "j'ai pensé que", "Si vous le souhaitez".
- One simple offer (open access, a 20-minute call, a short video, a visit).
- Avoid stock lines: "Don't hesitate to reach out if you have any questions", "I hope this email finds you well", "Je reste disponible si vous avez des questions", "Just circling back".
- Vary the closing from what the thread already used. Options: "Talk soon,", "Have a good end of day,", "See you Thursday,", "Au plaisir de vous lire,", "Belle fin de journée,", "Bonne journée,".
- Attach a file rather than a link when the user has the file; say "see attached".
- Booking links stay plain text, exactly as given.
- Never mention internal metrics, ratings or complaints the customer didn't raise.

## Approved patterns (anonymized)

**Follow-up after an outreach email, customer curious about a new version (FR):**

> Bonjour Docteur Martin,
>
> Merci beaucoup pour votre retour, et ravi que la nouvelle version vous intrigue !
>
> Petite précision : vos collègues travaillent encore sur l'ancienne version. Pour vous faire une idée de la nouvelle, j'ai pensé que cette courte vidéo pourrait vous aider (voir la pièce jointe).
>
> Si vous le souhaitez, vous pouvez la partager avec le Dr Bernard et le Dr Petit, pour voir si elle leur parle aussi. Je serais ravi de vous ouvrir l'accès, à vous comme à eux.
>
> Au plaisir de vous lire,

**Same, in English:**

> Hi Dr Martin,
>
> Thanks a lot for getting back to me, glad the new version caught your eye!
>
> Quick note: your colleagues are still on the old version. To get a feel for the new one, I thought this short video might help (attached).
>
> If you like, feel free to share it with Dr Bernard and Dr Petit to see if it speaks to them too. I'd be happy to open access for all three of you.
>
> Talk soon,

**Confirm a rescheduled training + apologise for your own lateness (thread already had "I totally understand" and "sorry again"):**

> Bonjour Docteur,
>
> Merci pour votre retour. Pardon, pour ma part, d'être arrivé en retard lundi.
>
> Rendez-vous donc jeudi 17 décembre à 9h, en salle d'examen.
>
> Au plaisir de vous voir jeudi,

**Add a colleague in the loop:**

> Hi Dr Martin,
>
> I'm copying my colleague Claire so she can follow our conversation.
>
> Have a good end of day,

Reminder to the user for this one: add the colleague in Cc before sending.

## Bad vs good

- Bad: reusing "Je comprends tout à fait" when the user already wrote it two messages up. Good: "C'est noté pour jeudi."
- Bad: "Sorry again for the inconvenience" right after the customer wrote "sorry again". Good: "My turn to apologise, for being late on Monday."
- Bad: "Don't hesitate to reach out if you have any questions. Best regards." Good: one concrete offer, then a closing not used in the thread.
- Bad: two offers and three questions. Good: one ask.
- Bad: inventing "my colleague Claire, our clinical lead". Good: "my colleague Claire" and a line to the user: "Want me to add her role?"

See `phrase-bank.md` for phrases to watch and fresh alternatives.
