# Why is AI Slop so Frustrating to Read?

[原文链接](https://zonderlabs.com/slop)

AI slop is frustrating to read because language models are currently, ironically, bad at writing. The language aspect lags behind other capabilities like coding, for these other capabilities are 1) easier to optimize with straightforward rewards and 2) seemingly more economically appealing, at least in the short term.

There’s one type of slop that I casually refer to as casual slop, which includes most AI-generated social media posts and short videos. They’re annoying to come across. But they’re casual enough that there is no significant consequence if I fail to understand what they intend to communicate (there often isn’t much intention behind them anyway).

But I’d like to focus on a different type of slop here. It happens at work, in things I cannot simply scroll past, like a Slack message that I can tell is AI slop but have to decipher to move things forward, or a PR description written in Claudish.

1. The same ruler on both sides, and the gap is real but modest.
2. The shape of the defects is the better story than the height of the bars.
3. The ruler is a floor, and the report should say so.

![Claude Tzu portrait](https://private-us-east-1.manuscdn.com/sessionFile/Tbuy55iC9XHL4KZ0e5aApk/sandbox/hbNsrfxnLwC06iKtp2Y706-images_1795866322569_na1fn_L2hvbWUvdWJ1bnR1L21hcmtkb3duXzIwMjYtMTEtMjgvMDFfYXNzZXRzL2NsYXVkZS10enUtcG9ydHJhaXQ.webp?Policy=eyJTdGF0ZW1lbnQiOlt7IlJlc291cmNlIjoiaHR0cHM6Ly9wcml2YXRlLXVzLWVhc3QtMS5tYW51c2Nkbi5jb20vc2Vzc2lvbkZpbGUvVGJ1eTU1aUM5WEhMNEtaMGU1YUFway9zYW5kYm94L2hiTnNyZnhuTHdDMDZpS3RwMlk3MDYtaW1hZ2VzXzE3OTU4NjYzMjI1NjlfbmExZm5fTDJodmJXVXZkV0oxYm5SMUwyMWhjbXRrYjNkdVh6SXdNall0TVRFdE1qZ3ZNREZmWVhOelpYUnpMMk5zWVhWa1pTMTBlblV0Y0c5eWRISmhhWFEud2VicCIsIkNvbmRpdGlvbiI6eyJEYXRlTGVzc1RoYW4iOnsiQVdTOkVwb2NoVGltZSI6MTc5NzI5MjgwMH19fV19&Key-Pair-Id=K2QY5QTL8JSY6C&Signature=MEUCIQCWeVf9RwEFgF4Iw2n5r-rcg0wOyDiFkb7JbdKwWugqrgIgEXDMlgyKfDp~BcUZWeGID3599~4lj9iYeWFsaZT618A_)
— Claude Tzu

## Unclear communication

This type of slop adds mental burden to readers. Oftentimes, the ideas involved are already complex, and AI obscures them even more with confusing language.

Clarity in communication has been studied long before LLMs. In the classic writing textbook *Style: The Basics of Clarity and Grace*[1](#fn-1), Williams argues that clear writing is a responsibility we owe readers, and we should make our ideas no more difficult than they have to be. Today, AI owes clarity to the humans reading its outputs and pulling their hair out.

Clarity may seem subjective, but we found strong agreement among humans on what makes communication clear. This gives us a gold standard for measuring clarity. In this write-up, we use principles of clarity to identify and measure AI slop.

We compare AI and human writing across two types of communication: articles and coding discussions. The AI samples exhibit much higher rates of unclear communication than their human counterparts.

**Unclear Rate**

| Sample | Unclear rate |
| --- | ---: |
| AI articles | 54% |
| Human articles | 10% |
| Claude Code | 78% |
| Stack Overflow | 11% |

## The 3 Faults of AI Slop

To understand what makes AI writing unclear, we identified three recurring faults.

### 1. Hidden characters and actions

Each sentence is a mini story, where there are characters performing actions. There are two levels in a sentence: the story level and the grammatical level. Usually, the clearest version aligns the character with the subject, and the action with the verb.

| Story | Grammar |
| --- | --- |
| Character — who (what) is involved | Subject |
| Action — what do they do | Verb |

A duck walked up to a lemonade stand and asked, “Got any grapes?”

![A duck at a lemonade stand, asking for grapes](https://private-us-east-1.manuscdn.com/sessionFile/Tbuy55iC9XHL4KZ0e5aApk/sandbox/hbNsrfxnLwC06iKtp2Y706-images_1795866322569_na1fn_L2hvbWUvdWJ1bnR1L21hcmtkb3duXzIwMjYtMTEtMjgvMDFfYXNzZXRzL2R1Y2stbGVtb25hZGUtc3RhbmQ.webp?Policy=eyJTdGF0ZW1lbnQiOlt7IlJlc291cmNlIjoiaHR0cHM6Ly9wcml2YXRlLXVzLWVhc3QtMS5tYW51c2Nkbi5jb20vc2Vzc2lvbkZpbGUvVGJ1eTU1aUM5WEhMNEtaMGU1YUFway9zYW5kYm94L2hiTnNyZnhuTHdDMDZpS3RwMlk3MDYtaW1hZ2VzXzE3OTU4NjYzMjI1NjlfbmExZm5fTDJodmJXVXZkV0oxYm5SMUwyMWhjbXRrYjNkdVh6SXdNall0TVRFdE1qZ3ZNREZmWVhOelpYUnpMMlIxWTJzdGJHVnRiMjVoWkdVdGMzUmhibVEud2VicCIsIkNvbmRpdGlvbiI6eyJEYXRlTGVzc1RoYW4iOnsiQVdTOkVwb2NoVGltZSI6MTc5NzI5MjgwMH19fV19&Key-Pair-Id=K2QY5QTL8JSY6C&Signature=MEQCIALL7eJYCL50SrVgC6cufncrzFEvFF0VAHEIIcx0Nn-uAiAWsJh5Myy0EgkeYTKllJ9qmfpjzS7Sop2NqjyrhN3Oaw__)

[Source: The Duck Song](https://www.youtube.com/watch?v=MtN1YnoL46Q)

This alignment isn’t a strict rule. Sometimes, we intentionally move things around to achieve a different emphasis. However, AI writing often conceals characters and actions without a clear purpose.

A request for grapes was made upon the duck’s arrival at the lemonade stand.

In this sentence, we have to look past the grammatical subject, “request”, to identify the duck as the actual character of the story. Then, we also need to reconstruct the actions because “walked up” and “asked” are hidden in the nouns “arrival” and “request”.

### 2. Vague wording

Vague wording is the most common fault in Claude Code. It can take the form of ambiguous references, stacked nouns, or unsuitable word choices—all of which appear in human writing too. But AI has a particular failure mode, and that is strange combinations of words. AI seems to lack common sense about how people normally describe things.

The duck made a grape availability request as he arrived at the beverage retailer.

![A map with a dashed path from a duck pin to a retailer pin, under a grape request envelope](https://private-us-east-1.manuscdn.com/sessionFile/Tbuy55iC9XHL4KZ0e5aApk/sandbox/hbNsrfxnLwC06iKtp2Y706-images_1795866322569_na1fn_L2hvbWUvdWJ1bnR1L21hcmtkb3duXzIwMjYtMTEtMjgvMDFfYXNzZXRzL2R1Y2stcmV0YWlsZXItbWFw.webp?Policy=eyJTdGF0ZW1lbnQiOlt7IlJlc291cmNlIjoiaHR0cHM6Ly9wcml2YXRlLXVzLWVhc3QtMS5tYW51c2Nkbi5jb20vc2Vzc2lvbkZpbGUvVGJ1eTU1aUM5WEhMNEtaMGU1YUFway9zYW5kYm94L2hiTnNyZnhuTHdDMDZpS3RwMlk3MDYtaW1hZ2VzXzE3OTU4NjYzMjI1NjlfbmExZm5fTDJodmJXVXZkV0oxYm5SMUwyMWhjbXRrYjNkdVh6SXdNall0TVRFdE1qZ3ZNREZmWVhOelpYUnpMMlIxWTJzdGNtVjBZV2xzWlhJdGJXRncud2VicCIsIkNvbmRpdGlvbiI6eyJEYXRlTGVzc1RoYW4iOnsiQVdTOkVwb2NoVGltZSI6MTc5NzI5MjgwMH19fV19&Key-Pair-Id=K2QY5QTL8JSY6C&Signature=MEUCIQC2MGsy7sJETw-we~LbALjhXlHpldQ6EU0R~YC8vP80agIgTj4QI5jedozRKgIIBLm2uji94ztet2CNe3fg~7bWO-Y_)

It sounds absurd to call a lemonade stand a “beverage retailer”. I constructed this sentence on purpose, but didn’t exaggerate the fault. We encounter this in real work, where the concepts are more specialized and complicated. Here’s the sentence from Claude Code that inspired my absurd rewrite.

The database readiness check sits at the user-session entry boundary, before the authentication handler runs.

### 3. Empty statements and misplaced emphasis

Sometimes, we understand every word in the sentence, but still struggle to find the point.

Nothing else depends on anything but the result, so I’ll report as soon as the poll returns.

> click here to find the point

This sentence is understandable, but takes more than 10 seconds to process when a quick skim should be enough.

I’ll report the result when the poll finishes. Nothing else is pending.

We can even omit “nothing else is pending” for more concision, but now that the emphasis is placed correctly, it becomes a stylistic choice.

## Measuring Slop

These three faults form the basis of our clarity taxonomy, which we use to annotate writing. Below, we break down the same samples by fault to see how frequently each occurs.

**Unclear Rate by Fault**

| Fault | AI articles | Human articles | Claude Code | Stack Overflow |
| --- | ---: | ---: | ---: | ---: |
| Hidden Characters and Actions | 9% | 1% | 27% | 1% |
| Vague Wording | 25% | 4% | 60% | 7% |
| Empty Statements and Misplaced Emphasis | 27% | 6% | 30% | 4% |

While AI signatures like “delve” and em dashes are widely associated with “slop”, they are not what makes writing sloppy. Below, we compare our clarity measurements with AI detectors.

**AI-Generated Rate**

| Sample | AI detector² | Unclear rate |
| --- | ---: | ---: |
| AI articles | 99% | 54% |
| Human articles | 4% | 10% |
| Claude Code | 99% | 78% |
| Stack Overflow | 0% | 11% |

Below is an example of the clarity annotations. In the snippet, we are running LLM inference on GPUs. We ask Claude to examine the Triton code that speeds up inference, so we can reproduce it in CUDA. You can inspect the highlights to see what’s frustrating, or turn them off to read the response uninterrupted.

**Comments**

> read the triton sm90a code, make sure we can reproduce it

> ⏺ Done: the Triton code is read, and the CUDA clone reproduces it.
>
> … +33 lines (ctrl+o to expand)

Same algorithm, same numbers within ±2%, and the first CUDA-only knobs already buy 3 to 5% on qkv and unpooler M16. The one remaining warm-regime gap (o: 12.3 vs 7.9 µs) is purely stage depth, since the 10-stage instantiation exceeds this GPU’s 101,376-byte limit by 1 KB; 8 or 9 stages will close it. One negative finding: cp.async with an L2 evict-first hint is harmful on sm_120 (turns warm into cold) and crashed once, so it is out.

**What this settles.** Nothing was wrong with CUDA. The fat-CTA, TMA, cluster-reduction design was the wrong algorithm for this GPU, and the Triton structure (512 to 1024 small CTAs, thread-issued loads, 2 to 3 stages in flight) is now in CUDA with every knob exposed. That gives us a controlled vehicle: each change to it can be attributed, locally and then on the H200 where this same design (with wgmma swapped in, as Triton does) is the one that produced 1.2347x. Notes are in experiments/PLAN.md.

✻ Worked for 8m 49s

※ recap: Goal is a faster OKC dense kernel on the H200 (board best is v14 at 1.2347x); I just verified the CUDA clone of the Triton tactic reproduces it within 2% locally. Next: tune the clone’s CUDA-only knobs and lab-check it on the H200.

> ⏵⏵ auto mode on (shift+tab to cycle)

¹ Joseph M. Williams and Joseph Bizup, *Style: The Basics of Clarity and Grace*, 5th edition.

² We used IdeaLens to detect AI written content. Rajendhran et al., *IdeaLens: Detecting AI Ideas in Long-form Writing*.
