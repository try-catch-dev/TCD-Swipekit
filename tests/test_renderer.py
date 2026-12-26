"""Integration smoke test for Playwright + Jinja2 SlideRenderer."""

from pathlib import Path

from PIL import Image

from tcd_swipekit.models import (
    AspectRatio,
    BadgeStyle,
    CoverConfig,
    CoverMode,
    DeckSpec,
    Language,
    OutroAction,
    OutroConfig,
    SlideBadge,
    SlideItem,
    WatermarkPosition,
)
from tcd_swipekit.renderer import SlideRenderer
from tcd_swipekit.themes.loader import load_theme


def test_render_deck_creates_valid_pngs_and_extras(tmp_path: Path):
    # Create synthetic local screenshot so test runs offline
    shot = tmp_path / "sample_ui.png"
    Image.new("RGB", (900, 560), (24, 38, 64)).save(shot)

    theme = load_theme(
        "cyber-indigo",
        overrides={
            "watermark": "@trycatchdev",
            "watermark_position": WatermarkPosition.BOTTOM_RIGHT,
        },
    )
    deck = DeckSpec(
        topic="Useful Dev Tools",
        language=Language.EN,
        aspect_ratio=AspectRatio.PORTRAIT_3_4,
        theme=theme,
        cover=CoverConfig(
            mode=CoverMode.GRADIENT,
            badge_icon="globe",
            badge_text="USEFUL WEBSITES · PART 1",
            title_lines=["2 Websites", "*worth saving*", "right now."],
            subtitle="#1 is **Sample Tool** — fast visual builder.",
            cta_text="Swipe to see them →",
        ),
        outro=OutroConfig(
            enabled=True,
            badge_text="DONE · WANT PART 2?",
            title_lines=["Save this post", "*& follow*", "for more tools."],
            actions=[
                OutroAction(icon="bookmark", label="Save post", sublabel="Keep for later"),
                OutroAction(icon="follow", label="Follow @trycatchdev", accent=True),
            ],
        ),
        items=[
            SlideItem(
                source="website",
                eyebrow="example.dev",
                title="Sample Tool",
                description="Fast visual tool right inside your browser.",
                screenshot_path=str(shot),
                url="https://example.dev",
                badges=[
                    SlideBadge(text="Free", style=BadgeStyle.ACCENT),
                    SlideBadge(text="Web App", style=BadgeStyle.GLASS),
                ],
                command_or_url="https://example.dev",
                footnote="OPEN SOURCE · NO LOGIN",
                footnote_accent=True,
            )
        ],
    )

    out_dir = tmp_path / "rendered"
    paths = SlideRenderer().render_deck(deck, output_dir=out_dir)

    assert len(paths) == 3
    assert (out_dir / "01_cover.png").is_file()
    assert (out_dir / "03_closing_cta.png").is_file()
    assert (out_dir / "caption.md").is_file()
    assert (out_dir / "deck.yaml").is_file()
    assert (out_dir / "preview.html").is_file()

    for png in paths:
        with Image.open(png) as img:
            assert img.size == (1180, 1572)


def test_render_cobalt_studio_deck_with_avatars(tmp_path: Path):
    from tcd_swipekit.copywriter import populate_cover_defaults

    avatar = tmp_path / "org_avatar.png"
    Image.new("RGB", (128, 128), (37, 99, 235)).save(avatar)
    shot = tmp_path / "repo_shot.png"
    Image.new("RGB", (900, 560), (242, 244, 247)).save(shot)

    theme = load_theme("cobalt-studio", overrides={"watermark": "TRIWCK.COM"})
    deck = DeckSpec(
        topic="Trending Open Source Tools",
        language=Language.ID,
        part=2,
        theme=theme,
        cover=CoverConfig(mode=CoverMode.STUDIO, badge_icon="github"),
        items=[
            SlideItem(
                source="github",
                eyebrow="acme /",
                title="cool-tool",
                description="Tool open-source super cepat buat workflow harian.",
                screenshot_path=str(shot),
                badges=[SlideBadge(text="★ 12,400", style=BadgeStyle.GLASS)],
                command_or_url="$ git clone https://github.com/acme/cool-tool",
                extra={"avatar_path": str(avatar)},
            ),
            SlideItem(
                source="github",
                eyebrow="dev /",
                title="second-tool",
                description="Alternatif ringan untuk otomasi task.",
            ),
        ],
    )
    deck = populate_cover_defaults(deck, source_kind="github")
    assert deck.cover.badge_text == "Part 2"
    assert deck.cover.title_lines == ["2 tools trending di", "*GitHub*"]

    renderer = SlideRenderer()
    cover_html = renderer.build_cover_html(
        deck.cover,
        deck.theme,
        1180,
        1572,
        part=deck.part,
        items=deck.items,
    )
    assert "studio-constellation" in cover_html
    assert "studio-dark-pill" in cover_html
    assert "studio-part-badge" in cover_html
    assert "Part 2" in cover_html
    assert "TRIWCK.COM" in cover_html

    slide_html = renderer.build_item_html(
        deck.items[0],
        index=1,
        theme=deck.theme,
        width=1180,
        height=1572,
        total_items=len(deck.items),
        all_items=deck.items,
        hub_icon="github",
        total_slides=3,
        current_slide_pos=2,
    )
    assert "hs-constellation" in slide_html
    assert "hs-hub-node" in slide_html
    assert "hs-active-node" in slide_html
    assert "su-active-beam" in slide_html
    assert "hs-tool-pill" in slide_html
    assert "hs-repo-pill" in slide_html
    assert "studio-seg-bar" in slide_html
    assert "studio-page-dots" in slide_html

    out_dir = tmp_path / "studio_rendered"
    paths = renderer.render_deck(deck, output_dir=out_dir)
    assert len(paths) == 3
    with Image.open(paths[0]) as cover_img:
        assert cover_img.size == (1180, 1572)
