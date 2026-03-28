"""Perlin 噪聲模組測試。"""

from terra_gen.noise import PerlinNoise, generate_heightmap


class TestPerlinNoise:
    """PerlinNoise 類別測試。"""

    def test_deterministic_with_same_seed(self):
        """相同種子應產生相同結果。"""
        n1 = PerlinNoise(seed=42)
        n2 = PerlinNoise(seed=42)
        assert n1.noise2d(1.5, 2.3) == n2.noise2d(1.5, 2.3)

    def test_different_seeds_differ(self):
        """不同種子應產生不同結果。"""
        n1 = PerlinNoise(seed=1)
        n2 = PerlinNoise(seed=2)
        assert n1.noise2d(1.5, 2.3) != n2.noise2d(1.5, 2.3)

    def test_output_range(self):
        """噪聲值應在合理範圍內。"""
        noise = PerlinNoise(seed=0)
        for x in range(20):
            for y in range(20):
                val = noise.noise2d(x * 0.1, y * 0.1)
                assert -2.0 <= val <= 2.0, f"噪聲值超出範圍: {val}"

    def test_fractal_output(self):
        """分形噪聲應能正常運作。"""
        noise = PerlinNoise(seed=0)
        val = noise.fractal(5.0, 5.0, octaves=4)
        assert isinstance(val, float)
        assert -1.5 <= val <= 1.5


class TestGenerateHeightmap:
    """generate_heightmap 函式測試。"""

    def test_correct_dimensions(self):
        """高度圖尺寸應正確。"""
        hm = generate_heightmap(30, 20, seed=0)
        assert len(hm) == 20
        assert all(len(row) == 30 for row in hm)

    def test_values_in_range(self):
        """所有值應在 [0, 1] 範圍內。"""
        hm = generate_heightmap(20, 15, seed=42)
        for row in hm:
            for val in row:
                assert 0.0 <= val <= 1.0, f"值超出範圍: {val}"

    def test_deterministic(self):
        """相同參數應產生相同結果。"""
        hm1 = generate_heightmap(15, 10, seed=123)
        hm2 = generate_heightmap(15, 10, seed=123)
        assert hm1 == hm2
