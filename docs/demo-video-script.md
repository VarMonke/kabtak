# KabTak demo video: script

This is what `final/kabtak-demo.mp4` says and shows (3 min 23 s, recorded on the live site on 31 December 2026).
Open, closed and days left change every day, so a new recording will show different answers.

## 0:00 to 0:32: The problem

On screen: Date timeline, drawn from the press releases

> Scholarship deadlines in India keep moving.
>
> This year, the last date for one school scholarship, NMMSS, moved four times. From the 31st of August, to the 30th of September, then the 31st of October, the 15th of November, and now, the 31st of December.
>
> Two of those extensions came a day after the last date had already passed. And the press releases never say which date they replace. So an old page looks just like a current one, and students can't tell which date still counts.

## 0:32 to 0:52: What KabTak is

On screen: Home page and scheme list

> This is KabTak. It's Hindi for "until when".
>
> You ask about a scholarship, and you get the last date that holds today, the earlier dates it replaced, and the line from the official page that says so.
>
> It tracks all 31 central schemes on the National Scholarship Portal, and checks them every day.

## 0:52 to 1:18: A simple question

On screen: "is the central sector scholarship still open", then the official page on scholarships.gov.in

> Let's ask if the Central Sector Scholarship is still open.
>
> We're recording this on the 31st of December, and it closes today.
>
> Below that is the exact line from the portal, and when we last checked it. Then the dates for institute and L2 verification.
>
> One click opens the official page. And there it is, the same line, with the same date.

## 1:18 to 1:40: The date that kept moving

On screen: "did the NMMSS date move again"

> Now, the one that kept moving. Did the NMMSS date move again?
>
> It did. It's now open till the 31st of December.
>
> And here is every earlier date we hold a notice for. The 30th of September, the 31st of October, and the 15th of November. You can see how far each one moved, and each links to its own press release.

## 1:40 to 2:10: Your own words

On screen: "i'm in grade 11 and can't pay my fees", "csss form kab tak bhar sakte hain", Hindi, dark theme, "passport renewal last date"

> You don't need to know a scheme's name. This student just says, I'm in grade 11, and can't pay my fees.
>
> KabTak finds NMMSS, and shows why. The notice says it's for meritorious students from economically weaker sections.
>
> Hinglish works too. And the page itself switches to Hindi, or to a dark theme.
>
> If we don't have something, like passport renewals, KabTak says so. It never guesses a date.

## 2:10 to 3:08: Code walkthrough

On screen: `ingest/nsp.py`, `extract/llm.py`, `extract/verify.py`, `extract/pipeline.py`, `main.py`

> Now, the code. First, collect. Every day, the app downloads the official pages, and saves the text with a hash. So if a notice is edited, we keep both versions.
>
> Next, read. Gemini goes through each notice and suggests the scheme, the dates, and the exact sentence each date came from. The portal's own scheme list needs no AI, because its dates are already labelled.
>
> This is the most important file. Plain code checks every suggestion. The sentence has to be in the saved page. The date has to be in that sentence. And it has to be a real calendar date. If any check fails, the date is dropped.
>
> Then, link. Notices about the same scheme are grouped together, and newer dates replace older ones. That's where the date history comes from.
>
> And when someone asks a question, there's no AI at all. It's a search over dates we've already checked, so it can't make one up.

## 3:08 to 3:22: Close

On screen: Links and team

> KabTak works today, for scholarships. State schemes, and gazette notices, come next.
>
> You do the hard part. We do the boring part. Try it, at kabtak.varmonke.com.
