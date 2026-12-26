"""Build local acceptance installers. Never signs for distribution or touches live data."""
import argparse
from pathlib import Path
import os
import plistlib
import shutil
import struct
import subprocess
import sys
import tempfile

from tools.package_managed_client import validate

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "packaging" / "standalone"
ICON = SOURCES / "LegalForToday.ico"
TITLE = "Legal for Today"
ID = "app.legalcopilot.standalone.test"


def run(*command):
    subprocess.run(command, check=True, cwd=ROOT)


def freeze(work):
    import docx
    args = [sys.executable, "-m", "PyInstaller", "--onedir", "--name", "LegalCopilot",
            "--specpath", str(work), "--distpath", str(work/"dist"), "--workpath", str(work/"work"),
            "--collect-submodules", "uvicorn", "--collect-data", "docx", "--collect-data", "pypdf",
            "--exclude-module", "tkinter", "--exclude-module", "pytest", "--exclude-module", "boto3",
            "--exclude-module", "botocore"]
    # python-docx opens parts/../templates/*, requiring the intermediate directory on disk.
    extras = [(Path(docx.__file__).parent/"parts"/"__init__.py","docx/parts")]
    for directory in ("static", "migrations"):
        for entry in subprocess.check_output(["git","ls-files","-z",directory],cwd=ROOT).decode().split("\0"):
            if entry:
                extras.append((ROOT/entry,str(Path(entry).parent)))
    extras.append((ROOT/"desktop_wizard.html","."))
    extras.append((ROOT/"data"/"arabic_legal_lexicon.json","data"))
    for filename in ("source_permission_register.json","phase_2_document_inventory.json"):
        extras.append((ROOT/"docs"/filename,"docs"))
    for path, target in extras:
        if path.is_symlink() or not path.is_file():
            raise ValueError("Invalid package input")
        args.extend(["--add-data",f"{path}:{target}"])
    if sys.platform == "win32":
        import tzdata  # required on Windows, which has no system zoneinfo
        args.extend(["--icon", str(ICON), "--noconsole", "--collect-all", "tzdata"])
    run(*args, str(ROOT/"standalone.py"))
    payload = work/"dist"/"LegalCopilot"
    if sys.platform == "darwin":
        run(payload/"LegalCopilot","--self-test")
    return payload


def mac_icon(work, resources):
    """Use the supplied PNG frames at native resolution, including Retina sizes."""
    data = ICON.read_bytes()
    frames = {}
    for index in range(struct.unpack_from("<H", data, 4)[0]):
        width, height, size, offset = struct.unpack_from("<BB6xII", data, 6 + 16 * index)
        frame = data[offset:offset + size]
        if width != height or not frame.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Expected square PNG frames in the approved ICO")
        frames[width or 256] = frame
    iconset = work / "LegalForToday.iconset"
    iconset.mkdir()
    for points in (16, 32, 128, 256):
        for scale, suffix in ((1, ""), (2, "@2x")):
            if points * scale <= 256:
                (iconset / f"icon_{points}x{points}{suffix}.png").write_bytes(frames[points * scale])
    run("iconutil", "-c", "icns", iconset, "-o", resources / "LegalForToday.icns")


def mac_package(work, payload, version):
    root = work / "installer"
    contents = root/"Applications"/(TITLE+".app")/"Contents"
    executable = contents/"MacOS"/"Launcher"
    executable.parent.mkdir(parents=True)
    (contents/"Resources").mkdir()
    mac_icon(work, contents / "Resources")
    payload.rename(contents/"Resources"/"server")
    run("swiftc","-O","-module-cache-path",work/"swift-cache",SOURCES/"Launcher.swift","-o",executable)
    (contents/"Info.plist").write_bytes(plistlib.dumps(dict(
        CFBundleName=TITLE, CFBundleDisplayName=TITLE, CFBundleIdentifier=ID, CFBundleExecutable="Launcher",
        CFBundleVersion=version, CFBundleShortVersionString=version, CFBundlePackageType="APPL",
        CFBundleIconFile="LegalForToday.icns", NSHighResolutionCapable=True)))
    # Ad hoc integrity only. This carries no Developer ID or distribution trust.
    run("codesign","--force","--sign","-",contents.parent)
    run("codesign","--verify",contents.parent)
    # Retire the old system-wide login item on upgrades. Login is now per-user.
    agent = root/"Library"/"LaunchAgents"/(ID+".plist")
    agent.parent.mkdir(parents=True)
    agent.write_bytes(plistlib.dumps({"Label":ID, "Disabled":True, "RunAtLoad":False,
                                      "ProgramArguments":["/usr/bin/true"]}))
    scripts = work/"scripts"
    scripts.mkdir()
    guard = scripts/"preinstall"
    guard.write_text(f"""#!/bin/sh
set -eu
if /usr/bin/pgrep -f '/Applications/({TITLE}|Legal Copilot Standalone Test).app/Contents/' >/dev/null; then exit 1; fi
if /usr/sbin/pkgutil --pkg-info {ID} >/dev/null 2>&1; then
    old=$(/usr/sbin/pkgutil --pkg-info {ID} | /usr/bin/awk '/^version:/ {{print $2}}')
    /usr/bin/awk -v a="$old" -v b="{version}" 'BEGIN {{
        if (split(a,x,/[.]/)!=3) exit 1
        split(b,y,/[.]/)
        for(i=1;i<=3;i++) {{
            if (x[i] !~ /^[0-9]+$/ || x[i]+0>y[i]+0) exit 1
            if (x[i]+0<y[i]+0) exit 0
        }}
        exit 1
    }}'
fi
""", encoding="utf-8")
    guard.chmod(0o755)
    run("sh","-n",guard)
    # Keep the bundled framework inside the app. Never relocate another Python installation.
    components = work/"components.plist"
    run("pkgbuild","--analyze","--root",root,components)
    definitions = plistlib.loads(components.read_bytes())
    def pin(entries):
        for entry in entries:
            entry["BundleIsRelocatable"] = False
            entry["BundleOverwriteAction"] = "upgrade"
            pin(entry.get("ChildBundles", []))
    pin(definitions)
    components.write_bytes(plistlib.dumps(definitions))
    package = work/"standalone.pkg"
    run("pkgbuild","--root",root,"--identifier",ID,"--version",version,"--install-location","/",
        "--component-plist",components,"--scripts",scripts,"--ownership","recommended",package)
    extracted = work/"extracted"
    run("pkgutil","--expand-full",package,extracted)
    helpers = list(extracted.rglob("server/LegalCopilot"))
    if len(helpers) != 1:
        raise RuntimeError("Missing bundled server")
    subprocess.run([helpers[0],"--self-test"],check=True,cwd=work,
                   env={"PATH":"/usr/bin:/bin","HOME":str(work),"TMPDIR":str(work)})
    return package


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    validate("https://fixture.example.test",args.version)
    if sys.version_info[:2] != (3,12) or sys.platform not in ("darwin","win32"):
        raise SystemExit("Requires a native Python 3.12 build host")
    if args.output.exists() or args.output.is_symlink():
        raise SystemExit("Refusing to overwrite an artifact")
    run(sys.executable,"-m","pip","check")
    with tempfile.TemporaryDirectory(dir=args.output.absolute().parent) as temp:
        work = Path(temp).resolve()
        payload = freeze(work)
        if sys.platform == "darwin":
            package = mac_package(work,payload,args.version)
        else:
            run("ISCC",f"/DVersion={args.version}",f"/DPayload={payload}",f"/O{work}",SOURCES/"windows.iss")
            package = work/"LegalCopilot-Standalone-Test.exe"
        os.link(package,args.output)


if __name__ == "__main__":
    main()
