from setting import *

class AllSprite(pg.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surf = pg.display.get_surface()
        self.offset = pg.Vector2()

    def draw (self , target_pos):
        self.offset.x = - (target_pos[0] - WIDTH / 2) 
        self.offset.y = - (target_pos[1] - HEIGHT / 2) 

        gound_layer =[sprite for sprite in self if hasattr(sprite , 'ground')]
        obj_layer =[sprite for sprite in self if not hasattr(sprite , 'ground')]

        for layer in [gound_layer, obj_layer]:
            for sprite in sorted(layer, key = lambda sprite : sprite.rect.centery):
                self.display_surf.blit(sprite.image ,sprite.rect.topleft + self.offset)