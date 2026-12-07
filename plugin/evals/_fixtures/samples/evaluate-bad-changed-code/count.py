"""Count the words or lines of a text file: python3 count.py FILE [--lines]"""
import sys


def count_words(text: str) -> int:
    return len(text.split())


def count_lines(text: str) -> int:
    return len(text.splitlines())


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: count.py FILE [--lines]", file=sys.stderr)
        return 2
    path, options = argv[0], argv[1:]
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        print(f"no such file: {path}", file=sys.stderr)
        return 1
    lines = "--lines" in options
    print(count_lines(text) if lines else count_words(text))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
