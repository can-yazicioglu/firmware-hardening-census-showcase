"""Write the full configuration file that the framework would generate, for tests.

usage: make_full_config.py <tree_dir> <tag> <target> <out_file> [fragment_file...]

Used by the pipeline selftest to plant a genuine full sdkconfig with known
settings. Run with the interpreter of the virtual environment.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import idfconf


def main():
    tree, tag, target, out = sys.argv[1:5]
    t = idfconf.Tree(tree, target, idfconf.version_of(tag))
    texts = []
    for p in sys.argv[5:]:
        with open(p, encoding="utf-8") as f:
            texts.append(f.read())
    t.load(texts)
    header = ("#\n# Automatically generated file. DO NOT EDIT.\n"
              f"# Espressif IoT Development Framework (ESP-IDF) {idfconf.version_of(tag)} Project Configuration\n#\n")
    t.kconf.write_config(out, header=header)


if __name__ == "__main__":
    main()
