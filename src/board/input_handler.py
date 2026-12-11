import pygame


class InputHandler:
    def __init__(self, board):
        self.board = board

    ###################################
    # Giới hạn camera trong phạm vi bàn cờ
    def clamp_camera(self):
        b = self.board
        real_px = b.real_cells * b.cell_size

        b.real_left = min(b.real_left, b.board_left)
        b.real_left = max(b.real_left, b.board_left + b.board_px - real_px)
        b.real_top = min(b.real_top, b.board_top)
        b.real_top = max(b.real_top, b.board_top + b.board_px - real_px)
    ###################################

    ###################################
    # Di chuyển camera bằng phím WASD
    def move_camera(self, dt):
        b = self.board

        if not b.infinite:
            return

        keys = pygame.key.get_pressed()
        step = round(b.CAM_SPEED * dt)

        if keys[pygame.K_a]:
            b.real_left += step
        if keys[pygame.K_d]:
            b.real_left -= step
        if keys[pygame.K_w]:
            b.real_top += step
        if keys[pygame.K_s]:
            b.real_top -= step

        self.clamp_camera()
    ###################################

    def handle_event(self, event):
        b = self.board

        ###################################
        # Kiểm tra click nút thoát & nút pause
        if b.exit_button.is_click(event):
            b.exit_requested = True
            return
        if b.pause_button.is_click(event):
            b.pause_requested = True
            return
        ###################################

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if b.exit_button.click_area.collidepoint(event.pos):
                return
            if b.pause_button.click_area.collidepoint(event.pos):
                return

            ###################################
            # Kiểm tra click chọn ô cờ — trả cell về cho game.py xử lí
            cell = b.pos_to_cell(event.pos)
            if cell is not None:
                return cell
            ###################################

        ###################################
        # Kéo thả bàn cờ bằng chuột phải
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            if b.infinite and b.pos_to_cell(event.pos) is not None:
                b.dragging = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 3:
            b.dragging = False

        elif event.type == pygame.MOUSEMOTION and b.dragging:
            if event.buttons[2]:
                b.real_left += event.rel[0]
                b.real_top += event.rel[1]
                self.clamp_camera()
            else:
                b.dragging = False
        ###################################

    ###################################
    # Cập nhật theo frame
    def update(self, dt):
        self.move_camera(dt)
    ###################################
