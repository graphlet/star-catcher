import pygame
import random
from pygame import Vector2

WIDTH, HEIGHT = 800, 600
ACCEL = 2600
FRICTION = 6.0
PLAYER_RADIUS = 16
STAR_RADIUS = 10
ENEMY_RADIUS = 14
ENEMY_START_SPEED = 140
ENEMY_SPEEDUP = 8
STAR_SPAWN_BUFFER = 20
ENEMY_SPAWN_BUFFER = 200

BACKGROUND = (18, 20, 32)
BLUE, YELLOW, RED = (90, 170, 255), (255, 210, 70), (240, 80, 90)
WHITE = (235, 235, 245)


def random_point(margin=40):
    return Vector2(
        random.uniform(margin, WIDTH - margin),
        random.uniform(margin, HEIGHT - margin)
    )

def touching(a, a_radius, b, b_radius):
    return a.distance_to(b) < a_radius + b_radius

def read_direction():
    keys = pygame.key.get_pressed()
    direction = Vector2(
        (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]),
        (keys[pygame.K_DOWN] - keys[pygame.K_UP])
    )
    return direction.normalize() if direction else direction

def get_next_pos(pos, distance):
    new_pos = random_point()
    while new_pos.distance_to(pos) < distance:
        new_pos = random_point()
    return new_pos

def draw(screen, font, game):
    screen.fill(BACKGROUND)
    pygame.draw.circle(screen, YELLOW, game.star, STAR_RADIUS)
    pygame.draw.circle(screen, BLUE, game.player, PLAYER_RADIUS)
    
    for enemy in game.enemies:
        pygame.draw.circle(screen, RED, enemy.pos, ENEMY_RADIUS)
    
    screen.blit(font.render(f"Score {game.score}", True, WHITE), (16 , 12))
    if game.game_over:
        text = font.render("Game over - press Space", True, WHITE)
        screen.blit(text, text.get_rect(center=(WIDTH / 2, HEIGHT / 2)))

class Enemy:
    
    def __init__(self, position, speed):
        self.pos = position
        self.vel = Vector2(speed, 0).rotate(random.uniform(0, 360))
        
    def update(self, dt):
        self.pos += self.vel * dt
        
        if self.pos.x < ENEMY_RADIUS:
            self.vel.x = abs(self.vel.x)
        elif self.pos.x > WIDTH - ENEMY_RADIUS:
            self.vel.x = -abs(self.vel.x)
        
        if self.pos.y < ENEMY_RADIUS:
            self.vel.y = abs(self.vel.y)
        elif self.pos.y > HEIGHT - ENEMY_RADIUS:
            self.vel.y = -abs(self.vel.y)
        
class Game:
    
    def __init__(self):
        self.player = Vector2(WIDTH / 2, HEIGHT / 2)
        self.velocity = Vector2(0, 0)
        self.star = get_next_pos(self.player, PLAYER_RADIUS + STAR_RADIUS + STAR_SPAWN_BUFFER)
        self.enemies = []
        self.score = 0
        self.game_over = False
          
    def update(self, dt, direction):
        if self.game_over:
            return

        self.velocity += direction * ACCEL * dt
        self.velocity -= self.velocity * min(FRICTION * dt, 1)
        self.player += self.velocity * dt
        self.player.x = pygame.math.clamp(self.player.x, PLAYER_RADIUS, WIDTH - PLAYER_RADIUS)
        self.player.y = pygame.math.clamp(self.player.y, PLAYER_RADIUS, HEIGHT - PLAYER_RADIUS)  

        for enemy in self.enemies:
            enemy.update(dt)
            if touching(self.player, PLAYER_RADIUS, enemy.pos, ENEMY_RADIUS):
                self.game_over = True
        
        if self.game_over:
            return
                
        if touching(self.player, PLAYER_RADIUS, self.star, STAR_RADIUS):
            self.score += 1
            self.star = get_next_pos(self.player, PLAYER_RADIUS + STAR_RADIUS + STAR_SPAWN_BUFFER)
            self.spawn_enemy()
            
    def spawn_enemy(self):
        position = get_next_pos(self.player, ENEMY_SPAWN_BUFFER)
        speed = ENEMY_START_SPEED + ENEMY_SPEEDUP * self.score
        self.enemies.append(Enemy(position, speed))
            
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Star Catcher")
    font = pygame.font.Font(None, 40)
    clock = pygame.time.Clock()
    game = Game()
    
    running = True
    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                if game.game_over:
                    game = Game()
                    
        game.update(dt, read_direction())
        draw(screen, font, game)
        pygame.display.flip()

    pygame.quit()
    
if __name__ == "__main__":
    main()

