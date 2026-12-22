SUMMARY = "Default custom skin for MizOS"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

inherit allarch

SRC_URI = "git://github.com/mizouh1984/mizos-enigma2.git;protocol=https;branch=main;subpath=skin"
SRCREV = "${AUTOREV}"

S = "${WORKDIR}/skin"

do_install() {
    if [ -d "${S}/usr" ]; then
        install -d ${D}/usr
        cp -a ${S}/usr/* ${D}/usr/
    fi
}

FILES:${PN} = "/usr"
