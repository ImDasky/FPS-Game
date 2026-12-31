#!/usr/bin/env bash
# Move an idle ext4 mount, leaving its files and all other mounts in place.
set -euo pipefail
umask 077
old=/mnt/immich_data
new=/mnt/game-storage
die() { echo "$*" >&2; exit 1; }
[[ $EUID == 0 && $# == 2 && ($1 == --check || $1 == --apply) ]] || die 'Use sudo bash prepare-volume.sh --check|--apply UUID'
uuid=$2
[[ $uuid =~ ^[a-fA-F0-9-]{36}$ ]] || die 'Bad UUID'
cd /
[[ -f /etc/fstab && ! -L /etc/fstab && ! -L $old && ! -e $new && ! -L $new ]] || die 'Unexpected paths or migration already started. Inspect first.'
[[ $(findmnt -nro UUID -M "$old") == "$uuid" && $(findmnt -nro FSTYPE -M "$old") == ext4 &&
   $(stat -c %d "$old") != $(stat -c %d /) ]] || die 'Wrong volume'
[[ ! -e $old/fps-vault && ! -L $old/fps-vault && ! -e /srv/fps-vault ]] || die 'Existing vault detected'
running=$(docker ps -q)
[[ -z $running ]] || die 'Check running containers before moving the volume'
[[ $(findmnt -rnR -o TARGET -M "$old") == "$old" ]] || die 'Nested mounts detected'
rewrite() {
  awk -v id="UUID=$uuid" -v src="$old" -v dest="$new" '
    /^[[:space:]]*#/ {print; next}
    $1==id || $2==src || $2==dest {
      if ($1!=id || $2!=src || $3!="ext4" || $4!="defaults,nofail" || $5!="0" || $6!="2") exit 2
      count++; $2=dest
    }
    {print}
    END {if (count!=1) exit 3}
  ' "$1"
}
rewrite /etc/fstab >/dev/null || die 'Unexpected fstab entry'
df -h "$old"
echo 'Volume identity and persistent entry match.'
[[ $1 == --apply ]] || exit 0
before=$(stat -c %u:%g "$old")
backup=$(mktemp /etc/fstab.pre-fps.XXXXXXXX)
cp -p /etc/fstab "$backup"
echo "Original fstab saved at $backup. Original mount owner $before"
tmp=$(mktemp /etc/fstab.fps.XXXXXXXX)
trap 'rm -f -- "$tmp"' EXIT
cp -p "$backup" "$tmp"
rewrite "$backup" > "$tmp"
mkdir -m 755 "$new"
rollback() {
  trap - ERR INT TERM
  set +e
  echo 'Mount change failed. Attempting rollback.' >&2
  if mountpoint -q "$new"; then
    if [[ $(findmnt -nro UUID -M "$new") == "$uuid" ]]; then
      chown "$before" "$new"
      umount "$new" || { echo 'Busy mount. Inspect manually.'; exit 1; }
    else
      echo 'Unexpected mount. Inspect manually.'; exit 1
    fi
  fi
  if cmp -s /etc/fstab "$backup"; then :
  elif [[ ! -e $tmp ]]; then cp -p "$backup" /etc/fstab || exit 1
  else echo 'Concurrent fstab change. Inspect manually.'; exit 1; fi
  systemctl daemon-reload
  mountpoint -q "$old" || mount "$old"
  rmdir "$new"
  findmnt -M "$old"
  exit 1
}
trap rollback ERR INT TERM
findmnt --verify --tab-file "$tmp"
cmp /etc/fstab "$backup"
umount "$old"
mv -f "$tmp" /etc/fstab
systemctl daemon-reload
mount "$new"
[[ $(findmnt -nro UUID -M "$new") == "$uuid" ]]
chown root:root "$new"
findmnt -M "$new"
trap - ERR INT TERM
echo 'Volume ready. Only the top-level owner changed. Leave retired Immich containers stopped.'
