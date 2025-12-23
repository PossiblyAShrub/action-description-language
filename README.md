# Conditional Planning in ASP

This is a reproduction of (Tu et al. 2007).

The components are as follows:
- A custom "action description" DSL for describing conditional planning problems
- A action description to clingo ASP compiler

## Getting started

Prerequisites: you will need python3 with the venv module,
[oils-for-unix (OSH/YSH)](https://oils.pub) and [clingo](https://potassco.org/clingo/).

1. Create and activate the built-in virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install the runtime dependencies

```bash
pip install -r requirements.txt
```

3. Download antlr (scoped to this project folder) and build the grammar

```bash
scripts/install-antlr.sh
scripts/build-grammar.sh
```

4. Compile an example problem and solve it with clingo

```bash
bin/compile examples/window.adl | clingo -c h=2 -c w=3
```

The output should look like:

```
$ bin/compile examples/window.adl | clingo -c h=2 -c w=3
clingo version 5.8.0
Reading from stdin
Solving...
Answer: 1 (Time: 0.097s)
occ(check,1,1) br(closed,1,1,3) br(open,1,1,2) br(locked,1,1,1) occ(flip_lock,2,3)
SATISFIABLE

Models       : 1+
Calls        : 1
Time         : 0.097s (Solving: 0.00s 1st Model: 0.00s Unsat: 0.00s)
CPU Time     : 0.008s
```

## References

Tu, P., Son, T., and Baral, C. 2007. Reasoning and planning with sensing
actions, incomplete information, and static causal laws using answer set
programming. Theory and Practice of Logic Programming 7, 4, 377–450.

## License

All the code in this repository has been made available under an MIT License.
See [LICENSE](./LICENSE) for details.
