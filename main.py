"""Точка входа CLI-утилиты textcli."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from textcli import Analyzer, TextProcessor, __version__
from textcli.factories import (create_replacer, create_prefix_adder, create_word_filter)


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Утилита для обработки текстовых файлов.",
        epilog='Пример: python main.py -i data/input.txt '
               '--min-length 4 --prefix ">>> "',
    )
    parser.add_argument("-i", "--input", required=True,
                        help="путь к входному файлу")
    parser.add_argument("-o", "--output", default="data/output.txt",
                        help="путь к выходному файлу "
                             "(по умолчанию data/output.txt)")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"],
                        default="process",
                        help="режим работы (по умолчанию process)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="подробный вывод шагов")

    parser.add_argument("--replace", nargs=2, metavar=("OLD", "NEW"),
                        default=None,
                        help="заменить слово OLD на NEW")
    parser.add_argument("--min-length", type=int, default=None,
                        help="удалить слова короче этой длины")
    parser.add_argument("--prefix", type=str, default=None,
                        help="добавить этот префикс в начало каждой строки")
    return parser.parse_args()


if __name__ == "__main__":
    print(parse_args())