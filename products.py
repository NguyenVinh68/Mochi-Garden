"""A 200-piece, single-theme Mochi Garden blindbox catalogue."""

RARITY_ORDER = ("common", "uncommon", "rare", "epic", "legendary")
RARITIES = {
    "common": {"label": "Mầm non", "color": "#94cbb4", "rank": 1},
    "uncommon": {"label": "Lá non", "color": "#8cc8ee", "rank": 2},
    "rare": {"label": "Nụ hoa", "color": "#b99bec", "rank": 3},
    "epic": {"label": "Hoa nở", "color": "#ff9bc3", "rank": 4},
    "legendary": {"label": "Tinh tú", "color": "#ffc95f", "rank": 5},
}

# Each friend has an individual silhouette used by its hand-drawn catalogue art.
_FRIENDS = [
    ("Momo mèo bông", "cat"), ("Pipi thỏ mây", "rabbit"),
    ("Bắp gấu trúc", "panda"), ("Mứt cáo đào", "fox"),
    ("Mây cừu non", "lamb"), ("Tép rái cá", "otter"),
    ("Nấm cú nâu", "owl"), ("Đậu chuột lang", "guinea"),
    ("Bơ hải cẩu", "seal"), ("Milo rồng con", "dragon"),
    ("Sữa chó corgi", "corgi"), ("Lulu nhím gai", "hedgehog"),
    ("Bông alpaca", "alpaca"), ("Kẹo gấu nâu", "bear"),
    ("Tí tôm hùm", "lobster"), ("Mận kỳ lân", "unicorn"),
    ("Sen ếch xanh", "frog"), ("Mơ sóc bay", "squirrel"),
    ("Kem chim cánh cụt", "penguin"), ("Cốm khủng long", "dino"),
]

_OUTFITS = [
    ("Áo len dâu", "strawberry"), ("Bộ đồ trà đào", "peach"),
    ("Cánh mây cầu vồng", "rainbow"), ("Khăn choàng đêm sao", "starlight"),
    ("Mũ nấm tí hon", "mushroom"), ("Tạp dề bánh quy", "cookie"),
    ("Vòng hoa cúc", "daisy"), ("Túi tim đường", "heart"),
    ("Áo choàng trăng non", "moon"), ("Ủng mưa kẹo", "rainboots"),
]

_RARITY_BY_INDEX = (
    # The rarer friends are deliberately scarcer across the 200-piece set.
    ["common"] * 140 + ["uncommon"] * 40 + ["rare"] * 14 + ["epic"] * 4 + ["legendary"] * 2
)


def make_default_products() -> list[dict[str, object]]:
    products: list[dict[str, object]] = []
    for index in range(200):
        friend_name, species = _FRIENDS[index // 10]
        outfit, outfit_key = _OUTFITS[index % 10]
        products.append({
            "id": f"garden-{index + 1:03d}",
            "name": f"{friend_name} · {outfit}",
            "series": "Khu vườn Mochi",
            "rarity": _RARITY_BY_INDEX[index],
            "description": f"{friend_name} đang khám phá khu vườn Mochi trong bộ sưu tập {outfit.lower()}.",
            # Legacy fields remain populated for older saves; new screens use the artwork.
            "icon": "mochi",
            "accent": outfit_key,
            "image_path": f"/static/products/garden-{index + 1:03d}.svg",
            "species": species,
            "friend_name": friend_name,
            "outfit": outfit,
            "outfit_key": outfit_key,
            "drop_weight": 50,
            "active": True,
            "sort_order": index + 1,
        })
    return products


DEFAULT_PRODUCTS = make_default_products()
# Desired starting shares; the actual chance display is calculated from product weights.
RARITY_CHANCES = {"common": 70, "uncommon": 20, "rare": 7, "epic": 2, "legendary": 1}
