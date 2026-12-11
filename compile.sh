#!/bin/bash
# Usage: ./compile.sh [main|main_revised|response|review_table|all] [latexmk options]   (default: main)
#   main          submitted manuscript         -> build/main.pdf
#   main_revised  revised manuscript           -> build_revised/main_revised.pdf
#   response      response letter to reviewers -> build_revised/response.pdf
#   review_table  tracker of review items      -> build_revised/review_table.pdf
#   all           all four
# Builds with latexmk; the output directories are set in .latexmkrc.
# Extra arguments are passed to latexmk, e.g. `./compile.sh all -g` forces a full
# rebuild (useful after installing a missing LaTeX package).

cd "$(dirname "$0")" || exit 1

build() {
    case "$1" in
        main)                  dir=build ;;
        main_revised|response|response_v[0-9]*|review_table) dir=build_revised ;;
        *) echo "Unknown target '$1'. Use: main | main_revised | response | review_table | all" >&2; exit 1 ;;
    esac
    if latexmk -interaction=nonstopmode -file-line-error "${extra[@]}" "$1.tex"; then
        echo "==> $1: OK ($dir/$1.pdf)"
    else
        echo "==> $1: FAILED, first errors from $dir/$1.log:" >&2
        grep -m 5 -A 3 '^!\|^[^ ]*:[0-9]\+: ' "$dir/$1.log" >&2
        return 1
    fi
}

target="${1:-main}"
extra=("${@:2}")
if [ "$target" = "all" ]; then
    status=0
    for t in main main_revised response review_table; do build "$t" || status=1; done
    exit $status
else
    build "$target"
fi
