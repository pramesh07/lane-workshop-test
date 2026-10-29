#!/bin/sh
# lane appends changed spec paths as plain arguments; `cypress run` wants them as one
# comma-separated --spec. Spec paths may be relative to this folder or to the repo root;
# arguments starting with "-" (e.g. --headed) pass straight through to `cypress run`.
# BROWSER picks the browser (default chrome; electron ships with Cypress, firefox/edge if installed).
set -e
cd "$(dirname "$0")"
specs=""
flags=""
for a in "$@"; do
  case "$a" in
    -*) flags="$flags $a" ;;
    *)  specs="${specs:+$specs,}${a#qa-automation/}" ;;
  esac
done
# shellcheck disable=SC2086
exec npx cypress run --e2e --browser "${BROWSER:-chrome}" $flags ${specs:+--spec "$specs"}
