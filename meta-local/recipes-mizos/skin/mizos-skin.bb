SUMMARY = "Default custom skin for MizOS"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

inherit allarch

SRC_URI = "git://github.com/mizouh1984/mizos-enigma2.git;protocol=https;branch=main;subpath=skin"
SRCREV = "${AUTOREV}"

S = "${UNPACKDIR}/skin"

do_install() {
    if [ -d "${S}/usr" ]; then
        install -d ${D}/usr
        cp -a ${S}/usr/* ${D}/usr/
    fi
}

FILES:${PN} = "/usr"

do_install:append() {
    chown -R root:root ${D}/usr/share
}

do_install:append() {
    mkdir -p ${D}/usr/share/mizos-boot
    mv ${D}/usr/share/*.mvi ${D}/usr/share/mizos-boot/ 2>/dev/null || true
}
