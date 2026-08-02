#!/usr/bin/env python3
"""One-time seed: attach the reviewed identifications to the original 61 photos."""
import json, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# filename stem -> (species_id, confidence, note)
IDS = {
 "B51E4DCA-3029-4005-B8AE-F1B1C434EDD0": ("common-ragweed", "medium", "Young plant on the gravel shoulder, fern-like dissected leaves, not yet in flower."),
 "20BA635E-7134-4880-B241-4F4E461B0A70": ("wild-lettuce", "low", "Sprawling pinnately-lobed rosette at the road edge; species uncertain without the flower stalk."),
 "C7614B3D-F262-4363-8646-9C1D99718338": ("gray-dogwood", "medium", "Opposite leaves with strongly arcuate veins and reddish stems."),
 "A6F8EA4E-89E4-4763-96CE-56DF176A52FF": ("broadleaf-plantain", "high", "Textbook rosette with heavy parallel veins; seed spike visible top right."),
 "39DEC7BB-15E3-4332-89D5-ED2752C1FF45": ("smooth-bedstraw", "medium", "Airy white panicle on wiry stems; plantain leaves in the foreground."),
 "0AB7B993-95BC-4127-B449-BD63184E5E92": ("jewelweed", "high", "Orange spotted horn-shaped flowers; Virginia creeper mixed in at lower left."),
 "8DB2F080-62AA-4F26-8F8F-AD2B6925DC18": ("hemp-nettle", "medium", "Whorled spiny flower clusters at the nodes, bristly square stems."),
 "BB9DBF26-9175-475B-8231-B124BC46D715": ("black-eyed-susan", "high", "In bloom with Queen Anne's lace behind."),
 "490916F9-123D-40BF-B039-88246B0629D6": ("red-clover", "high", "Flower heads gone over to brown — past prime for picking."),
 "273F14F7-F87A-40D8-90AD-D13E75FBD8B0": ("queen-annes-lace", "high", "Flat umbel with feathery bracts beneath; a second head curling into its 'bird's nest' seed stage above."),
 "66835454-277A-4490-8748-0D8B1F2453B7": ("queen-annes-lace", "high", "Same plant, second angle."),
 "0DA0F20F-3744-4067-AD12-84E5182A7171": ("aspen", "medium", "Rounded leaves with flattened stalks along an edge thicket."),
 "508D9348-31FB-4042-B49B-691C6EB3FC00": ("wild-rose", "medium", "Compound toothed leaflets on thorny reddish canes."),
 "8B2615E1-DA8B-483E-A21E-EC9FF8EC755B": ("bush-honeysuckle-invasive", "high", "Checked at full resolution: leaves are opposite, simple and untoothed — honeysuckle, NOT poison ivy."),
 "297F5D45-0DC0-4A61-B549-E28865B3F1A5": ("unknown", "low", "Woodland edge habitat shot; no single subject in focus."),
 "228945D4-D7CC-43A5-9F0B-0AEA4038E2A7": ("ash-sapling", "medium", "Opposite compound leaves; ferns and a mature trunk behind."),
 "2C52F783-C983-4872-8E8F-052AAFC88BC0": ("hay-scented-fern", "medium", "Lacy yellow-green fronds on the gravel bank."),
 "73630E21-F472-4D12-B9F6-5453F3C249E0": ("coltsfoot", "high", "Large colony of hoof-shaped leaves on disturbed gravel — scale visible against feet."),
 "0B8C2A95-836C-45BA-91A6-987138E1E3BC": ("rubus", "high", "Leaflets in 3s and 5s, sharply toothed — bramble patch."),
 "A9799703-7CC9-4B7C-A913-B08298BCB135": ("mountain-ash", "medium", "Many narrow sharply toothed leaflets; alternate arrangement rules out true ash."),
 "C4F814C3-C003-46EB-AE2E-EB72FFF09BCA": ("unknown", "low", "Mixed conifer stand — habitat context."),
 "CDC68EA0-53C5-4080-B382-DB94E87F912E": ("unknown", "low", "Small heart-leaved seedling on the forest floor; too young to name."),
 "759435CF-F8AE-48AF-A0AD-D3CE51FAE0C3": ("unknown", "low", "Sapling with alternate doubly-toothed ovate leaves — possibly hazel or a young birch. Needs catkins or nuts to confirm."),
 "1F99713B-7473-4397-8202-1209D0F1C621": ("unknown", "low", "Hardwood canopy looking up — habitat context."),
 "0A05CA61-3B64-4E0B-8144-22ABC6809EF4": ("red-belted-conk", "high", "Confirmed at full resolution: thick resinous red crust, black older zone, cream growing margin, on a bark-covered conifer log. An older weathered conk sits alongside it."),
 "E832BD2D-720D-42BA-97F6-9A624DD81B4C": ("polypore-weathered", "low", "Tiers of small weathered brackets on a mossy log, greened with algae."),
 "3E3D65BF-6FE6-44F6-A428-20B266D5C8A6": ("bolete-unknown", "low", "Orange-brown cap in leaf litter. Underside never photographed — unidentifiable, and therefore not food."),
 "762C97CA-88AB-4762-A23B-0A993DA436FC": ("wild-sarsaparilla", "high", "Perfect specimen: one stalk splitting into 3 branches of 5 leaflets, all in one flat plane."),
 "AB49E280-2DB2-4AB8-BC0B-234F01D2A4DA": ("vetch", "medium", "Checked at full resolution: pinnate entire leaflets with thin curling tendrils at the tips — pea family, almost certainly vetch."),
 "1444D5EC-F232-478F-9C6F-E4377B712395": ("pipsissewa", "medium", "Whorls of glossy leathery evergreen leaves on a mossy hummock in oak duff."),
 "05EF72B5-D8A9-4701-A197-973C55645ED6": ("christmas-fern", "high", "Once-pinnate leathery fronds; each leaflet showing the basal thumb."),
 "4314D62A-B2A1-420A-A750-371C57043C17": ("eastern-hemlock", "high", "Young hemlock — short flat needles in flat sprays."),
 "1D930DBE-AB51-4C9C-B253-11BB95C03D22": ("unknown", "low", "Narrow-leaved basal rosettes on the forest floor — likely aster or goldenrod seedlings."),
 "41CAB551-5358-4E17-B9ED-8AED87C57747": ("unknown", "low", "Grass and turf, no distinct subject."),
 "55A164F1-679D-48CE-9668-0030945CD2C3": ("sensitive-fern", "high", "Broad wavy-margined leaflets joined by a winged rachis — unmistakable."),
 "31D8EB51-13A8-4BB4-B4E5-A5AF644D482A": ("unknown", "low", "Mixed seedlings in leaf litter, including one trifoliate seedling — treat any unknown 'leaves of three' as poison ivy until proven otherwise."),
 "C1A97314-23DD-477D-AA42-1DA07024422E": ("unknown", "low", "Whorl of lance-shaped leaves — possibly Indian cucumber-root, possibly a young aster. Not confident enough to call."),
 "474804F5-80D2-4179-885F-624E0CA975D1": ("unknown", "low", "Opposite oval strongly-veined leaves on a low shrub — likely native bush-honeysuckle or a young dogwood."),
 "6914B2F8-7FEE-443C-BED8-94A3D3E6D90E": ("unknown", "low", "Mossy stone wall with grasses and a buttercup-like herb — habitat context."),
 "73688D1E-D254-4B48-805E-290D7D3274BA": ("bush-honeysuckle-invasive", "high", "Dense arching shrub, opposite untoothed leaves."),
 "D7A511FE-0113-494A-A638-A750DA9450DA": ("goldenrod", "high", "In tight bud, just before opening."),
 "6921566C-3E7A-4548-A238-37DD7D2E5EA2": ("unknown", "low", "Once-pinnate fern with coarsely toothed leaflets — sensitive or marsh fern. Not edible either way."),
 "F9865CB4-B49F-43BA-AE5B-08FEFFFA19B6": ("vetch", "high", "Single magenta pea flower with tendrilled pinnate leaves, scrambling through strawberry and bramble."),
 "E7D87E6B-62A0-4C7D-BBD3-6572F962EB5E": ("goldenrod", "high", "Full bloom — this is the harvest stage for tea."),
 "A138B2D7-2B53-42A0-AEA2-1413FE5FA3A5": ("smooth-bedstraw", "high", "Dense mat of whorled narrow leaves; red clover at lower right."),
 "DBDCE4B8-88A7-4AB0-9344-378D5D5947B1": ("st-johns-wort", "high", "In bloom — peak harvest window for infused oil."),
 "8D2A5EC5-2FB6-4D0A-9262-7A2CF73631EC": ("poison-ivy", "high", "CONFIRMED at full resolution: three leaflets, terminal leaflet on a long stalk, side leaflets lobed on the outer edge only, alternate on a woody stem. Note where this is — sunny field edge."),
 "E944510C-3550-4D68-B1A3-16814D258E61": ("lupine", "high", "Post-bloom with seed pods on the spikes."),
 "720277C5-0D59-4FCA-8F0E-D7C5B5EECB40": ("dogbane", "low", "Opposite entire lance-shaped leaves. Break a stem to check for milky sap — that would confirm dogbane over a young dogwood."),
 "28FBE830-6E4D-49EB-81D7-DC220C6E55D6": ("aspen", "medium", "Round wavy-toothed leaves of a sucker patch; pinnate leaves of another plant lower left."),
 "3AFBBB7F-9990-414E-8233-94BA010F8E5A": ("wild-sarsaparilla", "medium", "Five toothed leaflets on a single herbaceous stalk."),
 "B3ABD16D-7AA7-4299-A1FA-7E8AD773C840": ("self-heal", "high", "Classic tiered violet flower head in mown grass."),
 "D3B25071-CAE2-4CFB-8573-884D28C31A1D": ("unknown", "low", "Glossy alternate rounded leaves on reddish stems — young cherry or aspen. An orange fungus is visible top-left."),
 "95F8CFDB-74F4-4892-9586-3AACEA8FD412": ("bush-honeysuckle-invasive", "high", "In fruit — paired red berries on shared stalks confirm it. Do not eat these."),
 "3F0BE227-83A1-4A16-8B12-1EC3C52399F4": ("unknown", "low", "Alternate ovate finely-toothed leaves with a long tapering tip — likely balsam poplar, possibly a cherry."),
 "B2E0F03E-3C3C-4240-9D48-6DF5857DDE72": ("daisy-fleabane", "medium", "Scattered through roadside grass."),
 "3E34F448-A9CA-4646-97D2-1DC9F23899BF": ("willowherb", "medium", "Small pink 4-petaled flowers with the long thin seed capsules below them."),
 "6B26E572-F0B6-4196-9143-6C140C5627EA": ("virginia-creeper", "high", "Five palmate leaflets — the plant to compare against poison ivy."),
 "5E9EFA71-6B8C-48A8-9F1D-DE7EA118B4BE": ("buttercup", "medium", "Dense mat of deeply cut palmate leaves; no flowers open in frame."),
 "1673DE38-1B74-4A66-8387-8B03264A0980": ("dandelion", "high", "Basal rosette with backward-pointing teeth; self-heal flowering behind."),
 "05D7477B-0826-448B-A319-A52718F326DE": ("white-clover", "medium", "Mixed roadside turf — white clover with feathery yarrow foliage woven through it."),
}

exif = {e["file"]: e for e in json.load(open(ROOT / "data" / "exif.json"))}
obs = []
for stem, (sid, conf, note) in IDS.items():
    fn = stem + ".jpg"
    e = exif.get(fn, {})
    obs.append({
        "id": stem,
        "file": fn,
        "species_id": sid,
        "confidence": conf,
        "note": note,
        "taken": e.get("taken", ""),
        "lat": e.get("lat", ""),
        "lon": e.get("lon", ""),
        "batch": "2026-08-01 Orono walk",
    })
obs.sort(key=lambda o: o["taken"])
json.dump(obs, open(ROOT / "data" / "observations.json", "w"), indent=1)
print(f"wrote {len(obs)} observations")
