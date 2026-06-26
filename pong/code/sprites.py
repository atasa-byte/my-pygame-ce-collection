from settings import *
from random import choice ,uniform

class Paddle(pg.sprite.Sprite):
    def __init__(self, gourp):
        super().__init__(gourp)

        #image
        self.image = pg.Surface(SIZE['paddle'],pg.SRCALPHA)
        pg.draw.rect(self.image,COLORS['paddle'], pg.FRect((0,0), SIZE['paddle']), 0, 4)
        
        #shadow
        self.shadow = self.image.copy()
        pg.draw.rect(self.shadow, COLORS['paddle shadow'], pg.FRect((0,0), SIZE['paddle']), 0, 4)

        #rect
        self.rect = self.image.get_frect(center = POS['player'])
        self.shadowrect = self.shadow.get_frect(center = POS['player'])
        self.old_rect = self.rect.copy()

    def move(self, dt):
        self.rect.centery += self.direction * dt * self.speed
        self.rect.top = 0 if self.rect.top < 0 else self.rect.top
        self.rect.bottom = WINDOW_HEIGHT if self.rect.bottom > WINDOW_HEIGHT else self.rect.bottom

    def update(self, dt):
        self.old_rect = self.rect.copy()
        self.get_direction()
        self.move(dt)

class Player(Paddle):
    def __init__(self, groups):
        super().__init__(groups)

        self.speed = SPEED['player']

    def get_direction(self):
        keys = pg.key.get_pressed()
        self.direction = - int(keys[pg.K_UP]) + int(keys[pg.K_DOWN]) 


class Opponent(Paddle):
    def __init__(self, groups, ball):
        super().__init__(groups)
        self.speed = SPEED['opponent']
        self.rect.center = POS['opponent']
        self.ball = ball

    def get_direction(self):
        self.direction = 1 if self.ball.rect.centery > self.rect.centery else - 1


class Ball(pg.sprite.Sprite):
    def __init__(self, group, paddle_group, update_score):
        super().__init__(group)
        self.update_score = update_score
        #image
        self.image = pg.Surface(SIZE['ball'], pg.SRCALPHA)
        pg.draw.circle(self.image, COLORS['ball'], (SIZE['ball'][0] / 2, SIZE['ball'][1] / 2), SIZE['ball'][0] / 2) 
        self.rect = self.image.get_frect(center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))
        self.old_rect = self.rect.copy()

        #shadow
        self.shadow = self.image.copy()
        pg.draw.circle(self.shadow , COLORS['ball shadow'], (SIZE['ball'][0] / 2, SIZE['ball'][1] / 2), SIZE['ball'][0] / 2) 

        self.direction =pg.Vector2(choice((-1, 1)), uniform(0.7, 0.8) * choice((-1, 1)))

        self.speed = SPEED['ball']

        self.paddle_sprite = paddle_group
        self.start_time = pg.time.get_ticks()
        self.time_duration = 1200
        self.speed_modifier = 0

    def move(self, dt):
        self.rect.centery += self.direction.y * dt * self.speed * self.speed_modifier
        self.collision('vertical')
        self.rect.centerx += self.direction.x * dt * self.speed * self.speed_modifier
        self.collision("horizontal")

    def check_wall(self):
        if self.rect.top < 0:
            self.rect.top = 0
            self.direction.y *= -1

        if self.rect.bottom > WINDOW_HEIGHT:
            self.rect.bottom = WINDOW_HEIGHT
            self.direction.y *= -1
        
        if self.rect.right >= WINDOW_WIDTH or self.rect.left <= 0:
            self.update_score("player" if self.rect.x < WINDOW_WIDTH /2 else "opponent")
            self.reset()
    
    def reset(self):
        self.rect.center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)
        self.direction =pg.Vector2(choice((-1, 1)), uniform(0.7, 0.8) * choice((-1, 1)))
        self.start_time = pg.time.get_ticks()
        

    def timer(self):
        if pg.time.get_ticks() - self.start_time > self.time_duration : 
            self.speed_modifier = 1
        else:
            self.speed_modifier = 0

    def collision(self, direction):
        for sprite in self.paddle_sprite:
            if sprite.rect.colliderect(self.rect):
                if direction == "horizontal":
                    if self.rect.right >= sprite.rect.left and self.old_rect.right <= sprite.rect.left:
                        self.rect.right = sprite.rect.left
                        self.direction.x *= -1
                    if self.rect.left <= sprite.rect.right and self.old_rect.left >= sprite.old_rect.right:
                        self.rect.left = sprite.rect.right
                        self.direction.x *= -1
                else:
                    if self.rect.bottom >= sprite.rect.top and self.old_rect.bottom <= sprite.rect.top:
                        self.rect.bottom = sprite.rect.top
                        self.direction.y *= -1
                    if self.rect.top <= sprite.rect.bottom and self.old_rect.top >= sprite.old_rect.bottom:
                        self.rect.top = sprite.rect.bottom
                        self.direction.y *= -1



    def update(self, dt):
        self.old_rect = self.rect.copy()
        self.timer()
        self.move(dt)
        self.check_wall()