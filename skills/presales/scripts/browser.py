"""Find a Chrome to drive (screenshots) or to print (PDF). Standard library only."""
import glob
import os
import shutil


def chrome_binary():
    """odev's Chrome first (always there on a dev machine), then a system one."""
    found = sorted(glob.glob(os.path.expanduser("~/odev/browsers/chrome/*/chrome/*/chrome-linux64/chrome")))
    if found:
        return found[-1]
    for name in ("google-chrome", "chromium", "chromium-browser"):
        if shutil.which(name):
            return shutil.which(name)
    raise RuntimeError("no Chrome found (odev keeps one in ~/odev/browsers)")
