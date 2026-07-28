import heapq
import math
import random
import sys
import pygame

# ==============================================================================
# 1. CONSTANTS & THEME
# ==============================================================================
WIDTH, HEIGHT = 672, 800
TILE_SIZE = 24
FPS = 60

BG_COLOR = (30, 30, 46)
WALL_COLOR = (13, 185, 215)
DOT_COLOR = (192, 202, 245)
POWER_COLOR = (247, 118, 142)
PLAYER_COLOR = (224, 175, 104)
AUTO_COLOR = (166, 227, 161)
GHOST_RED = (243, 139, 168)
GHOST_PINK = (245, 194, 231)
GHOST_BLUE = (137, 220, 235)
GHOST_SCARED = (30, 100, 200)
GHOST_DEAD = (100, 100, 100)
TEXT_COLOR = (169, 177, 214)
WIN_COLOR = (166, 227, 161)

LEVEL_MAP = [
    "1111111111111111111111111111",
    "1000000000000110000000000001",
    "1011110111110110111110111101",
    "1311110111110110111110111131",
    "1011110111110110111110111101",
    "1000000000000000000000000001",
    "1011110110111111110110111101",
    "1011110110111111110110111101",
    "1000000110000110000110000001",
    "1111110111112112111110111111",
    "2222210111112112111110122222",
    "2222210112222222222110122222",
    "2222210112111221112110122222",
    "1111110112122222212110111111",
    "2222220222122222212220222222",
    "1111110112122222212110111111",
    "2222210112111111112110122222",
    "2222210112222222222110122222",
    "2222210112111111112110122222",
    "1111110112111111112110111111",
    "1000000000000110000000000001",
    "1011110111110110111110111101",
    "1300110000000000000000110031",
    "1110110110111111110110110111",
    "1110110110111111110110110111",
    "1000000110000110000110000001",
    "1011111111110110111111111101",
    "1011111111110110111111111101",
    "1000000000000000000000000001",
    "1111111111111111111111111111"
]

ROWS, COLS = len(LEVEL_MAP), len(LEVEL_MAP[0])
DIR_VECTORS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0), 'S': (0, 0)}

# ==============================================================================
# 2. PATHFINDING & ALGORITHMS
# ==============================================================================
def get_neighbors(grid, node):
    neighbors = []
    c, r = node
    for dc, dr in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
        nc, nr = c + dc, r + dr
        if nc < 0:
            nc = COLS - 1
        elif nc >= COLS:
            nc = 0
        if 0 <= nr < ROWS and grid[nr][nc] != 1:
            neighbors.append((nc, nr))
    return neighbors

def dijkstra_search(grid, start, goal):
    if start == goal:
        return []
    frontier = []
    heapq.heappush(frontier, (0, start))
    came_from = {start: None}
    cost_so_far = {start: 0}

    while frontier:
        current = heapq.heappop(frontier)[1]
        if current == goal:
            path = []
            while current != start:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path

        for next_node in get_neighbors(grid, current):
            new_cost = cost_so_far[current] + 1
            if next_node not in cost_so_far or new_cost < cost_so_far[next_node]:
                cost_so_far[next_node] = new_cost
                heapq.heappush(frontier, (new_cost, next_node))
                came_from[next_node] = current
    return []

def minimax(grid_data, player_pos, ghost_positions, depth, alpha, beta, is_maximizing):
    dists = [abs(player_pos[0] - g[0]) + abs(player_pos[1] - g[1]) for g in ghost_positions]
    closest_ghost_dist = min(dists) if dists else 100

    if closest_ghost_dist <= 1:
        return -100000 + depth
    if depth == 0:
        score = closest_ghost_dist * 20
        dots = [(c, r) for r in range(ROWS) for c in range(COLS) if grid_data[r][c] in [0, 3]]
        if dots:
            score -= min([abs(player_pos[0] - d[0]) + abs(player_pos[1] - d[1]) for d in dots]) * 15
        return score

    if is_maximizing:
        max_eval = -float('inf')
        for move in get_neighbors(grid_data, player_pos):
            eval_score = minimax(grid_data, move, ghost_positions, depth - 1, alpha, beta, False)
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return max_eval
    else:
        new_ghosts = []
        for g_pos in ghost_positions:
            mv = get_neighbors(grid_data, g_pos)
            if mv:
                new_ghosts.append(min(mv, key=lambda m: abs(m[0] - player_pos[0]) + abs(m[1] - player_pos[1])))
            else:
                new_ghosts.append(g_pos)
        return minimax(grid_data, player_pos, new_ghosts, depth - 1, alpha, beta, True)

# ==============================================================================
# 3. ENTITIES
# ==============================================================================
class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        angle = random.uniform(0, 6.28)
        v = random.uniform(2, 6)
        self.vx, self.vy = math.cos(angle) * v, math.sin(angle) * v
        self.color, self.life = color, 25

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surf):
        if self.life > 0:
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), 2)

class Player:
    def __init__(self, c, r):
        self.grid_pos = (c, r)
        self.pixel_pos = [c * TILE_SIZE + TILE_SIZE // 2, r * TILE_SIZE + TILE_SIZE // 2]
        self.target_grid = (c, r)
        self.direction = 'S'
        self.next_direction = 'S'
        self.auto_pilot = False
        self.speed = 4

    def update(self, grid, ghosts):
        if self.grid_pos == self.target_grid:
            if self.auto_pilot:
                ghost_coords = [g.grid_pos for g in ghosts if g.state != 'DEAD']
                best_move, best_val = self.grid_pos, -float('inf')
                for move in get_neighbors(grid, self.grid_pos):
                    # Penalty for reversing direction to prevent flickering
                    penalty = 0
                    if self.direction != 'S':
                        opp = (self.grid_pos[0] - DIR_VECTORS[self.direction][0],
                               self.grid_pos[1] - DIR_VECTORS[self.direction][1])
                        if move == opp:
                            penalty = -100
                    val = minimax(grid, move, ghost_coords, 4, -float('inf'), float('inf'), False) + penalty
                    if val > best_val:
                        best_val, best_move = val, move
                dc, dr = best_move[0] - self.grid_pos[0], best_move[1] - self.grid_pos[1]
                for k, v in DIR_VECTORS.items():
                    if v == (dc, dr):
                        self.next_direction = k

            v = DIR_VECTORS[self.next_direction]
            nc, nr = self.grid_pos[0] + v[0], self.grid_pos[1] + v[1]
            if nc < 0:
                nc = COLS - 1
            elif nc >= COLS:
                nc = 0

            if 0 <= nr < ROWS and grid[nr][nc] != 1:
                self.direction = self.next_direction
                self.target_grid = (nc, nr)
            else:
                v = DIR_VECTORS[self.direction]
                nc, nr = self.grid_pos[0] + v[0], self.grid_pos[1] + v[1]
                if nc < 0:
                    nc = COLS - 1
                elif nc >= COLS:
                    nc = 0
                if 0 <= nr < ROWS and grid[nr][nc] != 1:
                    self.target_grid = (nc, nr)
                else:
                    self.direction = 'S'

        dx = self.target_grid[0] * TILE_SIZE + TILE_SIZE // 2 - self.pixel_pos[0]
        dy = self.target_grid[1] * TILE_SIZE + TILE_SIZE // 2 - self.pixel_pos[1]
        dist = math.hypot(dx, dy)
        if dist <= self.speed:
            self.pixel_pos = [self.target_grid[0] * TILE_SIZE + TILE_SIZE // 2,
                              self.target_grid[1] * TILE_SIZE + TILE_SIZE // 2]
            self.grid_pos = self.target_grid
        else:
            self.pixel_pos[0] += (dx / dist) * self.speed
            self.pixel_pos[1] += (dy / dist) * self.speed

    def draw(self, surf):
        color = AUTO_COLOR if self.auto_pilot else PLAYER_COLOR
        pygame.draw.circle(surf, color, (int(self.pixel_pos[0]), int(self.pixel_pos[1])), TILE_SIZE // 2 - 2)

class Ghost:
    def __init__(self, c, r, color):
        self.grid_pos = (c, r)
        self.spawn = (c, r)
        self.pixel_pos = [c * TILE_SIZE + TILE_SIZE // 2, r * TILE_SIZE + TILE_SIZE // 2]
        self.target_grid = (c, r)
        self.color = color
        self.base_color = color
        self.state = 'CHASE'
        self.timer = 0
        self.speed = 3

    def update(self, grid, player_pos):
        if self.state == 'SCARED':
            self.timer -= 1
            self.color = GHOST_SCARED
            self.speed = 2
            if self.timer <= 0:
                self.state = 'CHASE'
                self.color = self.base_color
                self.speed = 3
        elif self.state == 'DEAD':
            self.color = GHOST_DEAD
            self.speed = 8
            if self.grid_pos == self.spawn:
                self.state = 'CHASE'
                self.color = self.base_color
                self.speed = 3

        if self.grid_pos == self.target_grid:
            target = self.spawn if self.state == 'DEAD' else player_pos
            if self.state == 'SCARED':
                n = get_neighbors(grid, self.grid_pos)
                self.target_grid = random.choice(n) if n else self.grid_pos
            else:
                path = dijkstra_search(grid, self.grid_pos, target)
                self.target_grid = path[0] if path else self.grid_pos

        dx = self.target_grid[0] * TILE_SIZE + TILE_SIZE // 2 - self.pixel_pos[0]
        dy = self.target_grid[1] * TILE_SIZE + TILE_SIZE // 2 - self.pixel_pos[1]
        dist = math.hypot(dx, dy)
        if dist <= self.speed:
            self.pixel_pos = [self.target_grid[0] * TILE_SIZE + TILE_SIZE // 2,
                              self.target_grid[1] * TILE_SIZE + TILE_SIZE // 2]
            self.grid_pos = self.target_grid
        else:
            self.pixel_pos[0] += (dx / dist) * self.speed
            self.pixel_pos[1] += (dy / dist) * self.speed

    def draw(self, surf):
        pygame.draw.circle(surf, self.color, (int(self.pixel_pos[0]), int(self.pixel_pos[1])), TILE_SIZE // 2 - 2)

# ==============================================================================
# 4. GAME ENGINE
# ==============================================================================
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Neon Pac-Man: AI Driven Pathfinding")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Consolas", 24, bold=True)
        self.reset()

    def reset(self):
        self.grid = [[int(c) for c in row] for row in LEVEL_MAP]
        self.player = Player(14, 22)
        self.particles = []
        self.ghosts = [Ghost(13, 11, GHOST_RED), Ghost(14, 11, GHOST_PINK), Ghost(15, 11, GHOST_BLUE)]
        self.score = 0
        self.over = False
        self.won = False

    def update(self):
        if self.over or self.won:
            return
        self.player.update(self.grid, self.ghosts)
        pc, pr = self.player.grid_pos
        if self.grid[pr][pc] == 0:
            self.grid[pr][pc] = 2
            self.score += 10
            if not any(0 in r or 3 in r for r in self.grid):
                self.won = True
        elif self.grid[pr][pc] == 3:
            self.grid[pr][pc] = 2
            self.score += 50
            for g in self.ghosts:
                if g.state != 'DEAD':
                    g.state, g.timer = 'SCARED', 480

        for g in self.ghosts:
            g.update(self.grid, self.player.grid_pos)
            if math.hypot(self.player.pixel_pos[0] - g.pixel_pos[0], self.player.pixel_pos[1] - g.pixel_pos[1]) < 18:
                if g.state == 'SCARED':
                    g.state = 'DEAD'
                    self.score += 200
                    for _ in range(20):
                        self.particles.append(Particle(g.pixel_pos[0], g.pixel_pos[1], g.base_color))
                elif g.state == 'CHASE':
                    self.over = True
                    for _ in range(40):
                        self.particles.append(Particle(self.player.pixel_pos[0], self.player.pixel_pos[1], PLAYER_COLOR))

        for p in self.particles[:]:
            p.update()
            if p.life <= 0:
                self.particles.remove(p)

    def draw(self):
        self.screen.fill(BG_COLOR)
        for r in range(ROWS):
            for c in range(COLS):
                x, y = c * TILE_SIZE, r * TILE_SIZE
                if self.grid[r][c] == 1:
                    pygame.draw.rect(self.screen, WALL_COLOR, (x + 2, y + 2, TILE_SIZE - 4, TILE_SIZE - 4), 1, 4)
                elif self.grid[r][c] == 0:
                    pygame.draw.circle(self.screen, DOT_COLOR, (x + TILE_SIZE // 2, y + TILE_SIZE // 2), 2)
                elif self.grid[r][c] == 3:
                    pulsing = 6 + math.sin(pygame.time.get_ticks() * 0.01) * 2
                    pygame.draw.circle(self.screen, POWER_COLOR, (x + TILE_SIZE // 2, y + TILE_SIZE // 2), int(pulsing))

        self.player.draw(self.screen)
        for g in self.ghosts:
            g.draw(self.screen)
        for p in self.particles:
            p.draw(self.screen)

        score_surf = self.font.render(f"SCORE: {self.score}  {'[AI AUTO-PILOT]' if self.player.auto_pilot else ''}", True, TEXT_COLOR)
        self.screen.blit(score_surf, (20, HEIGHT - 40))

        if self.over or self.won:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 20, 30, 180))
            self.screen.blit(overlay, (0, 0))
            txt = "SYSTEM FAILURE" if self.over else "MISSION COMPLETE"
            col = POWER_COLOR if self.over else WIN_COLOR
            self.screen.blit(self.font.render(txt, True, col), (WIDTH // 2 - 100, HEIGHT // 2))
            self.screen.blit(self.font.render("PRESS R TO REBOOT", True, TEXT_COLOR), (WIDTH // 2 - 110, HEIGHT // 2 + 40))

        pygame.display.flip()

    def run(self):
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN:
                    if (self.over or self.won) and e.key == pygame.K_r:
                        self.reset()
                    if e.key == pygame.K_SPACE:
                        self.player.auto_pilot = not self.player.auto_pilot
                    keys = {pygame.K_UP: 'U', pygame.K_DOWN: 'D', pygame.K_LEFT: 'L', pygame.K_RIGHT: 'R'}
                    if e.key in keys:
                        self.next_direction = keys[e.key]
            self.update()
            self.draw()
            self.clock.tick(FPS)

if __name__ == "__main__":
    Game().run()