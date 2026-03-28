"""世界生成核心測試。"""

from terra_gen import WorldGenerator, WorldConfig, Biome


class TestWorldGenerator:
    """WorldGenerator 測試。"""

    def test_basic_generation(self):
        """基本生成應該成功。"""
        gen = WorldGenerator(width=30, height=20, seed=42)
        world = gen.generate()

        assert world.width == 30
        assert world.height == 20
        assert len(world.heightmap) == 20
        assert len(world.biome_map) == 20

    def test_with_rivers_and_towns(self):
        """帶河流和聚落的生成。"""
        gen = WorldGenerator(width=50, height=30, seed=42)
        world = gen.generate(sea_level=0.35, num_rivers=2, num_towns=2)

        # 生態區圖應包含多種類型
        biome_types = set()
        for row in world.biome_map:
            biome_types.update(row)
        assert len(biome_types) >= 3, "應至少有 3 種生態區"

    def test_deterministic(self):
        """相同設定應產生相同世界。"""
        gen1 = WorldGenerator(width=20, height=15, seed=99)
        gen2 = WorldGenerator(width=20, height=15, seed=99)
        w1 = gen1.generate()
        w2 = gen2.generate()

        assert w1.heightmap == w2.heightmap
        assert w1.biome_map == w2.biome_map

    def test_from_config(self):
        """從 WorldConfig 建立生成器。"""
        config = WorldConfig(width=25, height=15, seed=7, sea_level=0.4)
        gen = WorldGenerator.from_config(config)
        world = gen.generate()

        assert world.width == 25
        assert world.height == 15

    def test_get_biome_at(self):
        """座標查詢應正確。"""
        gen = WorldGenerator(width=20, height=15, seed=0)
        world = gen.generate()

        biome = world.get_biome_at(5, 5)
        assert isinstance(biome, Biome)

        # 超出範圍
        assert world.get_biome_at(-1, 0) is None
        assert world.get_biome_at(100, 0) is None

    def test_stats(self):
        """統計資料應包含必要欄位。"""
        gen = WorldGenerator(width=30, height=20, seed=42)
        world = gen.generate()
        stats = world.stats()

        assert "尺寸" in stats
        assert "種子" in stats
        assert "生態區分布" in stats


class TestWorldConfig:
    """WorldConfig 驗證測試。"""

    def test_valid_config(self):
        """合法設定不應拋出異常。"""
        config = WorldConfig(width=80, height=40, seed=0)
        config.validate()  # 不應拋出

    def test_invalid_size(self):
        """太小的尺寸應拋出異常。"""
        config = WorldConfig(width=3, height=2)
        try:
            config.validate()
            assert False, "應該拋出 ValueError"
        except ValueError:
            pass

    def test_invalid_sea_level(self):
        """超出範圍的海平面應拋出異常。"""
        config = WorldConfig(sea_level=1.5)
        try:
            config.validate()
            assert False, "應該拋出 ValueError"
        except ValueError:
            pass
