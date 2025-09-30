"""Unified launcher to start the HKPC platform safely.

Usage (Windows PowerShell):
    python run_platform.py --mode finance --host 0.0.0.0 --port 8088
Or:
    $env:PLATFORM_MODE="finance"; python run_platform.py

This script ensures project root is on sys.path and avoids 'No module named hkpc_platform'.
"""
from __future__ import annotations
import argparse
import pathlib
import sys
import os

ROOT = pathlib.Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))  # ensure hkpc_platform package importable

# Late import after path fix
from hkpc_platform.core.config import API_HOST, API_PORT, PLATFORM_MODE  # type: ignore
import uvicorn

def parse_args():
    p = argparse.ArgumentParser(description="Run HKPC real-time intelligence platform")
    p.add_argument('--mode', default=os.environ.get('PLATFORM_MODE', PLATFORM_MODE), help='Platform mode override (finance/iot/energy/...)')
    p.add_argument('--host', default=os.environ.get('API_HOST', API_HOST))
    p.add_argument('--port', type=int, default=int(os.environ.get('API_PORT', API_PORT)))
    p.add_argument('--reload', action='store_true', help='Enable auto reload (dev)')
    return p.parse_args()

def main():
    args = parse_args()
    # Allow overriding env quickly
    os.environ['PLATFORM_MODE'] = args.mode
    print(f"[run_platform] Starting platform mode={args.mode} host={args.host} port={args.port}")
    uvicorn.run("hkpc_platform.api.api_gateway:app", host=args.host, port=args.port, reload=args.reload, log_level="info")

if __name__ == '__main__':
    main()
