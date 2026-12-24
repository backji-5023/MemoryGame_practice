
import json, math, os, random, sys
from array import array
import pygame

# ───────── 설정값 (여기를 바꾸면 게임이 달라집니다) ─────────
W, H = 1100, 750                      # 기준 화면 크기 (창 크기에 맞춰 확대·축소)
LEVELS = {"쉬움": (4, 3, 60), "보통": (4, 4, 90), "어려움": (6, 6, 300)}  # 가로, 세로, 기준 시간(초)
MATCH_SCORE, COMBO_BONUS, TIME_BONUS = 100, 30, 10   # 성공, 연속 성공, 남은 1초당 점수
MISMATCH_WAIT = 1.0                   # 틀린 카드를 보여주는 시간(초)
RECORD_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "records.json")
INK, WHITE, GRAY = (38, 42, 66), (255, 255, 255), (112, 118, 140)
PLAYER_COLORS = [(214, 62, 88), (38, 112, 214)]

# 테마: 배경 위/아래, 카드 뒷면, 강조색
THEMES = {
    "과일": ((255, 236, 210), (255, 190, 180), (242, 100, 104), (232, 78, 100)),
    "우주": ((18, 22, 58), (58, 34, 94), (86, 78, 180), (118, 92, 230)),
    "도형": ((222, 244, 240), (170, 206, 236), (38, 140, 150), (20, 128, 140)),
}
C = dict(R=(228, 60, 70), O=(248, 146, 40), Y=(252, 206, 50), G=(96, 186, 76), D=(40, 124, 70),
         B=(52, 108, 210), S=(112, 196, 236), P=(142, 88, 190), K=(244, 130, 170), N=(140, 92, 56),
         W=(255, 255, 255), A=(158, 164, 180), X=(44, 46, 66), L=(196, 226, 90), M=(160, 36, 80))

# ───────── 그림 데이터 (100×100 좌표) ─────────
# c 원(x y 반지름) / o 고리(x y 반지름 두께) / e 타원(x y 폭 높이)
# r 사각형(x y 폭 높이 둥글기) / p 다각형(점들) / l 선(두께 점들)   두 번째 글자는 색
ART = {
    "과일": [
        "cR 37 56 26;cR 63 56 26;lN 6 50 36 56 12;eG 56 14 26 14",                    # 사과
        "pY 14 30 24 24 40 56 66 66 90 58 78 80 50 86 24 66;lN 7 14 30 20 16",        # 바나나
        "cP 34 36 13;cP 58 36 13;cP 46 54 13;cP 68 54 13;cP 34 62 13;cP 56 72 13;cP 46 88 10;lN 6 48 30 54 8",  # 포도
        "pR 14 24 86 24 50 90;cR 30 30 16;cR 50 30 18;cR 70 30 16;pD 24 20 50 4 76 20 50 30;cY 40 44 3;cY 60 44 3;cY 50 62 3",  # 딸기
        "pD 6 34 94 34 80 70 50 86 20 70;pR 16 34 84 34 74 62 50 75 26 62;cX 36 46 4;cX 52 58 4;cX 66 46 4",  # 수박
        "cO 50 56 36;pD 50 24 66 8 82 16 66 28;cN 50 26 4",                            # 오렌지
        "lD 5 30 62 54 14 70 60;cM 30 68 20;cM 70 68 20;cW 24 62 5;cW 64 62 5",        # 체리
        "eY 14 26 72 52;pY 6 52 22 40 22 64;pY 94 52 78 40 78 64;cW 36 42 5",          # 레몬
        "pD 50 40 24 6 44 24 50 2 56 24 76 6;eO 24 30 52 66;lN 3 30 46 68 86;lN 3 70 46 32 86",  # 파인애플
        "cK 38 56 27;cK 62 56 27;pK 22 70 50 94 78 70;lM 4 50 32 50 74;eG 50 14 30 16",  # 복숭아
        "cL 50 66 27;cL 50 40 17;lN 6 50 26 58 8",                                     # 배
        "cN 50 52 40;cL 50 52 33;cW 50 52 10;cX 50 32 3;cX 70 52 3;cX 50 72 3;cX 30 52 3;cX 64 38 3;cX 36 66 3;cX 36 38 3;cX 64 66 3",  # 키위
        "cN 50 52 40;cW 50 52 30;cA 38 46 5;cA 60 46 5;cA 50 66 5",                    # 코코넛
        "pO 30 32 70 32 50 94;pD 40 34 22 8 46 22 50 4 56 22 78 8 60 34;lN 3 38 50 52 50;lN 3 48 68 58 68",  # 당근
        "eP 30 36 44 58;pD 38 40 52 20 68 40 52 36;lD 7 52 24 62 8",                   # 가지
        "pR 14 58 30 38 70 38 86 58;pR 8 52 22 24 50 12 78 24 92 52;cW 34 32 6;cW 62 28 7;rN 38 56 24 34 8",  # 버섯
        "eY 34 14 32 74;pG 22 40 50 94 34 30;pG 78 40 50 94 66 30;lO 3 50 20 50 70",   # 옥수수
        "rD 44 8 12 22 4;eR 10 24 80 66;cW 30 44 7",                                   # 토마토
    ],
    "우주": [
        "cO 50 50 34;cY 50 50 14;eS 4 40 92 20;cO 50 36 18",                           # 고리 행성
        "cY 50 50 24;lO 6 50 4 50 18;lO 6 50 82 50 96;lO 6 4 50 18 50;lO 6 82 50 96 50;lO 6 18 18 28 28;lO 6 72 72 82 82;lO 6 82 18 72 28;lO 6 28 72 18 82",  # 태양
        "pY 62 8 36 18 22 46 30 74 56 90 82 80 56 70 44 50 48 26",                     # 초승달
        "pY 50 6 62 38 96 38 68 58 80 92 50 72 20 92 32 58 4 38 38 38",                # 별
        "pR 30 62 14 84 36 78;pR 70 62 86 84 64 78;pO 40 78 50 98 60 78;eA 32 6 36 78;cB 50 36 10",  # 로켓
        "eS 30 24 40 40;eA 6 46 88 28;cY 24 60 5;cY 50 64 5;cY 76 60 5",               # UFO
        "cB 50 50 40;eG 22 24 30 24;eG 48 52 28 30;eG 62 22 16 12",                    # 지구
        "pS 8 14 68 50 50 72;pY 24 8 76 46 62 56;cW 66 66 22;cS 66 66 12",             # 혜성
        "cG 50 54 34;cW 38 48 10;cW 62 48 10;cX 38 48 5;cX 62 48 5;lX 4 38 70 50 76 62 70;lG 5 34 26 24 8;lG 5 66 26 76 8",  # 외계인
        "cA 50 48 40;rX 24 30 52 34 16;cW 36 40 5;rA 30 82 40 12 4",                   # 우주 헬멧
        "rA 38 38 24 26 4;rB 4 40 30 22 2;rB 66 40 30 22 2;lA 4 50 38 50 16;cR 50 16 6",  # 인공위성
        "cR 50 50 36;cM 36 38 9;cM 64 60 12;cM 62 30 5;cM 36 68 6",                    # 화성
        "pA 20 30 48 12 78 24 90 56 70 84 36 88 12 62;cX 40 40 8;cX 64 62 10",         # 소행성
        "pS 50 2 58 42 98 50 58 58 50 98 42 58 2 50 42 42;cW 50 50 8",                 # 반짝별
        "pA 30 34 70 20 80 40 40 56;lA 6 52 50 34 92;lA 6 52 50 72 92;lA 6 52 50 52 92;cS 76 30 8",  # 망원경
        "oP 50 50 40 8;oK 50 50 27 7;oS 50 50 15 6;cW 50 50 5",                        # 은하
        "rA 26 34 48 42 8;cB 38 50 7;cB 62 50 7;rX 36 62 28 6 2;lA 5 50 34 50 14;cR 50 12 7;rA 30 78 12 16 2;rA 58 78 12 16 2",  # 로봇
        "lA 4 16 70 36 30 60 58 84 22;cY 16 70 8;cY 36 30 9;cY 60 58 7;cY 84 22 10",   # 별자리
    ],
    "도형": [
        "cR 50 50 38", "rB 14 14 72 72 4", "pG 50 8 92 86 8 86", "pP 50 4 90 50 50 96 10 50",
        "pO 50 6 94 40 78 92 22 92 6 40", "pS 28 12 72 12 94 50 72 88 28 88 6 50",
        "pY 50 6 62 38 96 38 68 58 80 92 50 72 20 92 32 58 4 38 38 38",
        "cK 32 36 22;cK 68 36 22;pK 11 44 50 92 89 44 50 34",
        "rD 38 8 24 84 4;rD 8 38 84 24 4", "oM 50 50 34 14", "lX 16 16 16 84 84;lX 16 16 84 84 16",
        "pN 6 80 30 20 94 20 70 80", "pB 30 20 70 20 94 82 6 82", "pR 6 36 54 36 54 14 94 50 54 86 54 64 6 64",
        "pY 60 4 18 58 44 58 36 96 82 38 54 38", "pP 8 82 8 40 30 58 50 16 70 58 92 40 92 82",
        "pS 50 6 80 50 82 70 68 90 50 94 32 90 18 70 20 50", "pG 8 14 92 14 50 50 92 86 8 86 50 50",
    ],
}


def draw_art(spec, size):
    """그림 데이터를 2배 크기로 그린 뒤 줄여서 부드럽게 만듭니다."""
    k = size * 2 / 100
    s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
    for part in spec.split(";"):
        head, *num = part.split()
        kind, col = head[0], C[head[1]]
        n = [float(v) * k for v in num]
        if kind == "c":
            pygame.draw.circle(s, col, n[:2], n[2])
        elif kind == "o":
            pygame.draw.circle(s, col, n[:2], n[2], int(n[3]))
        elif kind == "e":
            pygame.draw.ellipse(s, col, n)
        elif kind == "r":
            pygame.draw.rect(s, col, n[:4], border_radius=int(n[4]))
        elif kind == "p":
            pygame.draw.polygon(s, col, list(zip(n[::2], n[1::2])))
        else:  # 선: 첫 숫자는 두께
            pygame.draw.lines(s, col, False, list(zip(n[1::2], n[2::2])), int(n[0]))
    return pygame.transform.smoothscale(s, (size, size))


def make_sounds():
    """효과음을 코드로 생성. 오디오 장치가 없으면 소리 없이 진행합니다."""
    try:
        pygame.mixer.init(44100, -16, 1, 512)
        rate, _, ch = pygame.mixer.get_init()

        def tone(freqs, dur):
            data = array("h")
            for f in freqs:
                n = int(rate * dur)
                for i in range(n):
                    env = min(1, i / 200) * (1 - i / n)
                    data.extend([int(8000 * env * math.sin(2 * math.pi * f * i / rate))] * ch)
            return pygame.mixer.Sound(buffer=data.tobytes())

        return {"flip": tone([520], .07), "ok": tone([660, 880], .12),
                "no": tone([260, 190], .13), "win": tone([523, 659, 784, 1047], .16)}
    except (pygame.error, TypeError):
        return {}


def find_font():
    for name in ("malgungothic", "applesdgothicneo", "nanumgothic"):
        path = pygame.font.match_font(name)
        if path:
            return path
    for path in ("/System/Library/Fonts/AppleSDGothicNeo.ttc", "C:/Windows/Fonts/malgun.ttf",
                 "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"):
        if os.path.exists(path):
            return path
    return None


def load_records():
    try:
        with open(RECORD_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return {k: {"score": int(v["score"]), "time": float(v["time"])}
                for k, v in data.items() if k in LEVELS}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {}


class Card:
    def __init__(self, icon, rect):
        self.icon, self.rect = icon, rect
        self.flip, self.up, self.matched, self.shake = 0.0, False, False, 0.0

    def moving(self):
        return self.flip != float(self.up)

    def update(self, dt):
        step = dt / 0.25   # 뒤집기 0.25초
        self.flip = min(1, self.flip + step) if self.up else max(0, self.flip - step)
        self.shake = max(0, self.shake - dt)


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("짝 맞추기 메모리 게임")
        self.window = pygame.display.set_mode((W, H), pygame.RESIZABLE)
        self.screen = pygame.Surface((W, H))
        self.font_path, self.fonts, self.backs = find_font(), {}, {}
        self.sounds, self.sound_on = make_sounds(), True
        self.records = load_records()
        self.mode, self.level, self.theme, self.state = 1, "쉬움", "과일", "menu"
        self.buttons, self.particles, self.mouse = [], [], (-1, -1)
        self.clock = pygame.time.Clock()

    # ── 공통 그리기 ──
    def play(self, name):
        if self.sound_on and name in self.sounds:
            self.sounds[name].play()

    def text(self, msg, size, color, pos):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.Font(self.font_path, size)
        img = self.fonts[size].render(msg, True, color)
        self.screen.blit(img, img.get_rect(center=pos))

    def panel(self, rect, color=WHITE, radius=18):
        shadow = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 55), shadow.get_rect(), border_radius=radius)
        self.screen.blit(shadow, rect.move(0, 6))
        pygame.draw.rect(self.screen, color, rect, border_radius=radius)

    def button(self, label, x, y, w, h, action, selected=False, size=28):
        rect = pygame.Rect(x, y, w, h)
        shown = rect.move(0, -4) if rect.collidepoint(self.mouse) else rect
        self.panel(shown, THEMES[self.theme][3] if selected else WHITE)
        self.text(label, size, WHITE if selected else INK, shown.center)
        self.buttons.append((rect, action))

    def background(self):
        if self.theme not in self.backs:
            top, bottom = THEMES[self.theme][:2]
            bg = pygame.Surface((W, H))
            for y in range(H):
                t = y / H
                pygame.draw.line(bg, [a + (b - a) * t for a, b in zip(top, bottom)], (0, y), (W, y))
            rnd = random.Random(7)
            for _ in range(80):
                pygame.draw.circle(bg, WHITE, (rnd.randrange(W), rnd.randrange(H)), rnd.choice((1, 2, 3)))
            self.backs[self.theme] = bg
        self.screen.blit(self.backs[self.theme], (0, 0))

    # ── 게임 진행 ──
    def start(self):
        cols, rows, _ = LEVELS[self.level]
        size = min((620 - 12 * (rows - 1)) // rows, 150)
        left = (W - cols * size - 12 * (cols - 1)) // 2
        top = 110 + (620 - rows * size - 12 * (rows - 1)) // 2
        icons = random.sample(range(18), cols * rows // 2) * 2
        random.shuffle(icons)
        images = {i: draw_art(ART[self.theme][i], int(size * .74)) for i in set(icons)}
        self.images = images
        self.cards = [Card(icon, pygame.Rect(left + (n % cols) * (size + 12),
                      top + (n // cols) * (size + 12), size, size)) for n, icon in enumerate(icons)]
        self.picks, self.timer, self.judged = [], 0.0, False
        self.time, self.started, self.tries, self.combo = 0.0, False, 0, 0
        self.scores, self.turn, self.end_wait, self.new_record = [0, 0], 0, 0.0, False
        self.particles, self.state = [], "play"

    def set_state(self, **values):
        self.__dict__.update(values)

    def click_card(self, pos):
        # 판정 중이거나 뒤집히는 중에는 클릭을 무시
        if len(self.picks) >= 2 or self.end_wait or any(c.moving() for c in self.cards):
            return
        for c in self.cards:
            if c.rect.collidepoint(pos) and not c.up and not c.matched:
                c.up, self.started = True, True
                self.picks.append(c)
                self.timer, self.judged = 0.0, False
                self.play("flip")
                return

    def burst(self, x, y, count, speed):
        for _ in range(count):
            a, v = random.uniform(0, math.tau), random.uniform(speed * .3, speed)
            self.particles.append([x, y, math.cos(a) * v, math.sin(a) * v - 80,
                                   random.uniform(.7, 1.6), random.choice([C[k] for k in "RYGSKP"])])

    def update(self, dt):
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 260 * dt
            p[4] -= dt
        self.particles = [p for p in self.particles if p[4] > 0]
        if self.state != "play":
            return
        for c in self.cards:
            c.update(dt)
        if self.end_wait:
            self.end_wait -= dt
            if self.end_wait <= 0:
                self.state = "result"
            return
        if self.started and self.mode == 1:
            self.time += dt
        if len(self.picks) == 2:
            self.timer += dt
            a, b = self.picks
            if not self.judged and not b.moving():
                self.judged, self.timer = True, 0.0
                self.tries += 1
                if a.icon == b.icon:
                    a.matched = b.matched = True
                    self.play("ok")
                    for c in self.picks:
                        self.burst(*c.rect.center, 18, 150)
                    if self.mode == 1:
                        self.scores[0] += MATCH_SCORE + COMBO_BONUS * self.combo
                        self.combo += 1
                    else:
                        self.scores[self.turn] += 1
                    self.picks = []
                    if all(c.matched for c in self.cards):
                        self.finish()
                else:
                    a.shake = b.shake = .4
                    self.combo = 0
                    self.play("no")
            elif self.judged and self.timer >= MISMATCH_WAIT:
                a.up = b.up = False
                self.picks = []
                if self.mode == 2:
                    self.turn = 1 - self.turn

    def finish(self):
        self.end_wait = 1.2
        self.play("win")
        for x in range(150, W, 200):
            self.burst(x, 220, 40, 320)
        if self.mode != 1:
            return
        self.scores[0] += int(max(0, LEVELS[self.level][2] - self.time)) * TIME_BONUS
        old = self.records.get(self.level, {"score": 0, "time": 10 ** 9})
        best = {"score": max(old["score"], self.scores[0]), "time": min(old["time"], self.time)}
        self.new_record = best != old
        self.records[self.level] = best
        try:
            with open(RECORD_FILE, "w", encoding="utf-8") as f:
                json.dump(self.records, f, ensure_ascii=False)
        except OSError:
            pass   # 저장에 실패해도 게임은 계속

    # ── 화면 ──
    def draw_menu(self):
        self.panel(pygame.Rect(170, 40, 760, 670))
        self.text("짝 맞추기 메모리 게임", 52, THEMES[self.theme][3], (W // 2, 105))
        rows = [("모드", "mode", [(1, "1인"), (2, "2인 대결")], 190),
                ("난이도", "level", [(k, f"{k} {v[0]}×{v[1]}") for k, v in LEVELS.items()], 285),
                ("테마", "theme", [(k, k) for k in THEMES], 380)]
        for title, key, options, y in rows:
            self.text(title, 28, INK, (255, y + 32))
            for i, (value, label) in enumerate(options):
                self.button(label, 340 + i * 185, y, 170, 64,
                            lambda k=key, v=value: self.set_state(**{k: v}),
                            getattr(self, key) == value, 25)
        for i in range(3):   # 테마 그림 미리보기
            self.screen.blit(draw_art(ART[self.theme][i], 56), (438 + i * 84, 462))
        rec = self.records.get(self.level)
        info = f"최고 점수 {rec['score']}점 · 최단 시간 {rec['time']:.1f}초" if rec else "아직 기록이 없어요"
        self.text(info if self.mode == 1 else "맞히면 한 번 더! 틀리면 차례가 바뀌어요", 24, GRAY, (W // 2, 545))
        self.button("게임 시작", 400, 575, 300, 72, self.start, True, 34)
        self.button("소리 켜짐" if self.sound_on else "소리 꺼짐", 475, 660, 150, 40,
                    lambda: self.set_state(sound_on=not self.sound_on), False, 20)

    def draw_play(self):
        self.panel(pygame.Rect(20, 18, 750, 72))
        if self.mode == 1:
            self.text(f"시간 {self.time:.1f}초    시도 {self.tries}회    점수 {self.scores[0]}", 30, INK, (395, 54))
        else:
            for i in range(2):
                box = pygame.Rect(32 + i * 250, 26, 236, 56)
                if i == self.turn:
                    pygame.draw.rect(self.screen, PLAYER_COLORS[i], box, border_radius=14)
                mark = "▶ " if i == self.turn else ""
                self.text(f"{mark}{i + 1}번  {self.scores[i]}점", 30,
                          WHITE if i == self.turn else PLAYER_COLORS[i], box.center)
            self.text(f"시도 {self.tries}회", 26, INK, (648, 54))
        self.button("다시 시작", 790, 22, 140, 64, self.start, size=24)
        self.button("메뉴", 945, 22, 135, 64, lambda: self.set_state(state="menu", particles=[]), size=24)
        back = THEMES[self.theme][2]
        for c in self.cards:
            r = c.rect.copy()
            if c.rect.collidepoint(self.mouse) and not c.up:
                r.y -= 5
            if c.shake:
                r.x += int(math.sin(c.shake * 60) * 7)
            width = max(2, int(r.w * abs(math.cos(math.pi * c.flip))))
            r = pygame.Rect(r.centerx - width // 2, r.y, width, r.h)
            if c.flip >= .5:
                self.panel(r, WHITE, 14)
                img = self.images[c.icon]
                img = pygame.transform.smoothscale(img, (max(1, img.get_width() * width // c.rect.w), img.get_height()))
                self.screen.blit(img, img.get_rect(center=r.center))
                if c.matched:
                    pygame.draw.rect(self.screen, C["Y"], r, 5, border_radius=14)
            else:
                self.panel(r, back, 14)
                if width > 30:
                    pygame.draw.rect(self.screen, WHITE, r.inflate(-12, -12), 2, border_radius=10)
                    self.text("?", c.rect.h // 2, WHITE, r.center)

    def draw_result(self):
        self.panel(pygame.Rect(250, 130, 600, 490))
        if self.mode == 1:
            title = "모두 맞혔어요!"
            lines = [f"점수 {self.scores[0]}점", f"시간 {self.time:.1f}초 · 시도 {self.tries}회",
                     "★ 최고 기록 갱신! ★" if self.new_record else f"최고 점수 {self.records[self.level]['score']}점"]
        else:
            a, b = self.scores
            title = "무승부!" if a == b else f"{1 if a > b else 2}번 승리!"
            lines = [f"1번 {a}점  :  2번 {b}점", f"시도 {self.tries}회", "멋진 대결이었어요"]
        self.text(title, 56, THEMES[self.theme][3], (W // 2, 215))
        for i, line in enumerate(lines):
            self.text(line, 32, INK, (W // 2, 310 + i * 60))
        self.button("다시 하기", 320, 510, 220, 70, self.start, True)
        self.button("메뉴로", 560, 510, 220, 70, lambda: self.set_state(state="menu", particles=[]))

    def view(self):
        """창 크기에 맞는 배율과 여백"""
        ww, wh = self.window.get_size()
        k = max(0.1, min(ww / W, wh / H))
        return k, (ww - W * k) / 2, (wh - H * k) / 2

    def to_game(self, pos):
        k, ox, oy = self.view()
        return (pos[0] - ox) / k, (pos[1] - oy) / k

    def draw(self):
        self.mouse = self.to_game(pygame.mouse.get_pos())
        self.buttons = []
        self.background()
        getattr(self, "draw_" + self.state)()
        for x, y, _, _, life, color in self.particles:
            pygame.draw.rect(self.screen, color, (x, y, 8, 8 if life > .5 else 4))
        k, ox, oy = self.view()
        self.window = pygame.display.get_surface()
        self.window.fill(THEMES[self.theme][1])
        self.window.blit(pygame.transform.smoothscale(self.screen, (int(W * k), int(H * k))), (ox, oy))
        pygame.display.flip()

    def handle_click(self, pos):
        for rect, action in self.buttons:
            if rect.collidepoint(pos):
                self.buttons = []   # 같은 프레임의 중복 클릭 방지
                action()
                return
        if self.state == "play" and self.buttons:
            self.click_card(pos)

    def run(self):
        while True:
            dt = min(self.clock.tick(60) / 1000, .05)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    self.handle_click(self.to_game(e.pos))
            self.update(dt)
            self.draw()


if __name__ == "__main__":
    Game().run()
