# This game was fully "vibe-coded" using pi coding agent and Minimax

import math
import random

import pygame
from pygame import Vector2

from main import GameState

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 100, 100)
GREEN = (148, 193, 12)
DARK_GREEN = (43, 51, 24)


class AsteroidsMenu(GameState):
    def __init__(self):
        super().__init__()
        self.font_large = pygame.font.Font("assets/fonts/arcade.ttf", 64)
        self.font_small = pygame.font.Font("assets/fonts/arcade.ttf", 40)
        logo = pygame.image.load("assets/images/asteroids_logo.png").convert()
        self.logo = pygame.transform.scale(logo, (200, 200))
        self.title_text = self.font_large.render("ASTEROIDS", True, WHITE)
        self.options = ["Easy", "Normal", "Hard", "Go Back"]
        self.selected_index = 0

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(BLACK)
        cx = surface.get_rect().centerx
        logo_rect = self.logo.get_rect(center=(cx, 140))
        surface.blit(self.logo, logo_rect)
        surface.blit(self.title_text, self.title_text.get_rect(center=(cx, 320)))
        for i, option in enumerate(self.options):
            color = RED if i == self.selected_index else WHITE
            text_surf = self.font_small.render(option, True, color)
            surface.blit(text_surf, text_surf.get_rect(center=(cx, 400 + i * 60)))

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_UP:
                self.selected_index = (self.selected_index - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_index = (self.selected_index + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                if self.selected_index == 0:
                    self.next_state = "ASTEROIDS_GAME"
                    self.persist = {
                        "lives": 5,
                        "asteroid_count": 3,
                        "asteroid_speed": 0.5,
                    }
                    self.done = True
                if self.selected_index == 1:
                    self.next_state = "ASTEROIDS_GAME"
                    self.persist = {
                        "lives": 3,
                        "asteroid_count": 4,
                        "asteroid_speed": 1.0,
                    }
                    self.done = True
                if self.selected_index == 2:
                    self.next_state = "ASTEROIDS_GAME"
                    self.persist = {
                        "lives": 1,
                        "asteroid_count": 6,
                        "asteroid_speed": 1.5,
                    }
                    self.done = True
                elif self.selected_index == 3:
                    self.next_state = "MENU"
                    self.done = True


class Ship:
    def __init__(self, x, y):
        self.position = Vector2(x, y)
        self.velocity = Vector2(0, 0)
        self.rotation = 0  # angle in radians
        self.rotation_speed = 4.5  # radians per second
        self.thrust = 200  # acceleration
        self.drag = 0.99  # friction
        self.radius = 15
        self.invulnerable = False
        self.invulnerable_timer = 0
        self.invulnerable_duration = 3.0
        self.blink_timer = 0
        self.visible = True

    def update(self, dt, screen_width, screen_height):
        # Update invulnerability
        if self.invulnerable:
            self.invulnerable_timer += dt
            self.blink_timer += dt
            if self.blink_timer >= 0.15:
                self.blink_timer = 0
                self.visible = not self.visible
            if self.invulnerable_timer >= self.invulnerable_duration:
                self.invulnerable = False
                self.visible = True

        # Apply drag (friction)
        self.velocity *= self.drag

        # Update position
        self.position += self.velocity * dt

        # Wrap around screen edges
        if self.position.x < 0:
            self.position.x = screen_width
        elif self.position.x > screen_width:
            self.position.x = 0
        if self.position.y < 0:
            self.position.y = screen_height
        elif self.position.y > screen_height:
            self.position.y = 0

    def rotate_left(self, dt):
        self.rotation -= self.rotation_speed * dt

    def rotate_right(self, dt):
        self.rotation += self.rotation_speed * dt

    def thrust_forward(self, dt):
        direction = Vector2(math.cos(self.rotation), math.sin(self.rotation))
        self.velocity += direction * self.thrust * dt

    def get_vertices(self):
        # Triangle vertices relative to center
        angle = self.rotation
        forward = Vector2(math.cos(angle), math.sin(angle))
        right = Vector2(math.cos(angle + math.pi / 2), math.sin(angle + math.pi / 2))
        up = Vector2(math.cos(angle + math.pi), math.sin(angle + math.pi))

        # Ship shape: pointy front, wider back
        p1 = self.position + forward * 20  # nose
        p2 = self.position + right * 12 + up * 15  # back right
        p3 = self.position + right * -12 + up * 15  # back left

        return [p1, p2, p3]

    def draw(self, surface):
        if not self.visible:
            return
        vertices = self.get_vertices()
        pygame.draw.polygon(surface, WHITE, vertices, 2)
        # Draw thrust flame when accelerating (optional visual)

    def make_invulnerable(self):
        self.invulnerable = True
        self.invulnerable_timer = 0
        self.blink_timer = 0
        self.visible = True


class Bullet:
    def __init__(self, position, rotation):
        self.position = Vector2(position)
        direction = Vector2(math.cos(rotation), math.sin(rotation))
        self.velocity = direction * 500  # bullet speed
        self.lifetime = 2.0  # seconds
        self.radius = 3

    def update(self, dt, screen_width, screen_height):
        self.position += self.velocity * dt
        self.lifetime -= dt

        # Wrap around screen
        if self.position.x < 0:
            self.position.x = screen_width
        elif self.position.x > screen_width:
            self.position.x = 0
        if self.position.y < 0:
            self.position.y = screen_height
        elif self.position.y > screen_height:
            self.position.y = 0

    def draw(self, surface):
        pygame.draw.circle(
            surface, WHITE, (int(self.position.x), int(self.position.y)), self.radius
        )


class Asteroid:
    SIZES = {
        "large": {"radius": 40, "points": 20, "speed_range": (30, 50)},
        "medium": {"radius": 25, "points": 50, "speed_range": (50, 80)},
        "small": {"radius": 12, "points": 100, "speed_range": (70, 120)},
    }

    def __init__(self, x=None, y=None, size="large", speed_multiplier=1.0):
        screen = pygame.display.get_surface()
        assert screen  # to shut un pylance
        screen_width = screen.get_width()
        screen_height = screen.get_height()

        # Spawn at random edge if no position given
        if x is None or y is None:
            edge = random.randint(0, 3)
            if edge == 0:  # top
                x, y = random.randint(0, screen_width), 0
            elif edge == 1:  # right
                x, y = screen_width, random.randint(0, screen_height)
            elif edge == 2:  # bottom
                x, y = random.randint(0, screen_width), screen_height
            else:  # left
                x, y = 0, random.randint(0, screen_height)

        self.position = Vector2(x, y)
        self.size = size
        self.radius = self.SIZES[size]["radius"]

        # Random velocity
        speed_range = self.SIZES[size]["speed_range"]
        speed = random.uniform(speed_range[0], speed_range[1]) * speed_multiplier
        angle = random.uniform(0, 2 * math.pi)
        self.velocity = Vector2(math.cos(angle), math.sin(angle)) * speed

        # Random rotation
        self.rotation = random.uniform(0, 2 * math.pi)
        self.rotation_speed = random.uniform(-2, 2)

        # Generate random polygon shape
        self.vertices = self._generate_shape()

    def _generate_shape(self):
        vertices = []
        num_vertices = random.randint(8, 12)
        for i in range(num_vertices):
            angle = (2 * math.pi * i) / num_vertices
            variance = random.uniform(0.7, 1.3)
            vx = math.cos(angle) * self.radius * variance
            vy = math.sin(angle) * self.radius * variance
            vertices.append((vx, vy))
        return vertices

    def update(self, dt, screen_width, screen_height):
        self.position += self.velocity * dt
        self.rotation += self.rotation_speed * dt

        # Wrap around screen
        if self.position.x < -self.radius:
            self.position.x = screen_width + self.radius
        elif self.position.x > screen_width + self.radius:
            self.position.x = -self.radius
        if self.position.y < -self.radius:
            self.position.y = screen_height + self.radius
        elif self.position.y > screen_height + self.radius:
            self.position.y = -self.radius

    def get_world_vertices(self):
        cos_r = math.cos(self.rotation)
        sin_r = math.sin(self.rotation)
        world_vertices = []
        for vx, vy in self.vertices:
            wx = self.position.x + vx * cos_r - vy * sin_r
            wy = self.position.y + vx * sin_r + vy * cos_r
            world_vertices.append((wx, wy))
        return world_vertices

    def draw(self, surface):
        world_verts = self.get_world_vertices()
        pygame.draw.polygon(surface, WHITE, world_verts, 2)


class AsteroidsGame(GameState):
    def __init__(self):
        super().__init__()
        self.font_large = pygame.font.Font("assets/fonts/arcade.ttf", 64)
        self.font_small = pygame.font.Font("assets/fonts/arcade.ttf", 40)
        self.bullets: list[Bullet] = []
        self.asteroids: list[Asteroid] = []
        self.ship: Ship | None = None
        self.score = 0
        self.lives = 3
        self.level = 1
        self.game_over = False
        self.screen_width = 800
        self.screen_height = 800
        self.bullet_sound = pygame.mixer.Sound("assets/sounds/asteroid_bullet.wav")
        self.asteroid_hit_sound = pygame.mixer.Sound("assets/sounds/asteroid_hit.wav")
        self.ship_collision = pygame.mixer.Sound(
            "assets/sounds/asteroids_ship_collision.wav"
        )
        self.game_over_sound = pygame.mixer.Sound(
            "assets/sounds/asteroids_game_over.wav"
        )

    def startup(self, persistent_data):
        self.lives = persistent_data.get("lives", 3)
        self.score = 0
        self.level = 1
        self.game_over = False
        self.bullets = []
        self.asteroids = []
        self.ship = Ship(self.screen_width // 2, self.screen_height // 2)
        self.ship.make_invulnerable()
        self.spawn_asteroids(
            persistent_data.get("asteroid_count", 4),
            persistent_data.get("asteroid_speed", 1.0),
        )

    def spawn_asteroids(self, count, speed_multiplier):
        self.asteroids = []
        for _ in range(count):
            self.asteroids.append(
                Asteroid(size="large", speed_multiplier=speed_multiplier)
            )

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                self.next_state = "ASTEROIDS_MENU"
                self.done = True
            elif event.key == pygame.K_r and self.ship and self.game_over:
                self.startup(self.persist)
            elif event.key == pygame.K_SPACE:
                self._fire_bullet()

        # Continuous rotation (key held down)
        keys = pygame.key.get_pressed()
        if self.ship and not self.game_over:
            if keys[pygame.K_LEFT]:
                self.ship.rotate_left(1 / 60)
            if keys[pygame.K_RIGHT]:
                self.ship.rotate_right(1 / 60)
            if keys[pygame.K_UP]:
                self.ship.thrust_forward(1 / 60)

    def _fire_bullet(self):
        if self.ship and len(self.bullets) < 5 and not self.game_over:
            self.bullet_sound.play()
            self.bullets.append(Bullet(self.ship.position, self.ship.rotation))

    def update(self, dt):
        if self.game_over:
            return

        # Update ship
        if self.ship:
            self.ship.update(dt, self.screen_width, self.screen_height)

        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update(dt, self.screen_width, self.screen_height)
            if bullet.lifetime <= 0:
                self.bullets.remove(bullet)

        # Update asteroids
        speed_multiplier = self.persist.get("asteroid_speed", 1.0)
        for asteroid in self.asteroids:
            asteroid.update(dt, self.screen_width, self.screen_height)

        # Check bullet-asteroid collisions
        self._check_bullet_asteroid_collisions(speed_multiplier)

        # Check ship-asteroid collision
        self._check_ship_asteroid_collision()

        # Check level complete
        if len(self.asteroids) == 0:
            self._next_level(speed_multiplier)

    def _check_bullet_asteroid_collisions(self, speed_multiplier):
        for bullet in self.bullets[:]:
            for asteroid in self.asteroids[:]:
                if (
                    bullet.position.distance_to(asteroid.position)
                    < asteroid.radius + bullet.radius
                ):
                    self.bullets.remove(bullet)
                    self.asteroid_hit_sound.play()
                    self._split_asteroid(asteroid, speed_multiplier)
                    self.asteroids.remove(asteroid)
                    break

    def _split_asteroid(self, asteroid: Asteroid, speed_multiplier):
        self.score += asteroid.SIZES[asteroid.size]["points"]
        if asteroid.size == "large":
            for _ in range(2):
                new_asteroid = Asteroid(
                    asteroid.position.x,
                    asteroid.position.y,
                    size="medium",
                    speed_multiplier=speed_multiplier,
                )
                self.asteroids.append(new_asteroid)
        elif asteroid.size == "medium":
            for _ in range(2):
                new_asteroid = Asteroid(
                    asteroid.position.x,
                    asteroid.position.y,
                    size="small",
                    speed_multiplier=speed_multiplier,
                )
                self.asteroids.append(new_asteroid)

    def _check_ship_asteroid_collision(self):
        if self.ship and not self.ship.invulnerable:
            for asteroid in self.asteroids:
                if (
                    self.ship.position.distance_to(asteroid.position)
                    < asteroid.radius + self.ship.radius
                ):
                    self.lives -= 1
                    self.ship_collision.play()
                    if self.lives <= 0:
                        self.game_over = True
                        self.game_over_sound.play()
                    else:
                        self.ship = Ship(
                            self.screen_width // 2, self.screen_height // 2
                        )
                        self.ship.make_invulnerable()
                    break

    def _next_level(self, speed_multiplier):
        self.level += 1
        self.spawn_asteroids(self.level + 3, speed_multiplier)

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(BLACK)

        # Draw HUD
        score_text = self.font_small.render(f"SCORE: {self.score}", True, WHITE)
        surface.blit(score_text, (20, 20))
        lives_text = self.font_small.render(f"LIVES: {self.lives}", True, WHITE)
        surface.blit(lives_text, (20, 60))
        level_text = self.font_small.render(f"LEVEL: {self.level}", True, WHITE)
        surface.blit(level_text, (20, 100))

        # Draw asteroids
        for asteroid in self.asteroids:
            asteroid.draw(surface)

        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(surface)

        # Draw ship
        if self.ship:
            self.ship.draw(surface)

        # Draw game over screen
        if self.game_over:
            game_over_text = self.font_large.render("GAME OVER", True, RED)
            rect = game_over_text.get_rect(
                center=(self.screen_width // 2, self.screen_height // 2 - 50)
            )
            surface.blit(game_over_text, rect)

            retry_text = self.font_small.render("[R] to restart", True, WHITE)
            rect = retry_text.get_rect(
                center=(self.screen_width // 2, self.screen_height // 2 + 20)
            )
            surface.blit(retry_text, rect)

            menu_text = self.font_small.render("ESC for menu", True, WHITE)
            rect = menu_text.get_rect(
                center=(self.screen_width // 2, self.screen_height // 2 + 70)
            )
            surface.blit(menu_text, rect)


class AsteroidsRetry(GameState):
    def __init__(self):
        super().__init__()
        self.font_large = pygame.font.Font("assets/fonts/arcade.ttf", 64)
        self.font_small = pygame.font.Font("assets/fonts/arcade.ttf", 44)
        self.score = 0

    def startup(self, persistent_data):
        self.score = persistent_data.get("score", 0)

    def draw(self, surface: pygame.surface.Surface):
        surface.fill(BLACK)
        cx = surface.get_rect().centerx
        cy = surface.get_rect().centery

        title_text = self.font_large.render("GAME OVER", True, RED)
        surface.blit(title_text, title_text.get_rect(center=(cx, cy - 100)))

        score_text = self.font_small.render(f"Final Score: {self.score}", True, WHITE)
        surface.blit(score_text, score_text.get_rect(center=(cx, cy - 20)))

        retry_text = self.font_small.render("[R] to Play Again", True, WHITE)
        surface.blit(retry_text, retry_text.get_rect(center=(cx, cy + 40)))

        menu_text = self.font_small.render("[M] for Main Menu", True, WHITE)
        surface.blit(menu_text, menu_text.get_rect(center=(cx, cy + 90)))

        difficulty_text = self.font_small.render(
            "[D] to Change Difficulty", True, WHITE
        )
        surface.blit(difficulty_text, difficulty_text.get_rect(center=(cx, cy + 140)))

    def handle_events(self, events: list[pygame.event.Event]):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_r:
                self.next_state = "ASTEROIDS_GAME"
                self.done = True
            elif event.key == pygame.K_m:
                self.next_state = "MENU"
                self.done = True
            elif event.key == pygame.K_d:
                self.next_state = "ASTEROIDS_MENU"
                self.done = True
            elif event.key == pygame.K_ESCAPE:
                self.next_state = "MENU"
                self.done = True
