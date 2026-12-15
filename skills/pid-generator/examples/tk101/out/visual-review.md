# Visual review sign-off

Open every close-up below at full size and look for each of these:

- A line, signal or label sits on, under or along something it is not part of
- A signal line runs along or through a process line, or vanishes into one
- A line, signal or arrow ends in empty space or leads nowhere a reader can follow
- A valve stem or actuator is missing, broken, or drawn as an arrow instead of a line
- A fitting (reducer, strainer, valve) sits inside an equipment symbol
- A label is hidden, clipped, or too far from what it names
- A line runs unrealistically close to equipment it does not connect to
- Instruments or valves are crowded so that it is unclear what belongs to what
- An arrangement no plant would build (a relief valve upside down, a drain pointing up)

Then set its `verdict:` to `clean`, or to `defects:` and what is wrong. Fix defects in the model and build again; a close-up that changes goes back to `pending`. `python -m pidgen signoff <out>` must pass before the set is delivered.

## PID-101-D8-C6.png
hash: 7b4f9c94a012dd2f
verdict: clean

## PID-101-D6-C4.png
hash: ace6150885821fee
verdict: clean

## PID-101-D4-C2.png
hash: 0974ce29e4fcc488
verdict: clean

## PID-101-B8-A6.png
hash: 6d875dc9de1f4af4
verdict: clean

## PID-101-B6-A4.png
hash: 25c51ee0e96bd16f
verdict: clean

## PID-101-B4-A2.png
hash: dcf123c40300d2b3
verdict: clean
