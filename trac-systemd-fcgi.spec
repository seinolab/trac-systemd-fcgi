Name:           trac-systemd-fcgi
Version:        1.6.1
Release:        1%{?dist}
Summary:        Trac FastCGI wrapper and systemd unit

License:        BSD-3-Clause
URL:            https://github.com/seinolab/trac-systemd-fcgi/
Source0:        trac.fcgi
Source1:        trac@.service
Source2:        trac@.socket
Source3:        trac-systemd-fcgi.sysusers
Source4:        LICENSE
Source5:        README.md

BuildArch:      noarch
%{?sysusers_requires_compat}

%description
Provides a FastCGI script and systemd socket/service for launching Trac via socket activation.

Requires:       trac
Requires:       python3-setproctitle

%prep
%setup -q -c -T
cp -p "%{SOURCE0}" "%{SOURCE1}" "%{SOURCE2}" "%{SOURCE3}" \
      "%{SOURCE4}" "%{SOURCE5}" .

%build
# Nothing to build

%install
# Install script
install -D -m 0755 trac.fcgi %{buildroot}/usr/libexec/trac/trac.fcgi

# Install systemd units
install -D -m 0644 trac@.service %{buildroot}/usr/lib/systemd/system/trac@.service
install -D -m 0644 trac@.socket  %{buildroot}/usr/lib/systemd/system/trac@.socket

# Install sysusers file
install -D -m 0644 trac-systemd-fcgi.sysusers %{buildroot}/usr/lib/sysusers.d/trac-systemd-fcgi.conf

%files
%license LICENSE
%doc README.md
/usr/libexec/trac/trac.fcgi
/usr/lib/systemd/system/trac@.service
/usr/lib/systemd/system/trac@.socket
/usr/lib/sysusers.d/trac-systemd-fcgi.conf

%post
# create user/group if not already present
systemd-sysusers /usr/lib/sysusers.d/trac-systemd-fcgi.conf || :

%changelog
* Mon Nov 09 2026 Takahiro Seino, Ph.D. <5173733+seinolab@users.noreply.github.com> - 1.6-2
- Allow Trac FastCGI to systemd socket activation

* Sat Jul 12 2025 Takahiro Seino, Ph.D. <5173733+seinolab@users.noreply.github.com> - 1.6-1
- Initial release
