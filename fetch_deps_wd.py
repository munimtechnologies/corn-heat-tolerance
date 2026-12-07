# fetch_deps_wd.py - fetch the published modules that wdecomp.py reuses
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name (MV2, Munim, Inc.).
#
# 1) Refuses to continue until PREREG-WDECOMP.md (with its marker) is public on main,
#    so no data are read before the pre-registration is committed.
# 2) Fetches estdep.py and the six modules it imports (cornheat_data, cornheat_model,
#    run_cornheat, soyheat, dtstate, rcx) at ONE pinned commit, the v0.16.0 release
#    (the commit that graded step 0.10.0), and checks each file's git blob sha against
#    the value recorded here. No fallback to main: a mismatch is exit 3.
import hashlib
import sys
import time
import urllib.request

REPO = "https://raw.githubusercontent.com/munimtechnologies/corn-heat-tolerance/"
PIN = "1c1d650cc681d103ea301bdb9bafb8262cd75fbc"          # tag v0.16.0
EXPECT = {                                                 # git blob sha, size (contents API, 2026-12-07)
    "estdep.py": ("6010920bd64e1f2fa814c03970f8ea002e971b08", 22879),
    "rcx.py": ("26c87259a49b160265f028f74eae8be5d10563d7", 15762),
    "soyheat.py": ("2eaa458474424cf6c92b7cfb7dcff287c8a3194b", 23421),
    "cornheat_model.py": ("b7f68debdeacea60caf8fcdb97aa5ef5d0a70ed4", 5755),
    "run_cornheat.py": ("6a6222db34c9301146ff92c333026e383e0e6067", 13772),
    "cornheat_data.py": ("0fc50abedcddd8a02ab4867f793040750896ba36", 10749),
    "dtstate.py": ("08ad45904c7003aebac4b94358d54dd6a79c6465", 13809),
}
MARKER = b"PREREG-MARKER: corn-heat-tolerance-0.11.0-wdecomp-prereg"


def blob_sha(blob):
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(blob))
    h.update(blob)
    return h.hexdigest()


def get(url):
    last = None
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "corn-heat-tolerance/0.11"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(5 * (k + 1))
    raise RuntimeError("%s: %s" % (url, last))


def wait_prereg(tries=24, pause_s=300):
    for k in range(tries):
        try:
            blob = get(REPO + "main/PREREG-WDECOMP.md?nocache=%d" % int(time.time()))
            if MARKER in blob:
                print("PREREG-WDECOMP.md public:", hashlib.sha256(blob).hexdigest(), len(blob), flush=True)
                return True
            print("PREREG-WDECOMP.md found without marker; waiting", flush=True)
        except RuntimeError as e:
            print("PREREG-WDECOMP.md not public yet (%d/%d): %s" % (k + 1, tries, e), flush=True)
        time.sleep(pause_s)
    return False


def main():
    if not wait_prereg():
        print("ABORT: pre-registration 0.11.0 is not public; no data read.")
        return 2
    bad = 0
    for f, (sha, size) in EXPECT.items():
        blob = get(REPO + PIN + "/" + f)
        got = blob_sha(blob)
        ok = got == sha and len(blob) == size
        print(f, PIN[:8], got, len(blob), "OK" if ok else "MISMATCH expected %s %d" % (sha, size))
        if not ok:
            bad += 1
            continue
        with open(f, "wb") as fh:
            fh.write(blob)
    if bad:
        print("ABORT: %d file(s) differ from the v0.16.0 pin" % bad)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
