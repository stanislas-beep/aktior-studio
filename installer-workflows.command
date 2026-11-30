#!/bin/bash
# Place les 3 workflows du studio dans .github/workflows (les outils distants ne peuvent pas écrire dans .github).
cd "$(dirname "$0")" && mkdir -p .github/workflows && cp workflows/*.yml .github/workflows/ && echo "Workflows installés :" && ls .github/workflows
