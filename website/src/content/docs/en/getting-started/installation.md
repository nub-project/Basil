---
title: Installation
description: Install Basil from a release on Linux, macOS or Windows, or run it from the repository.
---

Basil is written in Python, so there is nothing to build: download a file from the [releases page](https://github.com/nub-project/Basil/releases). The files described here are in releases from 3.0.0 on. `X.Y.Z` in their names is the version number.

## Requirements

You need Python 3.12 or newer in `PATH`. **`PATH`** is the list of folders where the terminal looks for commands. Check the version with `python --version` on Windows or `python3 --version` on Linux and macOS. Basil needs no extra libraries.

## Linux

A package for Debian, Ubuntu and derivatives:

```bash
sudo apt-get install ./basil-vX.Y.Z-linux.deb
```

A package for Fedora and derivatives:

```bash
sudo dnf install ./basil-vX.Y.Z-linux.rpm
```

The packages require a system `python3` of version 3.12 or newer.

On other distributions use the archive:

```bash
tar -xzf basil-vX.Y.Z-linux.tar.gz
sudo install -m 755 basil-vX.Y.Z-linux/basil.pyz /usr/local/bin/basil
```

## macOS

The system `python3` may be older than 3.12. Install a newer Python first, for example from [python.org](https://www.python.org/downloads/). Then:

```bash
tar -xzf basil-vX.Y.Z-macos.tar.gz
sudo mkdir -p /usr/local/bin
sudo install -m 755 basil-vX.Y.Z-macos/basil.pyz /usr/local/bin/basil
```

## Windows

1. Unpack `basil-vX.Y.Z-windows.zip` into a permanent folder.
2. Add the folder that holds `basil.cmd` and `basil.pyz` to `PATH`.
3. Open a new terminal.

`basil.cmd` calls the command `python`, so it must be in `PATH`.

## Only `basil.pyz`

A release also has a separate `basil.pyz`. It runs on each of these systems without installing:

```bash
python basil.pyz program.basil
```

Use `python3` on Linux and macOS.

## Check

Save this line as `check.basil`:

```basil title="check.basil"
ДРУКУЙ("Ready")
```

Run:

```bash
basil --version
```

```bash run
basil check.basil
```

The first command shows the version of Basil, the second prints:

```text
Ready
```

## From the repository

```bash
git clone https://github.com/nub-project/Basil.git
cd Basil
python tools/basil.py test/run/hello_world.basil
```

`python tools/basil.py` works from the root of the repository.

Next: [first program](/Basil/en/getting-started/first-program/). If you did not install the `basil` command and only cloned the repository, type `python tools/basil.py` wherever these pages say `basil`.
