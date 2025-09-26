#!/usr/bin/env python3
# mini_shell.py  — MiniShell prototype, stage 2 (configuration)

import os
import shlex
import getpass
import socket
import argparse
import sys
import traceback

class MiniShell:
    def __init__(self, vfs_path=None, startup_script=None, show_debug=True):
        self.user = getpass.getuser()
        self.host = socket.gethostname().split('.')[0]
        self.home = os.path.expanduser("~")
        self.cwd = os.getcwd()
        self.running = True

        # Конфигурация, переданная извне:
        self.vfs_path = vfs_path
        self.startup_script = startup_script
        self.show_debug = show_debug

        # Отладочный вывод конфигурации при создании
        if self.show_debug:
            print("=== MiniShell debug configuration ===")
            print(f"User: {self.user}")
            print(f"Host: {self.host}")
            print(f"CWD: {self.cwd}")
            print(f"Home: {self.home}")
            print(f"VFS path: {self.vfs_path}")
            print(f"Startup script: {self.startup_script}")
            print("=====================================")

    def make_prompt(self):
        try:
            cwd = os.path.abspath(self.cwd)
            if cwd == self.home:
                short = "~"
            elif cwd.startswith(self.home + os.sep):
                short = "~" + cwd[len(self.home):]
            else:
                short = os.path.basename(cwd) or "/"
        except Exception:
            short = "?"
        return f"{self.user}@{self.host}:{short}$ "

    def parse(self, line):
        # Возвращает список токенов или выбрасывает ValueError при ошибке разбора
        parts = shlex.split(line, posix=True)
        return parts

    def handle_command(self, parts):
        """
        Обрабатывает команду. Возвращает tuple(success: bool, stop_all: bool).
        - success=False означает ошибка (скрипт должен остановиться)
        - stop_all=True означает, что нужно завершить весь сеанс (exit)
        """
        if not parts:
            return True, False  # пустая строка — не ошибка
        cmd = parts[0]
        args = parts[1:]
        try:
            if cmd == "ls":
                # заглушка — считаем успешным выполнением
                print(f"[stub] ls called with args: {args}")
                return True, False
            elif cmd == "cd":
                # заглушка — считаем успешным выполнением
                print(f"[stub] cd called with args: {args}")
                # при желании: можно реализовать реальный os.chdir(args[0])
                return True, False
            elif cmd == "exit":
                print("Exiting shell...")
                self.running = False
                return True, True
            else:
                # Неизвестная команда — считаем это ошибкой для скрипта
                print(f"Command not found: {cmd}")
                return False, False
        except Exception:
            print("Exception while handling command:")
            traceback.print_exc()
            return False, False

    def repl_once(self, line, echo_input=True):
        """
        Выполнить одну строку. Если echo_input=True — отображаем ввод как будто пользователь ввёл.
        Возвращает True если команда выполнена успешно, False при ошибке.
        """
        if echo_input:
            # печатаем как будто пользователь ввёл строку с prompt
            prompt = self.make_prompt()
            print(f"{prompt}{line}")

        # Разбор
        try:
            parts = self.parse(line)
        except ValueError as e:
            print(f"Parsing error: {e}")
            return False  # несбалансированные кавычки — ошибка
        # Обработка команды
        success, stop_all = self.handle_command(parts)
        return success

    def run_startup_script(self):
        """Если задан startup_script, выполнить его по строкам.
        Остановиться при первой ошибке (парсинг или команда)."""
        path = self.startup_script
        if not path:
            return True
        if not os.path.isfile(path):
            print(f"Startup script not found: {path}")
            return False
        try:
            with open(path, "r", encoding="utf-8") as f:
                for lineno, raw in enumerate(f, start=1):
                    line = raw.rstrip("\n")
                    # Игнорировать пустые строки и комментарии (начинающиеся с #)
                    stripped = line.strip()
                    if not stripped or stripped.startswith("#"):
                        # но для реалистичного имитирования диалога комментарии можно не показывать
                        continue
                    # Показать ввод и выполнить (repl_once печатает ввод сам)
                    ok = self.repl_once(line, echo_input=True)
                    if not ok:
                        print(f"Startup script stopped due to error at {path}:{lineno}")
                        return False
                    # Если команда была exit, repl_once установит self.running=False,
                    # и выполнение скрипта прекращается (как успешное завершение)
                    if not self.running:
                        print("Startup script triggered exit — stopping script execution.")
                        return True
            return True
        except Exception:
            print("Error while running startup script:")
            traceback.print_exc()
            return False

    def run_interactive(self):
        # Сначала выполнить стартап-скрипт (если есть)
        if self.startup_script:
            ok = self.run_startup_script()
            if not ok:
                print("Startup script execution failed. Entering interactive mode (if desired).")
            else:
                print("Startup script finished successfully.")
        # Затем интерактивный режим (если не завершён через exit во время скрипта)
        if not self.running:
            return
        print("Entering interactive REPL. Type 'exit' to quit.")
        while self.running:
            try:
                prompt = self.make_prompt()
                line = input(prompt)
                self.repl_once(line, echo_input=False)
            except EOFError:
                print("\nReceived EOF. Exiting.")
                break
            except KeyboardInterrupt:
                print("\n(Interrupted)")
            except Exception:
                print("Unexpected error in interactive loop:")
                traceback.print_exc()


def parse_args():
    p = argparse.ArgumentParser(description="MiniShell prototype (stage 2): configuration")
    p.add_argument("--vfs-path", type=str, default=None,
                   help="Path to physical VFS location (for future use)")
    p.add_argument("--startup-script", type=str, default=None,
                   help="Path to startup script (file with commands to execute)")
    p.add_argument("--no-debug", action="store_true", help="Disable debug output at startup")
    return p.parse_args()


def main():
    args = parse_args()
    shell = MiniShell(vfs_path=args.vfs_path,
                      startup_script=args.startup_script,
                      show_debug=(not args.no_debug))
    shell.run_interactive()


if __name__ == "__main__":
    main()
