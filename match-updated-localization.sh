#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
case "$(pwd -P)" in
  /mnt/c|/mnt/c/*) echo '[STOP] Move this toolkit outside /mnt/c first.' >&2; exit 2 ;;
esac
source_dir="${1:-}"
if [[ -z "$source_dir" ]]; then
  read -r -p 'StarUML V8 original installation directory: ' source_dir
fi
if [[ -z "$source_dir" ]]; then
  echo '[STOP] No StarUML directory was selected.' >&2
  exit 2
fi
export PYTHONDONTWRITEBYTECODE=1
exec python3 -B tools/localization_update.py build "$source_dir" \
  --output "$(pwd -P)/workspace/localization-updates"
