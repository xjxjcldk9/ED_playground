# CLAUDE.md

## Plots and diagrams

- When asked to plot something or insert a diagram, draw it in TikZ (or pgfplots) directly in the LaTeX if possible.
- Use Python only when the figure is too complicated for TikZ. Put the script in `code/` (e.g. `code/probX.Y.py`) and include the resulting figure from `latex/fig/`.

## Coding problems

- For problems that need code (numerical solutions, simulations, etc.), put the scripts in `code/` as well.
