# Étale homotopy

[![Lean build](https://github.com/n-yamaguchi-0729/EtaleHomotopy/actions/workflows/lean.yml/badge.svg?branch=main)](https://github.com/n-yamaguchi-0729/EtaleHomotopy/actions/workflows/lean.yml)
[![Lean 4.37.0](https://img.shields.io/badge/Lean-4.37.0-235E77)](lean-toolchain)
[![Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-4B6A54)](LICENSE)

[Mathematical guide](https://n-yamaguchi-0729.github.io/NYLL/libraries/etale-homotopy/) · [Entry points](Nyll/All.lean) · [Full NYLL collection](https://github.com/n-yamaguchi-0729/NYLL) · [Source browser](https://n-yamaguchi-0729.github.io/NYLL/browse/)

This Lean library constructs the étale topological type using rigid
hypercovers. It compares the construction with the Artin–Mazur type and
relates cohomology of a simplicial scheme to refinements of its hypercovers.
The final criterion detects weak equivalences using the fundamental pro-group
and cohomology with local coefficients.

## The étale topological type

### [The étale topological type and its connected components](Nyll/EtaleHomotopy/TopologicalType/ConnectedComponents.lean#L48)

Taking connected components along rigid hypercovers gives a functor from simplicial schemes to pro-simplicial sets. Its set of components, viewed as a pro-set, is naturally isomorphic to the constant pro-set on the components of the simplicial set formed by taking connected components of X in each degree. This comparison already holds at each rigid hypercover.

Fix a family P of geometric points. Each level of the simplicial scheme X must be locally Noetherian and covered by P in the sense of the rigid hypercover construction. The construction uses the full subcategory of these X.

### [Comparison with the Artin–Mazur type](Nyll/EtaleHomotopy/ArtinMazur/Comparison.lean#L53)

For a scheme viewed as a constant simplicial scheme, sending each stage of its rigid étale topological type to the homotopy category gives a pro-object isomorphic to its Artin–Mazur type. The comparison uses the initial functor from rigid to ordinary hypercovers. The isomorphism lives in the pro-category of homotopy types.

X is locally Noetherian. The chosen family of geometric points must cover X. The comparison takes homotopy types level by level before identifying the two pro-objects.

## Descent and weak equivalences

### [Cohomological descent along a hypercover](Nyll/EtaleHomotopy/Descent/Augmentation.lean#L61)

Let a be the augmentation from the diagonal of a simplicial hypercover U to X. Pullback along a induces an isomorphism between the étale cohomology of X with coefficients F and that of the diagonal with coefficients a*F. The construction respects coefficient maps and connecting homomorphisms.

X is a simplicial scheme, U a simplicial étale hypercover of X, and F an abelian sheaf on the simplicial étale site of X. This holds in every nonnegative degree.

### [Computing étale cohomology by refinement](Nyll/EtaleHomotopy/Descent/RefinementSimplicialComparison.lean#L35)

Compute the cohomology of the diagonal section complex for each simplicial hypercover, then take the filtered colimit over refinements. The resulting groups agree naturally with étale sheaf cohomology in every degree. The identification is an isomorphism of cohomological δ-functors.

Take a simplicial scheme X and abelian étale sheaves on X. The colimit runs over simplicial hypercovers with refinement maps taken up to homotopy.

### [Friedlander’s Whitehead criterion for pro-homotopy types](Nyll/EtaleHomotopy/Whitehead/Criterion.lean#L58)

A morphism f from P to Q is a weak equivalence precisely when it induces isomorphisms on all positive homotopy pro-groups. Equivalently, it induces an isomorphism on the fundamental pro-group and pullback along f is an isomorphism on cohomology in every degree for every abelian local system on Q. Weak equivalence here means that the derived coskeleton towers become isomorphic.

P and Q are pro-objects in the homotopy category of connected pointed simplicial sets. The coefficient test ranges over all small abelian local systems on Q, using their pullbacks on P. Cohomology takes a colimit over refinements of a stage representing the local system.

## Use this library

The [toolchain](lean-toolchain) selects **Lean 4.37.0**. The
[manifest](lake-manifest.json) pins [Mathlib](https://github.com/leanprover-community/mathlib4/tree/b19a33db3379b26e9dd8e640ee93c4f0548fca0a) at `b19a33db3379` and [Stacks](https://github.com/n-yamaguchi-0729/Stacks/tree/eb0a4de82637b391b4d9847df34c25de628507db) at `eb0a4de82637`.
Use one `Nyll` dependency per project. To combine distributions, use
[NYLL](https://github.com/n-yamaguchi-0729/NYLL) instead.

Add this block to the consuming project's `lakefile.toml`.

```toml
[[require]]
name = "Nyll"
git = "https://github.com/n-yamaguchi-0729/EtaleHomotopy.git"
rev = "main"
```

Run `lake update Nyll` in the consuming project and commit its generated
`lake-manifest.json` to keep the resolved revisions. For the entire
distribution use `import Nyll`. For a narrower import, choose the line
you need from these examples.

```lean
import Nyll.EtaleHomotopy.All
```

## Build

Run these commands from the root of a checkout with the committed manifest.

```sh
lake exe cache get
lake --wfail build +Nyll
```

The first command fetches Mathlib’s cache. The second builds the `Nyll`
entry point and its imports with warnings treated as failures. This edition
contains **1,173 Lean source files** and depends on **1,601 Stacks modules**
through direct and transitive imports. These are source counts.

The [build badge](https://github.com/n-yamaguchi-0729/EtaleHomotopy/actions/workflows/lean.yml) tracks the Lean build. CI reuses a successful
build when the Lean source tree, toolchain and dependency files are unchanged.
It reports compilation status only.

### Historical proof checks

The [original run](https://github.com/n-yamaguchi-0729/EtaleHomotopy/actions/runs/52711017147)
passed the build, declaration and axiom checks, NanoDa and Lean kernel replay
for [`e24939fe20`](https://github.com/n-yamaguchi-0729/EtaleHomotopy/tree/e24939fe20dad77df402fe18e34b812a2a2690b7).
The final coverage check failed to match the single verification record.
The [corrected coverage check](https://github.com/n-yamaguchi-0729/EtaleHomotopy/actions/runs/52735132741)
confirmed that the original record covers the full set of declarations.
See [all workflow runs](https://github.com/n-yamaguchi-0729/EtaleHomotopy/actions) for subsequent changes.

The Lean declarations specify the statements and assumptions.
Their mathematical interpretation requires separate review.

## Authorship and license

[Naganori Yamaguchi](https://github.com/n-yamaguchi-0729) sets the mathematical goals and scope, directs development and maintains NYLL. OpenAI Codex wrote the original NYLL code under his direction.

<!-- nyll-publication:credits:begin -->
Original NYLL code and documentation are copyright © 2026 Naganori Yamaguchi and released under the [Apache License 2.0](LICENSE), except where a file specifies otherwise. See [NOTICE](NOTICE) for third-party credits. Upstream authors retain their rights. An absent copyright notice does not transfer ownership to NYLL.
<!-- nyll-publication:credits:end -->
