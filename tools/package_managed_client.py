"""Build a signed, online-only desktop entry for an accepted Legal Copilot deployment."""
import argparse
import os
from pathlib import Path
import plistlib
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
IDENTIFIER = "app.legalcopilot.managed"


def validate(origin, version):
    label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    if not re.fullmatch(r"https://(?:" + label + r"\.)+[a-z]{2,63}", origin):
        raise ValueError("Expected a DNS-only HTTPS origin")
    if not re.fullmatch(r"(?:0|[1-9][0-9]{0,4})(?:\.(?:0|[1-9][0-9]{0,4})){2}", version):
        raise ValueError("Expected three numeric version fields")
    if any(int(n) > limit for n, limit in zip(version.split("."), (255, 255, 65535))):
        raise ValueError("Installer version out of range")


def mac_payload(work, origin, version):
    validate(origin, version)
    root = work / "root"
    apps = root / "Applications"
    agents = root / "Library" / "LaunchAgents"
    scripts = work / "scripts"
    for folder in (apps, agents, scripts):
        folder.mkdir(parents=True)
    (apps / "Legal Copilot.webloc").write_bytes(plistlib.dumps({"URL": origin + "/"}))
    (agents / (IDENTIFIER + ".plist")).write_bytes(plistlib.dumps({
        "Label": IDENTIFIER, "RunAtLoad": True, "LimitLoadToSessionType": "Aqua",
        "ProgramArguments": ["/usr/bin/open", origin + "/"],
    }))
    guard = scripts / "preinstall"
    guard.write_text(f"""#!/bin/sh
set -eu
if /usr/sbin/pkgutil --pkg-info {IDENTIFIER} >/dev/null 2>&1; then
    old=$(/usr/sbin/pkgutil --pkg-info {IDENTIFIER} | /usr/bin/awk '/^version:/ {{print $2}}')
    /usr/bin/awk -v old="$old" -v new="{version}" 'BEGIN {{
        if (split(old,a,/[.]/)!=3) exit 1
        split(new,b,/[.]/)
        for(i=1;i<=3;i++) {{
            if (a[i] !~ /^[0-9]+$/ || a[i]+0>b[i]+0) exit 1
            if (a[i]+0<b[i]+0) exit 0
        }}
        exit 1
    }}'
fi
""", encoding="utf-8")
    guard.chmod(0o755)
    return ["pkgbuild", "--root", str(root), "--scripts", str(scripts), "--identifier",
            IDENTIFIER, "--version", version, "--ownership", "recommended", "--install-location", "/"]


def windows_payload(work, origin, version):
    validate(origin, version)
    (work / "Legal Copilot.url").write_bytes(("[InternetShortcut]\r\nURL=" + origin + "/\r\n").encode())
    source = work / "managed.wxs"
    source.write_text(f"""<Wix xmlns="http://wixtoolset.org/schemas/v4/wxs">
<Package Name="Legal Copilot" Manufacturer="Legal Copilot" Version="{version}"
 UpgradeCode="CA38A2A4-5901-4350-988C-FED76DE96419" Scope="perMachine">
 <MajorUpgrade DowngradeErrorMessage="A newer Legal Copilot client is installed." />
 <MediaTemplate EmbedCab="yes"/>
 <StandardDirectory Id="ProgramMenuFolder">
  <Component Id="Menu" Guid="5A8CA5CB-3F42-45FC-82D9-97D12907E270">
   <File Id="Entry" Source="Legal Copilot.url" KeyPath="yes"/>
  </Component>
 </StandardDirectory>
 <StandardDirectory Id="StartupFolder">
  <Component Id="Startup" Guid="92DBCD24-01F7-4629-B2DA-03405D3AD732">
   <File Id="AutoEntry" Source="Legal Copilot.url" KeyPath="yes"/>
  </Component>
 </StandardDirectory>
 <Feature Id="Client"><ComponentRef Id="Menu"/><ComponentRef Id="Startup"/></Feature>
</Package></Wix>""", encoding="utf-8")
    return ["wix", "build", str(source)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("output", type=Path)
    parser.add_argument("--identity", required=True)
    parser.add_argument("--reviewer-registry", required=True, type=Path)
    args = parser.parse_args()
    origin = os.environ["COPILOT_PUBLIC_ORIGIN"].removesuffix("/")
    validate(origin, args.version)
    if os.environ.get("COPILOT_ENV") != "production" or sys.platform not in {"darwin", "win32"}:
        raise SystemExit("Production release host required")
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    subprocess.run([sys.executable, "-m", "tools.production_release_gate", "--release-commit", commit,
                    "--reviewer-registry", str(args.reviewer_registry.resolve())], cwd=ROOT, check=True)
    mac = sys.platform == "darwin"
    if args.output.suffix.lower() != (".pkg" if mac else ".msi"):
        raise SystemExit("Expected the native package extension")
    with TemporaryDirectory(dir=args.output.resolve().parent) as temp:
        work = Path(temp)
        result = work / args.output.name
        def run(command):
            subprocess.run(command, cwd=work, check=True)
        if mac:
            run(mac_payload(work, origin, args.version) + ["--sign", args.identity, str(result)])
            run(["pkgutil", "--check-signature", str(result)])
            run(["xcrun", "notarytool", "submit", str(result), "--keychain-profile", "LegalCopilot", "--wait"])
            run(["xcrun", "stapler", "staple", str(result)])
            run(["spctl", "--assess", "--type", "install", str(result)])
        else:
            run(windows_payload(work, origin, args.version) + ["-o", str(result)])
            run(["signtool", "sign", "/sha1", args.identity, "/fd", "SHA256", str(result)])
            run(["signtool", "verify", "/pa", str(result)])
        os.link(result, args.output)


if __name__ == "__main__":
    main()
