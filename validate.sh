#!/usr/bin/env bash

set -euo pipefail

root_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
service_dir="$root_dir/root/etc/s6-overlay/s6-rc.d/netbox-custom-objects"

test "$(cat "$root_dir/Dockerfile")" = $'FROM scratch\n\nCOPY root/ /'
test "$(cat "$service_dir/type")" = "oneshot"
test -f "$service_dir/dependencies.d/init-mods"
test -f "$root_dir/root/etc/s6-overlay/s6-rc.d/init-mods-package-install/dependencies.d/netbox-custom-objects"
test -f "$root_dir/root/etc/s6-overlay/s6-rc.d/user/contents.d/netbox-custom-objects"
test -x "$service_dir/run"
test "$(head -n 1 "$service_dir/run")" = '#!/usr/bin/with-contenv bash'
test "$(cat "$service_dir/up")" = '/etc/s6-overlay/s6-rc.d/netbox-custom-objects/run'
for file in "$root_dir/Dockerfile" "$root_dir/README.md" "$service_dir/run" \
    "$root_dir/renovate.json" "$root_dir/compatibility-target.json" \
    "$root_dir/scripts/validate-compatibility.py"; do
    iconv -f UTF-8 -t UTF-8 "$file" >/dev/null
done

printf '%s\n' 'Docker Mod structure and file checks passed.'
