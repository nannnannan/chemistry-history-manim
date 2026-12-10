# -*- coding: utf-8 -*-
"""Temporary glyph probe (worker Act0/Act1). Not part of the film."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from manim import DOWN, Scene, VGroup
from common import en_text


class GlyphTest(Scene):
    def construct(self):
        self.camera.background_color = "#0E0C0A"
        g = VGroup(
            en_text("ἄτομος  (tonos alpha)", font_size=30, color="#9AA7B8"),
            en_text("ατομος  (monotone)", font_size=44, color="#E8DFC8"),
            en_text("Atomos · indivisible", font_size=36, color="#D4AF37"),
        ).arrange(DOWN, buff=0.5)
        self.add(g)
