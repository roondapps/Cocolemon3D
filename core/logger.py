import logging

_log = None


def get_logger(name="cocolemon", user_data_dir=None):
    global _log
    if _log is None:
        _log = logging.getLogger(name)
        _log.setLevel(logging.DEBUG)
        if not _log.handlers:
            h = logging.StreamHandler()
            h.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
            _log.addHandler(h)
    if user_data_dir:
        try:
            import os
            from datetime import datetime
            d = os.path.join(user_data_dir, "logs")
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, "cocolemon_%s.log" % datetime.now().strftime("%Y%m%d"))
            has_file = any(isinstance(h, logging.FileHandler) for h in _log.handlers)
            if not has_file:
                fh = logging.FileHandler(path)
                fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
                _log.addHandler(fh)
        except Exception:
            pass
    return _log


log = get_logger()
