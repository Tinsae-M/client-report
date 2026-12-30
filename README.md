# client-report

A [Claude Code](https://claude.com/claude-code) skill that turns a month of marketing numbers into a plain, honest client report.

![client-report turns a CSV of campaign numbers into a monthly client report](assets/banner.png)

Give it this month's numbers, last month's numbers and the client's goal, and it will:

1. **Do the maths with a script:** change for every metric, progress against each target, and flags for anything that needs care.
2. **Write the report:** the short version first, then what worked, what didn't, what to watch and what happens next month.
3. **Check itself:** every number in the text must match the script, and the short version must include the biggest problem, not just the wins.

No made up numbers. The AI writes the words; a script does the arithmetic.

## Why this exists

Monthly reports take hours, and many end up as a wall of screenshots, or a list of wins with the misses quietly left out.

I've run social and LinkedIn operations for agency clients for years. The reports clients actually read are short, lead with their goal, and are honest about what didn't work. This skill writes that report, and keeps the maths out of the AI's hands.

## See it work

The [`examples`](examples) folder runs client-report on a made up B2B software company:

- [`metrics.csv`](examples/metrics.csv): the numbers going in
- [`context.md`](examples/context.md): the client's goal and what changed this month
- [`report-december-2026.md`](examples/report-december-2026.md): the finished report

## Requirements

- [Claude Code](https://claude.com/claude-code)
- A Claude account with access to Claude Code, which may need a paid plan. The skill itself is free under the MIT licence.
- Python 3. Check it's there by running `python3 --version`; it comes with macOS and most Linux systems
- Your numbers in a CSV (see the format below)

## Install

```bash
git clone https://github.com/Tinsae-M/client-report.git ~/.claude/skills/client-report
```

Already installed? Get the latest version with:

```bash
cd ~/.claude/skills/client-report && git pull
```

Restart Claude Code and `/client-report` is available as a slash command.

## Usage

In Claude Code:

```
/client-report
```

Then give it the path to your CSV and a few lines about the client. It saves `report-[month].md` in your folder and shows the short version in chat.

### The CSV format

```
channel,metric,unit,last_month,this_month,target,better
LinkedIn,Website clicks,count,620,1040,800,
Email,Open rate,percent,41.0,38.5,40,
Paid search,Cost per click,currency,1.30,1.40,1.20,down
```

- `unit`: `count`, `percent` or `currency`
- `target`: optional, leave it empty if there isn't one
- `better`: write `down` when lower is better (cost per click, spend against a budget); leave it empty otherwise

Not reporting in US dollars? Add `--currency AED` (or EUR, GBP and so on).

If any row has a problem, such as a value that isn't a number, the script stops and lists every row to fix. It never quietly drops a row.

You can also run the maths on its own:

```bash
python3 scripts/compare.py "your numbers.csv" --currency AED
```

## Not using Claude Code?

Copy [`prompt.md`](prompt.md) into Claude, ChatGPT or any assistant, paste your numbers and context underneath, and you'll get the same report. Check its maths table before you use it.

## How it decides

**Goal first.** The report opens with the client's main goal, not the biggest vanity number.

**Every claim has a number.** "LinkedIn did well" doesn't make it in. "Website clicks rose from 620 to 1,040" does.

**Bad news stays in.** Every row stays in the table, and misses get the same detail as wins.

**Causes are "likely", not certain.** A result in the same month as a change isn't proof the change caused it.

**Weak data gets flagged.** Big swings, tiny numbers and missing months go under "Watch out".

Keep real client data private. Use the skill in your own folder and never commit client numbers to a public repo.

## Repo structure

```
client-report/
├── SKILL.md                         # the skill prompt Claude Code reads
├── prompt.md                        # the same instructions for any assistant
├── scripts/
│   └── compare.py                   # does the maths, flags weak data
├── templates/
│   └── report.md                    # the sections every report fills in
├── examples/
│   ├── metrics.csv                  # sample input
│   ├── context.md                   # sample client context
│   └── report-december-2026.md      # sample output
└── README.md
```

## License

MIT. See [LICENSE](LICENSE).

Built by [Tinsae M.](https://github.com/Tinsae-M), Growth and Marketing Operations.
