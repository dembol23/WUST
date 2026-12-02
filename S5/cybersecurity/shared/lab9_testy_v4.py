#!/usr/bin/env python3
"""Run lab 9 OpenVPN benchmarks from Kali, using SSH to the two lab clients."""
import csv
import getpass
import os
import re
import shlex
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# Adjust these only if the physical IP addresses changed.
A = 'stud@172.16.96.4'
B = 'stud@172.16.96.5'
INTERFACE = 'enp0s8'
SOURCE = '/home/stud/Desktop/FILES/ubuntu.iso'
SERVER = '/etc/openvpn/server/server.conf'
SERVICE = 'openvpn-server@server.service'
CLIENT = {A: '/home/stud/Desktop/VPN/clientA/client.ovpn',
          B: '/home/stud/Desktop/VPN/clientB/client.ovpn'}
TESTS = [('AES-256-GCM', 'SHA512'), ('AES-128-CBC', 'SHA1'),
         ('DES-EDE-CBC', 'MD5'), ('DES-CBC', 'MD5')]
STAMP = datetime.now().strftime('%Y%m%d-%H%M%S')
OUT = Path.home() / 'Desktop' / ('lab9-results-' + STAMP)
REMOTE_OUT = '/home/stud/Desktop/' + OUT.name
PREFIX = 'lab9-' + STAMP
SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8',
       '-o', 'ServerAliveInterval=15', '-o', 'ServerAliveCountMax=3']
passwords = {}
backups = []
units = []


def run(args, *, data=None, check=True, timeout=90):
    p = subprocess.run(args, input=data, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=timeout)
    if check and p.returncode:
        raise RuntimeError(f'Exit {p.returncode}: {p.stdout.strip()}')
    return p


def cmd(host, script, *, root=False, check=True, timeout=90):
    if host is None:
        args = ['sudo', '-n', 'bash', '-c', script] if root else ['bash', '-c', script]
        data = None
    else:
        remote = ['sudo', '-S', '-p', '', 'bash', '-c', script] if root else ['bash', '-c', script]
        args = SSH + [host, shlex.join(remote)]
        data = passwords[host] + '\n' if root else None
    return run(args, data=data, check=check, timeout=timeout)


def q(s):
    return shlex.quote(str(s))


def wait_for(fn, seconds=40, description="required state"):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        result = fn()
        if result:
            return result
        time.sleep(1)
    raise RuntimeError(f'Timeout waiting for {description}')


def start_unit(host, name, argv, properties=()):
    # Register before launching, so failures also go through cleanup.
    units.append((host, name))
    cmd(host, shlex.join(['systemd-run', '--quiet', '--unit=' + name,
                         *['--property=' + p for p in properties], *argv]), root=True)


def stop_units():
    failed = []
    for host, unit in reversed(units):
        try:
            p = cmd(host, 'systemctl stop ' + q(unit) + ' 2>/dev/null; '
                    's=$(systemctl is-active ' + q(unit) + ' 2>/dev/null); '
                    'case "$s" in active|activating|deactivating|reloading) exit 1;; esac; exit 0',
                    root=True, check=False, timeout=45)
            if p.returncode:
                failed.append((host, unit))
        except Exception as e:
            print('Cleanup error:', host, unit, e, flush=True)
            failed.append((host, unit))
    units[:] = failed
    if failed:
        raise RuntimeError('Could not stop all benchmark units: ' + str(failed))


def live_openvpn(h):
    # Ignore zombies; use exit status rather than SSH's combined output.
    # Exit 0: no live process. Exit 10: at least one live process.
    script = "set -o pipefail; ps -eo comm=,stat= | awk '$1 == \"openvpn\" && $2 !~ /^Z/ {live=1} END {exit live ? 10 : 0}'"
    p = cmd(h, script, root=True, check=False)
    if p.returncode not in (0, 10):
        raise RuntimeError(f'{h}: process check failed: {p.stdout.strip()}')
    return p.returncode == 10


def kill_old_clients():
    for h in (A, B):
        print(f'  Stopping old OpenVPN processes on {h}...', flush=True)
        # pkill returns 1 if no processes matched; other errors remain visible.
        cmd(h, 'pkill -TERM -x openvpn; rc=$?; test "$rc" -le 1', root=True)
        try:
            wait_for(lambda: not live_openvpn(h), 5)
        except RuntimeError:
            if live_openvpn(h):
                print(f'  {h}: OpenVPN did not stop after SIGTERM; sending SIGKILL.', flush=True)
                cmd(h, 'pkill -KILL -x openvpn; rc=$?; test "$rc" -le 1', root=True)
            try:
                wait_for(lambda: not live_openvpn(h), 10)
            except RuntimeError as e:
                details = cmd(h, 'ps -C openvpn -o pid,ppid,stat,args; ip -br addr', root=True, check=False).stdout
                raise RuntimeError(f'{h}: OpenVPN still running (possibly restarted by a service).\n{details}') from e
        # Do not delete unknown/stale network interfaces automatically.
        if vpn_addresses(h):
            details = cmd(h, 'ip -br addr').stdout
            raise RuntimeError(f'{h}: stale tunnel remains; inspect before retrying.\n{details}')
        print(f'  {h}: no active OpenVPN process or lab tunnel.', flush=True)


def vpn_addresses(h):
    s = cmd(h, 'ip -o -4 addr show').stdout
    return [(m.group(1), m.group(2)) for m in re.finditer(
        r'^\d+:\s+(tun\d+)\s+inet\s+(10\.88\.88\.\d+)/', s, re.M)]


def backup(host, path):
    dest = path + '.lab9-' + STAMP + '.bak'
    cmd(host, f'cp -a -- {q(path)} {q(dest)}', root=True)
    backups.append((host, path, dest))


def change_config(host, path, cipher, auth):
    dest = next(d for h, p, d in backups if h == host and p == path)
    # Build every test from the original config, preserving certificates and other settings.
    settings = f'\ndata-ciphers {cipher}\nauth {auth}\ndisable-dco\n'
    if cipher.startswith('DES'):
        settings += 'providers legacy default\n'
    cmd(host, f"sed -E '/^[[:space:]]*(cipher|data-ciphers|data-ciphers-fallback|auth|disable-dco|providers)([[:space:]]|$)/d' {q(dest)} > {q(path)} && "
              f'printf %s {q(settings)} >> {q(path)}', root=True)


def client_log(h, unit):
    return cmd(h, 'journalctl --no-pager -o cat -u ' + q(unit), root=True).stdout


def ready(h, unit, cipher, auth):
    log = client_log(h, unit)
    expected = "cipher '" + cipher + "'"
    if 'Initialization Sequence Completed' not in log or expected not in log:
        return None
    if cipher.endswith('-CBC') and "auth '" + auth + "'" not in log:
        return None
    addresses = vpn_addresses(h)
    if len(addresses) != 1:
        return None
    return addresses[0][1]


def capture_command(path, duration=None):
    # Let the shell open the file before dumpcap drops privileges. The binary
    # writes pcapng to stdout; diagnostics continue to stderr / journald.
    args = ['/usr/bin/dumpcap', '-i', INTERFACE, '-f', 'udp port 1194',
            '-s', '128', '-w', '-']
    if duration is not None:
        args += ['-a', f'duration:{duration}']
    return 'umask 077; exec ' + shlex.join(args) + ' > ' + q(path)


def unit_alive(h, unit):
    state = cmd(h, 'systemctl is-active ' + q(unit), root=True, check=False)
    if state.returncode == 0:
        return True
    if state.stdout.strip() == 'activating':
        return False
    raise RuntimeError(f'{h}: {unit} stopped ({state.stdout.strip()})\n' + client_log(h, unit))


def preflight():
    for h in (A, B):
        cmd(h, 'true')
        passwords[h] = getpass.getpass(f'Sudo password for {h}: ')
        cmd(h, 'id -u | grep -qx 0', root=True)
        cmd(h, 'command -v openvpn && command -v nc && command -v systemd-run && test -r ' + q(CLIENT[h]))
    cmd(A, 'command -v dumpcap && ip link show ' + q(INTERFACE))
    cmd(B, 'test -s ' + q(SOURCE))
    cmd(A, 'mkdir -p ' + q(REMOTE_OUT))
    probe = REMOTE_OUT + '/.capture-probe.pcapng'
    try:
        cmd(A, capture_command(probe, duration=1), root=True, timeout=15)
        cmd(A, f'test "$(stat -c %s {q(probe)})" -ge 28', root=True)
    except Exception as e:
        raise RuntimeError(f'Capture preflight on Ubuntu A failed: {e}') from e
    finally:
        cmd(A, 'rm -f -- ' + q(probe), root=True)
    print('  Capture preflight: OK', flush=True)
    # Guard against another listener: do not kill arbitrary applications.
    if cmd(A, "ss -H -lnt 'sport = :7777'").stdout.strip():
        raise RuntimeError('Close the old Netcat listener on Ubuntu A (port 7777) first')
    source_info = cmd(B, f'stat -c %s {q(SOURCE)}; sha256sum {q(SOURCE)}').stdout.splitlines()
    size, digest = int(source_info[0]), source_info[1].split()[0]
    free = int(cmd(A, f'df -B1 --output=avail {q(REMOTE_OUT)} | tail -1').stdout.strip())
    if free < size * 2 + 512 * 1024**2:
        raise RuntimeError('Not enough free disk on Ubuntu A for file and captures')
    return size, digest


def benchmark(i, cipher, auth, size, digest):
    label = f'{i}-{cipher}'
    logdir = OUT / label
    logdir.mkdir()
    ua, ub = PREFIX + f'-a{i}', PREFIX + f'-b{i}'
    cap, recv = PREFIX + f'-cap{i}', PREFIX + f'-recv{i}'
    pcap = REMOTE_OUT + '/' + label + '.pcapng'
    received = REMOTE_OUT + '/received-' + label + '.bin'
    try:
        for h in (None, A, B):
            opts = '--providers legacy default ' if cipher.startswith('DES') else ''
            avail = cmd(h, 'openvpn ' + opts + '--show-ciphers').stdout
            (logdir / ('ciphers-' + ('kali' if h is None else h.split('@')[1]) + '.txt')).write_text(avail)
            if not re.search(r'^\s*' + re.escape(cipher) + r'\s', avail, re.M):
                return [i, cipher, auth, 'UNSUPPORTED', '', '', '', '', f'{h or "Kali"}: cipher {cipher} not available with configured providers']
        change_config(None, SERVER, cipher, auth)
        for h in (A, B):
            change_config(h, CLIENT[h], cipher, auth)
        cmd(None, 'systemctl restart ' + SERVICE, root=True)
        cmd(None, 'systemctl is-active --quiet ' + SERVICE, root=True)
        for h, unit in ((A, ua), (B, ub)):
            path = CLIENT[h]
            start_unit(h, unit, ['/usr/sbin/openvpn', '--cd', str(Path(path).parent), '--config', path])
            ip = wait_for(lambda: unit_alive(h, unit) and ready(h, unit, cipher, auth), 50, f'VPN {h} / {cipher}')
            if h == A:
                ip_a = ip
            else:
                ip_b = ip
        if ip_a == ip_b:
            raise RuntimeError('Duplicate VPN addresses')
        cmd(B, 'ping -c 3 -W 2 ' + q(ip_a))
        print(f'  VPN A={ip_a}, B={ip_b}; capture and transfer...', flush=True)
        start_unit(A, cap, ['/bin/bash', '-c', capture_command(pcap)], ['KillSignal=SIGINT'])
        wait_for(lambda: unit_alive(A, cap) and cmd(A, 'test -s ' + q(pcap), root=True, check=False).returncode == 0, 15, 'dumpcap capture file')
        start_unit(A, recv, ['/bin/bash', '-c', 'exec nc -l -p 7777 > ' + q(received)], ['User=stud'])
        wait_for(lambda: unit_alive(A, recv) and bool(cmd(A, "ss -H -lnt 'sport = :7777'").stdout.strip()), 15, "Netcat listener on Ubuntu A")
        result = cmd(B, 'TIMEFORMAT="SECONDS=%3R"; time timeout 1200 nc -v -N ' + q(ip_a) +
                     ' 7777 < ' + q(SOURCE), check=False, timeout=1230)
        (logdir / 'transfer.txt').write_text(result.stdout)
        print(result.stdout, flush=True)
        if result.returncode:
            raise RuntimeError('Netcat failed or timed out')
        wait_for(lambda: cmd(A, 'stat -c %s ' + q(received)).stdout.strip() == str(size), 20, 'complete received file')
        if not unit_alive(A, cap):
            raise RuntimeError('Capture did not stay active during transfer')
        cmd(A, f'test "$(stat -c %s {q(pcap)})" -gt 1024', root=True)
        actual = cmd(A, 'sha256sum ' + q(received)).stdout.split()[0]
        (logdir / 'sha256.txt').write_text(f'Source:   {digest}\nReceived: {actual}\n')
        if actual != digest:
            raise RuntimeError('SHA256 mismatch')
        seconds = float(re.search(r'SECONDS=([0-9.]+)', result.stdout)[1])
        if seconds <= 0:
            raise RuntimeError('Invalid transfer time')
        return [i, cipher, auth, 'OK', f'{seconds:.3f}', f'{size / 2**20 / seconds:.3f}', size, actual, '']
    finally:
        # Keep negotiation/capture logs even when a test fails.
        for h, unit, filename in [(A, ua, 'vpn-A.txt'), (B, ub, 'vpn-B.txt')]:
            try:
                (logdir / filename).write_text(client_log(h, unit))
            except Exception as e:
                (logdir / filename).write_text(str(e))
        try:
            (logdir / 'server.txt').write_text(cmd(None, 'journalctl -u ' + SERVICE + ' -n 100 --no-pager', root=True).stdout)
        except Exception as e:
            (logdir / 'server.txt').write_text(str(e))
        stop_units()
        try:
            (logdir / 'capture.txt').write_text(client_log(A, cap))
        except Exception as e:
            (logdir / 'capture.txt').write_text(str(e))
        cmd(A, f'if test -f {q(pcap)}; then chown stud {q(pcap)}; fi', root=True)
        # Keep only capture and evidence; remove our own received copy after hashing.
        if cmd(A, 'test -f ' + q(received), check=False).returncode == 0:
            cmd(A, 'rm -- ' + q(received))


def main():
    if os.geteuid() == 0:
        sys.exit('Run as stud, NOT sudo python3; the script invokes sudo itself.')
    try:
        selected = {int(x) for x in sys.argv[1:]} if len(sys.argv) > 1 else {1, 2, 3, 4}
        if not selected or not selected <= {1, 2, 3, 4}:
            raise ValueError
    except ValueError:
        sys.exit('Usage: python3 lab9_testy_v4.py [1 2 3 4]')
    subprocess.run(['sudo', '-v'], check=True)
    OUT.mkdir(parents=True, exist_ok=False)
    size, digest = preflight()
    (OUT / 'source.txt').write_text(f'{SOURCE}\nSize: {size} bytes\nSHA256: {digest}\n')
    results = OUT / 'results.csv'
    try:
        for h, path in [(None, SERVER), *CLIENT.items()]:
            backup(h, path)
        kill_old_clients()
        with results.open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['test', 'cipher', 'auth', 'status', 'seconds', 'MiB/s', 'bytes', 'sha256', 'error'])
            for i, (cipher, auth) in enumerate(TESTS, 1):
                if i not in selected:
                    continue
                print(f'\nTEST {i}: {cipher} / {auth}', flush=True)
                # Renew local sudo before each test (may prompt after long tests).
                subprocess.run(['sudo', '-v'], check=True)
                try:
                    row = benchmark(i, cipher, auth, size, digest)
                except Exception as e:
                    print('  FAILED:', e, flush=True)
                    row = [i, cipher, auth, 'FAILED', '', '', '', '', str(e)]
                writer.writerow(row)
                f.flush()
                if units:
                    raise RuntimeError('Unstopped units; aborting remaining tests')
    finally:
        try:
            stop_units()
        except Exception as e:
            print('WARNING:', e, flush=True)
        for h, path, dest in reversed(backups):
            try:
                if h is None:
                    subprocess.run(['sudo', '-v'], check=True)
                cmd(h, f'cp -a -- {q(dest)} {q(path)}', root=True)
            except Exception as e:
                print(f'WARNING: restore manually {dest} -> {path}: {e}', flush=True)
        if any(h is None for h, _, _ in backups):
            try:
                cmd(None, 'systemctl restart ' + SERVICE, root=True)
            except Exception as e:
                print('WARNING: restart Kali VPN manually:', e, flush=True)
    print(f'\nCSV and logs (Kali): {OUT}\nCaptures (Ubuntu A): {REMOTE_OUT}\nClients are disconnected; original configs restored if no restore warning.', flush=True)
    if results.exists():
        print(results.read_text())
        # Copy report and logs to Ubuntu A for easy opening next to Wireshark.
        p = subprocess.run(['scp', '-o', 'BatchMode=yes', '-r', str(OUT), A + ':' + REMOTE_OUT + '/kali-report'])
        if p.returncode:
            print('Could not copy report to Ubuntu A; original remains on Kali.')


if __name__ == '__main__':
    main()
