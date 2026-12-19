#!/usr/bin/env python3
# Talos OS — установка базовой системы способом, выбранным на странице «Способ установки»
# (packagechooser@installmode): онлайн (pacstrap свежих пакетов из сети) или офлайн (распаковка образа).
# Заменяет unpackfs: тот умеет только распаковку и ищет образ по одному жёсткому пути.
#   онлайн без сети/при сбое → talos-online-install сам распакует образ;
#   офлайн без образа (Ventoy и т. п.) → если есть сеть, ставим онлайн, иначе ошибка.
import os, re, socket, subprocess
import libcalamares

ONLINE = "/usr/bin/talos-online-install"
FIND = "/usr/bin/talos-find-airootfs"


def pretty_name():
    return "Установка системы"


def chosen_mode():
    """Выбор со страницы packagechooser (ключ packagechooser_<id> в globalstorage)."""
    gs = libcalamares.globalstorage
    for k in gs.keys():
        if not str(k).startswith("packagechooser"):
            continue
        v = gs.value(k)
        vals = v if isinstance(v, (list, tuple)) else str(v).split(",")
        for x in vals:
            x = str(x).strip().lower()
            if x in ("online", "offline"):
                return x
    return "offline"


def have_net():
    for host in ("geo.mirror.pkgbuild.com", "archlinux.org"):
        try:
            socket.getaddrinfo(host, 443)
            return True
        except OSError:
            pass
    return False


def run_logged(cmd, parse):
    """Запуск с построчным разбором вывода (прогресс) и записью в журнал Calamares."""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        line = line.rstrip()
        if not parse(line) and line:
            libcalamares.utils.debug(line)
    return p.wait()


def online(root):
    def parse(line):
        if line.startswith("@@progress "):
            try:
                libcalamares.job.setprogress(float(line.split()[1]))
            except ValueError:
                pass
            return True
        return False
    rc = run_logged([ONLINE, root], parse)
    if rc != 0:
        return ("Онлайн-установка не удалась", "Подробности — в журнале установки (строки [talos-online-install]).")
    return None


def offline(root):
    r = subprocess.run([FIND], capture_output=True, text=True)
    sfs = r.stdout.strip()
    if r.returncode != 0 or not sfs:
        if have_net():
            libcalamares.utils.warning("talosinstall: образ не найден — переключаюсь на онлайн-установку")
            return online(root)
        return ("Образ live-системы не найден",
                "Так бывает при загрузке через Ventoy. Подключитесь к интернету и выберите онлайн-установку "
                "или запишите ISO на флешку напрямую.")
    libcalamares.utils.debug("talosinstall: распаковка " + sfs)
    pct = re.compile(r"(\d{1,3})%")

    def parse(line):
        m = pct.search(line)
        if m:
            libcalamares.job.setprogress(min(int(m.group(1)), 100) / 100.0)
            return True
        return False
    cmd = ["unsquashfs", "-f", "-d", root, "-percentage", sfs]
    rc = run_logged(cmd, parse)
    if rc != 0:   # старый squashfs-tools без -percentage
        rc = run_logged(["unsquashfs", "-f", "-d", root, sfs], parse)
    if rc != 0:
        return ("Распаковка образа не удалась", "unsquashfs завершился с кодом %d" % rc)
    return None


def run():
    root = libcalamares.globalstorage.value("rootMountPoint")
    if not root or not os.path.isdir(root):
        return ("Не найден корень устанавливаемой системы", str(root))
    mode = chosen_mode()
    libcalamares.utils.debug("talosinstall: способ установки — " + mode)
    return online(root) if mode == "online" else offline(root)
