# TALOS OS 0.2.4 — Arch Linux + KDE Plasma в стиле Arknights: Endfield

> Фан-проект. Не связан с Hypergryph / Gryphline. Логотип, иконки, звуки и обои созданы с нуля,
> ресурсов игры в проекте нет.


## Патч 0.2.4

**fstab при btrfs.** После модуля `fstab` запускается `talos-fix-fstab` (`shellprocess@fixfstab`): btrfs-записи пересобираются по реально
смонтированным подтомам (`findmnt`): один UUID, `subvol=<путь>` для каждого подтома, без `subvolid`, `fs_passno=0`, `compress=zstd:1`
(+`discard=async` на SSD), подтом `@swap` без сжатия. EFI, swap и tmpfs-строки не трогаются; на ext4/xfs шаг ничего не делает; при
неуверенности файл остаётся как его записал Calamares. Лог: `[talos-fix-fstab]` в `session.log`. `fstab.conf` согласован с `mount.conf`;
мёртвый `shellprocess_genfstab.conf` (дублировал бы записи) удалён.

**Ключи pacman («signature ... is unknown trust»).** В установленной системе не было доверенных ключей Arch: инициализация keyring в `arch-chroot` при сбое лишь печатала `WARN` и ссылалась на «первую загрузку», которой не существовало. Теперь: `talos-keyring` (создаёт keyring и **проверяет** число доверенных ключей), три попытки в `talos-post-install` и сервис `talos-keyring.service` как страховка при первой загрузке. Ручной ремонт: `sudo talos-keyring --force`.

**Модуль `packages` («Package installation has been skipped: no internet»).** Ключ `hasInternet` создаёт только проверка `internet` в `welcome.conf` (`check`), устаревший `checkHasInternet` ничего не давал — поэтому модуль всегда пропускался. Проверка добавлена (необязательная: офлайн-установка по-прежнему возможна, но пакеты «настроений» тогда не ставятся). Скрытая проблема: список `remove` в `packages.conf` одной транзакцией `pacman -Rs` падал бы на зависимостях (`cryptsetup` нужен `systemd`, `pciutils` — `talos-os-branding`) и обрывал установку. Теперь удаление live-пакетов делает `talos-prune-live` (список — `live-only-packages.txt`): по одному пакету, только если от него ничего не зависит; `talos-post-install` получает корень от Calamares (`${ROOT}`) вместо угадывания по `/tmp`.
Если ISO собирается повторно, очистите `repo/` и `work/pkgbuild*` — в `work/pkgbuild2` лежит устаревшая копия `talos-post-install`.

**Темы.**

| Что | Исправление |
|---|---|
| Иконки в тёмной теме | Новая тема `Talos-Endfield-Dark` (наследует `breeze-dark`); `talos-theme` переключает тему иконок вместе со схемой |
| Цветовые схемы | Тёмная: подсказка была светлой с жёлтым текстом (контраст 1.08) — теперь тёмная. Светлая: жёлтый/зелёный/оранжевый/ссылки на светлом фоне (1.9–3.5) затемнены. Все пары ≥ 4.5 (текст) / ≥ 3 (декор). Файлы Plasma-тем синхронизированы |
| Konsole | `Color7` («белый») был почти невидим на светлом фоне; обе схемы (`Endfield`, `EndfieldDark`) пересчитаны, добавлен профиль `TalosDark` (переключается `talos-theme`) |
| Экран входа | 0.2.5: Plasma Login Manager вместо SDDM (см. «Экран входа» ниже) |
| Splash, GRUB | Серый подзаголовок затемнён (2.9 → 5.5) |
| Установщик, логотип | Логотип в боковой панели был тёмным на чёрном — теперь светлый (`gen_calamares.py` берёт `talos-os-dark.png`) |
| Calamares | В `stylesheet.qss` у полей ввода был светлый фон без цвета текста → в тёмной схеме текст был белым по белому |

Инструменты: `tools/audit_contrast.py` (проверка, код 1 при нарушениях), `tools/fix_schemes.py`, `tools/gen_konsole.py`.
Схема, добавленная вручную через «Параметры системы», не переключает иконки и декорацию окон сама — используйте `talos-theme dark|light`.

## Патч 0.2.1

| Что | Как |
|---|---|
| **NVIDIA (open)** | `talos-gpu` определяет карту; Turing и новее → `nvidia-open` (+ `nvidia-utils`, `nvidia-settings`, `egl-wayland`, `libva-nvidia-driver`, `lib32-nvidia-utils` при включённом multilib, `nvidia-prime` на гибридных ноутбуках). Для Pascal и старше открытые модули не подходят: остаётся Mesa/nouveau |
| **AMD** | `mesa` + `vulkan-radeon` (+ lib32-версии для Steam). Открытые драйверы AMD и Intel уже в ISO, работают офлайн |
| **Intel** | `mesa` + `vulkan-intel` + `intel-media-driver` |
| Когда ставится | Calamares вызывает `talos-gpu --auto` при установке (нужна сеть; без сети шаг пропускается). Позже: `sudo talos-gpu` или ярлык «GPU Drivers» |
| **Dolphin** | Пакеты `kio-extras`, `kio-admin`, `kio-fuse`, `dolphin-plugins`, `ffmpegthumbs`, `kdegraphics-thumbnailers`: превью, MTP/SMB/SFTP, «открыть от root». Закреплён на панели, назначен менеджером файлов по умолчанию |
| **Браузер** | Firefox (+ русская локализация) закреплён на панели и назначен браузером по умолчанию. Другие браузеры — категория «Браузеры» в установщике и в `talos-apps` |
| Закрепление на панели | Работает и на уже существующей панели: `talos-firstrun` дописывает Dolphin, Firefox, Konsole при следующем входе |
| Пасхалка | Для тех, кто любит искать. Подсказки: терминал, экран входа, ночные обои, редкая строка при открытии терминала |

> `talos-gpu` выполняет `pacman -Syu`, а не `-Sy`: на Arch частичные обновления не поддерживаются (драйвер должен совпасть с версией ядра).

## Патчи 0.2.2 / 0.2.3

- **0.2.2** — папка `qml` рядом с конфигурацией Calamares (ссылка на `/usr/share/calamares/qml`), самолечение в `talos-install-launcher`.
- **0.2.3** — из последовательности Calamares убран модуль `displaymanager` (он падал с «не выбран экран входа»).
  Экран входа теперь включается скриптом `talos-post-install`: ссылка `display-manager.service → sddm.service`, тема `talos`, автовход live-сессии удаляется.

## Что нового в 0.2

| Что | Как |
|---|---|
| Логотип белый в тёмной теме | SVG-иконка `talos-os` перекрашивается под цветовую схему (контур = цвет текста, акцент = жёлтый) |
| Конфликт с `.bashrc` | Файл `/etc/skel/.bashrc` из пакета убран (он принадлежит пакету `bash`). Оформление оболочки лежит в `/usr/share/talos/bashrc` и подключается строкой в `~/.bashrc` при первом входе |
| Звуки интерфейса | Тема `talos`: 36 звуков (вход/выход, уведомления, ошибки, устройства, питание, скриншот, корзина…), синтез с нуля в духе «шингов» и техно-блипов игры |
| Иконки | Тема `Talos-Endfield` / `Talos-Endfield-Dark` (0.2.5, `tools/gen_icons.py`): ~105 своих значков, 344 имени — приложения KDE и Talos, все категории меню, папки и места, устройства, ~45 типов файлов. Трей: свои значки сети (Wi-Fi «шевронами», проводная, сотовая, VPN, режим полёта), звука и микрофона, батареи (заряд — жёлтым, критический уровень — красным), Bluetooth, яркости, ночной цветовой схемы, буфера обмена, подключённых устройств, уведомлений, обновлений, медиаплеера и Caps/Num Lock, нарисованные под 22 px. Значки трея сторонних приложений (например, монохромный Telegram из Breeze) не перекрываются. Из Breeze остаются монохромные значки действий и значки сторонних приложений с логотипами |
| Plasma-тема | Теперь корректная (в 0.1 не хватало `metadata.json`, тема не применялась). Две темы: Day и Night; панель задач с жёлтой полосой активного окна |
| Plasma-тема 0.2.5 | Полный набор элементов (`tools/gen_plasmatheme.py`): панель с жёлтой меткой, диалоги и подсказки с тенью, кнопки, поля ввода, пункты списков, вкладки, ползунки, полосы прокрутки и прогресса, заголовки виджетов. Срезанные углы, линии 1 px, без размытия |
| Экран входа | HUD-рамка, угловые скобки, вертикальная подпись, предупреждение Caps Lock. Посмотреть без выхода из сеанса: `talos-preview-login` |
| Calamares | Собирается из AUR при сборке ISO (в систему сборки не ставится), онлайн/офлайн-установка, брендинг Endfield (чёрная боковая панель, жёлтое выделение) |
| Приложения | Страница «Приложения» в установщике (категории, галочки) + приложение **Приложения Talos** (`talos-apps`) |

## Приложения (в духе EndeavourOS)

В установщике после страницы пользователя — список популярных программ по категориям; нужные отмечаются галочкой
(«Основное» отмечено по умолчанию). Отбор — по популярности среди пользователей Arch (pkgstats, голоса AUR).

| Категория | Приложения (* — из AUR) |
|---|---|
| Основное | Кодеки GStreamer, VLC, 7-Zip, Шрифты Microsoft*, Орфография RU/EN, Flatpak |
| Браузеры | Chromium, Google Chrome*, Brave*, Vivaldi, Яндекс Браузер*, Zen Browser*, LibreWolf*, Tor Browser |
| Общение | Telegram, Discord, Vesktop*, Thunderbird, Signal, Element, Zoom*, Slack* |
| Офис и учёба | LibreOffice, ONLYOFFICE*, Obsidian, Calibre, Xournal++, Anki* |
| Мультимедиа | mpv, Haruna, Elisa, Strawberry, Spotify, qBittorrent, yt-dlp |
| Графика и фото | Krita, GIMP, Inkscape, darktable, KolourPaint, Blender |
| Видео, звук и стриминг | OBS Studio, Kdenlive, Shotcut, HandBrake, Audacity |
| Игры | Steam, Lutris, Heroic*, PortProton*, Bottles*, ProtonUp-Qt*, Prism Launcher, GameMode, MangoHud, Gamescope |
| Разработка | Visual Studio Code*, Code - OSS, VSCodium*, Zed, JetBrains Toolbox*, Android Studio*, Neovim, GitHub CLI, Docker, Podman, Node.js, Python: pip, Rust, Go, Java (OpenJDK), C/C++, DBeaver, Postman* |
| Виртуализация | virt-manager, VirtualBox, Distrobox |
| Система и безопасность | Timeshift, GParted, btop, Filelight, KCalc, KDE Connect, Syncthing, KeePassXC, Bitwarden, UFW, BleachBit, Ventoy*, Wireshark, tmux, rsync |

Как ставится (`talos-apps-install`, модуль Calamares `talosapps` вместо `packages`):
1. к пакету добавляются его дополнения из каталога (например, `docker` → `docker-compose`, `docker-buildx`);
2. для Steam и т. п. включается multilib; если чего-то нет в репозиториях Arch — подключается **Chaotic-AUR** (`talos-chaotic`);
3. одна транзакция pacman, при сбое — по одному пакету; включаются нужные службы и группы (docker, libvirt, vboxusers, wireshark);
4. что не нашлось и в Chaotic-AUR или не было сети — откладывается: при первом входе `talos-apps --pending` предложит
   поставить это (репозитории + `paru` для AUR).

Позже — `talos-apps` (меню «Приложения Talos»): те же категории, установленное отмечено.
Каталог: `pkg/data/share/talos/apps.json`; страница установщика генерируется из него `tools/gen_apps.py` (build.sh делает это сам).

## Экран входа (Plasma Login Manager)

С 0.2.5 вместо SDDM — Plasma Login Manager (`plasmalogin.service`). QML-тем у него нет: экран входа рисует сама
Plasma, поэтому оформление Talos складывается из системных настроек:

| Что | Откуда |
|---|---|
| Обои (Talos Ridge, светлый/тёмный по схеме) | `/usr/lib/plasmalogin/plasmalogin.conf.d/20-talos.conf` (пакет) и `/etc/plasmalogin.conf.d/20-talos.conf` |
| Цвета, Plasma-тема, иконки, шрифты, глобальная тема | `/etc/xdg/kdeglobals`, `/etc/xdg/plasmarc` — пишет `talos-login-theme light\|dark` |

Установщик сам вызывает `talos-login-theme light`. `/etc/plasmalogin.conf` администратора и кнопка
«Применить настройки Plasma» в Параметры системы → Экран входа главнее этих умолчаний.
Обновление с 0.2.4: `sudo systemctl disable sddm && sudo systemctl enable plasmalogin && sudo talos-login-theme light`.

## Плазмоиды

| Плазмоид | Что показывает |
|---|---|
| **Мониторинг Talos** (`org.talos.sysmon`) | На панели — мини-шкалы CPU и RAM; по щелчку и на рабочем столе — загрузка CPU крупно с частотой, температурой и графиком за минуту, RAM, подкачка, диск, сеть, GPU, время работы. Данные — датчики KSystemStats |
| **Смена Talos** (`org.talos.shift`) | Часы с секундами, дата, номер недели, шкала суток; кнопки DAY / NIGHT переключают всю тему через `talos-theme`. Настройки: 12/24 ч, ведущий ноль, разделитель времени (и мигание), положение секунд (вверху на уровне цифр, по базовой линии, тем же размером, скрыть), порядок и разделитель даты |
| **Погода Talos** (`org.talos.weather`) | Текущая погода (температура, ветер, влажность, давление, осадки), прогноз через 3 часа и на 7 дней со шкалой мин–макс; на панели — значок и температура. Данные — MET Norway (поставщик GNOME Weather) через `talos-weather`, местоположение по IP (ipinfo.io) или вручную: поиск города (OpenStreetMap Nominatim) или координаты. Кеш — `~/.cache/talos-weather`, без сети показываются последние данные с пометкой OFFLINE. Контакт для User-Agent MET Norway — в `/etc/talos/weather.conf` |

Оба уже стоят в раскладке по умолчанию (мониторинг — на панели, часы — на рабочем столе); добавить вручную:
ПКМ по рабочему столу → «Добавить виджеты» → поиск «Talos».

## Установщик: онлайн и офлайн

Сразу после приветствия Calamares показывает страницу **«Способ установки»** (`packagechooser@installmode`):

| Способ | Как | Когда |
|---|---|---|
| Онлайн (по умолчанию) | `pacstrap` свежих пакетов из сети по списку образа (`/usr/share/talos/online-packages.txt`), пакеты Talos — из `/opt/talos-repo` | Есть интернет: система сразу обновлена |
| Офлайн | распаковка squashfs образа (`unsquashfs`) | Нет сети или нужна скорость; обновление потом — `sudo pacman -Syu` |

Выполняет выбранное модуль `talosinstall` (вместо `unpackfs`). Онлайн без сети или при сбое — сам переходит на
распаковку образа; офлайн без найденного образа (Ventoy) — на онлайн, если есть сеть. Если нет ни образа, ни сети,
`talos-install-launcher` предупредит до запуска установщика.

## Командная оболочка (zsh)

Оболочка по умолчанию — **zsh** с конфигурацией `/usr/share/talos/zshrc` (подключается из `~/.zshrc`):
- приглашение в стиле HUD: `▌ user@host // ~/путь  ⎇ ветка ●`, вторая строка `▶` (красная после ошибки);
  справа — код ошибки, время выполнения долгих команд, часы; root подсвечен красным;
- дополнение с меню, без учёта регистра (и для кириллицы), заголовки групп жёлтой меткой;
- подсказки из истории (zsh-autosuggestions), подсветка синтаксиса, ↑/↓ — поиск по началу команды;
- история на 50 000 строк, общая для всех вкладок; Ctrl+стрелки, Home/End/Delete как в KDE;
- сокращения: `ll`, `la`, `update` (paru или pacman), `owns <файл|команда>`, `day` / `night` (смена темы).
Свои настройки — в `~/.zshrc` после строки `source`. Вернуться на bash: `chsh -s /bin/bash`.

## Подкачка

- **zram**: сжатая подкачка в памяти размером в половину ОЗУ, zstd, приоритет выше дисковой; zswap выключен
  (`zswap.enabled=0`), настройки ядра — `/usr/lib/sysctl.d/70-talos-zram.conf` (`swappiness` = 60, как в Arch по умолчанию).
- **На диске** (выбор в установщике): раздел «small» или «с гибернацией» Calamares считает по объёму ОЗУ сам;
  файл подкачки Calamares всегда делает на 512 МиБ — `talos-swapfile` пересоздаёт его по ОЗУ
  (≤4 ГиБ: 2×ОЗУ; 4–8 ГиБ: 8 ГиБ; больше: = ОЗУ; не больше 25 % свободного места).

## Сборка (на Arch Linux)

```bash
tar xf talos-os.tar.gz && cd talos-os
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

## Честные ограничения

- **Среда разработки без Arch и сети: ISO не собирался.** Проверялись: синтаксис bash/JS/YAML/SVG/JSON, dry-run обоих `package()`,
  рендер иконок, генерация звуков, тест скриптов на заглушках. **Не проверялись**: QML (вход, сплэш, слайдшоу),
  скрипт Plymouth, Plasma-тема и плазмоиды в живом Plasma, Calamares-конфиги, `mkarchiso`. Возможны правки.

- **Calamares** собирается из PKGBUILD AUR (`work/calamares`, обновить — `--refresh-aur`). Конфиг подготовлен под
  версию 3.3+; при несовпадении имён ключей Calamares напишет это в лог (`/root/.cache/calamares/session.log`).
  Образ ищет `talos-find-airootfs`: обычная флешка, Ventoy (`/dev/mapper/ventoy`) и `copytoram` поддержаны.
- Экран входа в live-сессии не виден (автовход) — используйте `talos-preview-login`.
- Рамки окон — Aurorae-декорация `Talos Endfield` / `Talos Endfield Dark` (0.2.5, `tools/gen_aurorae.py`): тёмный заголовок
  с жёлтой сигнальной линией, плоские кнопки, при наведении — жёлтая плашка со срезанным углом. Курсор — Breeze.
- Звуки: KDE берёт их из темы `talos` (наследует `ocean` для остальных событий); громкость и включение событий — в Параметры системы → Уведомления.
