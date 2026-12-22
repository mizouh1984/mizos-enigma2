SUMMARY = "Sample recipe to bundle your custom Enigma2 plugin from GitHub into MizOS"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

inherit allarch gitpkgv

PV = "1.0+git"
PKGV = "1.0+git${GITPKGV}"

# Replace 'your-enigma2-plugin' with the exact repo name under github.com/mizouh1984/
SRC_URI = "git://github.com/mizouh1984/your-enigma2-plugin.git;protocol=https;branch=main"
SRCREV = "${AUTOREV}"

S = "${WORKDIR}/git"

do_install() {
    install -d ${D}${libdir}/enigma2/python/Plugins/Extensions/MyPlugin
    if [ -d "${S}/usr/lib/enigma2/python/Plugins/Extensions/MyPlugin" ]; then
        cp -a ${S}/usr/lib/enigma2/python/Plugins/Extensions/MyPlugin/* \
              ${D}${libdir}/enigma2/python/Plugins/Extensions/MyPlugin/
    fi
}

FILES:${PN} = "${libdir}/enigma2/python/Plugins/Extensions/MyPlugin"
