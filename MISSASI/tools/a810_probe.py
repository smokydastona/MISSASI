#!/usr/bin/env python3
"""Read-only probe for 70mai A810 Lite / sibling cameras (A500S/A500S+/M300 etc.).

This module performs *read-only* HTTP/RTSP probes against a camera hotspot
(e.g. 192.168.0.1:80 or :554) using the documented CGI endpoints and signing
algorithm from community reverse-engineering sources (geo-chen/70mai,
XuZhen86/70MaiM300Toolbox, Sr-bgb/70mai_http_to_sftp, alu.dog).

**Safety** — Every function is deliberately read-only. Mutating endpoints
(photo.cgi, record.cgi, setaccessalbum.cgi, Config.cgi) are never called.
All CGI calls require ``-timestamp`` and ``-signkey`` parameters; the signing
algorithm is reproduced here from published sources but has **not** been
reproduced against A810 Lite hardware. Results should be treated as
``unverified probe candidate`` until confirmed on a unit.

Signing algorithm summary (Alu Blog / XuZhen86 / Sr-bgb):
  MAGIC = "73VpsAfdety8FDd0"
  Pairing:
    1. Pick a random userId (e.g. 1935132).
    2. key1 = md5(userId + MAGIC)
    3. GET /cgi-bin/BindByBanya.cgi?-usr=<userId>&-signkey=<key1>
       -> {"ResultCode":"0","Result":{"Token":"<token>","timestamp":"<ts>"}}
    4. key2 = md5(timestamp + MAGIC)
    5. Poll /cgi-bin/UserconfirmByBanya.cgi?-timestamp=<ts>&-signkey=<key2>
       until {"ResultCode":"0"} (user confirms on camera).
  Post-pairing:
    Build cgi_part = "<basename>?<paramsAndTimestamp>"
    signkey = md5(cgi_part + token)
    Example: GET /cgi-bin/getdeviceattr.cgi?-timestamp=<ts>
        signkey = md5("getdeviceattr.cgi?-timestamp=<ts>" + token)

Never calls photo.cgi, record.cgi, setaccessalbum.cgi, or Config.cgi.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import socket
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MAGIC = "73VpsAfdety8FDd0"


def md5_hex(s: str) -> str:
    """Return lowercase MD5 hex digest of ``s``."""
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def http_get(url: str, timeout: float = 5.0) -> str:
    """Perform a GET and return the raw response body (UTF-8 decoded)."""
    req = Request(url, method="GET")
    try:
        with urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except HTTPError as e:
        return f"HTTP {e.code}: {e.reason}"
    except URLError as e:
        return f"URL error: {e.reason}"
    except OSError as e:
        return f"Network error: {e}"


def port_open(host: str, port: int, timeout: float = 1.0) -> bool:
    """Return True if TCP ``port`` on ``host`` is reachable."""
    s: socket.socket | None = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect((host, port))
        return True
    except OSError:
        return False
    finally:
        if s is not None:
            s.close()


def signkey_for_bind(user_id: str) -> str:
    """key1 = md5(userId + MAGIC) for BindByBanya.cgi."""
    return md5_hex(user_id + MAGIC)


def signkey_for_confirm(timestamp: str) -> str:
    """key2 = md5(timestamp + MAGIC) for UserconfirmByBanya.cgi polling."""
    return md5_hex(timestamp + MAGIC)


def signkey_for_cgipart(cgi_part: str, token: str) -> str:
    """signkey = md5(cgi_part + token) for post-pairing requests."""
    return md5_hex(cgi_part + token)


def probe_bind(user_id: str = "1935132",
               host: str = "192.168.0.1",
               port: int = 80) -> dict:
    """Execute the BindByBanya pairing handshake (read-only)."""
    ts = str(int(time.time()))
    key1 = signkey_for_bind(user_id)
    url = f"http://{host}:{port}/cgi-bin/BindByBanya.cgi?-usr={user_id}&-signkey={key1}"
    body = http_get(url)
    data: dict = {}
    try:
        data = json.loads(body)
    except Exception:
        data = {"raw": body}
    rc = data.get("ResultCode") if isinstance(data, dict) else None
    result = data.get("Result") if isinstance(data, dict) else None
    token = result.get("Token") if isinstance(result, dict) else None
    ts_out = result.get("timestamp") if isinstance(result, dict) else None
    return {
        "status": body,
        "result_code": rc,
        "token": token,
        "timestamp": ts_out,
    }


def probe_confirm(timestamp: str,
                  host: str = "192.168.0.1",
                  port: int = 80) -> dict:
    """Poll UserconfirmByBanya.cgi until pairing confirmed (read-only)."""
    key2 = signkey_for_confirm(timestamp)
    url = f"http://{host}:{port}/cgi-bin/UserconfirmByBanya.cgi?-timestamp={timestamp}&-signkey={key2}"
    body = http_get(url)
    data: dict = {}
    try:
        data = json.loads(body)
    except Exception:
        data = {"raw": body}
    rc = data.get("ResultCode") if isinstance(data, dict) else None
    return {"status": body, "result_code": rc}


def probe_getdeviceattr(token: str, timestamp: str,
                        host: str = "192.168.0.1",
                        port: int = 80) -> dict:
    """GET /cgi-bin/getdeviceattr.cgi (read-only) after pairing."""
    cgi_part = f"getdeviceattr.cgi?-timestamp={timestamp}"
    sk = signkey_for_cgipart(cgi_part, token)
    url = f"http://{host}:{port}/cgi-bin/getdeviceattr.cgi?-timestamp={timestamp}&-signkey={sk}"
    body = http_get(url)
    data: dict = {}
    try:
        data = json.loads(body)
    except Exception:
        data = {"raw": body}
    return {"status": body, "data": data}


def probe_getallmenu(token: str, timestamp: str,
                     host: str = "192.168.0.1",
                     port: int = 80) -> dict:
    """GET /cgi-bin/getAllMenu.cgi (read-only) after pairing."""
    cgi_part = f"getAllMenu.cgi?-timestamp={timestamp}"
    sk = signkey_for_cgipart(cgi_part, token)
    url = f"http://{host}:{port}/cgi-bin/getAllMenu.cgi?-timestamp={timestamp}&-signkey={sk}"
    body = http_get(url)
    data: dict = {}
    try:
        data = json.loads(body)
    except Exception:
        data = {"raw": body}
    return {"status": body, "data": data}


def probe_getsdstate(token: str, timestamp: str,
                     host: str = "192.168.0.1",
                     port: int = 80) -> dict:
    """GET /cgi-bin/getsdstate.cgi (read-only) after pairing."""
    cgi_part = f"getsdstate.cgi?-timestamp={timestamp}"
    sk = signkey_for_cgipart(cgi_part, token)
    url = f"http://{host}:{port}/cgi-bin/getsdstate.cgi?-timestamp={timestamp}&-signkey={sk}"
    body = http_get(url)
    data: dict = {}
    try:
        data = json.loads(body)
    except Exception:
        data = {"raw": body}
    return {"status": body, "data": data}


def probe_getfilecount(token: str, timestamp: str,
                       host: str = "192.168.0.1",
                       port: int = 80) -> dict:
    """GET /cgi-bin/getfilecount.cgi (read-only) after pairing."""
    cgi_part = f"getfilecount.cgi?-timestamp={timestamp}"
    sk = signkey_for_cgipart(cgi_part, token)
    url = f"http://{host}:{port}/cgi-bin/getfilecount.cgi?-timestamp={timestamp}&-signkey={sk}"
    body = http_get(url)
    data: dict = {}
    try:
        data = json.loads(body)
    except Exception:
        data = {"raw": body}
    return {"status": body, "data": data}


def probe_rtsp_options(host: str = "192.168.0.1",
                       port: int = 554,
                       timeout: float = 3.0) -> str:
    """Send a minimal RTSP OPTIONS request and return the response text."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))
        req = b"OPTIONS * RTSP/1.0\r\nCSeq: 1\r\n\r\n"
        sock.sendall(req)
        resp = sock.recv(4096).decode("utf-8", errors="replace")
        sock.close()
        return resp
    except OSError as e:
        return f"RTSP error: {e}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only probe for 70mai dashcams "
                    "(A500S/A500S+/M300/A810 etc.)"
    )
    parser.add_argument("--host", default="192.168.0.1",
                        help="Camera hotspot IP (default 192.168.0.1)")
    parser.add_argument("--http-port", type=int, default=80,
                        help="HTTP port (default 80)")
    parser.add_argument("--rtsp-port", type=int, default=554,
                        help="RTSP port (default 554)")
    parser.add_argument("--user-id", default="1935132",
                        help="User ID for pairing (default 1935132)")
    args = parser.parse_args(argv)

    results: dict = {}

    # Port scan
    for p in (21, 23, args.http_port, args.rtsp_port, 8080):
        results[f"port_{p}"] = port_open(args.host, p)

    # Pairing handshake
    bind = probe_bind(user_id=args.user_id,
                      host=args.host, port=args.http_port)
    results["probe_bind"] = bind
    if bind["result_code"] == "0" and bind["token"] and bind["timestamp"]:
        confirm = probe_confirm(timestamp=bind["timestamp"],
                                host=args.host, port=args.http_port)
        results["probe_confirm"] = confirm
        if confirm["result_code"] == "0":
            results["probe_getdeviceattr"] = probe_getdeviceattr(
                token=bind["token"], timestamp=bind["timestamp"],
                host=args.host, port=args.http_port)
            results["probe_getallmenu"] = probe_getallmenu(
                token=bind["token"], timestamp=bind["timestamp"],
                host=args.host, port=args.http_port)
            results["probe_getsdstate"] = probe_getsdstate(
                token=bind["token"], timestamp=bind["timestamp"],
                host=args.host, port=args.http_port)
            results["probe_getfilecount"] = probe_getfilecount(
                token=bind["token"], timestamp=bind["timestamp"],
                host=args.host, port=args.http_port)
        else:
            results["note"] = ("Pairing not confirmed (ResultCode != 0); "
                               "read-only CGIs skipped.")
    else:
        results["note"] = ("Bind failed or returned unexpected payload; "
                           "pairing skipped.")

    results["probe_rtsp_options"] = probe_rtsp_options(
        host=args.host, port=args.rtsp_port)

    json.dump(results, sys.stdout, indent=2, sort_keys=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
