SUMMARY = "MizOS identity and version files"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

PACKAGE_ARCH = "${MACHINE_ARCH}"
PV = "${DISTRO_VERSION}"
PR = "r0"

S = "${WORKDIR}"

do_install() {
    install -d ${D}${sysconfdir}
    cat > ${D}${sysconfdir}/image-version << EOF
box_type=${MACHINEBUILD}
build_type=0
version=${DISTRO_VERSION}
build=001
date=${DATE}
comment=${DISTRO_NAME}
target=9
creator=${DISTRO_NAME} (mizouh1984)
url=${HOMEPAGE}
catalog=${HOMEPAGE}
EOF
}

FILES:${PN} = "${sysconfdir}/image-version"
