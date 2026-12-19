# TALOS OS 0.2.5 — Arch Linux + KDE Plasma в стиле Arknights: Endfield

> Фан-проект. Не связан с Hypergryph / Gryphline. Логотип, иконки, звуки и обои созданы с нуля,
> ресурсов игры в проекте нет.

## Сборка установочного ISO-образа (нужен Arch Linux)

```bash
git clone https://github.com/Kitsune2024/talos-os.git
cd talos-os
./build.sh                # с Calamares (собирается из AUR в work/, в систему сборки не ставится)
./build.sh --no-aur       # без Calamares (останется archinstall)
./build.sh --refresh-aur  # заново скачать PKGBUILD calamares / reflector-simple / paru-bin / octopi-git
./build.sh --regen        # заново сгенерировать графику, иконки, звуки
# ISO: ./out/
```

Проверка: `run_archiso -u -i out/talos-os-*.iso` (пакеты `qemu-desktop`, `edk2-ovmf`).

## Команды

```bash
talos-theme dark|light     # смена Day/Night: схема, Plasma-тема, окна, иконки, обои
talos-apps                 # выбор и установка приложений по категориям
sudo talos-chaotic         # подключить Chaotic-AUR
sudo talos-prune-live /    # убрать остатки live-образа из установленной системы
talos-preview-login        # показать экран входа в окне (тестовый режим)
sudo talos-login-theme light|dark   # оформление экрана входа
talos-install-launcher     # установщик (в live — ярлык на рабочем столе)
```
Экран входа в тёмном варианте: `sudo talos-login-theme dark`

## Структура

```
build.sh · overlay/ (пакеты, live-пользователь, polkit) · tools/ (генераторы)
pkg/            talos-os-branding   (темы, иконки, звуки, экран входа, Plymouth, GRUB, скрипты)
pkg-calamares/  talos-calamares-config (settings, modules, брендинг, post-install)
```

## Сборка отдельного пакета с темами, обоями и плазмоидами для уже рабочей Arch-based системы с KDE Plasma (точно работает на чистом Arch Linux)

Для talos-os-branding:

```bash
git clone https://github.com/Kitsune2024/talos-os.git
cd talos-os/pkg
makepkg -i
```
