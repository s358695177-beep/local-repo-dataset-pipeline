#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
exec powershell.exe -NoLogo -NoProfile -File "$(cygpath -w "$script_dir/run.ps1")" "$@"
