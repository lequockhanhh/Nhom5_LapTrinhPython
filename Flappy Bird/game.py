import pygame, sys, random, os, json, hashlib

# THƯ MỤC GỐC CHỨA ASSETS
BASE_DIR = os.path.join(os.path.dirname(__file__), 'FileGame')

# ---------------------------------------------------------------------
# CẤU HÌNH CHUNG - CHỈNH Ở ĐÂY
# - Đây là phần cấu hình quan trọng. ĐỂ THAY ĐỔI HÀNH VI GAME, CHỈNH
#   CÁC BIẾN ALL-CAPS DƯỚI ĐÂY:
#     * SCREEN_WIDTH / SCREEN_HEIGHT: kích thước cửa sổ game
#     * FPS: số khung hình / giây (tốc độ game)
#     * GRAVITY: trọng lực (tăng -> chim rơi nhanh hơn)
#     * FLAP_STRENGTH: lực khi nhảy (tăng -> nhảy cao hơn)
#     * PIPE_SPAWN_MS: thời gian giữa các ống xuất hiện (ms)
#     * PIPE_SPEED: tốc độ di chuyển ống sang trái
# - Viết IN HOA để dễ nhìn. Sau khi chỉnh, lưu file và chạy lại `python3 game.py`.
# ---------------------------------------------------------------------

# Cấu hình cửa sổ
SCREEN_WIDTH = 432
SCREEN_HEIGHT = 768
FPS = 120

# Gameplay cấu hình mặc định (có thể chỉnh)
# Lực rơi của chim
GRAVITY = 0.23
# Lực nhảy của chim
FLAP_STRENGTH = 6
# Thời gian spawn ống xuất hiện (ms)
PIPE_SPAWN_MS = 2000
# Tốc độ di chuyển ống (pixel mỗi frame)
PIPE_SPEED = 2
# Giá trị base để reset khi chơi lại
PIPE_SPEED_BASE = PIPE_SPEED
# Thời gian giữa các lần flap của chim (ms)
BIRD_FLAP_MS = 125
# Tốc độ cuộn nền (pixel per frame)
FLOOR_SCROLL_SPEED = 1



# Số điểm để đổi ngày/đêm (mỗi khi đạt bội số của giá trị này sẽ toggle)
# Số điểm để đổi chu kỳ nền: mỗi khi đạt bội số của giá trị này sẽ chuyển sang trạng thái tiếp theo
# Chu kỳ sẽ là: NGÀY -> CHIỀU -> ĐÊM -> NGÀY
BG_TOGGLE_SCORE = 30

# ------------------ PIPE GAP / DIFFICULTY CONFIG ------------------
# KHOẢNG CÁCH MẶC ĐỊNH GIỮA ỐNG (LỚN -> DỄ HƠN).
BASE_PIPE_GAP = 300    # gap ban đầu
# KHOẢNG CÁCH NHỎ NHẤT (KHÔNG THU HẸP QUÁ NHIỀU)
MIN_PIPE_GAP = 120
# MỖI KHI ĐẠT NGƯỠNG NÀY, TĂNG ĐỘ KHÓ 
DIFFICULTY_STEP_SCORE = 25
# MỨC TĂNG TỐC ỐNG MỖI BƯỚC
PIPE_SPEED_INCREMENT = 1
# MỨC THU HẸP GAP MỖI BƯỚC
GAP_DECREASE = 20
# Khi tạo gap, cho phép gap center vào gần mép màn hình (pixel)
# Giảm giá trị này để ống có thể gần mép hơn -> khó hơn
GAP_MARGIN = 40
# Giá trị base cho tốc độ cuộn sàn (dùng để reset khi chơi lại)
FLOOR_SCROLL_SPEED_BASE = FLOOR_SCROLL_SPEED
# Mức tăng tốc độ cuộn sàn mỗi khi tăng độ khó
FLOOR_SCROLL_SPEED_INCREMENT = 3
# -----------------------------------------------------------------

# ----------------- SHOP / SKIN CONFIG -----------------
SKINS = {
        'yellow': ['yellowbird-downflap.png', 'yellowbird-midflap.png', 'yellowbird-upflap.png'],
        'blue': ['bluebird-downflap.png', 'bluebird-midflap.png', 'bluebird-upflap.png'],
        'king': ['kingbird-downflap.png', 'kingbird-midflap.png', 'kingbird-upflap.png'],
        'demon':['ac-quy-down.png', 'ac-quy-mid.png', 'ac-quy-up.png'],
        'dragron':['dra-down.png', 'dra-mid.png', 'dra-up.png'],
}
# Giá skin
SKIN_PRICES = {
    'yellow': 0,
    'blue':300,
    'king':1000,
    'demon':20,
    'dragron':50,
}

# Cách kiếm xu: mỗi SCORE_PER_COIN điểm sẽ cho COINS_PER_REWARD xu
SCORE_PER_COIN = 10
COINS_PER_REWARD = 1
# ------------------------------------------------------


# Giá trị trạng thái động (bắt đầu = BASE_PIPE_GAP)
current_pipe_gap = BASE_PIPE_GAP


def increase_difficulty():
    """Tăng độ khó của trò chơi.

    Hành vi:
    - Tăng tốc độ ống (`PIPE_SPEED`) theo `PIPE_SPEED_INCREMENT`.
    - Tăng tốc độ cuộn nền (`FLOOR_SCROLL_SPEED`).
    - Giảm khoảng cách giữa ống (`current_pipe_gap`) nhưng không nhỏ hơn `MIN_PIPE_GAP`.
    """
    global PIPE_SPEED, current_pipe_gap, last_difficulty_step
    PIPE_SPEED += PIPE_SPEED_INCREMENT
    # Tăng tốc độ cuộn sàn khi độ khó tăng
    global FLOOR_SCROLL_SPEED
    FLOOR_SCROLL_SPEED += FLOOR_SCROLL_SPEED_INCREMENT
    # Giảm gap nhưng không nhỏ hơn MIN_PIPE_GAP
    current_pipe_gap = max(MIN_PIPE_GAP, current_pipe_gap - GAP_DECREASE)


# ===================== HÀM TRÒ CHƠI =====================
def draw_floor():
    """Vẽ phần nền (sàn) ở phía dưới màn hình và lặp để tạo hiệu ứng cuộn.

    Hàm sử dụng `floor_x_pos` và `SCREEN_WIDTH` để vẽ hai bản ghép nối liên tiếp.
    """
    # Vẽ hai lần để tạo hiệu ứng lặp ngang; dùng SCREEN_WIDTH để tự động phù hợp
    screen.blit(floor, (floor_x_pos, 650))
    screen.blit(floor, (floor_x_pos + SCREEN_WIDTH, 650))

# LƯU Ý: hàm nhỏ này được loại bỏ để đơn giản hoá; create_pipe sẽ dùng trực tiếp biến
# `current_pipe_gap` làm khoảng cách giữa ống. Điều này tránh 1 hàm trung gian không cần thiết.

def create_pipe():
    """Tạo 2 rect cho ống trên và ống dưới, và (nếu có) vị trí đồng xu giữa chúng.

    Trả về (bottom_pipe, top_pipe). Khoảng cách giữa ống dùng `current_pipe_gap`.
    """
    global score
    # Tạo ống dựa trên gap hiện tại để đảm bảo ống trên/dưới có khoảng cách chính xác
    # Dùng biến toàn cục current_pipe_gap thay vì hàm trung gian
    gap = current_pipe_gap

    # Vị trí X bắt đầu (ở ngoài màn hình bên phải)
    x_pos = SCREEN_WIDTH + 100

    # Chọn tâm (center_y) cho khoảng hở. Sử dụng GAP_MARGIN để cho phép gap
    # xuất hiện gần mép trên/dưới (tăng độ khó).
    min_y = GAP_MARGIN + gap // 2
    max_y = SCREEN_HEIGHT - GAP_MARGIN - gap // 2
    center_y = random.randint(min_y, max_y)

    # Ống dưới có top tại center_y + gap/2; ống trên có bottom tại center_y - gap/2
    bottom_pipe = pipe_surface.get_rect(midtop=(x_pos, center_y + gap // 2))
    top_pipe = pipe_surface.get_rect(midbottom=(x_pos, center_y - gap // 2))

    # Tạo đồng xu ở giữa khoảng trống (nếu coin_surface có sẵn)
    if coin_surface:
        coin_rect = coin_surface.get_rect(center=(x_pos, center_y))
        coin_list.append(coin_rect)

    return bottom_pipe, top_pipe

def move_pipes(pipes):
    """Dịch tất cả ống sang trái theo `PIPE_SPEED` và trả về danh sách ống đã cập nhật."""
    for pipe in pipes:
        pipe.centerx -= PIPE_SPEED
    return pipes

def move_coins(coins):
    """Dịch các vị trí đồng xu (nếu có) sang trái cùng tốc độ với ống (dùng để đồng bộ)."""
    for c in coins:
        c.centerx -= PIPE_SPEED
    return coins

# Hàm vẽ đồng xu đã được loại bỏ; vẽ trực tiếp trong vòng lặp chính nếu `coin_surface` tồn tại.


def draw_pipes(pipes):
    """Vẽ các ống lên màn hình; nếu rect có bottom >= 600 thì là ống dưới, ngược lại vẽ bản lật cho ống trên."""
    for pipe in pipes:
        if pipe.bottom >= 600:
            screen.blit(pipe_surface, pipe)
        else:
            flip_pipe = pygame.transform.flip(pipe_surface, False, True)
            screen.blit(flip_pipe, pipe)

def check_collision(pipes):
    """Kiểm tra va chạm giữa chim và ống hoặc rơi xuống sàn/ra khỏi màn hình.

    Trả về False nếu có va chạm (tức game over), ngược lại True.
    """
    for pipe in pipes:
        if bird_rect.colliderect(pipe):
            hit_sound.play()
            return False
    if bird_rect.top <= -100 or bird_rect.bottom >= 650:
        return False
    return True

def rotate_bird(bird1):
    """Quay (rotate) sprite chim dựa trên vận tốc theo trục Y để tạo hiệu ứng nghiêng."""
    return pygame.transform.rotozoom(bird1, -bird_movement * 3, 1)

def bird_animation():
    """Cập nhật sprite chim theo chỉ số `bird_index` và trả về sprite cùng rect mới.

    Dùng để vẽ animation vỗ cánh.
    """
    new_bird = bird_list[bird_index]
    new_bird_rect = new_bird.get_rect(center=(100, bird_rect.centery))
    return new_bird, new_bird_rect

def score_display(game_state):
    """Vẽ điểm hiện tại (khi đang chơi) hoặc điểm khi thua (game over) và điểm cao.

    - Nếu `game_state` là 'main game' thì vẽ điểm hiện tại ở trên.
    - Nếu `game_state` là 'game_over' thì vẽ chữ 'Score: X'.
    - Luôn vẽ High Score ở phía dưới.
    """
    if game_state == 'main game':
        score_surface = score_font.render(str(int(score)), True, (255, 255, 255))
        score_rect = score_surface.get_rect(center=(216, 100))
        screen.blit(score_surface, score_rect)
    if game_state == 'game_over':
        score_surface = score_font.render(f'Score: {int(score)}', True, (255, 255, 255))
        score_rect = score_surface.get_rect(center=(216, 100))
        screen.blit(score_surface, score_rect)

    high_score_surface = score_font.render(f'High Score: {int(high_score)}', True, (255, 255, 255))
    high_score_rect = high_score_surface.get_rect(center=(216, 630))
    screen.blit(high_score_surface, high_score_rect)

# Hàm update_score đã được gộp trực tiếp vào nơi sử dụng để đơn giản mã.

# ===================== LƯU TRỮ NGƯỜI DÙNG & BXH =====================
DATA_FILE = os.path.join(os.path.dirname(__file__), 'users.json')

def hash_password(password):
    """Băm mật khẩu bằng SHA-256 và trả về hex digest.

    Lưu ý: mục đích là để không lưu mật khẩu rõ ràng vào `users.json`.
    """
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def load_users():
    """Tải dữ liệu người dùng từ `users.json`.

    Nếu file không tồn tại hoặc lỗi khi đọc thì trả về cấu trúc rỗng {"users": {}}.
    """
    if not os.path.exists(DATA_FILE):
        return {"users": {}}
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {"users": {}}

def save_users(data):
    """Lưu dict `data` vào `users.json` an toàn (UTF-8, indent 2)."""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def register_user(username, password):
    """Đăng ký người dùng mới: kiểm tra trùng tên, lưu mật khẩu đã băm và giá trị mặc định.

    Trả về (ok: bool, message: str).
    """
    data = load_users()
    users = data.get('users', {})
    if username in users:
        return False, 'Tên người dùng đã tồn tại.'
    users[username] = {
        'password': hash_password(password),
        'high_score': 0,
        'coins': 0,
        'selected_skin': 'yellow',
        'owned_skins': ['yellow']
    }
    data['users'] = users
    save_users(data)
    return True, 'Đăng ký thành công.'

def authenticate_user(username, password):
    """Kiểm tra tên/mật khẩu; trả về True nếu hợp lệ."""
    data = load_users()
    users = data.get('users', {})
    if username not in users:
        return False
    return users[username]['password'] == hash_password(password)

def update_user_high_score(username, new_score):
    """Cập nhật điểm cao của `username` nếu `new_score` lớn hơn giá trị hiện tại."""
    data = load_users()
    users = data.get('users', {})
    if username in users:
        if new_score > users[username].get('high_score', 0):
            users[username]['high_score'] = int(new_score)
            data['users'] = users
            save_users(data)

def get_user_data(username):
    """Lấy dict thông tin người dùng hoặc None nếu không tồn tại."""
    data = load_users()
    return data.get('users', {}).get(username)

def add_coins(username, coins):
    """Cộng `coins` vào tài khoản `username` và lưu lại file users.json."""
    data = load_users()
    users = data.get('users', {})
    if username in users:
        users[username]['coins'] = users[username].get('coins', 0) + coins
        data['users'] = users
        save_users(data)

def purchase_skin(username, skin_id):
    """Xử lý mua skin: trừ xu, thêm vào danh sách sở hữu và chọn skin.

    Trả về (ok: bool, message: str).
    """
    data = load_users()
    users = data.get('users', {})
    if username not in users:
        return False, 'Người dùng không tồn tại.'
    price = SKIN_PRICES.get(skin_id)
    if price is None:
        return False, 'Skin không hợp lệ.'
    if users[username].get('coins', 0) < price:
        return False, 'Không đủ xu.'
    users[username]['coins'] -= price
    # Ghi nhận sở hữu và chọn skin
    owned = users[username].get('owned_skins') or []
    if skin_id not in owned:
        owned.append(skin_id)
    users[username]['owned_skins'] = owned
    users[username]['selected_skin'] = skin_id
    data['users'] = users
    save_users(data)
    return True, 'Mua skin thành công.'

def select_skin(username, skin_id):
    """Chọn skin đã sở hữu cho người dùng."""
    data = load_users()
    users = data.get('users', {})
    if username not in users:
        return False, 'Người dùng không tồn tại.'
    owned = users[username].get('owned_skins') or []
    if skin_id not in owned:
        return False, 'Chưa sở hữu skin.'
    users[username]['selected_skin'] = skin_id
    data['users'] = users
    save_users(data)
    return True, 'Đã chọn skin.'

def get_leaderboard(limit=10):
    """Trả về danh sách (username, high_score) sắp xếp giảm dần, giới hạn bởi `limit`."""
    data = load_users()
    users = data.get('users', {})
    items = [(u, info.get('high_score', 0)) for u, info in users.items()]
    items.sort(key=lambda x: x[1], reverse=True)
    return items[:limit]

# ===================== KHỞI TẠO GAME =====================
pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
pygame.init()

# Khởi tạo cửa sổ dựa trên cấu hình ALL-CAPS
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()
# Font cho UI hỗ trợ tiếng Việt (ưu tiên DejaVu Sans, Arial Unicode)
ui_font_path = pygame.font.match_font('DejaVuSans,Arial Unicode MS,Arial,Helvetica')
ui_font = pygame.font.Font(ui_font_path if ui_font_path else None, 28)

# Font điểm số giữ nguyên kiểu retro
score_font = pygame.font.Font(os.path.join(BASE_DIR, '04B_19.ttf'), 40)

# Khởi tạo biến vật lý từ cấu hình
gravity = GRAVITY
bird_movement = 0
game_active = True
score = 0
high_score = 0
# Danh sách theo dõi các ống đã qua để không tính điểm 2 lần
passed_pipes = []

# Trạng thái UI/Đăng nhập
screen_state = 'auth_menu'  # 'auth_menu' | 'login' | 'register' | 'leaderboard' | 'game' (trạng thái màn hình)
current_user = None
login_username = ''
login_password = ''
register_username = ''
register_password = ''
info_message = ''
active_input = None  # 'login_user', 'login_pass', 'reg_user', 'reg_pass'
# Mouse click helper: set when a MOUSEBUTTONDOWN occurs and consumed during UI handling
mouse_clicked = False
mouse_click_pos = (0, 0)
# Hiệu ứng chuyển cảnh (fade)
is_transitioning = False
transition_alpha = 0
transition_target_state = None
transition_fade_in = True
TRANSITION_SPEED = 20  # tăng để chuyển nhanh, giảm để chậm

def start_transition(target_state):
    """Bắt đầu hiệu ứng fade chuyển sang target_state.
    Hiệu ứng: fade to đen, chuyển state khi đã che kín, rồi fade lại.
    """
    global is_transitioning, transition_alpha, transition_target_state, transition_fade_in
    # nếu đang chuyển, bỏ qua
    if is_transitioning:
        return
    is_transitioning = True
    transition_alpha = 0
    transition_target_state = target_state
    transition_fade_in = True

# NỀN
coin_path = os.path.join(BASE_DIR, 'assets', 'coin.png')

# Nền
# Tải hai mẫu nền: ban ngày và ban đêm (nếu không có bản đêm sẽ tạo từ bản ngày)
day_bg_path = os.path.join(BASE_DIR, 'assets', 'background-ngay.png')
afternoon_bg_path = os.path.join(BASE_DIR, 'assets', 'background-chieu.png')
night_bg_path = os.path.join(BASE_DIR, 'assets', 'background-dem.png')
try:
    day_bg = pygame.image.load(day_bg_path).convert()
    day_bg = pygame.transform.scale2x(day_bg)
except Exception:
    day_bg = None

try:
    night_bg = pygame.image.load(night_bg_path).convert()
    night_bg = pygame.transform.scale2x(night_bg)
except Exception:
    night_bg = None

try:
    afternoon_bg = pygame.image.load(afternoon_bg_path).convert()
    afternoon_bg = pygame.transform.scale2x(afternoon_bg)
except Exception:
    afternoon_bg = None


# Mặc định sử dụng nền ban ngày
# Giá trị mặc định cho background: ưu tiên ngày, nếu không có dùng chiều, nếu không có dùng đêm
if day_bg is not None:
    current_bg = day_bg
elif afternoon_bg is not None:
    current_bg = afternoon_bg
elif night_bg is not None:
    current_bg = night_bg
else:
    current_bg = None

# Sàn
floor = pygame.image.load(os.path.join(BASE_DIR, 'assets', 'floor.png')).convert()
floor = pygame.transform.scale2x(floor)
floor_x_pos = 0

# Chim
def load_bird_sprites(skin_id='yellow'):
    """Trả về danh sách 3 sprite scaled cho skin_id."""
    frames = SKINS.get(skin_id, SKINS['yellow'])
    paths = [os.path.join(BASE_DIR, 'assets', fname) for fname in frames]
    imgs = [pygame.transform.scale2x(pygame.image.load(p).convert_alpha()) for p in paths]
    return imgs

# Lấy skin của người dùng nếu đã đăng nhập, mặc định 'yellow'
selected_skin = 'yellow'
if current_user:
    u = get_user_data(current_user)
    if u and u.get('selected_skin') in SKINS:
        selected_skin = u.get('selected_skin')
bird_list = load_bird_sprites(selected_skin)
bird_index = 0
bird = bird_list[bird_index]
bird_rect = bird.get_rect(center=(100, SCREEN_HEIGHT // 2))

birdflap = pygame.USEREVENT + 1
# Timer cho animation chim: dùng BIRD_FLAP_MS từ cấu hình
pygame.time.set_timer(birdflap, BIRD_FLAP_MS)

# Ống
pipe_surface = pygame.image.load(os.path.join(BASE_DIR, 'assets', 'pipe-green.png')).convert()
pipe_surface = pygame.transform.scale2x(pipe_surface)
pipe_list = []
coin_list = []
spawnpipe = pygame.USEREVENT
# Timer spawn ống: dùng PIPE_SPAWN_MS từ cấu hình
pygame.time.set_timer(spawnpipe, PIPE_SPAWN_MS)
pipe_height = [200, 300, 400]

# Tải ảnh đồng xu
try:
    coin_surface = pygame.image.load(coin_path).convert_alpha()
    coin_surface = pygame.transform.scale2x(coin_surface)
except Exception:
    coin_surface = None

# Kết thúc trò chơi
game_over_surface = pygame.transform.scale2x(pygame.image.load(os.path.join(BASE_DIR, 'assets', 'message.png')).convert_alpha())
game_over_rect = game_over_surface.get_rect(center=(216, 384))

# Âm thanh
flap_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, 'sound', 'sfx_wing.wav'))
hit_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, 'sound', 'sfx_hit.wav'))
score_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, 'sound', 'sfx_point.wav'))

# ===================== HỖ TRỢ UI =====================
def draw_center_text(text, y, color=(255, 255, 255), size=32):
    font = pygame.font.Font(ui_font_path if ui_font_path else None, size)
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(216, y))
    screen.blit(surf, rect)
    return rect

def draw_button(rect, text, bg_color=(30,144,255), fg_color=(255,255,255), font_size=None):
    # Giữ kích thước rect của nút cố định. Nếu chữ quá dài, giảm kích thước font sao cho vừa.
    padding_x = 20  # khoảng đệm ngang bên trong nút
    max_width = max(8, rect.width - padding_x)

    # Nếu cung cấp `font_size` thì dùng cho tất cả các nút; nếu không thì tự điều chỉnh từng nút
    if font_size:
        try:
            chosen_font = pygame.font.Font(ui_font_path if ui_font_path else None, font_size)
        except Exception:
            chosen_font = pygame.font.SysFont(None, font_size)
        surf = chosen_font.render(text, True, fg_color)
    # Nếu vẫn quá rộng, sẽ cắt phần thừa khi vẽ
    else:
    # Bắt đầu từ cỡ chữ mặc định của UI và giảm dần cho đến khi vừa hoặc đạt cỡ nhỏ nhất
        nominal_size = ui_font.get_height() or 28
        chosen_font = ui_font
        surf = chosen_font.render(text, True, fg_color)
        for size in range(nominal_size, 11, -1):
            try:
                f = pygame.font.Font(ui_font_path if ui_font_path else None, size)
            except Exception:
                f = pygame.font.SysFont(None, size)
            s = f.render(text, True, fg_color)
            if s.get_width() <= max_width:
                chosen_font = f
                surf = s
                break

    # Vẽ nền của nút và văn bản căn giữa
    pygame.draw.rect(screen, bg_color, rect, border_radius=8)
    text_rect = surf.get_rect(center=rect.center)
    # Cắt vùng vẽ để tránh tràn chữ nhỏ
    clip_rect = rect.inflate(-8, -6)
    screen.set_clip(clip_rect)
    screen.blit(surf, text_rect)
    screen.set_clip(None)
    return rect

def draw_input(rect, text, placeholder='', active=False):
    base_color = (255, 255, 255)
    border_color = (50, 150, 255) if active else (180, 180, 180)
    pygame.draw.rect(screen, (0, 0, 0), rect, border_radius=8)
    pygame.draw.rect(screen, border_color, rect, width=2, border_radius=8)
    display_text = text if text else placeholder
    color = base_color if text else (160, 160, 160)
    surf = ui_font.render(display_text, True, color)
    clip_rect = rect.inflate(-16, -12)
    screen.set_clip(clip_rect)
    screen.blit(surf, (rect.x + 10, rect.y + (rect.height - surf.get_height()) // 2))
    screen.set_clip(None)

def mask_password(pw):
    return '*' * len(pw)

def draw_hud():
    """Vẽ HUD nhỏ ở góc trên bên trái: biểu tượng đồng xu và số xu của người chơi."""
    if not screen_state == 'game':
        return
    coins = 0
    if current_user:
        u = get_user_data(current_user)
        coins = u.get('coins', 0) if u else 0
    # vị trí HUD
    x, y = 12, 8
    # vẽ biểu tượng đồng xu nhỏ
    if coin_surface:
        try:
            small = pygame.transform.smoothscale(coin_surface, (26, 26))
        except Exception:
            small = pygame.transform.scale(coin_surface, (26, 26))
        screen.blit(small, (x, y))
    # vẽ số xu
    txt = str(coins)
    surf = ui_font.render(txt, True, (255, 255, 255))
    screen.blit(surf, (x + 34, y + (26 - surf.get_height()) // 2))



    # Hiển thị FPS dưới biểu tượng đồng xu
    try:
        fps_font = pygame.font.Font(ui_font_path if ui_font_path else None, 16)
        # Hiển thị FPS màu đỏ
        fps_text = fps_font.render(f'FPS: {int(clock.get_fps())}', True, (255, 0, 0))
        # đặt FPS ngay dưới biểu tượng đồng xu (cách 34 pixel từ y)
        screen.blit(fps_text, (x, y + 34))
    except Exception:
        pass

# Trợ giúp: tính cỡ chữ đồng nhất sao cho tất cả các cặp (văn bản, rect) đều vừa trong rect
def compute_uniform_button_font_size(items, padding_x=20, min_size=11):
    """items: danh sách (text, rect). Trả về cỡ chữ (int) để tất cả văn bản vừa trong rect.width - padding_x."""
    if not items:
        return ui_font.get_height() or 28
    nominal = ui_font.get_height() or 28
    for size in range(nominal, min_size - 1, -1):
        try:
            f = pygame.font.Font(ui_font_path if ui_font_path else None, size)
        except Exception:
            f = pygame.font.SysFont(None, size)
        ok = True
        for text, rect in items:
            s = f.render(text, True, (0, 0, 0))
            if s.get_width() > max(8, rect.width - padding_x):
                ok = False
                break
        if ok:
            return size
    return min_size


def render_text_fit(text, x, y, max_width, color=(255,255,255), nominal_font=None, min_size=12):
    """Vẽ `text` tại (x, y) sao cho không vượt quá `max_width`.

    - Thử giảm kích thước font từ nominal xuống min_size.
    - Nếu vẫn không vừa, cắt bớt ký tự và thêm '...' để khớp.
    Trả về rect của surface đã vẽ.
    """
    if nominal_font is None:
        nominal_font = ui_font

    nominal_size = nominal_font.get_height() or 28
    chosen_font = nominal_font
    surf = chosen_font.render(text, True, color)
    # Try decreasing font size until it fits
    for size in range(nominal_size, min_size - 1, -1):
        try:
            f = pygame.font.Font(ui_font_path if ui_font_path else None, size)
        except Exception:
            f = pygame.font.SysFont(None, size)
        s = f.render(text, True, color)
        if s.get_width() <= max_width:
            surf = s
            chosen_font = f
            break

    # If still too wide, ellipsize
    if surf.get_width() > max_width:
        # progressively shorten and append '...'
        ell = '...'
        base = text
        # start with nominal small font
        try:
            f = pygame.font.Font(ui_font_path if ui_font_path else None, min_size)
        except Exception:
            f = pygame.font.SysFont(None, min_size)
        while base:
            base = base[:-1]
            s = f.render(base + ell, True, color)
            if s.get_width() <= max_width:
                surf = s
                chosen_font = f
                break
        # if base empty and still doesn't fit, fall back to clipping later

    rect = surf.get_rect(topleft=(x, y - surf.get_height() // 2))
    clip_rect = pygame.Rect(x, y - (rect.height // 2), max_width, rect.height)
    screen.set_clip(clip_rect)
    screen.blit(surf, rect)
    screen.set_clip(None)
    return rect

# ===================== MÀN HÌNH =====================
def render_auth_menu():
    draw_center_text('Flappy Bird', 150, (255, 255, 0), 40)
    if current_user:
        draw_center_text(f'Xin chào, {current_user}!', 200, (200, 255, 200), 24)
        play_btn = pygame.Rect(116, 260, 200, 48)
        lb_btn = pygame.Rect(116, 320, 200, 48)
        shop_btn = pygame.Rect(116, 380, 200, 48)
        logout_btn = pygame.Rect(116, 440, 200, 48)
    # tính cỡ chữ đồng nhất cho các nút này
        items = [('Chơi', play_btn), ('Bảng xếp hạng', lb_btn), ('Cửa hàng', shop_btn), ('Đăng xuất', logout_btn)]
        size = compute_uniform_button_font_size(items)
        draw_button(play_btn, 'Chơi', font_size=size)
        draw_button(lb_btn, 'Bảng xếp hạng', font_size=size)
        draw_button(shop_btn, 'Cửa hàng', font_size=size)
        draw_button(logout_btn, 'Đăng xuất', bg_color=(220,20,60), font_size=size)
        return {'play': play_btn, 'leaderboard': lb_btn, 'shop': shop_btn, 'logout': logout_btn}
    else:
        login_btn = pygame.Rect(116, 260, 200, 48)
        reg_btn = pygame.Rect(116, 320, 200, 48)
        lb_btn = pygame.Rect(116, 380, 200, 48)
        shop_btn = pygame.Rect(116, 440, 200, 48)
        items = [('Đăng nhập', login_btn), ('Đăng ký', reg_btn), ('Bảng xếp hạng', lb_btn), ('Cửa hàng', shop_btn)]
        size = compute_uniform_button_font_size(items)
        draw_button(login_btn, 'Đăng nhập', font_size=size)
        draw_button(reg_btn, 'Đăng ký', font_size=size)
        draw_button(lb_btn, 'Bảng xếp hạng', font_size=size)
        draw_button(shop_btn, 'Cửa hàng', font_size=size)
        return {'login': login_btn, 'register': reg_btn, 'leaderboard': lb_btn, 'shop': shop_btn}

def render_login():
    draw_center_text('Đăng nhập', 140, (255, 255, 0), 36)
    user_rect = pygame.Rect(66, 210, 300, 44)
    pass_rect = pygame.Rect(66, 270, 300, 44)
    login_btn = pygame.Rect(66, 330, 140, 44)
    back_btn = pygame.Rect(226, 330, 140, 44)
    draw_input(user_rect, login_username, 'Tên người dùng', active_input == 'login_user')
    draw_input(pass_rect, mask_password(login_password), 'Mật khẩu', active_input == 'login_pass')
    items = [('Đăng nhập', login_btn), ('Quay lại', back_btn)]
    size = compute_uniform_button_font_size(items)
    draw_button(login_btn, 'Đăng nhập', font_size=size)
    draw_button(back_btn, 'Quay lại', bg_color=(128, 128, 128), font_size=size)
    if info_message:
        draw_center_text(info_message, 400, (255, 200, 200), 20)
    return {'user': user_rect, 'pass': pass_rect, 'submit': login_btn, 'back': back_btn}

def render_register():
    draw_center_text('Đăng ký', 140, (255, 255, 0), 36)
    user_rect = pygame.Rect(66, 210, 300, 44)
    pass_rect = pygame.Rect(66, 270, 300, 44)
    reg_btn = pygame.Rect(66, 330, 140, 44)
    back_btn = pygame.Rect(226, 330, 140, 44)
    draw_input(user_rect, register_username, 'Tên người dùng', active_input == 'reg_user')
    draw_input(pass_rect, mask_password(register_password), 'Mật khẩu', active_input == 'reg_pass')
    items = [('Tạo tài khoản', reg_btn), ('Quay lại', back_btn)]
    size = compute_uniform_button_font_size(items)
    draw_button(reg_btn, 'Tạo tài khoản', font_size=size)
    draw_button(back_btn, 'Quay lại', bg_color=(128, 128, 128), font_size=size)
    if info_message:
        draw_center_text(info_message, 400, (255, 200, 200), 20)
    return {'user': user_rect, 'pass': pass_rect, 'submit': reg_btn, 'back': back_btn}

def render_leaderboard():
    # Vẽ tiêu đề đơn giản bằng font UI mặc định (đen)
    draw_center_text('BẢNG XẾP HẠNG', 120, (0, 0, 0), 36)

    entries = get_leaderboard(5)  # Chỉ lấy top 5
    start_y = 200

    # Vẽ header cho các cột với font UI chung
    name_x = 80
    score_x = 300
    header_font = ui_font

    # Tiêu đề cột màu đen
    name_text = header_font.render("TÊN", True, (0, 0, 0))
    score_text = header_font.render("ĐIỂM", True, (0, 0, 0))
    screen.blit(name_text, (name_x, start_y - 30))
    screen.blit(score_text, (score_x, start_y - 30))

    # Vẽ từng hàng trong bảng với màu đen
    for i, (user, sc) in enumerate(entries):
        y = start_y + i * 40
        rank_name = f"{i+1}. {user}"
        name_surface = header_font.render(rank_name, True, (0, 0, 0))
        screen.blit(name_surface, (name_x, y))

        score_surface = header_font.render(str(sc), True, (0, 0, 0))
        score_rect = score_surface.get_rect(right=SCREEN_WIDTH - (SCREEN_WIDTH - score_x) + 20, top=y)
        # đặt điểm ở cột cố định (canh phải trong cột)
        score_rect.left = score_x
        screen.blit(score_surface, score_rect)

    # Nút quay lại chuẩn (dùng draw_button) với văn bản đen
    back_btn = pygame.Rect(116, 460, 200, 48)
    size = compute_uniform_button_font_size([('Quay lại', back_btn)])
    draw_button(back_btn, 'Quay lại', bg_color=(200, 200, 200), fg_color=(0,0,0), font_size=size)
    return {'back': back_btn}

def render_shop():
    draw_center_text('Cửa hàng', 100, (255, 255, 0), 36)
    # Hiển thị số xu nếu đã đăng nhập
    coins = 0
    if current_user:
        u = get_user_data(current_user)
        coins = u.get('coins', 0) if u else 0
    draw_center_text(f'Xu: {coins}', 140, (255, 255, 255), 24)

    # Hiển thị các skin
    start_y = 180
    buttons = {}
    i = 0
    # Lượt 1: xác định văn bản và rect của các nút để có thể tính cỡ chữ đồng nhất
    pending = []
    for skin_id, frames in SKINS.items():
        y = start_y + i * 80
        price = SKIN_PRICES.get(skin_id, 0)
        # Kiểm tra sở hữu/đang dùng
        owned = False
        using = False
        if current_user:
            u = get_user_data(current_user)
            owned = skin_id in (u.get('owned_skins') or []) if u else False
            using = (u.get('selected_skin') == skin_id) if u else False
        btn_text = 'Đang dùng' if using else ('Chọn' if owned else 'Mua')
        buy_btn = pygame.Rect(320, y - 16, 80, 40)
        pending.append((btn_text, buy_btn, skin_id, frames, price, y))
        buttons[skin_id] = buy_btn
        i += 1

    # tính cỡ chữ đồng nhất cho tất cả nút mua và nút quay lại phía dưới
    items = [(text, rect) for (text, rect, *_rest) in [(p[0], p[1]) for p in pending]]
    size = compute_uniform_button_font_size(items)

    # Lượt 2: vẽ ảnh xem trước, nhãn và các nút với cỡ chữ đã tính
    for (btn_text, buy_btn, skin_id, frames, price, y) in pending:
        try:
            img = pygame.transform.scale(pygame.image.load(os.path.join(BASE_DIR, 'assets', frames[1])).convert_alpha(), (50, 50))
            screen.blit(img, (80, y - 20))
        except Exception:
            pass
        text = f'{skin_id} - {price} xu'
        # compute available width before the buy button and render the label to fit
        label_x = 150
        available = buy_btn.left - label_x - 8
        render_text_fit(text, label_x, y, max(20, available), color=(0,0,0))
        draw_button(buy_btn, btn_text, font_size=size)

    back_btn = pygame.Rect(116, 560, 200, 48)
    draw_button(back_btn, 'Quay lại', bg_color=(128,128,128))
    buttons['back'] = back_btn
    return buttons

# ===================== VÒNG LẶP TRÒ CHƠI =====================
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
    # Theo dõi sự kiện nhấn chuột thay vì kiểm tra get_pressed(), vì get_pressed() có thể giữ trạng thái qua nhiều khung hình
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_clicked = True
            mouse_click_pos = event.pos
        if event.type == pygame.KEYDOWN:
            if screen_state == 'game':
                if event.key == pygame.K_SPACE and game_active:
                    bird_movement = 0
                    bird_movement -= FLAP_STRENGTH
                    flap_sound.play()
                if event.key == pygame.K_SPACE and not game_active:
                    # Sau khi thua, nhấn SPACE để chơi lại
                    game_active = True
                    pipe_list.clear()
                    coin_list.clear()
                    passed_pipes.clear()
                    bird_rect.center = (100, SCREEN_HEIGHT // 2)
                    bird_movement = 0
                    score = 0
                    # Reset difficulty & counters về giá trị ban đầu khi chơi lại
                    PIPE_SPEED = PIPE_SPEED_BASE
                    current_pipe_gap = BASE_PIPE_GAP
                    last_difficulty_step = 0
                    # Reset background về mặc định (ban ngày) khi chơi lại
                    # Nếu ảnh day_bg tồn tại thì đặt current_bg = day_bg, và reset bộ đếm bg
                    try:
                        if day_bg is not None:
                            current_bg = day_bg
                    except Exception:
                        pass
                    last_bg_step = 0
                    # Reset tốc độ cuộn sàn về giá trị ban đầu khi chơi lại
                    try:
                        FLOOR_SCROLL_SPEED = FLOOR_SCROLL_SPEED_BASE
                    except Exception:
                        pass
                if event.key == pygame.K_ESCAPE:
                    # Trở về menu
                    screen_state = 'auth_menu'
            else:
                # Nhập liệu cho form
                if event.key == pygame.K_TAB:
                    if screen_state == 'login':
                        active_order = ['login_user', 'login_pass']
                    elif screen_state == 'register':
                        active_order = ['reg_user', 'reg_pass']
                    else:
                        active_order = []
                    if active_input in active_order:
                        idx = (active_order.index(active_input) + 1) % len(active_order)
                        active_input = active_order[idx]
                    elif active_order:
                        active_input = active_order[0]
                elif event.key == pygame.K_RETURN:
                    # Submit nhanh bằng Enter
                    if screen_state == 'login':
                        if login_username and login_password:
                            if authenticate_user(login_username, login_password):
                                current_user = login_username
                                info_message = 'Đăng nhập thành công.'
                                screen_state = 'auth_menu'
                            else:
                                info_message = 'Sai tên hoặc mật khẩu.'
                    elif screen_state == 'register':
                        if register_username and register_password:
                            ok, msg = register_user(register_username, register_password)
                            info_message = msg
                            if ok:
                                screen_state = 'login'
                elif event.key == pygame.K_BACKSPACE:
                    if active_input == 'login_user':
                        login_username = login_username[:-1]
                    elif active_input == 'login_pass':
                        login_password = login_password[:-1]
                    elif active_input == 'reg_user':
                        register_username = register_username[:-1]
                    elif active_input == 'reg_pass':
                        register_password = register_password[:-1]
                else:
                    # Ký tự chữ số cơ bản
                    if event.unicode and 32 <= ord(event.unicode) <= 126:
                        ch = event.unicode
                        if active_input == 'login_user':
                            login_username += ch
                        elif active_input == 'login_pass':
                            login_password += ch
                        elif active_input == 'reg_user':
                            register_username += ch
                        elif active_input == 'reg_pass':
                            register_password += ch
        if event.type == spawnpipe and screen_state == 'game' and game_active:
            pipe_list.extend(create_pipe())
        if event.type == birdflap and screen_state == 'game':
            bird_index = (bird_index + 1) % 3
            bird, bird_rect = bird_animation()

    # Hàm trợ giúp: tiêu thụ và đặt lại trạng thái nhấp chuột sau khi xử lý giao diện
    def consume_click():
        global mouse_clicked, mouse_click_pos
        if mouse_clicked:
            pos = mouse_click_pos
            mouse_clicked = False
            mouse_click_pos = (0, 0)
            return pos
        return None

    if current_bg:
        screen.blit(current_bg, (0, 0))

    if screen_state == 'game':
        if game_active:
            bird_movement += gravity
            rotated_bird = rotate_bird(bird)
            bird_rect.centery += bird_movement
            screen.blit(rotated_bird, bird_rect)
            game_active = check_collision(pipe_list)

            pipe_list = move_pipes(pipe_list)
            # Kiểm tra xem chim có vượt qua ống không để cộng điểm
            for pipe in pipe_list[:]:
                # Chỉ kiểm tra ống ở phía dưới (bottom >= 600) để tránh tính điểm 2 lần
                if pipe.bottom >= 600:
                    # Nếu ống vừa vượt qua vị trí x của chim và chưa được đánh dấu
                    if pipe.centerx < bird_rect.centerx and pipe not in passed_pipes:
                        score += 1
                        score_sound.play()
                        passed_pipes.append(pipe)
            # Xóa các ống đã qua khỏi danh sách passed_pipes khi chúng ra khỏi màn hình
            passed_pipes[:] = [p for p in passed_pipes if p in pipe_list]
            draw_pipes(pipe_list)
            # Di chuyển và vẽ đồng xu, kiểm tra va chạm với chim
            coin_list = move_coins(coin_list)
            # Va chạm: chim nhặt đồng xu
            for c in coin_list[:]:
                if bird_rect.colliderect(c):
                    # Thưởng xu cho người chơi hiện tại nếu đã đăng nhập
                    if current_user:
                        add_coins(current_user, COINS_PER_REWARD)
                    try:
                        coin_list.remove(c)
                    except ValueError:
                        pass
            # Vẽ đồng xu trực tiếp (hủy hàm trung gian draw_coins)
            if coin_surface:
                for c in coin_list:
                    screen.blit(coin_surface, c)
            # HUD: hiển thị xu
            draw_hud()
            # Thay đổi nền theo chu kỳ NGÀY -> CHIỀU -> ĐÊM -> NGÀY
            # Mỗi khi đạt số điểm bội của BG_TOGGLE_SCORE sẽ chuyển sang trạng thái tiếp theo
            try:
                current_score_int = int(score)
            except Exception:
                current_score_int = 0
            bg_step = current_score_int // BG_TOGGLE_SCORE
            if bg_step > last_bg_step:
                # Lấy thứ tự các background có sẵn theo ưu tiên
                available = []
                if day_bg is not None:
                    available.append(('day', day_bg))
                if afternoon_bg is not None:
                    available.append(('afternoon', afternoon_bg))
                if night_bg is not None:
                    available.append(('night', night_bg))

                # Nếu có ít nhất 2 background thì thực hiện chu kỳ; nếu chỉ 1 thì giữ nguyên
                if len(available) >= 1:
                    # Tìm index của current_bg trong available (nếu không có, bắt đầu từ 0)
                    names = [n for n, img in available]
                    imgs = [img for n, img in available]
                    try:
                        cur_name = 'day' if current_bg == day_bg else ('afternoon' if current_bg == afternoon_bg else ('night' if current_bg == night_bg else None))
                        idx = names.index(cur_name) if cur_name in names else 0
                    except Exception:
                        idx = 0
                    # Chỉ số tiếp theo theo chu kỳ
                    next_idx = (idx + 1) % len(imgs)
                    current_bg = imgs[next_idx]
                last_bg_step = bg_step
            score_display('main game')

            # Tăng độ khó mỗi DIFFICULTY_STEP_SCORE điểm
            try:
                current_score_int = int(score)
            except Exception:
                current_score_int = 0
            # Nếu đạt được bước khó mới, gọi tăng độ khó
            if DIFFICULTY_STEP_SCORE > 0:
                step = current_score_int // DIFFICULTY_STEP_SCORE
                if step > last_difficulty_step:
                    increase_difficulty()
                    last_difficulty_step = step
        else:
            screen.blit(game_over_surface, game_over_rect)
            # Cập nhật điểm cao (inline thay cho hàm update_score)
            if score > high_score:
                high_score = score
            score_display('game_over')
            # Cập nhật điểm cao người dùng nếu có đăng nhập
            if current_user is not None:
                update_user_high_score(current_user, int(high_score))
    elif screen_state == 'auth_menu':
        buttons = render_auth_menu()
        click = consume_click()
        if click:
            mx, my = click
            for name, rect in buttons.items():
                if rect.collidepoint(mx, my):
                    if name == 'login':
                        start_transition('login')
                        info_message = ''
                        active_input = 'login_user'
                    elif name == 'register':
                        start_transition('register')
                        info_message = ''
                        active_input = 'reg_user'
                    elif name == 'leaderboard':
                        start_transition('leaderboard')
                    elif name == 'shop':
                        start_transition('shop')
                    elif name == 'play':
                        # Bắt đầu game
                        game_active = True
                        pipe_list.clear()
                        coin_list.clear()
                        passed_pipes.clear()
                        bird_rect.center = (100, SCREEN_HEIGHT // 2)
                        bird_movement = 0
                        score = 0
                        high_score = 0
                        # Reset difficulty & counters khi bắt đầu chơi
                        PIPE_SPEED = PIPE_SPEED_BASE
                        current_pipe_gap = BASE_PIPE_GAP
                        last_difficulty_step = 0
                        # Khi bắt đầu chơi từ menu, reset background về ngày mặc định
                        try:
                            if day_bg is not None:
                                current_bg = day_bg
                        except Exception:
                            pass
                        last_bg_step = 0
                        # Reset tốc độ cuộn sàn về giá trị ban đầu khi bắt đầu chơi
                        try:
                            FLOOR_SCROLL_SPEED = FLOOR_SCROLL_SPEED_BASE
                        except Exception:
                            pass
                        start_transition('game')
                    elif name == 'logout':
                        current_user = None
                        info_message = 'Đã đăng xuất.'
    elif screen_state == 'login':
        areas = render_login()
        click = consume_click()
        if click:
            mx, my = click
            if areas['user'].collidepoint(mx, my):
                active_input = 'login_user'
            elif areas['pass'].collidepoint(mx, my):
                active_input = 'login_pass'
            elif areas['submit'].collidepoint(mx, my):
                if login_username and login_password:
                    if authenticate_user(login_username, login_password):
                        current_user = login_username
                        info_message = 'Đăng nhập thành công.'
                        start_transition('auth_menu')
                    else:
                        info_message = 'Sai tên hoặc mật khẩu.'
            elif areas['back'].collidepoint(mx, my):
                start_transition('auth_menu')
                info_message = ''
    elif screen_state == 'register':
        areas = render_register()
        click = consume_click()
        if click:
            mx, my = click
            if areas['user'].collidepoint(mx, my):
                active_input = 'reg_user'
            elif areas['pass'].collidepoint(mx, my):
                active_input = 'reg_pass'
            elif areas['submit'].collidepoint(mx, my):
                if register_username and register_password:
                    ok, msg = register_user(register_username, register_password)
                    info_message = msg
                    if ok:
                        start_transition('login')
                        # Reset form đăng ký để tránh lưu ký tự cũ
                        register_username = ''
                        register_password = ''
                        active_input = 'login_user'
            elif areas['back'].collidepoint(mx, my):
                start_transition('auth_menu')
                info_message = ''
    elif screen_state == 'leaderboard':
        areas = render_leaderboard()
        click = consume_click()
        if click:
            mx, my = click
            if areas['back'].collidepoint(mx, my):
                start_transition('auth_menu')
    elif screen_state == 'shop':
        areas = render_shop()
        click = consume_click()
        if click:
            mx, my = click
            # Quay lại
            if areas['back'].collidepoint(mx, my):
                screen_state = 'auth_menu'
            else:
                # Mua skin
                for skin_id, btn in areas.items():
                    if skin_id == 'back':
                        continue
                    if btn.collidepoint(mx, my):
                        if not current_user:
                            info_message = 'Vui lòng đăng nhập để mua.'
                        else:
                            u = get_user_data(current_user)
                            owned = skin_id in (u.get('owned_skins') or [])
                            using = (u.get('selected_skin') == skin_id)
                            if owned and not using:
                                ok, msg = select_skin(current_user, skin_id)
                                info_message = msg
                                if ok:
                                    bird_list[:] = load_bird_sprites(skin_id)
                            elif not owned:
                                ok, msg = purchase_skin(current_user, skin_id)
                                info_message = msg
                                if ok:
                                    bird_list[:] = load_bird_sprites(skin_id)

    # Vẽ sàn và cuộn khi ở màn chơi
    if screen_state == 'game':
        # Cuộn sàn bằng biến cấu hình FLOOR_SCROLL_SPEED
        floor_x_pos -= FLOOR_SCROLL_SPEED
        draw_floor()
        if floor_x_pos <= -SCREEN_WIDTH:
            floor_x_pos = 0
    # Cập nhật hiệu ứng chuyển cảnh nếu cần
    if is_transitioning:
        # tăng alpha khi fade_in, giảm khi fade_out
        if transition_fade_in:
            transition_alpha += TRANSITION_SPEED
            if transition_alpha >= 255:
                transition_alpha = 255
                # Khi đã che kín màn hình, chuyển trạng thái (thực hiện swap state)
                screen_state = transition_target_state
                transition_fade_in = False
        else:
            transition_alpha -= TRANSITION_SPEED
            if transition_alpha <= 0:
                transition_alpha = 0
                is_transitioning = False

        # Vẽ lớp phủ đen với alpha
        fade_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        fade_surf.fill((0, 0, 0))
        try:
            fade_surf.set_alpha(transition_alpha)
        except Exception:
            pass
        screen.blit(fade_surf, (0, 0))

    pygame.display.update()
    clock.tick(FPS)


