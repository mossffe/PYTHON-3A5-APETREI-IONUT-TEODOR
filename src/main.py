from imgui_bundle import imgui, hello_imgui
from imgui_bundle.imgui import ImVec2 as vec2
from typing import List
import random


class Cell:
    is_revealed = False
    is_rigged = False
    is_flagged = False
    value = 0


class Config:
    main_font = None
    is_config_done = False

    grid_size = vec2(16, 16)
    mine_count = 40
    is_first_click = True
    revealed_cells_count = 0

    game_over = False
    player_won = False
    open_popup = True
    difficulty = 1

    board: List[List[Cell]] = []


cfg = Config()


def game_reset(cfg):
    w = int(cfg.grid_size.x)
    h = int(cfg.grid_size.y)

    cfg.board = [[Cell() for _ in range(0, w)] for _ in range(0, h)]
    cfg.is_first_click = True
    cfg.revealed_cells_count = 0


def on_load_fonts():
    global cfg
    cfg.main_font = imgui.get_io().fonts.add_font_from_file_ttf(
        "fonts/NotoSansNerdFont-Regular.ttf", 20.0)

    if cfg.main_font is None:
        raise Exception("asdf!")
    pass


def gui_exit():
    hello_imgui.get_runner_params().app_shall_exit = True
    return


def poll_keyboard(cfg: Config):
    if imgui.is_key_pressed(imgui.Key.escape):
        gui_exit()
    pass


def is_valid_pos(cfg, i, j):
    w = int(cfg.grid_size.x)
    h = int(cfg.grid_size.y)
    return (i >= 0 and i < h) and (j >= 0 and j < w)


def get_neigh_mine_count(cfg, i, j):
    if cfg.board[i][j].is_rigged:
        return 9

    counter = 0

    for y in [-1, 0, +1]:
        for x in [-1, 0, +1]:
            if (y, x) == (0, 0):
                continue

            ni = i + y
            nj = j + x

            if not is_valid_pos(cfg, ni, nj):
                continue

            if cfg.board[ni][nj].is_rigged:
                counter += 1

    return counter


def get_cell_label(cfg, i, j):
    cell = cfg.board[i][j]

    if cell.is_flagged:
        return "\uf024"

    if cell.is_revealed:
        if cell.is_rigged:
            return "\U000f0691"

        counter = cell.value
        if counter != 0:
            return str(counter)

    return ""


def reveal_cell(cfg, i, j):
    if not cfg.board[i][j].is_revealed:
        cfg.revealed_cells_count += 1

    cfg.board[i][j].is_revealed = True
    cfg.board[i][j].is_flagged = False

    w = int(cfg.grid_size.x)
    h = int(cfg.grid_size.y)

    if w * h - cfg.revealed_cells_count == cfg.mine_count:
        cfg.game_over = True
        cfg.player_won = True
        cfg.open_popup = True


def check_cell_pressed(cfg, i, j):
    if imgui.is_item_clicked(imgui.MouseButton_.left):
        handle_cell_left_click(cfg, i, j)

    if imgui.is_item_clicked(imgui.MouseButton_.right):
        handle_cell_right_click(cfg, i, j)


def handle_cell_right_click(cfg, i, j):
    cfg.board[i][j].is_flagged = not cfg.board[i][j].is_flagged


def cache_cell_values(cfg):
    w = int(cfg.grid_size.x)
    h = int(cfg.grid_size.y)

    for i in range(0, h):
        for j in range(0, w):
            cfg.board[i][j].value = get_neigh_mine_count(cfg, i, j)


def game_place_mines(cfg, i_first, j_first):
    counter = cfg.mine_count

    w = int(cfg.grid_size.x)
    h = int(cfg.grid_size.y)

    while not counter == 0:
        i = random.randrange(0, h)
        j = random.randrange(0, w)

        i_diff = abs(i_first - i)
        j_diff = abs(j_first - j)

        if not cfg.board[i][j].is_rigged:
            if (i_diff, j_diff) != 0 and (i_diff > 1 or j_diff > 1):
                cfg.board[i][j].is_rigged = True
                counter -= 1

    cache_cell_values(cfg)


def flood_fill_reveal_zeroes(cfg, start_i, start_j):
    queue = list()
    queue.append((start_i, start_j))

    visited = set()
    visited.add((start_i, start_j))

    while not len(queue) == 0:
        (i, j) = queue.pop(0)

        for y in [-1, 0, +1]:
            for x in [-1, 0, +1]:
                if (y, x) != (0, 0):
                    ni = i + y
                    nj = j + x

                    if is_valid_pos(cfg, ni, nj):
                        reveal_cell(cfg, ni, nj)

                        if cfg.board[ni][nj].value == 0:
                            if not (ni, nj) in visited:
                                queue.append((ni, nj))
                                visited.add((ni, nj))


def handle_cell_left_click(cfg, i, j):
    reveal_cell(cfg, i, j)

    if cfg.is_first_click:
        game_place_mines(cfg, i, j)
        cfg.is_first_click = False

    if cfg.board[i][j].value == 0:
        flood_fill_reveal_zeroes(cfg, i, j)

    if cfg.board[i][j].is_rigged:
        cfg.game_over = True
        cfg.player_won = False
        cfg.open_popup = True
    pass


# TODO: hud in game area that shows remaining cells and a quit button
# presets with beginner, intermediate and expert
def config_window(cfg: Config):
    imgui.begin("Config")
    opened = imgui.collapsing_header("Difficulty",
                                     flags=imgui.TreeNodeFlags_.default_open)
    if opened:
        items = ["Begginer", "Intermediate", "Expert"]
        interacted, cfg.difficulty = imgui.combo("level",
                                                 cfg.difficulty, items)

        if interacted:
            if cfg.difficulty == 0:
                cfg.grid_size = vec2(8, 8)
                cfg.mine_count = 10
            elif cfg.difficulty == 1:
                cfg.grid_size = vec2(16, 16)
                cfg.mine_count = 40
            elif cfg.difficulty == 2:
                cfg.grid_size = vec2(30, 16)
                cfg.mine_count = 99

    error = False
    opened = imgui.collapsing_header("Advanced",
                                     flags=imgui.TreeNodeFlags_.default_open)
    if opened:
        w = imgui.input_int("width", int(cfg.grid_size.x), 1)[1]
        h = imgui.input_int("height", int(cfg.grid_size.y), 1)[1]
        cfg.grid_size = vec2(w, h)

        cfg.mine_count = imgui.input_int("mines", cfg.mine_count, 1)[1]

        if w < 1 or h < 1:
            imgui.text_colored(imgui.ImVec4(1.0, 0.0, 0.0, 1.0),
                               "Invalid grid size!!")
            error = True

        elif cfg.mine_count > w * h - 9:
            imgui.text_colored(
                imgui.ImVec4(1.0, 0.0, 0.0, 1.0),
                "There are too many mines!!"
            )
            error = True

    imgui.begin_disabled(error)
    if imgui.button("Play", (100, 30)):
        game_reset(cfg)
        cfg.is_config_done = True
        pass
    imgui.end_disabled()

    imgui.same_line()
    if imgui.button("Exit", (100, 30)):
        gui_exit()
        pass

    imgui.end()
    return


def game_window(cfg: Config):
    imgui.begin("Game")
    window_size_px = imgui.get_content_region_avail()

    cell_len_px = min(window_size_px.x / cfg.grid_size.x,
                      window_size_px.y / cfg.grid_size.y)
    cell_size_px = vec2(cell_len_px, cell_len_px)

    grid_size_px = cell_size_px * cfg.grid_size
    grid_offset_px = (window_size_px - grid_size_px) / 2
    grid_offset_px.y += imgui.get_frame_height()
    grid_offset_px.y += imgui.get_style().window_padding.y / 2

    w = int(cfg.grid_size.x)
    h = int(cfg.grid_size.y)

    cursor = vec2(grid_offset_px)

    for i in range(0, h):
        for j in range(0, w):
            label = get_cell_label(cfg, i, j)
            imgui.begin_disabled(cfg.board[i][j].is_revealed)

            imgui.set_cursor_pos(cursor)
            imgui.button(f"{label}##cell{i}:{j}", cell_size_px)

            check_cell_pressed(cfg, i, j)

            imgui.end_disabled()

            cursor.x += cell_size_px.x

        cursor.x = grid_offset_px.x
        cursor.y += cell_size_px.y

    imgui.end()
    pass


def game_over_window(cfg):
    if cfg.open_popup:
        imgui.open_popup("Game Over")
        cfg.open_popup = False

    active = imgui.begin_popup_modal("Game Over")[0]
    if active:
        if cfg.player_won:
            imgui.text("You won!!")
        else:
            imgui.text("You lost...")

        if imgui.button("Retry", vec2(100, 30)):
            game_reset(cfg)
            imgui.close_current_popup()

        imgui.same_line()

        if imgui.button("Quit", vec2(100, 30)):
            cfg.is_config_done = False
            imgui.close_current_popup()

        imgui.end_popup()


def gui():
    global cfg
    poll_keyboard(cfg)

    if cfg.main_font is not None:
        imgui.push_font(cfg.main_font, 0.0)

    if not cfg.is_config_done:
        config_window(cfg)

    if cfg.is_config_done:
        game_window(cfg)

    if cfg.game_over:
        game_over_window(cfg)

    if cfg.main_font is not None:
        imgui.pop_font()
    pass


runner_params = hello_imgui.RunnerParams()
runner_params.app_window_params.window_title = "Minesweeper"
runner_params.imgui_window_params.default_imgui_window_type = (
    hello_imgui.DefaultImGuiWindowType.provide_full_screen_dock_space
)
runner_params.callbacks.load_additional_fonts = on_load_fonts
runner_params.callbacks.show_gui = gui

hello_imgui.run(runner_params)
