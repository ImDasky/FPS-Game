# Sourced by setup and backup. Accept only the explicitly selected mounted filesystem.
check_disk() {
  local root=/mnt/game-storage
  [[ ${1:-} =~ ^[0-9a-fA-F-]{8,64}$ ]] || { echo "Supply the verified filesystem UUID"; return 1; }
  [[ $(realpath -e "$root") == "$root" ]] && mountpoint -q "$root" &&
    [[ $(findmnt -nro UUID -M "$root") == "$1" ]] &&
    [[ $(findmnt -nro FSTYPE -M "$root") =~ ^(ext4|xfs|btrfs)$ ]] &&
    [[ $(stat -c %d "$root") != $(stat -c %d /) ]] &&
    [[ $(stat -c %u "$root") == 0 && $(stat -c %a "$root") =~ [0-7][0145][0145]$ ]] ||
    { echo "Expected the specified separate root-owned Linux volume at $root. Stopping."; return 1; }
  df -h "$root"
}
