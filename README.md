# 🏔️ Terra-Gen — 程序化地形生成器

> 在終端機中創造壯麗的地形世界。使用 Perlin 噪聲、侵蝕模擬與生態系統演算法，生成獨一無二的 ASCII/Unicode 地圖。

```
    ⛰️⛰️🌲🌲🌲🌾🌾🌾🌊🌊🌊🌊🏖️🌾🌲🌲⛰️⛰️
   ⛰️🌲🌲🌾🌾🌾🌾🌊🌊🌊🌊🌊🌊🌾🌾🌲🌲⛰️
  🌲🌲🌾🌾🏘️🌾🌾🌾🌊🌊🌊🌊🌾🌾🌾🌾🌲🌲
 🌲🌾🌾🌾🌾🌾🏖️🌊🌊🌊🌊🌊🌊🏖️🌾🌾🌾🌲
  🌾🌾🌾🌾🌾🌊🌊🌊🌊🌊🌊🌊🌊🌊🌾🌾🌾
   🌾🌾🏘️🌾🌊🌊🌊🌊🌊🌊🌊🌊🌊🌾🌾🌲
    🌲🌾🌾🌾🌾🌊🌊🌊🌊🌊🌊🌾🌾🌾🌲🌲
     🌲🌲🌾🌾🌾🌾🌾🌊🌊🌾🌾🌾🌾🌲⛰️
      ⛰️🌲🌲🌲🌾🌾🌾🌾🌾🌾🌲🌲⛰️⛰️
```

## ✨ 特色功能

- **🗺️ Perlin 噪聲地形** — 使用多層 Perlin 噪聲生成自然地形高度圖
- **🌍 生態系統模擬** — 根據海拔、濕度自動分配生態區（海洋、沙灘、草原、森林、雪山）
- **🏘️ 聚落生成** — 智能放置城鎮，考慮水源距離、地形平坦度
- **🌊 河流系統** — 從高處往低處模擬水流，形成自然河流
- **🎨 多種渲染模式** — ASCII、Unicode Emoji、方塊字元、等高線模式
- **💾 匯出功能** — 匯出為 PNG 圖片或純文字檔案
- **🎲 種子系統** — 使用種子碼重現相同的地形世界
- **📐 可自訂參數** — 地圖大小、海平面、山脈高度、森林密度等全部可調

## 📦 安裝

```bash
# 從 PyPI 安裝
pip install terra-gen

# 或從原始碼安裝
git clone https://github.com/lin-r0987765/terra-gen.git
cd terra-gen
pip install -e .
```

### 系統需求

- Python 3.9+
- 支援 Unicode 的終端機（建議使用 iTerm2、Windows Terminal 或 Kitty）

## 🚀 快速開始

### 命令列使用

```bash
# 生成一張隨機地形
terra-gen

# 指定種子碼
terra-gen --seed 42

# 自訂大小（寬x高）
terra-gen --width 120 --height 40

# 使用 ASCII 模式（不需要 Unicode 支援）
terra-gen --style ascii

# 使用方塊模式（最佳視覺效果）
terra-gen --style block

# 使用等高線模式
terra-gen --style contour

# 調整海平面（0.0 到 1.0，越高水越多）
terra-gen --sea-level 0.4

# 啟用河流生成
terra-gen --rivers 5

# 啟用聚落生成
terra-gen --towns 3

# 匯出為 PNG
terra-gen --export terrain.png

# 匯出為文字檔
terra-gen --export terrain.txt
```

### 作為 Python 函式庫使用

```python
from terra_gen import WorldGenerator, RenderStyle

# 建立生成器
gen = WorldGenerator(width=80, height=40, seed=42)

# 生成世界
world = gen.generate(
    sea_level=0.35,
    num_rivers=3,
    num_towns=2,
)

# 渲染到終端
print(world.render(style=RenderStyle.EMOJI))

# 取得高度資料
heightmap = world.heightmap  # 2D numpy-like 陣列

# 取得生態區資料
biomes = world.biome_map  # 2D 陣列，每格是 Biome 枚舉
```

## 🎨 渲染模式展示

### Emoji 模式 (`--style emoji`)
```
🌊🌊🌊🏖️🌾🌲🌲⛰️🏔️
🌊🌊🏖️🌾🌾🌲🌲⛰️⛰️
🌊🏖️🌾🌾🌲🌲⛰️⛰️🏔️
🏖️🌾🌾🌲🌲⛰️⛰️🏔️❄️
```

### ASCII 模式 (`--style ascii`)
```
~~~..,,^^MM
~~..,^^MMM
~.,,^^MMMM
.,,^^MMMMM
```

### 方塊模式 (`--style block`)
```
░░░░▒▒▓▓██
░░░▒▒▓▓███
░░▒▒▓▓████
░▒▒▓▓█████
```

### 等高線模式 (`--style contour`)
```
─────╲    ╱──
      ╲  ╱
  ───╲ ╲╱ ╱──
      ╲  ╱
       ╲╱
```

## ⚙️ 進階設定

```python
from terra_gen import WorldGenerator, WorldConfig

config = WorldConfig(
    width=200,
    height=60,
    seed=12345,
    sea_level=0.35,
    octaves=6,           # Perlin 噪聲層數（越多越細緻）
    persistence=0.5,     # 高頻噪聲影響力
    lacunarity=2.0,      # 頻率倍增因子
    elevation_scale=1.0, # 高度縮放
    moisture_scale=1.0,  # 濕度縮放
    num_rivers=5,
    num_towns=4,
    river_min_length=15, # 河流最短長度
    town_min_distance=10,# 聚落最小間距
)

gen = WorldGenerator.from_config(config)
world = gen.generate()
```

## 🏗️ 專案結構

```
terra-gen/
├── src/
│   └── terra_gen/
│       ├── __init__.py       # 公開 API
│       ├── noise.py          # Perlin 噪聲實作
│       ├── world.py          # 世界生成核心
│       ├── biome.py          # 生態區分類邏輯
│       ├── river.py          # 河流模擬
│       ├── settlement.py     # 聚落放置演算法
│       ├── renderer.py       # 多模式渲染引擎
│       ├── config.py         # 設定與參數
│       └── cli.py            # 命令列介面
├── tests/
│   ├── test_noise.py
│   ├── test_world.py
│   └── test_renderer.py
├── examples/
│   └── gallery.py            # 範例地圖集
├── pyproject.toml
├── LICENSE
└── README.md
```

## 🗺️ 路線圖

- [ ] **v0.2** — 洞穴系統生成（地下層）
- [ ] **v0.3** — 氣候模擬（季風、溫度帶）
- [ ] **v0.4** — 道路與貿易路線生成
- [ ] **v0.5** — 互動式 TUI 瀏覽器（用方向鍵捲動地圖）
- [ ] **v0.6** — 歷史模擬（文明興衰）
- [ ] **v0.7** — 3D 高度圖渲染（等角投影）
- [ ] **v1.0** — 完整的世界建構工具箱

## 🤝 貢獻

歡迎提交 Issue 與 Pull Request！請參考以下方向：

1. 新的生態區類型
2. 更多渲染風格
3. 效能優化
4. 新的地形特徵（火山、峽谷、群島）

## 📜 授權

MIT License — 詳見 [LICENSE](LICENSE)
