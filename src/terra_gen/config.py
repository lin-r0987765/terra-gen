"""世界生成設定。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class WorldConfig:
    """世界生成的所有可調參數。"""

    # 地圖尺寸
    width: int = 80
    height: int = 40

    # 隨機種子
    seed: int = 0

    # 海平面高度 [0, 1]
    sea_level: float = 0.35

    # Perlin 噪聲參數
    octaves: int = 6
    persistence: float = 0.5
    lacunarity: float = 2.0
    noise_scale: float = 0.03

    # 濕度噪聲參數
    moisture_scale: float = 0.025
    moisture_octaves: int = 4

    # 河流
    num_rivers: int = 0
    river_min_length: int = 10

    # 聚落
    num_towns: int = 0
    town_min_distance: int = 10

    def validate(self) -> None:
        """驗證設定值的合理性。"""
        if self.width < 10 or self.height < 5:
            raise ValueError("地圖尺寸太小（最小 10x5）")
        if self.width > 500 or self.height > 200:
            raise ValueError("地圖尺寸太大（最大 500x200）")
        if not 0.0 <= self.sea_level <= 1.0:
            raise ValueError("海平面必須在 0.0 到 1.0 之間")
        if self.octaves < 1 or self.octaves > 10:
            raise ValueError("噪聲層數必須在 1 到 10 之間")
        if self.num_rivers < 0:
            raise ValueError("河流數量不能為負數")
        if self.num_towns < 0:
            raise ValueError("聚落數量不能為負數")
