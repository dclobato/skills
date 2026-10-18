---
name: icpc-problem
description: >-
  Turn a problem sketch into an ICPC-style competition package with a
  statement, editorial, efficient and slower Python/C++ solutions, and
  generated input/output tests. Use when explicitly asked to create or
  refine a complete competition problem. Not for standalone editorial
  requests without a competition package.
---

User will provide a sketch of statement for a problem he wants to refine and use on a ICPC-like programming competition.

A ICPC-like problem usualy have the following four core sections:

* Problem Legend (Background): A narrative wrapper or fictional scenario that introduces the core task. (Nlogland/Nlogônia for city, Alice and Bob/Bernardo for people...)
* Input Specification: Details the format, constraints, types, and value ranges of the input data.
* Output Specification: Explains how the program must format and print the expected results.
* Constraints: Defines the strict upper and lower bounds for variables, execution time limits, and memory limits. Sometimes, constrains are inline with input specification

You should create five main artifacts on a separate directory named against the problem (use a slugfy version of the problem name):

* statement.md: a markdown file with the problem statement with the four core sections. You can use inline LaTeX syntax 
for equations and math-language; see `./statement-sections.md` for how to organize the sections

* editorial.md: an official explanation and solution guide. Before writing it, read the self-contained [editorial guide](editorial-guide.md) in this skill. See [editorial-sample.md](editorial-sample.md) for a small example of the required structure.

* solution.{py|cpp}: source code in Python 3.14 and C++ that solves the problem with the best complexity for time and/or space (e.g. O(n log n))

* bad.{py|cpp}: source code in Python 3.14 and C++ that solves the problem but is implemented with a worse complexity than the best expected (e.g. O(n^2))

* case-generator.py: source code in Python 3.14 for a source code generator that will be used as input for the solution. 
Generator must produce, at least, 20 test cases unless user asks for a different number of test cases on statement 
sketch. Each test cases must be numbered (01, 02, ...) and must have a .in file (tests/01.in) with the input that will be 
read by solution.{py|c} via stdin, and a .out file (tests/01.out) with the expected output for that given input. Files 
created by case-generator.py must be saved on a new directory, tests, inside the problem directory

Language should be the same used in the problem sketch (pt-BR, en-US...). Do not add examples or test cases inside the 
statement.md file.

solution.{py|c} must use the most efficient data structure and/or algorithm for solving the problem, while bad.{py|cpp}
must use a less efficient data structure/algorithm for solving the problem. The idea is to have two solutions: one that
gets an accepted verdict, and other that would solve the problem, but gets a time limit or memory limit exceeded verdict.

Some of the generated test cases must exercise the limits of the problems (input expects up to 100 chars? create a test 
case that provides 100 chars for input; numbers up to 10^9? Put 10^9 on some test case...). First two test cases must be 
very simple test cases (small values, small number of repetions, and so on...) and for these two test cases you must 
create tests/explanation/01.txt and tests/explanation/02.txt markdown + latex-math files that explains why the given
input produces the expected output. Becareful to not provide the solution or give hints on how to solve the problem
(which algorithm or data structure fo use) for the problem during the explanation. For the explain  files, adopt a prose
style, without bullets or itens.

## Editorial model

Follow the local [editorial guide](editorial-guide.md) for development, verification, section structure, and final review. The finalized `statement.md` is the primary source, and the output is `editorial.md` inside the problem directory. A PDF is not required. All editorial guidance and examples are included in this skill's directory.

The package's implementations, generator, and tests remain required. Write all editorial prose and headings in the problem sketch's language. Use the first two generated cases as worked examples, identifying them as package test cases. Unlike `tests/explanation/01.txt` and `02.txt`, the editorial must explain the algorithm and may reveal the solution. Keep examples out of `statement.md` as required above.

All Markdown files must keep each paragraph on a single line on the file, and must be an empty line between paragraphs.
