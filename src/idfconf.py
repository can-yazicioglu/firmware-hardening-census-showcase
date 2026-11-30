"""Resolve ESP-IDF configurations with the framework's own configuration library.

The official build runs the tool kconfgen (package esp-idf-kconfig) on the
Kconfig files of the framework. This module does the same steps in one
process, so that the Kconfig tree of one release and target is parsed once and
many project configurations can then be loaded into it.

Only Kconfig files of official framework releases are parsed. Kconfig files
of collected projects are never parsed. Run with the interpreter of the
virtual environment that holds esp-idf-kconfig, as the unprivileged user.
"""
import json
import os
import shutil
import sys
import tempfile
import weakref

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

import kconfiglib
from kconfgen.core import load_rename_files_from_env

# component directories that are only part of the build for the chip target of the same name
TARGET_NAMES = {"esp32", "esp32s2", "esp32s3", "esp32c3", "esp32c2", "esp32c6", "esp32h2", "esp32p4", "esp32c5", "esp32c61",
                "esp32h4", "esp32h21", "esp32s31", "esp8684", "linux"}
ENV_KEYS = ("COMPONENT_KCONFIGS", "COMPONENT_KCONFIGS_PROJBUILD", "COMPONENT_SDKCONFIG_RENAMES", "IDF_TARGET", "IDF_TOOLCHAIN",
            "IDF_VERSION", "IDF_INIT_VERSION", "IDF_ENV_FPGA", "IDF_PATH", "COMPONENT_KCONFIGS_SOURCE_FILE",
            "COMPONENT_KCONFIGS_PROJBUILD_SOURCE_FILE", "IDF_MINIMAL_BUILD", "IDF_CMAKE", "IDF_CI_BUILD", "IDF_DOC_BUILD",
            "KCONFIG_PARSER_VERSION", "KCONFIG_REPORT_VERBOSITY", "srctree")


def targets_of(tree):
    """Chip targets a release supports: those with a capability file in the soc component."""
    soc = os.path.join(tree, "components", "soc")
    if not os.path.isdir(soc):
        return ["esp32"]
    found = sorted(t for t in os.listdir(soc) if os.path.isfile(os.path.join(soc, t, "include", "soc", "Kconfig.soc_caps.in")))
    return found or ["esp32"]


def build_env(tree, target, version, workdir):
    """The environment the official CMake build passes to kconfgen (tools/cmake/kconfig.cmake)."""
    tree = os.path.abspath(tree)
    comp = os.path.join(tree, "components")
    kconfigs, projbuilds, renames = [], [], []
    for name in sorted(os.listdir(comp)):
        if name in TARGET_NAMES and name != target:
            continue
        d = os.path.join(comp, name)
        if os.path.isfile(os.path.join(d, "Kconfig")):
            kconfigs.append(os.path.join(d, "Kconfig"))
        if os.path.isfile(os.path.join(d, "Kconfig.projbuild")):
            projbuilds.append(os.path.join(d, "Kconfig.projbuild"))
        for r in ("sdkconfig.rename", f"sdkconfig.rename.{target}"):
            if os.path.isfile(os.path.join(d, r)):
                renames.append(os.path.join(d, r))
    env = {
        "COMPONENT_KCONFIGS": ";".join(kconfigs),
        "COMPONENT_KCONFIGS_PROJBUILD": ";".join(projbuilds),
        "COMPONENT_SDKCONFIG_RENAMES": ";".join(renames),
        "IDF_TARGET": target,
        "IDF_TOOLCHAIN": "gcc",
        "IDF_VERSION": version,
        "IDF_INIT_VERSION": version,
        "IDF_ENV_FPGA": "",
        "IDF_PATH": tree,
        "IDF_MINIMAL_BUILD": "n",
        "IDF_CMAKE": "y",
        "COMPONENT_KCONFIGS_SOURCE_FILE": os.path.join(workdir, "kconfigs.in"),
        "COMPONENT_KCONFIGS_PROJBUILD_SOURCE_FILE": os.path.join(workdir, "kconfigs_projbuild.in"),
        "KCONFIG_PARSER_VERSION": "1",
        "KCONFIG_REPORT_VERBOSITY": "quiet",
    }
    # the two files that tools/kconfig_new/prepare_kconfig_files.py writes
    for var in ("COMPONENT_KCONFIGS", "COMPONENT_KCONFIGS_PROJBUILD"):
        with open(env[var + "_SOURCE_FILE"], "w", encoding="utf-8") as f:
            f.write("\n".join(f'source "{p}"' for p in env[var].split(";") if p))
    return env


def version_of(tag):
    """v5.5.6 gives 5.5.6. The framework passes this string as IDF_VERSION."""
    return tag.lstrip("v")


class Tree:
    """The Kconfig tree of one framework release for one chip target."""

    def __init__(self, tree, target, version):
        self.tree, self.target, self.version = os.path.abspath(tree), target, version
        self.workdir = tempfile.mkdtemp(prefix="idfconf_")
        # the working directory goes away with the object or at the end of the process, also when close() is not called
        self._cleanup = weakref.finalize(self, shutil.rmtree, self.workdir, True)
        self.env = build_env(self.tree, target, version, self.workdir)
        for k in ENV_KEYS:
            os.environ.pop(k, None)
        os.environ.update(self.env)
        root = os.path.join(self.tree, "Kconfig")
        with open(root, encoding="utf-8", errors="replace") as f:
            text = f.read()
        # Releases before 4.1 source the component lists straight from the two environment variables,
        # a form only their bundled parser understood. Later releases source the two list files that
        # prepare_kconfig_files.py writes. The old root file is rewritten to that later form.
        self.patched_root = 'source "$COMPONENT_KCONFIGS"' in text or 'source "$COMPONENT_KCONFIGS_PROJBUILD"' in text
        if self.patched_root:
            text = text.replace('source "$COMPONENT_KCONFIGS_PROJBUILD"', f'source "{self.env["COMPONENT_KCONFIGS_PROJBUILD_SOURCE_FILE"]}"')
            text = text.replace('source "$COMPONENT_KCONFIGS"', f'source "{self.env["COMPONENT_KCONFIGS_SOURCE_FILE"]}"')
            root = os.path.join(self.workdir, "Kconfig.root")
            with open(root, "w", encoding="utf-8") as f:
                f.write(text)
            if [int(x) for x in version.split(".")[:1]] < [4]:
                os.environ["IDF_CMAKE"] = "n"      # GNU Make was the stable build system before release 4.0
        cwd = os.getcwd()
        os.chdir(self.tree)     # the root Kconfig sources some files relative to the framework root
        try:
            self.kconf = kconfiglib.Kconfig(root, parser_version=1, print_report=False)
            rename = os.path.join(self.tree, "sdkconfig.rename")
            load_rename_files_from_env(self.kconf, sdkconfig_rename=rename if os.path.isfile(rename) else None, list_separator="semicolon")
        finally:
            os.chdir(cwd)
        self.kconf.warn = False

    def close(self):
        """Remove the working directory of this tree."""
        self._cleanup()

    def load(self, texts=()):
        """Load configuration fragments in order on top of the defaults."""
        k = self.kconf
        # The first load replaces every earlier user value, so the tree can be used again and again.
        # With no fragment at all an empty file is loaded, which leaves the pure framework defaults.
        for i, text in enumerate(list(texts) or [""]):
            with tempfile.NamedTemporaryFile("w", dir=self.workdir, suffix=".conf", delete=False, encoding="utf-8") as f:
                for raw in text.splitlines():
                    line = raw.strip()
                    f.write((line + "n" if line.endswith("=") else line) + "\n")   # kconfgen treats an empty assignment as n
                name = f.name
            try:
                k.load_config(name, replace=(i == 0), print_report=False)
            finally:
                os.remove(name)

    @staticmethod
    def _visible(sym):
        return bool(sym.visibility != 0 or (sym.choice is not None and sym.choice.visibility != 0 and any(n.prompt for n in sym.nodes)))

    def get(self, names):
        """Values of the named symbols in the loaded configuration: {symbol: (value, visible)}. Undefined names are left out."""
        out = {}
        for name in names:
            sym = self.kconf.syms.get(name)
            if sym is not None and sym.nodes:
                out[name] = (sym.str_value, self._visible(sym))
        return out

    def defined(self):
        """Names of all symbols this release defines for this target."""
        return {sym.name for sym in self.kconf.unique_defined_syms}

    def resolve(self, texts=()):
        """Load the fragments and return {symbol: (value, visible)} for every defined symbol."""
        self.load(texts)
        return {sym.name: (sym.str_value, self._visible(sym)) for sym in self.kconf.unique_defined_syms}


def main():
    """usage: idfconf.py <tree_dir> <tag> <target> <out.json> [defaults_file...]"""
    tree, tag, target, out_path = sys.argv[1:5]
    t = Tree(tree, target, version_of(tag))
    texts = []
    for p in sys.argv[5:]:
        with open(p, encoding="utf-8", errors="replace") as f:
            texts.append(f.read())
    values = t.resolve(texts)
    with open(out_path, "w") as f:
        json.dump({"tag": tag, "target": target, "values": values}, f, sort_keys=True)
    print(f"{tag} {target}: symbols {len(values)}, visible {sum(1 for _v, vis in values.values() if vis)}")


if __name__ == "__main__":
    main()
