from imgui_bundle import imgui, hello_imgui


class Config:
    grid_size = (16, 16)
    is_config_done = False


cfg = Config()


def gui_exit():
    hello_imgui.get_runner_params().app_shall_exit = True
    return


def poll_keyboard(cfg: Config):
    if imgui.is_key_pressed(imgui.Key.escape):
        gui_exit()
    pass


# presets with beginner, intermediate and expert
def config_window(cfg: Config):
    imgui.begin("Config")
    w = imgui.input_int("width", cfg.grid_size[0], 1)[1]
    h = imgui.input_int("height", cfg.grid_size[1], 1)[1]
    cfg.grid_size = (w, h)

    if imgui.button("Play", (100, 25)):
        cfg.is_config_done = True
        pass

    imgui.same_line()
    if imgui.button("Exit", (100, 25)):
        gui_exit()
        pass

    imgui.end()
    return


def game_window(cfg: Config):
    imgui.begin("Play")

    for i in range(0, cfg.grid_size[0]):
        imgui.new_line()
        for j in range(0, cfg.grid_size[1]):
            imgui.same_line()
            imgui.button(f"##cell{i}:{j}", (20, 20))

    imgui.end()
    pass


def gui():
    global cfg
    poll_keyboard(cfg)

    if not cfg.is_config_done:
        config_window(cfg)

    if cfg.is_config_done:
        game_window(cfg)

    pass


runner_params = hello_imgui.RunnerParams()
runner_params.app_window_params.window_title = "Minesweeper"
runner_params.imgui_window_params.default_imgui_window_type = (
    hello_imgui.DefaultImGuiWindowType.provide_full_screen_dock_space
)
runner_params.callbacks.show_gui = gui

hello_imgui.run(runner_params)
