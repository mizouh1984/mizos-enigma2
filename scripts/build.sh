#!/usr/bin/env bash
set -euo pipefail

# Path to your cloned OE-Alliance 5.6 build-enviroment folder
OE_DIR="${OE_DIR:-$HOME/build-enviroment}"
DISTRO="${DISTRO:-mizos}"

# Pass one or multiple receivers (ARM and MIPS supported together!)
# Examples:
#   ARM (Vu+ 4K):  vuzero4k vuuno4kse vusolo4k vuduo4kse
#   MIPS (Vu+ HD): vuzero vusolose vuuno
#   ARM (Other):   sf8008 viper4kv20 h9combo
MACHINES=("${@:-vuzero4k}")

if [ ! -d "$OE_DIR" ]; then
    echo "Cloning OE-Alliance 5.6 into $OE_DIR ..."
    git clone -b 5.6 https://github.com/oe-alliance/build-enviroment.git "$OE_DIR"
    cd "$OE_DIR"
    git submodule update --init --recursive
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
rm -rf "$OE_DIR/meta-local"
cp -a "$REPO_ROOT/meta-local" "$OE_DIR/meta-local"

for MACHINEBUILD in "${MACHINES[@]}"; do
    echo "=========================================="
    echo "Building MizOS for MACHINEBUILD=$MACHINEBUILD"
    echo "=========================================="
    cd "$OE_DIR"
    make MACHINEBUILD="$MACHINEBUILD" DISTRO="$DISTRO" init

    BUILD_DIR="$(find "$OE_DIR/builds/$DISTRO/release" -maxdepth 1 -mindepth 1 -type d | head -n 1)"
    if [ -z "$BUILD_DIR" ]; then
        echo "Error: Build directory not found under $OE_DIR/builds/$DISTRO/release"
        exit 1
    fi

    cd "$BUILD_DIR"
    # shellcheck disable=SC1091
    source env.source
    bitbake mizos-image
done

echo "MizOS builds completed! Check tmp/deploy/images/ inside each build folder."
