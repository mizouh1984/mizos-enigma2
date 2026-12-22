SUMMARY = "MizOS custom Enigma2 firmware image"
LICENSE = "MIT"

require recipes-core/images/oe-alliance-enigma2-image.bb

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
