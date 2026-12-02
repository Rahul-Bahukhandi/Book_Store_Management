from flask import session

def set_toast(message, category="success"):
    session["toast"] = {"message": message, "category": category}

def register_toast_context(app):
    @app.context_processor
    def inject_toast():
        return {"toast": session.pop("toast", None)}
