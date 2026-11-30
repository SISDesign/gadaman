"""
PIXEL QUEST: ASCII-TO-PYGAME ENGINE
Educational Platformer Framework — 3-Act Campaign
"""

import asyncio
import os
import sys
import pygame
from PIL import Image, ImageSequence

# Suppress ALSA warnings in headless/cloud environments
os.environ["SDL_AUDIODRIVER"] = "dummy"

# ==============================================================================
# SECTION 1: STUDENT CUSTOMIZATION ZONE (STORY & ASCII LEVEL DESIGN)
# ==============================================================================

STUDENT_ACTS = [
    # --------------------------------------------------------------------------
    # ACT I: COASTAL LANDFALL (Sphacteria Island, 425 BCE)
    # --------------------------------------------------------------------------
    {
        "act_num": 1,
        "title": "Act I: Coastal Landfall",
        "intro": [
            "Midnight along the rocky shoreline of Sphacteria.",
            "You are Kassandra, an Athenian runner dispatched by General Demosthenes.",
            "Spartan sentries (*) patrol the coastline with bronze shields and spears.",
            "MISSION: Sneak through brush (~) or strike sentries (press F to attack),",
            "secure the Shore Defense Map ($), and reach the gateway pass (E)!"
        ],
        "outro": [
            "SHORE DEFENSES SECURED!",
            "You retrieved the Spartan tactical map without raising an alarm.",
            "Ascend the steep mountain paths toward the fortress redoubt..."
        ],
        "map": """
#####################################################################################
#                                                                                   #
#====                                              =======                          #
#                 $                                          *                      #
#              =======                                    =======                   #
#                                  *                                            E   #
#                                =====                                       =======#
#      ~~~         xxxxx                      ~~~          xxxxxxx                  #
#@   =======       =====                    =======        =======                  #
#####################################################################################
"""
    },

    # --------------------------------------------------------------------------
    # ACT II: THE TEMPLE REDOUBT (Mountain Stronghold)
    # --------------------------------------------------------------------------
    {
        "act_num": 2,
        "title": "Act II: Temple Redoubt",
        "intro": [
            "The Mountain Acropolis — A fortified Spartan bastion.",
            "Hoplite sentries maintain strict patrol vigilance across the ruined temple.",
            "MISSION: Scale the colonnades, strike or bypass sentries, recover the",
            "Spartan Scytale rod ($), and descend to the harbor (E)!"
        ],
        "outro": [
            "SCYTALE SECURED!",
            "You slipped past the guard line and secured the encoded wooden rod.",
            "Hurry to the harbor docks before the Spartan fleet cuts off your escape!"
        ],
        "map": """
###############################################################################################
#                                                                                            E#
#                                                                                         ====#
#        *                             *                            $                         #
#     =======                       =======                       =====                       #
#                ===                                *                                         #
#                                                 =====                                       #
#                        *                                                                    #
#                      =====                                          *                       #
#@   ~~~     xxxxxxxx           ~~~          xxxxxxxxxx             =====              ~~~    #
###############################################################################################
"""
    },

    # --------------------------------------------------------------------------
    # ACT III: THE HARBOR EXTRACTION (Bay of Pylos)
    # --------------------------------------------------------------------------
    {
        "act_num": 3,
        "title": "Act III: Harbor Extraction",
        "intro": [
            "Bay of Pylos — Dawn approaches over the Aegean Sea.",
            "The Spartan garrison is on high alert searching for the infiltrator.",
            "MISSION: Navigate the seawall, ignite the Signal Torch ($),",
            "and board the waiting Athenian trireme flagship (E)!"
        ],
        "outro": [
            "CAMPAIGN COMPLETE! ATHENS PREVAILS!",
            "You boarded the trireme under covering archer fire with the cipher intact.",
            "HISTORICAL RECORD: The Athenian triumph at Sphacteria in 425 BCE shocked the",
            "Greek world, proving intelligence and stealth could outmaneuver brute force."
        ],
        "map": """
##############################################################################################################
#                                                                                                           E#
#===                                                                                                      ===#
#             *                     *                         $                      *                       #
#           ======                ======                    =====                  ======                    #
#                                                                                                            #
#      *                   *                      *                      *                                   #
#    =====               =====                  =====                  =====                                 #
#                                                                                                            #
#@   ~~~     xxxxxxxxx    ~~~     xxxxxxxxxxx    ~~~     xxxxxxxxxxx    ~~~     xxxxxxxxxxxxxxxxx     ~~~    #
##############################################################################################################
"""
    }
]

# ==============================================================================
# SECTION 2: ENGINE & DISPLAY CONSTANTS
# ==============================================================================
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 480
TILE_SIZE = 32
FPS = 60
MAX_LIVES = 5

COLOR_PLATFORM = (95, 85, 75)
COLOR_HAZARD = (180, 50, 40)
COLOR_BUSH = (65, 115, 60)
COLOR_HERO = (240, 215, 140)
COLOR_SCOUT = (195, 45, 45)
COLOR_RELIC = (235, 185, 55)
COLOR_PORTAL = (40, 160, 220)
COLOR_TEXT = (245, 240, 230)
COLOR_HEART = (220, 40, 50)
COLOR_HEART_EMPTY = (70, 70, 75)


# ==============================================================================
# SECTION 3: GIF LOADER & BOTTOM-BASELINE ANCHORING
# ==============================================================================
class AnimatedGif:
    def __init__(self, filepath, target_size, frame_delay=6, align_to_bottom=False):
        self.frames = []
        self.current_frame = 0
        self.counter = 0
        self.frame_delay = frame_delay
        tw, th = target_size

        if os.path.exists(filepath):
            try:
                pil_img = Image.open(filepath)
                for frame in ImageSequence.Iterator(pil_img):
                    rgba = frame.convert("RGBA")
                    
                    if align_to_bottom:
                        bbox = rgba.getbbox()
                        if bbox:
                            scaled_full = rgba.resize((tw, th), Image.Resampling.NEAREST)
                            scaled_bbox = scaled_full.getbbox()
                            if scaled_bbox:
                                cropped = scaled_full.crop(scaled_bbox)
                                cw, ch = cropped.size
                                canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
                                offset_x = (tw - cw) // 2
                                offset_y = th - ch
                                canvas.paste(cropped, (offset_x, offset_y), cropped)
                                rgba = canvas
                            else:
                                rgba = scaled_full
                        else:
                            rgba = rgba.resize((tw, th), Image.Resampling.NEAREST)
                    else:
                        rgba = rgba.resize((tw, th), Image.Resampling.NEAREST)

                    raw_data = rgba.tobytes()
                    surface = pygame.image.frombytes(raw_data, (tw, th), "RGBA")
                    self.frames.append(surface)
            except Exception as e:
                print(f"Notice loading {filepath}: {e}")

    def get_frame(self, flip_x=False):
        if not self.frames:
            return None
        self.counter += 1
        if self.counter >= self.frame_delay:
            self.counter = 0
            self.current_frame = (self.current_frame + 1) % len(self.frames)
        frame = self.frames[self.current_frame]
        return pygame.transform.flip(frame, flip_x, False) if flip_x else frame


# ==============================================================================
# SECTION 4: ROBUST PLAYER PHYSICS (NO JITTER & RESPONSIVE JUMPING)
# ==============================================================================
class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        base = "assets/hero.gif"
        attack_file = "assets/heroattack.gif" if os.path.exists("assets/heroattack.gif") else "assets/attack.gif"
        if not os.path.exists(attack_file):
            attack_file = base

        self.anims = {
            "idle": AnimatedGif(base, (24, 32), frame_delay=8, align_to_bottom=True),
            "walk": AnimatedGif("assets/herowalking.gif" if os.path.exists("assets/herowalking.gif") else "assets/walk.gif" if os.path.exists("assets/walk.gif") else base, (24, 32), frame_delay=5, align_to_bottom=True),
            "jump": AnimatedGif("assets/herojumping.gif" if os.path.exists("assets/herojumping.gif") else "assets/jump.gif" if os.path.exists("assets/jump.gif") else base, (24, 32), frame_delay=6, align_to_bottom=True),
            "crouch": AnimatedGif("assets/herocrouch.gif" if os.path.exists("assets/herocrouch.gif") else base, (24, 32), frame_delay=9999, align_to_bottom=True),
            "attack": AnimatedGif(attack_file, (32, 32), frame_delay=4, align_to_bottom=True),
        }
        self.rect = pygame.Rect(x, y, 24, 32)
        self.x_pos = float(x)
        self.y_pos = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.speed = 4.0
        self.crouch_speed = 2.0
        self.jump_force = -11.0
        self.gravity = 0.55
        self.max_fall_speed = 12.0
        
        self.coyote_timer = 0
        self.jump_buffer = 0
        
        self.is_hidden = False
        self.facing = 1
        self.has_relic = False
        self.state = "idle"

        self.invulnerable_timer = 0
        self.attack_timer = 0
        self.attack_cooldown = 0

    def trigger_damage(self):
        self.invulnerable_timer = 60

    def trigger_attack(self):
        if self.attack_cooldown <= 0:
            self.attack_timer = 18
            self.attack_cooldown = 24
            if "attack" in self.anims and self.anims["attack"].frames:
                self.anims["attack"].current_frame = 0

    def get_attack_hitbox(self):
        if self.attack_timer > 0:
            if self.facing == 1:
                return pygame.Rect(self.rect.right, self.rect.y + 4, 22, 24)
            else:
                return pygame.Rect(self.rect.left - 22, self.rect.y + 4, 22, 24)
        return None

    def request_jump(self):
        self.jump_buffer = 8

    def handle_input(self):
        keys = pygame.key.get_pressed()
        self.vx = 0.0
        move_speed = self.crouch_speed if self.is_hidden else self.speed

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -move_speed
            self.facing = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = move_speed
            self.facing = 1

        if keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]:
            self.request_jump()

    def update(self, platforms, bushes):
        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= 1
        if self.attack_timer > 0:
            self.attack_timer -= 1
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.jump_buffer > 0:
            self.jump_buffer -= 1

        self.is_hidden = any(self.rect.colliderect(b.rect.inflate(16, 8)) for b in bushes)

        if self.jump_buffer > 0 and self.coyote_timer > 0:
            self.vy = self.jump_force
            self.coyote_timer = 0
            self.jump_buffer = 0

        self.x_pos += self.vx
        self.rect.x = round(self.x_pos)
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vx > 0:
                    self.rect.right = p.rect.left
                elif self.vx < 0:
                    self.rect.left = p.rect.right
                self.x_pos = float(self.rect.x)

        self.vy = min(self.vy + self.gravity, self.max_fall_speed)
        self.y_pos += self.vy
        self.rect.y = round(self.y_pos)

        on_ground_now = False
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if self.vy > 0:
                    self.rect.bottom = p.rect.top
                    self.y_pos = float(self.rect.y)
                    self.vy = 0.0
                    on_ground_now = True
                elif self.vy < 0:
                    self.rect.top = p.rect.bottom
                    self.y_pos = float(self.rect.
