# B15: Community post draft (for you to post; B14)

**Goal:** get at least one real voice saying that moving startup and recovery from SLM to QPLMS is a concern. This covers our weakest point in judging, "who needs this?".

**Rules for using replies**
- Quote someone in the pitch only with their permission. Otherwise, paraphrase without naming them ("a QNX integrator told us…").
- Don't edit a quote to make it stronger. If nobody replies, we say "demand inferred from QNX's own migration guidance", as we do now.
- Copy every reply, with its link and date, into `hack/research/community-replies.md`.

**Where to post** (best first)
1. QNX community forum or Discord, if your QNX Everywhere account gives you access.
2. LinkedIn, as a post from you. Tag #QNX and #embedded. Don't tag people you don't know.
3. Reddit r/embedded (check the subreddit rules on surveys first).

---

## Version A: forum or Reddit (about 120 words)

**Title:** Moving from SLM to QPLMS on QNX 8: how do you check that recovery still behaves the same?

> I'm building an open-source tool for the QNX hackathon and want to check that I'm solving a real problem.
>
> QNX 8.0.5 adds QPLMS, and HAF/HAM are being phased out in its favour. If your system currently uses SLM for startup and restarts, the move means rewriting the config by hand. Dependency types, defaults and restart policies differ between the two.
>
> For those who've done or planned this migration:
> 1. How do you check that the new config recovers the same way when a service crashes or restarts, not just that it boots?
> 2. What part worries you most?
>
> Any answer helps, even "we haven't looked at it yet". I won't quote anyone by name without asking.

## Version B: LinkedIn (about 80 words)

> Working on a QNX hackathon project: a tool that converts SLM startup configs to QNX's new QPLMS launcher and then runs both on a real QNX target to check that services recover the same way after a restart.
>
> Question for QNX engineers: when you migrate a launcher config, how do you check that recovery behaviour didn't change? Boot tests won't catch it.
>
> Replies or DMs welcome. I won't quote anyone without permission. #QNX #embedded #automotive
