"""Lightweight named image dictionary container for enemies."""


class ImageSheet:
    """Stores keyed images for multi-part or multi-state enemies."""

    def __init__(self, images=None):
        self.images = dict(images) if images is not None else {}

    def add_image(self, key, image):
        """Store an image under `key`."""
        self.images[key] = image

    def get_image(self, key):
        """Return the image stored under `key`, or None."""
        return self.images.get(key)


class BossImageSheet(ImageSheet):
    """ImageSheet specialization reserved for boss assets."""

    def __init__(self, images=None):
        super().__init__(images)
