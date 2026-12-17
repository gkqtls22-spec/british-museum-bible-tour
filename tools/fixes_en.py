#!/usr/bin/env python3
"""영어 버전(langs.en) 내용 정정.

한국어 정정(fixes_ko.py, Antigravity 검토 결과)과 같은 내용을 영어 본문에 반영하고,
영어 페이지에만 있던 오류(남아 있던 한국어 문구, Philip 동전 연대 등)를 고칩니다.

사용법: python3 tools/fixes_en.py data/tour.js
"""
import json
import sys

from fixlib import load_tour, save_tour, finder, sub, set_text, drop_blocks, number_verses

path = sys.argv[1] if len(sys.argv) > 1 else "data/tour.js"
tour = load_tour(path)
art = finder(tour, "en")

# ---------------------------------------------------------------- ISRAEL
a = art("israel", "4e03611d47")  # Copper Bull ME 116740
set_text(
    a,
    "It is believed to have been excavated from among the city tombs",
    "This copper bull was excavated at Tell al-'Ubaid near Ur in southern Mesopotamia, from the temple of the "
    "Sumerian goddess Ninhursag (c. 2600 BC). It does not come from an Israelite site, but it helps us understand "
    "how widespread bull imagery was across the ancient Near East at the time of the golden calf (Exodus 32). "
    "See also 'Silver Calf'.",
)

a = art("israel", "4640fd1fd8")  # Hezekiah Jar Handles
sub(a, "such as Socoh, Ziph, Hebron, and Emmaus.",
    "Socoh, Ziph, Hebron and MMST (Mamshit) – the four main administrative centres of the kingdom of Judah.")

a = art("israel", "e394dd500b")  # Lachish Letters
sub(a, "sent by an Israeli military commander stationed at Lachish",
    "sent by a Judahite military commander stationed at Lachish")

a = art("israel", "30a36396a0")  # Amarna Letters EA 29831
set_text(
    a,
    "The Amarna Letters provide important historical evidence",
    "The tablet on display, EA 29831, is a cuneiform letter in which Abdi-Tirshi, king of Hazor in northern Canaan, "
    "pledges loyalty to the Egyptian Pharaoh. The Amarna Letters as a whole – sent by Canaanite city-states to Egypt "
    "in the 14th century BC – are an important source for understanding the political situation in Canaan.",
)
set_text(
    a,
    "First, these letters mention Jerusalem",
    "First, Amarna letters such as those of Abdi-Heba, king of Jerusalem, mention Jerusalem (called 'Urusalim'), "
    "showing that Jerusalem was already a significant city-state in this period.",
)
set_text(
    a,
    "Second, the letters contain detailed urgent requests",
    "Second, the letters contain urgent requests for help sent by Canaanite rulers to Pharaoh against a roaming, "
    "raiding group called the 'Habiru' (or 'Apiru'). Scholars generally understand the Habiru as a social class of "
    "displaced people; some have linked them with the early Hebrews, but this remains debated.",
)
set_text(
    a,
    "This perfectly aligns with the biblical account",
    "These letters give helpful archaeological background to the political turmoil and tension among the "
    "Canaanite city-states around the time of the conquest described in the book of Joshua (see Joshua 10).",
)

# ---------------------------------------------------------------- EGYPT
a = art("egypt", "5a0b77022e")  # Apis Bull
sub(a, "The Apis bull was considered a living manifestation of the god Osiris,",
    "The Apis bull was originally regarded as the living manifestation of Ptah, the creator god of Memphis, and was "
    "later linked with Osiris (Osiris-Apis, or Serapis);")

a = art("egypt", "233d024bfa")  # Ramses II -> EA 19
a["loc"]["number"] = "EA 19"
sub(a, "Number: EA 79", "Number: EA 19")
sub(a, "many scholars believe it was Ramses II.",
    "many scholars who hold to a late date for the Exodus (13th century BC) believe it was Ramses II "
    "(those who hold to an early date suggest an 18th-dynasty king such as Amenhotep II).")

a = art("egypt", "2c6573f97a")  # Hathor / Hatshepsut
set_text(
    a,
    "Hatshepsut initially married her half-brother Thutmose II",
    "Hatshepsut married her half-brother Thutmose II. After his death she became regent for the young Thutmose III "
    "(her stepson and nephew), and later took the throne herself, ruling as Pharaoh alongside him.",
)

a = art("egypt", "432fe6e6b4")  # Papyrus Column
sub(a, "The mention of 'Israel' on the Merneptah Stele, being the oldest non-biblical reference, adds to this artefact's historical significance.",
    "Like the mention of 'Israel' on the Merneptah Stele (kept in the Egyptian Museum in Cairo), ancient Egyptian "
    "objects provide valuable archaeological background for the history of biblical times.")

# ---------------------------------------------------------------- ASSYRIA
a = art("assyria", "d92ba7ad75")  # Lion Hunt
a["loc"]["number"] = "WA 124855-7, 124874-7"
sub(a, "Number: WA 124874-7", "Number: WA 124855-7, 124874-7")

a = art("assyria", "27c11d16c1")  # Sargon II and Sennacherib
a["loc"]["number"] = "ME 118822"
sub(a, "Number: ME 18822", "Number: ME 118822")

a = art("assyria", "196fcab000")  # Burnt Nineveh Reliefs
set_text(
    a,
    "The text speaks of how the LORD's breath will set Assyria ablaze",
    "This relief ('City Attack – Alammu') shows Sennacherib's siege of the town of Alammu. When Nineveh fell to the "
    "Babylonians and Medes in 612 BC the palace burned, and the scorch marks from that fire can still be seen on the "
    "stone. It brings home the prophets' words that Assyria and Nineveh would be destroyed by fire.",
)

# 영어 페이지에 한국어로 남아 있던 성경 구절 → 영어(NIV, 다른 영어 페이지와 같은 번역)
set_text(a, "여호와의 목소리에", "31 The voice of the LORD will shatter Assyria; with his rod he will strike them down.", bold=True)
set_text(a, "여호와께서 예정하신 몽둥이를",
         "32 Every stroke the LORD lays on them with his punishing club will be to the music of timbrels and harps, "
         "as he fights them in battle with the blows of his arm.", bold=True)
set_text(a, "도벳은 이미 세워졌고",
         "33 Topheth has long been prepared; it has been made ready for the king. Its fire pit has been made deep and "
         "wide, with an abundance of fire and wood; the breath of the LORD, like a stream of burning sulfur, sets it "
         "ablaze.", bold=True)

# ---------------------------------------------------------------- BABYLON
a = art("babylon", "ea3a422aaa")  # Nabonidus Chronicle
set_text(
    a,
    "This is one of the four cuneiform tablets of the important Nabonidus Chronicle",
    "The Nabonidus Chronicle (BM 35382) is a cuneiform chronicle recording the reign of Nabonidus, the last king of "
    "Babylon, and the capture of Babylon by Cyrus of Persia. It does not mention the destruction of Jerusalem or the "
    "return after 70 years, but it pins down the historical moment of Babylon's fall and Cyrus's rise that the Bible "
    "prophesied.",
)
sub(a, "Although this tablet is unfortunately damaged and cannot tell us the year when Cyrus conquered Babylon, it remarkably provides the exact date and month.",
    "Although part of the tablet is damaged, it records the regnal year – 'the 17th year' of Nabonidus (539 BC) – as "
    "well as the exact month and day (16 Tashritu).")

a = art("babylon", "60ab4ecdb1")  # Babylonian Chronicle
sub(a, "He appointed a king of his own choice (Zedekiah) there,",
    "He appointed a king of his own choice there (Zedekiah, according to 2 Kings 24:17),")

a = art("babylon", "86772df2f2")  # Gilgamesh K 3375
sub(a, "The Epic of Gilgamesh contains a story similar to the biblical account of Noah's flood (Genesis 6-9), making it an important historical source.",
    "The tablet on display (K 3375) is a 7th-century BC Akkadian copy from the library of the Neo-Assyrian king "
    "Ashurbanipal at Nineveh. It contains a story similar to the biblical account of Noah's flood (Genesis 6-9), "
    "making it an important source for comparison.")

a = art("babylon", "0122bd8d9a")  # Atrahasis — 한국어로 남아 있던 구절
set_text(a, "(창세기 8:21-22)", "(Genesis 8:21-22)", bold=True)
set_text(a, "여호와께서 그 향기를 받으시고",
         "21 The LORD smelled the pleasing aroma and said in his heart: \u201cNever again will I curse the ground because "
         "of humans, even though every inclination of the human heart is evil from childhood. And never again will I "
         "destroy all living creatures, as I have done.", bold=True)
set_text(a, "땅이 있을 동안에는",
         "22 \u201cAs long as the earth endures, seedtime and harvest, cold and heat, summer and winter, day and night "
         "will never cease.\u201d", bold=True)

# ---------------------------------------------------------------- PERSIA
a = art("persia", "8f889013dc")  # Cyrus Cylinder
set_text(
    a,
    "This is one of the four most important cuneiform tablets supporting the Bible.",
    "The Cyrus Cylinder is one of the most important cuneiform objects in the British Museum. It records the policies "
    "Cyrus carried out after he captured Babylon.",
)
set_text(
    a,
    "Moreover, examining the cylinder's contents reveals",
    "The cylinder does not mention Jerusalem or the Judeans by name, but it records that Cyrus returned the images of "
    "gods and the peoples that the previous king had removed to their own sanctuaries and homelands. This fits well "
    "with Cyrus's decree in Ezra 1 allowing the Judeans to return and rebuild the Temple in Jerusalem, showing that it "
    "matched real Persian imperial policy.",
)

a = art("persia", "2e2774c936")  # Darius I Seal
sub(a, "Reformed theology emphasises how God used pagan kings to fulfil His will through His providence (e.g., Cyrus, Darius I, Artaxerxes).",
    "The Bible shows how, in God's providence, even foreign kings such as Cyrus, Darius I and Artaxerxes were used to "
    "carry out His purposes, including the rebuilding of the Temple.")

a = art("persia", "7b20d5da97")  # Medes and Persians
set_text(
    a,
    "The two nations were indeed simultaneous world powers",
    "Even after Cyrus united Media with Persia, Medes and Persians remained together at the heart of the empire's "
    "ruling class – and on this relief officials of both peoples are shown side by side.",
)

a = art("persia", "32205d7834")  # Shushan Glazed Bricks
sub(a, "They even invented the 'Parthian shot', which was a technique of turning backwards while riding at full gallop to shoot arrows at pursuers.",
    "(The name 'Parthian shot' – turning in the saddle at full gallop to shoot at pursuers – comes from the later "
    "Parthian cavalry, not from the Achaemenid Persians.)")

# ---------------------------------------------------------------- GREECE
a = art("greece", "6cdb88d9a8")  # Areopagus
sub(a, "Model of the Acropolis", "Model of the Acropolis (next to the Areopagus)")
set_text(
    a,
    "The Acropolis was a highly significant city",
    "This model in Room 18a shows the Acropolis – the fortified rock in Athens on which the Parthenon, the Erechtheion "
    "and the Temple of Athena Nike stood. The Areopagus ('Hill of Ares', where Athens' high council and court met, and "
    "where Paul preached) lies just below its north-west side. The whole Acropolis was a sacred precinct that "
    "reflected the worldview and faith of the ancient Greeks.",
)
sub(a, 'God asked, "Did I ever ask you to build me a temple?" (2 Samuel 7:5-7).',
    'God said, "Did I ever say to any of their rulers whom I commanded to shepherd my people Israel, \'Why have you '
    'not built me a house of cedar?\'" (2 Samuel 7:7).')

a = art("greece", "77ecab5d18")  # Mother and Child
sub(a, "these images often became distorted into religious worship, which we must be wary of.",
    "these images often became distorted into the worship of mother-and-child figures, which biblical faith guards "
    "against.")

a = art("greece", "0722033aec")  # Bust of Alexander
sub(a, "as he died of malarial fever in Babylon at just 32 years of age.",
    "as he died suddenly of a fever in Babylon at just 32 years of age (malaria, typhoid and other causes have been "
    "suggested).")

a = art("greece", "f9e3b526ef")  # Inscription of Alexander
a["loc"]["number"] = "GR 1870.3-20.88"
set_text(a, "박물관설명 : 아테네 신전의 대리석 벽", "Museum Description: Marble wall block from the Temple of Athena Polias at Priene")
set_text(a, "방 : 22 / 케이스 : 없음 / 번호 : GR 1879.3-20.88", "Room: 22 / Case: None / Number: GR 1870.3-20.88")

# ---------------------------------------------------------------- ROME
a = art("rome", "fc617e63e6")  # Augustus
set_text(
    a,
    "His original name was Octavian.",
    "His original name was Octavian. After his victory at the Battle of Actium (31 BC), the Senate gave him the title "
    "'Augustus' in 27 BC, and he became Rome's first emperor (princeps). Following the name of his murdered adoptive "
    "father Julius Caesar, all subsequent Roman emperors would carry the title Caesar.",
)
sub(a, "When Augustus, Julius's son, became the first emperor,", "When Augustus, Julius's adopted son, became the first emperor,")

a = art("rome", "a1058887f7")  # Claudius
sub(a, "He is the last of the three Caesars mentioned in the Bible, along with Augustus and Tiberius.",
    "He is the last of the three Caesars named in the Bible, along with Augustus and Tiberius (later emperors such as "
    "Nero appear only under the title 'Caesar').")

a = art("rome", "cb2334e2ff")  # Vespasian
sub(a, "Vespasian used the treasures and stones plundered from the Jerusalem Temple to construct the Colosseum,",
    "Vespasian used the spoils (treasure) taken in the Jewish War, including from the Jerusalem Temple, to fund the "
    "Colosseum,")
# 영어 본문과 중복되는 한국어 문단 제거
drop_blocks(a, ["콜로세움 내부에는 경기장의 건설 유래를", "이 비석의 내용은 \"베스파시아누스 황제께서"])

a = art("rome", "2be8fdd2c1")  # Philip, Son of Herod
set_text(
    a,
    "This coin belonged to Philip the Sadducee",
    "This coin belonged to Herod Philip the tetrarch, one of the rulers listed in Luke 3:1. He ruled Iturea and "
    "Traconitis, and his coins help confirm that John the Baptist's ministry began around AD 28–29 – the fifteenth year "
    "of Tiberius, when Pilate, Herod Antipas and Philip were all in office (Philip and Antipas had been tetrarchs since "
    "the death of Herod the Great in 4 BC).",
)
set_text(
    a,
    "Philip was the son of Herod the Great of Jerusalem",
    "Two different Herod Philips appear in this story. Herodias left her first husband, Herod Philip I (another son of "
    "Herod the Great), to marry his half-brother Herod Antipas, and John the Baptist condemned this as adultery. "
    "Herodias then persuaded her daughter Salome to demand John the Baptist's head. Later, Philip the tetrarch married "
    "that same Salome.",
)

a = art("rome", "56ec95bdcc")  # Pontius Pilate
sub(a, "who served as the Roman governor of Judea from 26-36 BC,", "who served as the Roman governor of Judea from AD 26-36,")

a = art("rome", "f5cc4812f6")  # Denarius of Tiberius
set_text(
    a,
    "2) The reverse shows the goddess Livia",
    "2) The reverse shows a seated female figure, usually identified as Pax (goddess of peace) or as Tiberius's mother, "
    "the empress Livia, portrayed as Pax.",
)
sub(a, "3) The Reformed tradition emphasises that government and church govern different spheres.",
    "3) From a biblical perspective, earthly authority and God's sovereignty are distinct, and ultimate sovereignty "
    "belongs to God.")

print("verse lists renumbered:", number_verses(tour, "en"))
save_tour(path, tour)
print("English fixes applied.")
