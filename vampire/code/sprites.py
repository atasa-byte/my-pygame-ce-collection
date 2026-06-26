from setting import *
from math import atan2, degrees


class Sprite(pg.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(topleft = pos)
        self.ground = True

class CollisionSprite(pg.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(topleft = pos)

class Gun(pg.sprite.Sprite):
    def __init__(self, player, groups):
        # player connection 
        self.player = player 
        self.distance = 140
        self.player_direction = pg.Vector2(1,0)

        # sprite setup 
        super().__init__(groups)
        self.gun_surf = pg.image.load(join('images', 'gun', 'gun.png')).convert_alpha()
        self.image = self.gun_surf
        self.rect = self.image.get_frect(center = self.player.rect.center + self.player_direction * self.distance)

    def direction(self):
        mos_pos = pg.Vector2(pg.mouse.get_pos())
        player_pos = pg.Vector2(WIDTH / 2, HEIGHT / 2)
        self.player_direction = (mos_pos - player_pos).normalize()

    def rotate(self):
        angle = degrees(atan2(self.player_direction.x, self.player_direction.y)) -90
        if self.player_direction.x > 0:
            self.image = pg.transform.rotozoom(self.gun_surf, angle, 1)
        else:
            self.image = pg.transform.rotozoom(self.gun_surf, abs(angle), 1)
            self.image = pg.transform.flip(self.image, False, True)

    def update(self, _):
        self.direction()
        self.rotate()
        self.rect.center = self.player.rect.center + self.player_direction * self.distance

class Bulet(pg.sprite.Sprite):
    def __init__(self, surf, pos, direction, gourps):
        super().__init__(gourps)
        self.image = surf
        self.rect = self.image.get_frect(center = pos)
        self.spawn_time = pg.time.get_ticks()
        self.lifetime = 1000
        self.direction = direction
        self.speed =1200

    def update(self, dt):
        self.rect.center += self.direction * self.speed * dt

        if pg.time.get_ticks() - self.spawn_time >= self.lifetime:
            self.kill()

class Enemy(pg.sprite.Sprite):
    def __init__(self, pos, frames, groups, player, collision_sprite):
        super().__init__(groups)
        self.player = player

        self.destroy_time = 0
        self.death_dur = 400

        #image
        self.frames, self.frame_index = frames, 0
        self.image = self.frames[self.frame_index]
        self.image_speed = 6
        
        #rect
        self.rect = self.image.get_frect(center = pos)
        self.hit_box = self.rect.inflate(-20, -40)
        self.collision_sprites = collision_sprite
        self.direction = pg.Vector2()
        self.speed = 350

    def animation(self, dt):
        self.frame_index += self.image_speed * dt
        self.image = self.frames[int(self.frame_index) % len(self.frames)]

    def move(self, dt):
        #get direction
        player_pos = pg.Vector2(self.player.rect.center)
        enemy_pos = pg.Vector2(self.rect.center)
        self.direction = (player_pos - enemy_pos).normalize()

        #update direction
        self.hit_box.x += self.direction.x * self.speed * dt
        self.collision("horizantal")
        self.hit_box.y += self.direction.y * self.speed * dt
        self.collision("vertical")
        self.rect = self.hit_box
    
    def collision(self, direction):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hit_box):
                if direction == "horizantal":
                    if self.direction.x > 0 : self.hit_box.right = sprite.rect.left
                    if self.direction.x < 0 : self.hit_box.left = sprite.rect.right
                elif direction == "vertical":
                    if self.direction.y > 0 : self.hit_box.bottom = sprite.rect.top
                    if self.direction.y < 0 : self.hit_box.top = sprite.rect.bottom

    def destroy(self):
        #set timer
        self.destroy_time = pg.time.get_ticks() if self.destroy_time == 0 else self.destroy_time 
        #change_image
        surf = pg.mask.from_surface(self.frames[0]).to_surface()
        surf.set_colorkey('black')
        self.image = surf

    def des_animation(self):
        if pg.time.get_ticks() - self.destroy_time > self.death_dur:
            self.kill()

    def update(self, dt):
        if self.destroy_time == 0:
            self.animation(dt)
            self.move(dt)
        else:
            self.des_animation()
