import cairo
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, TypedDict
from typing import List, Dict
import os
import random
from enum import IntEnum
import sqlite3
from bs4 import BeautifulSoup, Tag

import qrcode


DB_PATH = os.path.join("data", "jisho_words.db")

# Hiragana to Romanji conversion map
HIRAGANA_TO_ROMANJI = {
    'あ': 'a', 'い': 'i', 'う': 'u', 'え': 'e', 'お': 'o',
    'か': 'ka', 'き': 'ki', 'く': 'ku', 'け': 'ke', 'こ': 'ko',
    'が': 'ga', 'ぎ': 'gi', 'ぐ': 'gu', 'げ': 'ge', 'ご': 'go',
    'さ': 'sa', 'し': 'shi', 'す': 'su', 'せ': 'se', 'そ': 'so',
    'ざ': 'za', 'じ': 'ji', 'ず': 'zu', 'ぜ': 'ze', 'ぞ': 'zo',
    'た': 'ta', 'ち': 'chi', 'つ': 'tsu', 'て': 'te', 'と': 'to',
    'だ': 'da', 'ぢ': 'ji', 'づ': 'zu', 'で': 'de', 'ど': 'do',
    'な': 'na', 'に': 'ni', 'ぬ': 'nu', 'ね': 'ne', 'の': 'no',
    'は': 'ha', 'ひ': 'hi', 'ふ': 'fu', 'へ': 'he', 'ほ': 'ho',
    'ば': 'ba', 'び': 'bi', 'ぶ': 'bu', 'べ': 'be', 'ぼ': 'bo',
    'ぱ': 'pa', 'ぴ': 'pi', 'ぷ': 'pu', 'ぺ': 'pe', 'ぽ': 'po',
    'ま': 'ma', 'み': 'mi', 'む': 'mu', 'め': 'me', 'も': 'mo',
    'や': 'ya', 'ゆ': 'yu', 'よ': 'yo',
    'ら': 'ra', 'り': 'ri', 'る': 'ru', 'れ': 're', 'ろ': 'ro',
    'わ': 'wa', 'ゐ': 'wi', 'ゑ': 'we', 'を': 'wo', 'ん': 'n',
    # Small kana (standalone)
    'ぁ': 'a', 'ぃ': 'i', 'ぅ': 'u', 'ぇ': 'e', 'ぉ': 'o',
    'ゃ': 'ya', 'ゅ': 'yu', 'ょ': 'yo',
    'ゎ': 'wa',
    'きゃ': 'kya', 'きゅ': 'kyu', 'きょ': 'kyo',
    'ぎゃ': 'gya', 'ぎゅ': 'gyu', 'ぎょ': 'gyo',
    'しゃ': 'sha', 'しゅ': 'shu', 'しょ': 'sho',
    'じゃ': 'ja', 'じゅ': 'ju', 'じょ': 'jo',
    'ちゃ': 'cha', 'ちゅ': 'chu', 'ちょ': 'cho',
    'にゃ': 'nya', 'にゅ': 'nyu', 'にょ': 'nyo',
    'ひゃ': 'hya', 'ひゅ': 'hyu', 'ひょ': 'hyo',
    'びゃ': 'bya', 'びゅ': 'byu', 'びょ': 'byo',
    'ぴゃ': 'pya', 'ぴゅ': 'pyu', 'ぴょ': 'pyo',
    'みゃ': 'mya', 'みゅ': 'myu', 'みょ': 'myo',
    'りゃ': 'rya', 'りゅ': 'ryu', 'りょ': 'ryo',
    'ー': '-', 'っ': '', '・': '·',
}

# Katakana to Romanji conversion map (same romanization as hiragana)
KATAKANA_TO_ROMANJI = {
    'ア': 'a', 'イ': 'i', 'ウ': 'u', 'エ': 'e', 'オ': 'o',
    'カ': 'ka', 'キ': 'ki', 'ク': 'ku', 'ケ': 'ke', 'コ': 'ko',
    'ガ': 'ga', 'ギ': 'gi', 'グ': 'gu', 'ゲ': 'ge', 'ゴ': 'go',
    'サ': 'sa', 'シ': 'shi', 'ス': 'su', 'セ': 'se', 'ソ': 'so',
    'ザ': 'za', 'ジ': 'ji', 'ズ': 'zu', 'ゼ': 'ze', 'ゾ': 'zo',
    'タ': 'ta', 'チ': 'chi', 'ツ': 'tsu', 'テ': 'te', 'ト': 'to',
    'ダ': 'da', 'ヂ': 'ji', 'ヅ': 'zu', 'デ': 'de', 'ド': 'do',
    'ナ': 'na', 'ニ': 'ni', 'ヌ': 'nu', 'ネ': 'ne', 'ノ': 'no',
    'ハ': 'ha', 'ヒ': 'hi', 'フ': 'fu', 'ヘ': 'he', 'ホ': 'ho',
    'バ': 'ba', 'ビ': 'bi', 'ブ': 'bu', 'ベ': 'be', 'ボ': 'bo',
    'パ': 'pa', 'ピ': 'pi', 'プ': 'pu', 'ペ': 'pe', 'ポ': 'po',
    'マ': 'ma', 'ミ': 'mi', 'ム': 'mu', 'メ': 'me', 'モ': 'mo',
    'ヤ': 'ya', 'ユ': 'yu', 'ヨ': 'yo',
    'ラ': 'ra', 'リ': 'ri', 'ル': 'ru', 'レ': 're', 'ロ': 'ro',
    'ワ': 'wa', 'ヰ': 'wi', 'ヱ': 'we', 'ヲ': 'wo', 'ン': 'n',
    # Small katakana (standalone)
    'ァ': 'a', 'ィ': 'i', 'ゥ': 'u', 'ェ': 'e', 'ォ': 'o',
    'ャ': 'ya', 'ュ': 'yu', 'ョ': 'yo',
    'ヮ': 'wa',
    'キャ': 'kya', 'キュ': 'kyu', 'キョ': 'kyo',
    'ギャ': 'gya', 'ギュ': 'gyu', 'ギョ': 'gyo',
    'シャ': 'sha', 'シュ': 'shu', 'ショ': 'sho',
    'ジャ': 'ja', 'ジュ': 'ju', 'ジョ': 'jo',
    'チャ': 'cha', 'チュ': 'chu', 'チョ': 'cho',
    'ニャ': 'nya', 'ニュ': 'nyu', 'ニョ': 'nyo',
    'ヒャ': 'hya', 'ヒュ': 'hyu', 'ヒョ': 'hyo',
    'ビャ': 'bya', 'ビュ': 'byu', 'ビョ': 'byo',
    'ピャ': 'pya', 'ピュ': 'pyu', 'ピョ': 'pyo',
    'ミャ': 'mya', 'ミュ': 'myu', 'ミョ': 'myo',
    'リャ': 'rya', 'リュ': 'ryu', 'リョ': 'ryo',
    'ー': '-', 'ッ': '', '・': '·',
}


def is_hiragana_or_katakana(char: str) -> bool:
    """Check if a character is hiragana or katakana."""
    if not char:
        return False
    code = ord(char)
    # Hiragana: 0x3040-0x309F, Katakana: 0x30A0-0x30FF
    return (0x3040 <= code <= 0x309F) or (0x30A0 <= code <= 0x30FF)


def hiragana_to_romanji(text: str) -> str:
    """Convert hiragana or katakana string to romanji."""
    result = []
    i = 0
    while i < len(text):
        # Try two-character combinations first
        if i + 1 < len(text):
            two_char = text[i:i + 2]
            if two_char in HIRAGANA_TO_ROMANJI:
                result.append(HIRAGANA_TO_ROMANJI[two_char])
                i += 2
                continue
            if two_char in KATAKANA_TO_ROMANJI:
                result.append(KATAKANA_TO_ROMANJI[two_char])
                i += 2
                continue

        # Single character
        char = text[i]
        if char in HIRAGANA_TO_ROMANJI:
            result.append(HIRAGANA_TO_ROMANJI[char])
        elif char in KATAKANA_TO_ROMANJI:
            result.append(KATAKANA_TO_ROMANJI[char])
        else:
            result.append(char)  # Keep unknown characters as-is
        i += 1

    return ''.join(result)


def get_pat_path(idx):
    pattern_base_path = os.path.join("www", "img")
    return os.path.join(pattern_base_path, f"gray-{idx}.png")


def get_all_words() -> List[Dict]:
    # Connect to database
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        query = """
        SELECT
            mw.wrapper_html as meaning_wrapper,
            w.representation_html as representation,
            mw.word_id,
            mw.id as meaning_wrapper_id
        FROM meaning_wrappers mw
        JOIN words w ON mw.word_id = w.id
        ORDER BY mw.word_id, mw.id
        """

        cursor = conn.cursor()
        cursor.execute(query, )
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def extract_meaning(html: str) -> tuple[str, List[tuple], str]:
    soup = BeautifulSoup(html, "html.parser")
    # Extract meaning-meaning
    meaning_span = soup.find("span", class_="meaning-meaning")
    meaning = meaning_span.get_text(strip=True) if meaning_span else ""

    # Extract all <li> elements inside the first <ul>
    li_elements = []
    ul = soup.find("ul")
    if ul and isinstance(ul, Tag):
        for li in ul.find_all("li"):
            if not isinstance(li, Tag):
                continue
            # Extract furigana and unlinked text if present
            furigana = None
            unlinked = None
            furigana_span = li.find("span", class_="furigana")
            if furigana_span:
                furigana = furigana_span.get_text(strip=True)
            unlinked_span = li.find("span", class_="unlinked")
            if unlinked_span:
                unlinked = unlinked_span.get_text(strip=True)
            li_elements.append((furigana, unlinked))

    # Extract english sentence
    english_span = soup.find("span", class_="english")
    english = english_span.get_text(strip=True) if english_span else ""

    return meaning, li_elements, english


class RepresentationBlock:
    def __init__(self, kanji: str, furigana: str, furigana_span: str | None = None):
        self.kanji = kanji
        self.furigana = furigana
        self.furigana_span = furigana_span

    def __repr__(self):
        return f"RepresentationBlock(kanji={self.kanji!r}, furigana={self.furigana!r}, furigana_span={self.furigana_span!r})"


class TextBlock:
    def __init__(self, char: str, is_span: bool):
        if char is None:
            self.char = ""
        else:
            self.char = char
        self.is_span = is_span

    def __len__(self):
        if self.is_span:
            return 1
        else:
            return len(self.char)

    def __repr__(self):
        return self.char


class FullMeaning:
    def __init__(self, word: List[RepresentationBlock], meaning: str, japanese: List[tuple], english: str):
        self.word = word
        self.meaning = meaning
        self.japanese = japanese
        self.english = english

    def __repr__(self):
        return f"FullMeaning(word={self.word!r}, meaning={self.meaning!r}, japanese={self.japanese!r}, english={self.english!r})"


def extract_representation(html: str):
    soup = BeautifulSoup(html, 'html.parser')
    concept_div = soup.find('div', class_='concept_light-representation')

    if not concept_div:
        return []

    furigana = []
    furigana_span = []
    text = []

    # Extract furigana elements with precise structure analysis
    assert isinstance(concept_div, Tag)
    furigana_span_div = concept_div.find('span', class_='furigana')
    if furigana_span_div and isinstance(furigana_span_div, Tag):
        for child in furigana_span_div.children:
            if getattr(child, 'name', None) == 'span':
                furigana.append(child.text.strip())
                furigana_span.append(None)
            elif getattr(child, 'name', None) == 'ruby':
                assert isinstance(child, Tag)
                rt = child.find('rt')
                rb = child.find('rb')
                if rt is None:
                    raise ValueError("Malformed ruby element: missing <rt>")
                furigana.append(rt.text.strip())
                furigana_span.append(rb.text.strip() if rb else None)
            else:
                raise ValueError(f"Unexpected element in furigana span: {child}")

    # Extract text elements with precise structure analysis
    text_span = concept_div.find('span', class_='text')
    assert isinstance(text_span, Tag)
    if text_span:
        for content in text_span.contents:
            if isinstance(content, str) and content.strip():
                text.append(TextBlock(content.strip(), is_span=False))
            elif getattr(content, 'name', None) == 'span':
                text.append(TextBlock(content.text.strip(), is_span=True))

    if len(furigana) == len(text):
        return [RepresentationBlock(kanji=str(k), furigana=f, furigana_span=fs) for k, f, fs in zip(text, furigana, furigana_span)]
    elif len(furigana) == sum(len(tb) for tb in text):
        combined_text = []
        for tb in text:
            if tb.is_span:
                combined_text.append(str(tb))
            else:
                combined_text.extend(list(tb.char))
        return [RepresentationBlock(kanji=k, furigana=f, furigana_span=fs) for k, f, fs in zip(combined_text, furigana, furigana_span)]

    raise ValueError("Mismatch between furigana and text lengths")


def get_font_size_constraint_width(ctx: cairo.Context, text: str, max_width: float, initial_size: int = 96, min_size: int = 8) -> int:
    font_size = initial_size
    while True:
        ctx.set_font_size(font_size)
        extents = ctx.text_extents(text)
        if extents.x_advance < max_width:
            return font_size
        else:
            font_size -= 1
            if font_size < min_size:
                return font_size


def get_font_size_constraint_height(ctx: cairo.Context, text: str, furigana: str, max_height: float, initial_size: int = 96, min_size: int = 8) -> int:
    font_size = initial_size
    while True:
        ctx.set_font_size(font_size)
        extents = ctx.text_extents(text)
        ctx.set_font_size(font_size / 3)
        extents_furigana = ctx.text_extents(furigana)
        if (extents.height + extents_furigana.height) < max_height:
            return font_size
        else:
            font_size -= 1
            if font_size < min_size:
                return font_size


def plot_qr_code(ctx: cairo.Context, data: str, qr_code_width: int, plot_width: int):
    qr = qrcode.QRCode(
        error_correction=qrcode.ERROR_CORRECT_H,
        border=0,
    )

    qr.add_data(data)
    qr.make(fit=True)

    # Get QR code matrix
    matrix = qr.get_matrix()
    size = len(matrix)
    # box_size = qr.box_size
    # border = qr.border

    # Set QR code color
    ctx.set_source_rgb(0, 0, 0)

    offset_x = (plot_width - qr_code_width)
    dot_size = qr_code_width / size

    # Draw QR code modules
    for y in range(size):
        for x in range(size):
            if matrix[y][x]:
                ctx.rectangle(
                    x * dot_size + offset_x,
                    y * dot_size,
                    dot_size, dot_size
                )
                ctx.fill()

    # Draw "white dots" of QR code
    ctx.set_source_rgb(255, 255, 255)

    for y in range(size):
        for x in range(size):
            if not matrix[y][x]:
                ctx.rectangle(
                    x * dot_size + offset_x,
                    y * dot_size,
                    dot_size, dot_size
                )
                ctx.fill()

    ctx.set_source_rgb(0, 0, 0)


def get_center_semicolon_pos(string: str) -> int:
    idx = 0
    length = len(string)
    if string[length // 2] == ';':
        return length // 2

    while True:
        idx += 1
        left_idx = (length // 2) - idx
        right_idx = (length // 2) + idx
        if left_idx >= 0 and string[left_idx] == ';':
            return left_idx
        if right_idx < length and string[right_idx] == ';':
            return right_idx
        if left_idx < 0 and right_idx >= length:
            break
    return -1


def plot_japanese(data: FullMeaning, name: str, width: int = 780, height: int = 460) -> str:
    config_margin_top = 10
    config_margin_right = 10
    config_margin_bottom = 10
    config_margin_left = 10

    container_width = width
    container_height = height

    plot_width = container_width - config_margin_left - config_margin_right
    plot_height = container_height - config_margin_top - config_margin_bottom

    svg_path = os.path.join("www", "img", f"{name}.svg")

    svg_surface = cairo.SVGSurface(svg_path, container_width, container_height)

    ctx = cairo.Context(svg_surface)

    ctx.save()
    ctx.translate(config_margin_left, config_margin_top)

    ctx.select_font_face("Noto Sans JP",
                         cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)

    ctx.set_source_rgb(0, 0, 0)

    kanji = "".join([str(block.kanji) for block in data.word])
    jisho_url = f"https://jisho.org/search/{kanji}"

    font_size_w = get_font_size_constraint_width(ctx, kanji, plot_width, initial_size=150, min_size=48)
    font_size_h = get_font_size_constraint_height(ctx, kanji, "フリガナ", plot_height /2, initial_size=150, min_size=48)
    font_size = min(font_size_w, font_size_h)

    ctx.set_font_size(font_size)
    extents = ctx.text_extents(kanji)
    x_pos = (plot_width - extents.x_advance) / 2
    y_pos = (plot_height / 2) + 15 - config_margin_bottom  # Shift down by 15px to prevent romaji cutoff

    # Calculate vertical positions for romanji, furigana, and kanji
    ctx.set_font_size(font_size / 4)
    romanji_height = ctx.text_extents("romanji").height
    ctx.set_font_size(font_size / 3)
    furigana_height = ctx.text_extents("ふりがな").height

    y_pos_furigana = y_pos - extents.height
    y_pos_romanji = y_pos_furigana - furigana_height + 2  # Bring closer to furigana

    for block in data.word:
        # Draw kanji/character
        ctx.set_font_size(font_size)
        ctx.move_to(x_pos, y_pos)
        kanji = str(block.kanji)
        kanji_extents = ctx.text_extents(kanji)
        ctx.show_text(kanji)

        # Determine what to use as furigana:
        # 1. If block.furigana exists, use it
        # 2. If block.kanji is hiragana/katakana, use the kanji itself as furigana
        furigana = block.furigana
        if not furigana and all(is_hiragana_or_katakana(char) for char in kanji):
            furigana = kanji

        if furigana:  # Now draw if we have furigana (either explicit or the kana itself)
            # Draw furigana (hiragana)
            ctx.set_font_size(font_size / 3)
            furigana_extents = ctx.text_extents(furigana)
            x_pos_furigana = x_pos + (kanji_extents.x_advance - furigana_extents.x_advance) / 2
            ctx.set_source_rgb(0.4, 0.4, 0.4)  # Gray color for furigana
            ctx.move_to(x_pos_furigana, y_pos_furigana)
            ctx.show_text(furigana)

            # Draw romanji above furigana
            ctx.set_font_size(font_size / 4)
            romanji = hiragana_to_romanji(furigana)
            romanji_extents = ctx.text_extents(romanji)
            x_pos_romanji = x_pos + (kanji_extents.x_advance - romanji_extents.x_advance) / 2
            ctx.set_source_rgb(0.4, 0.4, 0.4)  # Gray color for romanji
            ctx.move_to(x_pos_romanji, y_pos_romanji)
            ctx.show_text(romanji)

        ctx.set_source_rgb(0, 0, 0)  # Reset to black for kanji
        ctx.set_font_size(font_size)
        x_pos += kanji_extents.x_advance + 3

    ctx.select_font_face("Noto Sans JP",
                         cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    meaning = data.meaning

    semicolon_pos = get_center_semicolon_pos(meaning)
    meaning_font_size = 20
    meaning_padding_top = 20
    font_size = get_font_size_constraint_width(ctx, meaning, plot_width, initial_size=meaning_font_size, min_size=8)
    ctx.set_font_size(meaning_font_size)

    if font_size != meaning_font_size and semicolon_pos != -1:
        # break into two lines
        meaning_left = meaning[:semicolon_pos] + ";"
        meaning_right = meaning[semicolon_pos + 2:]
        extents = ctx.text_extents(meaning_left)
        x_pos = (plot_width - extents.x_advance) / 2
        y_pos = y_pos + extents.height + meaning_padding_top
        meaning_left_height = extents.height
        ctx.move_to(x_pos, y_pos)
        ctx.show_text(meaning_left)
        extents = ctx.text_extents(meaning_right)
        x_pos = (plot_width - extents.x_advance) / 2
        y_pos = y_pos + meaning_left_height
        ctx.move_to(x_pos, y_pos)
        ctx.show_text(meaning_right)
    else:
        extents = ctx.text_extents(meaning)
        x_pos = (plot_width - extents.x_advance) / 2
        y_pos = y_pos + extents.height + meaning_padding_top
        ctx.move_to(x_pos, y_pos)
        ctx.show_text(meaning)

    japanese_sentence = ""
    for furigana, kanji in data.japanese:
        japanese_sentence += kanji if kanji is not None else ""

    font_size_jp = get_font_size_constraint_width(ctx, japanese_sentence, plot_width, initial_size=28, min_size=8)
    font_size_en = get_font_size_constraint_width(ctx, data.english, plot_width, initial_size=20, min_size=8)
    # Romanji font size slightly smaller than English for better fit
    font_size_romanji = min(font_size_en, int(font_size_jp * 0.6))

    ctx.set_font_size(font_size_jp)
    height_kanji = ctx.text_extents("漢字").height
    ctx.set_font_size(font_size_romanji)
    height_romanji = ctx.text_extents("romanji").height
    ctx.set_font_size(font_size_en)
    height_english = ctx.text_extents("English").height

    ctx.set_font_size(font_size_jp)
    extents = ctx.text_extents(japanese_sentence)
    x_pos = (plot_width - extents.x_advance) / 2

    y_pos_en = plot_height - 10
    y_pos_kanji = y_pos_en - height_english - 3
    y_pos_romanji = y_pos_kanji - height_kanji - 2  # Position romanji above kanji

    # Draw kanji sentence with romanji above each character
    is_first = True
    for furigana, kanji in data.japanese:
        if kanji is None:
            raise ValueError("Kanji cannot be None in japanese sentence")

        # Draw separator line before each word (except first)
        if not is_first:
            ctx.set_source_rgb(0.7, 0.7, 0.7)  # Light gray for separator
            ctx.set_line_width(0.5)
            separator_x = x_pos - 2
            ctx.move_to(separator_x, y_pos_romanji - 5)
            ctx.line_to(separator_x, y_pos_kanji + 5)
            ctx.stroke()
            ctx.set_source_rgb(0, 0, 0)  # Reset to black
        is_first = False

        # Draw kanji/kana
        ctx.set_font_size(font_size_jp)
        kanji_extents = ctx.text_extents(kanji)
        ctx.move_to(x_pos, y_pos_kanji)
        ctx.show_text(kanji)

        # Convert to romanji and draw above
        # Priority: use furigana if available, otherwise use kanji
        text_to_convert = furigana if furigana is not None else kanji

        if text_to_convert is not None:
            # Convert the entire text to romanji (handles multi-character combinations)
            if all(is_hiragana_or_katakana(char) for char in text_to_convert):
                romanji = hiragana_to_romanji(text_to_convert)
            else:
                # Mixed content: convert only kana portions
                romanji = ""
                for char in text_to_convert:
                    if is_hiragana_or_katakana(char):
                        romanji += hiragana_to_romanji(char)
                    else:
                        romanji += char

            # Draw romanji centered above the kanji
            ctx.set_font_size(font_size_romanji)
            romanji_extents = ctx.text_extents(romanji)
            x_pos_romanji = x_pos + (kanji_extents.x_advance - romanji_extents.x_advance) / 2
            ctx.set_source_rgb(0.4, 0.4, 0.4)  # Gray color for romanji
            ctx.move_to(x_pos_romanji, y_pos_romanji)
            ctx.show_text(romanji)
            ctx.set_source_rgb(0, 0, 0)  # Reset to black

        x_pos += kanji_extents.x_advance

    ctx.set_font_size(font_size_en)
    extents = ctx.text_extents(data.english)
    x_pos = (plot_width - extents.x_advance) / 2
    ctx.move_to(x_pos, y_pos_en)
    ctx.show_text(data.english)

    plot_qr_code(ctx, jisho_url, 98, plot_width=plot_width)

    ctx.restore()
    svg_surface.finish()

    return svg_path


def plot_word(word, width: int = 780, height: int = 460, name=None) -> str:
    try:
        word_id = word["word_id"]
        meaning_wrapper_id = word["meaning_wrapper_id"]
        repr = extract_representation(word["representation"])
        meaning, japanese, english = extract_meaning(word["meaning_wrapper"])
        full = FullMeaning(repr, meaning, japanese, english)
        name = name if name is not None else f"word-{word_id}-{meaning_wrapper_id}"
        return plot_japanese(full, name, width, height)
    except ValueError as e:
        print(f"Error processing word_id {word['word_id']}: {e}")
        print(word["representation"])
        print(word["meaning_wrapper"])
        return ""


def generate_word(width: int = 780, height: int = 460, word_id: int = 0) -> str:
    data = get_all_words()
    d = data[word_id]
    return plot_word(d, width, height)


def generate_word_date(width: int = 780, height: int = 460, date_str: str = "", offset: int = 0) -> str:
    data = get_all_words()
    seed = int(hashlib.md5(date_str.encode()).hexdigest(), 16) % (2**32)
    random.seed(seed)
    data_rand = random.sample(data, 4)
    return plot_word(data_rand[offset % 4], width, height)


if __name__ == '__main__':
    # data = get_all_words()
    # for d in data:
    #     plot_word(d, 780, 460)
    #     # plot_word(d, int(780/2), int(460/2))

    start_date = datetime(2026, 1, 1)
    end_date = datetime(2026, 12, 31)

    current_date = start_date
    while current_date <= end_date:
        generate_word_date(780, 420, current_date.strftime('%Y%m%d'), 0)
        current_date += timedelta(days=1)
