#!/usr/bin/env python3
"""範例地圖集 — 展示 Terra-Gen 的各種風格與設定。"""

from terra_gen import WorldGenerator, RenderStyle


def main():
    seeds = [42, 1337, 8888]
    styles = [
        ("ASCII 模式", RenderStyle.ASCII),
        ("Emoji 模式", RenderStyle.EMOJI),
        ("方塊模式", RenderStyle.BLOCK),
    ]

    for seed in seeds:
        gen = WorldGenerator(width=60, height=20, seed=seed)
        world = gen.generate(sea_level=0.35, num_rivers=3, num_towns=2)

        for name, style in styles:
            print(f"\n{'='*60}")
            print(f"🌍 種子: {seed} | 風格: {name}")
            print(f"{'='*60}")
            print(world.render(style=style, color=True))

        stats = world.stats()
        print(f"\n📊 種子 {seed} 統計：")
        for key, value in stats.items():
            if isinstance(value, dict):
                print(f"  {key}：")
                for k, v in value.items():
                    print(f"    {k}: {v}")
            else:
                print(f"  {key}：{value}")


if __name__ == "__main__":
    main()
