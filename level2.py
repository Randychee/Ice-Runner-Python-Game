import pygame
import random
import math
from PIL import Image, ImageSequence
import os

from level1 import FRAME_DURATION

ASSET_PATH = "assets/"
FPS = 60
LEVEL_ID = 2
SCORE_FILE = "scoreboard.txt"
BASE_SPEED = 1.0
SPEED_INCREASE = 0.02
MAX_SPEED = 2.2   
SPRINT_MULTIPLIER = 1.8
SPRINT_MAX = 3000        
SPRINT_COOLDOWN = 10000  
LIGHTNING_CD = 10000     
PLAYER_BASE_SPEED = 6    
PLAYER_BASE_SIZE = 90
shockwaves = []
screen_shake = 15
flash_timer = 0
FLASH_DURATION = 200 
speed_lines = []

GO_RED = (255, 40, 60)
GO_DARK_PANEL = (10, 10, 16, 230)
GO_BUTTON_DARK = (30, 30, 40)
TITLE_GLOW_COLOR = (59, 130, 246) 

HUD_PRIMARY = (0, 242, 255)       
HUD_LABEL = (200, 230, 255)
HUD_BORDER = (200, 240, 255, 150) 

def get_font(size, bold=False):
    possible_fonts = ["Orbitron", "Roboto", "Segoe UI", "Arial"]
    for f in possible_fonts:
        if f in pygame.font.get_fonts():
            return pygame.font.SysFont(f, size, bold=bold)
    return pygame.font.SysFont("arial", size, bold=bold)

def load_gif(path, max_frames=6, scale=None):
    frames = []
    try:
        gif = Image.open(path)
        for i, frame in enumerate(ImageSequence.Iterator(gif)):
            if i >= max_frames:
                break
            frame = frame.convert("RGBA")
            surf = pygame.image.fromstring(frame.tobytes(), frame.size, "RGBA").convert_alpha()
            if scale:
                surf = pygame.transform.smoothscale(surf, scale)
            frames.append(surf)
    except:
        try:
            img = pygame.image.load(path).convert_alpha()
            if scale:
                img = pygame.transform.smoothscale(img, scale)
            frames = [img]
        except:
            s = pygame.Surface(scale if scale else (32,32))
            s.fill((255,0,255))
            frames = [s]
    return frames

def load_4dir_sheet(filename, scale=(PLAYER_BASE_SIZE, PLAYER_BASE_SIZE)):
    path = os.path.join(ASSET_PATH, filename)
    try:
        sheet = pygame.image.load(path).convert_alpha()
        sheet_w, sheet_h = sheet.get_size()
        
        cols = 6
        rows = 4
        frame_w = sheet_w // cols
        frame_h = sheet_h // rows
        
        bg_color = sheet.get_at((0, 0))
        
        animations = {"down": [], "left": [], "right": [], "up": []}
        
        for row in range(rows):
            for col in range(cols):
                f = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
                f.blit(sheet, (0, 0), (col * frame_w, row * frame_h, frame_w, frame_h))
                if bg_color[3] == 255: 
                    f.set_colorkey(bg_color)
                
                if scale:
                    f = pygame.transform.smoothscale(f, scale)
                
                if row == 0:
                    animations["down"].append(f)
                elif row == 1:
                    animations["right"].append(f)
                    flipped_f = pygame.transform.flip(f, True, False)
                    animations["left"].append(flipped_f)
                elif row == 3:
                    animations["up"].append(f)
                
        return animations
    except Exception as e:
        print(f"4-Dir Sheet Load Error: {e}")
        surf = pygame.Surface(scale, pygame.SRCALPHA)
        surf.fill((255, 255, 0))
        return {"down": [surf], "left": [surf], "right": [surf], "up": [surf]}

def load_best_score():
    best = 0
    try:
        with open(SCORE_FILE, "r") as f:
            level = None
            for line in f:
                line = line.strip()
                if line == "LEVEL 2":
                    level = 2
                elif line.startswith("LEVEL"):
                    level = None
                elif level == 2 and "," in line:
                    parts = line.split(",")
                    if len(parts) >= 2:
                        best = max(best, int(parts[1]))
    except:
        pass
    return best

def draw_sprint_gauge(screen, x, y, radius, ratio):
    rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
    pygame.draw.arc(screen, (0, 60, 100), rect, math.radians(220), math.radians(500), 8) 
    
    if ratio > 0:
        span = math.radians(280) * ratio
        pygame.draw.arc(screen, HUD_PRIMARY, rect, math.radians(220), math.radians(220) + span, 8)

    font_tiny = pygame.font.SysFont("arial", 10, bold=True)
    font_lbl = pygame.font.SysFont("arial", 12)
    
    lbl = font_lbl.render("SPRINT", True, (0, 0, 0))
    hint = font_tiny.render("SHIFT", True, (0, 0, 0))
    
    screen.blit(lbl, (x - lbl.get_width()//2, y - 5))
    screen.blit(hint, (x - hint.get_width()//2, y + 15))

def draw_ability_gauge(screen, x, y, radius, ratio):
    rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
    pygame.draw.arc(screen, (0, 60, 100), rect, math.radians(220), math.radians(500), 8) 
    
    if ratio > 0:
        span = math.radians(280) * ratio
        pygame.draw.arc(screen, HUD_PRIMARY, rect, math.radians(220), math.radians(220) + span, 8)
    
    font_tiny = pygame.font.SysFont("arial", 10, bold=True)
    font_lbl = pygame.font.SysFont("arial", 12)
    
    lbl = font_lbl.render("ABILITY", True, (0, 0, 0))
    hint = font_tiny.render("SPACE", True, (0, 0, 0))
    
    screen.blit(lbl, (x - lbl.get_width()//2, y - 5))
    screen.blit(hint, (x - hint.get_width()//2, y + 15))

def draw_game_over_title(screen, text, font, x, y):
    t_white = font.render(text, True, (255, 255, 255))
    t_glow = font.render(text, True, TITLE_GLOW_COLOR)
    rect = t_white.get_rect(center=(x, y))
    screen.blit(t_glow, (rect.x, rect.y + 4))
    screen.blit(t_white, rect)

def draw_lightning_bolt(screen, start, end):
    color_core = (255, 255, 255)
    color_glow = (0, 200, 255)
    
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    dist = math.hypot(dx, dy)
    if dist == 0: return
    
    points = [start]
    segments = int(dist // 30) + 1 
    
    for i in range(1, segments):
        t = i / segments
        bx = start[0] + dx * t
        by = start[1] + dy * t
        jitter = 15 
        rx = random.randint(-jitter, jitter)
        ry = random.randint(-jitter, jitter)
        points.append((bx + rx, by + ry))
    points.append(end)
    
    if len(points) > 1:
        pygame.draw.lines(screen, color_glow, False, points, 8)
        pygame.draw.lines(screen, color_core, False, points, 3)

def pause_menu(screen):
    font = get_font(48, bold=True)
    small = get_font(24)
    clock = pygame.time.Clock()
    WIDTH, HEIGHT = screen.get_size()
    
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((10, 20, 40)) 
    
    cont_rect = pygame.Rect(WIDTH//2-120, HEIGHT//2-40, 240, 50)
    quit_rect = pygame.Rect(WIDTH//2-120, HEIGHT//2+30, 240, 50)

    while True:
        clock.tick(60)
        screen.blit(overlay, (0,0))

        title = font.render("MISSION PAUSED", True, (0, 242, 255)) 
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 120))

        pygame.draw.rect(screen, (0, 242, 255), cont_rect, border_radius=10)
        t1 = small.render("RESUME", True, (0,0,0)) 
        screen.blit(t1, (cont_rect.centerx - t1.get_width()//2, cont_rect.centery - t1.get_height()//2))

        pygame.draw.rect(screen, (200, 50, 50), quit_rect, border_radius=10)
        t2 = small.render("ABORT", True, (255,255,255)) 
        screen.blit(t2, (quit_rect.centerx - t2.get_width()//2, quit_rect.centery - t2.get_height()//2))

        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT: return False
            if e.type == pygame.MOUSEBUTTONDOWN:
                if cont_rect.collidepoint(e.pos): return True
                if quit_rect.collidepoint(e.pos): return False

class Player:
    def __init__(self, selected_char, bounds):
        if selected_char == "A":
            self.animations = load_4dir_sheet("reindeer0.png", scale=(PLAYER_BASE_SIZE, PLAYER_BASE_SIZE))
        else:
            self.animations = load_4dir_sheet("pikachu1.png", scale=(PLAYER_BASE_SIZE, PLAYER_BASE_SIZE))

        self.facing = "down" 
        self.frame = 0
        self.last_frame = pygame.time.get_ticks()
        self.is_moving = False

        self.rect = self.animations["down"][0].get_rect(center=(bounds.centerx, bounds.bottom - 120))
        hitbox_padding = int(PLAYER_BASE_SIZE * 0.4)
        self.hitbox = self.rect.inflate(-hitbox_padding, -hitbox_padding)

        self.speed = PLAYER_BASE_SPEED
        self.invincible = False
        self.score_boost = False

    def update(self, keys, bounds):
        dx = dy = 0
        new_facing = self.facing

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed
            new_facing = "left"

        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed
            new_facing = "right"

        
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed

        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed


        self.facing = new_facing
        self.is_moving = (dx != 0 or dy != 0)

        self.rect.x += dx
        self.rect.y += dy
        self.rect.clamp_ip(bounds)
        
        self.hitbox.center = self.rect.center

        now = pygame.time.get_ticks()
        if self.is_moving:
            if now - self.last_frame > FRAME_DURATION:
                self.frame = (self.frame + 1) % len(self.animations[self.facing])
                self.last_frame = now
        else:
            self.frame = 0 

    def draw(self, screen):
        screen.blit(self.animations[self.facing][self.frame], self.rect)


class Obstacle:
    def __init__(self, bounds):
        try:
            img = pygame.image.load(ASSET_PATH + random.choice(["obs1.png", "obs2.png"])).convert_alpha()
        except:
            img = pygame.Surface((60,80)); img.fill((100,100,100))
            
        self.image = pygame.transform.scale(img, (60, 80))
        
        side = random.choice(["top", "left", "right"])
        if side == "top":
            self.rect = self.image.get_rect(midtop=(random.randint(60, bounds.width - 60), -100))
            self.vx = 0
        elif side == "left":
            self.rect = self.image.get_rect(midleft=(-80, random.randint(100, bounds.height - 100)))
            self.vx = random.randint(2, 4)
        else:
            self.rect = self.image.get_rect(midright=(bounds.width + 80, random.randint(100, bounds.height - 100)))
            self.vx = -random.randint(2, 4)
        self.speed = 4
        self.side = side

    def update(self, world_speed):
        if self.side == "top":
            self.rect.y += self.speed * world_speed
        else:
            self.rect.x += self.vx * world_speed
            self.rect.y += 2 * world_speed

    def draw(self, screen):
        screen.blit(self.image, self.rect)
        
class Skill:
    ICONS = {
        "power": "power.png",
        "rocket": "rocket.png",
        "magnet": "magnet.png",
        "crystal": "crystal.png",
    }

    def __init__(self, bounds):
        self.type = random.choice(list(self.ICONS))
        try:
            self.image = pygame.transform.scale(
                pygame.image.load(ASSET_PATH + self.ICONS[self.type]).convert_alpha(),
                (40, 40)
            )
        except:
            self.image = pygame.Surface((40,40)); self.image.fill((0,255,0))
            
        self.rect = self.image.get_rect(
            center=(random.randint(80, bounds.width - 80), -60)
        )
        self.speed = 4

    def update(self, world_speed, player=None, magnet=False):
        if magnet and player:
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            if math.hypot(dx, dy) < 220:
                self.rect.x += int(dx * 0.12)
                self.rect.y += int(dy * 0.12)

        self.rect.y += self.speed * world_speed

    def draw(self, screen):
        screen.blit(self.image, self.rect)

class Fire:
    def __init__(self, x, y):
        self.x = x + random.uniform(-5, 5)
        self.y = y + random.uniform(-5, 5)
        self.life = random.randint(20, 35)
        self.max_life = self.life
        self.size = random.uniform(6, 10)
        self.vx = random.uniform(-1.5, 1.5)
        self.vy = random.uniform(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, screen):
        if self.life <= 0:
            return

        ratio = self.life / self.max_life
        current_size = max(1, int(self.size * ratio))

        if ratio > 0.7:
            color = (255, 255, 0)
        elif ratio > 0.3:
            color = (255, 140, 0)
        else:
            color = (200, 40, 40)

        alpha = int(255 * ratio)
        
        particle_surf = pygame.Surface((current_size * 2, current_size * 2), pygame.SRCALPHA)
        pygame.draw.circle(particle_surf, (*color, alpha), (current_size, current_size), current_size)
        screen.blit(particle_surf, (int(self.x) - current_size, int(self.y) - current_size))
        
class Wolf:
    def __init__(self, bounds):
        self.frames_left = load_gif(ASSET_PATH + "wolfgif.gif", scale=(70, 70))
        self.frames_right = [pygame.transform.flip(f, True, False) for f in self.frames_left]
        self.frames = self.frames_left
        self.frame = 0
        self.last_anim = pygame.time.get_ticks()

        x = random.randint(120, bounds.width - 120)
        y = random.randint(120, bounds.height - 120)
        self.rect = self.frames[0].get_rect(center=(x, y))

        self.vx = random.choice([-4, 4])
        self.vy = random.choice([-3, 3])

        self.spawn_time = pygame.time.get_ticks()

    def update(self, bounds, world_speed):
        self.rect.x += self.vx
        self.rect.y += self.vy

        if self.rect.left <= 0:
            self.rect.left = 0
            self.vx *= -1
        elif self.rect.right >= bounds.width:
            self.rect.right = bounds.width
            self.vx *= -1

        if self.rect.top <= 0:
            self.rect.top = 0
            self.vy *= -1
        elif self.rect.bottom >= bounds.height:
            self.rect.bottom = bounds.height
            self.vy *= -1

        now = pygame.time.get_ticks()
        if now - self.last_anim > 120:
            self.frame = (self.frame + 1) % len(self.frames)
            self.last_anim = now

        self.frames = self.frames_right if self.vx > 0 else self.frames_left
        
    def draw(self, screen):
        screen.blit(self.frames[self.frame], self.rect)


class Snow:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.x = random.randint(0, w)
        self.y = random.randint(0, h)
        self.speed = random.uniform(1, 3)

    def update(self, world_speed):
        self.y += self.speed * (0.6 + world_speed * 0.4)
        if self.y > self.h:
            self.y = 0
            self.x = random.randint(0, self.w)

    def draw(self, screen):
        pygame.draw.circle(screen, (255, 255, 255), (int(self.x), int(self.y)), 2)

def draw_skill_bar(screen, icon, x, y, duration, end_time, now):
    bar_width = 120
    bar_height = 14
    icon_size = 32
    
    remaining = max(0, end_time - now)
    ratio = remaining / duration if remaining > 0 else 0
    if ratio <= 0: return 

    try:
        raw_img = pygame.image.load(ASSET_PATH + icon).convert_alpha()
        icon_img = pygame.transform.smoothscale(raw_img, (icon_size, icon_size))
        screen.blit(icon_img, (x, y))
    except: pass

    bar_x = x + icon_size + 10
    bar_y = y + (icon_size - bar_height) // 2
    
    pygame.draw.rect(screen, (20, 30, 50), (bar_x, bar_y, bar_width, bar_height), border_radius=7)
    pygame.draw.rect(screen, (100, 116, 139), (bar_x, bar_y, bar_width, bar_height), 1, border_radius=7)

    fill_width = int(bar_width * ratio)
    if fill_width > 0:
        pygame.draw.rect(screen, (0, 200, 255), (bar_x, bar_y, fill_width, bar_height), border_radius=7)
        pygame.draw.rect(screen, (150, 240, 255), (bar_x, bar_y, fill_width, bar_height//2), border_radius=7)

def run(screen, selected_char):
    global screen_shake, shockwaves, flash_timer, speed_lines
    clock = pygame.time.Clock()
    WIDTH, HEIGHT = screen.get_size()
    bounds = pygame.Rect(0, 0, WIDTH, HEIGHT)

    font = get_font(24)
    font_go_title = get_font(80, bold=True)
    font_go_stat_val = get_font(48, bold=True)
    font_go_label = get_font(14)
    font_go_btn = get_font(20, bold=True)

    try:
        pygame.mixer.music.load(ASSET_PATH + "ChristmasDay2006v2.flac")
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
    except:
        pass

    try:
        death_sfx = pygame.mixer.Sound(ASSET_PATH + "super-mario-death-sound-sound-effect.mp3")
        death_sfx.set_volume(0.7)
    except:
        death_sfx = None

    try:
        crash_sfx = pygame.mixer.Sound(ASSET_PATH + "stop.flac")
        crash_sfx.set_volume(0.8)
    except:
        crash_sfx = None

    try:
        lightning_sfx = pygame.mixer.Sound(os.path.join(ASSET_PATH, "zap-electro.mp3"))
        lightning_sfx.set_volume(0.6)
    except:
        lightning_sfx = None
        
    try:
        pickup_sfx = pygame.mixer.Sound(os.path.join(ASSET_PATH, "coin.flac"))
        pickup_sfx.set_volume(0.6)
    except:
        pickup_sfx = None

    try:
        bg = pygame.transform.scale(
            pygame.image.load(ASSET_PATH + "snowy_bg.jpg").convert(), (WIDTH, HEIGHT)
        )
    except:
        bg = pygame.Surface((WIDTH, HEIGHT)); bg.fill((20, 20, 40))
    
    try:
        gameover_bg_img = pygame.transform.scale(pygame.image.load(ASSET_PATH + "screen.png"), (WIDTH, HEIGHT))
    except:
        gameover_bg_img = None

    try:
        LIGHTNING_ANIM = load_gif(ASSET_PATH + "GIF_VFX4.gif")
    except:
        LIGHTNING_ANIM = [pygame.Surface((64,64))]

    try:
        HIT_ANIM = load_gif(ASSET_PATH + "Preview.gif")
    except:
        HIT_ANIM = [pygame.Surface((64,64))]
        
    try:
        crystal_sfx = pygame.mixer.Sound(ASSET_PATH + "crystal.mp3")
        crystal_sfx.set_volume(0.8)
    except:
        crystal_sfx = None
        
    try:
        punch_sfx = pygame.mixer.Sound(ASSET_PATH + "power.mp3")
        punch_sfx.set_volume(0.8)
    except:
        punch_sfx = None
        
    try:
        rocket_sfx = pygame.mixer.Sound(ASSET_PATH + "rocket.mp3")
        rocket_sfx.set_volume(0.8)
    except:
        rocket_sfx = None

    bg_y = 0

    def new_game():
        shockwaves.clear()
        speed_lines.clear()
        
        return {
            "fires": [],
            "skills": [],
            "last_skill": 0,
            "crystal_hit": False,

            "power_t": 0,
            "rocket_t": 0,
            "magnet_t": 0,

            "player": Player(selected_char, bounds),
            "obstacles": [],
            "snow": [Snow(WIDTH, HEIGHT) for _ in range(120)],
            "score": 0,
            "last_obs": 0,
            "paused": False,
            "game_over": False,
            "start_time": pygame.time.get_ticks(),
            
            "wolf": None,
            "next_wolf": pygame.time.get_ticks() + 15000,
            
            "sprint_left": SPRINT_MAX,
            "sprint_cd": 0,
            "last_lightning": -LIGHTNING_CD,
            
            "dying": False,
            "death_timer": 0,
            "death_freeze_until": 0,

            "death_x": 0,
            "death_y": 0,
            "death_vx": 0,
            "death_vy": 0,
            "death_angle": 0,
            "death_spin": 0,
        }

    state = new_game()
    lightning_effects = []
    hit_effects = []

    while True:
        dt = clock.tick(FPS) / 1000
        now = pygame.time.get_ticks()
        elapsed = (now - state["start_time"]) / 1000
        world_speed = min(BASE_SPEED + elapsed * SPEED_INCREASE, MAX_SPEED)

        if state["dying"]:
            world_speed = 0  

        if state["rocket_t"] > now:
            world_speed *= 2.2

        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT:
                return None

            if e.type == pygame.KEYDOWN:
                if not state["paused"] and not state["game_over"]:
                    if e.key == pygame.K_ESCAPE:
                        resume = pause_menu(screen)
                        if not resume:
                            pygame.mixer.music.stop()
                            return None

                elif state["game_over"]:
                    if e.key == pygame.K_p:
                        if pygame.mixer.music.get_busy() == False:
                            try:
                                pygame.mixer.music.play(-1)
                            except: pass
                        state = new_game()
                    elif e.key == pygame.K_q:
                        return int(state["score"])  

        if state["game_over"]:
            if gameover_bg_img:
                screen.blit(gameover_bg_img, (0, 0))
            else:
                screen.fill((15, 15, 25))

            best = load_best_score()
            is_new_high = state["score"] > best
            
            box_w, box_h = 450, 320
            box_x, box_y = WIDTH//2 - box_w//2, HEIGHT//2 - box_h//2 + 20
            
            panel_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
            pygame.draw.rect(panel_surf, GO_DARK_PANEL, panel_surf.get_rect(), border_radius=15)
            pygame.draw.rect(panel_surf, (255, 40, 60, 100), panel_surf.get_rect(), 1, border_radius=15)
            screen.blit(panel_surf, (box_x, box_y))

            draw_game_over_title(screen, "GAME OVER", font_go_title, WIDTH//2, box_y - 60)
            pygame.draw.rect(screen, GO_RED, (WIDTH//2 - 50, box_y - 15, 100, 3))

            lbl_score = font_go_label.render("FINAL SCORE", True, (150, 150, 150))
            val_score = font_go_stat_val.render(f"{int(state['score'])}", True, (255, 255, 255))
            
            screen.blit(lbl_score, (box_x + 40, box_y + 60))
            screen.blit(val_score, (box_x + 300, box_y + 50))
            
            pygame.draw.line(screen, (50, 50, 60), (box_x + 40, box_y + 110), (box_x + box_w - 40, box_y + 110), 1)

            if is_new_high:
                lbl_hs = font_go_label.render("NEW PERSONAL BEST ACHIEVED", True, (200, 200, 200))
                pygame.draw.circle(screen, GO_RED, (WIDTH//2 - 120, box_y + 140), 4)
                pygame.draw.circle(screen, GO_RED, (WIDTH//2 + 120, box_y + 140), 4)
                screen.blit(lbl_hs, (WIDTH//2 - lbl_hs.get_width()//2, box_y + 132))
            else:
                lbl_hs = font_go_label.render(f"PERSONAL BEST: {best}", True, (100, 100, 100))
                screen.blit(lbl_hs, (WIDTH//2 - lbl_hs.get_width()//2, box_y + 132))

            btn_w, btn_h = 180, 50
            retry_rect = pygame.Rect(box_x + 30, box_y + 220, btn_w, btn_h)
            quit_rect = pygame.Rect(box_x + box_w - 30 - btn_w, box_y + 220, btn_w, btn_h)
            
            pygame.draw.rect(screen, GO_RED, retry_rect, border_radius=8)
            retry_lbl = font_go_btn.render("RETRY", True, (255, 255, 255))
            screen.blit(retry_lbl, (retry_rect.centerx - retry_lbl.get_width()//2, retry_rect.centery - retry_lbl.get_height()//2))

            pygame.draw.rect(screen, GO_BUTTON_DARK, quit_rect, border_radius=8)
            pygame.draw.rect(screen, (60, 60, 70), quit_rect, 1, border_radius=8)
            quit_lbl = font_go_btn.render("BACK TO MENU", True, (200, 200, 200))
            screen.blit(quit_lbl, (quit_rect.centerx - quit_lbl.get_width()//2, quit_rect.centery - quit_lbl.get_height()//2))

            pygame.display.flip()

            for e in events:
                if e.type == pygame.MOUSEBUTTONDOWN:
                    if retry_rect.collidepoint(e.pos):
                        if pygame.mixer.music.get_busy() == False:
                            try:
                                pygame.mixer.music.play(-1)
                            except: pass
                        state = new_game()
                    elif quit_rect.collidepoint(e.pos):
                        return int(state["score"])
            continue

        bg_y = (bg_y + 2) % HEIGHT
        screen.blit(bg, (0, bg_y - HEIGHT))
        screen.blit(bg, (0, bg_y))

        for s in state["snow"]:
            s.update(world_speed)
            s.draw(screen)

        keys = pygame.key.get_pressed()
        speed = PLAYER_BASE_SPEED

        if selected_char == "A":
            sprinting = False 
            if keys[pygame.K_LSHIFT] and state["sprint_left"] > 0:
                speed *= SPRINT_MULTIPLIER
                state["sprint_left"] -= clock.get_time()
                sprinting = True
            
            if not sprinting and state["sprint_left"] < SPRINT_MAX:
                state["sprint_left"] = min(SPRINT_MAX, state["sprint_left"] + 10)

        state["player"].speed = speed
        
        if not state["dying"]:
            state["player"].update(keys, bounds)
            state["player"].draw(screen)
        else:
            if now >= state["death_freeze_until"]:
                state["death_vy"] += 0.6
                state["death_x"] += state["death_vx"]
                state["death_y"] += state["death_vy"]
                state["death_angle"] += state["death_spin"]

            base = state["player"].animations[state["player"].facing][state["player"].frame]
            dead_surf = pygame.transform.rotate(base, state["death_angle"])
            dead_rect = dead_surf.get_rect(
                center=(int(state["death_x"]), int(state["death_y"]))
            )
            screen.blit(dead_surf, dead_rect)

        for fx in hit_effects[:]:
            hx, hy, h_frame, h_time = fx
            if h_frame < len(HIT_ANIM):
                frame_surf = HIT_ANIM[h_frame]
                rect = frame_surf.get_rect(center=(hx, hy))
                screen.blit(frame_surf, rect)
                
                if now - h_time > 50:
                    fx[2] += 1
                    fx[3] = now
            else:
                hit_effects.remove(fx)

        if selected_char == "B":
            keys = pygame.key.get_pressed()
            if keys[pygame.K_SPACE] and now - state["last_lightning"] >= LIGHTNING_CD:
                state["last_lightning"] = now

                if state["wolf"]:
                    lightning_effects.append(
                        [state["player"].rect.center, state["wolf"].rect.center, 0, now]
                    )
                    state["wolf"] = None
                    state["next_wolf"] = now + 15000

                elif state["obstacles"]:
                    target = random.choice(state["obstacles"])
                    state["obstacles"].remove(target)
                    lightning_effects.append(
                        [state["player"].rect.center, target.rect.center, 0, now]
                    )
                
                if lightning_sfx: lightning_sfx.play()

        if not state["dying"]:
            for fx in lightning_effects[:]:
                start_p, end_p, l_frame, l_time = fx
                
                if l_frame < 5:
                    draw_lightning_bolt(screen, start_p, end_p)

                if l_frame < len(LIGHTNING_ANIM):
                    frame_surf = LIGHTNING_ANIM[l_frame]
                    rect = frame_surf.get_rect(center=end_p)
                    screen.blit(frame_surf, rect)
                    
                    if now - l_time > 50: 
                        fx[2] += 1
                        fx[3] = now
                else:
                    lightning_effects.remove(fx)
        
        for f in state["fires"][:]:
            f.update()
            f.draw(screen)
            if f.life <= 0:
                state["fires"].remove(f)

        if now - state["last_skill"] > 4500 and len(state["skills"]) < 2:
            state["skills"].append(Skill(bounds))
            state["last_skill"] = now

        spawn_delay = max(500, 900 - int(elapsed * 30))
        if now - state["last_obs"] > spawn_delay and len(state["obstacles"]) < 6:
            state["obstacles"].append(Obstacle(bounds))
            state["last_obs"] = now

        new_obstacles = []

        for o in state["obstacles"]:
            if not state["dying"]:
                o.update(world_speed)
            o.draw(screen)

            if (
                o.rect.top > HEIGHT + 120 or
                o.rect.right < -120 or
                o.rect.left > WIDTH + 120
            ):
                continue 

            if o.rect.colliderect(state["player"].hitbox):
                if state["power_t"] > now:
                    if punch_sfx:
                        punch_sfx.play()
                    hit_x, hit_y = o.rect.center
                    hit_effects.append([hit_x, hit_y, 0, now])
                    continue
                elif not state["player"].invincible and not state["dying"]:
                    pygame.mixer.music.stop()
                    if crash_sfx: crash_sfx.play()
                    if death_sfx: death_sfx.play()

                    state["dying"] = True
                    
                    clip = o.rect.clip(state["player"].hitbox)
                    hit_x, hit_y = clip.center
                    hit_effects.append([hit_x, hit_y, 0, now])

                    state["death_timer"] = now + 3000
                    state["death_freeze_until"] = now + 1000

                    state["death_x"], state["death_y"] = state["player"].rect.center
                    state["death_vx"] = random.choice([-4, 4])
                    state["death_vy"] = 0
                    state["death_angle"] = 0
                    state["death_spin"] = random.choice([-12, 12])
                    continue

            new_obstacles.append(o)

        state["obstacles"] = new_obstacles
        
        if state["wolf"] is None and now >= state["next_wolf"]:
            state["wolf"] = Wolf(bounds)

        wolf = state["wolf"]

        if wolf:
            if not state["dying"]:
                wolf.update(bounds, world_speed)
            wolf.draw(screen)

            if wolf.rect.colliderect(state["player"].hitbox):
                if state["power_t"] > now:
                    state["wolf"] = None
                    state["next_wolf"] = now + 15000
                    wolf = None

                elif state["crystal_hit"]:
                    state["wolf"] = None
                    state["next_wolf"] = now + 15000
                    wolf = None

                elif not state["player"].invincible and not state["dying"]:
                    pygame.mixer.music.stop()
                    if crash_sfx: crash_sfx.play()
                    if death_sfx: death_sfx.play()

                    state["dying"] = True
                    
                    clip = wolf.rect.clip(state["player"].hitbox)
                    hit_x, hit_y = clip.center
                    hit_effects.append([hit_x, hit_y, 0, now])

                    state["death_timer"] = now + 3000
                    state["death_freeze_until"] = now + 1000

                    state["death_x"], state["death_y"] = state["player"].rect.center
                    state["death_vx"] = random.choice([-4, 4])
                    state["death_vy"] = 0
                    state["death_angle"] = 0
                    state["death_spin"] = random.choice([-12, 12])
                
        for s in state["skills"][:]:
            if not state["dying"]:
                s.update(world_speed, state["player"], state["magnet_t"] > now)
            s.draw(screen)

            if s.rect.top > HEIGHT + 80:
                state["skills"].remove(s)

            elif s.rect.colliderect(state["player"].hitbox):
                if s.type != "rocket" and pickup_sfx:
                    pickup_sfx.play()
                
                if s.type == "power":
                    state["power_t"] = now + 3000

                elif s.type == "rocket":
                    state["rocket_t"] = now + 3000
                    state["player"].invincible = True
                    state["player"].score_boost = True
                
                    if rocket_sfx:
                        rocket_sfx.play()

                elif s.type == "magnet":
                    state["magnet_t"] = now + 10000

                elif s.type == "crystal":
                    state["obstacles"].clear()

                    if state["wolf"]:
                        state["wolf"] = None
                        state["next_wolf"] = now + 15000

                    shockwaves.append({
                        "x": state["player"].rect.centerx,
                        "y": state["player"].rect.centery,
                        "radius": 40,
                        "max": 1200  
                    })
                    
                    flash_timer = now
                    screen_shake = 20

                    if crystal_sfx:
                        crystal_sfx.play()

                state["skills"].remove(s)
                
        if state["rocket_t"] > now:
            for _ in range(3):
                speed_lines.append([
                    random.randint(0, WIDTH),
                    random.randint(0, HEIGHT),
                    random.randint(20, 40)
                ])
            for _ in range(2):
                state["fires"].append(
                    Fire(
                        state["player"].rect.centerx + random.randint(-10,10),
                        state["player"].rect.bottom
                    )
                )

        if state["rocket_t"] <= now:
            state["player"].invincible = False
            state["player"].score_boost = False

        screen.blit(font.render(f"Score: {int(state['score'])}", True, (255, 255, 255)), (20, 20))
        
        ui_x = WIDTH - 210
        ui_y = 20
        offset = 0

        if state["power_t"] > now:
            draw_skill_bar(screen, "power.png", ui_x, ui_y + offset, 3000, state["power_t"], now)
            offset += 40

        if state["rocket_t"] > now:
            draw_skill_bar(screen, "rocket.png", ui_x, ui_y + offset, 3000, state["rocket_t"], now)
            offset += 40

        if state["magnet_t"] > now:
            draw_skill_bar(screen, "magnet.png", ui_x, ui_y + offset, 10000, state["magnet_t"], now)

        state["score"] += (120 if state["player"].score_boost else 60) * dt

        state["crystal_hit"] = False
        
        if state["dying"] and (state["death_y"] > HEIGHT + 100 or now >= state["death_timer"]):
            state["game_over"] = True
            state["dying"] = False
            
        if selected_char == "A":
            ratio = state["sprint_left"] / SPRINT_MAX
            draw_sprint_gauge(screen, 80, HEIGHT - 80, 50, ratio)
            
        elif selected_char == "B":
            time_passed = now - state["last_lightning"]
            ratio = min(1.0, time_passed / LIGHTNING_CD)
            draw_ability_gauge(screen, 80, HEIGHT - 80, 50, ratio)
            
        if now - flash_timer < FLASH_DURATION:
            flash = pygame.Surface((WIDTH, HEIGHT))
            flash.fill((0, 255, 255))
            flash.set_alpha(120)
            screen.blit(flash, (0, 0))
            
        for wave in shockwaves[:]:

            wave["radius"] += 25

            cx = wave["x"]
            cy = wave["y"]
            r = wave["radius"]

            surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

            alpha = max(0, 220 - r // 2)

            # outer energy ring
            pygame.draw.circle(
                surf,
                (0, 255, 255, alpha),
                (cx, cy),
                r,
                8
            )

            # inner bright ring
            pygame.draw.circle(
                surf,
                (255, 255, 255, alpha),
                (cx, cy),
                int(r * 0.6),
                4
            )

            # glow aura
            pygame.draw.circle(
                surf,
                (0, 180, 255, alpha // 3),
                (cx, cy),
                r + 20
            )

            screen.blit(surf, (0, 0))

            # small energy sparks
            for _ in range(6):
                px = cx + random.randint(-r, r)
                py = cy + random.randint(-r, r)
                pygame.draw.circle(screen, (255,255,255), (px, py), 2)

            if r > wave["max"]:
                shockwaves.remove(wave)
                
        if screen_shake > 0:
            offset_x = random.randint(-screen_shake, screen_shake)
            offset_y = random.randint(-screen_shake, screen_shake)
            screen.scroll(offset_x, offset_y)
            screen_shake -= 1
                
        for line in speed_lines[:]:
            x, y, length = line

            pygame.draw.line(
                screen,
                (180, 180, 180),
                (x, y),
                (x, y + length),
                3
            )

            line[1] += 40

            if line[1] > HEIGHT:
                speed_lines.remove(line)
                
        pygame.display.flip()