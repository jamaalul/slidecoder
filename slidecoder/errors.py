class SlidecoderError(Exception):
    """Base class. Anything we want to show the user as a clean one-line error."""


class ConfigError(SlidecoderError):
    pass


class SlideError(SlidecoderError):
    pass


class RenderError(SlidecoderError):
    pass


class BuildError(SlidecoderError):
    pass


class FontError(SlidecoderError):
    pass