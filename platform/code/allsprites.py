from settings import *

class AllSprites(pg.sprite.Group):
    def __init__(self):
        super().__init__()

        self.surface = pg.display.get_surface() 
        self.offset = pg.Vector2()

    def draw(self, target_pos):
        self.offset.x = -(target_pos[0] - WINDOW_WIDTH/2)
        self.offset.y = -(target_pos[1] - WINDOW_HEIGHT/2)

        for sprites in self:
            self.surface.blit(sprites.image, sprites.rect.topleft + self.offset)