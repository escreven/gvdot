#!/bin/bash

set -euo pipefail

#
# Copy SVG images required for doc from images/ to doc/_static/examples/.  All
# copied images have their background stripped.  A few also have "*-bg.svg"
# versions create that leave the the background intact.  (These are used for
# markdown files instead of the doc.)
#
# Use -n to report the files that would be copied without copying them.
#

dry_run=false
while getopts ':n' option; do
    case "$option" in
        n) dry_run=true ;;
        *) printf 'Usage: %s [-n]\n' "$0" >&2; exit 2 ;;
    esac
done
shift "$((OPTIND - 1))"
if (( $# )); then
    printf 'Usage: %s [-n]\n' "$0" >&2
    exit 2
fi

images=(
    er-generated-bw
    er-generated-color
    er-transcribed
    rb-auto-18
    rb-auto-34
    rb-auto-43
    rb-auto-51
    rb-auto-58
    rb-auto-59
    rb-auto-71
    rb-auto-phantoms
    rb-hand-initial
    rb-hand-updated
    sqlite-node
    sqlite-schema-default
    sqlite-schema
)

background_images=(
    er-generated-color
    rb-auto-18
    sqlite-schema
)

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
source_dir="$script_dir/images"
destination_dir="$script_dir/../doc/_static/examples"
if ! "$dry_run"; then
    mkdir -p -- "$destination_dir"
fi
temporary=$(mktemp)
trap 'rm -f -- "$temporary"' EXIT

copy_if_changed() {
    if ! cmp -s -- "$1" "$2"; then
        if "$dry_run"; then
            printf '%s\n' "$2"
        else
            cp -- "$1" "$2"
        fi
    fi
}

for name in "${images[@]}"; do
    awk '
        background && /^<polygon fill=/ { background = 0; next }
        { background = 0 }
        !seen_group && /^<g / { seen_group = 1; background = 1 }
        { print }
    ' "$source_dir/$name.svg" > "$temporary"
    copy_if_changed "$temporary" "$destination_dir/$name.svg"
done

for name in "${background_images[@]}"; do
    copy_if_changed "$source_dir/$name.svg" "$destination_dir/$name-bg.svg"
done
