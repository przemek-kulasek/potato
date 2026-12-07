"""Count words in text files."""
import sys


def count_words(text):
    return len(text.split())


def main(argv):
    for path in argv:
        with open(path, encoding="utf-8") as f:
            print(f"{count_words(f.read())} {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
