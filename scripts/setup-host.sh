#!/usr/bin/env bash
set -euo pipefail

echo "[1/3] Installing OE-Alliance / Yocto build dependencies on Ubuntu 24.04..."
sudo apt-get update
sudo apt-get install -y \
    autoconf automake bison bzip2 chrpath cmake coreutils cpio curl cvs \
    debianutils diffstat flex g++ gawk gcc gcc-multilib g++-multilib gettext \
    git gzip help2man info iputils-ping libc6-dev libc6-dev-i386 libglib2.0-dev \
    libncurses-dev libsdl1.2-dev libtool make patch perl pkg-config python3 \
    python3-git python3-html5lib python3-jinja2 python3-pexpect python3-pip \
    rsync socat subversion tar texinfo unzip wget xz-utils zstd locales

echo "[2/3] Ensuring en_US.UTF-8 locale..."
sudo locale-gen en_US.UTF-8
sudo update-locale LANG=en_US.UTF-8

echo "[3/3] Checking /bin/sh symlink (OE-Alliance prefers bash)..."
if [ "$(readlink -f /bin/sh)" != "/bin/bash" ]; then
    echo "Run: sudo dpkg-reconfigure dash  (and select No)"
fi

echo "Done! Next, run ./scripts/build.sh vuzero4k"
