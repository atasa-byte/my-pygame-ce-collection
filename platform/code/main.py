from settings import *
from spirtes import *
from allsprites import AllSprites
from support import *
from timers import *
from random import randint

class Game:
    def __init__(self):
        pg.init()
        self.surface = pg.display.set_mode((WINDOW_WIDTH,WINDOW_HEIGHT))
        pg.display.set_caption("platform game")
        self.clock = pg.time.Clock()
        self.running = True

        #sprites
        self.allsprites = AllSprites()
        self.collitionsprites = pg.sprite.Group()
        self.bulletSprite = pg.sprite.Group()
        self.enemy_sprites = pg.sprite.Group()

         #setups and loads
        self.load_assist()
        self.setup()

        #bee timer
        self.bee_timers = Time(500, self.BeeCrate,repeat= True, autostart= True)

    def load_assist(self):
        #frames
        self.bullet_surf = import_image("images", "gun", "bullet")
        self.fire_surf = import_image("images", "gun", "fire")
        self.player_frames = import_folder("images", "player")
        self.worm_frames = import_folder("images", "enemies", "worm")
        self.bee_frames = import_folder("images", "enemies", "bee")

        #sound
        self.audio = import_audio("audio")
        

    def setup(self):
        tmx_map = load_pygame(join("data","maps", "world.tmx"))
        self.tmx_width = tmx_map.width
        self.tms_hight = tmx_map.height
        for x, y, image in tmx_map.get_layer_by_name("Main").tiles():
            Sprite((x * TILE_SIZE, y * TILE_SIZE), image, (self.allsprites, self.collitionsprites))

        for x, y, image in tmx_map.get_layer_by_name("Decoration").tiles():
            Sprite((x * TILE_SIZE, y * TILE_SIZE), image, (self.allsprites))

        for obj in tmx_map.get_layer_by_name("Entities"):
            if obj.name == "Player":
                self.player = Player((obj.x, obj.y), self.allsprites, self.collitionsprites, self.player_frames, self.crate_bullet)
            if obj.name == "Worm":
                Worm(pg.FRect(obj.x, obj.y, obj.width, obj.height), (self.allsprites,  self.enemy_sprites), self.worm_frames)

        self.audio["music"].play(loops = -1)

    def BeeCrate(self):
        Bee((self.tmx_width  * TILE_SIZE + WINDOW_WIDTH // 10, randint(10, self.tms_hight * TILE_SIZE)), (self.allsprites , self.enemy_sprites), self.bee_frames)

    def collition(self):
        #bullet -> enemies
        for bullet in self.bulletSprite:
            spride_collition = pg.sprite.spritecollide(bullet, self.enemy_sprites, False, pg.sprite.collide_mask)
            if spride_collition:
                bullet.kill()
                self.audio["impact"].play()
                for spride in spride_collition :
                    spride.destroy()
        
        if pg.sprite.spritecollide(self.player, self.enemy_sprites, False, pg.sprite.collide_mask):
            self.running = False


    def crate_bullet(self, pos, direction):
        x = pos[0] + direction * 34 if direction ==1  else pos[0] + direction * 34 - self.bullet_surf.get_width()
        Bullet(self.bullet_surf, (x, pos[1]) ,direction,(self.allsprites, self.bulletSprite))
        Fire(self.fire_surf, (x,pos[1]), self.allsprites,self.player)
        self.audio["shoot"].play()

    def run(self):
        while self.running:
            dt = self.clock.tick(FRAMERATE) / 1000 

            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False 
            #update
            self.allsprites.update(dt)
            self.bee_timers.update()
            self.collition()

            #draw
            self.surface.fill(BG_COLOR)
            self.allsprites.draw(self.player.rect.center)
            pg.display.update()

if __name__ == "__main__":
    game = Game()
    game.run() 
        