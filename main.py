import array
import math
import os
import random
import pygame


def make_sound_effects():
    """Generate short procedural sound effects in memory; return {} if audio fails."""
    sounds = {}
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
        sample_rate = 22050

        def tone_wave(freq_start, freq_end, duration_sec, volume=0.25, wave_type="square"):
            n_samples = max(1, int(sample_rate * duration_sec))
            buf = array.array("h")
            phase = 0.0
            for i in range(n_samples):
                t = i / n_samples
                freq = freq_start + (freq_end - freq_start) * t
                step = (2.0 * math.pi * freq) / sample_rate
                phase += step
                if wave_type == "sine":
                    raw = math.sin(phase)
                elif wave_type == "triangle":
                    norm = (phase / (2.0 * math.pi)) % 1.0
                    raw = 4.0 * abs(norm - 0.5) - 1.0
                else:
                    raw = 1.0 if math.sin(phase) >= 0 else -1.0
                envelope = 1.0 - t
                val = int(max(-32767, min(32767, raw * volume * envelope * 32767)))
                buf.append(val)
            return pygame.mixer.Sound(buffer=buf.tobytes())

        sounds["shoot"] = tone_wave(580, 220, 0.07, volume=0.14, wave_type="square")
        sounds["hit"] = tone_wave(240, 110, 0.06, volume=0.16, wave_type="triangle")
        sounds["coin"] = tone_wave(740, 1120, 0.09, volume=0.16, wave_type="sine")
        sounds["dash"] = tone_wave(300, 620, 0.08, volume=0.15, wave_type="triangle")
        sounds["store"] = tone_wave(460, 680, 0.08, volume=0.14, wave_type="sine")
        sounds["lose"] = tone_wave(260, 75, 0.35, volume=0.22, wave_type="square")
    except Exception:
        return {}
    return sounds


def play_sfx(sounds, name):
    snd = sounds.get(name)
    if snd is not None:
        try:
            snd.play()
        except Exception:
            pass


def make_hunter_sprite(radius=22):
    size = radius * 3
    cx, cy = size // 2, size // 2
    surf = pygame.Surface((size, size), pygame.SRCALPHA)

    cloak_pts = [
        (cx - radius - 4, cy + radius - 2),
        (cx + radius + 4, cy + radius - 2),
        (cx + radius - 2, cy - 4),
        (cx - radius + 2, cy - 4),
    ]
    pygame.draw.polygon(surf, (26, 30, 38), cloak_pts)
    pygame.draw.polygon(surf, (80, 95, 115), cloak_pts, 2)

    pygame.draw.circle(surf, (38, 44, 56), (cx, cy - 4), int(radius * 0.78))
    hood_tip = [
        (cx - int(radius * 0.65), cy - 6),
        (cx + int(radius * 0.65), cy - 6),
        (cx, cy - int(radius * 1.25)),
    ]
    pygame.draw.polygon(surf, (38, 44, 56), hood_tip)

    pygame.draw.rect(surf, (18, 20, 26), (cx - 10, cy - 5, 20, 9), border_radius=3)
    pygame.draw.line(surf, (120, 225, 255), (cx - 7, cy - 1), (cx - 2, cy - 1), 2)
    pygame.draw.line(surf, (120, 225, 255), (cx + 2, cy - 1), (cx + 7, cy - 1), 2)

    pygame.draw.line(surf, (215, 225, 235), (cx + radius - 2, cy + 4), (cx + radius + 12, cy - 10), 3)
    pygame.draw.line(surf, (190, 140, 55), (cx + radius - 5, cy + 2), (cx + radius + 1, cy + 8), 3)

    return surf


def make_monster_sprite(radius, kind="normal"):
    is_boss = kind == "boss"
    is_runner = kind == "runner"
    pad = 10 if is_boss else 6
    size = radius * 2 + pad * 2
    cx, cy = size // 2, size // 2
    surf = pygame.Surface((size, size), pygame.SRCALPHA)

    if is_boss:
        body_color = (125, 32, 130)
        outline_color = (255, 205, 70)
        horn_color = (245, 205, 85)
        eye_color = (255, 240, 90)
    elif is_runner:
        body_color = (225, 115, 38)
        outline_color = (55, 22, 12)
        horn_color = (255, 235, 140)
        eye_color = (255, 250, 180)
    else:
        body_color = (195, 52, 58)
        outline_color = (45, 16, 20)
        horn_color = (235, 220, 190)
        eye_color = (255, 215, 110)

    horn_len = int(radius * (0.75 if is_boss else 0.5))
    horn_w = 5 if is_boss else 3
    pygame.draw.line(
        surf,
        horn_color,
        (cx - int(radius * 0.45), cy - int(radius * 0.7)),
        (cx - int(radius * 0.85), cy - int(radius * 0.7) - horn_len),
        horn_w,
    )
    pygame.draw.line(
        surf,
        horn_color,
        (cx + int(radius * 0.45), cy - int(radius * 0.7)),
        (cx + int(radius * 0.85), cy - int(radius * 0.7) - horn_len),
        horn_w,
    )

    claw_w = 4 if is_boss else 2
    pygame.draw.line(surf, outline_color, (cx - radius + 1, cy), (cx - radius - pad + 1, cy - 4), claw_w)
    pygame.draw.line(surf, outline_color, (cx + radius - 1, cy), (cx + radius + pad - 1, cy - 4), claw_w)

    pygame.draw.circle(surf, body_color, (cx, cy), radius)
    pygame.draw.circle(surf, outline_color, (cx, cy), radius, 3 if is_boss else 2)

    eye_offset_x = int(radius * 0.34)
    eye_offset_y = int(radius * 0.12)
    eye_r = 5 if is_boss else 3
    pygame.draw.circle(surf, eye_color, (cx - eye_offset_x, cy - eye_offset_y), eye_r)
    pygame.draw.circle(surf, eye_color, (cx + eye_offset_x, cy - eye_offset_y), eye_r)

    pygame.draw.line(
        surf,
        (25, 12, 16),
        (cx - eye_offset_x - 5, cy - eye_offset_y - 6),
        (cx - eye_offset_x + 3, cy - eye_offset_y - 2),
        2,
    )
    pygame.draw.line(
        surf,
        (25, 12, 16),
        (cx + eye_offset_x + 5, cy - eye_offset_y - 6),
        (cx + eye_offset_x - 3, cy - eye_offset_y - 2),
        2,
    )

    mouth_y = cy + int(radius * 0.38)
    mouth_w = int(radius * 0.48)
    pygame.draw.line(surf, (25, 12, 16), (cx - mouth_w, mouth_y), (cx + mouth_w, mouth_y), 2)
    fang_step = max(5, mouth_w // 2)
    for fx in range(cx - mouth_w + 3, cx + mouth_w, fang_step):
        pygame.draw.polygon(
            surf,
            (250, 245, 230),
            [(fx - 2, mouth_y), (fx + 2, mouth_y), (fx, mouth_y + (5 if is_boss else 4))],
        )

    return surf


def make_grass_background(width, height, tile_size=256):
    bg = pygame.Surface((width, height))
    bg.fill((116, 176, 68))

    tile_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "GRASS TILE.jpg")
    if os.path.exists(tile_path):
        raw_tile = pygame.image.load(tile_path).convert()
        src_w, src_h = raw_tile.get_size()
        scale = tile_size / max(src_w, src_h)
        new_w = max(1, int(round(src_w * scale)))
        new_h = max(1, int(round(src_h * scale)))
        tile = pygame.transform.smoothscale(raw_tile, (new_w, new_h))

        for y in range(0, height, new_h):
            for x in range(0, width, new_w):
                bg.blit(tile, (x, y))
    else:
        rng = random.Random(42)
        for y in range(0, height, 32):
            for x in range(0, width, 32):
                shade = rng.choice([(108, 168, 64), (126, 186, 78), (100, 158, 58)])
                pygame.draw.circle(bg, shade, (x + 12, y + 12), 14)

    return bg


WEAPONS = {
    1: {"name": "Twin Ball", "cost": 0, "desc": "Fast cyan energy balls"},
    2: {"name": "Spread Balls", "cost": 25, "desc": "5-way amber ball burst"},
    3: {"name": "Piercing Orb", "cost": 45, "desc": "Heavy gold ball slices foes"},
    4: {"name": "Storm Ball", "cost": 70, "desc": "Purple blast + stuns waves"},
}


class PopupText:
    def __init__(self, x, y, text, color=(255, 235, 110), life=38):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = color
        self.life = life
        self.max_life = life

    def update(self):
        self.y -= 0.9
        self.life -= 1

    def draw(self, screen, font):
        if self.life <= 0:
            return
        surf = font.render(self.text, True, self.color)
        screen.blit(surf, (int(self.x - surf.get_width() // 2), int(self.y)))


class TouchStick:
    def __init__(self, center_x, center_y, radius=54):
        self.center_x = float(center_x)
        self.center_y = float(center_y)
        self.radius = float(radius)
        self.active = False
        self.knob_x = float(center_x)
        self.knob_y = float(center_y)
        self.vec_x = 0.0
        self.vec_y = 0.0

    def reset(self):
        self.active = False
        self.knob_x = self.center_x
        self.knob_y = self.center_y
        self.vec_x = 0.0
        self.vec_y = 0.0

    def contains(self, pos):
        return math.hypot(pos[0] - self.center_x, pos[1] - self.center_y) <= self.radius * 1.35

    def update_from_pos(self, pos):
        dx = pos[0] - self.center_x
        dy = pos[1] - self.center_y
        dist = math.hypot(dx, dy)
        if dist > self.radius:
            dx = (dx / dist) * self.radius
            dy = (dy / dist) * self.radius
        self.knob_x = self.center_x + dx
        self.knob_y = self.center_y + dy
        if self.radius > 0:
            self.vec_x = dx / self.radius
            self.vec_y = dy / self.radius

    def draw(self, screen, font):
        base_surf = pygame.Surface((int(self.radius * 2 + 12), int(self.radius * 2 + 12)), pygame.SRCALPHA)
        r_int = int(self.radius)
        cx, cy = r_int + 6, r_int + 6
        pygame.draw.circle(base_surf, (20, 28, 20, 115), (cx, cy), r_int)
        pygame.draw.circle(base_surf, (220, 245, 220, 175), (cx, cy), r_int, 2)
        screen.blit(base_surf, (int(self.center_x - cx), int(self.center_y - cy)))

        pygame.draw.circle(screen, (120, 225, 255), (int(self.knob_x), int(self.knob_y)), 20)
        pygame.draw.circle(screen, (25, 35, 45), (int(self.knob_x), int(self.knob_y)), 20, 2)

        lbl = font.render("MOVE", True, (240, 250, 240))
        screen.blit(lbl, (int(self.center_x - lbl.get_width() // 2), int(self.center_y + self.radius + 8)))


class Hunter:
    def __init__(self, x, y, radius, sprite, hp=180, speed=4.6):
        self.x = float(x)
        self.y = float(y)
        self.radius = radius
        self.sprite = sprite
        self.max_hp = hp
        self.hp = hp
        self.speed = speed
        self.hit_cooldown = 0
        self.aim_angle = 0.0
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.dash_vx = 0.0
        self.dash_vy = 0.0
        self.coins = 10
        self.weapon = 1
        self.unlocked_weapons = {1}

    def start_dash(self, keys, stick=None, sounds=None):
        if self.dash_cooldown > 0 or self.dash_timer > 0:
            return False
        dx = (1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0)
        dy = (1 if keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_UP] else 0)
        if dx == 0 and dy == 0 and stick is not None and math.hypot(stick.vec_x, stick.vec_y) > 0.15:
            dx = stick.vec_x
            dy = stick.vec_y
        if dx == 0 and dy == 0:
            dx = math.cos(self.aim_angle)
            dy = math.sin(self.aim_angle)
        length = math.hypot(dx, dy)
        if length > 0:
            dash_speed = 11.5
            self.dash_vx = (dx / length) * dash_speed
            self.dash_vy = (dy / length) * dash_speed
            self.dash_timer = 10
            self.dash_cooldown = 48
            self.hit_cooldown = max(self.hit_cooldown, 14)
            if sounds:
                play_sfx(sounds, "dash")
            return True
        return False

    def move(self, keys, enemies, stick=None):
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1

        if self.dash_timer > 0:
            self.dash_timer -= 1
            self.x += self.dash_vx
            self.y += self.dash_vy
            return

        dx = float((1 if keys[pygame.K_RIGHT] else 0) - (1 if keys[pygame.K_LEFT] else 0))
        dy = float((1 if keys[pygame.K_DOWN] else 0) - (1 if keys[pygame.K_UP] else 0))

        if dx == 0.0 and dy == 0.0 and stick is not None:
            if math.hypot(stick.vec_x, stick.vec_y) > 0.15:
                dx = stick.vec_x
                dy = stick.vec_y

        length = math.hypot(dx, dy)
        if length > 0:
            norm = min(1.0, length)
            self.x += (dx / length) * self.speed * norm
            self.y += (dy / length) * self.speed * norm
            self.aim_angle = math.atan2(dy, dx)
        elif enemies:
            nearest = min(enemies, key=lambda e: math.hypot(e.x - self.x, e.y - self.y))
            self.aim_angle = math.atan2(nearest.y - self.y, nearest.x - self.x)

    def clamp(self, width, height):
        self.x = max(self.radius, min(width - self.radius, self.x))
        self.y = max(self.radius, min(height - self.radius, self.y))

    def draw(self, screen):
        if self.hp <= 0:
            return

        if self.dash_timer > 0:
            pygame.draw.circle(screen, (130, 235, 255), (int(self.x), int(self.y)), self.radius + 7, 2)

        rect = self.sprite.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(self.sprite, rect)

        tip_x = self.x + math.cos(self.aim_angle) * (self.radius + 12)
        tip_y = self.y + math.sin(self.aim_angle) * (self.radius + 12)
        pygame.draw.line(screen, (140, 235, 255), (self.x, self.y), (tip_x, tip_y), 2)

        bar_w = self.radius * 2
        bar_x = int(self.x - self.radius)
        bar_y = int(self.y - self.radius - 16)
        ratio = max(0.0, self.hp / self.max_hp)
        pygame.draw.rect(screen, (35, 42, 35), (bar_x, bar_y, bar_w, 6))
        pygame.draw.rect(screen, (70, 215, 130), (bar_x, bar_y, int(bar_w * ratio), 6))


class Enemy:
    def __init__(self, x, y, radius, sprite, hp, speed, kind="normal", reward=1):
        self.x = float(x)
        self.y = float(y)
        self.radius = radius
        self.sprite = sprite
        self.max_hp = hp
        self.hp = hp
        self.speed = speed
        self.kind = kind
        self.is_boss = kind == "boss"
        self.reward = reward
        self.stun_timer = 0
        self.hit_flash = 0

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)
        self.hit_flash = 5

    def move_toward(self, target):
        if self.hit_flash > 0:
            self.hit_flash -= 1
        if self.stun_timer > 0:
            self.stun_timer -= 1
            return

        dx = target.x - self.x
        dy = target.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

    def clamp(self, width, height):
        self.x = max(self.radius, min(width - self.radius, self.x))
        self.y = max(self.radius, min(height - self.radius, self.y))

    def collides_with(self, hunter):
        return math.hypot(self.x - hunter.x, self.y - hunter.y) <= (self.radius + hunter.radius)

    def draw(self, screen):
        if self.hp <= 0:
            return
        rect = self.sprite.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(self.sprite, rect)

        if self.hit_flash > 0:
            pygame.draw.circle(screen, (255, 255, 255), (int(self.x), int(self.y)), self.radius + 2, 2)

        if self.stun_timer > 0:
            pygame.draw.circle(screen, (120, 235, 255), (int(self.x), int(self.y)), self.radius + 4, 2)

        bar_w = self.radius * 2
        bar_h = 7 if self.is_boss else 5
        bar_x = int(self.x - self.radius)
        bar_y = int(self.y - self.radius - 16)
        ratio = max(0.0, self.hp / self.max_hp)
        pygame.draw.rect(screen, (35, 35, 45), (bar_x, bar_y, bar_w, bar_h))
        if self.is_boss:
            bar_color = (245, 180, 45)
        elif self.kind == "runner":
            bar_color = (245, 145, 55)
        else:
            bar_color = (230, 70, 75)
        pygame.draw.rect(screen, bar_color, (bar_x, bar_y, int(bar_w * ratio), bar_h))


class Projectile:
    def __init__(
        self,
        x,
        y,
        angle,
        speed=11.0,
        damage=25,
        radius=7,
        splash_radius=0,
        stun_frames=0,
        pierce=False,
        ball_style="twin",
    ):
        self.x = float(x)
        self.y = float(y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.angle = angle
        self.radius = radius
        self.damage = damage
        self.splash_radius = splash_radius
        self.stun_frames = stun_frames
        self.pierce = pierce
        self.ball_style = ball_style
        self.hit_ids = set()

    def update(self):
        self.x += self.vx
        self.y += self.vy

    def off_screen(self, width, height):
        return self.x < -20 or self.x > width + 20 or self.y < -20 or self.y > height + 20

    def hits(self, enemy):
        return math.hypot(self.x - enemy.x, self.y - enemy.y) <= (self.radius + enemy.radius + 4)

    def draw(self, screen):
        if self.ball_style == "storm":
            aura_color = (165, 85, 255)
            ball_color = (195, 115, 255)
            shine_color = (245, 225, 255)
        elif self.ball_style == "pierce":
            aura_color = (255, 185, 50)
            ball_color = (255, 215, 85)
            shine_color = (255, 250, 200)
        elif self.ball_style == "spread":
            aura_color = (255, 130, 55)
            ball_color = (255, 175, 75)
            shine_color = (255, 240, 175)
        else:
            aura_color = (65, 185, 255)
            ball_color = (120, 220, 255)
            shine_color = (230, 252, 255)

        ix, iy = int(self.x), int(self.y)
        r = self.radius

        pygame.draw.circle(screen, aura_color, (ix, iy), r + 3, 2)
        pygame.draw.circle(screen, ball_color, (ix, iy), r)
        pygame.draw.circle(screen, (25, 30, 40), (ix, iy), r, 1)

        shine_x = int(self.x - r * 0.32)
        shine_y = int(self.y - r * 0.32)
        pygame.draw.circle(screen, shine_color, (shine_x, shine_y), max(2, r // 3))


def enemies_in_wave(wave):
    return 6 + (wave - 1) * 4


def spawn_enemy_for_wave(width, height, wave, sprites, is_boss=False):
    edge = random.choice(["right", "top", "bottom"])
    if edge == "right":
        x = width - 40
        y = random.randint(60, height - 60)
    elif edge == "top":
        x = random.randint(140, width - 50)
        y = 45
    else:
        x = random.randint(140, width - 50)
        y = height - 45

    hp_scale = 1.0 + (wave - 1) * 0.08
    speed_scale = min(1.45, 1.0 + (wave - 1) * 0.035)

    if is_boss:
        hp = int(145 * hp_scale)
        speed = 1.3 * speed_scale
        return Enemy(x, y, 36, sprites["boss"], hp=hp, speed=speed, kind="boss", reward=6)

    if wave >= 2 and random.random() < 0.32:
        hp = int(26 * hp_scale)
        speed = 2.85 * speed_scale
        return Enemy(x, y, 16, sprites["runner"], hp=hp, speed=speed, kind="runner", reward=1)

    hp = int(42 * hp_scale)
    speed = 1.95 * speed_scale
    return Enemy(x, y, 20, sprites["normal"], hp=hp, speed=speed, kind="normal", reward=1)


def buy_or_equip_weapon(hunter, weapon_id, status_msg, sounds=None):
    if weapon_id not in WEAPONS:
        return status_msg
    info = WEAPONS[weapon_id]
    if weapon_id in hunter.unlocked_weapons:
        hunter.weapon = weapon_id
        if sounds:
            play_sfx(sounds, "store")
        return f"Equipped {info['name']}"
    if hunter.coins >= info["cost"]:
        hunter.coins -= info["cost"]
        hunter.unlocked_weapons.add(weapon_id)
        hunter.weapon = weapon_id
        if sounds:
            play_sfx(sounds, "coin")
        return f"Unlocked & equipped {info['name']}!"
    return f"Need {info['cost']} coins for {info['name']}"


def draw_title_overlay(screen, width, height, title_font, font, sub_font):
    dim = pygame.Surface((width, height), pygame.SRCALPHA)
    dim.fill((12, 20, 14, 175))
    screen.blit(dim, (0, 0))

    box_w, box_h = min(540, width - 40), 270
    box_x = (width - box_w) // 2
    box_y = (height - box_h) // 2

    pygame.draw.rect(screen, (24, 34, 26), (box_x, box_y, box_w, box_h), border_radius=12)
    pygame.draw.rect(screen, (125, 215, 110), (box_x, box_y, box_w, box_h), 2, border_radius=12)

    title_surf = title_font.render("HUNTER ASSASSIN ARENA", True, (255, 245, 150))
    hint_surf = font.render("Move: Arrows / Stick   |   Fire: Space / Click / FIRE", True, (225, 245, 225))
    store_surf = font.render("Store: B / STORE   |   Dash: Shift / DASH", True, (165, 230, 255))

    play_rect = pygame.Rect((width - 200) // 2, box_y + 188, 200, 50)
    pygame.draw.rect(screen, (85, 195, 105), play_rect, border_radius=10)
    pygame.draw.rect(screen, (235, 255, 235), play_rect, 2, border_radius=10)
    play_txt = sub_font.render("PLAY", True, (16, 26, 18))

    screen.blit(title_surf, ((width - title_surf.get_width()) // 2, box_y + 26))
    screen.blit(hint_surf, ((width - hint_surf.get_width()) // 2, box_y + 98))
    screen.blit(store_surf, ((width - store_surf.get_width()) // 2, box_y + 134))
    screen.blit(play_txt, (play_rect.centerx - play_txt.get_width() // 2, play_rect.centery - play_txt.get_height() // 2))
    return play_rect


def draw_touch_buttons(screen, font, fire_rect, dash_rect, store_rect, fire_held, dash_ready):
    buttons = [
        (fire_rect, "FIRE", (225, 85, 65) if fire_held else (185, 65, 50)),
        (dash_rect, "DASH", (55, 165, 225) if dash_ready else (65, 75, 85)),
        (store_rect, "STORE", (75, 165, 85)),
    ]
    for rect, label, fill in buttons:
        surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(surf, (*fill, 185), (0, 0, rect.width, rect.height), border_radius=12)
        pygame.draw.rect(surf, (245, 250, 245, 220), (0, 0, rect.width, rect.height), 2, border_radius=12)
        screen.blit(surf, rect.topleft)
        txt = font.render(label, True, (255, 255, 255))
        screen.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))


def draw_wave_banner(screen, width, height, banner_font, sub_font, wave, banner_timer, wave_total):
    progress = max(0.0, min(1.0, banner_timer / 120.0))
    pulse = 1.0 + 0.06 * math.sin((1.0 - progress) * math.pi * 3)

    title_surf = banner_font.render(f"WAVE {wave}", True, (255, 245, 150))
    sub_surf = sub_font.render(f"{wave_total} monsters incoming...", True, (235, 250, 235))

    if abs(pulse - 1.0) > 0.005:
        tw = max(1, int(title_surf.get_width() * pulse))
        th = max(1, int(title_surf.get_height() * pulse))
        title_surf = pygame.transform.smoothscale(title_surf, (tw, th))

    box_w = max(title_surf.get_width(), sub_surf.get_width()) + 56
    box_h = title_surf.get_height() + sub_surf.get_height() + 28
    box_x = (width - box_w) // 2
    box_y = int(height * 0.24) - box_h // 2

    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((18, 28, 18, 195))
    screen.blit(panel, (box_x, box_y))
    pygame.draw.rect(screen, (245, 210, 85), (box_x, box_y, box_w, box_h), 2, border_radius=10)

    screen.blit(title_surf, ((width - title_surf.get_width()) // 2, box_y + 10))
    screen.blit(sub_surf, ((width - sub_surf.get_width()) // 2, box_y + 14 + title_surf.get_height()))


def draw_lose_overlay(screen, width, height, lose_font, font, sub_font, wave, coins):
    dim = pygame.Surface((width, height), pygame.SRCALPHA)
    dim.fill((25, 8, 10, 200))
    screen.blit(dim, (0, 0))

    box_w, box_h = 460, 235
    box_x = (width - box_w) // 2
    box_y = (height - box_h) // 2

    pygame.draw.rect(screen, (36, 18, 22), (box_x, box_y, box_w, box_h), border_radius=12)
    pygame.draw.rect(screen, (235, 80, 85), (box_x, box_y, box_w, box_h), 2, border_radius=12)

    lose_surf = lose_font.render("YOU LOSE", True, (255, 95, 100))
    stats_surf = font.render(f"Reached Wave {wave}  |  Coins: {coins}", True, (245, 235, 235))

    btn_rect = pygame.Rect((width - 210) // 2, box_y + 156, 210, 46)
    pygame.draw.rect(screen, (215, 155, 35), btn_rect, border_radius=8)
    pygame.draw.rect(screen, (255, 240, 175), btn_rect, 2, border_radius=8)
    restart_surf = sub_font.render("RESTART (R)", True, (25, 20, 15))

    screen.blit(lose_surf, ((width - lose_surf.get_width()) // 2, box_y + 22))
    screen.blit(stats_surf, ((width - stats_surf.get_width()) // 2, box_y + 92))
    screen.blit(restart_surf, (btn_rect.centerx - restart_surf.get_width() // 2, btn_rect.centery - restart_surf.get_height() // 2))
    return btn_rect


def draw_store_overlay(screen, width, height, font, small_font, hunter, store_msg):
    dim = pygame.Surface((width, height), pygame.SRCALPHA)
    dim.fill((10, 14, 12, 185))
    screen.blit(dim, (0, 0))

    panel_w, panel_h = min(640, width - 32), min(360, height - 32)
    panel_x = (width - panel_w) // 2
    panel_y = (height - panel_h) // 2

    pygame.draw.rect(screen, (26, 34, 28), (panel_x, panel_y, panel_w, panel_h), border_radius=10)
    pygame.draw.rect(screen, (110, 175, 95), (panel_x, panel_y, panel_w, panel_h), 2, border_radius=10)

    title = font.render(f"STORE  |  Coins: {hunter.coins}  |  Tap STORE or B to Close", True, (250, 245, 180))
    screen.blit(title, (panel_x + 18, panel_y + 14))

    col_w = (panel_w - 50) // 2
    row_h = max(72, (panel_h - 140) // 2)

    card_rects = {}
    for idx in (1, 2, 3, 4):
        info = WEAPONS[idx]
        row = (idx - 1) // 2
        col = (idx - 1) % 2
        cx = panel_x + 18 + col * (col_w + 14)
        cy = panel_y + 52 + row * (row_h + 10)
        rect = pygame.Rect(cx, cy, col_w, row_h)
        card_rects[idx] = rect

        is_equipped = hunter.weapon == idx
        is_unlocked = idx in hunter.unlocked_weapons
        border_col = (120, 235, 255) if is_equipped else ((115, 195, 105) if is_unlocked else (130, 135, 145))

        pygame.draw.rect(screen, (36, 48, 39), rect, border_radius=8)
        pygame.draw.rect(screen, border_col, rect, 2, border_radius=8)

        if is_equipped:
            tag = "EQUIPPED"
        elif is_unlocked:
            tag = "OWNED (Equip)"
        else:
            tag = f"{info['cost']} Coins"

        line1 = font.render(f"[{idx}] {info['name']}", True, (255, 255, 255))
        line2 = small_font.render(info["desc"], True, (205, 225, 205))
        line3 = small_font.render(tag, True, (255, 220, 110) if not is_unlocked else (130, 235, 150))

        screen.blit(line1, (cx + 10, cy + 8))
        screen.blit(line2, (cx + 10, cy + 32))
        screen.blit(line3, (cx + 10, cy + 54))

    bottom_y = panel_y + panel_h - 46
    heal_rect = pygame.Rect(panel_x + 18, bottom_y, min(360, panel_w - 36), 34)
    pygame.draw.rect(screen, (42, 62, 46), heal_rect, border_radius=6)
    pygame.draw.rect(screen, (110, 210, 120), heal_rect, 1, border_radius=6)
    heal_txt = small_font.render(
        f"[H] Heal +50 HP (12c) — {hunter.hp}/{hunter.max_hp}",
        True,
        (235, 255, 235),
    )
    screen.blit(heal_txt, (heal_rect.x + 10, heal_rect.y + 9))

    msg_txt = small_font.render(store_msg, True, (150, 235, 255))
    screen.blit(msg_txt, (heal_rect.right + 12, bottom_y + 9))

    return card_rects, heal_rect


def main():
    pygame.init()
    width, height = 480, 800
    screen = pygame.display.set_mode((width, height), pygame.SCALED)
    pygame.display.set_caption("Hunter Assassin Arena")
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont(None, 34)
    font = pygame.font.SysFont(None, 19)
    small_font = pygame.font.SysFont(None, 17)
    popup_font = pygame.font.SysFont(None, 17)
    banner_font = pygame.font.SysFont(None, 42)
    lose_font = pygame.font.SysFont(None, 52)
    sub_font = pygame.font.SysFont(None, 22)

    sounds = make_sound_effects()
    grass_bg = make_grass_background(width, height, tile_size=256)
    hunter_sprite = make_hunter_sprite(22)
    enemy_sprites = {
        "normal": make_monster_sprite(20, kind="normal"),
        "runner": make_monster_sprite(16, kind="runner"),
        "boss": make_monster_sprite(36, kind="boss"),
    }

    move_stick = TouchStick(105, height - 92, radius=52)
    fire_rect = pygame.Rect(width - 122, height - 122, 98, 92)
    dash_rect = pygame.Rect(width - 232, height - 114, 96, 44)
    store_rect = pygame.Rect(width - 232, height - 62, 96, 40)

    wave_banner_frames = 120

    def reset_game():
        move_stick.reset()
        hunter = Hunter(140, height // 2, 22, hunter_sprite, hp=180, speed=4.6)
        wave = 1
        to_spawn_in_wave = enemies_in_wave(wave)
        spawned_in_wave = 0
        enemies = []
        popups = []
        return (
            hunter,
            enemies,
            [],
            popups,
            wave,
            to_spawn_in_wave,
            spawned_in_wave,
            0,
            0,
            wave_banner_frames,
            False,
            "Tap card or key 1-4",
            False,
            False,
        )

    (
        hunter,
        enemies,
        projectiles,
        popups,
        wave,
        to_spawn_in_wave,
        spawned_in_wave,
        spawn_timer,
        shoot_cooldown,
        wave_banner_timer,
        store_open,
        store_msg,
        touch_fire_held,
        lose_sound_played,
    ) = reset_game()

    on_title_screen = True
    running = True

    while running:
        mouse_clicked = False
        click_pos = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_clicked = True
                click_pos = event.pos

                if not on_title_screen and hunter.hp > 0:
                    if store_open and store_rect.collidepoint(click_pos):
                        store_open = False
                        mouse_clicked = False
                        play_sfx(sounds, "store")
                    elif not store_open and store_rect.collidepoint(click_pos):
                        store_open = True
                        mouse_clicked = False
                        play_sfx(sounds, "store")
                    elif not store_open and dash_rect.collidepoint(click_pos):
                        hunter.start_dash(pygame.key.get_pressed(), move_stick, sounds)
                        mouse_clicked = False
                    elif not store_open and fire_rect.collidepoint(click_pos):
                        touch_fire_held = True
                        mouse_clicked = False
                    elif not store_open and move_stick.contains(click_pos):
                        move_stick.active = True
                        move_stick.update_from_pos(click_pos)
                        mouse_clicked = False

            elif event.type == pygame.MOUSEMOTION:
                if move_stick.active:
                    move_stick.update_from_pos(event.pos)

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if move_stick.active:
                    move_stick.reset()
                touch_fire_held = False

            elif event.type == pygame.FINGERDOWN:
                tpos = (event.x * width, event.y * height)
                if on_title_screen:
                    mouse_clicked = True
                    click_pos = tpos
                elif hunter.hp <= 0:
                    mouse_clicked = True
                    click_pos = tpos
                elif store_open:
                    if store_rect.collidepoint(tpos):
                        store_open = False
                        play_sfx(sounds, "store")
                    else:
                        mouse_clicked = True
                        click_pos = tpos
                else:
                    if store_rect.collidepoint(tpos):
                        store_open = True
                        play_sfx(sounds, "store")
                    elif dash_rect.collidepoint(tpos):
                        hunter.start_dash(pygame.key.get_pressed(), move_stick, sounds)
                    elif fire_rect.collidepoint(tpos):
                        touch_fire_held = True
                    elif move_stick.contains(tpos):
                        move_stick.active = True
                        move_stick.update_from_pos(tpos)

            elif event.type == pygame.FINGERMOTION:
                if move_stick.active:
                    move_stick.update_from_pos((event.x * width, event.y * height))

            elif event.type == pygame.FINGERUP:
                tpos = (event.x * width, event.y * height)
                if move_stick.active:
                    move_stick.reset()
                if fire_rect.collidepoint(tpos):
                    touch_fire_held = False

            elif event.type == pygame.KEYDOWN:
                if on_title_screen:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        on_title_screen = False
                        wave_banner_timer = wave_banner_frames
                        play_sfx(sounds, "store")
                elif event.key == pygame.K_b and hunter.hp > 0:
                    store_open = not store_open
                    play_sfx(sounds, "store")
                elif store_open:
                    if event.key == pygame.K_1:
                        store_msg = buy_or_equip_weapon(hunter, 1, store_msg, sounds)
                    elif event.key == pygame.K_2:
                        store_msg = buy_or_equip_weapon(hunter, 2, store_msg, sounds)
                    elif event.key == pygame.K_3:
                        store_msg = buy_or_equip_weapon(hunter, 3, store_msg, sounds)
                    elif event.key == pygame.K_4:
                        store_msg = buy_or_equip_weapon(hunter, 4, store_msg, sounds)
                    elif event.key == pygame.K_h:
                        if hunter.hp >= hunter.max_hp:
                            store_msg = "HP is already full"
                        elif hunter.coins >= 12:
                            hunter.coins -= 12
                            hunter.hp = min(hunter.max_hp, hunter.hp + 50)
                            store_msg = "Healed +50 HP!"
                            play_sfx(sounds, "coin")
                        else:
                            store_msg = "Need 12 coins to heal"
                else:
                    if event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT) and hunter.hp > 0:
                        hunter.start_dash(pygame.key.get_pressed(), move_stick, sounds)
                    elif event.key == pygame.K_1 and 1 in hunter.unlocked_weapons:
                        hunter.weapon = 1
                    elif event.key == pygame.K_2 and 2 in hunter.unlocked_weapons:
                        hunter.weapon = 2
                    elif event.key == pygame.K_3 and 3 in hunter.unlocked_weapons:
                        hunter.weapon = 3
                    elif event.key == pygame.K_4 and 4 in hunter.unlocked_weapons:
                        hunter.weapon = 4
                    elif event.key == pygame.K_r and hunter.hp <= 0:
                        (
                            hunter,
                            enemies,
                            projectiles,
                            popups,
                            wave,
                            to_spawn_in_wave,
                            spawned_in_wave,
                            spawn_timer,
                            shoot_cooldown,
                            wave_banner_timer,
                            store_open,
                            store_msg,
                            touch_fire_held,
                            lose_sound_played,
                        ) = reset_game()

        keys = pygame.key.get_pressed()
        desktop_mouse_shoot = (
            not on_title_screen
            and not move_stick.active
            and not touch_fire_held
            and not store_open
            and click_pos is not None
            and not fire_rect.collidepoint(click_pos)
            and not dash_rect.collidepoint(click_pos)
            and not store_rect.collidepoint(click_pos)
        )

        if not on_title_screen and hunter.hp > 0 and not store_open:
            hunter.move(keys, enemies, move_stick)
            hunter.clamp(width, height)

            if hunter.hit_cooldown > 0:
                hunter.hit_cooldown -= 1
            if shoot_cooldown > 0:
                shoot_cooldown -= 1

            want_shoot = keys[pygame.K_SPACE] or touch_fire_held or (mouse_clicked and desktop_mouse_shoot)
            if want_shoot and shoot_cooldown == 0:
                play_sfx(sounds, "shoot")
                if mouse_clicked and desktop_mouse_shoot:
                    mx, my = pygame.mouse.get_pos()
                    shot_angle = math.atan2(my - hunter.y, mx - hunter.x)
                    hunter.aim_angle = shot_angle
                else:
                    shot_angle = hunter.aim_angle

                close_dmg = max(14, hunter.weapon * 9)
                for enemy in enemies:
                    if enemy.hp > 0:
                        if math.hypot(enemy.x - hunter.x, enemy.y - hunter.y) <= (hunter.radius + enemy.radius + 8):
                            enemy.take_damage(close_dmg)
                            play_sfx(sounds, "hit")
                            if hunter.weapon == 4:
                                enemy.stun_timer = max(enemy.stun_timer, 35)

                spawn_x = hunter.x + math.cos(shot_angle) * (hunter.radius + 6)
                spawn_y = hunter.y + math.sin(shot_angle) * (hunter.radius + 6)

                if hunter.weapon == 1:
                    offset = 0.06
                    projectiles.append(
                        Projectile(
                            spawn_x, spawn_y, shot_angle - offset,
                            speed=12.0, damage=24, radius=7, ball_style="twin",
                        )
                    )
                    projectiles.append(
                        Projectile(
                            spawn_x, spawn_y, shot_angle + offset,
                            speed=12.0, damage=24, radius=7, ball_style="twin",
                        )
                    )
                    shoot_cooldown = 11
                elif hunter.weapon == 2:
                    for spread_deg in (-22, -11, 0, 11, 22):
                        ang = shot_angle + math.radians(spread_deg)
                        projectiles.append(
                            Projectile(
                                spawn_x, spawn_y, ang,
                                speed=10.5, damage=18, radius=6, ball_style="spread",
                            )
                        )
                    shoot_cooldown = 18
                elif hunter.weapon == 3:
                    projectiles.append(
                        Projectile(
                            spawn_x,
                            spawn_y,
                            shot_angle,
                            speed=13.5,
                            damage=34,
                            radius=8,
                            pierce=True,
                            ball_style="pierce",
                        )
                    )
                    shoot_cooldown = 13
                else:
                    projectiles.append(
                        Projectile(
                            spawn_x,
                            spawn_y,
                            shot_angle,
                            speed=11.0,
                            damage=44,
                            radius=10,
                            splash_radius=100,
                            stun_frames=48,
                            ball_style="storm",
                        )
                    )
                    shoot_cooldown = 15

            if wave_banner_timer > 0:
                wave_banner_timer -= 1
                if wave_banner_timer == 0:
                    spawn_timer = 0
            else:
                spawn_interval = max(32, 85 - (wave - 1) * 5)
                spawn_timer += 1
                if spawned_in_wave < to_spawn_in_wave and spawn_timer >= spawn_interval:
                    spawn_timer = 0
                    spawned_in_wave += 1
                    is_boss = spawned_in_wave == to_spawn_in_wave
                    enemies.append(spawn_enemy_for_wave(width, height, wave, enemy_sprites, is_boss=is_boss))

                if spawned_in_wave >= to_spawn_in_wave and len(enemies) == 0:
                    wave += 1
                    to_spawn_in_wave = enemies_in_wave(wave)
                    spawned_in_wave = 0
                    spawn_timer = 0
                    wave_banner_timer = wave_banner_frames
                    hunter.hp = min(hunter.max_hp, hunter.hp + 25)
                    popups.append(PopupText(hunter.x, hunter.y - 28, "+25 HP", (140, 255, 175), 55))

            active_projectiles = []
            for proj in projectiles:
                proj.update()
                if proj.off_screen(width, height):
                    continue

                keep_proj = True
                for idx, enemy in enumerate(enemies):
                    if enemy.hp > 0 and idx not in proj.hit_ids and proj.hits(enemy):
                        proj.hit_ids.add(idx)
                        play_sfx(sounds, "hit")
                        if proj.splash_radius > 0:
                            for other in enemies:
                                if other.hp > 0:
                                    dist = math.hypot(other.x - proj.x, other.y - proj.y)
                                    if dist <= proj.splash_radius + other.radius:
                                        other.take_damage(proj.damage)
                                        other.stun_timer = max(other.stun_timer, proj.stun_frames)
                            keep_proj = False
                            break
                        else:
                            enemy.take_damage(proj.damage)
                            if not proj.pierce:
                                keep_proj = False
                                break

                if keep_proj:
                    active_projectiles.append(proj)

            projectiles = active_projectiles

            surviving_enemies = []
            for enemy in enemies:
                if enemy.hp <= 0:
                    hunter.coins += enemy.reward
                    play_sfx(sounds, "coin")
                    popups.append(
                        PopupText(
                            enemy.x,
                            enemy.y - 12,
                            f"+{enemy.reward}c",
                            (255, 225, 95) if enemy.is_boss else (255, 240, 150),
                            40,
                        )
                    )
                    continue
                enemy.move_toward(hunter)
                enemy.clamp(width, height)
                if enemy.collides_with(hunter) and hunter.hit_cooldown == 0:
                    if enemy.is_boss:
                        dmg = 16 + wave
                    elif enemy.kind == "runner":
                        dmg = 6 + wave // 2
                    else:
                        dmg = 8 + wave // 2
                    hunter.hp = max(0, hunter.hp - dmg)
                    hunter.hit_cooldown = 34
                    play_sfx(sounds, "hit")
                    popups.append(PopupText(hunter.x, hunter.y - 24, f"-{dmg} HP", (255, 110, 110), 40))
                surviving_enemies.append(enemy)
            enemies = surviving_enemies

            if hunter.hp <= 0:
                enemies.clear()
                projectiles.clear()
                store_open = False
                touch_fire_held = False
                move_stick.reset()
                if not lose_sound_played:
                    play_sfx(sounds, "lose")
                    lose_sound_played = True

            for popup in popups:
                popup.update()
            popups = [p for p in popups if p.life > 0]

        screen.blit(grass_bg, (0, 0))
        pygame.draw.rect(screen, (65, 105, 45), (10, 10, width - 20, height - 20), 2)

        hunter.draw(screen)
        for enemy in enemies:
            enemy.draw(screen)
        for proj in projectiles:
            proj.draw(screen)
        for popup in popups:
            popup.draw(screen, popup_font)

        if on_title_screen:
            play_rect = draw_title_overlay(screen, width, height, title_font, font, sub_font)
            if mouse_clicked and click_pos is not None and play_rect.collidepoint(click_pos):
                on_title_screen = False
                wave_banner_timer = wave_banner_frames
                play_sfx(sounds, "store")
        else:
            if wave_banner_timer > 0 and hunter.hp > 0:
                draw_wave_banner(
                    screen, width, height, banner_font, sub_font, wave, wave_banner_timer, to_spawn_in_wave
                )

            cur_weapon_name = WEAPONS[hunter.weapon]["name"]
            dash_ready = hunter.dash_cooldown == 0
            if hunter.hp <= 0:
                hud_text = f"YOU LOSE  |  Wave {wave}  |  Tap Restart or Press R"
            else:
                hud_text = (
                    f"HP {hunter.hp}/{hunter.max_hp}  |  Coins {hunter.coins}  |  "
                    f"Wave {wave}  |  {cur_weapon_name}"
                )

            hud_surf = font.render(hud_text, True, (250, 250, 250))
            pygame.draw.rect(
                screen,
                (20, 28, 18),
                (14, 15, hud_surf.get_width() + 14, hud_surf.get_height() + 8),
                border_radius=4,
            )
            screen.blit(hud_surf, (21, 19))

            if hunter.hp > 0 and not store_open:
                move_stick.draw(screen, small_font)
                draw_touch_buttons(screen, font, fire_rect, dash_rect, store_rect, touch_fire_held, dash_ready)

            if store_open and hunter.hp > 0:
                card_rects, heal_rect = draw_store_overlay(
                    screen, width, height, font, small_font, hunter, store_msg
                )
                if mouse_clicked and click_pos is not None:
                    for w_id, c_rect in card_rects.items():
                        if c_rect.collidepoint(click_pos):
                            store_msg = buy_or_equip_weapon(hunter, w_id, store_msg, sounds)
                            break
                    if heal_rect.collidepoint(click_pos):
                        if hunter.hp >= hunter.max_hp:
                            store_msg = "HP is already full"
                        elif hunter.coins >= 12:
                            hunter.coins -= 12
                            hunter.hp = min(hunter.max_hp, hunter.hp + 50)
                            store_msg = "Healed +50 HP!"
                            play_sfx(sounds, "coin")
                        else:
                            store_msg = "Need 12 coins to heal"

            if hunter.hp <= 0:
                restart_rect = draw_lose_overlay(screen, width, height, lose_font, font, sub_font, wave, hunter.coins)
                if mouse_clicked and click_pos is not None and restart_rect.collidepoint(click_pos):
                    (
                        hunter,
                        enemies,
                        projectiles,
                        popups,
                        wave,
                        to_spawn_in_wave,
                        spawned_in_wave,
                        spawn_timer,
                        shoot_cooldown,
                        wave_banner_timer,
                        store_open,
                        store_msg,
                        touch_fire_held,
                        lose_sound_played,
                    ) = reset_game()

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()