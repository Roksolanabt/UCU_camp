"""
🌴 Jumanji in Ukraine — графічна версія (pygame)

Запуск:
    pip install pygame
    python jumanji_ukraine.py

Керування:
    W/A/S/D або стрілки — рух
    E — взаємодія з локацією (стоячи на ній)
    I — інвентар
    Q / Esc — вихід
    У діалогах: 1/2/... або клік мишкою, Enter — продовжити
"""

import os
import sys
import math
import random
import datetime

import pygame

# ------------------------------------------------------------------------
# НАЛАШТУВАННЯ ВІКНА ТА КАРТИ
# ------------------------------------------------------------------------

WIDTH, HEIGHT = 21, 15          # розмір карти в клітинках (як в оригіналі)
TILE = 40                        # розмір клітинки в пікселях
MAP_X, MAP_Y = 20, 80            # де малюється карта
SIDE_X = MAP_X + WIDTH * TILE + 20
WIN_W, WIN_H = SIDE_X + 360, MAP_Y + HEIGHT * TILE + 50
FPS = 60

BORDER, TREE, BUSH, EMPTY = "border", "tree", "bush", "empty"

# Кольори
C_BG = (18, 34, 24)
C_PANEL = (28, 46, 34)
C_PANEL_LIGHT = (44, 68, 50)
C_TEXT = (236, 240, 228)
C_MUTED = (160, 180, 160)
C_GOLD = (250, 200, 60)
C_RED = (220, 70, 70)
C_GREEN = (90, 200, 110)
C_PINK = (240, 140, 180)
C_ACCENT = (120, 220, 160)

# ------------------------------------------------------------------------
# ДАНІ ГРИ
# ------------------------------------------------------------------------

# (назва, бали, повідомлення)
ALL_ITEMS = (
    ("Карта парку", -5, "Вона тобі не потрібна."),
    ("Компас", -1, "Ти взяв поламаний компас."),
    ("Пляшка з водою", 25, "Тепер ти не помреш від спраги."),
    ("Бутерброд", 9, "Тепер ти не помреш від голоду."),
    ("Ліхтарик", 5, "Може, допоможе в печері."),
    ("Фотоапарат", 1, "Фото викладеш в Інстаграм."),
    ("Аптечка", 40, "Джекпот! Ти знайшов цінну знахідку!"),
)

LOCATIONS = {
    0: {
        "name": "КАМ'ЯНІ МОГИЛИ",
        "about": "Найвища точка Приазовської височини (324 м). Унікальний гранітний масив, "
                 "що залишився від давніх гір. Тут ростуть реліктові рослини, а вітер постійно "
                 "змінює обриси каменів. У 2009 році ця територія стала ландшафтним заказником.",
        "item": None,
        "npc": "",
    },
    1: {
        "name": "МАРМУРОВА ПЕЧЕРА",
        "about": "Одна з найкрасивіших печер Європи, на Демерджі-яйлі (Крим). Протяжність — "
                 "понад 2 км, глибина — 60 м. Зали рожевого мармуру, сталактити та сталагміти. "
                 "Температура в печері постійно тримається близько +9°C.",
        "item": "Мармуровий кристал",
        "npc": "Кажан на ім'я Гриць",
    },
    2: {
        "name": "СТАРА ФОРТЕЦЯ",
        "about": "Одна з найкраще збережених середньовічних фортець України. Розташована на "
                 "скелястому острові над каньйоном річки Смотрич, у місті Кам'янець-Подільський.",
        "item": "Скарб везучості",
        "npc": "Тамтешній житель",
    },
    3: {
        "name": "ЛЕМУРІЙСЬКЕ ОЗЕРО",
        "about": "Унікальне рожеве солоне озеро в Херсонській області. Незвичайний колір "
                 "утворюється завдяки мікроводоростям. Дуже висока концентрація солі.",
        "item": "Сльоза Лемури",
        "npc": "Лемура",
    },
    4: {
        "name": "СКОЛІВСЬКІ БЕСКИДИ",
        "about": "Край гір, працьовитих бойків і природних див. Резерват природи біля "
                 "Східниці, Славська, Тисовця, з найвищою горою 1268 метрів.",
        "item": "Золотий мухомор",
        "npc": "Живчик",
    },
    5: {
        "name": "ТАЄМНИЙ ПОРТАЛ",
        "about": "Прихований шлях, про який мало хто знає...",
        "item": None,
        "npc": "",
    },
}

LOCATIONS_LIST = [
    {"row": 3, "col": 3, "id": 0},     # Кам'яні Могили
    {"row": 10, "col": 13, "id": 1},   # Мармурова печера
    {"row": 2, "col": 9, "id": 2},     # Стара фортеця
    {"row": 8, "col": 7, "id": 3},     # Лемурійське озеро
    {"row": 5, "col": 14, "id": 4},    # Сколівські Бескиди
    {"row": 12, "col": 18, "id": 5},   # Таємний портал
]

RESULTS_FILE = "results.txt"

# ------------------------------------------------------------------------
# ЛОГІКА (без графіки)
# ------------------------------------------------------------------------


def build_map():
    grid = []
    for r in range(HEIGHT):
        row = []
        for c in range(WIDTH):
            if r in (0, HEIGHT - 1) or c in (0, WIDTH - 1):
                row.append(BORDER)
            else:
                row.append(EMPTY)
        grid.append(row)
    for _ in range(25):
        grid[random.randint(1, HEIGHT - 2)][random.randint(1, WIDTH - 2)] = TREE
    for _ in range(15):
        grid[random.randint(1, HEIGHT - 2)][random.randint(1, WIDTH - 2)] = BUSH
    for loc in LOCATIONS_LIST:
        grid[loc["row"]][loc["col"]] = ("loc", loc["id"])
    return grid


def new_state(name):
    return {
        "name": name,
        "health": 100,
        "score": 0,
        "inventory": [],
        "position": (3, 3),
        "visited": set(),
        "zhivchyk_used": False,
    }


def location_at(row, col):
    for loc in LOCATIONS_LIST:
        if loc["row"] == row and loc["col"] == col:
            return loc["id"]
    return None


def check_end(state):
    if state["health"] <= 0:
        return "lose"
    if state["score"] > 100:
        return "extra_win"
    if state["score"] == 100:
        return "win"
    return None


def save_result(state, res):
    hp = max(0, state["health"])
    line = (f'Ім\'я: {state["name"]} | Результат: {res} | Бали: {state["score"]} | '
            f'Здоров\'я: {hp} | Час: {datetime.datetime.now():%Y-%m-%d %H:%M:%S}\n')
    try:
        with open(RESULTS_FILE, "a", encoding="utf-8") as f:
            f.write(line)
    except OSError as er:
        print(f"Не вдалося записати результат у файл: {er}")


def load_leaderboard(limit=5):
    rows = []
    try:
        with open(RESULTS_FILE, encoding="utf-8") as f:
            for line in f:
                parts = {}
                for chunk in line.strip().split(" | "):
                    if ": " in chunk:
                        k, v = chunk.split(": ", 1)
                        parts[k] = v
                try:
                    rows.append((int(parts["Бали"]), parts["Ім'я"], parts["Результат"]))
                except (KeyError, ValueError):
                    continue
    except OSError:
        return []
    rows.sort(key=lambda r: -r[0])
    return rows[:limit]


# ------------------------------------------------------------------------
# ДОПОМІЖНІ ФУНКЦІЇ МАЛЮВАННЯ
# ------------------------------------------------------------------------


def load_font(size, bold=False):
    for name in ("dejavusans", "segoeui", "arial", "liberationsans", "notosans"):
        path = pygame.font.match_font(name, bold=bold)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size + 6)


def wrap_text(text, font, max_w):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        cur = ""
        for w in words:
            test = (cur + " " + w).strip()
            if font.size(test)[0] <= max_w:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def draw_text(surf, text, font, color, pos, center=False, shadow=True):
    img = font.render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    if shadow:
        sh = font.render(text, True, (0, 0, 0))
        sh.set_alpha(120)
        surf.blit(sh, rect.move(2, 2))
    surf.blit(img, rect)
    return rect


def panel(surf, rect, color=C_PANEL, radius=14, border=C_PANEL_LIGHT, alpha=235):
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(s, (*color, alpha), s.get_rect(), border_radius=radius)
    pygame.draw.rect(s, (*border, 255), s.get_rect(), 2, border_radius=radius)
    surf.blit(s, rect.topleft)


def bar(surf, rect, value, max_value, color, marker=None):
    pygame.draw.rect(surf, (20, 25, 20), rect, border_radius=8)
    frac = max(0.0, min(1.0, value / max_value))
    if frac > 0:
        fill = pygame.Rect(rect.x, rect.y, max(8, int(rect.w * frac)), rect.h)
        pygame.draw.rect(surf, color, fill, border_radius=8)
        hl = pygame.Rect(fill.x + 3, fill.y + 2, fill.w - 6, fill.h // 3)
        if hl.w > 0:
            pygame.draw.rect(surf, tuple(min(255, c + 60) for c in color), hl, border_radius=6)
    if marker is not None:
        mx = rect.x + int(rect.w * marker / max_value)
        pygame.draw.line(surf, C_TEXT, (mx, rect.y - 4), (mx, rect.bottom + 4), 2)
    pygame.draw.rect(surf, (0, 0, 0), rect, 2, border_radius=8)


# ---- тайли карти -------------------------------------------------------


def draw_grass(surf, x, y, shade):
    base = (52 + shade, 110 + shade, 58 + shade // 2)
    pygame.draw.rect(surf, base, (x, y, TILE, TILE))
    rnd = random.Random(x * 31 + y * 17)
    for _ in range(4):
        gx, gy = x + rnd.randint(4, TILE - 4), y + rnd.randint(6, TILE - 4)
        pygame.draw.line(surf, (70 + shade, 140 + shade, 70), (gx, gy), (gx + rnd.randint(-2, 2), gy - 5), 1)


def draw_border(surf, x, y):
    pygame.draw.rect(surf, (60, 62, 66), (x, y, TILE, TILE))
    rnd = random.Random(x * 7 + y * 13)
    for _ in range(3):
        r = rnd.randint(7, 12)
        cx, cy = x + rnd.randint(r, TILE - r), y + rnd.randint(r, TILE - r)
        pygame.draw.circle(surf, (90, 92, 98), (cx, cy), r)
        pygame.draw.circle(surf, (110, 112, 118), (cx - 2, cy - 2), r // 2)


def draw_tree(surf, x, y):
    cx, cy = x + TILE // 2, y + TILE // 2
    pygame.draw.ellipse(surf, (30, 70, 35), (cx - 14, cy + 10, 28, 8))
    pygame.draw.rect(surf, (101, 67, 33), (cx - 3, cy + 2, 6, 14))
    for dx, dy, r in ((-8, 0, 9), (8, 0, 9), (0, -8, 11)):
        pygame.draw.circle(surf, (28, 105, 45), (cx + dx, cy + dy), r)
    pygame.draw.circle(surf, (60, 150, 70), (cx - 3, cy - 11), 5)
    pygame.draw.circle(surf, (50, 140, 60), (cx + 7, cy - 2), 3)


def draw_bush(surf, x, y):
    cx, cy = x + TILE // 2, y + TILE // 2 + 6
    for dx, r in ((-8, 7), (8, 7), (0, 9)):
        pygame.draw.circle(surf, (40, 130, 55), (cx + dx, cy), r)
    for dx in (-6, 4, 9):
        pygame.draw.circle(surf, (220, 60, 80), (cx + dx, cy - 4 + dx % 3), 2)


def draw_location(surf, loc_id, x, y, t, visited=False):
    cx, cy = x + TILE // 2, y + TILE // 2
    # підсвітка
    glow = pygame.Surface((TILE + 16, TILE + 16), pygame.SRCALPHA)
    a = 70 + int(40 * math.sin(t * 3 + loc_id))
    pygame.draw.circle(glow, (255, 240, 150, a), (glow.get_width() // 2,) * 2, TILE // 2 + 6)
    surf.blit(glow, (x - 8, y - 8))

    if loc_id == 0:  # Кам'яні Могили
        pygame.draw.polygon(surf, (120, 115, 110), [(x + 4, y + 34), (x + 10, y + 12), (x + 22, y + 8), (x + 26, y + 34)])
        pygame.draw.polygon(surf, (150, 145, 138), [(x + 18, y + 34), (x + 26, y + 16), (x + 36, y + 20), (x + 37, y + 34)])
        pygame.draw.line(surf, (90, 86, 82), (x + 12, y + 18), (x + 18, y + 28), 2)
    elif loc_id == 1:  # Печера
        pygame.draw.ellipse(surf, (110, 90, 95), (x + 2, y + 6, 36, 34))
        pygame.draw.ellipse(surf, (25, 15, 20), (x + 10, y + 16, 20, 24))
        flick = 2 + int(2 * math.sin(t * 12))
        pygame.draw.circle(surf, (255, 200, 80), (cx, cy + 8), 3 + flick // 2)
        pygame.draw.circle(surf, (255, 250, 200), (cx, cy + 8), 2)
    elif loc_id == 2:  # Фортеця
        pygame.draw.rect(surf, (170, 150, 120), (x + 6, y + 14, 28, 22))
        for tx in (x + 4, x + 26):
            pygame.draw.rect(surf, (185, 165, 130), (tx, y + 6, 10, 30))
            for k in range(2):
                pygame.draw.rect(surf, (185, 165, 130), (tx + k * 6, y + 2, 4, 5))
        pygame.draw.rect(surf, (70, 50, 40), (cx - 4, y + 24, 8, 12), border_top_left_radius=4, border_top_right_radius=4)
        pygame.draw.line(surf, (90, 60, 40), (x + 9, y + 6), (x + 9, y - 2), 1)
        wave = int(2 * math.sin(t * 5))
        pygame.draw.polygon(surf, (60, 120, 220), [(x + 9, y - 2), (x + 17, y + wave), (x + 9, y + 3)])
    elif loc_id == 3:  # Рожеве озеро
        pygame.draw.ellipse(surf, (235, 210, 190), (x + 1, y + 7, 38, 28))
        pygame.draw.ellipse(surf, (240, 130, 170), (x + 4, y + 10, 32, 22))
        for k in range(2):
            ph = (t * 1.5 + k * 0.5) % 1.0
            w = int(6 + 20 * ph)
            col = (255, 200, 220)
            rect = pygame.Rect(0, 0, w, max(2, w // 2))
            rect.center = (cx, cy + 1)
            pygame.draw.ellipse(surf, col, rect, 1)
    elif loc_id == 4:  # Гори
        pygame.draw.polygon(surf, (70, 100, 80), [(x + 0, y + 36), (x + 14, y + 10), (x + 26, y + 36)])
        pygame.draw.polygon(surf, (90, 120, 95), [(x + 12, y + 36), (x + 27, y + 4), (x + 40, y + 36)])
        pygame.draw.polygon(surf, (245, 245, 250), [(x + 27, y + 4), (x + 22, y + 14), (x + 27, y + 12), (x + 32, y + 14)])
        pygame.draw.polygon(surf, (245, 245, 250), [(x + 14, y + 10), (x + 10, y + 18), (x + 18, y + 18)])
    elif loc_id == 5:  # Портал
        for k in range(3):
            r = 6 + k * 5 + int(2 * math.sin(t * 4 + k))
            pygame.draw.circle(surf, (60, 230 - k * 40, 120), (cx, cy), r, 2)
        pygame.draw.circle(surf, (200, 255, 210), (cx, cy), 4)
        for k in range(4):
            ang = t * 2 + k * math.pi / 2
            px, py = cx + math.cos(ang) * 16, cy + math.sin(ang) * 16
            pygame.draw.circle(surf, (180, 255, 200), (int(px), int(py)), 2)

    if visited:
        pygame.draw.circle(surf, C_GREEN, (x + TILE - 7, y + 7), 7)
        pygame.draw.lines(surf, (255, 255, 255), False, [(x + TILE - 11, y + 7), (x + TILE - 8, y + 10), (x + TILE - 3, y + 4)], 2)


def draw_player(surf, px, py, t, facing):
    bob = int(2 * math.sin(t * 6))
    cx, cy = int(px + TILE // 2), int(py + TILE // 2) + bob
    pygame.draw.ellipse(surf, (0, 0, 0, 90), (cx - 11, cy + 13, 22, 7))
    pygame.draw.rect(surf, (200, 120, 40), (cx - 8, cy - 2, 16, 16), border_radius=5)   # тіло
    pygame.draw.rect(surf, (110, 80, 50), (cx - 10, cy, 5, 10), border_radius=2)        # рюкзак
    pygame.draw.circle(surf, (245, 205, 165), (cx, cy - 8), 8)                          # голова
    pygame.draw.ellipse(surf, (150, 120, 60), (cx - 12, cy - 16, 24, 7))                # капелюх
    pygame.draw.rect(surf, (150, 120, 60), (cx - 6, cy - 21, 12, 7), border_radius=3)
    ex = 3 if facing == "d" else -3 if facing == "a" else 0
    pygame.draw.circle(surf, (30, 30, 30), (cx - 3 + ex, cy - 8), 1)
    pygame.draw.circle(surf, (30, 30, 30), (cx + 3 + ex, cy - 8), 1)


def draw_item_icon(surf, name, cx, cy, s=1.0):
    """Маленькі намальовані іконки предметів."""
    def S(v):
        return int(v * s)
    pygame.draw.circle(surf, (40, 60, 45), (cx, cy), S(26))
    if name == "Карта парку":
        pygame.draw.rect(surf, (230, 210, 160), (cx - S(16), cy - S(12), S(32), S(24)))
        pygame.draw.lines(surf, (190, 60, 60), False, [(cx - S(10), cy + S(6)), (cx - S(2), cy - S(4)), (cx + S(8), cy + S(2))], 2)
        pygame.draw.circle(surf, (190, 60, 60), (cx + S(8), cy + S(2)), S(3))
    elif name == "Компас":
        pygame.draw.circle(surf, (200, 180, 100), (cx, cy), S(16))
        pygame.draw.circle(surf, (245, 240, 225), (cx, cy), S(12))
        pygame.draw.polygon(surf, (210, 50, 50), [(cx, cy - S(10)), (cx - S(3), cy), (cx + S(3), cy)])
        pygame.draw.polygon(surf, (60, 60, 60), [(cx, cy + S(10)), (cx - S(3), cy), (cx + S(3), cy)])
        pygame.draw.line(surf, (40, 40, 40), (cx - S(8), cy - S(8)), (cx + S(4), cy + S(10)), 1)
    elif name == "Пляшка з водою":
        pygame.draw.rect(surf, (120, 190, 240), (cx - S(8), cy - S(10), S(16), S(26)), border_radius=S(5))
        pygame.draw.rect(surf, (60, 110, 200), (cx - S(4), cy - S(17), S(8), S(7)))
        pygame.draw.rect(surf, (180, 225, 255), (cx - S(5), cy - S(6), S(4), S(16)), border_radius=2)
    elif name == "Бутерброд":
        pygame.draw.ellipse(surf, (210, 160, 90), (cx - S(17), cy - S(10), S(34), S(12)))
        pygame.draw.rect(surf, (90, 180, 70), (cx - S(16), cy - S(1), S(32), S(4)))
        pygame.draw.rect(surf, (230, 120, 120), (cx - S(15), cy + S(3), S(30), S(4)))
        pygame.draw.ellipse(surf, (200, 150, 80), (cx - S(17), cy + S(5), S(34), S(9)))
    elif name == "Ліхтарик":
        pygame.draw.polygon(surf, (255, 240, 150), [(cx + S(4), cy - S(5)), (cx + S(20), cy - S(14)), (cx + S(20), cy + S(14)), (cx + S(4), cy + S(5))])
        pygame.draw.rect(surf, (80, 80, 90), (cx - S(16), cy - S(4), S(18), S(8)), border_radius=2)
        pygame.draw.rect(surf, (120, 120, 130), (cx, cy - S(6), S(6), S(12)))
    elif name == "Фотоапарат":
        pygame.draw.rect(surf, (50, 50, 55), (cx - S(16), cy - S(9), S(32), S(20)), border_radius=S(4))
        pygame.draw.rect(surf, (50, 50, 55), (cx - S(6), cy - S(13), S(10), S(5)))
        pygame.draw.circle(surf, (150, 160, 180), (cx, cy + S(1)), S(7))
        pygame.draw.circle(surf, (30, 40, 70), (cx, cy + S(1)), S(4))
    elif name == "Аптечка":
        pygame.draw.rect(surf, (245, 245, 245), (cx - S(16), cy - S(12), S(32), S(24)), border_radius=S(4))
        pygame.draw.rect(surf, (220, 40, 40), (cx - S(3), cy - S(9), S(6), S(18)))
        pygame.draw.rect(surf, (220, 40, 40), (cx - S(9), cy - S(3), S(18), S(6)))
    else:  # артефакти з локацій — кристал
        col = {"Мармуровий кристал": (240, 170, 200), "Скарб везучості": (250, 210, 60),
               "Сльоза Лемури": (130, 200, 255), "Золотий мухомор": (255, 180, 40)}.get(name, (200, 200, 255))
        pts = [(cx, cy - S(16)), (cx + S(12), cy - S(4)), (cx, cy + S(16)), (cx - S(12), cy - S(4))]
        pygame.draw.polygon(surf, col, pts)
        pygame.draw.polygon(surf, (255, 255, 255), [(cx, cy - S(16)), (cx + S(4), cy - S(4)), (cx, cy + S(16)), (cx - S(4), cy - S(4))], 1)


# ------------------------------------------------------------------------
# ДІАЛОГ
# ------------------------------------------------------------------------


class Dialog:
    """
    Модальне вікно.
    - options: список варіантів -> on_choice(index)
    - text_input=True: поле вводу -> on_choice(text)
    - без варіантів: Enter закриває -> on_close()
    """

    def __init__(self, title, text, options=None, on_choice=None,
                 text_input=False, on_close=None, color=C_ACCENT):
        self.title = title
        self.text = text
        self.options = options or []
        self.on_choice = on_choice
        self.text_input = text_input
        self.on_close = on_close
        self.color = color
        self.input_value = ""
        self.buttons = []


# ------------------------------------------------------------------------
# ГРА
# ------------------------------------------------------------------------


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Jumanji in Ukraine")
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        self.clock = pygame.time.Clock()
        pygame.key.set_repeat(220, 110)

        self.f_title = load_font(54, bold=True)
        self.f_big = load_font(30, bold=True)
        self.f_mid = load_font(21, bold=True)
        self.f_text = load_font(18)
        self.f_small = load_font(15)

        self.t = 0.0
        self.particles = []
        self.floaters = []
        self.leaves = [[random.uniform(0, WIN_W), random.uniform(0, WIN_H), random.uniform(0.3, 1.2),
                        random.uniform(0, 6.28)] for _ in range(40)]
        self.player_name = ""
        self.running = True
        self.go_intro()

    # ---------------- переходи між сценами ----------------

    def go_intro(self):
        self.scene = "intro"
        self.dialog = None

    def go_name(self):
        self.scene = "name"
        self.name_input = self.player_name
        self.name_error = ""

    def start_game(self, name):
        self.player_name = name
        self.state = new_state(name)
        self.grid = build_map()
        self.map_surface = self.render_static_map()
        r, c = self.state["position"]
        self.player_px = [MAP_X + c * TILE, MAP_Y + r * TILE]
        self.facing = "s"
        self.shake = 0
        self.prev_score, self.prev_hp = 0, 100
        self.end_status = None
        self.chest_sel = 0
        self.scene = "chest"
        self.dialog = None

    def finish(self, status):
        self.end_status = status
        label = {"win": "Перемога", "extra_win": "Магічна перемога", "lose": "Поразка"}[status]
        save_result(self.state, label)
        self.leaderboard = load_leaderboard()
        self.scene = "end"
        self.dialog = None
        self.particles.clear()

    # ---------------- карта ----------------

    def render_static_map(self):
        surf = pygame.Surface((WIDTH * TILE, HEIGHT * TILE))
        rnd = random.Random(42)
        for r in range(HEIGHT):
            for c in range(WIDTH):
                x, y = c * TILE, r * TILE
                cell = self.grid[r][c]
                if cell == BORDER:
                    draw_border(surf, x, y)
                    continue
                draw_grass(surf, x, y, rnd.randint(-8, 8) + (6 if (r + c) % 2 else 0))
                if cell == TREE:
                    draw_tree(surf, x, y)
                elif cell == BUSH:
                    draw_bush(surf, x, y)
        return surf

    def player_screen_pos(self):
        return self.player_px[0] + TILE // 2, self.player_px[1]

    # ---------------- дії гравця ----------------

    def move(self, direction):
        r, c = self.state["position"]
        dr, dc = {"w": (-1, 0), "s": (1, 0), "a": (0, -1), "d": (0, 1)}[direction]
        nr, nc = r + dr, c + dc
        self.facing = direction
        if not (0 <= nr < HEIGHT and 0 <= nc < WIDTH):
            self.state["health"] = 0
            return
        if self.grid[nr][nc] == BORDER:
            self.state["health"] -= 100
            self.shake = 18
            self.dialog = Dialog("Тут стіна!", "Ти врізався в гранітну стіну. -100 здоров'я.", color=C_RED)
            return
        self.state["position"] = (nr, nc)
        for _ in range(4):
            self.particles.append([self.player_px[0] + TILE / 2, self.player_px[1] + TILE - 6,
                                   random.uniform(-1, 1), random.uniform(-1.2, -0.2), 25, (140, 120, 80), 3])

    def interact(self):
        r, c = self.state["position"]
        loc_id = location_at(r, c)
        handlers = {0: self.event_stones, 1: self.event_cave, 2: self.event_fortress,
                    3: self.event_lake, 4: self.event_mountains, 5: self.event_portal}
        if loc_id is None:
            self.dialog = Dialog("Джунглі", "Тут немає з ким чи чим взаємодіяти.")
        else:
            handlers[loc_id]()

    # ---------------- події локацій ----------------

    def event_stones(self):
        self.dialog = Dialog("Кам'яні Могили", "Сундук уже порожній, тут більше немає предметів.")

    def event_cave(self):
        s = self.state
        if 1 in s["visited"]:
            self.dialog = Dialog("Мармурова печера", "Кажан Гриць мовчки дивиться на тебе. Тут уже нічого не лишилось.")
            return

        def answer(i):
            s["visited"].add(1)
            if i == 0:
                s["score"] += 20
                s["inventory"].append(LOCATIONS[1]["item"])
                self.dialog = Dialog("Правильно!", f"Роман-Кош — 1545 м. +20 балів.\nОтримано: {LOCATIONS[1]['item']}", color=C_GREEN)
            else:
                s["health"] -= 100
                self.dialog = Dialog("Неправильно!", "Печера обвалилась... -100 здоров'я.", color=C_RED)

        self.dialog = Dialog("Кажан Гриць", "Кажан вилітає назустріч і шепоче загадку:\n\n"
                             "Чи є висота Роман-Кош вищою за 1500 метрів?",
                             options=["Так", "Ні"], on_choice=answer)

    def event_fortress(self):
        s = self.state

        def roll(_):
            if random.randint(0, 1) == 1:
                s["score"] -= 10
                s["health"] -= 20
                self.dialog = Dialog("Не пощастило!", "-10 балів, -20 здоров'я.", color=C_RED)
            else:
                s["score"] += 20
                s["health"] -= 15
                item = LOCATIONS[2]["item"]
                if item not in s["inventory"]:
                    s["inventory"].append(item)
                self.dialog = Dialog("Пощастило!", f"+20 балів, -15 здоров'я.\nОтримано предмет: {item}", color=C_GOLD)

        self.dialog = Dialog("Тамтешній житель", "Житель фортеці пропонує ризикнути на удачу...\n"
                             "Підкинемо монетку?", options=["Підкинути монетку"], on_choice=roll, color=C_GOLD)

    def event_lake(self):
        s = self.state
        if 3 in s["visited"]:
            self.dialog = Dialog("Лемура", "Лемура дрімає на березі. Тут ти вже все дізнався.")
            return

        questions = [
            ("Озеро Синевир — найглибше озеро в Україні?", 1),  # ні: найглибше — Світязь
            ("У Лемурійському озері водяться акули?", 1),
            ("Озеро Синевир знаходиться в Карпатах?", 0),
        ]

        def ask(k):
            if k == len(questions):
                s["inventory"].append(LOCATIONS[3]["item"])
                s["visited"].add(3)
                self.dialog = Dialog("Лемура", f"Лемура усміхається і дарує тобі подарунок.\nОтримано: {LOCATIONS[3]['item']}", color=C_PINK)
                return
            q, correct = questions[k]

            def on_answer(i):
                if i == correct:
                    s["score"] += 10
                    self.dialog = Dialog("Правильно!", "+10 балів", color=C_GREEN, on_close=lambda: ask(k + 1))
                else:
                    s["health"] -= 20
                    s["score"] -= 5
                    self.dialog = Dialog("Неправильно!", "-20 здоров'я, -5 балів", color=C_RED, on_close=lambda: ask(k + 1))

            self.dialog = Dialog(f"Лемура — питання {k + 1}/3", q, options=["Так", "Ні"], on_choice=on_answer, color=C_PINK)

        self.dialog = Dialog("Лемура", "Лемура виринає з рожевої води і пропонує перевірити твої знання.",
                             color=C_PINK, on_close=lambda: ask(0))

    def event_mountains(self):
        s = self.state
        if 4 in s["visited"]:
            self.dialog = Dialog("Живчик", "Живчик уже допоміг тобі раніше.")
            return
        bonus = ""
        if not s["zhivchyk_used"]:
            s["health"] += 10
            s["zhivchyk_used"] = True
            bonus = "Живчик ділиться силою! +10 здоров'я.\n\n"

        def answer(text):
            s["visited"].add(4)
            if text.strip().lower().startswith("львів"):
                s["score"] += 30
                s["inventory"].append(LOCATIONS[4]["item"])
                self.dialog = Dialog("Правильно!", f"+30 балів. Отримано предмет: {LOCATIONS[4]['item']}", color=C_GREEN)
            else:
                s["health"] = 0
                self.dialog = Dialog("Неправильно...", "Гори не пробачають помилок.", color=C_RED)

        self.dialog = Dialog("Живчик", bonus + "Живчик посміхається і запитує:\nУ якій області знаходиться Славське?",
                             text_input=True, on_choice=answer)

    def event_portal(self):
        s = self.state
        if 5 in s["visited"]:
            self.dialog = Dialog("Портал", "Портал згас. Його магія вже використана.")
            return
        s["score"] += 100
        s["visited"].add(5)
        cx, cy = self.player_screen_pos()
        for _ in range(80):
            a = random.uniform(0, 6.28)
            v = random.uniform(1, 5)
            self.particles.append([cx, cy + 20, math.cos(a) * v, math.sin(a) * v, 60, (120, 255, 160), 4])
        self.dialog = Dialog("Таємний портал", "Портал засвічується магічним світлом!\n+100 балів! Ти знайшов таємний шлях до перемоги!", color=C_GREEN)

    # ---------------- обробка вводу ----------------

    def close_dialog_with(self, fn, *args):
        self.dialog = None
        if fn:
            fn(*args)

    def handle_dialog_event(self, e):
        d = self.dialog
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, rect in enumerate(d.buttons):
                if rect.collidepoint(e.pos):
                    if d.options:
                        self.close_dialog_with(d.on_choice, i)
                    elif d.text_input:
                        self.close_dialog_with(d.on_choice, d.input_value)
                    else:
                        self.close_dialog_with(d.on_close)
                    return
        if e.type != pygame.KEYDOWN:
            return
        if d.text_input:
            if e.key == pygame.K_RETURN and d.input_value.strip():
                self.close_dialog_with(d.on_choice, d.input_value)
            elif e.key == pygame.K_BACKSPACE:
                d.input_value = d.input_value[:-1]
            elif e.unicode and e.unicode.isprintable() and len(d.input_value) < 24:
                d.input_value += e.unicode
        elif d.options:
            if e.unicode and e.unicode.isdigit():
                i = int(e.unicode) - 1
                if 0 <= i < len(d.options):
                    self.close_dialog_with(d.on_choice, i)
            elif e.key == pygame.K_RETURN and len(d.options) == 1:
                self.close_dialog_with(d.on_choice, 0)
        elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_ESCAPE):
            self.close_dialog_with(d.on_close)

    def handle_event(self, e):
        if e.type == pygame.QUIT:
            self.running = False
            return
        if self.dialog:
            self.handle_dialog_event(e)
            return

        if self.scene == "intro":
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE) or \
                    e.type == pygame.MOUSEBUTTONDOWN:
                self.go_name()
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.running = False

        elif self.scene == "name":
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN:
                    if self.name_input.strip():
                        self.start_game(self.name_input.strip())
                    else:
                        self.name_error = "Введи адекватне ім'я"
                elif e.key == pygame.K_BACKSPACE:
                    self.name_input = self.name_input[:-1]
                elif e.key == pygame.K_ESCAPE:
                    self.running = False
                elif e.unicode and e.unicode.isprintable() and len(self.name_input) < 18:
                    self.name_input += e.unicode
                    self.name_error = ""

        elif self.scene == "chest":
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_LEFT, pygame.K_a):
                    self.chest_sel = (self.chest_sel - 1) % len(ALL_ITEMS)
                elif e.key in (pygame.K_RIGHT, pygame.K_d):
                    self.chest_sel = (self.chest_sel + 1) % len(ALL_ITEMS)
                elif e.unicode and e.unicode in "1234567":
                    self.chest_sel = int(e.unicode) - 1
                    self.take_chest_item()
                elif e.key == pygame.K_RETURN:
                    self.take_chest_item()
            elif e.type == pygame.MOUSEMOTION:
                for i, r in enumerate(self.chest_rects()):
                    if r.collidepoint(e.pos):
                        self.chest_sel = i
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i, r in enumerate(self.chest_rects()):
                    if r.collidepoint(e.pos):
                        self.chest_sel = i
                        self.take_chest_item()

        elif self.scene == "map":
            if e.type == pygame.KEYDOWN:
                keymap = {pygame.K_w: "w", pygame.K_UP: "w", pygame.K_s: "s", pygame.K_DOWN: "s",
                          pygame.K_a: "a", pygame.K_LEFT: "a", pygame.K_d: "d", pygame.K_RIGHT: "d"}
                if e.key in keymap:
                    self.move(keymap[e.key])
                elif e.key == pygame.K_e:
                    self.interact()
                elif e.key == pygame.K_i:
                    self.scene = "inventory"
                elif e.key in (pygame.K_q, pygame.K_ESCAPE):
                    self.running = False

        elif self.scene == "inventory":
            if e.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self.scene = "map"

        elif self.scene == "end":
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.go_name()
                elif e.key in (pygame.K_ESCAPE, pygame.K_q):
                    self.running = False

    def take_chest_item(self):
        name, pts, msg = ALL_ITEMS[self.chest_sel]
        self.state["inventory"].append(name)
        self.state["score"] += pts
        if pts > 0:
            pts_txt = f"Отримано +{pts} балів!"
        elif pts < 0:
            pts_txt = f"Втрачено {pts} балів!"
        else:
            pts_txt = "Бали не змінились."
        self.scene = "map"
        self.prev_score = 0
        self.dialog = Dialog(f"Ти береш: {name}", f"{msg}\n{pts_txt}",
                             color=C_GREEN if pts > 0 else C_RED if pts < 0 else C_ACCENT)

    def chest_rects(self):
        w, h, gap = 140, 190, 14
        total = len(ALL_ITEMS) * w + (len(ALL_ITEMS) - 1) * gap
        x0 = (WIN_W - total) // 2
        return [pygame.Rect(x0 + i * (w + gap), 260, w, h) for i in range(len(ALL_ITEMS))]

    # ---------------- оновлення ----------------

    def update(self, dt):
        self.t += dt
        for lf in self.leaves:
            lf[1] += lf[2]
            lf[0] += math.sin(self.t + lf[3]) * 0.6
            if lf[1] > WIN_H:
                lf[0], lf[1] = random.uniform(0, WIN_W), -10

        for p in self.particles:
            p[0] += p[2]
            p[1] += p[3]
            p[3] += 0.05
            p[4] -= 1
        self.particles = [p for p in self.particles if p[4] > 0]

        for f in self.floaters:
            f["y"] -= 0.7
            f["life"] -= 1
        self.floaters = [f for f in self.floaters if f["life"] > 0]

        if self.scene == "map":
            r, c = self.state["position"]
            tx, ty = MAP_X + c * TILE, MAP_Y + r * TILE
            self.player_px[0] += (tx - self.player_px[0]) * 0.3
            self.player_px[1] += (ty - self.player_px[1]) * 0.3
            if self.shake:
                self.shake -= 1

            if self.dialog is None:
                # плаваючі цифри змін балів/здоров'я
                ds = self.state["score"] - self.prev_score
                dh = self.state["health"] - self.prev_hp
                cx, cy = self.player_screen_pos()
                if ds:
                    self.floaters.append({"text": f"{ds:+d} ★", "x": cx, "y": cy - 10, "life": 80,
                                          "color": C_GOLD if ds > 0 else C_RED})
                if dh:
                    self.floaters.append({"text": f"{dh:+d} ♥", "x": cx, "y": cy + 12, "life": 80,
                                          "color": C_GREEN if dh > 0 else C_RED})
                self.prev_score, self.prev_hp = self.state["score"], self.state["health"]

                status = check_end(self.state)
                if status:
                    self.finish(status)

        if self.scene == "end" and self.end_status != "lose" and random.random() < 0.5:
            self.particles.append([random.uniform(0, WIN_W), -5, random.uniform(-1, 1), random.uniform(1, 3), 240,
                                   random.choice([C_GOLD, C_PINK, C_GREEN, (120, 180, 255)]), 4])

    # ---------------- малювання ----------------

    def draw_background(self, tint=(18, 50, 30)):
        for y in range(0, WIN_H, 6):
            k = y / WIN_H
            col = (int(tint[0] * (1 - k) + 8 * k), int(tint[1] * (1 - k) + 18 * k), int(tint[2] * (1 - k) + 12 * k))
            pygame.draw.rect(self.screen, col, (0, y, WIN_W, 6))
        for x, y, sp, ph in self.leaves:
            ang = self.t * 2 + ph
            pts = [(x + math.cos(ang) * 6, y + math.sin(ang) * 3), (x - math.cos(ang) * 6, y - math.sin(ang) * 3)]
            pygame.draw.line(self.screen, (60, 130 + int(sp * 40), 70), pts[0], pts[1], 3)

    def draw_particles(self):
        for p in self.particles:
            pygame.draw.circle(self.screen, p[5], (int(p[0]), int(p[1])), max(1, int(p[6] * min(1, p[4] / 20))))

    def draw_intro(self):
        self.draw_background()
        draw_text(self.screen, "Jumanji in Ukraine", self.f_title, C_GOLD, (WIN_W // 2, 70), center=True)
        draw_text(self.screen, "пригода серед чудес України", self.f_mid, C_ACCENT, (WIN_W // 2, 115), center=True)

        story = ("Друже мандрівнику! Ти прокидаєшся серед гранітних брил, що сягають неба. "
                 "Це — Кам'яні Могили, одне з найзагадковіших місць України. Колись тут було море, "
                 "а тепер — кам'яний хаос, де час зупинився.\n\n"
                 "У твоїй руці стара мапа, а на ній написи: «Збери сльози землі, що розкидані від "
                 "сходу до заходу, і відроди силу, яку давно поховали».\n\n"
                 "Перед тобою 5 шляхів до артефактів. Кожен крок може стати останнім, але без дії — "
                 "ти назавжди залишишся тут, між каменями.")
        rect = pygame.Rect(WIN_W // 2 - 420, 160, 840, 300)
        panel(self.screen, rect)
        y = rect.y + 20
        for line in wrap_text(story, self.f_text, rect.w - 50):
            draw_text(self.screen, line, self.f_text, C_TEXT, (rect.x + 25, y))
            y += 25

        rules = pygame.Rect(WIN_W // 2 - 420, 480, 840, 140)
        panel(self.screen, rules)
        draw_text(self.screen, "ПРАВИЛА", self.f_mid, C_GOLD, (rules.x + 25, rules.y + 14))
        items = [("W A S D / стрілки", "рух"), ("E", "взаємодія з локацією"),
                 ("I", "інвентар"), ("Q", "вихід"),
                 ("Мета", "набрати рівно 100 балів"), ("Обережно", "стіни забирають 100 ❤")]
        for i, (k, v) in enumerate(items):
            x = rules.x + 25 + (i % 2) * 410
            y = rules.y + 50 + (i // 2) * 28
            draw_text(self.screen, k, self.f_text, C_ACCENT, (x, y))
            draw_text(self.screen, "— " + v, self.f_text, C_TEXT, (x + 180, y))

        a = int(155 + 100 * math.sin(self.t * 4))
        draw_text(self.screen, "Натисни Enter, щоб почати", self.f_mid, (a, a, a), (WIN_W // 2, 660), center=True)

    def draw_name(self):
        self.draw_background()
        draw_text(self.screen, "ЛАСКАВО ПРОСИМО", self.f_title, C_GOLD, (WIN_W // 2, 140), center=True)
        lines = ["Ти стоїш на порозі великої пригоди...",
                 "Попереду на тебе чекають загадкові місця України,",
                 "небезпечні випробування та стародавні артефакти.",
                 "", "Але спершу назви своє ім'я, мандрівнику."]
        for i, l in enumerate(lines):
            draw_text(self.screen, l, self.f_text, C_TEXT, (WIN_W // 2, 220 + i * 28), center=True)
        box = pygame.Rect(WIN_W // 2 - 220, 400, 440, 60)
        panel(self.screen, box, border=C_GOLD)
        cursor = "|" if int(self.t * 2) % 2 == 0 else " "
        draw_text(self.screen, self.name_input + cursor, self.f_big, C_TEXT, box.center, center=True)
        if self.name_error:
            draw_text(self.screen, self.name_error, self.f_text, C_RED, (WIN_W // 2, 485), center=True)
        draw_text(self.screen, "Enter — підтвердити", self.f_small, C_MUTED, (WIN_W // 2, 520), center=True)

    def draw_chest(self):
        self.draw_background((50, 40, 20))
        # сундук
        cx = WIN_W // 2
        pygame.draw.rect(self.screen, (110, 70, 35), (cx - 90, 120, 180, 90), border_radius=10)
        pygame.draw.rect(self.screen, (140, 90, 45), (cx - 95, 95, 190, 40), border_radius=14)
        pygame.draw.rect(self.screen, (200, 170, 60), (cx - 12, 125, 24, 30), border_radius=4)
        glow = pygame.Surface((300, 120), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (255, 220, 120, 60 + int(30 * math.sin(self.t * 3))), glow.get_rect())
        self.screen.blit(glow, (cx - 150, 60))
        draw_text(self.screen, "Ти знайшов старий дерев'яний сундук!", self.f_big, C_GOLD, (cx, 40), center=True)
        draw_text(self.screen, "Всередині кілька речей, але взяти можна лише ОДНУ", self.f_text, C_TEXT, (cx, 232), center=True)

        for i, r in enumerate(self.chest_rects()):
            sel = i == self.chest_sel
            rr = r.move(0, -8 if sel else 0)
            panel(self.screen, rr, color=(60, 50, 30) if sel else C_PANEL, border=C_GOLD if sel else C_PANEL_LIGHT)
            draw_text(self.screen, str(i + 1), self.f_mid, C_GOLD, (rr.x + 12, rr.y + 8))
            draw_item_icon(self.screen, ALL_ITEMS[i][0], rr.centerx, rr.y + 75, 1.3)
            for j, line in enumerate(wrap_text(ALL_ITEMS[i][0], self.f_text, rr.w - 16)):
                draw_text(self.screen, line, self.f_text, C_TEXT, (rr.centerx, rr.y + 135 + j * 22), center=True)
        draw_text(self.screen, "← → / 1-7 / мишка — обрати,  Enter — взяти", self.f_text, C_MUTED, (cx, 500), center=True)

    def draw_map_scene(self):
        self.screen.fill(C_BG)
        s = self.state
        off = (random.randint(-5, 5), random.randint(-5, 5)) if self.shake else (0, 0)

        # верхня панель
        draw_text(self.screen, "Jumanji in Ukraine", self.f_big, C_GOLD, (MAP_X, 18))
        draw_text(self.screen, "Шукай Серце Джунглів! Потрібно набрати рівно 100 балів.",
                  self.f_text, C_MUTED, (MAP_X + 320, 28))

        # карта
        frame = pygame.Rect(MAP_X - 6 + off[0], MAP_Y - 6 + off[1], WIDTH * TILE + 12, HEIGHT * TILE + 12)
        pygame.draw.rect(self.screen, (10, 20, 14), frame, border_radius=10)
        self.screen.blit(self.map_surface, (MAP_X + off[0], MAP_Y + off[1]))
        for loc in LOCATIONS_LIST:
            draw_location(self.screen, loc["id"], MAP_X + loc["col"] * TILE + off[0],
                          MAP_Y + loc["row"] * TILE + off[1], self.t, loc["id"] in s["visited"])

        # підсвітка сусідніх клітинок
        r, c = s["position"]
        hl = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        hl.fill((255, 255, 255, 25))
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < HEIGHT and 0 <= nc < WIDTH:
                col = (255, 60, 60, 60) if self.grid[nr][nc] == BORDER else (255, 255, 255, 25)
                hl.fill(col)
                self.screen.blit(hl, (MAP_X + nc * TILE + off[0], MAP_Y + nr * TILE + off[1]))

        draw_player(self.screen, self.player_px[0] + off[0], self.player_px[1] + off[1], self.t, self.facing)
        self.draw_particles()

        # підказка над локацією
        loc_id = location_at(r, c)
        if loc_id is not None and self.dialog is None:
            tip = f"E — {LOCATIONS[loc_id]['name'].title()}"
            img = self.f_small.render(tip, True, C_TEXT)
            box = img.get_rect(midbottom=(int(self.player_px[0] + TILE / 2), int(self.player_px[1] - 8)))
            box.clamp_ip(pygame.Rect(MAP_X, MAP_Y, WIDTH * TILE, HEIGHT * TILE))
            pygame.draw.rect(self.screen, (0, 0, 0), box.inflate(12, 6), border_radius=6)
            self.screen.blit(img, box)

        for f in self.floaters:
            img = self.f_mid.render(f["text"], True, f["color"])
            img.set_alpha(min(255, f["life"] * 5))
            self.screen.blit(img, img.get_rect(center=(f["x"], f["y"])))

        self.draw_sidebar(loc_id)

        draw_text(self.screen, "WASD — рух   E — взаємодія   I — інвентар   Q — вихід",
                  self.f_small, C_MUTED, (MAP_X, MAP_Y + HEIGHT * TILE + 16))

    def draw_sidebar(self, loc_id):
        s = self.state
        x, w = SIDE_X, WIN_W - SIDE_X - 20
        p = pygame.Rect(x, MAP_Y - 6, w, HEIGHT * TILE + 12)
        panel(self.screen, p)
        y = p.y + 16
        draw_text(self.screen, s["name"], self.f_big, C_TEXT, (x + 18, y))
        y += 48

        hp = max(0, s["health"])
        draw_text(self.screen, f"Здоров'я  {hp}", self.f_text, C_TEXT, (x + 18, y))
        y += 24
        bar(self.screen, pygame.Rect(x + 18, y, w - 36, 18), hp, 110, C_RED)
        y += 30
        draw_text(self.screen, f"Бали  {s['score']} / 100", self.f_text, C_TEXT, (x + 18, y))
        y += 24
        bar(self.screen, pygame.Rect(x + 18, y, w - 36, 18), max(0, s["score"]), 120, C_GOLD, marker=100)
        y += 34

        pygame.draw.line(self.screen, C_PANEL_LIGHT, (x + 14, y), (x + w - 14, y), 2)
        y += 12
        if loc_id is not None:
            loc = LOCATIONS[loc_id]
            draw_text(self.screen, loc["name"], self.f_mid, C_ACCENT, (x + 18, y))
            y += 30
            draw_text(self.screen, "NPC: " + (loc["npc"] or "відсутні"), self.f_small, C_MUTED, (x + 18, y))
            y += 24
            for line in wrap_text(loc["about"], self.f_small, w - 36)[:7]:
                draw_text(self.screen, line, self.f_small, C_TEXT, (x + 18, y), shadow=False)
                y += 19
        else:
            draw_text(self.screen, "ДЖУНГЛІ", self.f_mid, C_ACCENT, (x + 18, y))
            y += 30
            draw_text(self.screen, "Навколо лише дерева та кущі...", self.f_small, C_MUTED, (x + 18, y))
            y += 24
        y += 10

        pygame.draw.line(self.screen, C_PANEL_LIGHT, (x + 14, y), (x + w - 14, y), 2)
        y += 12
        draw_text(self.screen, "Інвентар", self.f_mid, C_GOLD, (x + 18, y))
        y += 32
        if not s["inventory"]:
            draw_text(self.screen, "Порожньо...", self.f_small, C_MUTED, (x + 18, y))
        for i, item in enumerate(s["inventory"][:6]):
            draw_item_icon(self.screen, item, x + 34, y + 14, 0.55)
            draw_text(self.screen, item, self.f_small, C_TEXT, (x + 58, y + 5))
            y += 32

        # відвідані локації
        yb = p.bottom - 36
        draw_text(self.screen, "Локації:", self.f_small, C_MUTED, (x + 18, yb))
        for i in range(1, 6):
            col = C_GREEN if i in s["visited"] else (70, 80, 70)
            pygame.draw.circle(self.screen, col, (x + 110 + (i - 1) * 26, yb + 9), 8)

    def draw_inventory(self):
        self.draw_map_scene()
        dim = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 160))
        self.screen.blit(dim, (0, 0))
        inv = self.state["inventory"]
        rect = pygame.Rect(0, 0, 560, 140 + max(1, len(inv)) * 56)
        rect.center = (WIN_W // 2, WIN_H // 2)
        panel(self.screen, rect, border=C_GOLD)
        draw_text(self.screen, f"Інвентар мандрівника {self.state['name']}", self.f_mid, C_GOLD, (rect.centerx, rect.y + 30), center=True)
        y = rect.y + 70
        if not inv:
            draw_text(self.screen, "Порожньо...", self.f_text, C_MUTED, (rect.centerx, y + 20), center=True)
        for i, item in enumerate(inv):
            draw_item_icon(self.screen, item, rect.x + 60, y + 24, 0.8)
            draw_text(self.screen, f"{i + 1}. {item}", self.f_text, C_TEXT, (rect.x + 100, y + 12))
            y += 56
        draw_text(self.screen, "Будь-яка клавіша — закрити", self.f_small, C_MUTED, (rect.centerx, rect.bottom - 24), center=True)

    def draw_dialog(self):
        d = self.dialog
        dim = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 150))
        self.screen.blit(dim, (0, 0))
        lines = wrap_text(d.text, self.f_text, 560)
        h = 120 + len(lines) * 26 + (70 if d.options or d.text_input else 40)
        rect = pygame.Rect(0, 0, 640, h)
        rect.center = (WIN_W // 2, WIN_H // 2)
        panel(self.screen, rect, border=d.color, alpha=250)
        pygame.draw.rect(self.screen, d.color, (rect.x, rect.y, rect.w, 8), border_top_left_radius=14, border_top_right_radius=14)
        draw_text(self.screen, d.title, self.f_big, d.color, (rect.centerx, rect.y + 40), center=True)
        y = rect.y + 80
        for line in lines:
            draw_text(self.screen, line, self.f_text, C_TEXT, (rect.centerx, y), center=True)
            y += 26
        y += 14
        d.buttons = []
        mouse = pygame.mouse.get_pos()
        if d.options:
            bw = 200 if len(d.options) > 1 else 280
            total = len(d.options) * bw + (len(d.options) - 1) * 20
            bx = rect.centerx - total // 2
            for i, opt in enumerate(d.options):
                b = pygame.Rect(bx + i * (bw + 20), y, bw, 46)
                hover = b.collidepoint(mouse)
                pygame.draw.rect(self.screen, d.color if hover else C_PANEL_LIGHT, b, border_radius=10)
                label = f"{i + 1}. {opt}" if len(d.options) > 1 else opt
                draw_text(self.screen, label, self.f_mid, (20, 20, 20) if hover else C_TEXT, b.center, center=True)
                d.buttons.append(b)
        elif d.text_input:
            b = pygame.Rect(rect.centerx - 200, y, 400, 46)
            pygame.draw.rect(self.screen, (15, 25, 18), b, border_radius=8)
            pygame.draw.rect(self.screen, d.color, b, 2, border_radius=8)
            cursor = "|" if int(self.t * 2) % 2 == 0 else " "
            draw_text(self.screen, d.input_value + cursor, self.f_mid, C_TEXT, b.center, center=True)
            draw_text(self.screen, "Enter — відповісти", self.f_small, C_MUTED, (rect.centerx, b.bottom + 14), center=True)
        else:
            draw_text(self.screen, "Enter — продовжити", self.f_small, C_MUTED, (rect.centerx, y + 6), center=True)
            d.buttons.append(rect)

    def draw_end(self):
        s, st = self.state, self.end_status
        if st == "lose":
            self.draw_background((50, 15, 15))
            title, col = "ВИ ЗАГИНУЛИ", C_RED
            text = ("Ми так вірили в тебе. Ти пройшов такий довгий шлях, бачив степи, гори, печери... "
                    "Але доля розпорядилася інакше.\n\nУкраїна втратила ще одного героя сьогодні. "
                    "Твоя історія обірвалася на півдорозі.\n\nАле знаєш що? Кожна поразка — це лише початок нового шляху.")
        elif st == "extra_win":
            self.draw_background((40, 20, 70))
            title, col = "МАГІЧНА ПЕРЕМОГА", (190, 150, 255)
            text = ("Ти зробив неможливе! Ти не просто зібрав усі бонуси — ти перевершив саму долю!\n\n"
                    "За легендою, лише обраний міг пройти цей шлях. Але ти зробив це з такою легкістю й "
                    "мудрістю, що самі духи природи схилили голови перед тобою.\n\n"
                    "Ти назавжди залишишся в наших серцях, ВЕЛИКИЙ МАГЕ!")
        else:
            self.draw_background((60, 50, 10))
            title, col = "ПЕРЕМОГА!", C_GOLD
            text = (f"Ти знайшов всі потрібні матеріали і чуєш голос землі:\n\n«ДЯКУЮ, {s['name'].upper()}! "
                    "ТИ ЗІБРАВ РОЗКИДАНІ СКАРБИ УКРАЇНИ. ТЕПЕР ВОНА МАЄ СИЛУ ВІКІВ. ТИ ВРЯТУВАВ ЇЇ ВІД ЗАБУТТЯ.»\n\n"
                    "Твоє ім'я назавжди залишиться в легендах.")
        self.draw_particles()
        pulse = 1 + 0.04 * math.sin(self.t * 4)
        img = self.f_title.render(title, True, col)
        img = pygame.transform.rotozoom(img, 0, pulse)
        self.screen.blit(img, img.get_rect(center=(WIN_W // 2, 80)))
        draw_text(self.screen, f"{s['name']}  •  Бали: {s['score']}/100  •  Здоров'я: {max(0, s['health'])}",
                  self.f_mid, C_TEXT, (WIN_W // 2, 140), center=True)

        rect = pygame.Rect(WIN_W // 2 - 520, 180, 620, 340)
        panel(self.screen, rect)
        y = rect.y + 24
        for line in wrap_text(text, self.f_text, rect.w - 50):
            draw_text(self.screen, line, self.f_text, C_TEXT, (rect.x + 25, y))
            y += 26

        lb = pygame.Rect(rect.right + 20, 180, 400, 340)
        panel(self.screen, lb, border=C_GOLD)
        draw_text(self.screen, "Найкращі результати", self.f_mid, C_GOLD, (lb.centerx, lb.y + 28), center=True)
        y = lb.y + 64
        for i, (score, name, res) in enumerate(self.leaderboard):
            draw_text(self.screen, f"{i + 1}. {name[:14]}", self.f_text, C_TEXT, (lb.x + 22, y))
            draw_text(self.screen, f"{score}", self.f_text, C_GOLD, (lb.right - 70, y))
            draw_text(self.screen, res, self.f_small, C_MUTED, (lb.x + 44, y + 24))
            y += 52

        draw_text(self.screen, "Enter — спробувати ще раз      Esc — вийти", self.f_mid, C_TEXT,
                  (WIN_W // 2, 580), center=True)

    def draw(self):
        if self.scene == "intro":
            self.draw_intro()
        elif self.scene == "name":
            self.draw_name()
        elif self.scene == "chest":
            self.draw_chest()
        elif self.scene == "map":
            self.draw_map_scene()
        elif self.scene == "inventory":
            self.draw_inventory()
        elif self.scene == "end":
            self.draw_end()
        if self.dialog:
            self.draw_dialog()
        pygame.display.flip()

    # ---------------- головний цикл ----------------

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            for e in pygame.event.get():
                self.handle_event(e)
            self.update(dt)
            self.draw()
        pygame.quit()
        print("\nДякуємо за гру! До нових пригод по Україні!")


if __name__ == "__main__":
    try:
        Game().run()
    except KeyboardInterrupt:
        pygame.quit()
        sys.exit(0)