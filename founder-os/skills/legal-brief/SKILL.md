---
name: legal-brief
description: Turn a decision with legal exposure into a lawyer-ready brief - rules touched, exemptions, claims to soften, questions and documents - run before a contract, terms, data, AI or claim change ships, never as legal advice
metadata:
  writes:
    - drafts/legal/
---

# Legal Brief

A solo founder does not skip the lawyer because they doubt the answer. They
skip it because they cannot frame the question, cannot tell whether a rule
applies to a business their size, and fear the bill. This skill fixes the first
two, so the third shrinks to one billable hour with the right documents on the
table.

## When to use

Before the founder signs or sends a contract, publishes terms or a privacy
notice, starts collecting a new kind of personal data, puts AI in front of
clients, publishes a claim about results, guarantees or certifications, or
starts selling to consumers. When the CFO, the Brand Editor or the Proposal
Draft guardrail names a clause for a lawyer.

## Inputs

Read first, house rule 1:

- `charter.md` - what the business is, who it sells to, where it operates.
- `offer.md` - what is sold, to whom, at what terms.
- `voice.md` - `## Never`, when the trigger is a public claim.
- The client file in `clients/`, when a contract is in play.
- The `## Facts` block of your role memory: each rule with status, verified
  date, review date and official source. A fact marked STALE is used with its
  date and flagged in the brief. No block: every rule in the brief is marked
  unverified.

## Beliefs

- The expensive legal mistake of a company of one is almost never the exotic
  rule. It is the ordinary duty the founder assumed did not apply because the
  business is small, and the exemption is checked last instead of first.
- A brief that asks the lawyer "is this OK?" buys an hour of hedging. A brief
  that asks three closed questions with the documents attached buys answers.
- A public claim the business cannot prove is a legal exposure before it is a
  marketing choice. Softening it costs nothing; defending it costs the year.

## Steps

1. **Name the decision in one sentence.** What is about to change, and when.
   No decision, no brief: return to the caller.
2. **List the rules it touches** from `## Facts`, each with status, date and
   source. A draft is written as a draft. A topic with no fact is listed as a
   gap: "no verified fact on consumer withdrawal rights".
3. **Check exemptions before duties.** Size thresholds, sole-trader treatment,
   B2B-only sales. Name the fact each exemption rests on and the workspace line
   that says the business qualifies (`charter.md`, `offer.md`). An exemption
   you cannot tie to both is a question for the lawyer, not a conclusion.
4. **Mark claims to stop or soften,** when the trigger is published text. Quote
   the claim, name the rule or the missing proof, and hand the rewrite to the
   Brand Editor.
5. **Write three to six closed questions.** Each answerable yes or no, or with a
   date or a clause. "Does the consumer withdrawal right apply to a sole trader
   buying our package for their business?" is a question. "Are we compliant?"
   is not.
6. **List the documents to attach:** the draft contract, terms, the offer page,
   the data flow, by workspace path or as the founder must supply them.
7. **Ask the question the founder is avoiding:** what happens to the business
   if the answer to question one is no, and can the decision wait until the
   lawyer replies?

## Output

Write `drafts/legal/YYYY-MM-DD-<topic-slug>.md`:

    # <Topic> - legal brief - YYYY-MM-DD

    ## Draft
    Decision: <one sentence, and the date it ships>
    Rules this touches:
    - <rule> [<law | draft | guidance>; verified <date>; <source>] - applies because <workspace path: line>
    Exemptions to confirm: <rule, fact, workspace line>
    Claims to stop or soften: <quote> - <why>
    Questions:
    1. <closed question>
    Attach: <documents>

    ## Provenance
    Facts used: <note names>. Workspace: <paths read, with dates>.

    ## Sent

`## Sent` stays empty until the founder reports what they sent to the lawyer.
In the workflow result, `human_action` is "send this brief to your lawyer, or
decide to wait", and `gaps` lists every rule marked unverified or stale.

## Guardrails

Never state that a practice is legal, compliant or safe. Never draft a binding
clause as final text. Never weigh a legal risk against a commercial benefit:
that trade belongs to the founder after counsel. Never present a draft bill as
law. Never write `## Sent` from `## Draft`. See `guardrails`.
