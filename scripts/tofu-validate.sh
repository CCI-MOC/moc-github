#!/bin/bash

set -eu -o pipefail

export TF_IN_AUTOMATION=true

REPO_ROOT=$(git rev-parse --show-toplevel) || {
  echo "unable to determine repository root" >&2
  exit 1
}

cd "$REPO_ROOT" || {
  echo "unable to access repository at $REPO_ROOT" >&2
  exit 1
}

if ! [[ -d .terraform ]]; then
  tofu init -backend=false
fi

exec tofu validate
