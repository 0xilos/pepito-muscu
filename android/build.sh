#!/usr/bin/env bash
# Compile et signe l'APK Pepito Muscu.
# Outils (Ubuntu) : sudo apt-get install -y android-sdk-platform-23 aapt apksigner zipalign dalvik-exchange
# Clé de signature : JAMAIS dans le dépôt. Chemin dans $KEYSTORE (par défaut ~/pepito-muscu-key.jks),
# alias "cm", mot de passe dans $KEYPASS. Toujours la même clé, sinon Android refuse la mise à jour.
set -euo pipefail
cd "$(dirname "$0")"
KEYSTORE="${KEYSTORE:-$HOME/pepito-muscu-key.jks}"
KEYPASS="${KEYPASS:?Mets le mot de passe de la clé dans KEYPASS}"
J=/usr/lib/android-sdk/platforms/android-23/android.jar
OUT=build

python3 make_android_html.py
mkdir -p ../dist
rm -rf "$OUT" && mkdir -p "$OUT/classes"
aapt package -f -M AndroidManifest.xml -S res -A assets -I "$J" -F "$OUT/base.apk"
javac --release 8 -nowarn -classpath "$J" -d "$OUT/classes" $(find src -name '*.java')
dalvik-exchange --dex --output="$OUT/classes.dex" "$OUT/classes"
cp "$OUT/base.apk" "$OUT/unsigned.apk"
(cd "$OUT" && aapt add unsigned.apk classes.dex >/dev/null)
zipalign -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
apksigner sign --ks "$KEYSTORE" --ks-pass "pass:$KEYPASS" --key-pass "pass:$KEYPASS" \
  --out ../dist/PepitoMuscu.apk "$OUT/aligned.apk"
apksigner verify --print-certs ../dist/PepitoMuscu.apk | grep SHA-256
aapt dump badging ../dist/PepitoMuscu.apk | grep '^package'
