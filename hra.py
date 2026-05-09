import pygame
import random
import sys
import math

pygame.init()

SIRKA = 1280
VYSKA = 900
CERNA = (0, 0, 0)
BILA = (255, 255, 255)
MODRA = (100, 149, 237)
SEDA = (169, 169, 169)
CERVENA = (220, 50, 50)
ZLUTA = (255, 255, 0)
ZELENA = (0, 255, 150)
CYAN = (0, 220, 255)

okno = pygame.display.set_mode((SIRKA, VYSKA))
pygame.display.set_caption("Vesmírná loď")
hodiny = pygame.time.Clock()

font = pygame.font.SysFont(None, 36)
velky_font = pygame.font.SysFont(None, 72)


def nakresli_hvezdy(hvezdy):
    for x, y, velikost in hvezdy:
        pygame.draw.circle(okno, BILA, (x, y), velikost)


def nakresli_lod(x, y, styt):
    pygame.draw.polygon(okno, MODRA, [
        (x, y - 30),
        (x - 20, y + 20),
        (x + 20, y + 20),
    ])
    pygame.draw.circle(okno, BILA, (x, y - 5), 7)
    pygame.draw.polygon(okno, CERVENA, [
        (x - 10, y + 20),
        (x + 10, y + 20),
        (x, y + 40),
    ])
    if styt:
        # pulpruhledny modry stit kolem lodi
        povrch = pygame.Surface((100, 100), pygame.SRCALPHA)
        pygame.draw.circle(povrch, (0, 180, 255, 80), (50, 50), 45)
        pygame.draw.circle(povrch, (0, 220, 255, 180), (50, 50), 45, 3)
        okno.blit(povrch, (x - 50, y - 50))


def nakresli_meteorit(x, y, polomer):
    pygame.draw.circle(okno, SEDA, (int(x), int(y)), polomer)
    pygame.draw.circle(okno, (120, 120, 120), (int(x) - 5, int(y) - 5), polomer // 3)


def nakresli_strely(strely):
    for s in strely:
        pygame.draw.rect(okno, ZLUTA, (int(s[0]) - 3, int(s[1]) - 10, 6, 14))


def nakresli_bubliny(bubliny, tik):
    for b in bubliny:
        x, y = int(b[0]), int(b[1])
        # pulzujici efekt
        pulz = int(3 * math.sin(tik * 0.1 + b[2]))
        polomer = 14 + pulz
        povrch = pygame.Surface((80, 80), pygame.SRCALPHA)
        pygame.draw.circle(povrch, (0, 255, 150, 60), (40, 40), polomer + 10)
        pygame.draw.circle(povrch, (0, 255, 200, 200), (40, 40), polomer, 3)
        okno.blit(povrch, (x - 40, y - 40))
        pygame.draw.circle(okno, ZELENA, (x, y), polomer - 6, 2)


def zobraz_text(text, font, barva, x, y):
    plocha = font.render(text, True, barva)
    okno.blit(plocha, (x, y))


def hlavni_smycka():
    lod_x = SIRKA // 2
    lod_y = VYSKA - 80
    rychlost_lodi = 4

    meteority = []
    cas_dalsiho = 60
    citac = 0

    strely = []
    cas_strely = 0

    bubliny = []
    cas_bubliny = 300

    styt = False

    skore = 0
    zniceno = 0
    konec = False
    tik = 0

    hvezdy = [(random.randint(0, SIRKA), random.randint(0, VYSKA), random.randint(1, 2)) for _ in range(150)]

    while True:
        hodiny.tick(60)
        tik += 1

        for udalost in pygame.event.get():
            if udalost.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if konec and udalost.type == pygame.KEYDOWN:
                if udalost.key == pygame.K_r:
                    hlavni_smycka()
                    return

        if not konec:
            klavesy = pygame.key.get_pressed()
            if klavesy[pygame.K_LEFT] and lod_x > 20:
                lod_x -= rychlost_lodi
            if klavesy[pygame.K_RIGHT] and lod_x < SIRKA - 20:
                lod_x += rychlost_lodi
            if klavesy[pygame.K_UP] and lod_y > 20:
                lod_y -= rychlost_lodi
            if klavesy[pygame.K_DOWN] and lod_y < VYSKA - 20:
                lod_y += rychlost_lodi

            cas_strely += 1
            if klavesy[pygame.K_SPACE] and cas_strely >= 15:
                strely.append([lod_x, lod_y - 30])
                cas_strely = 0

            for s in strely:
                s[1] -= 10
            strely = [s for s in strely if s[1] > -10]

            # nove bubliny
            cas_bubliny -= 1
            if cas_bubliny <= 0:
                x = random.randint(40, SIRKA - 40)
                faze = random.uniform(0, 6.28)
                bubliny.append([x, -20, faze])
                cas_bubliny = random.randint(200, 400)

            # pohyb bublin dolu
            for b in bubliny:
                b[1] += 1.2

            # kolize strela vs bublina
            nove_bubliny = []
            for b in bubliny:
                zasazena = False
                for s in strely[:]:
                    vzdalenost = ((s[0] - b[0]) ** 2 + (s[1] - b[1]) ** 2) ** 0.5
                    if vzdalenost < 20:
                        strely.remove(s)
                        zasazena = True
                        styt = True
                        break
                if not zasazena and b[1] < VYSKA + 30:
                    nove_bubliny.append(b)
            bubliny = nove_bubliny

            # pridej novy meteorit
            citac += 1
            if citac >= cas_dalsiho:
                citac = 0
                x = random.randint(30, SIRKA - 30)
                polomer = random.randint(15, 35)
                rychlost = random.uniform(1, 2.5 + skore * 0.01)
                meteority.append([x, -polomer, polomer, rychlost])
                cas_dalsiho = max(20, 60 - skore // 5)

            for m in meteority:
                m[1] += m[3]
            meteority = [m for m in meteority if m[1] < VYSKA + 50]

            # kolize strela vs meteorit
            nove_meteority = []
            for m in meteority:
                zasazen = False
                for s in strely[:]:
                    vzdalenost = ((s[0] - m[0]) ** 2 + (s[1] - m[1]) ** 2) ** 0.5
                    if vzdalenost < m[2] + 5:
                        strely.remove(s)
                        zasazen = True
                        zniceno += 1
                        break
                if not zasazen:
                    nove_meteority.append(m)
            meteority = nove_meteority

            # kolize lod vs meteorit
            for m in meteority:
                vzdalenost = ((lod_x - m[0]) ** 2 + (lod_y - m[1]) ** 2) ** 0.5
                if vzdalenost < m[2] + 18:
                    if styt:
                        styt = False
                        meteority.remove(m)
                        break
                    else:
                        konec = True

            skore += 1

        # kresleni
        okno.fill(CERNA)
        nakresli_hvezdy(hvezdy)
        nakresli_bubliny(bubliny, tik)

        for m in meteority:
            nakresli_meteorit(m[0], m[1], m[2])

        nakresli_strely(strely)

        if not konec:
            nakresli_lod(lod_x, lod_y, styt)

        styt_text = "  |  Štít: ✓" if styt else ""
        zobraz_text(f"Skóre: {skore // 60}   Zničeno: {zniceno}{styt_text}", font, BILA, 10, 10)

        if konec:
            zobraz_text("KONEC HRY", velky_font, CERVENA, SIRKA // 2 - 150, VYSKA // 2 - 60)
            zobraz_text(f"Skóre: {skore // 60}   Zničeno: {zniceno}", font, BILA, SIRKA // 2 - 120, VYSKA // 2 + 10)
            zobraz_text("Stiskni R pro restart", font, BILA, SIRKA // 2 - 130, VYSKA // 2 + 60)

        pygame.display.flip()


hlavni_smycka()
