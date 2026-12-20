"""Command-line entry point for w4keup."""

import argparse
import ipaddress
import subprocess
import sys
from collections.abc import Sequence
from typing import Optional


GREEN = "\033[92m"
RESET = "\033[0m"
LOCAL_TARGETS = {"localhost", "127.0.0.1", "::1"}


def _banner() -> str:
    return r"""
 __        __  _  _                       _
 \ \      / / | || |  __ _  __      _____| | ___   _ _ __
  \ \ /\ / /  | || | / _` | \ \ /\ / / _ \ |/ / | | | '_ \
   \ V  V /   |__   _| (_| |  \ V  V /  __/   <| |_| | |_) |
    \_/\_/       |_|  \__,_|   \_/\_/ \___|_|\_\\__,_| .__/
                                                     |_|
"""


def _is_loopback(target: str) -> bool:
    if target.lower() in LOCAL_TARGETS:
        return True
    try:
        return ipaddress.ip_address(target).is_loopback
    except ValueError:
        return False


def _run_nmap(target: str, *, no_dns: bool, version_detection: bool) -> int:
    if not _is_loopback(target):
        print("w4keup only scans loopback targets, such as 127.0.0.1 or ::1.", file=sys.stderr)
        return 2

    command = ["nmap"]
    if no_dns:
        command.append("-n")
    if version_detection:
        command.append("-sV")
    command.append(target)

    try:
        return subprocess.run(command, check=False).returncode
    except FileNotFoundError:
        print("Nmap was not found. Install Nmap and make sure it is on your PATH.", file=sys.stderr)
        return 127


def _interactive() -> int:
    if sys.stdout.isatty():
        print(f"{GREEN}{_banner()}{RESET}")
    else:
        print(_banner())
    print("[1] Nmap -n")
    print("[0] Exit")

    choice = input("Choose an option: ").strip()
    if choice == "0":
        return 0
    if choice != "1":
        print("Invalid option. Choose 1 or 0.", file=sys.stderr)
        return 2

    target = input("Local target [127.0.0.1]: ").strip() or "127.0.0.1"
    return _run_nmap(target, no_dns=True, version_detection=False)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="w4keup",
        description="Run a local Nmap scan, or open the Matrix-style menu.",
        allow_abbrev=False,
    )
    parser.add_argument("-n", action="store_true", help="Do not use DNS resolution")
    parser.add_argument("-sV", dest="version_detection", action="store_true", help="Probe open ports for service versions")
    parser.add_argument("target", nargs="?", help="Loopback target only, such as localhost, 127.0.0.1, or ::1")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args_list = list(sys.argv[1:] if argv is None else argv)
    if not args_list:
        try:
            return _interactive()
        except EOFError:
            print(file=sys.stderr)
            return 2

    args = _parser().parse_args(args_list)
    if args.target is None:
        _parser().error("a loopback target is required when command-line options are used")
    return _run_nmap(
        args.target,
        no_dns=args.n,
        version_detection=args.version_detection,
    )


if __name__ == "__main__":
    raise SystemExit(main())
