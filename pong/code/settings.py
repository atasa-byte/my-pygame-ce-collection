import pygame as pg
# from os.path import join

WINDOW_WIDTH, WINDOW_HEIGHT = 1280, 720 
SIZE = {'paddle': (40,100), 'ball': (30,30)}
POS = {'player': (WINDOW_WIDTH - 33, WINDOW_HEIGHT / 2), 'opponent': (33, WINDOW_HEIGHT / 2)}
SPEED = {'player': 500, 'opponent': 350, 'ball': 600}
COLORS = {
    'paddle': '#ee322c',
    'paddle shadow': '#b12521',
    'ball': '#ee622c',
    'ball shadow': '#c14f24',
    'bg': '#002633',
    'bg detail': '#004a63'
}