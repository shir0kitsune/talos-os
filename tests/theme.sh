#!/bin/bash
# Exercise CLI routing in an isolated profile. No running Plasma session required.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export HOME=$tmp XDG_CONFIG_HOME=$tmp XDG_CACHE_HOME=$tmp TRACE=$tmp/calls
export PATH="$tmp:$PATH"
# Mask the absolute-path helper too so even hosts with Plasma cannot change their theme.
sed 's|^  for c in /usr/lib/plasma-changeicons .*; do|  for c in "$HOME/no-helper"; do|' pkg/data/bin/talos-theme > "$tmp/theme"
export SH_CMD=$BASH
for name in talos-theme talos-mood plasma-apply-colorscheme plasma-apply-desktoptheme plasma-apply-cursortheme plasma-apply-wallpaperimage kwriteconfig6 kreadconfig6 dbus-send; do
  cat > "$tmp/$name" <<'STUB'
#!/bin/sh
name=${0##*/}
case $name in
  talos-theme) exec "$SH_CMD" "$HOME/theme" "$@";;
  talos-mood) exec "$SH_CMD" pkg/data/bin/talos-mood "$@";;
  kreadconfig6) echo "$SCHEME"; exit 0 ;;
esac
echo "$name $*" >> "$TRACE"
if [ "$name" = "$FAIL" ]; then exit 1; fi
STUB
done
# chmod is unnecessary for MSYS on NTFS.
if command -v chmod >/dev/null; then chmod +x "$tmp"/*; fi
export SCHEME=EndfieldLight FAIL=
[[ $(talos-mood status) == "endfield light" ]]
talos-mood perlica dark
grep -Fxq 'plasma-apply-colorscheme PerlicaDark' "$TRACE"
grep -Fxq 'plasma-apply-wallpaperimage /usr/share/wallpapers/Talos-Perlica' "$TRACE"
grep -Fxq 'plasma-apply-cursortheme Talos-Perlica-Cursors' "$TRACE"
grep -q 'DefaultProfile PerlicaDark.profile' "$TRACE"
grep -q 'key Theme Talos-Perlica-Dark' "$TRACE"
export SCHEME=PerlicaDark
[[ $(talos-mood status) == "perlica dark" ]]
: > "$TRACE"
talos-theme day
grep -Fxq 'plasma-apply-colorscheme PerlicaLight' "$TRACE"
if grep -q wallpaperimage "$TRACE"; then exit 1; fi
talos-mood endfield light keep
grep -Fxq 'plasma-apply-cursortheme breeze_cursors' "$TRACE"
if grep -Eq 'wallpaperimage|kscreenlockerrc' "$TRACE"; then exit 1; fi
: > "$TRACE"
talos-mood endfield
grep -Fxq 'plasma-apply-colorscheme EndfieldDark' "$TRACE"
grep -Fxq 'plasma-apply-wallpaperimage /usr/share/wallpapers/Talos-Ridge' "$TRACE"
: > "$TRACE"
if talos-theme invalid 2>/dev/null || talos-mood invalid 2>/dev/null; then exit 1; fi
if [[ -s $TRACE ]]; then exit 1; fi
export FAIL=plasma-apply-desktoptheme
if talos-mood perlica dark 2>/dev/null; then exit 1; fi
if grep -q wallpaperimage "$TRACE"; then exit 1; fi
"$SH_CMD" pkg/data/bin/talos-priestess perlica | grep -q 'EF-04'
echo 'Talos theme tests OK'
