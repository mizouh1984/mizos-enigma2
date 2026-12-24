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
    printf "distro=MizOS\nbox_type=${MACHINE}\nversion=1.0\ncomment=MizOS Lite\n" > ${IMAGE_ROOTFS}/etc/image-version
}
ROOTFS_POSTPROCESS_COMMAND += "mizos_set_version;"

mizos_set_bootlogo() {
    if [ -d ${IMAGE_ROOTFS}/usr/share/mizos-boot ]; then
        cp -f ${IMAGE_ROOTFS}/usr/share/mizos-boot/*.mvi ${IMAGE_ROOTFS}/usr/share/ 2>/dev/null || true
    fi
}
ROOTFS_POSTPROCESS_COMMAND += "mizos_set_bootlogo;"
