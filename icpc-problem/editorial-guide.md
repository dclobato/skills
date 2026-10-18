# Editorial guide

Write `editorial.md` so a reader can discover, justify, and implement the solution using only the finalized `statement.md` and the editorial. Use the problem sketch's language for all prose and headings. The Portuguese headings below specify the structure; translate them when the problem uses another language. Match the depth to the difficulty without adding artificial discussion to elementary problems.

## Sources and specification

Use the finalized `statement.md` as the primary source. Establish the objective, allowed operations, constraints, guarantees, input/output format, tie rules, inclusive bounds, indexing, stopping conditions, modular arithmetic, and maximum values before choosing an algorithm. Resolve material ambiguities in the problem package rather than letting the statement, tests, and editorial disagree.

If the user provides a solution sketch, read it completely and distinguish demonstrated claims from intuitions or gaps. Correct mistakes without attributing your own proof or alternative to the supplied source. Identify meaningful changes of approach briefly.

If a video is supplied, consult available transcripts, subtitles, or video content and verify that it addresses the same problem. Automatic subtitles can corrupt variables, inequalities, and algorithm names. Preserve the useful reasoning while removing false starts and transcription errors. If the video cannot be consulted, disclose that briefly and continue from the statement and other sources; do not invent a video summary or attribution. The statement is sufficient when no supplementary source is provided.

## Development and verification

Before writing the final explanation, establish the model, invariant or recurrence, and an algorithm that respects the actual limits. Apply these checks where relevant:

- Explain how the constraints lead to the algorithm and derive the transition, formula, greedy rule, or data structure it needs.
- Supply implementable details: states, base cases, processing order, updates, queries, combination rules, sentinels, and boundary handling.
- Prove correctness through an appropriate argument such as induction, exchange, parity, coverage of cases, or matching bounds. Experiments can help discover a property but do not replace its proof.
- Distinguish necessary conditions from sufficient ones. Justify approximation error or skipped ranges before claiming an exact answer.
- Analyze all stages and parameters, including reading, sorting, repeated queries, deduplication, preprocessing, recursion, and output. Separate auxiliary memory from input storage when useful.
- Bound intermediate values as well as the answer. Identify sufficient numeric types and promotions before multiplication. Do not rely on undefined signed overflow.

Reproduce the first two generated cases with explicit calculations. For nontrivial properties, delicate optimizations, or corrected algorithms, compare against an independent reference on small instances. Compare the efficient and slower implementations where feasible, using exhaustive cases or reproducible random cases and relevant boundaries. Correct discrepancies before presenting the solution as established.

Check that the proof, pseudocode, Python and C++ solutions, generator, and expected outputs use the same conventions and implement the claimed behavior. In geometry, check degeneracies and counting conventions; for ASCII output, compare exact characters and spaces; for enumeration, distinguish counting distinct objects from counting constructions. Include these concerns only when applicable.

If a correctness gap remains unresolved, identify it explicitly rather than presenting a complete, proven result. Do not claim judge acceptance, measured performance, time-limit failure, or test execution without evidence.

## Required section order

Use the following order. Do not leave empty placeholders or add video sections when no video was provided.

### Title and identification

Use `# <letter, if any> — <title>` or `# <title>`. Add contest/year only if known. Link to the package's `statement.md` with a relative link. Identify any supplied solution sketch when it is a source.

### Solution or video synthesis

Use `## Síntese do vídeo` only when a supplied video was consulted; otherwise use `## Síntese da solução`. Summarize the central reduction in a few sentences, identify ideas from a supplied sketch, and distinguish your alternatives from the source's approach. Do not invent attribution to a missing or unconsulted source.

### Understanding the problem

Use `## Entendendo o problema`. Restate the goal, data, allowed operations, answer conditions, and relevant limits. Remove narrative details that do not affect the model, preserve the exact rules, define notation before using it, and clarify likely ambiguities.

### Algorithmic solution and correctness

Use `## Solução algorítmica`. Lead from the key observation to the complete algorithm. Use subsections when helpful and give pseudocode detailed enough to implement without hiding the hard step in an undefined function. A formula and a few pseudocode lines suffice for elementary tasks.

Include `### Por que funciona` to connect the algorithm to the specification. Lemmas may be proved earlier next to their formulas; use this subsection to complete the global argument. Separate correctness guarantees from implementation choices.

### Complexity analysis

Use `## Análise de complexidade`. Define the parameters and give time and space bounds, explaining factors and amortized costs. Do not substitute an operation-count estimate or a promise of acceptance for analysis. If alternatives are included, identify which bound belongs to each one.

### Simpler approach

Use `## Por que uma solução mais simples seria ruim?`. Analyze the natural naive approach, giving its cost or a counterexample to an incorrect idea. If the direct solution is already optimal, state that honestly. Do not invent an infeasible alternative or a false complexity claim to justify the slower implementation. Explain an alternative that also works as such, and report any unresolved mismatch with the package's requirement for a slower solution.

### Examples and cautions

Use `## Exemplo e cuidados`. Work through the first two generated cases with decisions and intermediate values. Identify them as package tests, not official examples copied from an external source. Explain the algorithm here; the separate `tests/explanation/01.txt` and `02.txt` remain solution-free explanations of why their inputs yield their outputs. Do not add examples to `statement.md`.

Include only relevant cautions: indexing, ties, zero values, duplicates, limits, numeric types, precision, recursion depth, and output formatting. Ensure the examples and pseudocode follow the same conventions.

### Original video, when supplied

End with `## Vídeo original` and a descriptive link when a video URL was supplied. If consultation failed, say so beside the link without attributing content to it. A Markdown solution sketch alone does not justify a video section.

## Final review and delivery

Read the editorial as someone who has only the statement and editorial. Confirm that the difficult reasoning is explained, notation and bounds agree, links resolve within the generated package, formulas and code blocks are well formed, and meaningful output spaces are preserved. Keep each Markdown prose paragraph on one source line, separated by blank lines.

Deliver the package and a concise message identifying its path, what was produced, and checks actually run. Report remaining source, correctness, or validation limitations. Keep detailed test logs outside the editorial; the proof must stand on its own.
