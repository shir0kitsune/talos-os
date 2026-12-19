#!/usr/bin/env python3
# Talos OS — установка приложений, отмеченных на странице «Приложения» (модуль netinstall).
# Вместо стандартного модуля packages: тот ставит всё одной транзакцией pacman, и один пакет,
# которого нет в репозиториях (AUR), срывает установку всех остальных.
# Вся логика — в /usr/bin/talos-apps-install (её же использует talos-apps в установленной системе).
import subprocess
import libcalamares

INSTALLER = "/usr/bin/talos-apps-install"


def pretty_name():
    return "Установка выбранных приложений"


def selected_packages():
    """Имена пакетов из packageOperations, которые заполняет netinstall."""
    names = []
    for op in libcalamares.globalstorage.value("packageOperations") or []:
        for key in ("install", "try_install"):
            for p in op.get(key, []) or []:
                name = p.get("package") if isinstance(p, dict) else p
                if name:
                    names.append(str(name))
    return list(dict.fromkeys(names))


def run():
    pkgs = selected_packages()
    if not pkgs:
        libcalamares.utils.debug("talosapps: ничего не выбрано")
        return None
    root = libcalamares.globalstorage.value("rootMountPoint")
    user = libcalamares.globalstorage.value("username") or ""
    cmd = [INSTALLER, "--root", root, "--user", user] + pkgs
    libcalamares.utils.debug("talosapps: " + " ".join(cmd))
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in proc.stdout:
            line = line.rstrip()
            if line.startswith("@@progress "):
                try:
                    libcalamares.job.setprogress(float(line.split()[1]))
                except ValueError:
                    pass
            elif line:
                libcalamares.utils.debug(line)
        proc.wait()
        if proc.returncode != 0:
            libcalamares.utils.warning("talosapps: talos-apps-install завершился с кодом %d" % proc.returncode)
    except Exception as e:  # установка приложений не должна срывать установку системы
        libcalamares.utils.warning("talosapps: %s" % e)
    return None
