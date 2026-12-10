# Ukraine Official Telegram Monitor

Get a clean, structured feed of what Ukraine's government publishes on Telegram — usually the **first** place official decisions, visits, prisoner exchanges, sanctions and central bank news appear, often before English-language media.

## Sources included by default
| Channel | Who |
|---|---|
| @V_Zelenskiy_official | President Volodymyr Zelenskyy |
| @OP_UA | Office of the President |
| @verkhovnaradaukrainy | Verkhovna Rada (Parliament) |
| @andrii_sybiha | Minister of Foreign Affairs |
| @Denys_Smyhal | First Deputy Prime Minister |
| @nbu_ua | National Bank of Ukraine |
| @GeneralStaffZSU | General Staff of the Armed Forces |

Add any other public channel in the input.

## Output
Each post:
```json
{
  "channel": "verkhovnaradaukrainy",
  "channelTitle": "Verkhovna Rada (Parliament of Ukraine)",
  "postId": 89906,
  "url": "https://t.me/verkhovnaradaukrainy/89906",
  "publishedAt": "2026-12-10T11:00:40Z",
  "text": "…",
  "views": 891,
  "hasMedia": true,
  "links": ["https://…"],
  "language": "uk",
  "scrapedAt": "2026-12-10T11:02:03Z"
}
```

## Use cases
- News desks and analysts tracking Ukraine in real time
- AI agents and LLM pipelines that need primary Ukrainian sources
- Risk, compliance and political-risk monitoring
- Researchers building datasets of official communications

## Near-real-time monitoring
Schedule the Actor every 5–15 minutes with `sinceMinutes` = 15 and connect a webhook, Slack, or your own pipeline.

## Notes
Only public channel previews are read (no login). Texts are returned in the original language (mostly Ukrainian) — pipe them into your translator or LLM.
