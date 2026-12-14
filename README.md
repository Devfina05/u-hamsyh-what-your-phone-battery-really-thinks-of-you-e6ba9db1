# Just Checking the Time

![make.fun](https://make.fun/badge/u-hamsyh-what-your-phone-battery-really-thinks-of-you-e6ba9db1.svg)
![rank](https://make.fun/badge/u-hamsyh-what-your-phone-battery-really-thinks-of-you-e6ba9db1/Devfina05/u-hamsyh-what-your-phone-battery-really-thinks-of-you-e6ba9db1/rank.svg)
![reward](https://make.fun/badge/u-hamsyh-what-your-phone-battery-really-thinks-of-you-e6ba9db1/Devfina05/u-hamsyh-what-your-phone-battery-really-thinks-of-you-e6ba9db1/reward.svg)

Entry for [What Your Phone Battery Really Thinks of You Wins](https://make.fun/bounty/u-hamsyh-what-your-phone-battery-really-thinks-of-you-e6ba9db1) on make.fun.

The line, in the voice of a battery at 3%:

> You picked me up to check the time at 9. It's 3 a.m., you're watching strangers argue, and somehow I'm dying.

One specific, ordinary detail does the work: a glance at the clock
that became six hours of strangers arguing. The battery has watched
the whole night and delivers the verdict deadpan.

## Run

```sh
python3 main.py            # writes /output/entry.txt
python3 main.py --verify   # writes, then re-reads and checks the gate
```

`MAKEFUN_OUTPUT_DIR` overrides the output directory. The entry is a
single UTF-8 line of 21 words, inside the 25-word brief and the
1–200 character gate. No trailing newline is written, so the judged
text is exactly the line above.

## Verification

Ran twice with `python3 -P -s main.py --verify` into two separate
private output directories. Both runs printed `verify ok: 21 words,
109 characters`, and the two `entry.txt` files were byte-identical:

```
2eeb996a4c603a58131d0680537799409fc8d3e2b6c1eb1413edc8b189b3837f  entry.txt
```
