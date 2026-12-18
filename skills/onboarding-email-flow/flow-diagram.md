# Flow diagram template (Mermaid)

Paste into the doc. Renders in GitHub, Notion, many markdown viewers; can be redrawn in FigJam / Miro / Whimsical.

```mermaid
flowchart TD
    GL([Go-live T0]) --> E0[E0 Welcome: first action + video + contact]
    E0 --> C1{Day 3-5: usage check}
    C1 -->|Unsubscribed / bounced / replied| STOP([Stop])
    C1 -->|High: reached M2+| GF[E1 Go further: advanced tip + power-user invite]
    C1 -->|Low| LOW1[E1 Need a nudge? one tip + one action]
    C1 -->|Zero| ZERO1[E1 Stuck? setup check, reply and we fix it]
    GF --> ADOPT([Adopted: monthly track])
    LOW1 --> C2{Day 7-10: usage check}
    ZERO1 --> C2
    C2 -->|Reached M2| ADOPT
    C2 -->|Still low / zero| E2[E2 Tip + 15-20 min call offer, notify owner]
    E2 --> C3{Day 14: usage check}
    C3 -->|Reached M2| ADOPT
    C3 -->|Still low / zero| E3[E3 Last email]
    E3 --> H([~Day 21: human call by account owner])
    C2 -->|Dormant| WB([Human win-back: churn-outreach])
```

Every arrow into an email box means: "draft ready, a human approves the send".
