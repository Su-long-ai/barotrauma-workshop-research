#!/usr/bin/env bash
set -u

APP_ID=602960
IDS=(3810623890 3790825866 3786423733)
ROOT="$PWD/.steamcmd-probe"
STEAMCMD="$ROOT/steamcmd"
OUT="$PWD/projects/hostile_ecology_2026-12-08/cloud_probe/steamcmd"
mkdir -p "$STEAMCMD" "$OUT"

curl -fsSL "https://steamcdn-a.akamaihd.net/client/installer/steamcmd_linux.tar.gz" -o "$ROOT/steamcmd.tar.gz"
tar -xzf "$ROOT/steamcmd.tar.gz" -C "$STEAMCMD"

: > "$OUT/summary.tsv"
printf "workshop_id\texit_code\tdownload_dir_exists\tfile_count\ttotal_bytes\n" >> "$OUT/summary.tsv"

for id in "${IDS[@]}"; do
  log="$OUT/$id.log"
  set +e
  "$STEAMCMD/steamcmd.sh" +@ShutdownOnFailedCommand 0 +@NoPromptForPassword 1 +login anonymous +workshop_download_item "$APP_ID" "$id" validate +quit >"$log" 2>&1
  code=$?
  set -e

  dir=""
  for candidate in "$HOME/Steam/steamapps/workshop/content/$APP_ID/$id" "$STEAMCMD/steamapps/workshop/content/$APP_ID/$id" "$HOME/.steam/steam/steamapps/workshop/content/$APP_ID/$id"; do
    if [[ -d "$candidate" ]]; then dir="$candidate"; break; fi
  done
  exists=no
  count=0
  bytes=0
  if [[ -n "$dir" && -d "$dir" ]]; then
    exists=yes
    count=$(find "$dir" -type f | wc -l | tr -d ' ')
    bytes=$(du -sb "$dir" | awk '{print $1}')
    find "$dir" -type f -printf '%P\t%s\n' | sort > "$OUT/$id.files.tsv"
  fi
  printf "%s\t%s\t%s\t%s\t%s\n" "$id" "$code" "$exists" "$count" "$bytes" >> "$OUT/summary.tsv"
  echo "===== steamcmd log tail: $id ====="
  tail -n 120 "$log" || true
  echo "===== end log tail: $id ====="
done

cat "$OUT/summary.tsv"
