# w4keup

Wake up, Neo. A Matrix-style terminal launcher for local Nmap scans.

## Install with pipx

From a clone of this repository:

```bash
pipx install .
```

Nmap must also be installed separately and available on your `PATH`.

## Usage

Run `w4keup` to open the menu, or pass supported Nmap options directly:

```bash
w4keup
w4keup -n -sV 127.0.0.1
```

For safety, w4keup only runs scans against loopback targets, such as `localhost`, `127.0.0.1`, or `::1`.
