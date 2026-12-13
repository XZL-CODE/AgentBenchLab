#!/bin/sh
# 在项目根目录执行。保留原有目录，避免覆盖正在修改的实验版本。
set -eu

restore_variant() {
    source_dir=$1
    variant=$2
    destination="experiments/$variant"

    if [ -d "$destination" ]; then
        return
    fi
    mkdir "$destination"
    cp "$source_dir"/*.py "$destination/"
    git apply --directory="$destination" "experiments/history/$variant.patch"
}

restore_variant experiments/matrix depth
restore_variant experiments/matrix late
restore_variant experiments/late pressure
restore_variant experiments/matrix center
restore_variant experiments/center economy
restore_variant experiments/matrix local
restore_variant experiments/local grow
restore_variant experiments/grow react
restore_variant experiments/cover forward
restore_variant experiments/forward deploy
restore_variant experiments/forward tempo
restore_variant experiments/cover conservative
restore_variant experiments/cover counter
restore_variant experiments/cover mix
restore_variant experiments/cover second
restore_variant experiments/second cached
restore_variant experiments/cached gradient
restore_variant experiments/cached protect
restore_variant experiments/protect discount
restore_variant bot finish
