#!/usr/bin/env python3
"""Генерирует страницу «Приложения» установщика (Calamares netinstall) из каталога pkg/data/share/talos/apps.json.
Каталог — единственный источник: его же читают talos-apps (после установки) и talos-apps-install.
Запускается build.sh при каждой сборке; зависимостей нет."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "pkg", "data", "share", "talos", "apps.json")
OUT = os.path.join(ROOT, "pkg-calamares", "data", "config", "netinstall.yaml")

def q(s): return json.dumps(s, ensure_ascii=False)          # JSON-строка — валидный YAML-скаляр

cat = json.load(open(SRC, encoding="utf-8"))
y = ["# СГЕНЕРИРОВАНО tools/gen_apps.py из pkg/data/share/talos/apps.json — правьте каталог, а не этот файл.",
     "# Пакеты ставит модуль talosapps (talos-apps-install): дополнительные пакеты, Chaotic-AUR, службы и группы",
     "# берутся из каталога; недоступное без сети или вне репозиториев ставится через paru при первом входе."]
for c in cat["categories"]:
    desc = c.get("desc", "")
    y += [f"- name: {q(c['name'])}",
          f"  description: {q(desc)}",
          f"  selected: {'true' if c.get('selected') else 'false'}",
          f"  expanded: {'true' if c.get('expanded') else 'false'}",
          "  critical: false",
          "  packages:"]
    for i in c["items"]:
        label = f"{i['title']} — {i['desc']}" + ("  [AUR]" if i.get("aur") else "")
        y += [f"    - name: {i['pkg']}", f"      description: {q(label)}"]
open(OUT, "w", encoding="utf-8").write("\n".join(y) + "\n")
print("netinstall.yaml:", sum(len(c["items"]) for c in cat["categories"]), "приложений в", len(cat["categories"]), "категориях")
