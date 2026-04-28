def create_app():
    from .app import create_app as app_factory

    return app_factory()
