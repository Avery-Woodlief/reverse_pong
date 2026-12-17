import pygame
import asyncio


WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600



PYGAME_COLORS = pygame.color.THECOLORS
GREENS = [
    (0, 60, 0),
    (0, 120, 0),
    (0, 180, 0),
    (0, 240, 0)
]

GRAVITY = 1.5

OPPOSITE_DIRECTIONS = {"UP":"DOWN", "DOWN":"UP", "LEFT":"RIGHT", "RIGHT":"LEFT"}


class Player:
    def __init__(self, surface, center, radius):
        self.surface = surface
        self.center = center
        self.radius = radius

        self.color = PYGAME_COLORS["lightgreen"]
        self.prev_direction = "DOWN"

        self.geometry = None
    def move(self, direction, distance):
        prev_center_X, prev_center_Y = self.center



        if direction == "DOWN":
            self.center = (prev_center_X, prev_center_Y + distance)
        elif direction == "UP":
            self.center = (prev_center_X, prev_center_Y - distance)
        elif direction == "LEFT":
            self.center = (prev_center_X - distance, prev_center_Y)
        elif direction == "RIGHT":
            self.center = (prev_center_X + distance, prev_center_Y)
        self.prev_direction = direction

    def check_world_collision(self, distance):
        if self.prev_direction == None:
            return


        response = None
        x, y = self.center
        if (x - self.radius < 0 or
            x + self.radius > WINDOW_WIDTH or
            y - self.radius < 0 or
            y + self.radius > WINDOW_HEIGHT):

            if x - self.radius < 0:
                response = "NPC_RIGHT"
            elif x + self.radius > WINDOW_WIDTH:
                response = "NPC_LEFT"

            self.move(OPPOSITE_DIRECTIONS[self.prev_direction], self.radius)
            x = max(self.radius, min(self.center[0], WINDOW_WIDTH - self.radius))
            y = max(self.radius, min(self.center[1], WINDOW_HEIGHT - self.radius))
            self.center = (x, y)

        return response

    def render(self):
        self.geometry = pygame.draw.circle(self.surface, self.color, self.center, self.radius)




class NPC:
    def __init__(self, surface, x, y, width, height, speed):
        self.surface = surface
        self.width = width
        self.height = height
        self.pos = (x, y)

        self.color = PYGAME_COLORS["white"]

        self.speed = speed
        self.current_direction = "DOWN"
        self.geometry = None

        self.points = 0

    def move(self, distance):
        prev_pos_X, prev_pos_Y = self.pos
        distance *= self.speed
        if self.current_direction == "DOWN":
            self.pos = (prev_pos_X, prev_pos_Y + distance)
        elif self.current_direction == "UP":
            self.pos = (prev_pos_X, prev_pos_Y - distance)


        _, curr_pos_Y = self.pos
        if curr_pos_Y <= 0:
            self.current_direction = "DOWN"
        elif (curr_pos_Y + self.height) >= WINDOW_HEIGHT:
            self.current_direction = "UP"


    def collidecircle(self, x: float, y: float, radius: float) -> bool:
        dx = x - max(self.geometry.left, min(x, self.geometry.right))
        dy = y - max(self.geometry.top, min(y, self.geometry.bottom))

        return dx**2 + dy**2 <= radius**2


    def render(self):
        x, y = self.pos
        self.geometry = pygame.draw.rect(self.surface, self.color, (x, y, self.width, self.height))



def draw_mid_section(surface, y_offset, width, height, color):
    rects_to_draw = WINDOW_HEIGHT//(y_offset + height)
    rects_to_draw += 1
    for i in range(rects_to_draw):
        pygame.draw.rect(surface, color, (WINDOW_WIDTH//2, (i * (height + y_offset)), width, height))

def draw_text(surface, text, font, color, position):
    rendered_text = font.render(str(text), True, color)
    surface.blit(rendered_text, position)

JUMP_AMOUNT = 24

async def main():
    pygame.init()
    FONTS = {"Arial":pygame.font.SysFont("Arial", 36, bold=True)}
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    player = Player(screen, (WINDOW_WIDTH//2, (3 * WINDOW_HEIGHT)//4), 10)
    player.move("UP", 0)

    left_bar = NPC(screen, 0, WINDOW_HEIGHT-20, 10, 120, .25)
    left_bar.move(0)
    right_bar = NPC(screen, WINDOW_WIDTH-10, 0, 10, 120, .25)
    right_bar.move(0)


    player.render()
    left_bar.render()
    right_bar.render()

    running = True

    original_color = player.color

    while running:


        for event in pygame.event.get():
            #print(event)

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                    print("exiting")

            keys = pygame.key.get_pressed()
            if keys[pygame.K_SPACE] or keys[pygame.K_w]:
                player.move("UP", JUMP_AMOUNT)
            if keys[pygame.K_a]:
                player.move("LEFT", JUMP_AMOUNT)
            if keys[pygame.K_d]:
                player.move("RIGHT", JUMP_AMOUNT)
            if keys[pygame.K_s]:
                player.move("DOWN", JUMP_AMOUNT)

            if event.type == pygame.FINGERDOWN:
                print(event.pressure)
            elif event.type == pygame.FINGERMOTION:
                #print(event.pressure)
                finger_dx = event.dx
                finger_dy = event.dy

                """
                if event.pressure > 0 and event.pressure < .25:
                    player.color = GREENS[3]
                elif .25 < event.pressure and event.pressure < .5:
                    player.color = GREENS[2]
                elif .5 < event.pressure and event.pressure < .75:
                    player.color = GREENS[1]
                elif .75 < event.pressure and (event.pressure < 1 or int(event.pressure) == 1):
                    player.color = GREENS[0]"""


                r, g, b, a = original_color
                pressure = event.pressure

                r = int(r + (255 - r) * pressure)
                g = int(g + (255 - g) * pressure)
                b = int(b + (255 - b) * pressure)

                player.color = (r, g, b, a)



                if finger_dy < 0:
                    player.move("UP", JUMP_AMOUNT)
                if finger_dy > 0:
                    player.move("DOWN", JUMP_AMOUNT)
                if finger_dx < 0:
                    player.move("LEFT", JUMP_AMOUNT)
                if finger_dx > 0:
                    player.move("RIGHT", JUMP_AMOUNT)
            elif event.type == pygame.FINGERUP:
                player.color = original_color




        response = player.check_world_collision(JUMP_AMOUNT)
        if response == "NPC_LEFT":
            left_bar.points += 1
        elif response == "NPC_RIGHT":
            right_bar.points += 1



        left_bar.move(JUMP_AMOUNT)
        right_bar.move(JUMP_AMOUNT)

        if (player.geometry.colliderect(left_bar.geometry) or
            player.geometry.colliderect(right_bar.geometry) or
            left_bar.collidecircle(player.center[0], player.center[1], player.radius) or
            right_bar.collidecircle(player.center[0], player.center[1], player.radius)):
            player.move(player.prev_direction, JUMP_AMOUNT*4)

        screen.fill(PYGAME_COLORS["black"])

        draw_text(screen, str(left_bar.points), FONTS["Arial"], PYGAME_COLORS["white"], (WINDOW_WIDTH//2 - 100, 50))
        draw_text(screen, str(right_bar.points), FONTS["Arial"], PYGAME_COLORS["white"], (WINDOW_WIDTH//2 + 100, 50))

        draw_mid_section(screen, 10, 10, 15, PYGAME_COLORS["darkgrey"])

        player.render()
        left_bar.render()
        right_bar.render()

        pygame.display.flip()

        player.move("DOWN", GRAVITY)

        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())