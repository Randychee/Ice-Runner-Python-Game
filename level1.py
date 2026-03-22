import pygame, random, os, math

WIDTH, HEIGHT = 1280, 720
TOP_ROAD_WIDTH = 600
BOTTOM_ROAD_WIDTH = 1040
MIN_PERSPECTIVE = 0.25

PLAYER_BASE_SIZE = 70
PLAYER_SPEED = 9
SPRINT_MULTIPLIER = 1.8
SPRINT_MAX = 3000        
SPRINT_COOLDOWN = 10000  
FRAME_DURATION = 80  
PROGRESS_MAX = 400

HUD_PRIMARY = (0, 242, 255)       
HUD_GLASS = (0, 200, 255, 40)     
HUD_BORDER = (200, 240, 255, 150) 
HUD_TEXT = (255, 255, 255)
HUD_LABEL = (200, 230, 255)

GO_RED = (255, 40, 60)
GO_DARK_PANEL = (10, 10, 16, 230)
GO_BUTTON_DARK = (30, 30, 40)
TITLE_GLOW_COLOR = (59, 130, 246) 

ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets")

def get_font(size, bold=False):
    possible_fonts = ["Orbitron", "Roboto", "Segoe UI", "Arial"]
    for f in possible_fonts:
        if f in pygame.font.get_fonts():
            return pygame.font.SysFont(f, size, bold=bold)
    return pygame.font.SysFont("arial", size, bold=bold)

def road_width_at_y(y):
    t = y / HEIGHT
    return TOP_ROAD_WIDTH + t * (BOTTOM_ROAD_WIDTH - TOP_ROAD_WIDTH)

def apply_grayscale(surface):
    rgb_surface = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    for x in range(surface.get_width()):
        for y in range(surface.get_height()):
            r, g, b, a = surface.get_at((x, y))
            gray = int(0.299 * r + 0.587 * g + 0.114 * b)
            rgb_surface.set_at((x, y), (gray, gray, gray, a))
    return rgb_surface

def safe_load(name):
    path = os.path.join(ASSET_DIR, name)
    try:
        img = pygame.image.load(path)
        img = img.convert_alpha()
        corner_color = img.get_at((0, 0))
        img.set_colorkey(corner_color)
        return img
    except:
        return pygame.Surface((32,32))

def load_gif(name):
    frames = []
    path = os.path.join(ASSET_DIR, name)
    try:
        from PIL import Image, ImageSequence
        gif = Image.open(path)
        for frame in ImageSequence.Iterator(gif):
            frame = frame.convert("RGBA")
            mode = frame.mode
            size = frame.size
            data = frame.tobytes()
            surf = pygame.image.fromstring(data, size, mode).convert_alpha()
            color_at_corner = surf.get_at((0, 0))
            if color_at_corner[0] < 10 and color_at_corner[1] < 10 and color_at_corner[2] < 10:
                 surf.set_colorkey(color_at_corner)
            frames.append(surf)
    except Exception as e:
        frames = [safe_load(name)]
    return frames

def load_4dir_sheet(filename, scale=None):
    path = os.path.join(ASSET_DIR, filename)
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
        surf = pygame.Surface((64, 64), pygame.SRCALPHA)
        surf.fill((255, 255, 0))
        return {"down": [surf], "left": [surf], "right": [surf], "up": [surf]}

def load_reindeer_sheet(filename, scale=None):
    path = os.path.join(ASSET_DIR, filename)
    try:
        sheet = pygame.image.load(path).convert_alpha()
        sheet_w, sheet_h = sheet.get_size()
        
        frame_w = sheet_w // 2
        frame_h = sheet_h // 3
        bg_color = sheet.get_at((0, 0))
        
        idle_frame = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
        idle_x = (sheet_w - frame_w) // 2
        idle_frame.blit(sheet, (0, 0), (idle_x, 0, frame_w, frame_h))
        if bg_color[3] == 255: 
            idle_frame.set_colorkey(bg_color)
        if scale:
            idle_frame = pygame.transform.smoothscale(idle_frame, scale)
            
        run_frames = []
        for i in range(2):
            f = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
            f.blit(sheet, (0, 0), (i * frame_w, frame_h, frame_w, frame_h))
            if bg_color[3] == 255: f.set_colorkey(bg_color)
            if scale: f = pygame.transform.smoothscale(f, scale)
            run_frames.append(f)
            
        for i in range(2):
            f = pygame.Surface((frame_w, frame_h), pygame.SRCALPHA)
            f.blit(sheet, (0, 0), (i * frame_w, frame_h * 2, frame_w, frame_h))
            if bg_color[3] == 255: f.set_colorkey(bg_color)
            if scale: f = pygame.transform.smoothscale(f, scale)
            run_frames.append(f)
            
        flipped_run = [pygame.transform.flip(f, True, False) for f in run_frames]
        return {"up": run_frames, "right": run_frames, "left": flipped_run, "down": run_frames}
    except Exception as e:
        surf = pygame.Surface((64, 64), pygame.SRCALPHA)
        surf.fill((255, 0, 0))
        return {"up": [surf], "left": [surf], "right": [surf], "down": [surf]}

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

def draw_glass_panel(screen, rect, radius=15):
    shape_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(shape_surf, HUD_GLASS, shape_surf.get_rect(), border_radius=radius)
    pygame.draw.rect(shape_surf, HUD_BORDER, shape_surf.get_rect(), 2, border_radius=radius)
    screen.blit(shape_surf, rect.topleft)

def draw_sprint_gauge(screen, x, y, radius, ratio):
    rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
    pygame.draw.arc(screen, (0, 60, 100), rect, math.radians(220), math.radians(500), 8) 
    
    if ratio > 0:
        span = math.radians(280) * ratio
        pygame.draw.arc(screen, HUD_PRIMARY, rect, math.radians(220), math.radians(220) + span, 8)

    font_tiny = pygame.font.SysFont("arial", 10, bold=True)
    font_lbl = pygame.font.SysFont("arial", 12)
    
    lbl = font_lbl.render("SPRINT", True, HUD_LABEL)
    hint = font_tiny.render("SHIFT", True, HUD_BORDER)
    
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
    lbl = font_lbl.render("ABILITY", True, HUD_LABEL)
    hint = font_tiny.render("SPACE", True, HUD_BORDER)
    screen.blit(lbl, (x - lbl.get_width()//2, y - 5))
    screen.blit(hint, (x - hint.get_width()//2, y + 15))

def draw_skill_bar(screen, icon, x, y, duration, end_time, now):
    bar_width = 120
    bar_height = 14
    icon_size = 32
    
    remaining = max(0, end_time - now)
    ratio = remaining / duration if remaining > 0 else 0
    if ratio <= 0: return 

    try:
        path = os.path.join(ASSET_DIR, icon)
        raw_img = pygame.image.load(path).convert_alpha()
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

def draw_game_over_title(screen, text, font, x, y):
    t_white = font.render(text, True, (255, 255, 255))
    t_glow = font.render(text, True, TITLE_GLOW_COLOR)
    rect = t_white.get_rect(center=(x, y))
    screen.blit(t_glow, (rect.x, rect.y + 4))
    screen.blit(t_white, rect)

def pause_menu(screen):
    font = get_font(48, bold=True)
    small = get_font(24)
    clock = pygame.time.Clock()
    
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((10, 20, 40))
    
    cont_rect = pygame.Rect(WIDTH//2-120, HEIGHT//2-40, 240, 50)
    quit_rect = pygame.Rect(WIDTH//2-120, HEIGHT//2+30, 240, 50)

    while True:
        clock.tick(60)
        screen.blit(overlay, (0,0))

        title = font.render("MISSION PAUSED", True, HUD_PRIMARY)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 120))

        pygame.draw.rect(screen, HUD_PRIMARY, cont_rect, border_radius=10)
        pygame.draw.rect(screen, (200, 50, 50), quit_rect, border_radius=10)

        t1 = small.render("RESUME", True, (0,0,0))
        t2 = small.render("ABORT", True, (255,255,255))
        
        screen.blit(t1, (cont_rect.centerx - t1.get_width()//2, cont_rect.centery - t1.get_height()//2))
        screen.blit(t2, (quit_rect.centerx - t2.get_width()//2, quit_rect.centery - t2.get_height()//2))

        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT: return False
            if e.type == pygame.MOUSEBUTTONDOWN:
                if cont_rect.collidepoint(e.pos): return True
                if quit_rect.collidepoint(e.pos): return False

class Rock:
    def __init__(self):
        self.active = False

    def spawn(self):
        self.active = True
        self.y = HEIGHT + 40
        self.road_ratio = random.uniform(0.1, 0.9)
        self.base_size = random.choice([50, 70, 90])
        self.frame = 0
        self.last_frame = 0

        pick = random.choice(["tree", "wolf", "ice", "pizza", "clock", "med"])
        self.name = pick
        self.kind = "powerup" if pick in ["pizza", "clock", "med"] else "obstacle"

    def update(self, slow_timer, speed):
        if not self.active: return
        self.y -= speed * (0.5 if pygame.time.get_ticks() < slow_timer else 1)
        if self.y < -120: self.active = False
        if self.name == "wolf":
            self.road_ratio += math.sin(pygame.time.get_ticks() * 0.005) * 0.002
            self.road_ratio = max(0.1, min(0.9, self.road_ratio))

    def draw(self, screen, images):
        if not self.active: return None

        perspective = max(MIN_PERSPECTIVE, 1 - self.y / HEIGHT)
        size = int(self.base_size * perspective)

        road_w = road_width_at_y(self.y)
        left = WIDTH // 2 - road_w // 2
        x = int(left + self.road_ratio * road_w)

        if self.name == "wolf":
            frames = images["wolf"]
            now = pygame.time.get_ticks()
            if now - self.last_frame > 120:
                self.frame = (self.frame + 1) % len(frames)
                self.last_frame = now
            surf = frames[self.frame]
            surf = pygame.transform.smoothscale(surf, (size, size))
            surf = pygame.transform.rotate(surf, 270)
        else:
            surf = pygame.transform.smoothscale(images[self.name], (size, size))

        screen.blit(surf, (x - size // 2, int(self.y - size // 2)))
        self.rect = pygame.Rect(x - size // 2, int(self.y - size // 2), size, size)
        return self.rect

class Snowflake:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(-50, HEIGHT)
        self.size = random.randint(1, 5)
        self.speed = random.uniform(0, 3)
        self.wind = random.uniform(0, 1)
        self.color = (255, 255, 255)
        
    def update(self):
        self.y += self.speed
        self.x += self.wind
        if self.y > HEIGHT:
            self.y = random.randint(-50, -10)
            self.x = random.randint(0, WIDTH)
            
    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)

def draw_mountain(screen, bg_img, bg_y, distance):
    if bg_img:
        screen.blit(bg_img, (0, int(bg_y) - HEIGHT))
        screen.blit(bg_img, (0, int(bg_y)))
    else:
        screen.fill((135, 206, 235))

SCORE_FILE = os.path.join(os.path.dirname(__file__), "scoreboard.txt")
def load_highscore():
    best = 0
    try:
        with open(SCORE_FILE, "r") as f:
            level = None
            for line in f:
                line = line.strip()
                if line == "LEVEL 1": level = 1
                elif line.startswith("LEVEL"): level = None
                elif level == 1 and "," in line:
                    parts = line.split(",")
                    if len(parts) >= 2:
                        best = max(best, int(parts[1]))
    except: pass
    return best

def run(screen, selected_char):
    dying = False
    death_timer = 0
    death_freeze_until = 0
    death_x, death_y, death_vx, death_vy = 0, 0, 0, 0
    death_angle, death_spin = 0, 0
    
    sound_played = False
    
    clock = pygame.time.Clock()
    font_dist = get_font(28, bold=True)
    font_lbl = pygame.font.SysFont("arial", 12)
    
    font_go_title = get_font(80, bold=True)
    font_go_stat_val = get_font(48, bold=True)
    font_go_label = get_font(14)
    font_go_btn = get_font(20, bold=True)

    game_over = False
    
    try:
        gameover_bg_img = pygame.transform.scale(pygame.image.load(os.path.join(ASSET_DIR, "screen.png")), (WIDTH, HEIGHT))
    except:
        gameover_bg_img = None

    high_score = load_highscore()

    try:
        pygame.mixer.music.load(os.path.join(ASSET_DIR, "ChristmasDay2006v2.flac"))
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
    except Exception as e:
        pass

    try:
        death_sfx = pygame.mixer.Sound(os.path.join(ASSET_DIR, "super-mario-death-sound-sound-effect.mp3"))
        death_sfx.set_volume(0.7)
    except:
        death_sfx = None
        
    try:
        crash_sfx = pygame.mixer.Sound(os.path.join(ASSET_DIR, "stop.flac"))
        crash_sfx.set_volume(0.8)
    except:
        crash_sfx = None

    try:
        lightning_sfx = pygame.mixer.Sound(os.path.join(ASSET_DIR, "zap-electro.mp3"))
        lightning_sfx.set_volume(0.6)
    except:
        lightning_sfx = None

    try:
        pickup_sfx = pygame.mixer.Sound(os.path.join(ASSET_DIR, "coin.flac"))
        pickup_sfx.set_volume(0.6)
    except:
        pickup_sfx = None

    if selected_char == "A":
        animations = load_reindeer_sheet("reindeer.png")
    else:
        animations = load_4dir_sheet("pikachu1.png")
        try:
            LIGHTNING_ANIM = load_gif("GIF_VFX4.gif")
        except:
            LIGHTNING_ANIM = [pygame.Surface((64,64))] 

    try:
        HIT_ANIM = load_gif("Preview.gif")
    except:
        HIT_ANIM = [pygame.Surface((64,64))]

    try:
        bg_img = pygame.transform.scale(pygame.image.load(os.path.join(ASSET_DIR, "level1background.png")).convert(), (WIDTH, HEIGHT))
    except:
        bg_img = None

    images = {
        "tree": safe_load("christmastree.png"),
        "wolf": load_gif("wolfgif.gif"),
        "ice": safe_load("iceberg.webp"),
        "pizza": safe_load("pizza.png"),
        "clock": safe_load("clock.png"),
        "med": safe_load("medicine.png"),
    }

    player_x = WIDTH // 2
    player_y = 80
    frame = 0
    last_frame = pygame.time.get_ticks()
    facing = "right"

    invulnerable_timer = 0
    slow_timer = 0
    small_timer = 0
    OBSTACLE_SPEED = 6
    
    LIGHTNING_CD = 10000 
    last_lightning = -LIGHTNING_CD
    
    lightning_fx = []
    hit_fx = []
    
    sprint_left = SPRINT_MAX
    sprint_cooldown_until = 0
    sprinting = False

    progress = 0
    rainbow_index = 0
    RAINBOW = [(255,0,0),(255,127,0),(255,255,0),(0,255,0),(0,0,255),(75,0,130),(148,0,211)]

    rocks = [Rock() for _ in range(18)]
    snowflakes = [Snowflake() for _ in range(150)]
    next_spawn = 0
    distance = 0
    bg_y = 0

    running = True
    while running:
        clock.tick(60)
        now = pygame.time.get_ticks()
        fire_lightning = False

        for e in pygame.event.get():
            if e.type == pygame.QUIT: 
                pygame.mixer.music.stop() 
                return None
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    resume = pause_menu(screen)
                    if not resume: 
                        pygame.mixer.music.stop() 
                        return None
                if e.key == pygame.K_SPACE and selected_char == "B":
                    if now - last_lightning >= LIGHTNING_CD:
                        last_lightning = now
                        fire_lightning = True
                        if lightning_sfx: lightning_sfx.play()

        keys = pygame.key.get_pressed()
        speed = PLAYER_SPEED

        if selected_char == "A":
            if keys[pygame.K_LSHIFT] and sprint_left > 0:
                speed *= SPRINT_MULTIPLIER
                sprinting = True
                sprint_left -= clock.get_time()
            else:
                sprinting = False
                if sprint_left <= 0 and sprint_cooldown_until == 0:
                    sprint_cooldown_until = now + SPRINT_COOLDOWN

        if sprint_cooldown_until and now >= sprint_cooldown_until:
            sprint_left = SPRINT_MAX
            sprint_cooldown_until = 0
        elif not sprint_cooldown_until and not sprinting and sprint_left < SPRINT_MAX:
            sprint_left = min(SPRINT_MAX, sprint_left + 10)

        if not dying:
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player_x -= speed
                facing = "left"

            elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player_x += speed
                facing = "right"

        road_w = road_width_at_y(player_y)
        left_limit = WIDTH//2 - road_w//2
        right_limit = WIDTH//2 + road_w//2
        if not dying:
            player_x = max(left_limit+20, min(right_limit-20, player_x))

        size = PLAYER_BASE_SIZE if now >= small_timer else PLAYER_BASE_SIZE // 2

        if not dying:
            bg_y = (bg_y + (speed * 0.4)) % HEIGHT
            
        draw_mountain(screen, bg_img, bg_y, distance)

        if not dying:
            if now - last_frame >= FRAME_DURATION:
                frame += 1
                last_frame = now

            frame = frame % len(animations[facing])
            current_image = animations[facing][frame]
                
        surf = pygame.transform.smoothscale(current_image, (size, size))

        if not dying:
            angle = 300   

            if facing == "left":
                angle = 40
            elif facing == "right":
                angle = -40

            surf = pygame.transform.rotate(surf, angle)

        
        if now < slow_timer:
            surf = apply_grayscale(surf)
            
        final_surf = surf
        
        if now < invulnerable_timer and (now//120)%2==0: 
            final_surf.set_alpha(60)
        elif now < slow_timer:
            final_surf.set_alpha(180) 
        else: 
            final_surf.set_alpha(255)

        player_rect = surf.get_rect(center=(int(player_x), int(player_y)))
        hitbox_padding = int(size * 0.4) 
        player_hitbox = player_rect.inflate(-hitbox_padding, -hitbox_padding)
        
        if dying:
            if now >= death_freeze_until:
                death_vy += 0.6         
                death_x += death_vx
                death_y += death_vy
                death_angle += death_spin
            base = pygame.transform.smoothscale(current_image, (size, size))
            surf = pygame.transform.rotate(surf, 60)
            dead_surf = pygame.transform.rotate(base, death_angle)
            dead_rect = dead_surf.get_rect(center=(int(death_x), int(death_y)))
            screen.blit(dead_surf, dead_rect.topleft)
        else:
            screen.blit(final_surf, player_rect.topleft)

        if now >= next_spawn:
            for r in rocks:
                if not r.active:
                    r.spawn()
                    next_spawn = now + random.randint(550, 950)
                    break
        
        if dying and (death_y > HEIGHT + 100 or now >= death_timer):
            game_over = True
            dying = False
        
        for r in rocks:
            if not dying: r.update(slow_timer, OBSTACLE_SPEED)
            rect = r.draw(screen, images)
            
            if rect and rect.colliderect(player_hitbox):
                if not dying and not game_over:
                    if r.kind == "powerup":
                        if pickup_sfx: pickup_sfx.play()

                        if r.name == "pizza": invulnerable_timer = now + 3000
                        elif r.name == "clock": slow_timer = now + 3000
                        elif r.name == "med": small_timer = now + 3000
                        r.active = False
                    else:
                        if now >= invulnerable_timer:
                            dying = True
                            
                            if not sound_played:
                                pygame.mixer.music.stop()
                                if crash_sfx: crash_sfx.play()
                                if death_sfx: death_sfx.play()
                                sound_played = True
                            
                            clip = player_hitbox.clip(rect)
                            hit_x, hit_y = clip.center
                            hit_fx.append([hit_x, hit_y, 0, now])
                            
                            death_timer = now + 3000
                            death_freeze_until = now + 1000
                            death_x, death_y = player_rect.center
                            death_vx, death_vy = 0, 0
                            death_angle = 0
                            death_spin = random.choice([-12, 12])

        for fx in hit_fx[:]:
            hx, hy, h_frame, h_time = fx
            if h_frame < len(HIT_ANIM):
                frame_surf = HIT_ANIM[h_frame]
                rect = frame_surf.get_rect(center=(hx, hy))
                screen.blit(frame_surf, rect)
                
                if now - h_time > 50:
                    fx[2] += 1
                    fx[3] = now
            else:
                hit_fx.remove(fx)

        if fire_lightning:
            targets = [r for r in rocks if r.active and r.kind == "obstacle"]
            if targets:
                target = random.choice(targets)
                target.active = False
                start_pos = (player_rect.centerx, player_rect.centery)
                end_pos = (target.rect.centerx, target.rect.centery)
                lightning_fx.append([start_pos, end_pos, 0, now])

        if not dying:
            for fx in lightning_fx[:]:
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
                    lightning_fx.remove(fx)

        if not dying and not game_over:
            progress += 1
            distance += 1
            if progress >= PROGRESS_MAX:
                progress = 0
                rainbow_index = (rainbow_index + 1) % len(RAINBOW)
                OBSTACLE_SPEED += 1

        if not dying:
            for flake in snowflakes:
                flake.update()
                
        for flake in snowflakes:
            flake.draw(screen)

        panel_rect = pygame.Rect(30, 30, 240, 70)
        draw_glass_panel(screen, panel_rect)
        
        lbl_dist = font_lbl.render("CURRENT DISTANCE", True, HUD_LABEL)
        txt_dist = font_dist.render(f"{distance}", True, HUD_PRIMARY)
        txt_km = font_lbl.render("M", True, HUD_PRIMARY)
        
        screen.blit(lbl_dist, (50, 45)) 
        screen.blit(txt_dist, (50, 60)) 
        screen.blit(txt_km, (50 + txt_dist.get_width() + 5, 68))
        
        bar_x = WIDTH - 50
        bar_y_start = HEIGHT // 2 - 150
        bar_h = 300
        bar_w = 8
        pygame.draw.rect(screen, HUD_GLASS, (bar_x, bar_y_start, bar_w, bar_h), border_radius=4)
        fill_ratio = (distance % 1000) / 1000.0
        fill_h = int(bar_h * fill_ratio)
        pygame.draw.rect(screen, HUD_PRIMARY, (bar_x, bar_y_start + bar_h - fill_h, bar_w, fill_h), border_radius=4)
        lbl_prog = font_lbl.render("LEVEL PROGRESS", True, HUD_LABEL)
        lbl_prog = pygame.transform.rotate(lbl_prog, -90)
        screen.blit(lbl_prog, (bar_x - 20, bar_y_start + bar_h//2 - lbl_prog.get_height()//2))

        if selected_char == "A":
            ratio = sprint_left / SPRINT_MAX
            draw_sprint_gauge(screen, 80, HEIGHT - 80, 50, ratio)
            
        if selected_char == "B":
            time_passed = now - last_lightning
            ratio = min(1.0, time_passed / LIGHTNING_CD)
            draw_ability_gauge(screen, 80, HEIGHT - 80, 50, ratio)

        ui_x = WIDTH - 210
        ui_y = 20
        offset = 0

        if now < invulnerable_timer:
             draw_skill_bar(screen, "pizza.png", ui_x, ui_y + offset, 3000, invulnerable_timer, now)
             offset += 40
        if now < slow_timer:
             draw_skill_bar(screen, "clock.png", ui_x, ui_y + offset, 3000, slow_timer, now)
             offset += 40
        if now < small_timer:
             draw_skill_bar(screen, "medicine.png", ui_x, ui_y + offset, 3000, small_timer, now)
             offset += 40

        if game_over:
            if gameover_bg_img:
                screen.blit(gameover_bg_img, (0, 0))
            else:
                screen.fill((15, 15, 25))
            
            box_w, box_h = 450, 320
            box_x, box_y = WIDTH//2 - box_w//2, HEIGHT//2 - box_h//2 + 20
            
            panel_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
            pygame.draw.rect(panel_surf, GO_DARK_PANEL, panel_surf.get_rect(), border_radius=15)
            pygame.draw.rect(panel_surf, (255, 40, 60, 100), panel_surf.get_rect(), 1, border_radius=15)
            screen.blit(panel_surf, (box_x, box_y))

            draw_game_over_title(screen, "GAME OVER", font_go_title, WIDTH//2, box_y - 60)
            pygame.draw.rect(screen, GO_RED, (WIDTH//2 - 50, box_y - 15, 100, 3))

            lbl_reach = font_go_label.render("DISTANCE REACHED", True, (150, 150, 150))
            val_reach = font_go_stat_val.render(f"{distance}", True, (255, 255, 255))
            unit_reach = font_go_btn.render("m", True, GO_RED)
            
            screen.blit(lbl_reach, (box_x + 40, box_y + 60))
            screen.blit(val_reach, (box_x + 300, box_y + 50))
            screen.blit(unit_reach, (box_x + 300 + val_reach.get_width() + 5, box_y + 70))
            
            pygame.draw.line(screen, (50, 50, 60), (box_x + 40, box_y + 110), (box_x + box_w - 40, box_y + 110), 1)

            if distance > high_score:
                lbl_hs = font_go_label.render("NEW PERSONAL BEST ACHIEVED", True, (200, 200, 200))
                pygame.draw.circle(screen, GO_RED, (WIDTH//2 - 120, box_y + 140), 4)
                pygame.draw.circle(screen, GO_RED, (WIDTH//2 + 120, box_y + 140), 4)
                screen.blit(lbl_hs, (WIDTH//2 - lbl_hs.get_width()//2, box_y + 132))
            else:
                lbl_hs = font_go_label.render(f"PERSONAL BEST: {high_score} m", True, (100, 100, 100))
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

            footer_txt = font_lbl.render("SYSTEM FAILURE // ENVIRONMENTAL EXPOSURE // TERMINAL VELOCITY", True, (60, 60, 70))
            screen.blit(footer_txt, (WIDTH//2 - footer_txt.get_width()//2, HEIGHT - 30))

            pygame.display.flip()

            for e in pygame.event.get():
                if e.type == pygame.QUIT: 
                    pygame.mixer.music.stop() 
                    return None
                if e.type == pygame.MOUSEBUTTONDOWN:
                    if retry_rect.collidepoint(e.pos): return run(screen, selected_char)
                    if quit_rect.collidepoint(e.pos): 
                        pygame.mixer.music.stop() 
                        return distance
            continue

        pygame.display.flip()

    return distance