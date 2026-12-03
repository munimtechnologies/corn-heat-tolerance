# setup_r.py - install R (Debian r-base-core) for dump_rcz.R; the raster package is optional.
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name (MV2, Munim, Inc.).
import os
import subprocess
import sys


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    env = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
    return subprocess.run(cmd, env=env).returncode


def main():
    if run(["apt-get", "update"]) != 0:
        return 1
    if run(["apt-get", "install", "-y", "--no-install-recommends", "r-base-core"]) != 0:
        return 1
    rc = run(["apt-get", "install", "-y", "--no-install-recommends", "r-cran-raster"])
    print("optional r-cran-raster exit code:", rc, flush=True)
    return run(["Rscript", "-e", "cat(R.version.string, '\\n')"])


if __name__ == "__main__":
    sys.exit(main())
