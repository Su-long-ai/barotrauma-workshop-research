#!/usr/bin/env bash
set -euo pipefail

APP_ID=602960
IDS=(
  2518816103
  3822006749
  3810623890
  3790825866
  3786423733
  3006663408
  3797834409
  2510534927
  2542258497
  3169653196
  3428506670
  2750789266
  3844806077
  2810462005
  3368559590
  3637873201
  3776732396
  3745737955
  2902324647
  2085783214
  3101033027
  2538084355
  3382275716
  3146260597
)
ROOT="$PWD/.steamcmd-hostile"
STEAMCMD="$ROOT/steamcmd"
OUT="$PWD/projects/hostile_ecology_2026-12-08/package_audit"
mkdir -p "$STEAMCMD" "$OUT/reports" "$OUT/logs"

if [[ ! -x "$STEAMCMD/steamcmd.sh" ]]; then
  curl -fsSL "https://steamcdn-a.akamaihd.net/client/installer/steamcmd_linux.tar.gz" -o "$ROOT/steamcmd.tar.gz"
  tar -xzf "$ROOT/steamcmd.tar.gz" -C "$STEAMCMD"
fi

printf "workshop_id\texit_code\tdownload_dir\tfile_count\ttotal_bytes\n" > "$OUT/DOWNLOAD_SUMMARY.tsv"
reports=()

for id in "${IDS[@]}"; do
  log="$OUT/logs/$id.log"
  set +e
  "$STEAMCMD/steamcmd.sh" +@ShutdownOnFailedCommand 0 +@NoPromptForPassword 1 \
    +login anonymous +workshop_download_item "$APP_ID" "$id" validate +quit >"$log" 2>&1
  code=$?
  set -e

  candidates=(
    "$HOME/Steam/steamapps/workshop/content/$APP_ID/$id"
    "$STEAMCMD/steamapps/workshop/content/$APP_ID/$id"
    "$HOME/.steam/steam/steamapps/workshop/content/$APP_ID/$id"
  )
  dir=""
  for c in "${candidates[@]}"; do
    if [[ -d "$c" ]]; then
      dir="$c"
      break
    fi
  done

  if [[ -z "$dir" ]]; then
    printf "%s\t%s\tMISSING\t0\t0\n" "$id" "$code" >> "$OUT/DOWNLOAD_SUMMARY.tsv"
    echo "DOWNLOAD_MISSING $id"
    tail -n 100 "$log" || true
    continue
  fi

  count=$(find "$dir" -type f | wc -l | tr -d ' ')
  bytes=$(du -sb "$dir" | awk '{print $1}')
  printf "%s\t%s\t%s\t%s\t%s\n" "$id" "$code" "$dir" "$count" "$bytes" >> "$OUT/DOWNLOAD_SUMMARY.tsv"

  report="$OUT/reports/$id.json"
  python3 scripts/analyze_baro_mod_package.py --root "$dir" --workshop-id "$id" --out "$report"
  reports+=("$report")
done

if (( ${#reports[@]} >= 2 )); then
  python3 scripts/diff_baro_mod_reports.py "${reports[@]}" --mode all --out "$OUT/CROSS_MOD_IDENTIFIER_COLLISIONS.csv"
  python3 scripts/diff_baro_mod_reports.py "${reports[@]}" --mode definitions --out "$OUT/CROSS_MOD_DEFINITION_COLLISIONS.csv"
  python3 scripts/diff_baro_hook_targets.py "${reports[@]}" --out "$OUT/CROSS_MOD_HOOK_OVERLAPS.csv"
fi

python3 scripts/summarize_hostile_package_audit.py "$OUT/reports" --out "$OUT/PACKAGE_AUDIT_SUMMARY.md"
cat "$OUT/DOWNLOAD_SUMMARY.tsv"
cat "$OUT/PACKAGE_AUDIT_SUMMARY.md"
