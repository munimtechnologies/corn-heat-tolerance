# fetch_deps_sh.py - fetch the published modules that shape.py reuses
# SPDX-License-Identifier: Apache-2.0
# Made with AI agents working in MV2's name (MV2, Munim, Inc.).
#
# 1) Refuses to continue until PREREG-SHAPE.md (with its marker) is public on main,
#    so no data are read before the pre-registration is committed.
# 2) Fetches placebo.py at the v0.21.0 commit (the code that produced the graded step
#    0.13.0), idsplit.py at v0.19.0, wdecomp.py at v0.17.0, and estdep.py with the six
#    modules it imports at v0.16.0, and checks each file's git blob sha and size against
#    the values recorded here. No fallback to main: a mismatch is exit 3.
import hashlib
import sys
import time
import urllib.request

REPO = "https://raw.githubusercontent.com/munimtechnologies/corn-heat-tolerance/"
PIN_0160 = "1c1d650cc681d103ea301bdb9bafb8262cd75fbc"     # tag v0.16.0
PIN_0170 = "a2a69722fe7f9af34fc6312131ed618bf55074a3"     # tag v0.17.0
PIN_0190 = "98025f6e820483cc157575db55db47888170e410"     # tag v0.19.0
PIN_0210 = "f81552d6e48318aadbed759e28e9307e12da6cdd"     # tag v0.21.0
EXPECT = {                                                # pin, git blob sha, size (contents API, 2026-12-08..11)
    "placebo.py": (PIN_0210, "3ec332c6410f0ed80714ae60348208bad21e5e57", 21717),
    "idsplit.py": (PIN_0190, "ac5fd441485b046177c0f3a9b0153c265c81ecaa", 17602),
    "wdecomp.py": (PIN_0170, "498a0eb616da8678ce767ab187d21750ccfed692", 18859),
    "estdep.py": (PIN_0160, "6010920bd64e1f2fa814c03970f8ea002e971b08", 22879),
    "rcx.py": (PIN_0160, "26c87259a49b160265f028f74eae8be5d10563d7", 15762),
    "soyheat.py": (PIN_0160, "2eaa458474424cf6c92b7cfb7dcff287c8a3194b", 23421),
    "cornheat_model.py": (PIN_0160, "b7f68debdeacea60caf8fcdb97aa5ef5d0a70ed4", 5755),
    "run_cornheat.py": (PIN_0160, "6a6222db34c9301146ff92c333026e383e0e6067", 13772),
    "cornheat_data.py": (PIN_0160, "0fc50abedcddd8a02ab4867f793040750896ba36", 10749),
    "dtstate.py": (PIN_0160, "08ad45904c7003aebac4b94358d54dd6a79c6465", 13809),
}
MARKER = b"PREREG-MARKER: corn-heat-tolerance-0.14.0-shape-prereg"


def blob_sha(blob):
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(blob))
    h.update(blob)
    return h.hexdigest()


def get(url):
    last = None
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "corn-heat-tolerance/0.14"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(5 * (k + 1))
    raise RuntimeError("%s: %s" % (url, last))


def wait_prereg(tries=24, pause_s=300):
    for k in range(tries):
        try:
            blob = get(REPO + "main/PREREG-SHAPE.md?nocache=%d" % int(time.time()))
            if MARKER in blob:
                print("PREREG-SHAPE.md public:", hashlib.sha256(blob).hexdigest(), len(blob), flush=True)
                return True
            print("PREREG-SHAPE.md found without marker; waiting", flush=True)
        except RuntimeError as e:
            print("PREREG-SHAPE.md not public yet (%d/%d): %s" % (k + 1, tries, e), flush=True)
        time.sleep(pause_s)
    return False


def main():
    if not wait_prereg():
        print("ABORT: pre-registration 0.14.0 is not public; no data read.")
        return 2
    bad = 0
    for f, (pin, sha, size) in EXPECT.items():
        blob = get(REPO + pin + "/" + f)
        got = blob_sha(blob)
        ok = got == sha and len(blob) == size
        print(f, pin[:8], got, len(blob), "OK" if ok else "MISMATCH expected %s %d" % (sha, size))
        if not ok:
            bad += 1
            continue
        with open(f, "wb") as fh:
            fh.write(blob)
    if bad:
        print("ABORT: %d file(s) differ from their pins" % bad)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
