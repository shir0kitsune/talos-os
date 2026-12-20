#!/bin/bash
# Talos OS 0.3.3 — сборка ISO. Запускать на Arch Linux под ОБЫЧНЫМ пользователем (sudo спросит сам).
#   ./build.sh                 полная сборка с Calamares
#   ./build.sh --no-aur        без Calamares (установка через archinstall)
#   ./build.sh --refresh-aur   заново скачать PKGBUILD пакетов из AUR (calamares, reflector-simple, paru-bin, octopi-git)
#   ./build.sh --regen         перегенерировать графику/иконки/звуки (нужны python-pillow, python-numpy, ffmpeg)
#
# В систему сборки ничего лишнего не ставится: Calamares и пакеты AUR собираются makepkg в work/,
# их зависимости для сборки ставятся на время и удаляются (makepkg -sr). Результат — локальный
# репозиторий repo/, из которого mkarchiso берёт пакеты Talos.
set -Eeuo pipefail
# при любой ошибке — какая команда и где остановила сборку (раньше скрипт мог завершиться молча)
trap 'echo "ОШИБКА: строка $LINENO, код $?: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$(readlink -f "$0")")"
TOP=$PWD; WORK=$TOP/work; OUT=$TOP/out; REPO=$TOP/repo
AUR=1; REGEN=0; REFRESH=0
# пакеты AUR в образе; их зависимости из AUR (если есть) находятся и собираются автоматически
AUR_PKGS=(calamares reflector-simple paru-bin octopi-git qt-sudo alpm_octopi_utils-git)
for a in "$@"; do case $a in
  --no-aur) AUR=0;; --regen) REGEN=1;; --refresh-aur) REFRESH=1;;
  -h|--help) sed -n '2,10p' "$0"; exit 0;;
  *) echo "unknown option $a"; exit 1;;
esac; done

[[ $EUID -ne 0 ]] || { echo "Не запускайте от root (makepkg откажется). sudo будет вызван сам."; exit 1; }
[[ -f /etc/arch-release ]] || { echo "Сборка возможна только на Arch Linux (нужны archiso и pacman)."; exit 1; }
free_gb=$(df -BG --output=avail "$TOP" | tail -1 | tr -dc 0-9)
(( free_gb >= 20 )) || echo "WARN: свободно ${free_gb} ГБ, рекомендуется не меньше 20 ГБ"

echo "==> [1/6] Зависимости сборки"
# система сборки обновляется целиком: makepkg -s ставит зависимости из свежих баз, частичное обновление ломает сборку
sudo pacman -Syu --needed --noconfirm archiso base-devel git python
RELENG=/usr/share/archiso/configs/releng
[[ -d $RELENG ]] || { echo "Не найден $RELENG"; exit 1; }

if (( REGEN )); then
  echo "    перегенерация ресурсов"
  sudo pacman -S --needed --noconfirm python-pillow python-numpy ffmpeg
  for g in gen_assets gen_plasmatheme gen_wallpapers gen_aurorae gen_icons gen_sounds gen_calamares gen_installmode gen_boot gen_perlica; do
    python3 "tools/$g.py"
  done
fi
python3 tools/gen_apps.py            # страница «Приложения» установщика из каталога apps.json

echo "==> [2/6] PKGBUILD из AUR"
aur_fetch() {   # скачать PKGBUILD (или обновить при --refresh-aur)
  local p=$1
  if (( REFRESH )) || [[ ! -f $WORK/$p/PKGBUILD ]]; then
    rm -rf "${WORK:?}/$p"
    git clone --depth 1 "https://aur.archlinux.org/$p.git" "$WORK/$p" >/dev/null 2>&1 \
      || { echo "ОШИБКА: пакета $p нет в AUR (или нет сети)"; exit 1; }
  fi
}
in_repos() {    # зависимость есть в репозиториях Arch (в том числе как provides); установленное в системе сборки
  pacman -Sddp --print-format %n "$1" >/dev/null 2>&1   # не в счёт: в образе его не будет
}
# порядок сборки: сначала AUR-зависимости (рекурсивно), потом сам пакет
AUR_ORDER=(); AUR_DEPS=()
declare -A AUR_SEEN=()
aur_resolve() {
  local p=$1 dep d
  [[ -n ${AUR_SEEN[$p]:-} ]] && return; AUR_SEEN[$p]=1
  aur_fetch "$p"
  while read -r dep; do
    d=${dep%%[<>=]*}
    [[ -z $d ]] && continue
    in_repos "$d" && continue
    echo "    $p требует $d из AUR"
    aur_resolve "$d"; AUR_DEPS+=("$d")
  done < <(cd "$WORK/$p" && makepkg --printsrcinfo 2>/dev/null | sed -nE 's/^\s*(depends|makedepends|checkdepends) = //p')
  AUR_ORDER+=("$p")
}
if (( AUR )); then
  mkdir -p "$WORK"
  for p in "${AUR_PKGS[@]}"; do aur_resolve "$p"; done
  for p in "${AUR_ORDER[@]}"; do echo "    $p: $(grep -m1 '^pkgver=' "$WORK/$p/PKGBUILD")"; done
else
  echo "    пропущено (--no-aur)"
fi

echo "==> [3/6] Сборка пакетов → локальный репозиторий"
rm -rf "$REPO" && mkdir -p "$REPO"
# пакеты Talos: только данные и скрипты, зависимости в системе сборки не нужны (-d)
( cd pkg && PKGDEST="$REPO" BUILDDIR="$WORK/pkgbuild" makepkg -fd --noconfirm )
if (( AUR )); then
  ( cd pkg-calamares && PKGDEST="$REPO" BUILDDIR="$WORK/pkgbuild2" makepkg -fd --noconfirm )
  # AUR: зависимости для сборки ставятся в систему сборки на время; в конце удаляется всё, чего не было
  # до сборки (по снимку списка пакетов). makepkg -r не используется: при неудачном удалении зависимостей
  # он возвращает ошибку уже ПОСЛЕ успешной сборки, и set -e обрывал build.sh.
  HOST_BEFORE=$(pacman -Qq | sort)
  cleanup_aur() {
    local extra
    extra=$(comm -13 <(printf '%s\n' "$HOST_BEFORE") <(pacman -Qq | sort))
    [[ -n $extra ]] || return 0
    echo "    удаляю временные зависимости сборки: $(wc -w <<<"$extra") пак."
    # всё это поставлено самой сборкой, поэтому можно без проверки зависимостей между ними
    sudo pacman -Rdd --noconfirm $extra >/dev/null || echo "WARN: не удалось удалить: $extra"
    HOST_BEFORE=$(pacman -Qq | sort)
  }
  trap cleanup_aur EXIT
  for p in "${AUR_ORDER[@]}"; do
    echo "    сборка $p"
    ( cd "$WORK/$p" && PKGDEST="$REPO" BUILDDIR="$WORK/build-$p" makepkg -fs --noconfirm --needed ) \
      || echo "WARN: makepkg $p завершился с ошибкой — проверяю, собран ли пакет"
    mapfile -t built < <(cd "$WORK/$p" && PKGDEST="$REPO" makepkg --packagelist)
    for f in "${built[@]}"; do
      [[ $f == *-debug-* ]] && continue                      # отладочные символы (OPTIONS=debug) не обязательны
      [[ -f $f ]] || { echo "ОШИБКА: пакет $p не собран (нет ${f##*/})"; exit 1; }
    done
    # AUR-зависимость, нужная для сборки следующих пакетов, — поставить в систему сборки (уберёт cleanup_aur)
    if printf '%s\n' "${AUR_DEPS[@]}" | grep -qxF -- "$p"; then
      inst=(); for f in "${built[@]}"; do [[ -f $f && $f != *-debug-* ]] && inst+=("$f"); done
      sudo pacman -U --noconfirm --needed --asdeps "${inst[@]}"
    fi
  done
  cleanup_aur
fi
repo-add -q "$REPO/talos.db.tar.zst" "$REPO"/*.pkg.tar.zst

echo "==> [4/6] Профиль archiso на основе releng"
sudo rm -rf "$WORK/profile" "$WORK/archiso-tmp" && mkdir -p "$WORK"
cp -a "$RELENG" "$WORK/profile"
P=$WORK/profile

# список пакетов: releng + Talos (+ установщик), без повторов, порядок сохраняется.
# Из releng убираются пакеты, которые заменяет Talos: grml-zsh-config владеет /etc/skel/.zshrc и /etc/zsh/zshrc
# и конфликтует с talos-os-branding (у Talos своя конфигурация zsh — /usr/share/talos/zshrc).
DROP_PKGS=(grml-zsh-config)
{ cat "$P/packages.x86_64"
  grep -vE '^\s*(#|$)' "$TOP/overlay/packages.extra"
  (( AUR )) && grep -vE '^\s*(#|$)' "$TOP/overlay/packages.calamares"
  true
} | sed 's/[[:space:]]*$//' | awk 'NF && !seen[$0]++' \
  | grep -vxF -f <(printf '%s\n' "${DROP_PKGS[@]}") > "$P/packages.x86_64.new"
mv "$P/packages.x86_64.new" "$P/packages.x86_64"

# сеть: NetworkManager вместо iwd/systemd-networkd из releng
rm -f  "$P"/airootfs/etc/systemd/system/multi-user.target.wants/{iwd,systemd-networkd,systemd-resolved}.service \
       "$P"/airootfs/etc/systemd/system/sockets.target.wants/systemd-networkd.socket \
       "$P"/airootfs/etc/systemd/system/network-online.target.wants/systemd-networkd-wait-online.service \
       "$P"/airootfs/etc/systemd/system/dbus-org.freedesktop.network1.service \
       "$P"/airootfs/etc/systemd/system/dbus-org.freedesktop.resolve1.service \
       "$P"/airootfs/etc/resolv.conf
rm -rf "$P"/airootfs/etc/systemd/network

# локальный репозиторий Talos — только для сборки образа (в live/установленную систему не попадает:
# это pacman.conf профиля, а не airootfs; talos-post-install на всякий случай вырезает [talos])
printf '\n[talos]\nSigLevel = Optional TrustAll\nServer = file://%s\n' "$REPO" >> "$P/pacman.conf"

cp -a "$TOP/overlay/airootfs/." "$P/airootfs/"
# без Calamares ярлык установщика на рабочем столе live-сессии вёл бы в никуда
(( AUR )) || rm -f "$P/airootfs/etc/skel/Desktop/install-talos-os.desktop"

# пакеты и БД репозитория — в образ: онлайн-установка ставит из них пакеты Talos
mkdir -p "$P/airootfs/opt/talos-repo"
cp "$REPO"/*.pkg.tar.zst "$P/airootfs/opt/talos-repo/"
cp -L "$REPO"/talos.db "$REPO"/talos.files "$P/airootfs/opt/talos-repo/"

# список пакетов онлайн-установки: всё из образа, кроме live-пакетов и установщика
mkdir -p "$P/airootfs/usr/share/talos"
grep -vxF -f <(grep -vE '^\s*(#|$)' "$TOP/pkg/data/share/talos/live-only-packages.txt"
               printf '%s\n' calamares reflector-simple talos-calamares-config) "$P/packages.x86_64" \
  > "$P/airootfs/usr/share/talos/online-packages.txt"
echo "    в образе: $(wc -l < "$P/packages.x86_64") пакетов; онлайн-установка: $(wc -l < "$P/airootfs/usr/share/talos/online-packages.txt")"
# брендинг обязан попасть и в образ, и в онлайн-установку, а его пакет — в репозиторий образа
for need in talos-os-branding; do
  grep -qx "$need" "$P/airootfs/usr/share/talos/online-packages.txt" || { echo "ОШИБКА: $need выпал из списка онлайн-установки"; exit 1; }
  ls "$P"/airootfs/opt/talos-repo/"$need"-*.pkg.tar.zst >/dev/null 2>&1 || { echo "ОШИБКА: нет пакета $need в /opt/talos-repo"; exit 1; }
done
(( AUR )) && { grep -qx paru-bin "$P/airootfs/usr/share/talos/online-packages.txt" || { echo "ОШИБКА: paru-bin выпал из списка онлайн-установки"; exit 1; }; }

# live-пользователь (пароль пустой, вход — автоматически)
echo 'liveuser:x:1000:1000:Endministrator:/home/liveuser:/usr/bin/zsh' >> "$P/airootfs/etc/passwd"
echo 'liveuser:x:1000:'                                             >> "$P/airootfs/etc/group"
echo 'liveuser::14871::::::'                                        >> "$P/airootfs/etc/shadow"
echo 'liveuser:!::'                                                 >> "$P/airootfs/etc/gshadow"

sed -i -E \
  -e 's|^iso_name=.*|iso_name="talos-os"|' \
  -e 's|^iso_label=.*|iso_label="TALOS_$(date +%Y%m)"|' \
  -e 's|^iso_publisher=.*|iso_publisher="Talos OS (fan project) <https://archlinux.org>"|' \
  -e 's|^iso_application=.*|iso_application="Talos OS Live/Install Medium"|' \
  -e 's|^iso_version=.*|iso_version="0.3.3"|' \
  "$P/profiledef.sh"
perms='  ["/etc/sudoers.d"]="0:0:750"\n  ["/etc/sudoers.d/talos-live"]="0:0:440"'
(( AUR )) && perms+='\n  ["/etc/skel/Desktop/install-talos-os.desktop"]="0:0:755"'
sed -i "/^file_permissions=(/a\\$perms" "$P/profiledef.sh"

grep -rlE 'Arch Linux' "$P"/{syslinux,efiboot,grub} 2>/dev/null | xargs -r sed -i 's/Arch Linux install medium/Talos OS live medium/g; s/Arch Linux/Talos OS/g'

echo "==> [5/6] mkarchiso (долго; нужно ~15 ГБ свободного места)"
mkdir -p "$OUT"
sudo mkarchiso -v -w "$WORK/archiso-tmp" -o "$OUT" "$P"
sudo rm -rf "$WORK/archiso-tmp"          # ~10 ГБ рабочих файлов mkarchiso больше не нужны

echo "==> [6/6] Готово:"; ls -lh "$OUT"/*.iso
(( AUR )) || echo "Calamares не включён: после загрузки используйте archinstall, затем: sudo pacman -U /opt/talos-repo/*.pkg.tar.zst"
