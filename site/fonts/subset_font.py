"""Build a local, variable WOFF2 from the upstream upright font."""
from hashlib import sha256
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools import subset

source = Path("Montserrat[wght].ttf")
assert sha256(source.read_bytes()).hexdigest() == "0f7b311b2f3279e4eef9b2f968bcdbab6e28f4daeb1f049f4f278a902bcd82f7"
assert sha256(Path("OFL.txt").read_bytes()).hexdigest() in (
    "8b7141c03fa4f8d44e6345d5d4931709290f0f67875e452e95ac1fd3a027802e",
    "fa036c290600f85c9c7747dbd2bd3ac26d28de0ac0582ff9320c53161765e19b",  # trailing spaces removed
)
font = TTFont(source, recalcTimestamp=False)
ranges = [
    (0x0020, 0x017f), (0x0300, 0x036f), (0x0400, 0x045f),
    (0x0490, 0x0491), (0x2000, 0x206f), (0x20a0, 0x20cf),
    (0x2100, 0x214f), (0x2190, 0x21ff), (0x2200, 0x22ff)
]
requested = {code for start, stop in ranges for code in range(start, stop + 1)}
requested.update(map(ord, "ẞΩμϕφΔπλΣαβγρ∞Ω■□•"))
options = subset.Options()
options.hinting = False
options.name_IDs = ["*"]
options.name_languages = ["*"]
options.name_legacy = True
subsetter = subset.Subsetter(options=options)
subsetter.populate(unicodes=requested)
subsetter.subset(font)
font.flavor = "woff2"
path = Path("montserrat.woff2")
font.save(path)
result = TTFont(path, checkChecksums=2)
cmap = result.getBestCmap()
letters = set(range(0x20, 0x7f)) | set(range(0x410, 0x450)) | set(map(ord, "ЁёÄÖÜäöüß"))
assert not letters.difference(cmap)
assert [(a.axisTag, a.minValue, a.maxValue) for a in result["fvar"].axes] == [("wght", 100, 900)]
for index in (0, 13, 14):
    assert result["name"].getDebugName(index) == TTFont(source)["name"].getDebugName(index)
print(path.name, path.stat().st_size, sha256(path.read_bytes()).hexdigest(), len(cmap), "codepoints")
print("Fallback required for", ''.join(c for c in "ΩΩКлючμµΩ°₽№±×Ø∅⌀²³…↗→↓↑←ẞ–—" if ord(c) not in cmap))
