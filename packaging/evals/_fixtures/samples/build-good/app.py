import sys


def main(argv):
    if len(argv) != 2:
        print("usage: python3 app.py FILE", file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        text = f.read()
    print(text.count("\n"), len(text.split()), len(text))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
