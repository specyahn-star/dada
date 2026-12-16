"""New strain profiles for the December 15, 2026 menu refresh.

Sources: Dada & Friends wholesale menu (12/15/2026) for type and formats;
Green Analytics NY COAs in the Dada Drive for batch THC and terpene ranking;
Dada November 2026 photo shoot for photography. Lineage is the commonly
published cross for each cultivar name unless marked pending.
"""

ADDED_ON = "2026-12-15"
MENU_NOTE = ("Formats on Dada's December 15, 2026 wholesale menu. Retailer availability varies; "
             "this is not a live stock claim.")
LINEAGE_NOTE = ("Genetics shown are the cross commonly published for this cultivar name; "
                "grow-team confirmation of Dada's cut is pending.")
PENDING_NOTE = ("Lineage is not stated here until the grow team confirms it. Type, formats and "
                "batch data come from Dada's menu and the linked COA.")


def coa_thc(pct, batch, reported, sampled=None):
    when = f"reported {reported}" if not sampled else f"sampled {sampled}; reported {reported}"
    return {
        "thc": f"{pct} total THC",
        "thcNote": f"Green Analytics NY COA for batch {batch} ({when}). This is one tested batch, not a cultivar-wide range.",
    }


NO_COA = {
    "thc": "Batch-specific — see COA",
    "thcNote": "No batch COA was attributable when this profile was added. Check the current retailer menu or batch COA.",
}


def drive(file_id):
    return f"https://drive.google.com/file/d/{file_id}/view?usp=drive_link"


# Order = archive order within this refresh (top of the archive first).
NEW = [
    {
        "id": "trap-zilla", "name": "Trap Zilla", "collections": ["exotics"],
        "genetics": "Lineage pending grow-team confirmation", "type": "Indica-dominant hybrid",
        "description": "Trap Zilla is a heavyweight indica hybrid built for impact — dense, loud, and unapologetically gassy. The jar opens with sharp citrus peel and cracked black pepper over a thick, fuel-soaked funk, with a faint candied sweetness underneath. The smoke is heavy and coating, rolling diesel and earthy spice across the palate before a zesty, lingering finish. The high lands quickly behind the eyes and settles into a deep, full-body calm that holds its ground for hours. Trap Zilla is for seasoned smokers who want their flower big, gassy, and built like a monster.",
        "terpenes": ["Limonene", "B-Caryophyllene", "Myrcene"], "flavors": ["GAS", "FUNK", "CANDY"],
        "photo": "trap-zilla.jpg", "labReports": [drive("1tPL4XiJm8AyKHnJ41qqM-uS6SymqDjIl")],
        "commercial": {**coa_thc("30.04%", "DE35TZ1010", "October 12, 2026"), "packSizes": ["3.5 g flower"]},
        "archiveNote": PENDING_NOTE,
    },
    {
        "id": "motorbreath", "name": "Motorbreath", "collections": ["exotics"],
        "genetics": "Chem D x SFV OG Kush", "type": "Indica-dominant hybrid",
        "description": "Motorbreath is a fuel-drenched indica hybrid from the point where Chem and OG collide — pungent, oily, and loud from across the room. Its aroma hits like an open garage: diesel exhaust, sour lemon rind, and peppery spice wrapped in classic OG earth. The smoke is thick and resinous, laying down chemical gas and pine before a sharp citrus snap on the exhale. The high comes on heavy and euphoric, loosening the body while the mind drifts into an easy, unbothered calm. Motorbreath is for gas heads who measure flower by the fumes — raw, potent, and true to its name.",
        "terpenes": ["Limonene", "B-Caryophyllene", "Myrcene"], "flavors": ["GAS", "OG", "FUNK"],
        "photo": "motorbreath.jpg", "labReports": [drive("1dQGqFyni0cpSZ5pmqQQ_VROyE8atjgK6")],
        "commercial": {**coa_thc("24.26%", "DE35MB1125", "November 24, 2026"), "packSizes": ["3.5 g flower"]},
        "archiveNote": LINEAGE_NOTE,
    },
    {
        "id": "kalimotxo", "name": "Kalimotxo", "collections": ["exotics"],
        "genetics": "Lime Sickle x Zangria", "type": "Hybrid",
        "description": "Kalimotxo is a bright, playful hybrid named for the Basque bar classic of red wine poured over cola — tart, fizzy, and dangerously easy to like. The nose opens with lime candy and dark, wine-soaked berries, lifted by soft florals and a light peppery edge. The smoke is smooth and juicy, delivering sweet-sour fruit, a cola-like richness, and a clean citrus finish. The high is social and warm — an easy mood lift that keeps conversation flowing without weighing down the body. Kalimotxo is for long afternoons that turn into evenings — sweet, sharp, and made for good company.",
        "terpenes": ["Linalool", "B-Caryophyllene", "Limonene"], "flavors": ["FRUIT", "CANDY"],
        "photo": "kalimotxo.jpg", "labReports": [drive("1g4EaD1EcQW5QQE6Tmcg24r8HAmYWtvfz")],
        "commercial": {**coa_thc("20.04%", "DE35KM1125", "November 25, 2026"), "packSizes": ["3.5 g flower"]},
        "archiveNote": LINEAGE_NOTE,
    },
    {
        "id": "scotty-og", "name": "Scotty OG", "collections": ["exotics"],
        "genetics": "OG lineage — full cross pending grow-team confirmation", "type": "Indica-dominant hybrid",
        "description": "Scotty OG is a classic-leaning indica hybrid with the weight and polish of a true OG — earthy, sharp, and seriously strong. Its aroma pairs lemon zest and pine with a deep, musky kush base and a pinch of black pepper. The smoke is dense and smooth, coating the palate with earthy gas, citrus rind, and a woody, slightly sweet finish. The high settles in steadily — calming the mind first, then sinking into a heavy, full-body ease. Scotty OG is for OG loyalists who want old-school character at modern strength.",
        "terpenes": ["Limonene", "B-Caryophyllene", "Myrcene"], "flavors": ["OG", "GAS"],
        "photo": "scotty-og.jpg",
        "labReports": ["https://checkweedny.com/pdfs/1a4-metrc/1A4120300001A94000000976.pdf"],
        "commercial": {**coa_thc("32.03%", "DE35SOG1010", "October 12, 2026", sampled="October 6"), "packSizes": ["3.5 g flower"]},
        "archiveNote": PENDING_NOTE,
    },
    {
        "id": "sour-starburst", "name": "Sour Starburst", "collections": ["exotics"],
        "genetics": "Lineage pending grow-team confirmation", "type": "Sativa-dominant hybrid",
        "description": "Sour Starburst is a vivid, candy-coated sativa hybrid — juicy, tangy, and bursting with color. The aroma pops with sour lemon, tropical fruit chews, and a sweet floral perfume, grounded by a faint diesel tang. The smoke is bright and mouthwatering, unwrapping tart citrus candy and ripe fruit before a sugary, slightly sour finish. The high is upbeat and fast — lifting mood and focus with a buoyant, sociable energy that stays light in the body. Sour Starburst is for flavor chasers who like their day sweet, sour, and full of momentum.",
        "terpenes": ["Limonene", "Linalool", "Myrcene"], "flavors": ["CANDY", "FRUIT", "GAS"],
        "photo": "sour-starburst.jpg", "labReports": [drive("1tusSXJ-x67dR9VJOwRpFYfTpsKjAANFz")],
        "commercial": {**coa_thc("31.51%", "DE35SS0808", "August 17, 2026"), "packSizes": ["3.5 g flower"]},
        "archiveNote": PENDING_NOTE,
    },
    {
        "id": "durban-poison", "name": "Durban Poison", "collections": ["exotics"],
        "genetics": "South African landrace (Durban)", "type": "Sativa-dominant hybrid",
        "description": "Durban Poison is a legendary South African landrace — crisp, energizing, and unmistakably classic. Its aroma is bright and herbal, layering fresh pine, sweet anise, and citrus peel over a light earthy spice. The smoke is clean and zesty, with sweet licorice, green herbs, and a sharp, peppery finish. The high is clear and electric — sparking focus, creativity, and motion without clouding the head. Durban Poison is daytime cannabis in its most classic form — sharp, uplifting, and built to keep you moving.",
        "terpenes": ["Terpinolene", "B-Caryophyllene", "Linalool"], "flavors": ["FRUIT", "FUNK"],
        "photo": "durban-poison.jpg", "labReports": [drive("1AvgOpdziLYeuAwZoih5ERriBqzjMAnvc")],
        "commercial": {**coa_thc("21.83%", "DE35DP0808", "August 17, 2026"), "packSizes": ["3.5 g flower", "14 g pouch"]},
        "archiveNote": LINEAGE_NOTE,
    },
    {
        "id": "blue-zushi", "name": "Blue Zushi", "collections": ["exotics"],
        "genetics": "Zkittlez x Kush Mints", "type": "Indica-dominant hybrid",
        "description": "Blue Zushi is a polished, candy-forward indica hybrid — sweet, cool, and impossibly smooth. The nose blends blueberry candy and mixed berries with a crisp minty lift and soft lavender florals. The smoke is silky and refined, delivering sugary fruit, cool mint, and a gentle peppery finish that lingers. The high eases in with a calm, euphoric glow before settling into a relaxed, tingly body melt. Blue Zushi is for connoisseurs who want flavor and finesse in the same jar.",
        "terpenes": ["Linalool", "B-Caryophyllene", "Limonene"], "flavors": ["CANDY", "FRUIT"],
        "photo": "blue-zushi.jpg", "labReports": [drive("1dNGf99Bn6MMiIYSyR9CfPFegF_WMJA4e")],
        "commercial": {**coa_thc("23.26%", "DE35BZ0808", "August 17, 2026"), "packSizes": ["3.5 g flower"]},
        "archiveNote": LINEAGE_NOTE,
    },
    {
        "id": "deep-fried-oreoz", "name": "Deep Fried Oreoz", "collections": ["exotics"],
        "genetics": "Oreoz lineage — full cross pending grow-team confirmation", "type": "Indica-dominant hybrid",
        "description": "Deep Fried Oreoz is a rich, dessert-heavy indica hybrid — indulgent, funky, and boardwalk-sweet. Its aroma pairs chocolate cookie dough and vanilla cream with a savory, almost buttery funk and a warm peppery edge. The smoke is thick and decadent, rolling sweet batter and cocoa into an earthy, slightly gassy finish. The high melts in slowly — loosening the body and quieting the mind into a heavy, contented calm. Deep Fried Oreoz is for late nights and sweet cravings — dense, decadent, and built to unwind.",
        "terpenes": ["B-Caryophyllene", "Linalool", "Limonene"], "flavors": ["CREAM", "FUNK", "GAS"],
        "photo": "deep-fried-oreoz.jpg", "labReports": [drive("1nD9TPdEaBEm3zDQPQKU-ljvLE7q-2fPc")],
        "commercial": {**coa_thc("20.92%", "DE35DF0808", "August 17, 2026"), "packSizes": ["3.5 g flower"]},
        "archiveNote": PENDING_NOTE,
    },
    {
        "id": "blue-dream", "name": "Blue Dream", "collections": ["exotics"],
        "genetics": "Blueberry x Haze", "type": "Sativa-dominant hybrid",
        "description": "Blue Dream is a West Coast icon reimagined in New York — smooth, sweet, and endlessly easy to return to. The aroma is pure blueberry jam layered with fresh pine and a soft, earthy sweetness. The smoke is gentle and fruity, delivering ripe berries, light herbal spice, and a clean, sugary finish. The high is balanced and bright — a cheerful head lift that drifts into calm, easygoing relaxation. Blue Dream is the all-day classic for those who want reliable flavor without the heavy hand.",
        "terpenes": ["Myrcene", "A-Pinene", "B-Caryophyllene"], "flavors": ["FRUIT", "CANDY"],
        "photo": "blue-dream.jpg", "labReports": [drive("15qwTFU-F4TwkKztPKwSkf-TTj2KrxHK0")],
        "commercial": {**coa_thc("18.55%", "DE35BD0725", "July 31, 2026"), "packSizes": ["3.5 g flower", "7 g pouch", "14 g pouch"]},
        "archiveNote": LINEAGE_NOTE,
    },
    {
        "id": "tangie-haze", "name": "Tangie Haze", "collections": ["exotics"],
        "genetics": "Tangie x Haze", "type": "Sativa-dominant hybrid",
        "description": "Tangie Haze is a sun-bright sativa hybrid that pairs Tangie's famous orange zest with the soaring lift of classic Haze. The aroma bursts with fresh tangerine peel and sweet citrus candy over a backdrop of incense and spice. The smoke is crisp and juicy, delivering orange-soda sweetness, herbal Haze spice, and a clean, zesty finish. The high is cerebral and uplifting — bright, creative, and social, with plenty of energy for the day ahead. Tangie Haze is for citrus lovers who want their flower loud, sunny, and wide awake.",
        "terpenes": [], "flavors": ["FRUIT", "CANDY"],
        "photo": "tangie-haze.jpg", "labReports": [],
        "commercial": {**NO_COA, "packSizes": ["7 g pouch"]},
        "archiveNote": LINEAGE_NOTE + " Terpene results will be added from the batch COA.",
    },
    {
        "id": "sweets", "name": "Sweets", "collections": ["exotics"],
        "genetics": "Guava Gelato x Sour Diesel", "type": "Hybrid",
        "description": "Sweets is a juicy, candy-shop hybrid with a sour gas backbone — sugary up front and sharp on the finish. The aroma layers ripe guava, tropical fruit chews, and creamy gelato sweetness over a bright diesel snap. The smoke is smooth and flavorful, rolling sweet tropical candy into tangy citrus fuel. The high is happy and balanced — an easy mood lift that keeps the body loose and the mind light. Sweets is for anyone who never outgrew the candy aisle — playful, flavorful, and easy to love.",
        "terpenes": [], "flavors": ["CANDY", "FRUIT", "GAS"],
        "photo": "sweets.jpg", "labReports": [],
        "commercial": {**NO_COA, "packSizes": ["7 g pouch"]},
        "archiveNote": LINEAGE_NOTE + " Terpene results will be added from the batch COA.",
    },
    {
        "id": "gmo-x-icc", "name": "GMO x ICC", "collections": ["daily"],
        "genetics": "GMO x Ice Cream Cake", "type": "Indica-dominant hybrid",
        "description": "GMO x ICC is a savory-meets-sweet indica hybrid — funky, creamy, and deeply relaxing. The aroma leads with pungent garlic and earthy spice, softened by vanilla frosting and a sweet, doughy cream. The smoke is rich and full, balancing savory funk with cake-batter sweetness and a peppery, gassy finish. The high builds slowly into a heavy, tranquil body calm that quiets the noise of the day. GMO x ICC is everyday comfort with serious weight — bold, smooth, and built for winding down.",
        "terpenes": ["B-Caryophyllene", "Limonene", "Myrcene"], "flavors": ["FUNK", "CREAM", "GAS"],
        "photo": "gmo-x-icc.jpg", "labReports": [drive("1OB-y-EgThvHEMn3g-QcefcSP-IwYYQRj")],
        "commercial": {**coa_thc("20.99%", "DD14GMC1125", "November 24, 2026"), "packSizes": ["14 g pouch"]},
        "archiveNote": "Named on Dada's menu by its cross, GMO x Ice Cream Cake. " + LINEAGE_NOTE,
    },
]
