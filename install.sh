#!/usr/bin/env bash
# Install the sancor CLI on Linux.
#
#   curl -fsSL https://<host>/install.sh | bash -s -- --version <tag>
#   bash install.sh --uninstall
#
# The package and its SHA-256 checksum come from the release. The checksum is
# verified before anything is installed. Installing from main is not supported
# until a release exists (see the release host decision in the sancor-cli change).
set -euo pipefail

# Release host. The default is the proposed GitHub releases location; confirm it
# before the first release (tracked in the sancor-cli change and issue #7).
RELEASE_BASE="${SANCOR_RELEASE_BASE:-https://github.com/obedlaws/supreme-invention/releases/download}"
PREFIX="${SANCOR_HOME:-$HOME/.local/share/sancor}"
BIN_DIR="$HOME/.local/bin"
LINK="$BIN_DIR/sancor"

die() {
    echo "install.sh: $*" >&2
    exit 1
}

usage() {
    cat <<'USAGE'
Usage: install.sh --version <tag> | --uninstall

  --version <tag>  Install or upgrade to this release (for example v0.1.0).
  --uninstall      Remove the private virtualenv and the sancor link. Projects are not touched.
USAGE
}

uninstall() {
    if [ -L "$LINK" ]; then
        target="$(readlink "$LINK")"
        case "$target" in
            "$PREFIX"/*) rm -f "$LINK"; echo "Removed $LINK" ;;
            *) die "$LINK does not point into $PREFIX; leaving it alone" ;;
        esac
    elif [ -e "$LINK" ]; then
        die "$LINK is not a link created by this installer; leaving it alone"
    fi
    if [ -d "$PREFIX" ]; then
        rm -rf "$PREFIX"
        echo "Removed $PREFIX"
    fi
    echo "sancor uninstalled. Project files were not changed."
}

TAG=""
ACTION=install
while [ $# -gt 0 ]; do
    case "$1" in
        --version)
            [ $# -ge 2 ] || die "--version needs a tag"
            TAG="$2"
            shift 2
            ;;
        --uninstall) ACTION=uninstall; shift ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; die "unknown option: $1" ;;
    esac
done

if [ "$ACTION" = uninstall ]; then
    uninstall
    exit 0
fi

command -v git >/dev/null 2>&1 || die "git is not installed. Install git, then run this installer again."
command -v python3 >/dev/null 2>&1 || die "python3 is not installed. Install Python 3.10 or newer."
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
    || die "Python 3.10 or newer is required; found $(python3 -V 2>&1)."
command -v sha256sum >/dev/null 2>&1 || die "sha256sum is required to verify the download."
command -v curl >/dev/null 2>&1 || die "curl is required to download the release."

[ -n "$TAG" ] || die "no release given. Pass --version <tag>. Installing from main is not supported yet."
VERSION="${TAG#v}"
WHEEL="sancor-${VERSION}-py3-none-any.whl"
URL="${RELEASE_BASE}/${TAG}"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "Downloading sancor ${TAG}"
curl -fsSL "$URL/$WHEEL" -o "$WORK/$WHEEL" || die "could not download $URL/$WHEEL"
curl -fsSL "$URL/$WHEEL.sha256" -o "$WORK/$WHEEL.sha256" || die "could not download the checksum for $WHEEL"

expected="$(awk 'NF { print $1; exit }' "$WORK/$WHEEL.sha256")"
actual="$(sha256sum "$WORK/$WHEEL" | awk '{ print $1 }')"
if [ -z "$expected" ] || [ "$expected" != "$actual" ]; then
    die "checksum mismatch for $WHEEL; nothing was installed."
fi

# Virtualenv scripts record their absolute path, so the venv is built at its final
# location. The previous one is kept until the new install succeeds.
mkdir -p "$PREFIX"
if [ -d "$PREFIX/venv" ]; then
    rm -rf "$PREFIX/venv.old"
    mv "$PREFIX/venv" "$PREFIX/venv.old"
fi
restore() {
    rm -rf "$PREFIX/venv"
    if [ -d "$PREFIX/venv.old" ]; then mv "$PREFIX/venv.old" "$PREFIX/venv"; fi
    die "$1"
}
python3 -m venv "$PREFIX/venv" \
    || restore "could not create a virtualenv. On Debian or Ubuntu, install the python3-venv package."
"$PREFIX/venv/bin/pip" install --quiet --disable-pip-version-check "$WORK/$WHEEL" \
    || restore "pip could not install $WHEEL"
rm -rf "$PREFIX/venv.old"

mkdir -p "$BIN_DIR"
ln -sfn "$PREFIX/venv/bin/sancor" "$LINK"
echo "Installed sancor ${VERSION} at $LINK"

case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *) echo "Warning: $BIN_DIR is not on PATH. Add it to PATH to run sancor." ;;
esac
"$LINK" --version
