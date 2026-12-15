class EventSystem:
    def __init__(self):
        self._subs = {}

    def on(self, event_name, callback):
        self._subs.setdefault(event_name, []).append(callback)
        return callback

    def off(self, event_name, callback):
        if event_name in self._subs:
            try:
                self._subs[event_name].remove(callback)
            except ValueError:
                pass

    def emit(self, event_name, *args, **kwargs):
        for cb in list(self._subs.get(event_name, [])):
            try:
                cb(*args, **kwargs)
            except Exception as e:
                print("[EventSystem] %s: %s" % (event_name, e))


events = EventSystem()
