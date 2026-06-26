from settings import*
from timers import *
from random import randint
from math import sin

class Sprite(pg.sprite.Sprite):
    def __init__(self, pos, surface, group):
        super().__init__(group)
        self.image = surface
        self.rect = self.image.get_frect(topleft = pos)

class Animation(Sprite):
    def __init__(self, pos, frames, group):
        self.frames, self.frames_index, self.frame_speed = frames, 0, 10
        super().__init__(pos,self.frames[self.frames_index] , group)
    
    def animate(self, dt):
        self.frames_index += self.frame_speed * dt
        self.image = self.frames[int(self.frames_index) % len(self.frames)]  

class Fire(Sprite):
    def __init__(self, surface, pos, group, player):
        super().__init__(pos, surface, group)
        self.y_offset = pg.Vector2(0, 8)
        self.player = player
        self.flip = player.flip
        self.time = Time(150, autostart= True, func= self.kill)
        
        if self.flip:
            self.rect.midright = self.player.rect.midleft + self.y_offset
            self.image = pg.transform.flip(self.image, True, False)
        else:
            self.rect.midleft = self.player.rect.midright + self.y_offset

    def update(self,dt):
        self.time.update()
        if self.flip:
            self.rect.midright = self.player.rect.midleft + self.y_offset
        else:
            self.rect.midleft = self.player.rect.midright + self.y_offset
        if self.flip !=  self.player.flip:
            self.kill()

class Bullet(Sprite):
    def __init__(self, surface, pos, direction,group):
        super().__init__(pos, surface, group)


        self.image = pg.transform.flip(self.image, direction == -1, False)

        #move
        self.direction = direction
        self.speed = 800

    def destroy(self):
        if self.rect.x > WINDOW_WIDTH or self.rect.x < 0:
            self.kill()

    def update(self, dt):
        self.rect.x += self.speed * self.direction * dt
        # self.destroy()

class Player(Animation):

    def __init__(self, pos, group, collitionsprites, frames, crate_bullet):
        super().__init__(pos, frames, group)
        self.collitionsprites = collitionsprites
        self.crate_bullet = crate_bullet

        #movements 
        self.direction = pg.Vector2()
        self.speed = 400
        self.gravity = 50
        self.on_floor = False
        self.duoble_jump = False
        self.flip = False

        #timer
        self.shot_timer = Time(300)

    def input(self):
        keys = pg.key.get_pressed()
        keys2 = pg.key.get_just_pressed()
        self.direction.x = int(keys[pg.K_RIGHT] or keys[pg.K_d]) - int(keys[pg.K_LEFT] or keys[pg.K_a])
        if keys[pg.K_SPACE] and self.on_floor:
            self.direction.y = - 20
        if keys2[pg.K_SPACE] and not self.duoble_jump and  not self.on_floor:
            if self.direction.y < -7:
                self.direction.y -= 13
            else:
                self.direction.y = -13
            self.duoble_jump = True
        

        #shot
        if keys[pg.K_s] and not self.shot_timer:
            self.crate_bullet(self.rect.center, -1 if self.flip else 1)
            self.shot_timer.activate()


    def move(self,dt):
        #horizontal
        self.rect.x += self.direction.x * self.speed * dt
        self.collition("hor")

        # vertical
        self.direction.y += self.gravity * dt
        self.rect.y += self.direction.y 
        self.collition("vert")
    
    def collition(self,direction):
        for sprites in self.collitionsprites:
            if sprites.rect.colliderect(self.rect):
                if direction == "hor":
                    if self.direction.x > 0 : self.rect.right = sprites.rect.left 
                    if self.direction.x < 0 : self.rect.left = sprites.rect.right 
                if direction == "vert":
                    if self.direction.y > 0: self.rect.bottom = sprites.rect.top
                    if self.direction.y < 0: self.rect.top = sprites.rect.bottom
                    self.direction.y = 0

    def check_floor(self):
        bottom_rect = pg.FRect((0,0), (self.rect.width, 2)).move_to(midtop = self.rect. midbottom)
        self.on_floor =  True if bottom_rect.collidelist([sprite.rect for sprite in self.collitionsprites]) >=0 else False
        if self.on_floor:
            self.duoble_jump = False

    def animate(self, dt):
        if self.direction.x :
            self.frames_index += self.frame_speed * dt
            self.flip = self.direction.x < 0
        else:
            self.frames_index = 0
        self.frames_index = 1 if not self.on_floor  else self.frames_index
        self.image = self.frames[int(self.frames_index) % len(self.frames)] 
        self.image = pg.transform.flip(self.image, self.flip, False)

    def update(self,dt):
        self.shot_timer.update()
        self.check_floor()
        self.input()
        self.move(dt)
        self.animate(dt)

class Enemy(Animation):
    def __init__(self, pos, frames, group):
        super().__init__(pos, frames, group)
        self.death_timer = Time(200, func=  self.kill)

    def destroy(self):
        self.death_timer.activate()
        self.frame_speed = 0
        self.image = pg.mask.from_surface(self.image).to_surface()
        self.image.set_colorkey("black")

    def update(self, dt):
        self.death_timer.update()
        if not self.death_timer:
            self.animate(dt)
            self.move(dt)
            self.selfdistrancion()


class Worm(Enemy):
    def __init__(self, rect, group, frames):
        super().__init__(rect.topleft, frames, group)
        self.rect.bottomleft = rect.bottomleft
        self.speed = randint(140,199)
        self.main_rect = rect
        self.direction = 1

    def move(self, dt):
        self.rect.x += self.speed * self.direction * dt

    def selfdistrancion(self):
        if not self.main_rect.contains(self.rect):
            self.direction *= -1
            self.frames = [pg.transform.flip(surf, True, False) for surf in self.frames]
    
class Bee(Enemy):
    def __init__(self, pos, group, frames):
        super().__init__(pos, frames, group)
        self.speed = randint(300, 600)
        self.amplitude = randint(500, 600)
        self.frequency = randint(300,500)

    def move(self, dt):
        self.rect.x -= self.speed * dt
        self.rect.y += sin(pg.time.get_ticks() / self.frequency) * self.amplitude * dt

    def selfdistrancion(self):
        if self.rect.y < 0:
            self.kill()
