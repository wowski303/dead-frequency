"""
DEAD FREQUENCY - a post-apocalyptic text survival RPG.
Run:  python dead_frequency.py
"""

import json
import os
import random
import sys

SAVE_FILE = "dead_frequency_save.json"
DEADLINE = 30          # the broadcast ends on this day
BASE_CARRY = 40.0      # kg

# --------------------------------------------------------------------------
# DATA
# --------------------------------------------------------------------------
# name: (min dmg, max dmg, hit %, crit %, ammo type, max durability, weight)
WEAPONS = {
    "Fists":            (2, 5,   85, 5,  None,     0,  0.0),
    "Kitchen Knife":    (5, 10,  85, 15, None,     30, 0.5),
    "Rebar Club":       (8, 14,  75, 8,  None,     45, 3.0),
    "Fire Axe":         (12, 22, 72, 12, None,     40, 4.0),
    "Scrap Machete":    (10, 17, 82, 15, None,     35, 2.0),
    "Nail Gun":         (9, 15,  70, 10, "nails",  35, 2.5),
    "Hunting Crossbow": (18, 28, 72, 20, "bolts",  30, 3.5),
    "Rusty Revolver":   (20, 32, 68, 18, "rounds", 25, 1.5),
    "Pump Shotgun":     (28, 46, 74, 10, "shells", 30, 4.5),
}

# name: (slot, defense, rad protection %, max durability, weight)
ARMOR = {
    "Bike Helmet":       ("head", 2, 0,  25, 0.8),
    "Gas Mask":          ("head", 1, 50, 30, 1.0),
    "Riot Helmet":       ("head", 5, 10, 45, 1.8),
    "Leather Jacket":    ("body", 3, 5,  35, 2.0),
    "Tyre-Plate Vest":   ("body", 6, 0,  45, 6.0),
    "Hazmat Suit":       ("body", 2, 60, 25, 3.0),
    "Army Plate Carrier":("body", 9, 5,  60, 7.0),
    "Shin Guards":       ("legs", 2, 0,  30, 1.0),
    "Padded Work Pants": ("legs", 3, 10, 40, 1.5),
}

# name: (weight, trade value)
ITEMS = {
    "canned food": (0.5, 8),   "mystery meat": (0.5, 4),
    "clean water": (0.8, 8),   "dirty water": (0.8, 2),
    "bandage": (0.2, 7),       "antibiotics": (0.1, 16),
    "rad pills": (0.1, 14),    "medkit": (1.0, 30),
    "coffee": (0.1, 9),        "scrap": (0.6, 3),
    "cloth": (0.2, 2),         "chemicals": (0.4, 5),
    "duct tape": (0.2, 6),     "nails": (0.02, 1),
    "bolts": (0.08, 2),        "rounds": (0.03, 4),
    "shells": (0.06, 5),       "lockpick": (0.05, 5),
}

# The four things you need to reach the voice.
PARTS = ["copper coil", "power cell", "antenna mast", "transmitter board"]

LOCATIONS = {
    "Suburb Ruins": {
        "desc": "Roofless houses. Children's bicycles rusted into the lawns.",
        "danger": 0.25, "hours": 3, "rads": 0, "part": "copper coil",
        "enemies": ["Feral Dog", "Scavenger"],
        "loot": ["canned food", "dirty water", "cloth", "scrap", "nails",
                 "bandage", "duct tape", "lockpick", "coffee"],
        "gear": ["Kitchen Knife", "Bike Helmet", "Leather Jacket",
                 "Shin Guards", "Rebar Club", "Nail Gun"],
    },
    "Drowned Mall": {
        "desc": "Black water to your knees. Something ripples near the food court.",
        "danger": 0.40, "hours": 4, "rads": 3, "part": "power cell",
        "enemies": ["Scavenger", "Mire Leech", "Feral Dog"],
        "loot": ["canned food", "clean water", "cloth", "chemicals",
                 "duct tape", "bolts", "nails", "coffee", "bandage"],
        "gear": ["Hunting Crossbow", "Padded Work Pants", "Tyre-Plate Vest",
                 "Gas Mask", "Scrap Machete"],
    },
    "St. Jude Hospital": {
        "desc": "The emergency lights still blink. Nobody is left to see them.",
        "danger": 0.50, "hours": 4, "rads": 5, "part": "antenna mast",
        "enemies": ["Hollow", "Hollow", "Scavenger"],
        "loot": ["bandage", "antibiotics", "rad pills", "medkit",
                 "chemicals", "clean water", "cloth"],
        "gear": ["Hazmat Suit", "Gas Mask", "Fire Axe", "Rusty Revolver"],
    },
    "Checkpoint Zulu": {
        "desc": "A military roadblock. The sandbags are still warm from the sun.",
        "danger": 0.65, "hours": 5, "rads": 8, "part": "transmitter board",
        "enemies": ["Raider", "Raider", "Hollow", "Iron Hound"],
        "loot": ["rounds", "shells", "canned food", "medkit", "scrap",
                 "rad pills", "clean water"],
        "gear": ["Army Plate Carrier", "Riot Helmet", "Pump Shotgun",
                 "Rusty Revolver", "Padded Work Pants"],
    },
}

# name: (hp, min dmg, max dmg, hit %, extra effect)
ENEMIES = {
    "Feral Dog":  (24,  4, 10, 72, "bleed"),
    "Scavenger":  (36,  5, 12, 70, None),
    "Mire Leech": (30,  4,  9, 78, "infect"),
    "Hollow":     (46,  7, 15, 65, "infect"),
    "Raider":     (55,  9, 18, 68, "bleed"),
    "Iron Hound": (75, 12, 22, 70, "bleed"),
    "The Warden": (140, 13, 24, 74, "bleed"),
}

# name: (ingredients, result, amount)
RECIPES = {
    "bandage":       ({"cloth": 2}, "bandage", 1),
    "clean water":   ({"dirty water": 2, "chemicals": 1}, "clean water", 2),
    "medkit":        ({"bandage": 2, "antibiotics": 1, "duct tape": 1}, "medkit", 1),
    "bolts x3":      ({"scrap": 2}, "bolts", 3),
    "nails x8":      ({"scrap": 1}, "nails", 8),
    "shells x2":     ({"scrap": 2, "chemicals": 2}, "shells", 2),
    "lockpick":      ({"scrap": 1}, "lockpick", 1),
    "Scrap Machete": ({"scrap": 4, "duct tape": 1}, "Scrap Machete", 1),
    "Tyre-Plate Vest": ({"scrap": 5, "cloth": 3, "duct tape": 2}, "Tyre-Plate Vest", 1),
}

RADIO_LINES = [
    "\"...if anyone is listening... the tower still stands... thirty days...\"",
    "\"...don't trust the water below the mall... I learned that twice...\"",
    "\"...bring the coil, the cell, the mast, the board... you know the ones...\"",
    "\"...the Warden never sleeps. You should. Please sleep...\"",
    "\"...you found the dog this time? Good. Good...\"",
    "\"...I have your handwriting here. How do I have your handwriting?...\"",
]


# --------------------------------------------------------------------------
# HELPERS
# --------------------------------------------------------------------------
def say(text=""):
    print(text)


def ask(prompt="> "):
    try:
        return input(prompt).strip().lower()
    except (EOFError, KeyboardInterrupt):
        say("\nThe static swallows you. Goodbye.")
        sys.exit(0)


def choose(options, title=None, back=True):
    """Show a numbered menu. Returns an index, or None for 'back'."""
    if title:
        say(f"\n-- {title} --")
    for i, opt in enumerate(options, 1):
        say(f"  {i}. {opt}")
    if back:
        say("  0. Back")
    while True:
        raw = ask()
        if back and raw == "0":
            return None
        if raw.isdecimal() and 1 <= int(raw) <= len(options):
            return int(raw) - 1
        say("Pick a number from the list.")


def bar(value, top=100, width=10):
    filled = int(round(width * max(0, min(value, top)) / top))
    return "#" * filled + "." * (width - filled)


def clamp(v, lo=0, hi=100):
    return max(lo, min(hi, v))


class GameOver(Exception):
    pass


# --------------------------------------------------------------------------
# GAME
# --------------------------------------------------------------------------
class Game:
    def __init__(self, name="Stranger", background=0):
        self.name = name
        self.day, self.hour = 1, 8
        self.hp = 100
        self.hunger = 20      # 0 = full, 100 = starving
        self.thirst = 20
        self.fatigue = 10
        self.rads = 0
        self.infection = 0
        self.bleeding = 0
        self.luck = 5         # 1..10
        self.medic = False
        self.shelter = 0      # 0..3
        self.inv = {"canned food": 2, "clean water": 2, "bandage": 2,
                    "cloth": 2, "scrap": 2}
        self.weapons = {"Kitchen Knife": 30}   # name -> durability
        self.weapon = "Kitchen Knife"
        self.armor = {"head": None, "body": None, "legs": None}
        self.spare_armor = {}                  # name -> durability
        self.parts = []
        self.searches = {loc: 0 for loc in LOCATIONS}
        self.dog = False
        self.radio_idx = 0
        self.kills = 0
        self.won = False

        if background == 0:          # Nurse
            self.medic = True
            self.add("antibiotics", 2)
            self.add("medkit", 1)
        elif background == 1:        # Mechanic
            self.add("scrap", 6)
            self.add("duct tape", 3)
            self.weapons["Rebar Club"] = 45
            self.weapon = "Rebar Club"
        else:                        # Gambler
            self.luck = 8
            self.weapons["Rusty Revolver"] = 25
            self.add("rounds", 5)
            self.add("lockpick", 3)

    # ---------- basics ----------
    def add(self, item, n=1):
        self.inv[item] = self.inv.get(item, 0) + n

    def take(self, item, n=1):
        if self.inv.get(item, 0) < n:
            return False
        self.inv[item] -= n
        if self.inv[item] == 0:
            del self.inv[item]
        return True

    def weight(self):
        total = sum(ITEMS[i][0] * n for i, n in self.inv.items())
        total += sum(WEAPONS[w][6] for w in self.weapons)
        worn = [a for a in self.armor.values() if a]
        total += sum(ARMOR[a[0]][4] for a in worn)
        total += sum(ARMOR[a][4] for a in self.spare_armor)
        return total

    def capacity(self):
        return BASE_CARRY + (8 if self.dog else 0)

    def defense(self):
        return sum(ARMOR[a[0]][1] for a in self.armor.values() if a)

    def rad_shield(self):
        return min(85, sum(ARMOR[a[0]][2] for a in self.armor.values() if a))

    def lucky(self, base):
        """A luck-weighted roll. Luck 5 is neutral."""
        return random.random() < base + (self.luck - 5) * 0.025

    def is_night(self):
        return self.hour >= 20 or self.hour < 6

    def status(self):
        phase = "NIGHT" if self.is_night() else "DAY"
        say("\n" + "=" * 56)
        say(f" Day {self.day}/{DEADLINE}  {self.hour:02d}:00 {phase}   "
            f"{self.name}   Luck {self.luck}/10")
        say(f" HP      [{bar(self.hp)}] {self.hp:>3}    "
            f"Hunger  [{bar(self.hunger)}] {self.hunger:>3}")
        say(f" Thirst  [{bar(self.thirst)}] {self.thirst:>3}    "
            f"Fatigue [{bar(self.fatigue)}] {self.fatigue:>3}")
        say(f" Rads    [{bar(self.rads)}] {self.rads:>3}    "
            f"Infect  [{bar(self.infection)}] {self.infection:>3}")
        if self.bleeding:
            say(f" !! BLEEDING (level {self.bleeding}) - use a bandage !!")
        say(f" Weapon: {self.weapon}   Armor: {self.defense()}   "
            f"Load: {self.weight():.1f}/{self.capacity():.0f} kg")
        say(f" Radio parts: {len(self.parts)}/{len(PARTS)}   "
            f"Shelter Lv {self.shelter}" + ("   Dog: Biscuit" if self.dog else ""))
        say("=" * 56)

    # ---------- time ----------
    def pass_time(self, hours, resting=False):
        for _ in range(hours):
            self.hour += 1
            if self.hour >= 24:
                self.hour = 0
                self.day += 1
                self.new_day()
            self.hunger = clamp(self.hunger + (1 if resting else 2))
            self.thirst = clamp(self.thirst + (2 if resting else 3))
            if not resting:
                self.fatigue = clamp(self.fatigue + 3)
            if self.hunger >= 90:
                self.hp -= 2
            if self.thirst >= 90:
                self.hp -= 3
            if self.rads >= 60:
                self.hp -= 2
            if self.infection >= 50:
                self.hp -= 2
            if self.bleeding:
                self.hp -= 2 * self.bleeding
            if self.infection:
                self.infection = clamp(self.infection + (1 if self.hour % 3 == 0 else 0))
            self.check_death()

    def check_death(self):
        if self.hp <= 0:
            self.hp = 0
            if self.thirst >= 90:
                why = "Your tongue turns to leather. Thirst wins."
            elif self.hunger >= 90:
                why = "You sit down to rest your empty stomach. You stay down."
            elif self.infection >= 50:
                why = "The fever takes your name first, then everything else."
            elif self.rads >= 60:
                why = "The glow was inside you all along."
            else:
                why = "Your wounds are too many."
            raise GameOver(why)

    def new_day(self):
        if self.day > DEADLINE:
            raise GameOver("The radio clicks off. Day 30 has passed. "
                           "Whoever it was stops waiting.")
        say(f"\n*** Day {self.day} begins. ***")
        if random.random() < 0.5 and self.radio_idx < len(RADIO_LINES):
            say("Your pocket radio crackles: " + RADIO_LINES[self.radio_idx])
            self.radio_idx += 1
        if random.random() < 0.15:
            say("A RAD STORM rolls through in the night.")
            hit = 14 - self.shelter * 4
            self.rads = clamp(self.rads + int(hit * (1 - self.rad_shield() / 100)))
        if random.random() < 0.25 and self.shelter >= 1:
            say("Your rain catcher collected some dirty water.")
            self.add("dirty water", self.shelter)
        # Luck drifts
        self.luck = int(clamp(self.luck + random.choice([-1, 0, 0, 0, 1]), 1, 10))

    # ---------- items ----------
    def use_menu(self):
        usable = ["canned food", "mystery meat", "clean water", "dirty water",
                  "bandage", "medkit", "antibiotics", "rad pills", "coffee"]
        have = [i for i in usable if i in self.inv]
        if not have:
            say("You have nothing you can use.")
            return False
        idx = choose([f"{i} x{self.inv[i]}" for i in have], "Use what?")
        if idx is None:
            return False
        self.use(have[idx])
        return True

    def use(self, item):
        if not self.take(item):
            return
        heal = 1.5 if self.medic else 1.0
        if item == "canned food":
            self.hunger = clamp(self.hunger - 35)
            say("Cold beans. Glorious.")
        elif item == "mystery meat":
            self.hunger = clamp(self.hunger - 30)
            say("You don't ask what it was.")
            if not self.lucky(0.7):
                self.infection = clamp(self.infection + 12)
                say("Your stomach disagrees. (+infection)")
        elif item == "clean water":
            self.thirst = clamp(self.thirst - 40)
            say("Clean water. You almost cry.")
        elif item == "dirty water":
            self.thirst = clamp(self.thirst - 30)
            self.rads = clamp(self.rads + 6)
            say("It tastes like coins. (+rads)")
            if not self.lucky(0.65):
                self.infection = clamp(self.infection + 10)
                say("Something was swimming in it. (+infection)")
        elif item == "bandage":
            self.bleeding = 0
            self.hp = clamp(self.hp + int(12 * heal))
            say("You wrap the wound tight.")
        elif item == "medkit":
            self.bleeding = 0
            self.hp = clamp(self.hp + int(45 * heal))
            self.infection = clamp(self.infection - 15)
            say("Proper supplies. You feel human again.")
        elif item == "antibiotics":
            self.infection = clamp(self.infection - int(35 * heal))
            say("The fever backs off.")
        elif item == "rad pills":
            self.rads = clamp(self.rads - int(35 * heal))
            say("Bitter, but the ringing in your ears fades.")
        elif item == "coffee":
            self.fatigue = clamp(self.fatigue - 25)
            say("Instant coffee, eaten dry. Your eyes snap open.")

    # ---------- loot ----------
    def give_loot(self, item, n=1):
        if item in WEAPONS:
            dur = random.randint(WEAPONS[item][5] // 2, WEAPONS[item][5])
            weight = WEAPONS[item][6]
        elif item in ARMOR:
            dur = random.randint(ARMOR[item][3] // 2, ARMOR[item][3])
            weight = ARMOR[item][4]
        else:
            dur, weight = None, ITEMS[item][0] * n

        if self.weight() + weight > self.capacity():
            say(f"  Too heavy - you leave the {item} behind.")
            return
        if item in WEAPONS:
            self.weapons[item] = max(dur, self.weapons.get(item, 0))
            say(f"  Found weapon: {item} (durability {dur})")
        elif item in ARMOR:
            slot = ARMOR[item][0]
            worn = self.armor[slot]
            if worn and worn[0] == item:
                worn[1] = max(worn[1], dur)
            else:
                self.spare_armor[item] = max(dur, self.spare_armor.get(item, 0))
            say(f"  Found gear: {item} (durability {dur})")
        else:
            self.add(item, n)
            say(f"  Found: {item} x{n}")

    def scavenge(self):
        names = list(LOCATIONS)
        labels = []
        for n in names:
            loc = LOCATIONS[n]
            got = "found" if loc["part"] in self.parts else "signal detected"
            labels.append(f"{n:<18} danger {int(loc['danger']*100)}%  "
                          f"{loc['hours']}h  [{got}]")
        idx = choose(labels, "Where to?")
        if idx is None:
            return
        name = names[idx]
        loc = LOCATIONS[name]
        if self.fatigue >= 90:
            say("You can barely stand. Sleep first.")
            return

        say(f"\nYou head to {name}. {loc['desc']}")
        night = self.is_night()
        if night:
            say("It is dark. More things move at night... but so do fewer looters.")
        self.pass_time(loc["hours"])
        if loc["rads"]:
            gain = int(loc["rads"] * (1 - self.rad_shield() / 100))
            if gain:
                self.rads = clamp(self.rads + gain)
                say(f"Your counter clicks. (+{gain} rads)")

        danger = loc["danger"] + (0.15 if night else 0) - (self.luck - 5) * 0.02
        if random.random() < danger:
            if not self.combat(random.choice(loc["enemies"])):
                return   # fled: no loot

        self.searches[name] += 1
        rolls = random.randint(2, 4) + (1 if night else 0) + (1 if self.dog else 0)
        say("\nYou search...")
        for _ in range(rolls):
            item = random.choice(loc["loot"])
            n = 1
            if item == "nails":
                n = random.randint(4, 10)
            elif item in ("rounds", "shells", "bolts"):
                n = random.randint(2, 5)
            elif self.lucky(0.12):
                n = 2
            self.give_loot(item, n)

        if self.lucky(0.25):
            self.give_loot(random.choice(loc["gear"]))

        # Radio part: odds climb with every search, guaranteed by the 8th.
        part = loc["part"]
        if part not in self.parts:
            tries = self.searches[name]
            if tries >= 8 or self.lucky(0.05 * tries):
                self.parts.append(part)
                say(f"\n  *** RADIO PART FOUND: {part.upper()} "
                    f"({len(self.parts)}/{len(PARTS)}) ***")
                if len(self.parts) == len(PARTS):
                    say("  The radio screams to life: \"THE TOWER. COME NOW.\"")

        self.random_event()

    def random_event(self):
        roll = random.random()
        if roll < 0.08:
            say("\nA locked supply crate sits under the debris.")
            if not self.inv.get("lockpick"):
                say("No lockpick. You memorise the spot and move on.")
            elif ask("Spend a lockpick? (y/n) ") == "y":
                self.take("lockpick")
                if self.lucky(0.65):
                    say("Click. Jackpot.")
                    for item in random.sample(["medkit", "rounds", "shells",
                                               "canned food", "rad pills"], 3):
                        self.give_loot(item, 2)
                else:
                    say("The pick snaps.")
        elif roll < 0.14 and not self.dog:
            say("\nA skinny dog watches you. It has one torn ear.")
            if ask("Share some food? (y/n) ") == "y":
                if self.take("canned food") or self.take("mystery meat"):
                    self.dog = True
                    say("He follows you home. You call him Biscuit.")
                    say("(Biscuit: +1 loot roll, +8 kg carry, bites enemies)")
                else:
                    say("You have no food. He trots away, disappointed.")
        elif roll < 0.22:
            say("\nA pair of dice lies on a dead man's table.")
            if ask("Roll them for luck? (y/n) ") == "y":
                total = random.randint(1, 6) + random.randint(1, 6)
                say(f"You roll {total}.")
                if total >= 8:
                    self.luck = min(10, self.luck + 2)
                    say("Fortune smiles. (+2 luck)")
                elif total <= 5:
                    self.luck = max(1, self.luck - 2)
                    say("Bad omen. (-2 luck)")
                else:
                    say("Nothing happens. Probably.")
        elif roll < 0.28:
            say("\nThe floor gives way!")
            if self.lucky(0.5):
                say("You catch a pipe and pull yourself up.")
            else:
                self.hp -= random.randint(6, 14)
                self.bleeding = min(3, self.bleeding + 1)
                say("You land on broken glass.")
                self.check_death()

    # ---------- combat ----------
    def combat(self, enemy):
        """Return True if you win, False if you escape. Death raises GameOver."""
        hp, lo, hi, acc, effect = ENEMIES[enemy]
        boss = enemy == "The Warden"
        aimed = False
        say(f"\n!!! {enemy.upper()} attacks! !!!")

        while True:
            ammo = WEAPONS[self.weapon][4]
            ammo_txt = f" [{ammo}: {self.inv.get(ammo, 0)}]" if ammo else ""
            say(f"\n{enemy}: {max(0, hp)} HP  |  You: {self.hp} HP")
            act = choose([f"Attack with {self.weapon}{ammo_txt}",
                          "Aim (next attack: better hit and crit)",
                          "Switch weapon", "Use item", "Run"], back=False)

            if act == 0:
                weapon = self.weapon
                dmin, dmax, hit, crit, ammo, _, _ = WEAPONS[weapon]
                if ammo and not self.take(ammo):
                    say("*click* Out of ammo!")
                    continue
                hit += (self.luck - 5) * 2 + (15 if aimed else 0)
                crit += (self.luck - 5) * 2 + (20 if aimed else 0)
                if self.fatigue >= 70:
                    hit -= 15
                aimed = False
                if random.randint(1, 100) <= hit:
                    dmg = random.randint(dmin, dmax)
                    if random.randint(1, 100) <= crit:
                        dmg *= 2
                        say("CRITICAL HIT!")
                    hp -= dmg
                    say(f"You deal {dmg} damage.")
                else:
                    say("You miss.")
                self.wear_weapon()
            elif act == 1:
                aimed = True
                say("You steady your breathing.")
            elif act == 2:
                self.switch_weapon()
                continue
            elif act == 3:
                if not self.use_menu():
                    continue
            else:
                if boss:
                    say("There is nowhere left to run.")
                    continue
                if self.lucky(0.55 - (0.2 if self.fatigue >= 70 else 0)):
                    say("You escape, lungs burning.")
                    return False
                say("You couldn't get away!")

            if self.dog and hp > 0 and random.random() < 0.35:
                bite = random.randint(4, 9)
                hp -= bite
                say(f"Biscuit bites for {bite}!")

            if hp <= 0:
                break
            self.enemy_turn(enemy, lo, hi, acc, effect)

        say(f"\nThe {enemy} goes down." if not boss else "\nThe Warden falls.")
        self.kills += 1
        if not boss:
            self.enemy_drop(enemy)
        return True

    def enemy_turn(self, enemy, lo, hi, acc, effect):
        if random.randint(1, 100) > acc - (self.luck - 5) * 2:
            say(f"The {enemy} misses.")
            return
        dmg = max(1, random.randint(lo, hi) - self.defense())
        self.hp -= dmg
        say(f"The {enemy} hits you for {dmg}.")
        self.wear_armor()
        if effect == "bleed" and random.random() < 0.22:
            self.bleeding = min(3, self.bleeding + 1)
            say("You're bleeding!")
        if effect == "infect" and random.random() < 0.30:
            self.infection = clamp(self.infection + 12)
            say("The wound festers. (+infection)")
        self.check_death()

    def enemy_drop(self, enemy):
        if enemy == "Feral Dog":
            self.give_loot("mystery meat", random.randint(1, 2))
        elif enemy == "Raider":
            self.give_loot(random.choice(["rounds", "shells"]), random.randint(2, 4))
        elif enemy == "Iron Hound":
            self.give_loot("scrap", random.randint(3, 6))
        elif self.lucky(0.6):
            self.give_loot(random.choice(
                ["cloth", "scrap", "bandage", "dirty water", "canned food"]))

    def wear_weapon(self):
        w = self.weapon
        if w == "Fists":
            return
        self.weapons[w] -= 1
        if self.weapons[w] <= 0:
            say(f"Your {w} BREAKS!")
            del self.weapons[w]
            self.weapon = "Fists"

    def wear_armor(self):
        worn = [s for s, a in self.armor.items() if a]
        if not worn:
            return
        slot = random.choice(worn)
        self.armor[slot][1] -= 1
        if self.armor[slot][1] <= 0:
            say(f"Your {self.armor[slot][0]} falls apart!")
            self.armor[slot] = None

    # ---------- gear ----------
    def switch_weapon(self):
        names = ["Fists"] + list(self.weapons)
        labels = []
        for n in names:
            dmin, dmax, hit, _, ammo, _, _ = WEAPONS[n]
            extra = f"  dur {self.weapons[n]}" if n in self.weapons else ""
            extra += f"  uses {ammo} ({self.inv.get(ammo, 0)})" if ammo else ""
            labels.append(f"{n:<17} {dmin}-{dmax} dmg  {hit}% hit{extra}")
        idx = choose(labels, "Equip weapon")
        if idx is not None:
            self.weapon = names[idx]
            say(f"You ready the {self.weapon}.")

    def gear_menu(self):
        while True:
            say("\n-- Worn --")
            for slot, a in self.armor.items():
                say(f"  {slot:<5}: " + (f"{a[0]} (def {ARMOR[a[0]][1]}, "
                    f"rad {ARMOR[a[0]][2]}%, dur {a[1]})" if a else "-"))
            say("-- Backpack --")
            say("  " + (", ".join(f"{k} x{v}" for k, v in sorted(self.inv.items()))
                       or "empty"))
            opt = choose(["Equip weapon", "Wear armor", "Repair (1 duct tape + 1 scrap)",
                          "Drop something"], "Gear")
            if opt is None:
                return
            if opt == 0:
                self.switch_weapon()
            elif opt == 1:
                self.wear_menu()
            elif opt == 2:
                self.repair()
            else:
                self.drop()

    def wear_menu(self):
        names = list(self.spare_armor)
        if not names:
            say("No spare armor.")
            return
        idx = choose([f"{n} ({ARMOR[n][0]}, def {ARMOR[n][1]}, rad {ARMOR[n][2]}%, "
                      f"dur {self.spare_armor[n]})" for n in names], "Wear")
        if idx is None:
            return
        name = names[idx]
        slot = ARMOR[name][0]
        dur = self.spare_armor.pop(name)
        if self.armor[slot]:
            old, old_dur = self.armor[slot]
            self.spare_armor[old] = old_dur
        self.armor[slot] = [name, dur]
        say(f"You strap on the {name}.")

    def repair(self):
        targets = [("w", w) for w in self.weapons]
        targets += [("a", s) for s, a in self.armor.items() if a]
        if not targets:
            say("Nothing to repair.")
            return
        labels = []
        for kind, key in targets:
            if kind == "w":
                labels.append(f"{key} {self.weapons[key]}/{WEAPONS[key][5]}")
            else:
                n, d = self.armor[key]
                labels.append(f"{n} {d}/{ARMOR[n][3]}")
        idx = choose(labels, "Repair what?")
        if idx is None:
            return
        if not (self.inv.get("duct tape") and self.inv.get("scrap")):
            say("You need 1 duct tape and 1 scrap.")
            return
        kind, key = targets[idx]
        self.take("duct tape")
        self.take("scrap")
        if kind == "w":
            self.weapons[key] = min(WEAPONS[key][5], self.weapons[key] + 15)
        else:
            n = self.armor[key][0]
            self.armor[key][1] = min(ARMOR[n][3], self.armor[key][1] + 15)
        say("Good as... well, better.")

    def drop(self):
        things = list(self.inv) + list(self.spare_armor) + \
            [w for w in self.weapons if w != self.weapon]
        if not things:
            say("Nothing to drop.")
            return
        idx = choose(things, "Drop which? (drops the whole stack)")
        if idx is None:
            return
        t = things[idx]
        self.inv.pop(t, None)
        self.spare_armor.pop(t, None)
        self.weapons.pop(t, None)
        say(f"Dropped {t}.")

    # ---------- camp ----------
    def craft(self):
        names = list(RECIPES)
        labels = []
        for n in names:
            need = RECIPES[n][0]
            ok = all(self.inv.get(i, 0) >= q for i, q in need.items())
            req = ", ".join(f"{q} {i} ({self.inv.get(i, 0)})" for i, q in need.items())
            labels.append(f"{'*' if ok else ' '} {n:<16} needs {req}")
        idx = choose(labels, "Workbench  (* = you can make it)")
        if idx is None:
            return
        need, result, qty = RECIPES[names[idx]]
        if not all(self.inv.get(i, 0) >= q for i, q in need.items()):
            say("Not enough materials.")
            return
        unit = (WEAPONS[result][6] if result in WEAPONS else
                ARMOR[result][4] if result in ARMOR else ITEMS[result][0] * qty)
        freed = sum(ITEMS[i][0] * q for i, q in need.items())
        if self.weight() - freed + unit > self.capacity():
            say("Too heavy to carry the result. Drop something first.")
            return
        for i, q in need.items():
            self.take(i, q)
        self.give_loot(result, qty)
        self.pass_time(1)

    def upgrade_shelter(self):
        if self.shelter >= 3:
            say("Your shelter is as good as it gets.")
            return
        cost = {"scrap": 4 + 3 * self.shelter, "cloth": 2 + self.shelter}
        say(f"Upgrade to Lv {self.shelter + 1} costs "
            + ", ".join(f"{q} {i} (have {self.inv.get(i, 0)})" for i, q in cost.items()))
        say("Benefits: safer sleep, less storm damage, collects water.")
        if ask("Build it? (y/n) ") != "y":
            return
        if not all(self.inv.get(i, 0) >= q for i, q in cost.items()):
            say("Not enough materials.")
            return
        for i, q in cost.items():
            self.take(i, q)
        self.shelter += 1
        say("You hammer until your hands ache.")
        self.pass_time(4)

    def sleep(self):
        idx = choose(["Nap (3h)", "Sleep (6h)", "Long sleep (9h)"], "Rest")
        if idx is None:
            return
        hours = [3, 6, 9][idx]
        ambush = max(0.02, 0.22 - 0.06 * self.shelter - (0.08 if self.dog else 0))
        if random.random() < ambush * hours / 6:
            say("\nYou wake to footsteps...")
            self.pass_time(hours // 2, resting=True)
            self.fatigue = clamp(self.fatigue - 6 * (hours // 2))
            self.combat(random.choice(["Feral Dog", "Scavenger", "Hollow"]))
            return
        self.pass_time(hours, resting=True)
        self.fatigue = clamp(self.fatigue - (11 + self.shelter) * hours)
        if self.hunger < 70 and self.thirst < 70 and self.infection < 50:
            self.hp = clamp(self.hp + (2 + self.shelter) * hours)
        say("You wake up.")

    def trade(self):
        say("\nA masked trader named Mother Rust unfolds her cart.")
        say("\"Scrap for life, life for scrap.\"  (She buys at half value.)")
        stock = ["canned food", "clean water", "bandage", "antibiotics",
                 "rad pills", "medkit", "rounds", "shells", "bolts",
                 "duct tape", "lockpick"]
        while True:
            opt = choose(["Buy", "Sell"], f"Trader  (your tokens: {self.credit})")
            if opt is None:
                return
            if opt == 0:
                idx = choose([f"{i:<12} {ITEMS[i][1]} tokens" for i in stock], "Buy")
                if idx is None:
                    continue
                item = stock[idx]
                if self.credit < ITEMS[item][1]:
                    say("\"Come back richer.\"")
                elif self.weight() + ITEMS[item][0] > self.capacity():
                    say("\"You can't even carry that.\"")
                else:
                    self.credit -= ITEMS[item][1]
                    self.add(item)
                    say(f"Bought 1 {item}.")
            else:
                have = list(self.inv)
                if not have:
                    say("You have nothing to sell.")
                    continue
                idx = choose([f"{i} x{self.inv[i]}  -> {max(1, ITEMS[i][1] // 2)} each"
                              for i in have], "Sell one")
                if idx is None:
                    continue
                item = have[idx]
                self.take(item)
                self.credit += max(1, ITEMS[item][1] // 2)
                say(f"Sold 1 {item}.")

    # ---------- finale ----------
    def tower(self):
        if len(self.parts) < len(PARTS):
            missing = ", ".join(p for p in PARTS if p not in self.parts)
            say(f"The transmitter is dead. Still missing: {missing}.")
            return
        say("\nThe tower rises out of the ash. Something huge guards its door:")
        say("a man welded into a riot shield, still wearing a name tag: WARDEN.")
        if ask("Climb now? This is the final fight. (y/n) ") != "y":
            return
        self.combat("The Warden")
        say("\nAt the top: a desk, a microphone, and a tape machine on a loop.")
        say("The voice on the tape is yours.")
        say("Under it, notes in your handwriting: 'ATTEMPT 41. You will forget.'")
        idx = choose(["Record a new message and guide the next you",
                      "Smash the tape and broadcast live to anyone out there",
                      "Switch it all off and walk away"],
                     "What do you do?", back=False)
        if idx == 0:
            say("\n\"...if anyone is listening... the tower still stands...\"")
            say("ENDING: THE LOOP. You did it better this time. Maybe.")
        elif idx == 1:
            say("\nSilence. Then a child's voice: \"We hear you. There are nine of us.\"")
            say("ENDING: FIRST CONTACT. The loop is broken.")
        else:
            say("\nThe static stops. For the first time, the world is quiet.")
            say("ENDING: DEAD AIR. You are free, and alone."
                + (" Well, not quite. Biscuit wags." if self.dog else ""))
        self.won = True

    # ---------- save / load ----------
    credit = 0

    def save(self):
        data = dict(self.__dict__)
        data["credit"] = self.credit
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f)
            say("Game saved.")
        except OSError as e:
            say(f"Could not save: {e}")

    @classmethod
    def load(cls):
        with open(SAVE_FILE, encoding="utf-8") as f:
            data = json.load(f)
        g = cls()
        g.__dict__.update(data)
        return g

    # ---------- main loop ----------
    def play(self):
        actions = [
            ("Scavenge", self.scavenge),
            ("Use item (eat, drink, heal)", self.use_menu),
            ("Sleep", self.sleep),
            ("Gear and backpack", self.gear_menu),
            ("Craft", self.craft),
            ("Upgrade shelter", self.upgrade_shelter),
            ("Trade with Mother Rust", self.trade),
            ("Go to the Radio Tower", self.tower),
            ("Save game", self.save),
            ("Quit", None),
        ]
        while not self.won:
            self.status()
            idx = choose([a[0] for a in actions], back=False)
            func = actions[idx][1]
            if func is None:
                if ask("Quit without saving? (y/n) ") == "y":
                    return
                continue
            func()
        say(f"\nYou survived {self.day} days and won {self.kills} fights.")


INTRO = r"""
 ____  _____    _    ____    _____ ____  _____ ___
|  _ \| ____|  / \  |  _ \  |  ___|  _ \| ____/ _ \
| | | |  _|   / _ \ | | | | | |_  | |_) |  _|| | | |
| |_| | |___ / ___ \| |_| | |  _| |  _ <| |__| |_| |
|____/|_____/_/   \_\____/  |_|   |_| \_\_____\__\_\
                  D E A D   F R E Q U E N C Y

Three years after the Grey Sky. You wake in a basement with no memory
of yesterday and a pocket radio in your fist. A voice says:

  "Thirty days. Four parts. Come to the tower."

The voice sounds familiar.
"""


def main():
    say(INTRO)
    game = None
    if os.path.exists(SAVE_FILE) and ask("Load saved game? (y/n) ") == "y":
        try:
            game = Game.load()
        except (OSError, ValueError) as e:
            say(f"Save file is damaged ({e}). Starting fresh.")
    if game is None:
        name = ask("What's your name, survivor? ").title() or "Stranger"
        bg = choose(["Nurse     - healing items work 50% better",
                     "Mechanic  - extra materials and a rebar club",
                     "Gambler   - high luck, revolver, lockpicks"],
                    "Who were you before?", back=False)
        game = Game(name, bg)
    try:
        game.play()
    except GameOver as e:
        say(f"\n{e}")
        say(f"\n*** GAME OVER - Day {min(game.day, DEADLINE)}, "
            f"{game.kills} fights won, {len(game.parts)}/4 parts ***")


if __name__ == "__main__":
    main()
