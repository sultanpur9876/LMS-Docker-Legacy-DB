class DbRouter:
    """
    Route database operations for the `user` app to `ep_db`, read-only.
    """

    route_app_labels = {"user"}

    def db_for_read(self, model, **hints):
        if model._meta.app_label in self.route_app_labels:
            return "ep_db"
        return None

    def db_for_write(self, model, **hints):
        # Prevent writing to ep_db
        if model._meta.app_label in self.route_app_labels:
            return None
        return None

    def allow_relation(self, obj1, obj2, **hints):
        # Allow relations if one of the models is in the legacy app
        if (
            obj1._meta.app_label in self.route_app_labels or
            obj2._meta.app_label in self.route_app_labels
        ):
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        # Disallow migrations to ep_db entirely
        if db == "ep_db":
            return False
        # Allow all other migrations only on default
        if app_label in self.route_app_labels:
            return db == "default"
        return db == "default"
