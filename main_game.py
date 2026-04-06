import pygame
import sys
from collections import deque
import math

# --- 1. THIẾT LẬP HỆ THỐNG ---
pygame.init()
WIDTH, HEIGHT = 800, 950 # Điều chỉnh lại độ rộng chuẩn để cân đối
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SOKOBAN - TRANG PROJECT") 

TILE_SIZE = 65 
WHITE, P_GOLD = (255, 255, 255), (241, 196, 15)
P_RED, P_BLUE = (231, 76, 60), (52, 152, 219)
P_GREEN, P_DARK = (46, 204, 113), (44, 62, 80)

unlocked_level = 0 
global_hints = 3
level_stars = [0] * 60 

def get_font(size, bold=False):
    try: return pygame.font.SysFont("comicsansms", size, bold=bold)
    except: return pygame.font.SysFont("Arial", size, bold=bold)

# --- 2. ASSETS ---
def load_res(name, size=TILE_SIZE):
    try: return pygame.transform.scale(pygame.image.load(name).convert_alpha(), (size, size))
    except: return None

IMG_WALL, IMG_BOX = load_res("wall.png"), load_res("box1.png")
IMG_PLAYER, IMG_GOAL = load_res("player1.png"), load_res("goal.png")
try: IMG_BG = pygame.transform.scale(pygame.image.load("backrough.png"), (WIDTH, HEIGHT))
except: IMG_BG = None

# --- 3. DỮ LIỆU LEVEL (GIỮ NGUYÊN TOÀN BỘ LEVEL CỦA TRANG) ---
LEVELS_DATA = [
    # Level 1-20
    [[1,1,1,1,1,1],[1,0,0,4,0,1],[1,0,3,2,0,1],[1,0,0,0,0,1],[1,0,0,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,4,0,0,4,1],[1,0,3,2,3,1],[1,0,0,0,0,1],[1,0,0,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,4,0,0,1,1],[1,2,4,3,0,1],[1,0,3,0,0,1],[1,1,1,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,4,2,1,1],[1,0,4,3,1,1],[1,0,3,0,0,1],[1,1,0,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,0,0,4,1],[1,0,3,3,0,1],[1,0,2,1,1,1],[1,1,4,1,1,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,2,3,4,1],[1,0,0,0,0,1],[1,0,3,1,4,1],[1,0,0,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,1,1,4,1,1],[1,2,3,0,1,1],[1,0,3,0,0,1],[1,1,0,0,4,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,0,4,1,1],[1,0,0,3,2,1],[1,1,3,0,0,1],[1,1,0,4,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,0,0,1,1],[1,0,0,0,2,1],[1,1,3,3,0,1],[1,4,0,4,1,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,4,1,0,2,1],[1,4,0,3,1,1],[1,0,3,0,0,1],[1,0,0,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,0,0,1,1],[1,4,0,3,0,1],[1,1,3,0,0,1],[1,1,0,2,4,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,4,0,4,1],[1,2,3,3,1,1],[1,1,0,0,0,1],[1,1,0,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,2,0,0,1],[1,0,3,0,0,1],[1,3,0,1,1,1],[1,4,0,4,1,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,4,2,0,1,1],[1,0,0,3,1,1],[1,0,3,0,0,1],[1,1,0,0,4,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,2,0,0,1,1],[1,4,3,3,0,1],[1,0,0,1,0,1],[1,0,0,4,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,4,4,0,1,1],[1,0,2,3,1,1],[1,0,3,0,0,1],[1,1,0,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,4,0,0,0,1],[1,2,0,3,0,1],[1,1,1,3,0,1],[1,4,0,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,1,4,2,4,1],[1,0,3,3,1,1],[1,0,4,3,0,1],[1,0,0,0,0,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,1,0,4,0,1],[1,1,3,0,4,1],[1,2,0,3,3,1],[1,0,0,0,4,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,4,0,0,1],[1,0,3,2,0,1],[1,0,1,3,4,1],[1,0,3,0,4,1],[1,1,1,1,1,1]],
    # Level 21-43
    [[1,1,1,1,1,1,1],[1,1,1,0,0,0,1],[1,2,3,0,0,4,1],[1,4,3,3,0,0,1],[1,4,0,1,0,0,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,1,0,0,0,1],[1,0,0,3,0,1],[1,4,3,1,4,1],[1,0,0,3,2,1],[1,0,0,4,1,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,4,0,4,1,1,1],[1,0,4,0,3,0,1],[1,0,3,0,3,2,1],[1,1,1,1,0,0,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,4,4,0,1,1,1],[1,3,0,0,3,2,1],[1,0,4,3,0,0,1],[1,0,0,1,0,0,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,0,3,0,4,0,1],[1,0,3,3,0,0,1],[1,0,0,0,1,1,1],[1,4,4,2,1,1,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,0,0,0,3,4,1],[1,0,0,0,3,4,1],[1,0,0,1,3,4,1],[1,0,0,1,2,0,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,0,4,0,3,0,1],[1,0,0,3,3,0,1],[1,1,1,2,0,4,1],[1,1,1,0,4,0,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1,1],[1,4,1,1,1,0,0,1],[1,2,1,0,3,0,0,1],[1,4,3,0,0,0,0,1],[1,4,3,0,0,1,1,1],[1,1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,0,4,0,3,0,1],[1,0,0,0,0,0,1],[1,4,1,0,3,1,1],[1,0,0,4,3,2,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1,1],[1,4,1,0,0,1,1,1],[1,4,0,3,0,1,1,1],[1,0,0,3,3,0,0,1],[1,1,0,4,0,0,2,1],[1,1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1,1],[1,4,0,0,0,1,1,1],[1,4,1,1,0,3,0,1],[1,2,0,0,3,0,0,1],[1,0,4,0,3,0,0,1],[1,1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,1,0,0,0,1,1],[1,1,4,4,3,1,1],[1,0,0,4,0,0,1],[1,0,0,3,3,0,1],[1,1,1,1,2,0,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1,1],[1,1,1,1,0,0,1,1],[1,1,1,0,4,3,1,1],[1,0,0,3,4,0,1,1],[1,2,0,3,4,0,0,1],[1,1,1,1,0,0,0,1],[1,1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,4,0,0,1],[1,1,1,1,1,1,1,4,1,0,1],[1,1,1,1,1,1,1,4,1,0,1],[1,0,2,0,3,0,3,0,3,0,1],[1,0,1,0,1,0,1,0,1,1,1],[1,0,0,0,0,0,0,0,1,1,1],[1,1,1,1,1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,1,1,0,0,1,1],[1,1,2,3,4,1,1],[1,0,3,3,0,0,1],[1,0,4,0,4,0,1],[1,1,1,0,0,0,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1,1],[1,1,1,1,1,0,0,1],[1,1,1,0,3,3,0,1],[1,1,1,0,1,0,0,1],[1,1,0,4,1,3,2,1],[1,0,0,0,0,0,0,1],[1,0,4,4,1,1,1,1],[1,1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,1,0,0,0,1,1],[1,1,3,1,2,0,1],[1,1,0,3,0,0,1],[1,1,0,0,1,1,1],[1,0,3,4,0,0,1],[1,4,0,4,0,0,1],[1,1,1,1,1,1,1]],
    [[0,1,1,1,1,1,1,0],[0,1,0,0,0,0,1,0],[0,1,4,0,4,4,1,1],[1,1,1,3,0,2,0,1],[1,0,3,0,0,3,0,1],[1,0,0,0,1,1,1,1],[1,1,1,1,1,0,0,0]],
    [[1,1,1,1,1,1],[1,0,0,4,0,1],[1,0,3,2,0,1],[1,4,1,3,0,1],[1,0,3,0,4,1],[1,1,1,1,1,1]],
    [[1,1,1,1,1,1],[1,0,0,0,0,1],[1,4,3,2,0,1],[1,4,1,3,0,1],[1,4,3,0,0,1],[1,1,1,1,1,1]],
    [[0,0,0,0,0,1,1,1,1,1,0],[0,0,0,0,1,1,0,0,0,1,0],[0,0,0,0,1,0,0,1,0,1,0],[0,0,0,0,1,0,0,2,0,1,0],[0,0,0,0,1,0,0,0,0,1,0],[0,0,1,1,1,1,1,4,1,1,1],[0,0,1,0,0,0,0,4,0,0,1],[1,1,1,0,1,3,1,4,0,0,1],[1,0,0,3,3,0,0,1,1,1,1],[1,0,1,0,0,0,0,1,0,0,0],[1,0,0,0,1,1,1,1,0,0,0],[1,1,1,1,1,0,0,0,0,0,0]],
    [[1,1,1,1,1,1,1,1],[1,4,4,4,4,4,0,1],[1,3,0,1,1,3,0,1],[1,0,3,1,1,0,0,1],[1,0,0,3,2,3,0,1],[1,0,0,0,0,0,1,1],[1,1,1,1,1,1,1,0]],
    [[1,1,1,1,0,0,0],[1,0,0,1,1,1,1],[1,0,4,4,0,0,1],[1,0,4,2,3,0,1],[1,1,0,3,3,0,1],[0,1,1,1,0,0,1],[0,0,0,1,1,1,1]],
    #level 44-50
    [[0,1,1,1,1,1,1,1],[0,1,0,0,1,0,0,1],[1,1,0,0,1,0,0,1],[1,0,0,3,4,0,0,1],[1,0,2,4,3,0,1,1],[1,1,1,3,4,1,1,0],[0,0,1,0,0,1,0,0],[0,0,1,1,1,1,0,0]],
    [[0,0,1,1,1,1,1],[0,1,1,0,0,0,1],[1,1,0,0,0,0,1],[1,0,4,3,4,1,1],[1,0,3,4,3,0,1],[1,1,1,2,1,0,1],[0,0,1,0,0,0,1],[0,0,1,1,1,1,1]],
    [[0,0,0,0,1,1,1,1],[0,0,0,0,1,0,0,1],[1,1,1,1,1,0,0,1],[1,0,0,4,3,4,0,1],[1,0,0,3,4,3,1,1],[1,1,1,1,2,0,0,1],[0,0,0,1,0,0,0,1],[0,0,0,1,1,1,1,1]],
    [[1,1,1,1,0,0,0],[1,0,2,1,0,0,0],[1,0,0,1,1,1,1],[1,3,3,3,0,0,1],[1,4,4,4,0,0,1],[1,0,0,1,0,0,1],[1,0,0,1,0,0,1],[1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,1],[1,2,4,0,0,1,1],[1,4,3,0,3,0,1],[1,3,1,3,0,3,1],[1,4,1,0,0,0,1],[1,1,4,0,0,4,1],[1,1,1,1,1,1,1]],
    [[0,1,1,1,1,1,0],[0,1,0,0,0,1,0],[1,1,4,4,3,1,0],[1,0,0,4,0,1,0],[1,0,4,4,3,1,1],[1,1,3,3,3,0,1],[0,1,2,0,0,0,1],[0,1,1,1,1,1,1]],
    #level 51-60
    [[0,1,1,1,1,0,0,0],[0,1,0,0,1,0,0,0],[1,1,4,3,1,1,1,1],[1,2,4,3,0,0,0,1],[1,0,4,3,1,0,0,1],[1,1,0,0,0,0,0,1],[0,1,0,0,1,0,0,1],[0,1,1,1,1,1,1,1]],
    [[0,1,1,1,1,1,1,0],[1,1,0,0,0,0,1,1],[1,0,0,0,3,0,0,1],[1,0,1,4,1,0,0,1],[1,0,4,3,0,4,0,1],[1,0,3,1,4,1,0,1],[1,0,3,0,0,0,2,1],[1,1,0,1,0,0,1,1],[0,1,1,1,1,1,1,0]],
    [[1,1,1,1,0,0,0],[1,0,0,1,1,1,0],[1,0,0,0,0,1,0],[1,0,3,0,0,1,0],[1,1,1,0,1,1,1],[1,0,3,0,3,0,1],[1,4,4,2,4,4,1],[1,0,0,3,0,0,1],[1,1,1,0,0,1,1],[0,0,1,1,1,1,0]],
    [[0,0,1,1,1,1,1,1],[0,0,1,0,0,0,0,1],[1,1,1,3,3,3,0,1],[1,2,0,3,4,4,0,1],[1,0,3,4,4,4,1,1],[1,1,1,1,0,0,1,0],[0,0,0,1,1,1,1,0]],
    [[1,1,1,1,1,1,1,1],[1,4,0,1,0,0,0,1],[1,4,4,3,0,0,0,1],[1,4,3,0,3,3,0,1],[1,4,0,3,2,1,1,1],[1,1,1,1,1,1,0,0]],
    [[0,1,1,1,1,1,1,1],[1,1,4,3,4,1,2,1],[1,4,1,0,0,3,0,1],[1,3,0,0,0,3,0,1],[1,0,0,0,4,0,1,1],[1,1,1,1,1,1,1,0]],
    [[0,1,1,1,1,1,1,1],[1,1,0,0,0,0,0,1],[1,4,4,1,0,3,0,1],[1,4,4,3,3,3,1,1],[1,4,0,0,0,3,2,1],[1,1,1,1,1,1,1,1]],
    [[1,1,1,1,1,1,0,0],[1,4,0,0,2,1,1,1],[1,4,4,1,0,0,0,1],[1,4,3,3,3,3,0,1],[1,4,3,0,0,0,0,1],[1,1,1,1,1,1,1,1]],
    [[0,1,1,1,1,1,1,1,1,0],[0,1,0,0,0,0,0,0,1,0],[0,1,2,0,0,0,3,0,1,0],[1,1,0,1,1,1,3,0,1,0],[1,0,4,4,4,4,4,1,1,1],[1,0,3,0,3,0,3,0,0,1],[1,1,1,1,1,1,0,1,0,1],[0,0,0,0,0,1,0,0,0,1],[0,0,0,0,0,1,1,1,1,1]],
    [[0,0,0,0,0,1,1,1,1],[1,1,1,1,1,1,2,0,1],[1,0,0,1,0,0,4,0,1],[1,0,0,3,3,1,4,0,1],[1,0,0,1,0,4,4,1,1],[1,1,0,3,0,0,4,1,0],[1,1,3,1,1,0,0,1,0],[1,0,0,0,0,3,0,1,0],[1,0,0,0,1,1,1,1,0],[1,1,1,1,1,0,0,0,0]],
    [[1,1,1,1,0,0,0,0],[1,0,0,1,1,1,1,1],[1,0,0,3,0,0,0,1],[1,0,0,1,0,3,4,1],[1,1,0,1,1,0,1,1],[1,2,3,0,1,0,1,0],[1,4,3,0,0,0,1,0],[1,1,3,1,1,0,1,1],[0,1,0,4,1,0,4,1],[0,1,0,0,0,4,0,1],[0,1,0,0,1,0,0,1],[0,1,1,1,1,1,1,1]],

]


for i in range(len(LEVELS_DATA), 60):
    LEVELS_DATA.append([[1,1,1,1,1],[1,4,3,2,1],[1,1,1,1,1]])

# --- 4. LOGIC ---
def move_player(grid, static_map, dr, dc):
    rows, cols = len(grid), len(grid[0])
    try:
        r, c = next((ri, ci) for ri, row in enumerate(grid) for ci, v in enumerate(row) if v == 2)
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            if grid[nr][nc] in [0, 4]:
                grid[r][c] = static_map[r][c] if static_map[r][c] == 4 else 0
                grid[nr][nc] = 2
                return True
            elif grid[nr][nc] in [3, 5]:
                nnr, nnc = nr + dr, nc + dc
                if 0 <= nnr < rows and 0 <= nnc < cols and grid[nnr][nnc] in [0, 4]:
                    grid[nnr][nnc] = 5 if static_map[nnr][nnc] == 4 else 3
                    grid[nr][nc] = 2
                    grid[r][c] = static_map[r][c] if static_map[r][c] == 4 else 0
                    return True
    except: pass
    return False

def solve_bfs(current_grid, static_map):
    def get_state(g): return tuple(tuple(row) for row in g)
    try: 
        r_start, c_start = next((ri, ci) for ri, row in enumerate(current_grid) for ci, v in enumerate(row) if v == 2)
    except: return None
    queue = deque([(current_grid, [], (r_start, c_start))])
    visited = {get_state(current_grid)}
    while queue:
        curr_g, path, (curr_r, curr_c) = queue.popleft()
        if not any(3 in row for row in curr_g): return path
        if len(path) > 1000: continue
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_g = [list(row) for row in curr_g]
            if move_player(new_g, static_map, dr, dc):
                st = get_state(new_g)
                if st not in visited:
                    visited.add(st)
                    for ri, row in enumerate(new_g):
                        if 2 in row:
                            queue.append((new_g, path + [(dr, dc)], (ri, row.index(2))))
                            break
    return None

def draw_stars(surface, count, cx, y, size=30):
    for i in range(3):
        px = cx - (size * 2) + i * (size * 2)
        color = P_GOLD if i < count else (100, 100, 100)
        points = []
        for j in range(10):
            angle = j * (36 * (math.pi / 180)) - (math.pi / 2)
            r = size if j % 2 == 0 else size / 2.5
            points.append((px + r * math.cos(angle), y + r * math.sin(angle)))
        pygame.draw.polygon(surface, color, points); pygame.draw.polygon(surface, (0, 0, 0), points, width=2)

def draw_scene_internal(grid, static_map, steps, lvl_idx, hints, min_s):
    if IMG_BG: screen.blit(IMG_BG, (0, 0))
    else: screen.fill(WHITE)
    # Hiển thị số bước hiện tại và số bước ngắn nhất (Best)
    txt_st = get_font(28, True).render(f"STEPS: {steps}", True, P_DARK)
    txt_best = get_font(22, True).render(f"BEST STEPS: {min_s}", True, P_RED)
    screen.blit(txt_st, (WIDTH//2 - txt_st.get_width()//2, 10))
    screen.blit(txt_best, (WIDTH//2 - txt_best.get_width()//2, 45))
    
    rows, cols = len(grid), len(grid[0])
    ox, oy = (WIDTH - cols * 65) // 2, (HEIGHT - rows * 65) // 2 - 20
    for ri, row in enumerate(grid):
        for ci, val in enumerate(row):
            p = (ox + ci * 65, oy + ri * 65)
            if static_map[ri][ci] == 4: screen.blit(IMG_GOAL, p)
            if val == 1: screen.blit(IMG_WALL, p)
            elif val == 2: screen.blit(IMG_PLAYER, p)
            elif val in [3, 5]: screen.blit(IMG_BOX, p)
    pygame.display.flip()

# --- 5. GIAO DIỆN ---
def main_menu():
    while True:
        if IMG_BG: screen.blit(IMG_BG, (0, 0))
        else: screen.fill(P_DARK)
        t_surf = get_font(100, True).render("SOKOBAN", True, P_GOLD)
        screen.blit(t_surf, t_surf.get_rect(center=(WIDTH//2, 300)))
        b_p, b_q = pygame.Rect(WIDTH//2-140, 450, 280, 85), pygame.Rect(WIDTH//2-140, 570, 280, 85)
        pygame.draw.rect(screen, P_GREEN, b_p, border_radius=42); pygame.draw.rect(screen, P_RED, b_q, border_radius=42)
        txt_p = get_font(38, True).render("PLAY", True, WHITE); screen.blit(txt_p, txt_p.get_rect(center=b_p.center))
        txt_q = get_font(38, True).render("QUIT", True, WHITE); screen.blit(txt_q, txt_q.get_rect(center=b_q.center))
        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                if b_p.collidepoint(e.pos): level_selection()
                if b_q.collidepoint(e.pos): pygame.quit(); sys.exit()

def level_selection():
    global unlocked_level
    page = 0
    while True:
        if IMG_BG: screen.blit(IMG_BG, (0, 0))
        else: screen.fill(P_DARK)
        txt_title = get_font(50, True).render("SELECT LEVEL", True, WHITE)
        screen.blit(txt_title, txt_title.get_rect(center=(WIDTH//2, 75)))
        b_back = pygame.Rect(30, 50, 40, 50); pygame.draw.polygon(screen, P_RED, [(30, 75), (60, 55), (60, 95)])
        
        btns = []
        for i in range(page*10, min((page+1)*10, 60)):
            idx = i - page*10; col, row_idx = idx % 2, idx // 2
            r = pygame.Rect(WIDTH//2-250+col*260, 165+row_idx*125, 220, 100)
            locked = i > unlocked_level; bg = (255,255,255,230) if not locked else (70,70,70,200)
            pygame.draw.rect(screen, bg, r, border_radius=18)
            if not locked:
                txt_lv = get_font(26, True).render(f"Level {i+1}", True, P_DARK)
                screen.blit(txt_lv, txt_lv.get_rect(center=(r.centerx, r.top+35)))
                draw_stars(screen, level_stars[i], r.centerx, r.bottom-25, 15)
            else:
                txt_lock = get_font(24, True).render("LOCKED", True, (130,130,130))
                screen.blit(txt_lock, txt_lock.get_rect(center=r.center))
            btns.append((r, i, locked))
        
        # SỬA LỖI MŨI TÊN Ở ĐÂY - Vị trí cố định không phụ thuộc vào map
        b_prev, b_next = pygame.Rect(110, 810, 100, 50), pygame.Rect(WIDTH-210, 810, 100, 50)
        if page > 0: 
            pygame.draw.rect(screen, P_BLUE, b_prev, border_radius=12)
            pygame.draw.polygon(screen, WHITE, [(165,820),(145,835),(165,850)])
        if page < 5: 
            pygame.draw.rect(screen, P_BLUE, b_next, border_radius=12)
            pygame.draw.polygon(screen, WHITE, [(WIDTH-165,820),(WIDTH-145,835),(WIDTH-165,850)])
        
        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                if b_back.collidepoint(e.pos): return
                if page > 0 and b_prev.collidepoint(e.pos): page -= 1
                if page < 5 and b_next.collidepoint(e.pos): page += 1
                for r, idx, lock in btns:
                    if r.collidepoint(e.pos) and not lock: play_game(idx)

def play_game(lvl_idx):
    global global_hints, unlocked_level
    grid = [list(row) for row in LEVELS_DATA[lvl_idx]]; static_map = LEVELS_DATA[lvl_idx]
    path_found = solve_bfs(grid, static_map); min_s = len(path_found) if path_found else 15
    history, steps, won, hint_given = [], 0, False, False
    btns = [pygame.Rect(WIDTH//2-340+i*175, 830, 140, 70) for i in range(4)]
    
    while True:
        stars = 3 if steps <= min_s+4 else 2 if steps <= min_s+7 else 1
        if IMG_BG: screen.blit(IMG_BG, (0, 0))
        else: screen.fill(WHITE)
        
        # Header Info
        b_exit = pygame.Rect(30, 30, 30, 30); pygame.draw.polygon(screen, P_RED, [(30,45),(55,30),(55,60)])
        screen.blit(get_font(28, True).render(f"STEPS: {steps}", True, P_DARK), (WIDTH//2-60, 10))
        screen.blit(get_font(22, True).render(f"BEST STEPS: {min_s}", True, P_RED), (WIDTH//2-70, 45))
        screen.blit(get_font(30, True).render(f"HINT: {global_hints}", True, P_BLUE), (WIDTH-180, 25))
        screen.blit(get_font(30, True).render(f"LV {lvl_idx+1}", True, P_GOLD), (80, 25))
        
        # Map Drawing
        rows, cols = len(grid), len(grid[0])
        ox, oy = (WIDTH - cols * 65) // 2, (HEIGHT - rows * 65) // 2 - 20
        for ri, row in enumerate(grid):
            for ci, val in enumerate(row):
                p = (ox+ci*65, oy+ri*65)
                if static_map[ri][ci] == 4: screen.blit(IMG_GOAL, p)
                if val==1: screen.blit(IMG_WALL, p)
                elif val==2: screen.blit(IMG_PLAYER, p)
                elif val in [3, 5]: screen.blit(IMG_BOX, p)

        # Buttons
        labels = ["UNDO", "HINT", "AI", "RESET"]
        colors = [(80,80,150), (60,60,60), P_GREEN, (200,140,0)]
        for i, r in enumerate(btns):
            pygame.draw.rect(screen, colors[i], r, border_radius=15)
            lbl = get_font(22, True).render(labels[i], True, WHITE); screen.blit(lbl, lbl.get_rect(center=r.center))
            
        if won:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); overlay.fill((0,0,0,180)); screen.blit(overlay, (0,0))
            draw_stars(screen, stars, WIDTH//2, HEIGHT//2-50, 45)
            b_next_rect = pygame.Rect(WIDTH//2-80, HEIGHT//2+50, 160, 60); pygame.draw.rect(screen, P_GOLD, b_next_rect, border_radius=20)
            screen.blit(get_font(28, True).render("NEXT", True, P_DARK), (b_next_rect.x+45, b_next_rect.y+12))
            if not hint_given: global_hints += 1; hint_given = True
            if lvl_idx == unlocked_level and unlocked_level < 59: unlocked_level += 1
            if stars > level_stars[lvl_idx]: level_stars[lvl_idx] = stars

        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and not won:
                d = (0,-1) if e.key == pygame.K_LEFT else (0,1) if e.key == pygame.K_RIGHT else (-1,0) if e.key == pygame.K_UP else (1,0) if e.key == pygame.K_DOWN else None
                if d:
                    history.append(([list(row) for row in grid], steps))
                    if move_player(grid, static_map, d[0], d[1]):
                        steps += 1
                        if not any(3 in row for row in grid): won = True
            if e.type == pygame.MOUSEBUTTONDOWN:
                if b_exit.collidepoint(e.pos): return
                if won and b_next_rect.collidepoint(e.pos):
                    if lvl_idx < 59: return play_game(lvl_idx + 1)
                elif not won:
                    if btns[3].collidepoint(e.pos): return play_game(lvl_idx)
                    if btns[0].collidepoint(e.pos) and history: grid, steps = history.pop()
                    if btns[1].collidepoint(e.pos) and global_hints > 0:
                        p = solve_bfs(grid, static_map)
                        if p: global_hints -= 1; move_player(grid, static_map, p[0][0], p[0][1]); steps += 1
                        if not any(3 in row for row in grid): won = True
                    if btns[2].collidepoint(e.pos):
                        p = solve_bfs(grid, static_map)
                        if p:
                            for dr, dc in p: 
                                move_player(grid, static_map, dr, dc); steps += 1
                                draw_scene_internal(grid, static_map, steps, lvl_idx, global_hints, min_s); pygame.time.delay(50)
                            won = True

if __name__ == "__main__":
    main_menu()