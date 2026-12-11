# Build with `latexmk <file>.tex` (one file per call) or ./compile.sh.
# All outputs (pdf, aux, bbl, blg, log, ...) go to a build directory, never the repository root:
#   main.tex                       -> build/
#   main_revised.tex, response.tex, response_v<N>.tex (drafts), review_table.tex -> build_revised/
$pdf_mode = 1;
# Only choose the directories when the caller has not: Overleaf and VS Code pass their own
# -outdir/-auxdir, and Overleaf needs its log and aux files next to the PDF.
unless (grep { m{^--?(?:outdir|auxdir|output-directory|aux-directory)=} } @ARGV) {
    $out_dir = 'build';
    $aux_dir = 'build';
    if (grep { m{^(?:.*/)?(?:main_revised|response(?:_v\d+)?|review_table)(?:\.tex)?$} } @ARGV) {
        $out_dir = 'build_revised';
        $aux_dir = 'build_revised';
    }
}
# Run bibtex from the repository root instead of from inside the build directory,
# so that \bibliography{./bibliography/reference} still resolves.
$bibtex_fudge = 0;
@default_files = ('main.tex');
