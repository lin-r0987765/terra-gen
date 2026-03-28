"""多模式渲染引擎 — 將世界資料轉換為視覺輸出。"""

from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional, Set, Tuple

from .biome import Biome


class RenderStyle(Enum):
    """渲染風格。"""

    ASCII = "ascii"
    EMOJI = "emoji"
    BLOCK = "block"
    CONTOUR = "contour"


# 各風格的字元對照表
_ASCII_MAP: Dict[Biome, str] = {
    Biome.DEEP_OCEAN: "~",
    Biome.OCEAN: "~",
    Biome.BEACH: ".",
    Biome.GRASSLAND: ",",
    Biome.FOREST: "^",
    Biome.DENSE_FOREST: "^",
    Biome.MOUNTAIN: "M",
    Biome.SNOW_PEAK: "A",
    Biome.DESERT: ":",
    Biome.RIVER: "~",
    Biome.TOWN: "#",
}

_EMOJI_MAP: Dict[Biome, str] = {
    Biome.DEEP_OCEAN: "🌊",
    Biome.OCEAN: "🌊",
    Biome.BEACH: "🏖️",
    Biome.GRASSLAND: "🌾",
    Biome.FOREST: "🌲",
    Biome.DENSE_FOREST: "🌳",
    Biome.MOUNTAIN: "⛰️",
    Biome.SNOW_PEAK: "🏔️",
    Biome.DESERT: "🏜️",
    Biome.RIVER: "💧",
    Biome.TOWN: "🏘️",
}

_BLOCK_MAP: Dict[Biome, str] = {
    Biome.DEEP_OCEAN: "░",
    Biome.OCEAN: "░",
    Biome.BEACH: "▒",
    Biome.GRASSLAND: "▒",
    Biome.FOREST: "▓",
    Biome.DENSE_FOREST: "▓",
    Biome.MOUNTAIN: "█",
    Biome.SNOW_PEAK: "█",
    Biome.DESERT: "▒",
    Biome.RIVER: "░",
    Biome.TOWN: "◆",
}

# ANSI 顏色碼
_COLOR_MAP: Dict[Biome, str] = {
    Biome.DEEP_OCEAN: "\033[34m",   # 藍色
    Biome.OCEAN: "\033[94m",        # 亮藍
    Biome.BEACH: "\033[93m",        # 亮黃
    Biome.GRASSLAND: "\033[32m",    # 綠色
    Biome.FOREST: "\033[32m",       # 綠色
    Biome.DENSE_FOREST: "\033[92m", # 亮綠
    Biome.MOUNTAIN: "\033[37m",     # 白色
    Biome.SNOW_PEAK: "\033[97m",    # 亮白
    Biome.DESERT: "\033[33m",       # 黃色
    Biome.RIVER: "\033[36m",        # 青色
    Biome.TOWN: "\033[91m",         # 亮紅
}

_RESET = "\033[0m"


class Renderer:
    """將生態區地圖渲染為字串。"""

    def __init__(self, style: RenderStyle = RenderStyle.EMOJI, color: bool = True):
        self.style = style
        self.color = color

    def render(
        self,
        biome_map: List[List[Biome]],
        heightmap: Optional[List[List[float]]] = None,
    ) -> str:
        """渲染整張地圖。

        Args:
            biome_map: 2D 生態區陣列
            heightmap: 高度圖（等高線模式需要）

        Returns:
            渲染後的多行字串
        """
        if self.style == RenderStyle.CONTOUR and heightmap:
            return self._render_contour(heightmap, biome_map)

        char_map = {
            RenderStyle.ASCII: _ASCII_MAP,
            RenderStyle.EMOJI: _EMOJI_MAP,
            RenderStyle.BLOCK: _BLOCK_MAP,
            RenderStyle.CONTOUR: _ASCII_MAP,
        }[self.style]

        lines: List[str] = []
        for row in biome_map:
            line_parts: List[str] = []
            for biome in row:
                char = char_map.get(biome, "?")
                if self.color and self.style != RenderStyle.EMOJI:
                    color = _COLOR_MAP.get(biome, "")
                    line_parts.append(f"{color}{char}{_RESET}")
                else:
                    line_parts.append(char)
            lines.append("".join(line_parts))

        return "\n".join(lines)

    def _render_contour(
        self,
        heightmap: List[List[float]],
        biome_map: List[List[Biome]],
    ) -> str:
        """等高線渲染模式。"""
        map_height = len(heightmap)
        map_width = len(heightmap[0]) if map_height > 0 else 0
        contour_levels = [0.2, 0.35, 0.5, 0.65, 0.8]

        lines: List[str] = []
        for y in range(map_height):
            line_parts: List[str] = []
            for x in range(map_width):
                h = heightmap[y][x]
                is_contour = False

                for level in contour_levels:
                    # 檢查是否在等高線上（與鄰居跨越某個高度等級）
                    for dx, dy in [(1, 0), (0, 1)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < map_width and 0 <= ny < map_height:
                            nh = heightmap[ny][nx]
                            if (h < level) != (nh < level):
                                is_contour = True
                                break
                    if is_contour:
                        break

                if is_contour:
                    char = "·"
                    if self.color:
                        line_parts.append(f"\033[33m{char}{_RESET}")
                    else:
                        line_parts.append(char)
                else:
                    char = _ASCII_MAP.get(biome_map[y][x], " ")
                    if self.color:
                        color = _COLOR_MAP.get(biome_map[y][x], "")
                        line_parts.append(f"{color}{char}{_RESET}")
                    else:
                        line_parts.append(char)

            lines.append("".join(line_parts))

        return "\n".join(lines)

    def render_to_text(self, biome_map: List[List[Biome]]) -> str:
        """渲染為純文字（不含顏色碼），適合匯出檔案。"""
        old_color = self.color
        self.color = False
        result = self.render(biome_map)
        self.color = old_color
        return result
