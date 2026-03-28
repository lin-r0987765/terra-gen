"""渲染引擎測試。"""

from terra_gen import WorldGenerator, RenderStyle
from terra_gen.renderer import Renderer
from terra_gen.biome import Biome


class TestRenderer:
    """Renderer 測試。"""

    def test_ascii_render(self):
        """ASCII 渲染應產生純文字。"""
        gen = WorldGenerator(width=20, height=10, seed=42)
        world = gen.generate()
        output = world.render(style=RenderStyle.ASCII, color=False)

        lines = output.strip().split("\n")
        assert len(lines) == 10
        assert all(len(line) == 20 for line in lines)

    def test_emoji_render(self):
        """Emoji 渲染應產生輸出。"""
        gen = WorldGenerator(width=15, height=8, seed=42)
        world = gen.generate()
        output = world.render(style=RenderStyle.EMOJI, color=False)

        assert len(output) > 0
        lines = output.strip().split("\n")
        assert len(lines) == 8

    def test_block_render(self):
        """方塊渲染應產生輸出。"""
        gen = WorldGenerator(width=15, height=8, seed=42)
        world = gen.generate()
        output = world.render(style=RenderStyle.BLOCK, color=False)

        assert len(output) > 0

    def test_contour_render(self):
        """等高線渲染應產生輸出。"""
        gen = WorldGenerator(width=15, height=8, seed=42)
        world = gen.generate()
        output = world.render(style=RenderStyle.CONTOUR, color=False)

        assert len(output) > 0

    def test_render_to_text(self):
        """匯出文字不應包含 ANSI 碼。"""
        biome_map = [[Biome.OCEAN, Biome.BEACH], [Biome.GRASSLAND, Biome.FOREST]]
        renderer = Renderer(style=RenderStyle.ASCII, color=True)
        text = renderer.render_to_text(biome_map)

        assert "\033[" not in text

    def test_all_biomes_have_chars(self):
        """所有生態區在各風格中都應有對應字元。"""
        from terra_gen.renderer import _ASCII_MAP, _EMOJI_MAP, _BLOCK_MAP

        for biome in Biome:
            assert biome in _ASCII_MAP, f"{biome} 缺少 ASCII 字元"
            assert biome in _EMOJI_MAP, f"{biome} 缺少 Emoji 字元"
            assert biome in _BLOCK_MAP, f"{biome} 缺少方塊字元"
