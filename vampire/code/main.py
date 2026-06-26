from setting import *
from player import Player
from sprites import *
from random import randint , choice
from pytmx.util_pygame import load_pygame
from groups import AllSprite

class main():
    def __init__(self):
        #setup
        pg.init()
        self.display = pg.display.set_mode((WIDTH , HEIGHT))
        pg.display.set_caption("survivor")
        self.clock = pg.time.Clock()
        self.running = True

        #sounds
        self.bullet_sound = pg.mixer.Sound(join("audio", "shoot.wav"))
        self.bullet_sound.set_volume(0.2)
        self.impact_sound = pg.mixer.Sound(join("audio", "impact.ogg"))
        self.impact_sound.set_volume(0.4)
        self.game_music = pg.mixer.Sound(join("audio", "music.wav"))
        self.game_music.set_volume(0.4)
        self.game_music.play(-1)

        #groups
        self.all_sprites = AllSprite()
        self.collision_sprites = pg.sprite.Group() 
        self.bulet_sprites = pg.sprite.Group() 
        self.enemy_sprites = pg.sprite.Group() 

        #bulet
        self.cooldown = 100
        self.can_shoot = True

        #enemy
        self.enemy_event = pg.event.custom_type()
        pg.time.set_timer(self.enemy_event, 300)
        self.spawn_positions = []

        self.load_images()
        self.new_sprites()

    def new_sprites(self):
        #map
        map = load_pygame(join("data", "maps", "world.tmx"))

        for x, y, iamge in map.get_layer_by_name("Ground").tiles():
            Sprite((x * 64 ,y * 64), iamge, self.all_sprites)
            
        for obj in map.get_layer_by_name("Objects"):
            CollisionSprite((obj.x, obj.y), obj.image, (self.all_sprites, self.collision_sprites))
        
        for rect in map.get_layer_by_name("Collisions"):
            CollisionSprite((rect.x, rect.y), pg.Surface((rect.width, rect.height)),  self.collision_sprites)

        for ntt in map.get_layer_by_name("Entities"):
            if ntt.name == "Player":
                self.player = Player((ntt.x,ntt.y), self.all_sprites, self.collision_sprites)
                self.gun = Gun(self.player, self.all_sprites)
            else:
                self.spawn_positions.append((ntt.x, ntt.y))

    def load_images(self):
        self.bulet_image = pg.image.load(join("images", 'gun', 'bullet.png')).convert_alpha()

        folders = list(walk(join('images', 'enemies')))[0][1]
        self.enemy_frames = {}
        for folder in folders:
            for folder_path, _, file_names in walk(join('images', 'enemies', folder)):
                self.enemy_frames[folder] = []
                for file_name in sorted(file_names, key = lambda name: int(name.split('.')[0])):
                    full_path = join(folder_path, file_name)
                    surf = pg.image.load(full_path).convert_alpha()
                    self.enemy_frames[folder].append(surf)

    def input(self):
        if pg.mouse.get_pressed()[0] and self.can_shoot:
            self.bullet_sound.play()
            pos = self.gun.rect.center + self.gun.player_direction * 50
            Bulet(self.bulet_image, pos, self.gun.player_direction, (self.all_sprites, self.bulet_sprites))
            self.can_shoot = False
            self.shoot_time = pg.time.get_ticks()


        if not self.can_shoot and  pg.time.get_ticks() - self.shoot_time > self.cooldown:
            self.can_shoot = True


    def collision(self):
        for bullet in self.bulet_sprites:
            collided_sprite = pg.sprite.spritecollide(bullet, self.enemy_sprites, False, pg.sprite.collide_mask)
            if collided_sprite:
                for sprite in collided_sprite:
                    self.impact_sound.play()
                    sprite.destroy()
                bullet.kill()
        if pg.sprite.spritecollide(self.player, self.enemy_sprites, False, pg.sprite.collide_mask):
            self.running = False
                

    def run(self):
        while self.running :
            #dt
            dt = self.clock.tick() / 1000
            
            #event loop
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
                if event.type == self.enemy_event:
                     Enemy(choice(self.spawn_positions), choice(list(self.enemy_frames.values())), (self.all_sprites, self.enemy_sprites), self.player, self.collision_sprites)

            #update
            self.all_sprites.update(dt)
            self.collision()
            self.input()

            #draw
            self.all_sprites.draw(self.player.rect.center)
            pg.display.update()

        pg.quit()

if __name__ == "__main__":
    game = main()
    game.run()
    