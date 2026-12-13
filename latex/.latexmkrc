# Build with: cd latex && latexmk
# LuaLaTeX (not pdflatex): fontspec is needed for Griffiths' script r (see macros in main.tex)
$pdf_mode = 4;           # lualatex
$out_dir = 'build';      # keep aux files out of the source tree
@default_files = ('main.tex');
$lualatex = 'lualatex -interaction=nonstopmode -synctex=1 -file-line-error %O %S';
