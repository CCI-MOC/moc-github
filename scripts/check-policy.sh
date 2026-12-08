#!/bin/bash

set -eu -o pipefail

REPO_ROOT=$(git rev-parse --show-toplevel) || {
  echo "unable to determine repository root" >&2
  exit 1
}

cd "$REPO_ROOT" || {
  echo "unable to access repository at $REPO_ROOT" >&2
  exit 1
}

tfplan=

while getopts o: ch; do
  case $ch in
  o) tfplan=$OPTARG ;;
  \?) exit 2 ;;
  esac
done
shift $((OPTIND - 1))

if [[ -z "$tfplan" ]]; then
  tfplan=$(mktemp tfplanXXXXXX)
  tfplanjson="${tfplan}.json"
  files_to_clean+=("$tfplan" "$tfplanjson")
else
  tfplanjson=$(mktemp tfplanXXXXXX.json)
  files_to_clean=("$tfplanjson")
fi
trap 'rm -f "${files_to_clean[@]}"' EXIT

tofu plan -refresh=false -concise -input=false -out "$tfplan" &&
  tofu show -json "$tfplan" >"${tfplanjson}" &&
  docker run --rm -v "$PWD:/project" openpolicyagent/conftest test "${tfplanjson}"
