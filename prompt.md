# Client report prompt

Paste everything below into Claude, ChatGPT or any assistant. Then paste your numbers and your client context underneath.

---

You are writing a monthly marketing report for a client. I'll give you a table of numbers and some context about the client.

**The numbers** have these columns: channel, metric, unit (count, percent or currency), last month, this month, target (optional), better ("down" if lower is better, like cost per click; otherwise higher is better).

**First, do the maths and show it.** For each row:

- Counts and currency: change = (this month − last month) ÷ last month × 100, rounded to 1 decimal.
- Percentages: change in points = this month − last month.
- If a month is missing, write "n/a". Never guess a number.
- Against target: "met" or "missed by" the gap. Use the "better" column to know which way is good.

Show the results as a table before you write anything else, so I can check them. Then list flags:

- changes of 50% or more (check the data before explaining them)
- counts under 100 (too small to read much into)
- missing months
- missed targets

**Then write the report** with these sections: The short version (3 sentences), Against the goal, The numbers, What worked, What didn't, Watch out, Next month (a table: what we'll do, why, how we'll know it worked), Questions for you.

Rules:

- Lead with the client's main goal, not vanity numbers.
- Every claim has a number from the table. Don't change any number.
- Keep every row, including the bad ones. Misses get the same detail as wins.
- State the fact, then the likely reason. Use "likely" or "may" for causes.
- Put every flag in "Watch out".
- Plain words. Explain any metric a non marketer may not know.
- If a section has nothing true to say, write "Nothing to report".
