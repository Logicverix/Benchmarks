# Logicverix benchmark

Can an AI model find every broken business rule in a C# code base, and does a static analyser help it?

This benchmark compares three ways of checking the same code against the same rules:

1. **Logicverix alone**, a static analyser that follows values through C# code, with no AI model
2. **Claude Opus 5.6** (low effort) with the rules
3. **Claude Opus 5.6** (low effort) with the rules and Logicverix, connected as an MCP server

## Results

18,382 lines of C#, 198 rules, 129 violations to find. One run each, on 26 December 2026.

| | Logicverix alone | Opus 5.6 low + rules | Opus 5.6 low + rules + Logicverix |
|---|---|---|---|
| Violations found | **129 of 129** | 128 of 129 | **129 of 129** |
| False alarms | **0** | 1 | **0** |
| Time | **about 9 s** | 6 min 45 s | 59 s |
| Model cost | **none** | $3.08 | $0.64 |
| Input tokens (cached included) | **0** | 766,302 | 139,159 |
| Output tokens | **0** | 53,930 | 6,695 |

**With Logicverix, Claude was about 7 times faster and cost about a fifth as much.** Accuracy was close to a tie: one miss and one false alarm in a single run could be chance.

Claude added no findings to what Logicverix reported by itself, because the rules were already in Logicverix's format and every input value was in the code.

The two mistakes Claude made without the tool:

- **Missed:** `theatre.Open` in `Case313`, which ends at -10.
- **False alarm:** `museum.Open` in `Case042`, reported as -5.97. It really ends at 10.03.

## What is tested

The code is a made-up back office: 594 files, with 330 `CaseNNN` methods as entry points. Values pass through loops, rate tables, interfaces and several services before they reach a rule, and many of the clean cases only just pass. There are no comments or names that give a bug away.

A rule looks like `museum.Open >= 0`. It is about the value at the end of a case. A violation is one case together with one property that breaks its rule.

The answer key comes from building and running the program and recording the values each case ends with. Cases were chosen by those values, never by what an analyser reports.

## How the runs were done

- Each Claude run was a new headless Claude Code session (2.1.358, model `claude-opus-5-6`, effort `low`) with no project notes or memory.
- Both could only read and search files. Neither could run code, and neither was given the answer key.
- Both got the same task and rules, and were told that a wrong report counts as much as a missed one.
- The run with Logicverix was also told to rely on its report and to open the code only where the report left something unsure.
- Cost is what Claude Code reported at list prices. Most input tokens were read from the cache, which is cheaper.
- The Logicverix time includes starting it and loading the project. Two later runs through its command line took about 13 s on the same machine and gave the same count.

