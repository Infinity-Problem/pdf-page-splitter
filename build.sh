#!/usr/bin/env bash
# build.sh — bundle the app into a single executable using PyInstaller.
# Run on macOS → produces dist/PDF Page Splitter.app
# Run on Windows → produces dist/PDF Page Splitter.exe
# Run on Linux → produces dist/PDF Page Splitter (single binary)

set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$DIR/.venv"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Error: python3 not found. Install via: brew install python  (Mac)"
    exit 1
fi

if [ ! -d "$VENV" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV"
fi

echo "Installing build dependencies..."
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q pypdf tkinterdnd2 pyinstaller

cd "$DIR"
rm -rf build dist *.spec 2>/dev/null || true

echo "Building bundle..."
case "$(uname -s)" in
    Darwin|MINGW*|MSYS*|CYGWIN*)
        WINDOWED="--windowed"
        ;;
    *)
        WINDOWED=""
        ;;
esac

"$VENV/bin/pyinstaller" \
    --onefile \
    $WINDOWED \
    --name "PDF Page Splitter" \
    --collect-all tkinterdnd2 \
    --osx-bundle-identifier net.supertask.pdfsplitter \
    split.py

# macOS: register the .app as a PDF handler so users can drop PDFs onto the
# dock icon or right-click Open-With. Requires CFBundleDocumentTypes + a
# matching UTI in the bundle's Info.plist.
if [ "$(uname -s)" = "Darwin" ] && [ -d "dist/PDF Page Splitter.app" ]; then
    PLIST="dist/PDF Page Splitter.app/Contents/Info.plist"
    /usr/libexec/PlistBuddy -c "Add :CFBundleDocumentTypes array" "$PLIST" 2>/dev/null || true
    /usr/libexec/PlistBuddy -c "Add :CFBundleDocumentTypes:0 dict" "$PLIST"
    /usr/libexec/PlistBuddy -c "Add :CFBundleDocumentTypes:0:CFBundleTypeName string 'PDF Document'" "$PLIST"
    /usr/libexec/PlistBuddy -c "Add :CFBundleDocumentTypes:0:CFBundleTypeRole string 'Viewer'" "$PLIST"
    /usr/libexec/PlistBuddy -c "Add :CFBundleDocumentTypes:0:LSHandlerRank string 'Alternate'" "$PLIST"
    /usr/libexec/PlistBuddy -c "Add :CFBundleDocumentTypes:0:LSItemContentTypes array" "$PLIST"
    /usr/libexec/PlistBuddy -c "Add :CFBundleDocumentTypes:0:LSItemContentTypes:0 string 'com.adobe.pdf'" "$PLIST"
    # Force LaunchServices to re-register so Finder picks up the PDF association
    /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister \
        -f "dist/PDF Page Splitter.app" 2>/dev/null || true
    echo "Info.plist patched: app now accepts PDF drops on its icon."
fi

# macOS: package the .app into a .dmg for distribution
if [ "$(uname -s)" = "Darwin" ] && [ -d "dist/PDF Page Splitter.app" ]; then
    echo "Creating .dmg..."
    DMG_STAGE="$(mktemp -d)/dmg-stage"
    mkdir -p "$DMG_STAGE"
    cp -R "dist/PDF Page Splitter.app" "$DMG_STAGE/"
    ln -s /Applications "$DMG_STAGE/Applications"
    rm -f "dist/PDF Page Splitter.dmg"
    hdiutil create \
        -volname "PDF Page Splitter" \
        -srcfolder "$DMG_STAGE" \
        -ov -format UDZO \
        "dist/PDF Page Splitter.dmg" >/dev/null
    rm -rf "$DMG_STAGE"
    echo ".dmg created: dist/PDF Page Splitter.dmg"
fi

echo ""
echo "Build complete. Output:"
ls -la dist/
echo ""
echo "Mac users: first launch may show 'unidentified developer.'"
echo "  → Right-click the .app → Open → Open. Mac remembers after that."
