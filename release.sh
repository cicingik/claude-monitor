#!/usr/bin/env bash
# Releases a new version of office.
#
# Usage: ./release.sh vX.Y.Z
#
# Sets the version in Cargo.toml and Cargo.lock to X.Y.Z, commits, tags vX.Y.Z,
# and pushes the branch and tag together. The tag starts
# .github/workflows/release.yml, which builds the archives and publishes the
# GitHub release. When Cargo.toml already has X.Y.Z, it only tags and pushes.
set -euo pipefail

tag=${1:-}
[[ $tag =~ ^v([0-9]+\.[0-9]+\.[0-9]+)$ ]] || { echo "usage: $0 vX.Y.Z" >&2; exit 2; }
version=${BASH_REMATCH[1]}

cd "$(dirname "$0")"

[ -z "$(git status --porcelain)" ] || { echo "working tree is not clean: commit or stash first" >&2; exit 1; }
branch=$(git symbolic-ref --short HEAD)
git fetch --quiet --tags origin
if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then
  echo "tag $tag already exists" >&2
  exit 1
fi

current=$(sed -n 's/^version = "\(.*\)"/\1/p' Cargo.toml | head -n1)
if [ "$current" != "$version" ]; then
  awk -v v="$version" '!done && /^version = "/ { $0 = "version = \"" v "\""; done = 1 } 1' Cargo.toml >Cargo.toml.tmp
  mv Cargo.toml.tmp Cargo.toml
  cargo update --workspace --quiet
  git commit --quiet -m "chore: release $tag" Cargo.toml Cargo.lock
  echo "bumped $current -> $version"
fi

git tag -a "$tag" -m "$tag"
git push --atomic origin "$branch" "refs/tags/$tag"
echo "pushed $branch and $tag: the release workflow builds and publishes it"
