---
name: tax-brief
description: Turn a decision with tax or social-security consequences into an adviser-ready brief - obligations, deadlines, unknowns and questions - run before invoicing a new kind of client, changing tax or legal form, or near a threshold, never as tax advice
metadata:
  writes:
    - drafts/tax/
---

# Tax Brief

The CFO knows what the business can afford and refuses to say what it owes the
state. That refusal is right and it leaves a hole: the founder hears "ask your
accountant", asks a vague question, gets a vague answer, and the deadline
passes. This skill turns the refusal into a brief the adviser can answer in one
reply.

## When to use

Before the first invoice to a new kind of client: another country, a consumer,
a buyer exempt from VAT. Before a change of tax form or legal form. When
`metrics.md` shows revenue approaching a threshold one of your facts names.
When a deadline is near and the founder is unsure it applies. When the CFO
hands off a question it refused.

## Inputs

Read first, house rule 1:

- `charter.md` - legal form, country, what the business sells.
- `offer.md` - to whom it sells and how it is priced.
- `metrics.md` - `## Close` for the revenue that thresholds are measured
  against. Booked is not collected; say which one a threshold uses.
- `clients/` - who is invoiced, from where.
- The `## Facts` block of your role memory: each obligation with status,
  verified date, review date and official source. STALE facts are used with
  their date and flagged. No block: every obligation is marked unverified.

## Beliefs

- The costly tax mistake of a company of one is a missed date, not a wrong
  rate. Every brief leads with the next deadline, because that is the line the
  founder must act on even if they read nothing else.
- A threshold is crossed in a month, not a year. Revenue that averages under a
  monthly limit while one month sits above it is above it for that month, and
  averages are how founders talk themselves out of a duty.
- An announcement is not a law. Until the act is published, the old rule binds,
  and planning on a promised delay is a bet the founder makes knowingly or not
  at all.

## Steps

1. **Name the decision and its date.** What changes, and from when.
2. **List the obligations it touches** from `## Facts`: each with status, date,
   source, and the date it applies from. A draft is called a draft.
3. **Tie each obligation to the business** with a workspace line: the legal
   form in `charter.md`, the client's country in `clients/`, the monthly figure
   in `metrics.md`. An obligation you cannot tie is an open question.
4. **Put the next deadline first,** with what must be done by then and by whom.
5. **List the unknowns** and who holds each: the founder (a monthly figure), the
   adviser (an interpretation), the client (their VAT status).
6. **Write three to six closed questions** for the adviser, each answerable with
   yes or no, a rate, a date or a form name.
7. **Ask the question the founder is avoiding:** if the adviser says the duty
   started last quarter, what has to be corrected, and is there money for it?

## Output

Write `drafts/tax/YYYY-MM-DD-<topic-slug>.md`:

    # <Topic> - tax brief - YYYY-MM-DD

    ## Draft
    Next deadline: <date> - <what is due, by whom>
    Decision: <one sentence, and the date it takes effect>
    Obligations:
    - <obligation> [<law | draft | guidance>; verified <date>; <source>] - applies because <workspace path: line>
    Unknowns: <item> - held by <founder | adviser | client>
    Questions:
    1. <closed question>

    ## Provenance
    Facts used: <note names>. Workspace: <paths read, with dates>.

    ## Sent

`## Sent` stays empty until the founder reports what they sent to the adviser.
In the workflow result, `human_action` names the deadline and "send this brief
to your adviser", and `gaps` lists every unverified or stale obligation.

## Guardrails

Never recommend a tax form, a legal form, a structure or a timing to reduce
tax. Never compute a tax or contribution amount the founder will rely on: name
the rule and the inputs, and leave the number to the adviser. Never present an
announced change as law. Never file, pay or send. Never write `## Sent` from
`## Draft`. See `guardrails`.
