try:
    from django.apps import AppConfig  # type: ignore[import]
except ImportError:
    class AppConfig(object):
        pass


class FakefbConfig(AppConfig):
    name = 'FakeFB'
