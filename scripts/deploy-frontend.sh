#!/usr/bin/env bash
# Shell: bash (Git Bash on Windows, or any Linux/macOS bash).
#
# Build the frontend from the current checkout and publish it to the Hetzner
# box with an atomic folder swap. The previous build is kept as
# resume-tailor.prev so a rollback is one command (printed at the end).
#
# Usage, from the repo root on an up-to-date main:
#   bash scripts/deploy-frontend.sh
#
# Why a swap instead of copying over the live folder: an in-place copy serves
# a half-uploaded mix of old and new files while it runs, and leaves no
# previous build to return to.

set -euo pipefail

HOST="deploy@178.156.192.117"
STATIC="apps/static"
SITE="resume-tailor"

cd "$(dirname "$0")/.."

branch="$(git rev-parse --abbrev-ref HEAD)"
if [ "$branch" != "main" ]; then
  echo "Refusing to deploy from '$branch'. Check out main first." >&2
  exit 1
fi
if [ -n "$(git status --porcelain)" ]; then
  echo "Working tree has uncommitted changes. Commit or stash them first." >&2
  exit 1
fi

echo "==> Installing and building ($(git rev-parse --short HEAD))"
pnpm install --frozen-lockfile
pnpm build

test -f client/dist/index.html || { echo "Build produced no index.html" >&2; exit 1; }

echo "==> Uploading to $STATIC/$SITE.new"
ssh "$HOST" "cd $STATIC && rm -rf $SITE.new && mkdir $SITE.new"
scp -q -r client/dist/. "$HOST:$STATIC/$SITE.new/"

echo "==> Swapping into place"
ssh "$HOST" "cd $STATIC && test -f $SITE.new/index.html && rm -rf $SITE.prev && mv $SITE $SITE.prev && mv $SITE.new $SITE"

echo "==> Checking https://resume.cushlabs.ai/"
code="$(curl -s -o /dev/null -w '%{http_code}' https://resume.cushlabs.ai/)"
echo "HTTP $code"
if [ "$code" != "200" ]; then
  echo "Site did not return 200. Roll back with:" >&2
  echo "  ssh $HOST 'cd $STATIC && mv $SITE $SITE.failed && mv $SITE.prev $SITE'" >&2
  exit 1
fi

echo "Done. Roll back with:"
echo "  ssh $HOST 'cd $STATIC && mv $SITE $SITE.failed && mv $SITE.prev $SITE'"
