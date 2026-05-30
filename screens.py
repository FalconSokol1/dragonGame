"""All non-game screens."""
import pygame
import sys
import auth
import leaderboard as lb
from constants import *
from ui import (Button, InputBox, draw_text, draw_panel,
                draw_fire_bg, draw_dragon_emblem, set_ui_theme, get_ui_theme)


def _tc(key):
    return get_ui_theme()[key]


def auth_screen(screen, clock, fonts):
    f_title = fonts["title"]
    f_med   = fonts["medium"]
    f_small = fonts["small"]
    mode = "login"
    tick = 0
    cx = SCREEN_W // 2
    PW = 520
    px = cx - PW // 2

    def make_widgets(m):
        PH = 460 if m == "login" else 570
        py = SCREEN_H // 2 - PH // 2 + 10
        PAD = 36
        IH  = 48
        # more vertical space between elements
        iu  = InputBox(px + PAD, py + 116, PW - PAD*2, IH, f_med, "Имя пользователя")
        ip  = InputBox(px + PAD, py + 224, PW - PAD*2, IH, f_med, "Пароль", password=True)
        ip2 = InputBox(px + PAD, py + 332, PW - PAD*2, IH, f_med, "Повторите пароль", password=True)
        if m == "login":
            bs = Button(px + PAD, py + 316, PW - PAD*2, 52, "Войти", f_med)
            bt = Button(px + PAD, py + 382, PW - PAD*2, 42,
                        "Нет аккаунта? Зарегистрироваться", f_small)
        else:
            bs = Button(px + PAD, py + 400, PW - PAD*2, 52, "Зарегистрироваться", f_med)
            bt = Button(px + PAD, py + 466, PW - PAD*2, 42,
                        "Уже есть аккаунт? Войти", f_small)
        return iu, ip, ip2, bs, bt, py, PH

    inp_user, inp_pass, inp_pass2, btn_submit, btn_toggle, py, PH = make_widgets(mode)
    message = ""
    msg_color = RED
    msg_timer = 0

    while True:
        tick += 1
        clock.tick(FPS)
        mouse = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            inp_user.handle_event(event)
            inp_pass.handle_event(event)
            if mode == "register":
                inp_pass2.handle_event(event)
            submit = ((event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN)
                      or btn_submit.is_clicked(event))
            if submit:
                u = inp_user.text.strip()
                p = inp_pass.text
                if mode == "login":
                    ok, msg = auth.login(u, p)
                    if ok:
                        return u
                    message, msg_color, msg_timer = msg, RED, 200
                else:
                    p2 = inp_pass2.text
                    if p != p2:
                        message, msg_color, msg_timer = "Пароли не совпадают", RED, 200
                    else:
                        ok, msg = auth.register(u, p)
                        if ok:
                            saved = inp_user.text
                            mode = "login"
                            inp_user, inp_pass, inp_pass2, btn_submit, btn_toggle, py, PH = make_widgets(mode)
                            inp_user.text = saved
                            message, msg_color, msg_timer = "Аккаунт создан! Войдите.", (80, 220, 80), 220
                        else:
                            message, msg_color, msg_timer = msg, RED, 200
            if btn_toggle.is_clicked(event):
                saved = inp_user.text
                mode = "register" if mode == "login" else "login"
                inp_user, inp_pass, inp_pass2, btn_submit, btn_toggle, py, PH = make_widgets(mode)
                inp_user.text = saved
                message = ""
        btn_submit.update(mouse)
        btn_toggle.update(mouse)
        inp_user.update()
        inp_pass.update()
        inp_pass2.update()
        if msg_timer > 0:
            msg_timer -= 1

        draw_fire_bg(screen, tick)
        draw_dragon_emblem(screen, cx, 68, size=40, tick=tick)
        # DRAGON in orange
        draw_text(screen, "DRAGON", f_title, (255, 140, 0), cx, 128, center=True)
        draw_text(screen, "Огненное приключение", f_small, _tc("head"), cx, 162, center=True)

        draw_panel(screen, px, py, PW, PH)
        draw_text(screen, "Вход в аккаунт" if mode == "login" else "Регистрация",
                  f_med, _tc("bonus"), cx, py + 28, center=True)
        pygame.draw.line(screen, _tc("head"), (px + 30, py + 60), (px + PW - 30, py + 60), 1)

        draw_text(screen, "Имя пользователя", f_small, GRAY, px + 36, py + 92)
        inp_user.draw(screen)
        draw_text(screen, "Пароль", f_small, GRAY, px + 36, py + 200)
        inp_pass.draw(screen)
        if mode == "register":
            draw_text(screen, "Повторите пароль", f_small, GRAY, px + 36, py + 308)
            inp_pass2.draw(screen)
        btn_submit.draw(screen)
        btn_toggle.draw(screen)
        if message and msg_timer > 0:
            draw_text(screen, message, f_small, msg_color, cx, py + PH - 14, center=True)
        pygame.display.flip()


def main_menu(screen, clock, fonts, username):
    f_title = fonts["title"]
    f_med   = fonts["medium"]
    f_small = fonts["small"]
    tick = 0
    cx = SCREEN_W // 2
    BTN_W, BTN_H, GAP = 300, 54, 14
    start_y = 270
    labels = ["  Играть", "  Таблица рекордов", "  Настройки", "  О программе", "  Выйти"]
    buttons = [
        Button(cx - BTN_W // 2, start_y + i * (BTN_H + GAP), BTN_W, BTN_H,
               labels[i], f_med)
        for i in range(5)
    ]
    best = lb.get_user_best(username)

    while True:
        tick += 1
        clock.tick(FPS)
        mouse = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            for i, btn in enumerate(buttons):
                if btn.is_clicked(event):
                    if i == 0: return "play"
                    if i == 1: return "leaderboard"
                    if i == 2: return "settings"
                    if i == 3: return "about"
                    if i == 4: pygame.quit(); sys.exit()
        for btn in buttons:
            btn.update(mouse)
        draw_fire_bg(screen, tick)
        draw_dragon_emblem(screen, cx, 72, size=42, tick=tick)
        draw_text(screen, "DRAGON", f_title, (255, 140, 0), cx, 138, center=True)
        draw_text(screen, f"Добро пожаловать, {username}!", f_med, _tc("head"), cx, 178, center=True)
        if best:
            draw_text(screen, f"Рекорд: {best['score']} очков  (ур. {best['level']})",
                      f_small, GOLD, cx, 210, center=True)
        for btn in buttons:
            btn.draw(screen)
        draw_text(screen, "Dragon  v1.1", f_small, GRAY, cx, SCREEN_H - 22, center=True)
        pygame.display.flip()


def level_select(screen, clock, fonts, username):
    f_title = fonts["title"]
    f_med   = fonts["medium"]
    f_small = fonts["small"]
    tick = 0
    cx = SCREEN_W // 2
    btn_back = Button(24, 24, 130, 40, "Назад", f_small)
    CARD_W, CARD_H, GAP = 240, 162, 18

    def card_pos(i):
        if i < 3:
            total = 3 * CARD_W + 2 * GAP
            x = cx - total // 2 + i * (CARD_W + GAP)
            y = 158
        else:
            total = 2 * CARD_W + GAP
            x = cx - total // 2 + (i - 3) * (CARD_W + GAP)
            y = 158 + CARD_H + GAP
        return x, y

    while True:
        tick += 1
        clock.tick(FPS)
        mouse = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None
            if btn_back.is_clicked(event):
                return None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i in range(len(LEVELS)):
                    cx2, cy2 = card_pos(i)
                    if pygame.Rect(cx2, cy2, CARD_W, CARD_H).collidepoint(event.pos):
                        return i
        btn_back.update(mouse)
        draw_fire_bg(screen, tick)
        draw_text(screen, "Выбор уровня", f_title, (255, 140, 0), cx, 60, center=True)
        draw_text(screen, "Нажмите на карточку", f_small, GRAY, cx, 102, center=True)
        for i, lv in enumerate(LEVELS):
            cx2, cy2 = card_pos(i)
            hov = pygame.Rect(cx2, cy2, CARD_W, CARD_H).collidepoint(mouse)
            draw_panel(screen, cx2, cy2, CARD_W, CARD_H, alpha=220)
            if hov:
                hs = pygame.Surface((CARD_W, CARD_H), pygame.SRCALPHA)
                hc = _tc("head")
                pygame.draw.rect(hs, (*hc, 40), (0, 0, CARD_W, CARD_H), border_radius=14)
                screen.blit(hs, (cx2, cy2))
                pygame.draw.rect(screen, _tc("bonus"), (cx2, cy2, CARD_W, CARD_H), 2, border_radius=14)
            draw_text(screen, lv["icon"],             f_title, _tc("bonus"), cx2+CARD_W//2, cy2+24,  center=True)
            draw_text(screen, f"Уровень {lv['num']}", f_small, _tc("head"),  cx2+CARD_W//2, cy2+60,  center=True)
            draw_text(screen, lv["name"],             f_med,   WHITE,        cx2+CARD_W//2, cy2+86,  center=True)
            draw_text(screen, lv["desc"],             f_small, GRAY,         cx2+CARD_W//2, cy2+114, center=True)
            draw_text(screen, f"x{lv['mult']:.1f}", f_small, GOLD,         cx2+CARD_W//2, cy2+140, center=True)
        btn_back.draw(screen)
        pygame.display.flip()


def settings_screen(screen, clock, fonts, username):
    f_title = fonts["title"]
    f_med   = fonts["medium"]
    f_small = fonts["small"]
    tick = 0
    cx = SCREEN_W // 2
    settings = auth.get_settings(username)
    speed_keys = list(SPEEDS.keys())
    theme_keys = list(THEMES.keys())
    saved_speed = settings.get("speed", "normal")
    saved_theme = settings.get("theme", "lava")
    speed_idx = speed_keys.index(saved_speed) if saved_speed in speed_keys else 1
    theme_idx = theme_keys.index(saved_theme) if saved_theme in theme_keys else 0
    sound_on  = settings.get("sound", True)
    grid_on   = settings.get("show_grid", True)
    set_ui_theme(theme_keys[theme_idx])
    btn_back = Button(24, 24, 130, 40, "Назад", f_small)
    btn_save = Button(cx - 110, 614, 220, 48, "Сохранить", f_med)
    saved_msg = 0
    PW, PH = 520, 450
    px, py = cx - PW // 2, 128
    ROW_H = 72
    row_ys = [py + 68 + i * ROW_H for i in range(4)]

    def arrow(surf, x, y, right=False):
        pts = ([(x, y), (x+16, y+10), (x, y+20)] if right
               else [(x+16, y), (x, y+10), (x+16, y+20)])
        pygame.draw.polygon(surf, _tc("bonus"), pts)

    def toggle(surf, x, y, on):
        col = (60, 180, 60) if on else (80, 25, 15)
        pygame.draw.rect(surf, col, (x, y, 58, 28), border_radius=14)
        kx = x + 32 if on else x + 4
        pygame.draw.circle(surf, WHITE, (kx + 10, y + 14), 10)

    while True:
        tick += 1
        clock.tick(FPS)
        mouse = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
            if btn_back.is_clicked(event):
                return
            if btn_save.is_clicked(event):
                auth.save_settings(username, {
                    "speed": speed_keys[speed_idx],
                    "theme": theme_keys[theme_idx],
                    "sound": sound_on,
                    "show_grid": grid_on,
                })
                set_ui_theme(theme_keys[theme_idx])
                saved_msg = 140
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx2, my2 = event.pos
                if pygame.Rect(px+18, row_ys[0]-2, 20, 24).collidepoint(mx2, my2):
                    speed_idx = (speed_idx - 1) % len(speed_keys)
                if pygame.Rect(px+PW-38, row_ys[0]-2, 20, 24).collidepoint(mx2, my2):
                    speed_idx = (speed_idx + 1) % len(speed_keys)
                if pygame.Rect(px+18, row_ys[1]-2, 20, 24).collidepoint(mx2, my2):
                    theme_idx = (theme_idx - 1) % len(theme_keys)
                    set_ui_theme(theme_keys[theme_idx])
                if pygame.Rect(px+PW-38, row_ys[1]-2, 20, 24).collidepoint(mx2, my2):
                    theme_idx = (theme_idx + 1) % len(theme_keys)
                    set_ui_theme(theme_keys[theme_idx])
                if pygame.Rect(cx+40, row_ys[2]-2, 58, 32).collidepoint(mx2, my2):
                    sound_on = not sound_on
                if pygame.Rect(cx+40, row_ys[3]-2, 58, 32).collidepoint(mx2, my2):
                    grid_on = not grid_on
        btn_back.update(mouse)
        btn_save.update(mouse)
        if saved_msg > 0:
            saved_msg -= 1
        draw_fire_bg(screen, tick)
        draw_text(screen, "Настройки", f_title, (255, 140, 0), cx, 68, center=True)
        draw_panel(screen, px, py, PW, PH)
        ry = row_ys[0]
        draw_text(screen, "Скорость", f_med, LIGHT_GRAY, px+44, ry)
        arrow(screen, px+18, ry-2, right=False)
        draw_text(screen, SPEED_NAMES[speed_keys[speed_idx]], f_med, _tc("bonus"), cx, ry, center=True)
        arrow(screen, px+PW-38, ry-2, right=True)
        ry = row_ys[1]
        draw_text(screen, "Тема", f_med, LIGHT_GRAY, px+44, ry)
        arrow(screen, px+18, ry-2, right=False)
        preview_t = THEMES[theme_keys[theme_idx]]
        draw_text(screen, preview_t["name"], f_med, _tc("bonus"), cx, ry, center=True)
        for ci, key in enumerate(["head", "body", "food"]):
            pygame.draw.rect(screen, preview_t[key], (cx+80+ci*24, ry-2, 20, 20), border_radius=4)
        arrow(screen, px+PW-38, ry-2, right=True)
        ry = row_ys[2]
        draw_text(screen, "Звук", f_med, LIGHT_GRAY, px+44, ry)
        toggle(screen, cx+40, ry-2, sound_on)
        draw_text(screen, "Вкл" if sound_on else "Выкл", f_small, GRAY, cx+110, ry)
        ry = row_ys[3]
        draw_text(screen, "Сетка", f_med, LIGHT_GRAY, px+44, ry)
        toggle(screen, cx+40, ry-2, grid_on)
        draw_text(screen, "Вкл" if grid_on else "Выкл", f_small, GRAY, cx+110, ry)
        btn_save.draw(screen)
        btn_back.draw(screen)
        if saved_msg > 0:
            draw_text(screen, "Сохранено!", f_small, (80, 220, 80), cx, 672, center=True)
        pygame.display.flip()


def leaderboard_screen(screen, clock, fonts, username):
    f_title = fonts["title"]
    f_med   = fonts["medium"]
    f_small = fonts["small"]
    tick = 0
    cx = SCREEN_W // 2
    btn_back = Button(24, 24, 130, 40, "Назад", f_small)
    top = lb.get_top(10)
    medals = [GOLD, SILVER, BRONZE]
    PW, PH = 700, 560
    px = cx - PW // 2
    py = 95
    col_x = [px+20, px+55, px+300, px+420, px+510]
    row_start = py + 60
    ROW_H = 44

    while True:
        tick += 1
        clock.tick(FPS)
        mouse = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
            if btn_back.is_clicked(event):
                return
        btn_back.update(mouse)
        draw_fire_bg(screen, tick)
        draw_text(screen, "Таблица рекордов", f_title, GOLD, cx, 52, center=True)
        draw_panel(screen, px, py, PW, PH)
        header_y = py + 18
        headers = ["#", "Игрок", "Очки", "Уровень", "Дата"]
        for i, h in enumerate(headers):
            draw_text(screen, h, f_small, _tc("head"), col_x[i], header_y)
        pygame.draw.line(screen, _tc("head"), (px+10, py+40), (px+PW-10, py+40), 1)
        if not top:
            draw_text(screen, "Пока нет результатов", f_med, GRAY, cx, py+PH//2, center=True)
        else:
            for i, entry in enumerate(top):
                y = row_start + i * ROW_H
                is_me = entry["username"] == username
                color = medals[i] if i < 3 else (_tc("bonus") if is_me else LIGHT_GRAY)
                if is_me:
                    hs = pygame.Surface((PW-20, ROW_H-4), pygame.SRCALPHA)
                    hc = _tc("head")
                    pygame.draw.rect(hs, (*hc, 35), (0, 0, PW-20, ROW_H-4), border_radius=6)
                    screen.blit(hs, (px+10, y-2))
                draw_text(screen, str(i+1),               f_small, color, col_x[0], y)
                draw_text(screen, entry["username"][:14],  f_small, color, col_x[1], y)
                draw_text(screen, str(entry["score"]),     f_med,   color, col_x[2], y)
                draw_text(screen, str(entry["level"]),     f_small, color, col_x[3], y)
                draw_text(screen, entry["date"],           f_small, GRAY,  col_x[4], y)
        btn_back.draw(screen)
        pygame.display.flip()


def game_over_screen(screen, clock, fonts, score, level_num, username, won=False):
    f_title = fonts["title"]
    f_med   = fonts["medium"]
    f_small = fonts["small"]
    tick = 0
    cx = SCREEN_W // 2
    btn_again  = Button(cx-150, 430, 300, 52, "Играть снова",     f_med)
    btn_menu   = Button(cx-150, 496, 300, 52, "Главное меню",     f_med)
    btn_leader = Button(cx-150, 562, 300, 52, "Таблица рекордов", f_med)
    best = lb.get_user_best(username)
    is_new_best = best is None or score > best["score"]

    while True:
        tick += 1
        clock.tick(FPS)
        mouse = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if btn_again.is_clicked(event):  return "again"
            if btn_menu.is_clicked(event):   return "menu"
            if btn_leader.is_clicked(event): return "leaderboard"
        btn_again.update(mouse)
        btn_menu.update(mouse)
        btn_leader.update(mouse)
        draw_fire_bg(screen, tick)
        draw_text(screen, "ПОБЕДА!" if won else "ИГРА ОКОНЧЕНА",
                  f_title, GOLD if won else RED, cx, 190, center=True)
        draw_text(screen, f"Уровень {level_num}", f_med, LIGHT_GRAY, cx, 250, center=True)
        draw_text(screen, str(score), fonts["big"], (255, 140, 0), cx, 310, center=True)
        draw_text(screen, "очков", f_med, _tc("head"), cx, 372, center=True)
        if is_new_best:
            draw_text(screen, "Новый личный рекорд!", f_med, GOLD, cx, 404, center=True)
        elif best:
            draw_text(screen, f"Рекорд: {best['score']}", f_small, GRAY, cx, 404, center=True)
        btn_again.draw(screen)
        btn_menu.draw(screen)
        btn_leader.draw(screen)
        pygame.display.flip()


def about_screen(screen, clock, fonts):
    f_title = fonts["title"]
    f_med   = fonts["medium"]
    f_small = fonts["small"]
    f_tiny  = fonts["tiny"]
    tick = 0
    cx = SCREEN_W // 2
    btn_back = Button(24, 24, 130, 40, "Назад", f_small)
    PW, PH = 660, 400
    px, py = cx - PW // 2, SCREEN_H // 2 - PH // 2

    lines_desc = [
        "Dragon — аркадная игра, вдохновлённая",
        "классической змейкой. Управляй огненным",
        "драконом, собирай добычу и покоряй уровни",
        "от простой пещеры до хаоса бездны.",
        "",
        "5 уровней  •  4 темы  •  Таблица рекордов",
    ]

    while True:
        tick += 1
        clock.tick(FPS)
        mouse = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return
            if btn_back.is_clicked(event):
                return
        btn_back.update(mouse)
        draw_fire_bg(screen, tick)
        draw_dragon_emblem(screen, cx, 62, size=36, tick=tick)
        draw_text(screen, "О ПРОГРАММЕ", f_title, (255, 140, 0), cx, 114, center=True)
        draw_panel(screen, px, py+30, PW, PH)
        desc_y = py + 58
        for line in lines_desc:
            if line:
                draw_text(screen, line, f_small, LIGHT_GRAY, cx, desc_y, center=True)
            desc_y += 30
        div_y = desc_y + 8
        pygame.draw.line(screen, _tc("head"), (px+40, div_y), (px+PW-40, div_y), 1)
        auth_y = div_y + 22
        draw_text(screen, "Разработчик", f_small, _tc("head"), cx, auth_y, center=True)
        draw_text(screen, "Гундарев Артем Владимирович", f_med, (255, 140, 0), cx, auth_y+34, center=True)
        draw_text(screen, "студент группы ИС-42", f_small, LIGHT_GRAY, cx, auth_y+68, center=True)
        draw_text(screen, "Dragon  v1.1  •  2026", f_tiny, GRAY, cx, py+30+PH-22, center=True)
        btn_back.draw(screen)
        pygame.display.flip()

