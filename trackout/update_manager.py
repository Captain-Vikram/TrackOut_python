"""Simple update manager for bundling/updating Python packages at runtime.

This module creates a per-user `vendor` directory and exposes helpers to
prepend it to `sys.path` and to run a background `pip install --upgrade`
targeting that directory. The bundled GUI can call `prepend_vendor_path()`
early on so updated packages win over frozen ones.

Notes / caveats:
- The updater runs `python -m pip install --upgrade --target <dir> ...`.
- On some frozen/onefile builds, `-m pip` may not be available; we attempt
  to bootstrap with `ensurepip` as a fallback.
- Installing into the vendor dir avoids modifying the system Python.
"""
from __future__ import annotations

import os
import sys
import threading
import subprocess
import time
import logging
from pathlib import Path
from typing import List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Set up logging for the update manager
def get_logger():
    logger = logging.getLogger('TrackOutUpdater')
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        # Log to file in the vendor directory parent
        log_dir = vendor_dir().parent
        log_dir.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(log_dir / 'updater.log', encoding='utf-8')
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    return logger


def vendor_dir() -> Path:
    # Use per-user local app data on Windows, fallback to ~/.local/share
    if os.name == 'nt':
        base = Path(os.getenv('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    else:
        base = Path(os.getenv('XDG_DATA_HOME', Path.home() / '.local' / 'share'))
    return base / 'TrackOut' / 'vendor'


def ensure_vendor_dir() -> Path:
    d = vendor_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d


def prepend_vendor_path() -> None:
    """Ensure the vendor dir is first on sys.path so installed packages are imported."""
    d = ensure_vendor_dir()
    s = str(d)
    if s not in sys.path:
        sys.path.insert(0, s)


def _read_requirements_from_project() -> List[str]:
    req = PROJECT_ROOT / 'requirements.txt'
    if not req.exists():
        # Minimal default set often used by the app
        return ['yt-dlp', 'mutagen', 'moviepy', 'requests', 'numpy', 'imageio', 'Pillow']
    lines = []
    for line in req.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        # take package name part only (ignore version pins for upgrade)
        parts = line.split('==')
        lines.append(parts[0].strip())
    return lines


def _run_pip_install(packages: List[str], timeout: Optional[int] = 600) -> bool:
    d = ensure_vendor_dir()
    logger = get_logger()
    logger.info(f"Starting update for packages: {packages} target={d}")
    
    # Check if we are running in a frozen environment (EXE)
    is_frozen = getattr(sys, 'frozen', False)
    
    if is_frozen:
        # In frozen mode, we cannot invoke 'sys.executable -m pip' effectively because
        # sys.executable is the App.exe, not a python interpreter. 
        # We must try running pip in-process.
        logger.info("Running in Frozen mode. Attempting in-process pip install.")
        try:
            from pip._internal.cli.main import main as pip_main
            
            # Construct args. Note: 'install' is the command.
            args = ['install', '--upgrade', '--target', str(d)] + packages
            
            # Pip prints to stdout/stderr. We might want to capture it, but for now just run it.
            # Running in-process inside a GUI thread is dangerous, but we are in a background thread here.
            logger.info(f"Invoking pip_main with: {args}")
            ret_code = pip_main(args)
            
            if ret_code == 0:
                logger.info("In-process pip install successful.")
                return True
            else:
                logger.error(f"In-process pip install failed with code {ret_code}")
                return False
                
        except ImportError:
            logger.error("pip module not found in frozen application. Cannot update.")
            return False
        except Exception as e:
            logger.error(f"In-process pip failed: {e}")
            return False

    else:
        # Standard subprocess method for development / script usage
        cmd = [sys.executable, '-m', 'pip', 'install', '--upgrade', '--target', str(d)] + packages
        try:
            logger.info(f"Running command: {cmd}")
            # Try to run without bootstrap first
            proc = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
            logger.info("Subprocess update success.")
            return True
        except subprocess.CalledProcessError:
            logger.warning("Standard pip failed. Trying ensurepip.")
            # Try to bootstrap pip via ensurepip and retry once
            try:
                subprocess.run([sys.executable, '-m', 'ensurepip', '--default-pip'], check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
                subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
                return True
            except Exception as e:
                logger.error(f"Fallback failed: {e}")
                return False
        except Exception as e:
            logger.error(f"Subprocess failed: {e}")
            return False


def background_update(packages: Optional[List[str]] = None, auto: bool = True) -> threading.Thread:
    """Start a background thread that upgrades packages into the vendor dir.

    Returns the Thread object so callers may keep a reference if desired.
    """
    if packages is None:
        packages = _read_requirements_from_project()

    def _worker():
        # small delay so GUI can come up first
        time.sleep(5)
        prepend_vendor_path()
        try:
            _run_pip_install(packages)
        except Exception as e:
            get_logger().error(f"Worker crashed: {e}")

    t = threading.Thread(target=_worker, daemon=True)
    if auto:
        t.start()
    return t


if __name__ == '__main__':
    print('Vendor dir:', vendor_dir())
    print('Requirements from project:', _read_requirements_from_project())
