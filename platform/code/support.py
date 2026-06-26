from settings import *

def import_image( *path, format = ".png", alpha = True):
    full_path = join(*path) + format
    return pg.image.load(full_path).convert_alpha() if alpha else  pg.image.load(full_path).convert()

def import_folder(*path):
    frames= []
    for folder_path, _, file_name in walk(join(*path)):
        for file_name in sorted(file_name, key = lambda name: int(name.split(".")[0])):
            full_path = join(folder_path, file_name)
            frames.append(pg.image.load(full_path).convert_alpha())
    return frames

def import_audio( *path):
    audio_dict= {}
    for folder_path, _, file_names in walk(join(*path)):
        for file_name in file_names:
            full_path = join(folder_path, file_name)
            audio_dict[file_name.split(".")[0]] = pg.mixer.Sound(full_path)
    return audio_dict
