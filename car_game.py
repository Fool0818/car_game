import pygame
from pygame.locals import *
import random

pygame.init()

# ==============================
# Window Settings
# ==============================
window_width = 500
window_height = 500
window_size = (window_width, window_height)

game_window = pygame.display.set_mode(window_size)
pygame.display.set_caption("Car Game")

# ==============================
# Colors
# ==============================
COLOR_GRAY = (100, 100, 100)
COLOR_GREEN = (76, 208, 56)
COLOR_RED = (200, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_YELLOW = (255, 232, 0)

# ==============================
# Road Settings
# ==============================
road_width = 300
lane_marker_width = 10
lane_marker_height = 50

left_lane_x = 150
center_lane_x = 250
right_lane_x = 350
lane_positions = [left_lane_x, center_lane_x, right_lane_x]

road_rect = (100, 0, road_width, window_height)
left_border_rect = (95, 0, lane_marker_width, window_height)
right_border_rect = (395, 0, lane_marker_width, window_height)

lane_marker_offset_y = 0

# ==============================
# Player Settings
# ==============================
player_start_x = center_lane_x
player_start_y = 400

# ==============================
# Game Settings
# ==============================
clock = pygame.time.Clock()
frames_per_second = 120

is_game_over = False
game_speed = 2
player_score = 0


# ==============================
# Vehicle Classes
# ==============================
class Vehicle(pygame.sprite.Sprite):

    def __init__(self, image_surface, x_position, y_position):
        super().__init__()

        # Scale image to fit lane
        scale_ratio = 45 / image_surface.get_rect().width
        new_width = int(image_surface.get_rect().width * scale_ratio)
        new_height = int(image_surface.get_rect().height * scale_ratio)

        self.image = pygame.transform.scale(
            image_surface, (new_width, new_height)
        )

        self.rect = self.image.get_rect()
        self.rect.center = [x_position, y_position]


class PlayerVehicle(Vehicle):

    def __init__(self, x_position, y_position):
        player_image = pygame.image.load("images/car.png")
        super().__init__(player_image, x_position, y_position)


# ==============================
# Sprite Groups
# ==============================
player_sprite_group = pygame.sprite.Group()
enemy_vehicle_group = pygame.sprite.Group()

player_vehicle = PlayerVehicle(player_start_x, player_start_y)
player_sprite_group.add(player_vehicle)

# ==============================
# Load Vehicle Images
# ==============================
vehicle_image_files = [
    "pickup_truck.png",
    "semi_trailer.png",
    "taxi.png",
    "van.png"
]

enemy_vehicle_images = []
for file_name in vehicle_image_files:
    loaded_image = pygame.image.load("images/" + file_name)
    enemy_vehicle_images.append(loaded_image)

crash_image = pygame.image.load("images/crash.png")
crash_rect = crash_image.get_rect()

# ==============================
# Main Game Loop
# ==============================
game_running = True

while game_running:

    clock.tick(frames_per_second)

    # ==========================
    # Event Handling
    # ==========================
    for event in pygame.event.get():

        if event.type == QUIT:
            game_running = False

        if event.type == KEYDOWN:

            if event.key == K_LEFT and player_vehicle.rect.center[0] > left_lane_x:
                player_vehicle.rect.x -= 100

            elif event.key == K_RIGHT and player_vehicle.rect.center[0] < right_lane_x:
                player_vehicle.rect.x += 100

            # Side collision check
            for enemy_vehicle in enemy_vehicle_group:
                if pygame.sprite.collide_rect(player_vehicle, enemy_vehicle):

                    is_game_over = True

                    if event.key == K_LEFT:
                        player_vehicle.rect.left = enemy_vehicle.rect.right
                        crash_rect.center = [
                            player_vehicle.rect.left,
                            (player_vehicle.rect.center[1] + enemy_vehicle.rect.center[1]) / 2
                        ]

                    elif event.key == K_RIGHT:
                        player_vehicle.rect.right = enemy_vehicle.rect.left
                        crash_rect.center = [
                            player_vehicle.rect.right,
                            (player_vehicle.rect.center[1] + enemy_vehicle.rect.center[1]) / 2
                        ]

    # ==========================
    # Drawing Background
    # ==========================
    game_window.fill(COLOR_GREEN)
    pygame.draw.rect(game_window, COLOR_GRAY, road_rect)
    pygame.draw.rect(game_window, COLOR_YELLOW, left_border_rect)
    pygame.draw.rect(game_window, COLOR_YELLOW, right_border_rect)

    # ==========================
    # Animate Lane Markers
    # ==========================
    lane_marker_offset_y += game_speed * 2

    if lane_marker_offset_y >= lane_marker_height * 2:
        lane_marker_offset_y = 0

    for marker_y in range(-lane_marker_height * 2, window_height, lane_marker_height * 2):
        pygame.draw.rect(
            game_window, COLOR_WHITE,
            (left_lane_x + 45, marker_y + lane_marker_offset_y,
             lane_marker_width, lane_marker_height)
        )
        pygame.draw.rect(
            game_window, COLOR_WHITE,
            (center_lane_x + 45, marker_y + lane_marker_offset_y,
             lane_marker_width, lane_marker_height)
        )

    # ==========================
    # Draw Player
    # ==========================
    player_sprite_group.draw(game_window)

    # ==========================
    # Spawn Enemy Vehicles
    # ==========================
    if len(enemy_vehicle_group) < 2:

        can_spawn_vehicle = True

        for enemy_vehicle in enemy_vehicle_group:
            if enemy_vehicle.rect.top < enemy_vehicle.rect.height * 1.5:
                can_spawn_vehicle = False

        if can_spawn_vehicle:
            random_lane = random.choice(lane_positions)
            random_vehicle_image = random.choice(enemy_vehicle_images)

            new_vehicle = Vehicle(
                random_vehicle_image,
                random_lane,
                -window_height // 2
            )
            enemy_vehicle_group.add(new_vehicle)

    # ==========================
    # Move Enemy Vehicles
    # ==========================
    for enemy_vehicle in enemy_vehicle_group:

        enemy_vehicle.rect.y += game_speed

        if enemy_vehicle.rect.top >= window_height:
            enemy_vehicle.kill()
            player_score += 1

            if player_score > 0 and player_score % 5 == 0:
                game_speed += 1

    enemy_vehicle_group.draw(game_window)

    # ==========================
    # Draw Score
    # ==========================
    font = pygame.font.Font(pygame.font.get_default_font(), 16)
    score_text = font.render(f"Score: {player_score}", True, COLOR_WHITE)
    score_rect = score_text.get_rect(center=(60, 30))
    game_window.blit(score_text, score_rect)

    # ==========================
    # Head-On Collision
    # ==========================
    if pygame.sprite.spritecollide(player_vehicle, enemy_vehicle_group, True):
        is_game_over = True
        crash_rect.center = [player_vehicle.rect.center[0], player_vehicle.rect.top]

    # ==========================
    # Game Over Screen
    # ==========================
    if is_game_over:

        game_window.blit(crash_image, crash_rect)

        pygame.draw.rect(game_window, COLOR_RED, (0, 50, window_width, 100))

        game_over_text = font.render(
            "Game Over. Play again? (Press Y or N)",
            True,
            COLOR_WHITE
        )

        game_over_rect = game_over_text.get_rect(center=(window_width / 2, 100))
        game_window.blit(game_over_text, game_over_rect)

    pygame.display.update()

    # ==========================
    # Restart / Exit Loop
    # ==========================
    while is_game_over:

        clock.tick(frames_per_second)

        for event in pygame.event.get():

            if event.type == QUIT:
                is_game_over = False
                game_running = False

            if event.type == KEYDOWN:

                if event.key == K_y:
                    is_game_over = False
                    game_speed = 2
                    player_score = 0
                    enemy_vehicle_group.empty()
                    player_vehicle.rect.center = [player_start_x, player_start_y]

                elif event.key == K_n:
                    is_game_over = False
                    game_running = False

pygame.quit()