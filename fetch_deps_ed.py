# fetch_deps_ed.py - fetch the published modules that estdep.py reuses
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name (MV2, Munim, Inc.).
#
# 1) Refuses to continue until PREREG-ESTDEP.md (with its marker) is public on main,
#    so no data are read before the pre-registration is committed.
# 2) Fetches cornheat_data, cornheat_model, run_cornheat and dtstate as published in
#    commit 6771a70f, soyheat.py as published in commit c609cb8a (only adds a restart
#    of the NASS download), and rcx.py from main (step 0.8.0, unchanged since it was
#    graded). Falls back to main only if a pinned commit cannot be fetched; prints
#    the ref and sha256 of every file.
import hashlib
import sys
import time
import urllib.request

REPO = "https://raw.githubusercontent.com/munimtechnologies/corn-heat-tolerance/"
PIN = "6771a70f67d4c7d20c1b542f34aedc0056228960"
PIN_RETRY = "c609cb8ad92068ad94ba12b473cc6767207c56ab"
FILES = (("cornheat_data.py", PIN), ("cornheat_model.py", PIN), ("run_cornheat.py", PIN),
         ("soyheat.py", PIN_RETRY), ("dtstate.py", PIN), ("rcx.py", "main"))
MARKER = b"PREREG-MARKER: corn-heat-tolerance-0.10.0-estdep-prereg"


def get(url):
    last = None
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "corn-heat-tolerance/0.10"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(5 * (k + 1))
    raise RuntimeError("%s: %s" % (url, last))


def wait_prereg(tries=24, pause_s=300):
    for k in range(tries):
        try:
            blob = get(REPO + "main/PREREG-ESTDEP.md?nocache=%d" % int(time.time()))
            if MARKER in blob:
                print("PREREG-ESTDEP.md public:", hashlib.sha256(blob).hexdigest(), len(blob), flush=True)
                return True
            print("PREREG-ESTDEP.md found without marker; waiting", flush=True)
        except RuntimeError as e:
            print("PREREG-ESTDEP.md not public yet (%d/%d): %s" % (k + 1, tries, e), flush=True)
        time.sleep(pause_s)
    return False


def main():
    if not wait_prereg():
        print("ABORT: pre-registration 0.10.0 is not public; no data read.")
        return 2
    for f, pin in FILES:
        try:
            blob, ref = get(REPO + pin + "/" + f), pin
        except RuntimeError as e:
            print("pinned fetch failed, using main:", e)
            blob, ref = get(REPO + "main/" + f), "main"
        with open(f, "wb") as fh:
            fh.write(blob)
        print(f, ref, hashlib.sha256(blob).hexdigest(), len(blob))
    return 0


if __name__ == "__main__":
    sys.exit(main())
