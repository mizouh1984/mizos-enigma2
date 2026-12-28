SUMMARY = "MizOS custom Enigma2 firmware image"
LICENSE = "MIT"

require recipes-distros/openatv/image/openatv-enigma2-image.bb

# Custom packages installed by default into every ARM and MIPS image
IMAGE_INSTALL:append = " \
    mizos-branding \
    mizos-skin \
"

# Add your custom plugins here once ready, for example:
# IMAGE_INSTALL:append = " enigma2-plugin-extensions-myplugin "

# Optional cleanup / customization hook executed on rootfs before packing USB image
mizos_rootfs_customize() {
    echo "${DISTRO_NAME} ${DISTRO_VERSION} (${MACHINEBUILD})" > ${IMAGE_ROOTFS}/etc/mizos-release
    date -u +"%Y-%m-%d %H:%M:%S UTC" > ${IMAGE_ROOTFS}/etc/mizos-build-date
}

ROOTFS_POSTPROCESS_COMMAND += "mizos_rootfs_customize; "

IMAGE_INSTALL:remove = "openatv-version-info"
BAD_RECOMMENDATIONS += "openatv-version-info"

mizos_set_version() {
    printf "distro=MizOS\nbox_type=${MACHINE}\nversion=1.0\ncomment=MizOS\n" > ${IMAGE_ROOTFS}/etc/image-version
}
ROOTFS_POSTPROCESS_COMMAND += "mizos_set_version;"

mizos_set_bootlogo() {
    if [ -d ${IMAGE_ROOTFS}/usr/share/mizos-boot ]; then
        cp -f ${IMAGE_ROOTFS}/usr/share/mizos-boot/*.mvi ${IMAGE_ROOTFS}/usr/share/ 2>/dev/null || true
    fi
}
ROOTFS_POSTPROCESS_COMMAND += "mizos_set_bootlogo;"
IMAGE_INSTALL:append = " glibc"
IMAGE_INSTALL:append = " libstdc++"
IMAGE_INSTALL:append = " ncurses-libtinfo libxcrypt"


PACKAGE_EXCLUDE += "enigma2-plugin-extensions-enhancedmoviecenter"
BAD_RECOMMENDATIONS += "enigma2-plugin-extensions-enhancedmoviecenter"

ROOTFS_POSTPROCESS_COMMAND += "mizos_final_clean; "

mizos_final_clean() {
    MIZOS_SRC="/home/mizou1984/build-enviroment/meta-local/recipes-mizos/skin/files/MizOS"
    MIZOS_DST="${IMAGE_ROOTFS}/usr/share/enigma2/MizOS"

    mkdir -p "$MIZOS_DST"
    cp -f "$MIZOS_SRC/skin.xml" "$MIZOS_DST/skin.xml"
    cp -f "$MIZOS_SRC/skin_display.xml" "$MIZOS_DST/skin_display.xml"
    cp -f "$MIZOS_SRC/logo.png" "$MIZOS_DST/logo.png"

    mkdir -p "${IMAGE_ROOTFS}/usr/share/enigma2/display"
    cp -f "$MIZOS_SRC/skin_display.xml" "${IMAGE_ROOTFS}/usr/share/enigma2/display/skin_display.xml"

    mkdir -p "${IMAGE_ROOTFS}/etc/enigma2"
    touch "${IMAGE_ROOTFS}/etc/enigma2/settings"
    sed -i '/^config\.skin\.primary_skin=/d' "${IMAGE_ROOTFS}/etc/enigma2/settings"
    echo "config.skin.primary_skin=MizOS/skin.xml" >> "${IMAGE_ROOTFS}/etc/enigma2/settings"

    if [ -d "${IMAGE_ROOTFS}/usr/share/enigma2/po" ]; then
        for d in "${IMAGE_ROOTFS}/usr/share/enigma2/po"/*; do
            base="$(basename "$d")"
            case "$base" in
                ar|fr|en|en_GB|en_US) ;;
                *) rm -rf "$d" ;;
            esac
        done
    fi

    [ -f "${IMAGE_ROOTFS}/usr/lib/enigma.info" ] && sed -i "s/displaydistro='[Oo]penATV'/displaydistro='MizOS'/g" "${IMAGE_ROOTFS}/usr/lib/enigma.info"
    python3 /home/mizou1984/build-enviroment/meta-local/recipes-mizos/skin/files/patch_mo.py "${IMAGE_ROOTFS}/usr/share/enigma2/po/fr/LC_MESSAGES/enigma2.mo"
    rm -f "${IMAGE_ROOTFS}/usr/share/backdrop.mvi" "${IMAGE_ROOTFS}/usr/share/mizos-boot/backdrop.mvi"
    rm -rf "${IMAGE_ROOTFS}/usr/share/enigma2/MetrixHD"
    rm -rf "${IMAGE_ROOTFS}/usr/lib/enigma2/python/Plugins/Extensions/EnhancedMovieCenter"

    if [ -d "${IMAGE_ROOTFS}/usr/lib/locale" ]; then
        for d in "${IMAGE_ROOTFS}/usr/lib/locale"/*; do
            base="$(basename "$d")"
            case "$base" in
                C.UTF-8|C.utf8|POSIX|ar_*|en_GB|en_US|fr_FR) ;;
                *) rm -rf "$d" ;;
            esac
        done
    fi

    [ -f "${IMAGE_ROOTFS}/usr/share/mizos-boot/bootlogo.mvi" ] && cp -f "${IMAGE_ROOTFS}/usr/share/mizos-boot/bootlogo.mvi" "${IMAGE_ROOTFS}/usr/share/bootlogo.mvi"
    [ -f "${IMAGE_ROOTFS}/usr/share/mizos-boot/bootlogo_wait.mvi" ] && cp -f "${IMAGE_ROOTFS}/usr/share/mizos-boot/bootlogo_wait.mvi" "${IMAGE_ROOTFS}/usr/share/bootlogo_wait.mvi"
    [ -f "$MIZOS_SRC/logo.png" ] && cp -f "$MIZOS_SRC/logo.png" "${IMAGE_ROOTFS}/usr/share/lcd.png"
}
