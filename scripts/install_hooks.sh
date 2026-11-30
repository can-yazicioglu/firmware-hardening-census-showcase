#!/usr/bin/env bash
# Install the pre-commit and commit-msg hooks into this clone and record the
# owner's git identity for the authorship check. Run once per clone.
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
ln -sf ../../scripts/pre-commit.sh "$ROOT/.git/hooks/pre-commit"
ln -sf ../../scripts/commit-msg.sh "$ROOT/.git/hooks/commit-msg"
git config user.name > "$ROOT/.git/owner-name"
echo "hooks installed for $(git config user.name) <$(git config user.email)>"
