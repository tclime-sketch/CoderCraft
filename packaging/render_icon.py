"""Render the vector app icon into PNG-backed Windows ICO images."""
import io
import os
from pathlib import Path
import struct
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import QByteArray, QBuffer, QIODevice
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication
from PySide6.QtSvg import QSvgRenderer


def render(destination):
    app = QApplication.instance() or QApplication([])
    renderer = QSvgRenderer(str(Path(__file__).resolve().parents[1] / "assets/codercraft.svg"))
    if not renderer.isValid():
        raise ValueError("Invalid app SVG")
    sizes = (16, 24, 32, 48, 64, 128, 256)
    images = []
    for size in sizes:
        image = QImage(size, size, QImage.Format.Format_ARGB32)
        image.fill(0)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        renderer.render(painter)
        painter.end()
        data = QByteArray()
        buffer = QBuffer(data)
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        if not image.save(buffer, "PNG"):
            raise ValueError("Could not encode icon")
        images.append(bytes(data))
    offset = 6 + 16 * len(sizes)
    stream = io.BytesIO()
    stream.write(struct.pack("<HHH", 0, 1, len(sizes)))
    for size, data in zip(sizes, images):
        stream.write(struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0,
                                 1, 32, len(data), offset))
        offset += len(data)
    for data in images:
        stream.write(data)
    Path(destination).write_bytes(stream.getvalue())


if __name__ == "__main__":
    render(sys.argv[1])
