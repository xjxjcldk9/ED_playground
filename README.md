# ED Playground

Numerical and visual solutions to electrodynamics exercises from Griffiths' *Introduction to Electrodynamics*.

## Layout

```
ED_playground/
├── code/                 # Python scripts, one per problem (probX.Y.py)
├── latex/                # LaTeX write-up
│   ├── main.tex          # root document (preamble + Griffiths notation macros)
│   ├── chapters/         # ch01_vector_analysis.tex … ch12_electrodynamics_and_relativity.tex
│   ├── fig/              # figures included by the write-up
│   ├── .latexmkrc        # build config (LuaLaTeX; output goes to latex/build/)
│   └── .chktexrc         # LaTeX linter config
├── .vscode/              # LaTeX Workshop + LTeX+ settings
└── pyproject.toml        # Python deps (uv)
```

## Code

Install and run with [uv](https://github.com/astral-sh/uv):

```bash
cd code && uv run python prob2.1.py
```

Scripts save figures to the current directory (`code/*.png` is git-ignored);
copy the ones you want in the write-up into `latex/fig/`.

## LaTeX

Requires a TeX distribution (MacTeX on macOS, TeX Live on Windows) providing `lualatex`, `latexmk`, `chktex` and `latexindent`.
They must be on `PATH`: `.vscode/settings.json` calls them by bare name so the same settings work on both OSes.
On Windows, prefer TeX Live over MiKTeX (TeX Live bundles the Perl that `latexmk` needs), and install the Kaufmann fonts
"for all users" so they land in `C:\Windows\Fonts`.
The engine is **LuaLaTeX** (not pdfLaTeX): the script r needs `fontspec`.

```bash
cd latex && latexmk          # build -> latex/build/main.pdf
cd latex && latexmk -c       # clean aux files
cd latex && chktex -q -l .chktexrc main.tex   # lint from the terminal
```

### Notation macros (defined in `main.tex`)

| Macro | Meaning |
|-------|---------|
| `\bgriffr` | separation vector, bold script r = **r** − **r**′ |
| `\griffr` | its magnitude, script r = \|**r** − **r**′\| |
| `\hgriffr` | its unit vector |
| `\vb{E}` | vector (bold upright), e.g. **E**, **B**, **r** |
| `\vbg{\omega}` | bold Greek vector |
| `\uv{x}`, `\uvg{\theta}` | unit vectors x̂, θ̂ (hatted bold) |
| `\grad`, `\div`, `\curl`, `\lapl` | ∇, ∇·, ∇×, ∇² (`\div` replaces the ÷ sign) |
| `\eps`, `\kcoul` | ε₀, 1/(4πε₀) |

The script r follows
[TensorTime: Griffiths' Script r in LaTeX](https://tensortime.sticksandshadows.net/archives/6476):
if the **Kaufmann** fonts (Regular + Bold) are installed in `~/Library/Fonts`, they are used (the face Griffiths uses);
otherwise it falls back to the roundhand script r of STIX Two Math, which ships with TeX Live.

In VS Code (open the repo root), install the recommended extensions:

- **LaTeX Workshop** — builds on save, PDF preview, SyncTeX, ChkTeX linting in the Problems panel, `latexindent` formatting.
- **LTeX+** — grammar and spell checking (LanguageTool) for `.tex` and `.md`. Add words to the dictionary via the quick-fix, or in `ltex.dictionary` in `.vscode/settings.json`.
