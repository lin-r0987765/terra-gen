"""命令列介面。"""

from __future__ import annotations

import argparse
import random
import sys
import time

from .config import WorldConfig
from .renderer import RenderStyle
from .world import WorldGenerator


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="terra-gen",
        description="🏔️ Terra-Gen — 程序化地形生成器",
        epilog="範例: terra-gen --seed 42 --style emoji --rivers 3 --towns 2",
    )

    parser.add_argument(
        "--seed", "-s",
        type=int,
        default=None,
        help="隨機種子碼（預設隨機）",
    )
    parser.add_argument(
        "--width", "-W",
        type=int,
        default=80,
        help="地圖寬度（預設 80）",
    )
    parser.add_argument(
        "--height", "-H",
        type=int,
        default=35,
        help="地圖高度（預設 35）",
    )
    parser.add_argument(
        "--style",
        choices=["ascii", "emoji", "block", "contour"],
        default="emoji",
        help="渲染風格（預設 emoji）",
    )
    parser.add_argument(
        "--sea-level",
        type=float,
        default=0.35,
        help="海平面高度 0.0~1.0（預設 0.35）",
    )
    parser.add_argument(
        "--rivers",
        type=int,
        default=0,
        help="河流數量（預設 0）",
    )
    parser.add_argument(
        "--towns",
        type=int,
        default=0,
        help="聚落數量（預設 0）",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="停用 ANSI 顏色",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="顯示世界統計資料",
    )
    parser.add_argument(
        "--export",
        type=str,
        default=None,
        help="匯出到檔案（支援 .txt）",
    )
    parser.add_argument(
        "--octaves",
        type=int,
        default=6,
        help="Perlin 噪聲層數（預設 6）",
    )

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """主程式進入點。"""
    args = _parse_args(argv)

    seed = args.seed if args.seed is not None else random.randint(0, 999999)

    config = WorldConfig(
        width=args.width,
        height=args.height,
        seed=seed,
        sea_level=args.sea_level,
        octaves=args.octaves,
        num_rivers=args.rivers,
        num_towns=args.towns,
    )

    try:
        config.validate()
    except ValueError as e:
        print(f"❌ 設定錯誤：{e}", file=sys.stderr)
        sys.exit(1)

    style_map = {
        "ascii": RenderStyle.ASCII,
        "emoji": RenderStyle.EMOJI,
        "block": RenderStyle.BLOCK,
        "contour": RenderStyle.CONTOUR,
    }
    style = style_map[args.style]

    # 生成世界
    gen = WorldGenerator.from_config(config)

    start = time.time()
    world = gen.generate()
    elapsed = time.time() - start

    # 渲染
    use_color = not args.no_color
    output = world.render(style=style, color=use_color)

    # 標題
    print(f"\n🏔️  Terra-Gen | 種子: {seed} | "
          f"大小: {config.width}x{config.height} | "
          f"生成耗時: {elapsed:.2f}s")
    print("─" * min(config.width, 60))
    print(output)
    print("─" * min(config.width, 60))

    # 統計資料
    if args.stats:
        stats = world.stats()
        print("\n📊 世界統計：")
        for key, value in stats.items():
            if isinstance(value, dict):
                print(f"  {key}：")
                for k, v in value.items():
                    print(f"    {k}: {v}")
            else:
                print(f"  {key}：{value}")

    # 匯出
    if args.export:
        export_path = args.export
        if export_path.endswith(".txt"):
            text = world.render(style=style, color=False)
            with open(export_path, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"\n💾 已匯出到 {export_path}")
        else:
            print(f"⚠️  目前只支援 .txt 匯出格式", file=sys.stderr)

    print()


if __name__ == "__main__":
    main()
