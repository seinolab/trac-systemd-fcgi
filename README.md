# trac-systemd-fcgi

`trac-systemd-fcgi` provides a FastCGI wrapper script and `systemd` unit files to run [Trac](https://trac.edgewall.org/) as a socket-activated service under `systemd`.

It allows multiple Trac environments to run independently using `trac@<name>.socket` and `trac@<name>.service`, with automatic startup on incoming connections and optional shutdown after a period of inactivity.

The FastCGI wrapper uses the listening UNIX domain socket provided by systemd, without modifying Trac's internal modules or requiring a permanently running FastCGI daemon.

## Features

- Native `systemd` socket activation using UNIX domain sockets
- Independent Trac instances using `systemd` template units
- Automatic startup on incoming FastCGI connections
- Configurable idle timeout for automatic process shutdown
- FastCGI compatibility with Nginx and other FastCGI-capable web servers
- Dedicated `trac` system user and group
- Per-instance runtime directory management
- Customizable process titles
- No modifications to Trac's internal modules

## Files Installed

- `/usr/libexec/trac/trac.fcgi` — FastCGI wrapper script
- `/usr/lib/systemd/system/trac@.socket` — `systemd` socket unit
- `/usr/lib/systemd/system/trac@.service` — `systemd` service unit
- `/usr/lib/sysusers.d/trac-systemd-fcgi.conf` — system user/group definition (`trac`)

## Requirements

- Trac
- Python 3
- `systemd`
- FastCGI-capable web server (e.g., Nginx)
- `python3-setproctitle`

## Versioning

The version number follows the version of Trac with which this software is compatible.
For example, version 1.6 indicates compatibility with Trac 1.6.

Package release numbers distinguish updates to `trac-systemd-fcgi` that do not change the supported Trac version.

## Installation

### 1. Build and install the RPM

Install the RPM build tools:

```bash
sudo dnf install git rpm-build
```

Clone the repository:

```bash
git clone https://github.com/seinolab/trac-systemd-fcgi.git
cd trac-systemd-fcgi
```

Build the RPM:

```bash
rpmbuild -bb --clean --define "_sourcedir $PWD" trac-systemd-fcgi.spec
```

Install the resulting package:

```
sudo dnf install ~/rpmbuild/RPMS/noarch/trac-systemd-fcgi-*.rpm
```

The package installs the FastCGI wrapper and `systemd` units and registers the dedicated `trac` system user.

### 2. Create a Trac environment

```bash
sudo mkdir -p /var/lib/trac/myproject
sudo trac-admin /var/lib/trac/myproject initenv
sudo chown -R trac:trac /var/lib/trac/myproject
```

### 3. Enable and start the socket

```bash
sudo systemctl enable --now trac@myproject.socket
```

Only the socket unit needs to be enabled. The corresponding service starts automatically when a FastCGI connection arrives.

### 4. Configure Nginx

For example, to serve Trac at `https://trac.example.com/myproject/`:

```
location /myproject/ {
    include fastcgi_params;
    fastcgi_pass unix:/run/trac/myproject/trac.sock;
    fastcgi_param SCRIPT_NAME /myproject;
    fastcgi_param PATH_INFO $uri;
}
```

Adjust the FastCGI parameters and URL routing to match your Trac deployment.

## Configuration

### Socket activation

Each socket unit listens on:

- `/run/trac/<name>/trac.sock`

`systemd` creates and manages the UNIX domain socket and its runtime directory.

When a connection arrives, systemd starts the corresponding `trac@<name>.service` and passes the listening socket to the FastCGI wrapper through standard input (file descriptor `0`).  The wrapper accepts connections through this socket.  The socket remains active when the service exits, allowing subsequent connections to start the service again.

### Idle timeout

The FastCGI wrapper can automatically terminate after a configurable period of inactivity.

Set `TRAC_IDLE_TIMEOUT` to the desired timeout in seconds.  The default timeout is `1800` seconds (30 minutes).
To disable automatic idle shutdown, specify `0`. 

The timeout is checked periodically, and the service exits when no requests are being processed and the configured idle period has elapsed.  The `systemd` socket remains active, so the next incoming connection automatically starts a new FastCGI process.

### Customize service settings

Use a `systemd` drop-in configuration rather than modifying the installed unit file.

For a specific instance:

```
sudo systemctl edit trac@myproject.service
```

For all instances:

```
sudo systemctl edit trac@.service
```

Example:

```
[Service]
WorkingDirectory=/var/lib/trac/%i/
Environment=TRAC_ENV=/var/lib/trac/%i/
Environment=TRAC_PROCESS_TITLE="trac.fcgi (%i)"
Environment=TRAC_IDLE_TIMEOUT=3600
```

Apply the changes:

```bash
sudo systemctl daemon-reload
sudo systemctl restart trac@myproject.service
```

Service settings take effect when the service starts. If it is currently inactive, they will apply on the next socket-triggered activation.

### Customize socket settings

To modify socket permissions or the listening path:

```bash
sudo systemctl edit trac@.socket
```

Default socket settings:

```
[Socket]
SocketUser=trac
SocketGroup=trac
SocketMode=0660
RuntimeDirectory=trac/%i
RuntimeDirectoryMode=0755
ListenStream=/run/trac/%i/trac.sock
```

After changing socket settings, reload `systemd` and restart the affected socket unit.

# License

BSD-3-Clause

This project includes code derived from Trac, originally developed by Edgewall Software and its contributors. Original copyright notices are retained, with additional modifications for systemd socket activation and idle timeout support.
