# Audience IQ 3.0 — Restaurant Pilot Playbook

## Pilot objective

Validate whether a small restaurant team can use Audience IQ to understand recurring customer feedback, review campaign outcomes and plan the next campaign with less manual analysis. Do not promise increased engagement before measuring it.

## Suitable pilot partner

Choose one independent restaurant or small restaurant group that:
- owns or administers the social account whose data it shares;
- can provide post-level metrics and public-facing comment exports or manually curated feedback;
- agrees to the limited purpose and retention period for the data;
- can nominate one person to review insights and recommendations.

## Minimum data pack

1. At least 30 days of post metrics, ideally 60–90 days.
2. Post timestamp, format, topic, impressions/reach, likes, comments, shares and saves. Keep metric definitions consistent.
3. A sample of customer comments with dates where available. Remove names, phone numbers, email addresses, order IDs and other personal information before upload.
4. Two or three previous campaign goals and the dates they ran.
5. Owner context: brand voice, audience served, operating constraints, and what success means to the business.

Use the CSV templates in `backend/data/`. Mark imported data as real only if it came from the business. Never mix synthetic demo rows into a real pilot analysis without clearly separating them.

## First session (45–60 minutes)

1. Agree the business question, for example: "Which customer requests should influence next month's content?"
2. Import post metrics and raw comments.
3. Review a sample of automated sentiment/topic labels with the owner; correct obvious mistakes.
4. Review Customer Voice themes and separate demand signals from operational complaints.
5. Create a campaign record and run an autopsy if the date window and baseline data are available.
6. Run the Hindsight learning pass and inspect the resulting memories, evidence and confidence.
7. Ask the strategist to plan the next campaign. Inspect cited evidence and ask the Evidence Critic/BAND team to challenge weak claims if the live room is configured.
8. Have the owner accept, modify or reject each recommendation and explain why.

## Evaluation

Record a baseline before using Audience IQ:
- minutes spent preparing a campaign review;
- number of sources the owner manually checks;
- whether the team can recall prior campaign outcomes;
- owner-rated usefulness of the resulting plan (1–5).

After two or more campaign cycles, record the same measures. Also evaluate:
- historical recall accuracy against known campaign facts;
- percentage of recommendations with traceable supporting evidence;
- percentage of recommendations accepted, modified or rejected;
- whether temporary constraints were correctly distinguished from ongoing preferences;
- engagement and saves/shares against comparable prior posts, with sample sizes and metric definitions.

This is a small observational pilot, not a randomized causal study. Report limitations. Do not claim that Audience IQ caused a change in engagement unless the study design supports that conclusion.

## Safety, privacy and human approval

- Obtain explicit permission from the business before collecting or uploading its data.
- Do not upload sensitive personal data or private customer details.
- Limit access to the pilot team; use brand-specific memory banks.
- Give the business a way to correct or withdraw inaccurate feedback.
- Keep a human approval step before publishing, replying to customers, changing menu/pricing/operations, or scheduling public content.
- Delete pilot data when the agreed retention period ends.

## Judge demo sequence

1. Show the actual imported dataset and clearly label synthetic vs real records.
2. Show Customer Voice and open the source comment examples.
3. Run a campaign autopsy and inspect the baseline/sample counts/limitations.
4. Show the campaign outcome retained in Hindsight.
5. Ask the same strategist question with and without memory, holding the model and prompt constant.
6. Add a new piece of evidence that changes or qualifies a prior observation.
7. Show the recommendation changing, with its evidence and uncertainty.
