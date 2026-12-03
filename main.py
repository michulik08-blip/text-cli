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

def load_data(path: Path) -> str:
    """Читает текст из файла."""
    return path.read_text(encoding="utf-8")


def save_data(path: Path, text: str) -> None:
    """Записывает текст в файл, создавая папку при необходимости."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_transformers(args: argparse.Namespace) -> list:
    """Собирает список преобразователей из фабрик по аргументам."""
    transformers = []
    if args.replace is not None:
        old, new = args.replace
        transformers.append(create_replacer(old, new))
    if args.min_length is not None:
        transformers.append(create_word_filter(args.min_length))
    if args.prefix is not None:
        transformers.append(create_prefix_adder(args.prefix))
    return transformers

def mode_process(text: str, args: argparse.Namespace) -> str:
    """Прогоняет текст через конвейер и возвращает результат."""
    transformers = build_transformers(args)
    if not transformers:
        print("Предупреждение: фильтры не заданы, возвращаю текст без изменений")
        return text

    def show_step(transformer, result):
        print(f"[шаг] {transformer.__name__}:\n{result}\n")

    on_step = show_step if args.verbose else None
    return TextProcessor(transformers).process(text, on_step=on_step)


def mode_analyze(text: str, args: argparse.Namespace) -> None:
    """Применяет преобразователи через Analyzer и показывает историю."""
    transformers = build_transformers(args)
    if not transformers:
        print("Предупреждение: фильтры не заданы, текст не изменён")
    analyzer = Analyzer(text)
    for transformer in transformers:
        analyzer(transformer)
    print("Применённые преобразователи:", analyzer.history() or "нет")
    print("Размер текста (символов):", len(analyzer))
    print("Начало текста:", analyzer)


def mode_stats(text: str, args: argparse.Namespace) -> None:
    """Выводит сводную статистику по тексту."""
    stats = Analyzer(text).stats()
    print("Статистика по тексту:")
    print(f"  Строк: {stats['lines']}")
    print(f"  Слов: {stats['words']}")
    print(f"  Символов: {stats['chars']}")
    print(f"  Уникальных слов: {stats['unique_words']}")
    print(f"  Самое длинное слово: {stats['longest_word']}")


def main() -> int:
    """Связывает всё вместе и возвращает код выхода."""
    args = parse_args()
    if args.verbose:
        print(f"textcli v{__version__}")

    input_path = Path(args.input)
    if input_path.is_dir():
        print(f"Ошибка: {input_path} - это папка, а не файл")
        return 1
    try:
        text = load_data(input_path)
    except FileNotFoundError:
        print(f"Ошибка: файл не найден по пути {input_path}")
        return 1
    except PermissionError:
        print(f"Нет прав на чтение файла по пути {input_path}")
        return 1
    except UnicodeDecodeError:
        print(f"Ошибка: файл по пути {input_path} не читается по кодировке utf-8")
        return 3
    if not text.strip():
        print("Предупреждение: входной файл пуст")



    if args.mode == "process":
        result = mode_process(text, args)

        try:
            save_data(Path(args.output), result)
        except PermissionError:
            print(f'Ошибка: нет прав на запись')
            return 2
        except OSError as error:
            print(f"Ошибка записи файла {args.output}: {error}")
            return 2

        print(f"Результат сохранён: {args.output}")
    elif args.mode == "analyze":
        mode_analyze(text, args)
    else:
        mode_stats(text, args)
    return 0


if __name__ == "__main__":
    sys.exit(main())