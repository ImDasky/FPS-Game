#!/usr/bin/env bash
# Use a dedicated empty test repository. Never use a production remote.
set -euo pipefail
umask 077
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"
if [[ ${1:-} == --local ]]; then
  git init -q --bare -b main remote.git
  remote="file://$scratch/remote.git"
else
  remote=http://127.0.0.1:3310/fpsowner/fps-lfs-probe.git
fi
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
unset GIT_LFS_SKIP_SMUDGE
git init -q -b main upload
cd upload
git config user.name "FPS storage test"
git config user.email "probe@localhost.invalid"
git lfs install --local
git remote add origin "$remote"
git lfs track '*.blend'
head -c 1048576 /dev/urandom > probe.blend
sha256sum probe.blend > ../digest
git add .gitattributes probe.blend
git commit -qm 'Verify synthetic LFS transfer'
git show HEAD:probe.blend | grep -Fx "oid sha256:$(cut -d ' ' -f1 ../digest)"
git push origin HEAD:refs/heads/main
cd ..
GIT_LFS_SKIP_SMUDGE=1 git clone -q --branch main "$remote" restore
cd restore
git lfs install --local
git lfs pull
git lfs fsck
sha256sum -c ../digest
echo "Verified synthetic LFS object in a separate checkout."
