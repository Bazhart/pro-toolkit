# Sent log format

One file, append only. Never edit or delete past lines (except to remove an email the tool confirmed was dropped, with a backup first).

CSV (`sent_log.csv`) or JSON lines (`sent_log.jsonl`), same fields:

| Field | Example | Notes |
|---|---|---|
| id | `2027w03_martin` | week + user, unique |
| sent_at | `2027-01-19T10:12` | local time |
| user | user id from the usage data | join key |
| email | recipient | |
| account | `Clinic A` | |
| subject | | |
| variant | `A-call` / `B-reply` / `followup` | |
| how | `tool` / `by_hand` | |
| msg_id | id from the email tool | empty if by hand |
| cc | visible copy, if any | |
| follow_up_due | `2027-01-26` | +5 working days |
| delivered / first_open / opens / bounced | filled by sync | customer's own events only |
| replied_at | filled by hand or inbox connector | |
| usage_before / usage_after | avg core actions per closed week, 4 weeks each side | filled at review |
| status | `sent` / `replied` / `meeting` / `no_reply` / `done` | |

Rules
- Check this file before every send. Same user in the window → do not send.
- Test emails go to a separate file or carry `test_` in the id, and are ignored by tracking.
- Keep a backup copy before any manual fix.
