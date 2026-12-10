#!/bin/bash
# Re-uploads a release's files (from dist/release-<tag>) when the upload in release-android.sh was interrupted,
# then publishes the release. Usage: scripts/release-upload-retry.sh astra-5
TAG=$1; REPO=dedsec-reth0/AstraSignal; D=/Users/dedsec/Developer/AstraSignal/dist/release-$TAG
for f in "$D"/*.apk "$D"/*.ipa "$D"/latest.json; do
  n=$(basename "$f")
  for attempt in 1 2 3 4 5 6; do
    if gh release view "$TAG" --repo "$REPO" --json assets --jq '.assets[] | select(.state=="uploaded") | .name' 2>/dev/null | grep -qx "$n"; then
      echo "already there: $n"; break
    fi
    echo "uploading $n (attempt $attempt)…"
    gh release upload "$TAG" "$f" --repo "$REPO" --clobber && { echo "done: $n"; break; }
    sleep 15
  done
done
gh release edit "$TAG" --repo "$REPO" --draft=false --latest > /dev/null && echo "PUBLISHED: https://github.com/$REPO/releases/tag/$TAG"
