from setting import *


class Player(pg.sprite.Sprite):
    def __init__(self, pos, groups, collision_sprite):
        super().__init__(groups)
        self.load_iamges()
        self.state, self.index = "right", 0
        self.image = pg.image.load(join('images', 'player', 'down', '0.png')).convert_alpha()
        self.rect = self.image.get_frect(center = pos)
        self.hit_box = self.rect.inflate(-61, -90)

        # movement
        self.speed = 500
        self.direction = pg.Vector2()
        self.collision_sprites = collision_sprite

    def load_iamges(self):
        self.frames = {"left" : [], "right" : [], "up" : [], "down" : []}

        for state in self.frames.keys():
            for folder_path, sub_folder, file_names in walk(join("images", "player", state)):
                if file_names:
                    for file_name in sorted(file_names, key = lambda name: int(name.split(".")[0])):
                        full_path = join(folder_path, file_name)
                        surf = pg.image.load(full_path).convert_alpha()
                        self.frames[state].append(surf)

    def input(self):
        keys = pg.key.get_pressed()
        self.direction.x = int(keys[pg.K_RIGHT] or keys[pg.K_d]) - int(keys[pg.K_LEFT] or keys[pg.K_a])
        self.direction.y = - int(keys[pg.K_UP] or keys[pg.K_w]) + int(keys[pg.K_DOWN] or keys[pg.K_s])
        self.direction = self.direction.normalize() if self.direction else self.direction 

    def move(self, dt):
        self.hit_box.x += self.direction.x * self.speed * dt
        self.collision("horizantal")
        self.hit_box.y += self.direction.y * self.speed * dt
        self.collision("vertical")
        self.rect.center = self.hit_box.center 
    
    def animation(self, dt):
        if self.direction.x != 0:
            self.state = "right" if self.direction.x > 0 else "left"
        elif self.direction.y != 0:
            self.state = "down" if self.direction.y > 0 else "up"

        self.index += dt * 5 if self.direction else 0
        self.image = self.frames[self.state][int(self.index) % len(self.frames[self.state])]


    def collision(self, direction):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hit_box):
                if direction == "horizantal":
                    if self.direction.x > 0 : self.hit_box.right = sprite.rect.left
                    if self.direction.x < 0 : self.hit_box.left = sprite.rect.right
                elif direction == "vertical":
                    if self.direction.y > 0 : self.hit_box.bottom = sprite.rect.top
                    if self.direction.y < 0 : self.hit_box.top = sprite.rect.bottom
                
    def update(self, dt):
        self.input()
        self.move(dt)
        self.animation(dt)