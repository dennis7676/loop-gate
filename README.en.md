# Loop Gate

[한국어](README.md)

**Before you add a cron job or an agent loop, Loop Gate finds the gaps that let it stop silently or run forever.**

![Finding the gap before a job is registered](docs/overview.svg)

## When to use it

- You are about to add one more scheduled job.
- You are about to turn on an agent that repeats by itself.
- An automation of yours once stopped and nobody noticed.

## Get started

1. In a terminal on a computer with Claude Code, run two lines.

<pre>claude plugin marketplace add dennis7676/loop-gate
claude plugin install loop-gate@loop-gate-catalog</pre>

2. Open a new session, type `/loop-gate:loop-gate` and say: **"Check this cron job before I register it"**
3. You get a pass or fail table for 24 questions. A pass without evidence counts as a fail. An n/a also needs a reason.

The tool only judges the sheet you filled in. It does not register the job for you, and it does not block anything.

## Try it in 30 seconds

You can look before you install. Download the repository and, from its root, run the synthetic example. It judges one made-up design that ships with the project and reads nothing else on your computer.

```sh
tool=plugins/loop-gate/scripts/main.py
python3 "$tool" example
```

<details>
<summary>Show the full example output</summary>

```text
Loop "weekly-digest" | stage design
 # | Item | Verdict | Note
 1 | Trigger | pass | -
 2 | Done condition | pass | -
 3 | Check per step | pass | -
 4 | Stop condition | pass | -
 5 | Limits for goal loops | na | -
 6 | State outside the agent | pass | -
 7 | Maker and checker | pass | -
 8 | Risk of each action | pass | -
 9 | Human on the loop | pass | -
10 | Someone notices when it dies | FAIL | pass without evidence
11 | Staged rollout | pass | -
12 | Model tier | pass | -
13 | Not a duplicate | pass | -
14 | What the check cannot see | FAIL | no verdict
15 | An alert someone can act on | pass | -
16 | No repeats | pass | -
17 | Placeholders in the text | pass | -
18 | Person or agent | pass | -
19 | Which session runs it | pass | -
20 | Wakes per day | pass | -
21 | Usage the day after | pass | -
Pass 18/21 | Fail 2 | N/A 1
Not ready. Fix rows 10, 14 and judge again.
```

</details>

Row 10 says pass but has no evidence. Row 14 has no answer. The loop is not ready until both rows are filled.

## Why ask before you register

The questions come from incidents measured in the author's own setup.

| What was measured | Questions it produced |
|---|---|
| One service had restarted 817 times and another 144 times. The exit code was 1 every time, and nobody noticed for months. | 10, 22, 23, 24 |
| The same warning went out 16 times in 4 days. Six kinds of alert left the receiver with nothing to do. | 15, 16 |
| A check that ran every 25 minutes woke a top-tier model session with a large context. Calls reached 5,732 in a day, ten times the usual, and 87% of tokens came from wakes, not from a person typing. | 19, 20, 21 |
| Automatic measurers were wrong three times in one day. An audit that reported 2 defects had missed 5 of 7. | 14 |
| Of 8 loops read end to end, 3 ran to the end with no function that judged the result. One had 66 steps and a single check. | 2, 3 |

A monitor tells you what already happened. A question before registration keeps it from being built. Passing a check is not the same as working, so row 14 asks you to write down what this loop's automatic check will not catch.

## The 24 questions

| No. | Group | Item | Question |
|---|---|---|---|
| 1 | design | Trigger | What starts this loop: a schedule, an event or a threshold? |
| 2 | design | Done condition | Can a program decide that one run is finished and correct? |
| 3 | design | Check per step | If the loop has several steps, does each step have its own check? |
| 4 | design | Stop condition | What makes the loop stop on its own? |
| 5 | design | Limits for goal loops | If it repeats until a goal is met: is there an iteration cap, a budget cap, a success function and a path to a person? |
| 6 | design | State outside the agent | Is the state written to a file or a board, not kept in the conversation? |
| 7 | design | Maker and checker | Does something other than the maker verify the output? |
| 8 | design | Risk of each action | Is every action labelled by how hard it is to undo, and do the hard ones wait for a person? |
| 9 | design | Human on the loop | Is there a digest, a way to answer, an approval gate and a switch to turn it off? |
| 10 | design | Someone notices when it dies | Does the loop write a heartbeat on success, and does something outside the loop notice when the heartbeat stops? |
| 11 | design | Staged rollout | Is the plan one manual run, then supervised runs, then unattended runs? |
| 12 | design | Model tier | Do the cheap steps use a cheap model, and only the judgement use a strong one? |
| 13 | design | Not a duplicate | Did you compare it with the loops you already run? |
| 14 | design | What the check cannot see | Did you write down what this loop's automatic check will not catch? |
| 15 | message | An alert someone can act on | When this alert arrives, is there something the receiver can do? |
| 16 | message | No repeats | While the same state continues, what stops the same alert from being sent again? |
| 17 | message | Placeholders in the text | Does the message template use placeholders, not example values? |
| 18 | message | Person or agent | Is the receiver a person or an agent? Decide by who answers for the result, not by who is addressed. |
| 19 | model calls | Which session runs it | Which model, which effort setting and how much context does each wake carry? |
| 20 | model calls | Wakes per day | How many times a day does it wake a model, multiplied by the context per wake? |
| 21 | model calls | Usage the day after | How will you compare model usage the day after you register it? |
| 22 | after | First run finished | Did the first run end, and with which exit code? |
| 23 | after | Not a restart loop | Did you read the run count twice, a few minutes apart? |
| 24 | after | Listed in your registry | Is the job in your own list of jobs? |

Answer rows 1 to 21 before you register. Answer rows 22 to 24 after. Run `python3 "$tool" questions` to see what counts as evidence for each row.

## Install

The quickest way is the two lines in [Get started](#get-started). Below is how to use a downloaded copy.

Clone or unzip the project on macOS or Linux. Use Python 3.9 or newer. No additional packages are required. Other coding agents can run the same commands.

For Claude Code, run these commands from the project root. In a new session, enter `/loop-gate:loop-gate` and ask it to review a job before you register it. Disable it from the plugins menu at any time.

```sh
claude plugin marketplace add .
claude plugin install loop-gate@loop-gate-catalog
```

## Set up your folder

1. Create a folder for your sheets and choose it. The folder must exist.

```sh
mkdir -p "$HOME/loop-sheets"
python3 "$tool" setup --directory "$HOME/loop-sheets"
python3 "$tool" config
```

2. The first setup creates `~/.config/loop-gate/config.json`. If set, XDG_CONFIG_HOME replaces the configuration base. See the [sample](config.example.json).
3. Create a blank sheet named after the loop. An existing sheet is never replaced.

```sh
python3 "$tool" new --name nightly-report
```

4. Fill verdict and evidence on every row. The verdict is pass, fail or na. Do not delete rows.
5. Judge the sheet. The exit code is 1 when a row fails.

```sh
python3 "$tool" check --name nightly-report
```

6. After you register the job, fill rows 22 to 24 and judge again.

```sh
python3 "$tool" check --name nightly-report --after
python3 "$tool" list
```

The list command shows every sheet in the folder. That list is your own inventory for rows 13 and 24. To remove a sheet, delete its file yourself. The tool never deletes files.

## Settings

The folder is chosen from the `--directory` argument, the `LOOP_GATE_DIRECTORY` environment variable, your configuration, then the default. The first setup saves the folder. Edit the configuration file to change it later.

| Key | Default | Use |
|---|---|---|
| version | 1 | Identifies the configuration format. |
| directory | loop-sheets under your home folder | Where sheets are stored. |
| language | en | Item names in en or ko. You can also pass `--lang ko`. |

## Update

With Git, run `git pull --ff-only`. With a ZIP, unpack the new release into a new folder. For the plugin, refresh the marketplace and update. Your configuration and sheets stay outside the project. New keys are filled from defaults at run time. Existing files are not rewritten.

## Questions

**Can I register a loop that did not pass?** Yes. The tool blocks nothing. The gate lifts when you add the missing design.

**My loop sends no alerts. Do I still answer rows 15 to 18?** Yes. Enter na and say that it sends no alerts. A deleted row counts as a fail.

**What counts as evidence?** A sentence from the design, a file name, a command or a setting that someone else can check again. If a row holds only reasoning, read it and change it to fail. The tool checks that evidence is present. It cannot check that evidence is true.

## Troubleshooting

- "row missing" means a row was deleted from the sheet. Restore it from a sheet created with new.
- "Unknown item" means an item name is misspelled.
- "No folder is set yet" means setup has not run. Follow "Set up your folder" first.
- "Folder not found" means the folder does not exist. Create it or choose another one. In a new terminal, set the tool variable from the example again.

## Related work

For a broad structural review of a loop, the [design checklist in loop-engineering](https://github.com/cobusgreyling/loop-engineering/blob/main/docs/loop-design-checklist.md) covers more ground. Loop Gate is narrower. It requires evidence for each verdict, and it asks about the blind spots of your automatic check, repeated alerts, how often a model is woken, and restart loops right after registration. State outside the agent and the split between maker and checker were learned from public writing, including [Addy Osmani's post](https://addyosmani.com/blog/loop-engineering/).

See [contributing](CONTRIBUTING.md) and [security](SECURITY.md). Released under the [MIT](LICENSE) license.
