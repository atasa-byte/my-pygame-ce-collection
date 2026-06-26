import pygame as pg
from os.path import join
from random import randint , uniform

class Player(pg.sprite.Sprite):
    def __init__(self,group):
        super().__init__(group)
        self.image = pg.image.load(join("images","player.png")).convert_alpha()
        self.rect = self.image.get_frect(center = (WIDTH // 2 ,HEIGTH // 2))
        self.direction = pg.math.Vector2()
        self.speed =370

        #cooldown 
        self.can_shoot =True
        self.laser_shoot_time = 0
        self.cooldown_duration = 400

        #mask
        mask = pg.mask.from_surface(self.image)


    def laser_timer(self):
        if not self.can_shoot:
            current_time = pg.time.get_ticks()    
            if (current_time - self.laser_shoot_time) >= self.cooldown_duration:
                self.can_shoot = True

    def update(self,dt):
        if  not lost:
            keys = pg.key.get_pressed()
            self.direction.x = int(keys[pg.K_RIGHT] or keys[pg.K_d]) - int(keys[pg.K_LEFT] or keys[pg.K_a])
            self.direction.y = - int(keys[pg.K_UP] or keys[pg.K_w]) + int(keys[pg.K_DOWN] or keys[pg.K_s])
            self.direction = self.direction.normalize() if self.direction else self.direction
            self.direction.x = 0 if  (self.rect.right > WIDTH-5 and self.direction.x  > 0) or ( self.rect.left < 5 and 0 > self.direction.x) else self.direction.x
            self.direction.y = 0 if  (self.rect.bottom > HEIGTH-5 and self.direction.y  > 0) or ( self.rect.top < 5 and 0 > self.direction.y) else self.direction.y
            self.rect.center += self.direction * self.speed * dt

            keys1 = pg.key.get_pressed()

            if keys1[pg.K_SPACE ]and self.can_shoot:
                Laser(laser_surf, self.rect.midtop, (all_sprites, laser_sprite))
                self.can_shoot =False
                self.laser_shoot_time = pg.time.get_ticks()
                laser_sound.play()
            self.laser_timer()

class Star(pg.sprite.Sprite):
    def __init__(self,group,surf):
        super().__init__(group)
        self.image = surf
        self.rect =self.image.get_frect(center = (randint(0, WIDTH),randint(0, HEIGTH)))        

class Laser(pg.sprite.Sprite):
    def __init__(self, surf, pos, group):
        super().__init__(group)
        self.image =  surf
        self.rect = self.image.get_frect(midbottom = pos)
        

    def update(self, dt):
        self.rect.centery -= 400 * dt
        if self.rect.bottom < 0 :
            self.kill()

class Meteor(pg.sprite.Sprite):
    def __init__(self, surf, pos, group):
        super().__init__(group)
        self.org = surf
        self.image = surf
        self.rect = self.image.get_frect(center = pos)
        self.direction = pg.Vector2(uniform(-0.5 , 0.5), 1)
        self.speed = randint(350 ,500)
        self.rote_speed = randint(40, 100)
        self.rotation = 0
        


    def update(self, dt):
        global neg_score
        self.rect.center += self.direction * self.speed * dt
        if self.rect.top > HEIGTH + 10:
            self.kill()
            if not lost:
                neg_score += 1
        #rotate
        self.rotation += self.rote_speed * dt
        self.image = pg.transform.rotozoom(self.org, self.rotation, 1)
        self.rect = self.image.get_frect(center = self.rect.center)

class AnimationExpolosion(pg.sprite.Sprite):
    def __init__(self, frames, pos, group):
        super().__init__(group)
        self.frames = frames
        self.index = 0
        self.image = self.frames[self.index]
        self.rect =self.image.get_frect(center = pos)

    def update(self, dt):
        self.index += 20 * dt
        if self.index < len (self.frames):
            self.image = self.frames[int(self.index) % len(self.frames)]
        else:
            self.kill()

def dispaley_score():
    current_time = pg.time.get_ticks() // 100
    text_surf = font.render(str(current_time + (extra_score * 30) - (neg_score * 10)), True, (230,230,230))
    text_rect = text_surf.get_frect(midbottom = (WIDTH // 2 , HEIGTH - 50))
    display.blit(text_surf, text_rect)
    pg.draw.rect(display, (240,240,240), text_rect.inflate(20,20).move(0,-8), 5, 10)

def collision():
    global lost
    global extra_score

    collision_sprite = pg.sprite.spritecollide(player, meteor_sprite, True, pg.sprite.collide_mask)
    if collision_sprite:
        lost = True

    for laser in laser_sprite:
        collided_sprite = pg.sprite.spritecollide(laser, meteor_sprite, True)
        if collided_sprite:
            laser.kill()
            AnimationExpolosion(explosion_frame, laser.rect.midtop, all_sprites)
            expolosion_sound.play()
            extra_score += 1

#general setup
pg.init()
WIDTH , HEIGTH = 1280 ,720
display = pg.display.set_mode((WIDTH,HEIGTH))
pg.display.set_caption("space shooter")
clock = pg.time.Clock()
running =True
extra_score = 0
neg_score = 0
lost = False
lost_count = 0

#imports

laser_surf = pg.image.load(join("images","laser.png")).convert_alpha()
meteor_surf = pg.image.load(join("images","meteor.png")).convert_alpha()
star_surf =pg.image.load(join("images","star.png")).convert_alpha()
font = pg.font.Font(join("images", "Oxanium-Bold.ttf"), 40)
font = pg.font.Font(join("images", "Oxanium-Bold.ttf"), 80)
explosion_frame = [pg.image.load(join("images","explosion",f"{i}.png")).convert_alpha() for i in range(21)]

laser_sound = pg.mixer.Sound(join("audio", "laser.wav"))
expolosion_sound = pg.mixer.Sound(join("audio", "explosion.wav"))
expolosion_sound.set_volume(0.5)
game_sound = pg.mixer.Sound(join("audio", "game_music.wav"))
game_sound.set_volume(0.4)
game_sound.play(loops= -1)

#sprites
all_sprites =pg.sprite.Group()
meteor_sprite = pg.sprite.Group()
laser_sprite = pg.sprite.Group()
for i in range(20):
    Star(all_sprites,star_surf)
player = Player(all_sprites)

#custom event -> meteor event
meteor_event = pg.event.custom_type()
game_start_time = pg.time.get_ticks()
game_currenttime = 0
hard_mode = 0
pg.time.set_timer(meteor_event ,(500 - hard_mode))

while running:
    dt =clock.tick(100) / 1000

    #event loop
    for event in pg.event.get():
        if event.type== pg.QUIT :
            running = False
        if event.type == meteor_event :
            x, y = randint(0, WIDTH) , randint(-200 , -100)
            Meteor(meteor_surf, (x, y),(all_sprites , meteor_sprite)) 
            
    #update
    all_sprites.update(dt)

    #DRAW game
    display.fill("#3a2e3f")
    all_sprites.draw(display)
    dispaley_score()
    
    if lost:
        lost_label = font.render("You Lost!!", True, (230,230,230))
        text_rect = lost_label.get_frect(midbottom = (WIDTH // 2 , HEIGTH // 2 + 20))
        display.blit(lost_label, text_rect)
        lost_count += 1
        pg.display.update()
        if lost_count > dt * 1000 * 50:
            running = False
        else:
            continue
    collision()
    pg.display.update()

pg.quit