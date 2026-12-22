# MizOS — Enigma2 Image (OE-Alliance 5.6)

مشروع صورة **MizOS** المستقلة لأجهزة **Enigma2** (من تطوير **mizouh1984**)، مبنية على **OE-Alliance 5.6** وتدعم عدة موديلات **ARM وMIPS** من نفس الكود.

## خطوات الرفع على GitHub

1. أنشئ مستودعاً جديداً باسم **`mizos-enigma2`** على حسابك `https://github.com/mizouh1984`.
2. ارفع جميع محتويات هذا المجلد داخل المستودع على الفرع `main`.
3. لملفات التحديث (Feeds)، أنشئ مستودعاً ثانياً باسم **`mizos-feeds`** وفعّل له **GitHub Pages** مجاناً.
4. ضع ملفات السكين الخاص بك داخل `skin/usr/share/enigma2/MizOS/` وشعارات الإقلاع داخل `skin/usr/share/`.

## خطوات البناء على Ubuntu 24.04

```bash
chmod +x scripts/setup-host.sh scripts/build.sh
./scripts/setup-host.sh

# بناء صورة MizOS لجهاز Vu+ Zero 4K (ARM)
./scripts/build.sh vuzero4k

# بناء صورة MizOS لعدة أجهزة ARM وMIPS بالتتابع
./scripts/build.sh vuzero4k vuuno4kse vuzero sf8008
```

## دمج إضافاتك الخاصة

عدّل الملف `meta-local/recipes-mizos/plugins/enigma2-plugin-extensions-myplugin.bb` باسم مستودع إضافتك داخل حساب `mizouh1984`، ثم أضف اسم الحزمة إلى `IMAGE_INSTALL:append` داخل `meta-local/recipes-core/images/mizos-image.bb`.
