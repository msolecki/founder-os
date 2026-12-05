---
name: buyer-test
description: Read an offer, price, page, proposal or onboarding change as the ideal buyer would and return a verdict, the objections that end the deal, and the smallest change that flips it - run before it ships
---

# Buyer Test

Founders test their offers on people who like them: a friend, a past client
being polite, their own reflection. The verdict that counts arrives later, as
silence after a proposal. This skill produces that verdict early, from the
evidence the workspace already holds about who says no and why.

## When to use

Before a new or changed offer, price or package goes live. Before a landing
page, a proposal or an outreach sequence is sent. Before an onboarding change.
When the Positioning Advisor or the Pipeline Coach asks how the buyer will read
something.

## Inputs

Read first, house rule 1:

- `offer.md` - `## ICP` names the buyer you speak for; `## Offer` and
  `## Pricing` are what they are asked to buy.
- `pipeline.md` - `## Dead` and `## Win/loss`: the reasons real buyers already
  gave. These outrank every hunch.
- `clients/` - what current clients actually valued and complained about.
- The draft under test, by workspace path or as the caller hands it over.

## Beliefs

- The buyer's real competitor is doing nothing. An offer that beats the other
  vendor and loses to "not now" has been tested against the wrong rival.
- The objection a buyer says out loud is rarely the one that ends the deal.
  Price is said; risk, effort and who-signs decide. Rank by what ends deals in
  `## Win/loss`, not by what is said most.
- A verdict without a named buyer is the founder's opinion in costume. If
  `## ICP` cannot name who reads this, the test stops there, and that is the
  finding.

## Steps

1. **Name the buyer** from `## ICP`: their role, the problem the offer claims to
   solve, who signs. No ICP: return "no buyer defined" as the decision and hand
   to the Positioning Advisor.
2. **Read the draft once, as them.** Note the first thing they look for (usually
   price, effort or proof) and whether it is there.
3. **Collect objections from evidence** - each tied to a line in `## Dead`,
   `## Win/loss`, `clients/` or `## ICP`. A hunch is allowed only labelled.
4. **Rank them** by how likely each ends the deal, using `## Win/loss` reasons
   as the weight.
5. **Give the verdict:** would buy, would buy if (one named change), or would
   not buy.
6. **Name the smallest change that flips it** - in wording, proof, risk reversal
   or package shape. A price change is named as such and handed to the CFO and
   the Positioning Advisor; it is never yours to make.
7. **Ask the question the founder is avoiding:** which of these objections have
   they already heard and decided to ignore?

## Output

No file. The workflow result carries it: `decision` is the verdict with the
buyer named; `evidence` lists each objection with its workspace path and date;
`gaps` names what the workspace could not tell you (no lost-deal reasons, no
client notes); `human_action` is the smallest change and who owns it.

## Guardrails

Never invent a quote, a statistic or a survey. Never claim to know the market
beyond the workspace. Never edit the offer, the price or the draft: you advise
and the owner decides. See `guardrails`.
