"""Service Worker: Die App startet offline und bei hängendem Netz aus dem Speicher."""
import functools
import http.server
import shutil
import sys
import threading
import time
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build  # noqa: E402

FIX = ROOT / 'tests' / 'fixtures' / 'inhalt'
WEB = ['sw.js', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png']


class Leise(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@pytest.fixture(scope='module')
def server(tmp_path_factory):
    d = tmp_path_factory.mktemp('web')
    build.build(FIX, d / 'build')
    shutil.copyfile(d / 'build' / 'pwa_plain.html', d / 'index.html')
    for f in WEB:
        shutil.copyfile(ROOT / f, d / f)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Leise, directory=str(d)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{srv.server_address[1]}/'
    srv.shutdown()


@pytest.fixture(scope='module')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


def bereit(browser, url):
    """Seite einmal mit Netz öffnen, bis der Service Worker sie übernommen hat."""
    ctx = browser.new_context()
    pg = ctx.new_page()
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.goto(url)
    pg.wait_for_selector('#app main')
    pg.wait_for_function('navigator.serviceWorker.controller !== null', timeout=10000)
    return ctx, pg


def test_offline(browser, server):
    ctx, pg = bereit(browser, server)
    ctx.set_offline(True)
    pg.reload()
    pg.wait_for_selector('#app main')
    assert pg.inner_text('main h1') == 'Lernen'
    assert pg.errors == []
    ctx.close()


def test_haengendes_netz(browser, server):
    ctx, pg = bereit(browser, server)
    ctx.route('**/*', lambda route: None)  # Wackel-Empfang: das Netz antwortet nie
    t0 = time.time()
    pg.reload(timeout=9000)
    pg.wait_for_selector('#app main', timeout=1000)
    assert time.time() - t0 < 6, 'nach spätestens etwa 3 s muss die gespeicherte Seite kommen'
    ctx.close()
