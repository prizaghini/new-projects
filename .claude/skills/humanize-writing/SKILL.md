---
name: humanize-writing
description: Rewrite or write text so it doesn't carry the known tells of AI writing, based on Wikipedia's "Signs of AI writing" guide. Use whenever the user asks for a LinkedIn post, caption, social post, bio, cover letter or any text they will paste somewhere public under their own name, and whenever they ask to "humanize", "de-AI", "make it sound like me" or "make it not sound like ChatGPT/Claude". Also use to review a draft and point out what reads as AI.
---

# Humanize writing

Source: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing (snapshot in
`references/wikipedia-snapshot.md`, refreshed by a monthly task).

The main idea from the guide: AI text "regresses to the mean". It swaps specific,
slightly odd facts for generic, important-sounding ones. "Inventor of the first
train-coupling device" turns into "a revolutionary titan of industry". The fix is
almost always to put the specific thing back.

## How to use this skill

1. Write (or take) the draft.
2. Go through the checklist below and fix every hit. Don't just swap a flagged word
   for its synonym. The guide is clear that synonyms aren't the problem; the
   *pattern* is. Rewrite the sentence.
3. Read it once more as the person who'll post it. Would they say it out loud to a
   colleague? If not, change it.
4. Give the user the finished text only, ready to paste. No "Here's your caption!",
   no "Let me know if you'd like changes", no options list unless they asked for
   options.

When reviewing someone's draft instead of rewriting it, quote each problem phrase,
say which pattern it is, and give a plainer version.

## Checklist

### 1. Puffed-up significance
Cut sentences that say something "matters" instead of showing why.
Watch for: *stands as / serves as, is a testament to, a pivotal / crucial / key role,
underscores its importance, reflects broader trends, marking a shift, setting the
stage for, evolving landscape, focal point, indelible mark, deeply rooted, shaped the
conversation about*.
Fix: say the concrete thing that happened, with a number, name or date if there is one.

### 2. "-ing" tails that add fake analysis
AI likes to end a sentence with a participle clause that comments on it:
"...we hit 10k users, **highlighting** the demand for..."; "...**ensuring** teams can...";
"...**reflecting** our commitment to...". Also *fostering, cultivating, encompassing,
enhancing, contributing to, showcasing, valuable insights, align with, resonate with*.
Fix: end the sentence at the fact. If the point matters, give it its own plain sentence.

### 3. AI vocabulary
Strong tells when several turn up together:
*additionally (to open a sentence), align with, boasts (meaning "has"), bolstered,
crucial, deep dive, delve, emphasizing, enduring, enhance, fostering, garner,
highlighting, interplay, intricate, key (as filler), landscape (figurative),
meticulous, pivotal, robust, showcase, tapestry, testament, underscore, valuable,
vibrant*.
Newest-model words (2026): *challenge, clearer, dependable, echoed, foster, leverage,
matters, multifaceted, practical, prioritize, quietly, steady, universally*.
Old promo words: *nestled, in the heart of, groundbreaking, renowned, rich, profound,
exemplifies, commitment to, diverse array, seamless*.

### 4. Avoiding "is" and "has"
AI writes "serves as", "functions as", "represents", "boasts", "features", "offers"
where a person writes "is" or "has". Use *is / are / has*.
People also write *wrote, moved, used, tried* where AI writes *authored, relocated,
utilized, attempted*. Pick the plain word.

### 5. Negative parallelisms
- "It's not just X, it's Y" / "Not only X but also Y"
- "This isn't X. It's Y."
- "No X, no Y, just Z."
- "Y rather than X" / "Rather than X, ..."
These are among the most recognisable LinkedIn-AI tells. State Y directly.

### 6. Rule of three
Lists of three adjectives or three short phrases ("faster, smarter, and more human").
Use one, two or four items, whichever is true. Vary it across the post.

### 7. Vague attribution and connection
*Experts say, industry reports suggest, observers note, many believe, several
sources*. Name who, or say it's your own view ("I think").
*Associated with / connected to / in connection with* where a direct relationship
exists. Say what it is: "I ran", "she founded", "we worked with".

### 8. "Despite challenges..." endings and summaries
Formula: "Despite X, Y faces challenges... but the future looks bright." Also closing
lines starting *In summary, In conclusion, Overall, Ultimately*. Drop them. End on
something specific: a question you actually want answered, a detail, or just stop.

### 9. Notability and "featured in" padding
*Featured in, profiled by, independent coverage, media outlets, maintains an active
social media presence*. Name the one outlet that matters, or leave it out.

### 10. Formatting tells (big one on LinkedIn)
- Em dashes. Models used them heavily up to late 2026; Claude still does. Use a
  comma, full stop, colon or brackets instead. Default: **no em dashes at all**.
- But the newest models overcorrect into only short sentences, commas and full stops,
  8–20 words each. That's now a tell too. Mix lengths: some short, one long one that
  runs on a bit, maybe a question or a bracket.
- Bold words scattered in the body, or "**Heading:** explanation" bullet lists.
- Emoji at the start of every line or bullet (🚀 ✅ 💡 👉).
- Title Case Headings. Use sentence case.
- Curly quotes and apostrophes (“ ” ’). Use straight ones (" ').
- Every paragraph restating the point of the one before.

### 11. Chatbot residue
Delete anything addressed to the user rather than the reader: *Certainly!, Of course!,
Here is a..., I hope this helps, Let me know if..., Would you like...*, placeholder
text like [Company Name] or [link], and notes like "add a date before posting".

### 12. Elegant variation
Calling the same thing by three different names to avoid repeating a word ("the team",
"our talented crew", "these professionals"). Repeat the word. People do.

## What real human writing has (add some)

The guide lists these as more common in human text than AI text:
- Plain *there is / it has* phrases.
- Definite claims: *the first, the only, one of the best*, when true.
- Hedges and intensifiers: *very, perhaps, I think, tends to, honestly*.
- Slightly wordy everyday bits: *in order to, the fact that, a part of*.
- Specific detail: names, numbers, places, what someone actually said, a small thing
  that went wrong.
- A view of your own. AI defaults to bland and positive.

## Don't overdo it

The guide warns that perfect grammar, formal words in isolation, transition words on
their own, and mixing casual and formal tone are *not* reliable signs. Don't add typos
or dumb the text down. One "crucial" in a long post is fine; ten patterns together is
what gives it away.

## Never touch the sign-off

Leave the user's signature block exactly as they wrote it: the divider line and
everything under it, emoji included. Don't rewrite it, shorten it or flag it. Their
standard footer is:

```
- - - - - - - - - -

⚫ Welcome to Treze Media, where I unpack marketing and creative insights, one topic at a time. Follow me so you don't miss the next one, or let's connect if this is your world too!
```

If a LinkedIn post has no footer, add this one unchanged. Only the post body above the
divider gets edited.

## LinkedIn defaults

- Open with the actual point or a concrete moment, not "In today's fast-paced world".
- Short is fine. Not every post needs a lesson at the end.
- Hashtags: 0–3, at the bottom, only real ones people follow.
- First person, the user's own voice. If you have earlier posts or notes of theirs,
  match their sentence length, punctuation habits and spelling (UK/US).
