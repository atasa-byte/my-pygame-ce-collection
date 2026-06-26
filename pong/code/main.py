from settings import *
from sprites import *
from all_sprites import AllSprite

class Main:
    def __init__(self):
        pg.init()
        self.display = pg.display.set_mode((WINDOW_WIDTH , WINDOW_HEIGHT))
        pg.display.set_caption("pong")
        self.clock = pg.time.Clock()
        self.running = True

        #sprites
        self.all_sprites = AllSprite()
        self.peddal_sprites = pg.sprite.Group()
        self.player = Player((self.all_sprites, self.peddal_sprites))
        self.ball = Ball(self.all_sprites, self.peddal_sprites, self.update_score)
        Opponent((self.peddal_sprites, self.all_sprites), self.ball)

        self.score = {'player': 0 , 'opponent':0}
        self.font = pg.font.Font(None, 160)

    def score_display(self):
        # player 
        self.palyer_score =    self.font.render(str(self.score['player']), True, COLORS['bg detail'])
        self.palyer_rect = self.palyer_score.get_frect(center = (WINDOW_WIDTH / 2 + 100 , WINDOW_HEIGHT/2))
        self.display.blit(self.palyer_score, self.palyer_rect)
        # opponent
        self.opponent_score =    self.font.render(str(self.score['opponent']), True, COLORS['bg detail'])
        self.opponent_rect = self.palyer_score.get_frect(center = (WINDOW_WIDTH / 2 - 100 , WINDOW_HEIGHT/2))
        self.display.blit(self.opponent_score, self.opponent_rect)
        #line
        pg.draw.line(self.display, COLORS['bg detail'], (WINDOW_WIDTH / 2, 0), (WINDOW_WIDTH / 2, WINDOW_HEIGHT), 6)

    def update_score(self,side):
        self.score["player" if side == 'player'else 'opponent'] += 1

    def run(self):
        while self.running:
            dt = self.clock.tick() /1000
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
            #update
            self.all_sprites.update(dt)

            #draw
            self.display.fill(COLORS['bg'])
            self.all_sprites.draw()
            self.score_display()
            pg.display.update()
        pg.quit()

if __name__ == "__main__":
    game= Main()
    game.run()