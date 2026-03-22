import pygame
import sys
import random
import level1
import level2
import os

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ice Runner")
clock = pygame.time.Clock()

BG_DARK = (15, 23, 42)      
BG_LIGHT = (30, 41, 59)     
PRIMARY = (59, 130, 246)
PRIMARY_DARK = (29, 78, 216)
ACCENT_GLOW = (96, 165, 250)
RED_ACCENT = (248, 113, 113)
YELLOW_ACCENT = (250, 204, 21) 
WHITE = (255, 255, 255)
TEXT_GRAY = (148, 163, 184)
GLASS_FILL = (30, 41, 59, 180)  
GLASS_BORDER = (255, 255, 255, 30)
GLASS_HOVER = (255, 255, 255, 20)

def get_font(size, bold=False):
    possible_fonts = ["Orbitron", "Roboto", "Segoe UI", "Arial"]
    for f in possible_fonts:
        if f in pygame.font.get_fonts():
            return pygame.font.SysFont(f, size, bold=bold)
    return pygame.font.SysFont("arial", size, bold=bold)

font_title = get_font(70, bold=True)
font_subtitle = get_font(16)
font_header = get_font(24, bold=True)
font_body = get_font(18)
font_small = get_font(14)
font_tiny = get_font(12) 
font_icon = pygame.font.SysFont("segoeuisymbol", 24)

ASSET_DIR = "assets"
MENU_MUSIC_PATH = os.path.join(ASSET_DIR, "Christmas Special 2.wav") 

try:
    pygame.mixer.music.load(MENU_MUSIC_PATH)
    pygame.mixer.music.set_volume(0.5)
    
    click_sfx = pygame.mixer.Sound(os.path.join(ASSET_DIR, "ButtonClicks.mp3"))
    click_sfx.set_volume(0.2)
    
    has_audio = True
except Exception as e:
    print(f"Audio Error: {e}")
    has_audio = False

try:
    char1_img = pygame.transform.scale(pygame.image.load(os.path.join(ASSET_DIR, "raindeer.gif")).convert_alpha(), (80, 80))
    char2_img = pygame.transform.scale(pygame.image.load(os.path.join(ASSET_DIR, "pikachu.gif")).convert_alpha(), (80, 80))
except:
    char1_img = pygame.Surface((80,80)); char1_img.fill(WHITE)
    char2_img = pygame.Surface((80,80)); char2_img.fill(WHITE)

class Particle:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.size = random.randint(2, 5)
        self.speed_y = random.uniform(0.2, 0.8)
        self.alpha = random.randint(50, 150)
        
    def update(self):
        self.y -= self.speed_y
        if self.y < -10:
            self.y = HEIGHT + 10
            self.x = random.randint(0, WIDTH)

    def draw(self, surface):
        s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(s, (255, 255, 255, self.alpha), (self.size//2, self.size//2), self.size//2)
        surface.blit(s, (self.x, self.y))

particles = [Particle() for _ in range(50)]

def draw_glass_rect(surface, rect, radius=15, hover=False, active=False, color=GLASS_FILL):
    shape_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    fill_col = list(color)
    if len(fill_col) == 3: fill_col.append(255)

    if hover: fill_col[3] = min(255, fill_col[3] + 30)
    if active: 
        r, g, b = PRIMARY
        fill_col = [r, g, b, 40] 
    
    pygame.draw.rect(shape_surf, fill_col, shape_surf.get_rect(), border_radius=radius)
    border_col = PRIMARY if active else GLASS_BORDER
    width = 2 if active else 1
    pygame.draw.rect(shape_surf, border_col, shape_surf.get_rect(), width, border_radius=radius)
    surface.blit(shape_surf, rect.topleft)

def draw_gradient_btn(surface, rect, text, hover=False):
    color = PRIMARY_DARK if hover else PRIMARY
    shadow_rect = rect.move(0, 4)
    pygame.draw.rect(surface, (0, 0, 0, 100), shadow_rect, border_radius=12)
    pygame.draw.rect(surface, color, rect, border_radius=12)
    txt_surf = font_header.render(text, True, WHITE)
    txt_rect = txt_surf.get_rect(center=rect.center)
    surface.blit(txt_surf, txt_rect)
    if hover:
        pygame.draw.rect(surface, (255,255,255,50), rect, 2, border_radius=12)

def show_story_screen(screen, text_lines, char_img, bg_img):
    clock = pygame.time.Clock()
    
    box_w = 860
    box_h = 260
    box_x = WIDTH - box_w - 40
    box_y = HEIGHT - box_h - 40
    
    small_char = pygame.transform.smoothscale(char_img, (250, 250))
    char_rect = small_char.get_rect(bottomright=(box_x + box_w - 20, box_y + box_h - 20))
    
    story_font = get_font(20, bold=True)
    prompt_font = get_font(24, bold=True)
    prompt_surf = prompt_font.render("PRESS SPACE OR CLICK TO BEGIN", True, (150, 230, 255))
    
    alpha = 255
    alpha_dir = -5
    waiting = True
    
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    waiting = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button in (1, 3):
                    waiting = False
                
        if bg_img:
            screen.blit(bg_img, (0, 0))
        else:
            screen.fill(BG_DARK)
            
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(100)
        overlay.fill((0, 15, 30))
        screen.blit(overlay, (0, 0))
        
        glass_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        pygame.draw.rect(glass_surf, (30, 60, 100, 180), glass_surf.get_rect(), border_radius=15)
        pygame.draw.rect(glass_surf, (0, 200, 255, 120), glass_surf.get_rect(), width=4, border_radius=15)
        pygame.draw.rect(glass_surf, (150, 230, 255, 255), glass_surf.get_rect(), width=1, border_radius=15)
        screen.blit(glass_surf, (box_x, box_y))
        
        screen.blit(small_char, char_rect)
        
        start_y = box_y + 20
        for i, line in enumerate(text_lines):
            line_surf = story_font.render(line, True, WHITE)
            screen.blit(line_surf, (box_x + 40, start_y + (i * 32)))
            
        alpha += alpha_dir
        if alpha <= 50 or alpha >= 255:
            alpha_dir *= -1
            
        prompt_surf.set_alpha(alpha)
        
        screen.blit(prompt_surf, ((WIDTH // 2) - (prompt_surf.get_width() // 2), box_y - 45))
        
        pygame.display.flip()
        clock.tick(60)

SCORE_FILE = "scoreboard.txt"
def load_scores():
    scores = {1: [], 2: []}
    try:
        with open(SCORE_FILE, "r") as f:
            level = None
            for line in f:
                line = line.strip()
                if line == "LEVEL 1": level = 1
                elif line == "LEVEL 2": level = 2
                elif line and level and "," in line:
                    name, score = line.split(",")
                    scores[level].append((name, int(score)))
    except: pass
    return scores

def save_scores(scores):
    with open(SCORE_FILE, "w") as f:
        f.write("LEVEL 1\n")
        for name, score in scores[1][:5]: f.write(f"{name},{score}\n")
        f.write("\nLEVEL 2\n")
        for name, score in scores[2][:5]: f.write(f"{name},{score}\n")

scores = load_scores()
player_name = ""
selected_level = 1 
selected_char = "A"
input_active = False

CENTER_X = WIDTH // 2
INPUT_BOX = pygame.Rect(CENTER_X - 200, 160, 400, 50)
START_BTN = pygame.Rect(CENTER_X - 150, 230, 300, 60)

PANEL_WIDTH = 450
PANEL_HEIGHT = 280
LEVEL_PANEL_RECT = pygame.Rect(CENTER_X - 480, 330, PANEL_WIDTH, PANEL_HEIGHT)
CHAR_PANEL_RECT  = pygame.Rect(CENTER_X + 30, 330, PANEL_WIDTH, PANEL_HEIGHT)

LVL1_BTN = pygame.Rect(LEVEL_PANEL_RECT.x + 20, LEVEL_PANEL_RECT.y + 60, 410, 80)
LVL2_BTN = pygame.Rect(LEVEL_PANEL_RECT.x + 20, LEVEL_PANEL_RECT.y + 160, 410, 80)

CHAR1_BTN = pygame.Rect(CHAR_PANEL_RECT.x + 40, CHAR_PANEL_RECT.y + 60, 160, 180)
CHAR2_BTN = pygame.Rect(CHAR_PANEL_RECT.x + 250, CHAR_PANEL_RECT.y + 60, 160, 180)

SCORE_BTN = pygame.Rect(50, HEIGHT - 70, 180, 45)
HOWTO_BTN = pygame.Rect(WIDTH - 230, HEIGHT - 70, 180, 45)
CLOSE_OVERLAY_BTN = pygame.Rect(WIDTH//2 - 100, HEIGHT//2 + 210, 200, 50)

show_scoreboard = False
show_howto = False

if has_audio:
    pygame.mixer.music.play(-1)

while True:
    mouse_pos = pygame.mouse.get_pos()
    
    for p in particles: p.update()
    
    screen.fill(BG_DARK)
    for p in particles: p.draw(screen)
    
    title_surf = font_title.render("ICE RUNNER", True, WHITE)
    glow_surf = font_title.render("ICE RUNNER", True, (59, 130, 246)) 
    screen.blit(glow_surf, (CENTER_X - title_surf.get_width()//2, 40 + 4)) 
    screen.blit(title_surf, (CENTER_X - title_surf.get_width()//2, 40))
    
    lbl = font_small.render("PLAYER IDENTITY", True, PRIMARY)
    screen.blit(lbl, (INPUT_BOX.x, INPUT_BOX.y - 20))
    is_hover_input = INPUT_BOX.collidepoint(mouse_pos)
    border_col = PRIMARY if input_active or is_hover_input else (100, 116, 139)
    draw_glass_rect(screen, INPUT_BOX, radius=10, active=input_active)
    pygame.draw.rect(screen, border_col, INPUT_BOX, 2, border_radius=10)
    
    display_txt = player_name if player_name else "Enter Name"
    col = WHITE if player_name else TEXT_GRAY
    txt_s = font_body.render(display_txt, True, col)
    screen.blit(txt_s, (INPUT_BOX.x + 15, INPUT_BOX.y + 15))

    hover_start = START_BTN.collidepoint(mouse_pos)
    draw_gradient_btn(screen, START_BTN, "START MISSION", hover_start)

    draw_glass_rect(screen, LEVEL_PANEL_RECT, radius=20)
    head_l = font_header.render("Select Level", True, WHITE)
    screen.blit(head_l, (LEVEL_PANEL_RECT.x + 20, LEVEL_PANEL_RECT.y + 20))
    
    hover_l1 = LVL1_BTN.collidepoint(mouse_pos)
    draw_glass_rect(screen, LVL1_BTN, radius=12, hover=hover_l1, active=(selected_level==1))
    pygame.draw.rect(screen, (30, 58, 138), (LVL1_BTN.x+15, LVL1_BTN.y+15, 50, 50), border_radius=8) 
    l1_t1 = font_header.render("LEVEL 1: FROZEN PASS", True, WHITE)
    l1_t2 = font_small.render("Easy", True, TEXT_GRAY)
    screen.blit(l1_t1, (LVL1_BTN.x + 80, LVL1_BTN.y + 20))
    screen.blit(l1_t2, (LVL1_BTN.x + 80, LVL1_BTN.y + 50))
    if selected_level == 1:
        pygame.draw.circle(screen, PRIMARY, (LVL1_BTN.right - 30, LVL1_BTN.centery), 10)
    
    hover_l2 = LVL2_BTN.collidepoint(mouse_pos)
    draw_glass_rect(screen, LVL2_BTN, radius=12, hover=hover_l2, active=(selected_level==2))
    pygame.draw.rect(screen, (127, 29, 29), (LVL2_BTN.x+15, LVL2_BTN.y+15, 50, 50), border_radius=8) 
    l2_t1 = font_header.render("LEVEL 2: GLACIER PEAK", True, WHITE)
    l2_t2 = font_small.render("Hard", True, TEXT_GRAY)
    screen.blit(l2_t1, (LVL2_BTN.x + 80, LVL2_BTN.y + 20))
    screen.blit(l2_t2, (LVL2_BTN.x + 80, LVL2_BTN.y + 50))
    if selected_level == 2:
        pygame.draw.circle(screen, PRIMARY, (LVL2_BTN.right - 30, LVL2_BTN.centery), 10)

    draw_glass_rect(screen, CHAR_PANEL_RECT, radius=20)
    head_c = font_header.render("SELECT CHARACTER", True, WHITE)
    screen.blit(head_c, (CHAR_PANEL_RECT.x + 20, CHAR_PANEL_RECT.y + 20))

    hover_c1 = CHAR1_BTN.collidepoint(mouse_pos)
    draw_glass_rect(screen, CHAR1_BTN, radius=12, hover=hover_c1, active=(selected_char=="A"))
    screen.blit(char1_img, (CHAR1_BTN.centerx - 40, CHAR1_BTN.y + 20))
    c1_txt = font_small.render("BLIZZARD RUNNER", True, WHITE)  
    screen.blit(c1_txt, (CHAR1_BTN.centerx - c1_txt.get_width()//2, CHAR1_BTN.y + 110))
    c1_ab_label = font_tiny.render("ABILITY:", True, TEXT_GRAY)
    c1_ab_val   = font_tiny.render("SPRINT", True, ACCENT_GLOW)
    screen.blit(c1_ab_label, (CHAR1_BTN.centerx - (c1_ab_label.get_width() + c1_ab_val.get_width() + 5)//2, CHAR1_BTN.y + 135))
    screen.blit(c1_ab_val, (CHAR1_BTN.centerx - (c1_ab_label.get_width() + c1_ab_val.get_width() + 5)//2 + c1_ab_label.get_width() + 5, CHAR1_BTN.y + 135))
    
    hover_c2 = CHAR2_BTN.collidepoint(mouse_pos)
    draw_glass_rect(screen, CHAR2_BTN, radius=12, hover=hover_c2, active=(selected_char=="B"))
    screen.blit(char2_img, (CHAR2_BTN.centerx - 40, CHAR2_BTN.y + 20))
    c2_txt = font_small.render("VOLT STRIKER", True, WHITE)
    screen.blit(c2_txt, (CHAR2_BTN.centerx - c2_txt.get_width()//2, CHAR2_BTN.y + 110))
    c2_ab_label = font_tiny.render("ABILITY:", True, TEXT_GRAY)
    c2_ab_val   = font_tiny.render("LIGHTNING", True, YELLOW_ACCENT)
    screen.blit(c2_ab_label, (CHAR2_BTN.centerx - (c2_ab_label.get_width() + c2_ab_val.get_width() + 5)//2, CHAR2_BTN.y + 135))
    screen.blit(c2_ab_val, (CHAR2_BTN.centerx - (c2_ab_label.get_width() + c2_ab_val.get_width() + 5)//2 + c2_ab_label.get_width() + 5, CHAR2_BTN.y + 135))

    hover_sb = SCORE_BTN.collidepoint(mouse_pos)
    draw_glass_rect(screen, SCORE_BTN, radius=20, hover=hover_sb)
    sb_txt = font_small.render("SCOREBOARD", True, WHITE)
    screen.blit(sb_txt, (SCORE_BTN.centerx - sb_txt.get_width()//2, SCORE_BTN.centery - sb_txt.get_height()//2))
    
    hover_ht = HOWTO_BTN.collidepoint(mouse_pos)
    draw_glass_rect(screen, HOWTO_BTN, radius=20, hover=hover_ht)
    ht_txt = font_small.render("HOW TO PLAY", True, WHITE)
    screen.blit(ht_txt, (HOWTO_BTN.centerx - ht_txt.get_width()//2, HOWTO_BTN.centery - ht_txt.get_height()//2))

    if show_scoreboard or show_howto:
        dim = pygame.Surface((WIDTH, HEIGHT))
        dim.set_alpha(200); dim.fill(BG_DARK)
        screen.blit(dim, (0,0))
        overlay_rect = pygame.Rect(CENTER_X - 300, 100, 600, 550)
        draw_glass_rect(screen, overlay_rect, radius=20, color=(15, 23, 42, 240))
        pygame.draw.rect(screen, PRIMARY, overlay_rect, 2, border_radius=20)
        
        if show_scoreboard:
            head = font_title.render("SCOREBOARD", True, WHITE)
            screen.blit(head, (CENTER_X - head.get_width()//2, 130))
            s_l1 = font_header.render("LEVEL 1", True, ACCENT_GLOW)
            screen.blit(s_l1, (overlay_rect.x + 50, 220))
            for i, (n, s) in enumerate(scores[1]):
                txt = font_body.render(f"{i+1}. {n}  -  {s}", True, TEXT_GRAY)
                screen.blit(txt, (overlay_rect.x + 50, 260 + i*30))
            s_l2 = font_header.render("LEVEL 2", True, RED_ACCENT)
            screen.blit(s_l2, (overlay_rect.x + 350, 220))
            for i, (n, s) in enumerate(scores[2]):
                txt = font_body.render(f"{i+1}. {n}  -  {s}", True, TEXT_GRAY)
                screen.blit(txt, (overlay_rect.x + 350, 260 + i*30))
        
        if show_howto:
            head = font_title.render("HOW TO PLAY", True, WHITE)
            screen.blit(head, (CENTER_X - head.get_width()//2, 130))
            instructions = [
                "MISSION OBJECTIVES:",
                "• Navigate the treacherous terrain.",
                "• Avoid environmental hazards.",
                "• Collect tactical power-ups.",
                "• SURVIVE.",
                "",
                "CONTROLS:",
                "WASD / ARROWS : Movement",
                "SHIFT : Sprint (Blizzard Runner)",
                "SPACE : Lightning Strike (Volt Striker)"
            ]
            for i, line in enumerate(instructions):
                col = PRIMARY if i == 0 or "CONTROLS" in line else TEXT_GRAY
                t = font_body.render(line, True, col)
                screen.blit(t, (overlay_rect.x + 50, 220 + i*30))

        hover_close = CLOSE_OVERLAY_BTN.collidepoint(mouse_pos)
        col = RED_ACCENT if hover_close else (100, 100, 100)
        pygame.draw.rect(screen, col, CLOSE_OVERLAY_BTN, border_radius=15)
        cl_txt = font_header.render("Close", True, WHITE)
        screen.blit(cl_txt, (CLOSE_OVERLAY_BTN.centerx - cl_txt.get_width()//2, CLOSE_OVERLAY_BTN.centery - cl_txt.get_height()//2))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
            
        if event.type == pygame.MOUSEBUTTONDOWN:

            if has_audio: click_sfx.play()

            if show_scoreboard or show_howto:
                if CLOSE_OVERLAY_BTN.collidepoint(mouse_pos):
                    show_scoreboard = False; show_howto = False
            else:
                if INPUT_BOX.collidepoint(mouse_pos): input_active = True
                else: input_active = False
                
                if LVL1_BTN.collidepoint(mouse_pos): selected_level = 1
                if LVL2_BTN.collidepoint(mouse_pos): selected_level = 2
                if CHAR1_BTN.collidepoint(mouse_pos): selected_char = "A"
                if CHAR2_BTN.collidepoint(mouse_pos): selected_char = "B"
                if SCORE_BTN.collidepoint(mouse_pos): show_scoreboard = True
                if HOWTO_BTN.collidepoint(mouse_pos): show_howto = True
                
                if START_BTN.collidepoint(mouse_pos):
                    if player_name:
                        if has_audio: pygame.mixer.music.stop()
                        
                        score = None
                        
                        if selected_char == "A":
                             try:
                                sheet = pygame.image.load(os.path.join(ASSET_DIR, "reindeer.png")).convert_alpha()
                                fw, fh = sheet.get_width() // 2, sheet.get_height() // 3
                                selected_img = pygame.Surface((fw, fh), pygame.SRCALPHA)
                                selected_img.blit(sheet, (0, 0), ((sheet.get_width() - fw) // 2, 0, fw, fh))
                                selected_img = pygame.transform.flip(selected_img, True, False)
                             except:
                                selected_img = char1_img
                        else:
                             try:
                                sheet = pygame.image.load(os.path.join(ASSET_DIR, "pikachu1.png")).convert_alpha()
                                fw, fh = sheet.get_width() // 6, sheet.get_height() // 4
                                selected_img = pygame.Surface((fw, fh), pygame.SRCALPHA)
                                selected_img.blit(sheet, (0, 0), (0, 0, fw, fh))
                                selected_img.set_colorkey(sheet.get_at((0, 0)))
                             except:
                                selected_img = char2_img
                        
                        if selected_level == 1:
                            try:
                                bg_img = pygame.transform.scale(pygame.image.load(os.path.join(ASSET_DIR, "level1background.png")).convert(), (WIDTH, HEIGHT))
                            except:
                                bg_img = None
                                
                            story_text = [
                                "THE GREAT WINTER ANOMALY HAS BEGUN...",
                                "The Christmas delivery routes are completely frozen over.",
                                f"Chief {player_name}, you must push through the Frozen Pass.",
                                "Dodge the icebergs, wolves and christmas trees",
                                "collect pizza(invincible), medicine(become small) and clock items(slowdown)",
                                "and survive!"
                            ]
                            show_story_screen(screen, story_text, selected_img, bg_img)
                            score = level1.run(screen, selected_char)
                            
                        else:
                            try:
                                bg_img = pygame.transform.scale(pygame.image.load(os.path.join(ASSET_DIR, "snowy_bg.jpg")).convert(), (WIDTH, HEIGHT))
                            except:
                                bg_img = None
                                
                            story_text = [
                                "THE FROZEN PASS HAS BEEN CLEARED...",
                                "But the storm is growing stronger beyond the mountains.",
                                f"Chief {player_name}, you must now cross the deadly Glacier Peak.",
                                "The ice winds are harsher and enemies move faster.",
                                "Wolves hunt across the frozen field and obstacles fall from every direction.",
                                "Collect power skills to survive the chaos",
                                "and endure the ultimate winter challenge!"
                            ]
                            show_story_screen(screen, story_text, selected_img, bg_img)
                            score = level2.run(screen, selected_char)
                        
                        if score is not None:
                            scores[selected_level].append((player_name, int(score)))
                            scores[selected_level] = sorted(scores[selected_level], key=lambda x: x[1], reverse=True)[:5]
                            save_scores(scores)
                        
                        if has_audio:
                            try:
                                pygame.mixer.music.load(MENU_MUSIC_PATH)
                                pygame.mixer.music.play(-1)
                            except: pass
        
        if event.type == pygame.KEYDOWN:
            if input_active:
                if event.key == pygame.K_BACKSPACE: player_name = player_name[:-1]
                elif len(player_name) < 15 and event.unicode.isprintable(): player_name += event.unicode

    pygame.display.flip()
    clock.tick(60)