from core.models import RunResult


class MarkupRunner:
    def run(self, source, directory, stdin="", assertions="", cancel=None):
        # HTML and CSS are data, never executed or sent to a browser.
        return RunResult("ok")
