from settings import *

class AllSprite(pg.sprite.Group):
    def __init__(self):
        super().__init__()
        self.diplay_surface = pg.display.get_surface()

    def draw(self):
        for sprite in self:
            for i in range(5):
                self.diplay_surface.blit(sprite.shadow,sprite.rect.topleft + pg.Vector2(i ,i ) )

        for sprite in self:
            self.diplay_surface.blit(sprite.image, sprite.rect)