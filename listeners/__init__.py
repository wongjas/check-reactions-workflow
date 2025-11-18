from slack_bolt import App

from .functions import handle_check_reactions


def register_listeners(app: App):
    app.function("check_reactions")(handle_check_reactions)
