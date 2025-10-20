import pgzrun
import random

WIDTH = 800
HEIGHT = 480

game_state = 'menu'
music_on = True
music_key_pressed = False

class Hero(Actor):
  def __init__(self):
    super().__init__("hero_idle1", (20, 100))
    self.vy = 0
    self.on_ground = False
    self.frame = 0
    self.animation_time = 0
    self.direction = 1

  def update(self):
    if not self.on_ground:
      self.vy += 0.6

    self.y += self.vy

    if keyboard.space and self.on_ground:
      self.vy = -11
      self.on_ground = False
      self.frame = 0
      sounds.jump.play()

    if self.vy > 12:
      self.vy = 12

    if keyboard.left:
      self.x -= 2
      self.direction = -1
    elif keyboard.right:
      self.x += 2
      self.direction = 1

    self.animate()
    self.flip_x = (self.direction == -1)
    self.x = max(0, min(WIDTH, self.x))

  def animate(self):
    self.animation_time += 1
    moving = keyboard.left or keyboard.right
    jump_speed = 6
    walk_speed = 6

    if not self.on_ground:
      frame_count = 6
      if self.animation_time % jump_speed == 0:
        self.frame = (self.frame + 1) % frame_count
      if self.direction == 1:
        self.image = f"hero_jump{self.frame + 1}"
      else:
        self.image = f"hero_jump_back{self.frame + 1}"
    elif moving:
      frame_count = 6
      if self.animation_time % walk_speed == 0:
        self.frame = (self.frame + 1) % frame_count
      if self.direction == 1:
        self.image = f"hero_walk{self.frame + 1}"
      else:
        self.image = f"hero_walk_back{self.frame + 1}"
    else:
      self.image = "hero_idle1"

class Enemy1(Actor):
  def __init__(self, x, y):
    super().__init__("fly1", (x, y))
    self.dir = random.choice([-1, 1])
    self.frame = 0
    self.animation_time = 0

  def update(self):
    self.x += self.dir * 2
    if self.x < -self.width / 2:
      self.x = WIDTH + self.width / 2
    elif self.x > WIDTH + self.width / 2:
      self.x = -self.width / 2
    self.animate()

  def animate(self):
    self.animation_time += 1
    if self.animation_time % 10 == 0:
      self.frame = (self.frame + 1) % 2
    direction_suffix = "_right" if self.dir > 0 else ""
    self.image = f"fly{self.frame + 1}{direction_suffix}"

class Enemy2(Actor):
  def __init__(self, x, y):
    super().__init__("bee1", (x, y))
    self.dir = random.choice([-1, 1])
    self.frame = 0
    self.animation_time = 0

  def update(self):
    self.x += self.dir * 2
    if self.x < -self.width / 2:
      self.x = WIDTH + self.width / 2
    elif self.x > WIDTH + self.width / 2:
      self.x = -self.width / 2
    self.animate()

  def animate(self):
    self.animation_time += 1
    if self.animation_time % 10 == 0:
      self.frame = (self.frame + 1) % 2
    direction_suffix = "_right" if self.dir > 0 else ""
    self.image = f"bee{self.frame + 1}{direction_suffix}"

class Platform(Actor):
  def __init__(self, x, y):
    super().__init__("platform", (x, y))

class Floor(Actor):
  def __init__(self, x, y):
    super().__init__("floor", (x, y))

class Flag(Actor):
  def __init__(self, color, x, y):
    super().__init__(f"flag_{color}_a", (x, y))
    self.color = color
    self.frame = 0
    self.animation_time = 0

  def animate(self):
    self.animation_time += 1
    if self.animation_time % 30 == 0:
      self.frame = (self.frame + 1) % 2
      self.image = f"flag_{self.color}_{'a' if self.frame == 0 else 'b'}"

hero = Hero()
hero.y = HEIGHT - 60
bg_game = Actor("bg_desert1")
current_stage = 1
flags = [
    Flag("blue", WIDTH - 20, HEIGHT - 55),
    Flag("green", WIDTH - 20, HEIGHT - 55)
]
backgrounds = ["bg_desert1", "bg_forest"]
floors = [Floor(-10, HEIGHT - 10), Floor(50, HEIGHT - 10), Floor(770, HEIGHT - 10)]
platforms = [
  Platform(50, 400), Platform(150, 340), Platform(180, 340),
  Platform(280, 300), Platform(350, 400), Platform(320, 400),
  Platform(430, 340), Platform(500, 290), Platform(590, 290),
  Platform(650, 400), Platform(680, 400),
]
enemies = [Enemy1(300, 380), Enemy2(500, 280)]
bg = Actor("bg_start")

def draw():
  screen.clear()
  if game_state == "menu":
    bg.draw()
    screen.draw.text("SKY JUMPER", center=(WIDTH/2, 100), fontsize=40, color="black")
    screen.draw.text("[S] Start", center=(WIDTH/2, 250), fontsize=32, color="black")
    screen.draw.text("[M] Music: " + ("ON" if music_on else "OFF"), center=(WIDTH/2, 300), fontsize=24, color="black")
    screen.draw.text("[Q] Quit", center=(WIDTH/2, 350), fontsize=24, color="black")
  elif game_state == "playing":
    bg_game.draw()
    flags[current_stage - 1].draw()
    for p in platforms: p.draw()
    for f in floors: f.draw()
    for e in enemies: e.draw()
    hero.draw()
  elif game_state == "gameover":
    screen.draw.text("GAME OVER", center=(WIDTH/2, HEIGHT/2), fontsize=64, color="red")
    screen.draw.text("[R] Restart", center=(WIDTH/2, HEIGHT/2 + 60), fontsize=32, color="white")
  elif game_state == "win":
    screen.draw.text("YOU WIN!", center=(WIDTH/2, HEIGHT/2), fontsize=64, color="yellow")
    screen.draw.text("[R] Restart", center=(WIDTH/2, HEIGHT/2 + 60), fontsize=32, color="white")

def update():
  global game_state
  if game_state == "menu":
    handle_menu()
  elif game_state == "playing":
    handle_game()
  elif game_state in ["win", "gameover"]:
    finish_game()

def handle_menu():
  global game_state
  if keyboard.s:
    game_state = "playing"
    if music_on:
      music.play("bg_music")

def handle_game():
  global current_stage, bg_game, game_state
  hero.update()
  hero.on_ground = False
  for e in enemies:
    e.update()
    if hero.colliderect(e):
      sounds.hit.play()
      game_state = "gameover"
  for p in platforms + floors:
    if hero.vy > 0 and hero.bottom <= p.top + 10 and hero.bottom >= p.top - 10 and hero.colliderect(p):
      hero.bottom = p.top
      hero.vy = 0.1
      hero.on_ground = True
      break
  current_flag = flags[current_stage - 1]
  current_flag.animate()
  if hero.colliderect(current_flag):
    if current_stage < len(flags):
      current_stage += 1
      hero.x, hero.y = 20, HEIGHT - 60
      hero.vy = 0
      hero.on_ground = True
      bg_game.image = backgrounds[current_stage - 1]
    else:
      game_state = "win"
  if hero.y > HEIGHT + 100:
    sounds.disappear.play()
    game_state = "gameover"

def finish_game():
  global game_state
  if keyboard.r:
    reset_game()

def reset_game():
  global hero, enemies, game_state, current_stage, bg_game
  hero.x, hero.y = 10, HEIGHT - 60
  hero.vy = 0
  hero.on_ground = True
  enemies = [Enemy1(300, 380), Enemy2(500, 280)]
  current_stage = 1
  bg_game.image = "bg_desert1"
  game_state = "menu"

def on_key_down(key):
  global music_on, game_state
  if key == keys.M:
    music_on = not music_on
    if music_on:
      music.play("bg_music")
    else:
      music.stop()
  elif key == keys.Q:
    if game_state == "playing":
      music.stop()
      game_state = "menu"
    elif game_state == "menu":
      exit()

pgzrun.go()
