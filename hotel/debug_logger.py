"""Отладочный класс: журналирование событий системы (тема 6)."""
import logging


class DebugLogger:
    """Журнал отладки: пишет время, уровень и текст события в файл."""

    def __init__(self, logfile="debug.log"):
        self.log = logging.getLogger("hotel")
        self.log.setLevel(logging.DEBUG)
        fh = logging.FileHandler(logfile, encoding="utf-8")
        fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
        fh.setFormatter(fmt)
        self.log.addHandler(fh)

    def info(self, msg):
        self.log.info(msg)

    def error(self, msg):
        self.log.error(msg)