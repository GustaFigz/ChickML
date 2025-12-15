import pygame
import sys
import random
from screeninfo import get_monitors
import pygame.mixer
import os

for monitor in get_monitors():
    print(f"Monitor: {monitor.name}, Width: {monitor.width}, Height: {monitor.height}, Position: ({monitor.x}, {monitor.y})")

# Inicialização do Pygame
pygame.mixer.init()
pygame.init()

# Carregar som da flecha
arrow_sound = pygame.mixer.Sound("arrow_sound.mp3")

# Configurações da tela
WIDTH, HEIGHT = monitor.width, monitor.height
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Minezin dos cria")

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# Relógio para controlar o FPS
clock = pygame.time.Clock()
FPS = 60

# Carregar imagens
chicken = pygame.image.load("galinha.png")
chicken = pygame.transform.scale(chicken, (70, 70))
egg = pygame.image.load("ovo.png")
egg = pygame.transform.scale(egg, (40, 50))
background = pygame.image.load("background.png")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))
pedra = pygame.image.load("pedra.png")
pedra = pygame.transform.scale(pedra, (100, 100))
hawk = pygame.image.load("hawk.png")
hawk = pygame.transform.scale(hawk, (80, 80))
magma = pygame.image.load("magma.gif")
magma = pygame.transform.scale(magma, (100, 100))
arrow = pygame.image.load("arrow.png")  # Add arrow image
arrow = pygame.transform.scale(arrow, (40, 20)) 
arrow = pygame.transform.rotate(arrow, (50))  
if arrow is None:
    print("Error: Arrow image not loaded!")
play_button = pygame.image.load("play_button.png")
play_button = pygame.transform.scale(play_button, (400, 40))  # Adjust size as needed
quit_button = pygame.image.load("quit_button.png")
quit_button = pygame.transform.scale(quit_button, ( 170, 34))  # Adjust size as needed
# Carregar imagem de fundo da tela inicial
menu_background = pygame.image.load("a.png")
menu_background = pygame.transform.scale(menu_background, (WIDTH, HEIGHT))




# Carregar imagem de leitura
Reading_world = pygame.image.load("Reading_world.png")
Reading_world = pygame.transform.scale(Reading_world, (WIDTH, HEIGHT))

# Centralizar a imagem de leitura na tela
reading_world_rect = Reading_world.get_rect(center=(WIDTH // 2, HEIGHT // 2))

# Add background music
try:
    pygame.mixer.music.load("background_music.mp3")
    pygame.mixer.music.set_volume(1)  # Adjust this value between 0.0 and 1.0
    pygame.mixer.music.play(-1)
except pygame.error:
    print("Could not load or play background music")

# Variáveis do jogo
chicken_x = WIDTH // 2 - 25
chicken_y = HEIGHT // 2
chicken_velocity = 0
JUMP_VELOCITY = -6  # Reduced from -8 for slower upward movement
GRAVITY = 0.3      # Reduced from 0.5 for slower falling
chicken_speed = 5  # Aumenta a velocidade lateral
chicken_flipped = False  # Variável para controlar se a galinha está invertida

eggs = []
egg_speed = 5

pedras = []
pedra_speed = 2
pedra_spawn_rate = 1000  # Tempo inicial entre o aparecimento das pedras (em milissegundos)

hawk_active = False
hawk_x = WIDTH
hawk_y = random.randint(50, HEIGHT - 150)
hawk_speed = 7
hawk_timer = pygame.time.get_ticks()
hawk_interval = 30000  # 30 segundos em milissegundos
hawk_duration = 10000  # 10 segundos em milissegundos

game_over = False
start_time = pygame.time.get_ticks()
last_pedra_spawn = pygame.time.get_ticks()

# Variáveis para controle de movimento contínuo
keys_pressed = {}

# Variável para controlar o estado do jogo
game_state = "menu"  # Can be "menu", "reading", or "playing"

# Variável para controlar o tempo de exibição da imagem de leitura
reading_start_time = None

# Add a variable to track the transformation state
transformation_time = 0  # Time when the chicken was transformed
transformation_duration = 2000  # Duration to display the meat image (in milliseconds)

# Add a variable to control the drop speed
drop_speed = 5  # Adjust this value to control how fast the chicken drops

# Add variables for gravity and bounce effect
gravity = 0.5  # Gravity effect
bounce_height = 0  # Height of the bounce effect
is_bouncing = False  # Flag to check if the chicken is bouncing
bounce_velocity = 0  # Initial velocity for the bounce

# Função para exibir texto
def draw_text(text, size, color, x, y):
    font = pygame.font.Font(None, size)
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))
    
# Função para exibir o menu
def draw_menu():
    # Draw menu background
    screen.blit(menu_background, (0, 0))
    screen.blit(play_button, play_button_rect)
    screen.blit(quit_button, quit_button_rect)

# Variáveis do jogo
magmas = []  # Lista para armazenar magma blocks
magma_speed = 4  # Mais rápido que pedra_speed
magma_spawn_rate = 3000  # Menos frequente que pedra_spawn_rate
last_magma_spawn = pygame.time.get_ticks()
arrows = []  # Lista para armazenar flechas
arrow_speed = 12  # Increased for better visibility
last_arrow_time = pygame.time.get_ticks()
arrow_cooldown = 100

# Add with other game variables
play_button_rect = play_button.get_rect(center=(WIDTH/2, HEIGHT/2 - 50))
quit_button_rect = quit_button.get_rect(center=(WIDTH/2, HEIGHT/2 + 0))

# Add near the other game variables
rock_hit_score = 0  # New variable to track rocks hit

# Load all frames from carregamento folder
loading_frames = []
carregamento_folder = "carregamento"  # Make sure this folder exists
try:
    if not os.path.exists(carregamento_folder):
        os.makedirs(carregamento_folder)
        print(f"Created {carregamento_folder} folder. Please add animation frames to it.")
    
    frame_files = sorted([f for f in os.listdir(carregamento_folder) if f.endswith(('.png', '.gif'))])
    if not frame_files:
        print("No animation frames found in carregamento folder.")
    
    for frame_file in frame_files:
        frame_path = os.path.join(carregamento_folder, frame_file)
        try:
            frame = pygame.image.load(frame_path)
            frame = pygame.transform.scale(frame, (256, 280))
            loading_frames.append(frame)
        except pygame.error as e:
            print(f"Error loading frame {frame_file}: {e}")

except Exception as e:
    print(f"Error with animation frames: {e}")

if not loading_frames:
    # Create a default loading frame if no frames are loaded
    default_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    default_surface.fill((0, 0, 0, 128))  # Semi-transparent black
    font = pygame.font.Font(None, 36)
    text = font.render("Loading...", True, (255, 255, 255))
    text_rect = text.get_rect(center=(WIDTH/2, HEIGHT/2))
    default_surface.blit(text, text_rect)
    loading_frames = [default_surface]

# Add variables for animation control
current_frame = 0
frame_delay = 50  # Milliseconds between frames
last_frame_time = pygame.time.get_ticks()

# Carregar sprites de galinha
chicken_sprites = []
for i in range(1, 50):  # Assumindo que você tem sprites numerados de 1 a 30
    try:
        sprite = pygame.image.load(f"chicken/frame_{i:02d}_delay-0.05s.png")  # Ajuste o formato do arquivo se necessário
        sprite = pygame.transform.scale(sprite, (120, 120))  # Ajuste o tamanho conforme necessário
        chicken_sprites.append(sprite)
        print(f"Loaded chicken sprite: frame_{i:02d}_delay-0.05s.png")  # Adicione esta linha
    except Exception as e:
        print(f"Error loading chicken sprite: frame_{i:02d}_delay-0.05s.png - {e}")  # Adicione esta linha
        break  # Para quando não encontrar mais sprites

# Variáveis para controle da animação
current_chicken_sprite = 0
sprite_delay = 50  # Milissegundos entre cada frame
last_sprite_time = pygame.time.get_ticks()

# Variáveis para controle de ovos
egg_cooldown = 200  # Tempo em milissegundos entre cada ovo (ajuste conforme necessário)
last_egg_time = pygame.time.get_ticks()  # Inicializa o tempo do último ovo

# Load meat image
meat = pygame.image.load("meat.png")
meat = pygame.transform.scale(meat, (70, 70))  # Adjust size as needed

# Add a variable to track loading progress
loading_progress = 0  # Start at 0%
loading_duration = 5000  # Duration for loading screen in milliseconds (5 seconds)
loading_start_time = pygame.time.get_ticks()  # Record the start time of loading

# Loop principal do jogo
while True:
    # Handle events first
    keys = pygame.key.get_pressed()  # Get the state of all keyboard buttons

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.KEYDOWN:
            keys_pressed[event.key] = True
            if event.key == pygame.K_UP:  # Volume up
                current_volume = pygame.mixer.music.get_volume()
                pygame.mixer.music.set_volume(min(1.0, current_volume + 0.1))
            elif event.key == pygame.K_DOWN:  # Volume down
                current_volume = pygame.mixer.music.get_volume()
                pygame.mixer.music.set_volume(max(0.0, current_volume - 0.1))
            elif event.key == pygame.K_m:  # Mute/unmute
                if pygame.mixer.music.get_volume() > 0:
                    pygame.mixer.music.set_volume(0.0)
                else:
                    pygame.mixer.music.set_volume(0.5)
        if event.type == pygame.KEYUP:
            keys_pressed[event.key] = False
        
        if game_state == "menu":
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if play_button_rect.collidepoint(mouse_pos):
                    game_state = "reading"
                    eggs.clear()
                    pedras.clear()
                    magmas.clear()
                    arrows.clear()
                    reading_start_time = pygame.time.get_ticks()
                elif quit_button_rect.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()

    # Update screen based on game state
    if game_state == "menu":
        # Desenhar o fundo do menu
        screen.blit(menu_background, (0, 0))
        
        # Desenhar botões
        screen.blit(play_button, play_button_rect)
        screen.blit(quit_button, quit_button_rect)

        # Animar sprites de galinha
        if chicken_sprites:  # Apenas anima se houver sprites carregados
            current_time = pygame.time.get_ticks()
            if current_time - last_sprite_time > sprite_delay:
                current_chicken_sprite = (current_chicken_sprite + 1) % len(chicken_sprites)
                last_sprite_time = current_time
            
            # Desenhar o sprite atual da galinha
            sprite = chicken_sprites[current_chicken_sprite]
            sprite_rect = sprite.get_rect(center=(WIDTH - 100, HEIGHT - 150))  # Centraliza o sprite na tela
            screen.blit(sprite, sprite_rect)

    elif game_state == "reading":
        # Draw the Reading World background first
        screen.blit(Reading_world, (0, 0))
        
        # Calculate loading progress based on elapsed time
        elapsed_time = pygame.time.get_ticks() - loading_start_time
        loading_progress = min(100, (elapsed_time / loading_duration) * 100)  # Cap at 100%

        # Draw loading percentage text
        font = pygame.font.Font(None, 36)
        loading_text = f"Loading... {int(loading_progress)}%"
        text_surface = font.render(loading_text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))  # Position below the loading animation
        screen.blit(text_surface, text_rect)

        # Draw loading animation frame on top if we have frames
        if loading_frames:
            current_time = pygame.time.get_ticks()
            if current_time - last_frame_time > frame_delay:
                current_frame = (current_frame + 1) % len(loading_frames)
                last_frame_time = current_time
            
            # Calculate center position for the loading animation
            loading_frame = loading_frames[current_frame]
            loading_rect = loading_frame.get_rect()
            loading_rect.center = (WIDTH // 2, HEIGHT // 2)
            
            screen.blit(loading_frames[current_frame], loading_rect)

        # Check if loading is complete
        if loading_progress >= 100:
            game_state = "playing"
            start_time = pygame.time.get_ticks()  # Reset the timer/score
    
    elif game_state == "playing":
        # Desenhar o fundo
        screen.blit(background, (0, 0))

        if not game_over:
            # Atualizar posição da galinha
            chicken_velocity += GRAVITY  # Slower gravity
            chicken_y += chicken_velocity

            # Movimento contínuo para os lados
            if keys_pressed.get(pygame.K_LEFT) or keys_pressed.get(pygame.K_a):
                chicken_x -= chicken_speed
                if not chicken_flipped:
                    chicken = pygame.transform.flip(chicken, True, False)  # Inverter horizontalmente
                    chicken_flipped = True
            if keys_pressed.get(pygame.K_RIGHT) or keys_pressed.get(pygame.K_d):
                chicken_x += chicken_speed
                if chicken_flipped:
                    chicken = pygame.transform.flip(chicken, True, False)  # Inverter horizontalmente
                    chicken_flipped = False

            # Limitar movimento da galinha para cima e baixo
            if chicken_y < 0:
                chicken_y = 0
                chicken_velocity = 0  # Impede que a galinha "salte" para fora da tela
            # Verifica se a galinha chegou ao fim da tela embaixo
            if chicken_y > HEIGHT - chicken.get_height():
                game_over = True

            # Lógica para soltar ovos
            current_time = pygame.time.get_ticks()
            if (keys[pygame.K_SPACE] or pygame.mouse.get_pressed()[0]) and (current_time - last_egg_time > egg_cooldown):
                chicken_velocity = JUMP_VELOCITY
                eggs.append([chicken_x + 15, chicken_y + 40])
                last_egg_time = current_time  # Atualiza o tempo do último ovo

            # Atualizar ovos
            for egg_pos in eggs:
                egg_pos[1] += egg_speed

            # Gerar pedras aleatoriamente
            elapsed_time = pygame.time.get_ticks()
            if elapsed_time - last_pedra_spawn > pedra_spawn_rate:
                pedras.append([random.randint(0, WIDTH - pedra.get_width()), 0])
                last_pedra_spawn = elapsed_time

            # Atualizar posição das pedras
            for pedra_pos in pedras:
                pedra_pos[1] += pedra_speed

            # Remover pedras que saíram da tela
            pedras = [pedra for pedra in pedras if pedra[1] < HEIGHT]

            # Verificar colisão com pedras
            for pedra_pos in pedras:
                if chicken_x < pedra_pos[0] + pedra.get_width() and chicken_x + chicken.get_width() > pedra_pos[0] and chicken_y < pedra_pos[1] + pedra.get_height() and chicken_y + chicken.get_height() > pedra_pos[1]:
                    chicken = meat  # Change chicken to meat image
                    game_over = True
                    transformation_time = pygame.time.get_ticks()  # Record the time of transformation
                    chicken_velocity = drop_speed  # Set the initial drop speed
                    is_bouncing = False  # Reset bounce flag

            # Gerenciar falcão
            if hawk_active:
                hawk_x -= hawk_speed
                if pygame.time.get_ticks() - hawk_timer > hawk_duration:
                    hawk_active = False
                    hawk_x = WIDTH
            else:
                if pygame.time.get_ticks() - hawk_timer > hawk_interval:
                    hawk_active = True
                    hawk_timer = pygame.time.get_ticks()
                    hawk_y = random.randint(50, HEIGHT - 150)

            # Verificar colisão com falcão
            if hawk_active and chicken_x < hawk_x + hawk.get_width() and chicken_x + chicken.get_width() > hawk_x and chicken_y < hawk_y + hawk.get_height() and chicken_y + chicken.get_height() > hawk_y:
                game_over = True

            # Desenhar falcão
            if hawk_active:
                screen.blit(hawk, (hawk_x, hawk_y))

            # Desenhar ovos
            for egg_pos in eggs:
                screen.blit(egg, (egg_pos[0], egg_pos[1]))

            # Desenhar pedras
            for pedra_pos in pedras:
                screen.blit(pedra, pedra_pos)

            # Desenhar galinha
            screen.blit(chicken, (chicken_x, chicken_y))

            # Limitar movimento da galinha para os lados
            if chicken_x < 0:
                chicken_x = 0
            if chicken_x > WIDTH - chicken.get_width():
                chicken_x = WIDTH - chicken.get_width()

            # Calcular pontuação
            elapsed_time = (pygame.time.get_ticks() - start_time) // 1000
            draw_text(f"Score: {elapsed_time}", 30, BLACK, 10, 10)
            draw_text(f"Rocks Hit: {rock_hit_score}", 30, BLACK, 10, 40)  # Add rock hit score display

            # Gerar magma blocks aleatoriamente
            elapsed_time = pygame.time.get_ticks()
            if elapsed_time - last_magma_spawn > magma_spawn_rate:
                magmas.append([random.randint(0, WIDTH - magma.get_width()), 0])
                last_magma_spawn = elapsed_time

            # Atualizar posição dos magma blocks
            for magma_pos in magmas:
                magma_pos[1] += magma_speed

            # Remover magma blocks que saíram da tela
            magmas = [m for m in magmas if m[1] < HEIGHT]

            # Verificar colisão com magma blocks
            for magma_pos in magmas:
                if (chicken_x < magma_pos[0] + magma.get_width() and 
                    chicken_x + chicken.get_width() > magma_pos[0] and 
                    chicken_y < magma_pos[1] + magma.get_height() and 
                    chicken_y + chicken.get_height() > magma_pos[1]):
                    game_over = True

            # Desenhar magma blocks
            for magma_pos in magmas:
                screen.blit(magma, magma_pos)

            # Atirar flecha quando pressionar Q
            current_time = pygame.time.get_ticks()
            if keys[pygame.K_q] and current_time - last_arrow_time > arrow_cooldown and not game_over:
                arrow_dict = {
                    'x': chicken_x + (chicken.get_width() - arrow.get_width()) // 2,
                    'y': chicken_y,
                    'rect': pygame.Rect(chicken_x, chicken_y, arrow.get_width(), arrow.get_height())
                }
                arrows.append(arrow_dict)
                last_arrow_time = current_time
                arrow_sound.play()  # Play arrow sound

            # Update and draw arrows
            arrows_to_remove = []
            for arrow_dict in arrows:
                arrow_dict['y'] -= arrow_speed
                arrow_dict['rect'].x = arrow_dict['x']
                arrow_dict['rect'].y = arrow_dict['y']
                
                # Check collision with rocks
                for pedra_pos in pedras[:]:
                    pedra_rect = pygame.Rect(pedra_pos[0], pedra_pos[1], pedra.get_width(), pedra.get_height())
                    if arrow_dict['rect'].colliderect(pedra_rect):
                        # Remove both the arrow and the rock and increase score
                        if arrow_dict not in arrows_to_remove:
                            arrows_to_remove.append(arrow_dict)
                        if pedra_pos in pedras:
                            pedras.remove(pedra_pos)
                            rock_hit_score += 3  # Increase score by 3 when rock is hit
                        break
                
                # Check collision with magma
                for magma_pos in magmas[:]:
                    magma_rect = pygame.Rect(magma_pos[0], magma_pos[1], magma.get_width(), magma.get_height())
                    if arrow_dict['rect'].colliderect(magma_rect):
                        # Remove the arrow and decrease score
                        if arrow_dict not in arrows_to_remove:
                            arrows_to_remove.append(arrow_dict)
                        if magma_pos in magmas:
                            magmas.remove(magma_pos)
                            rock_hit_score = max(0, rock_hit_score - 4)  # Decrease score by 4, but don't go below 0
                        break

                if arrow_dict['y'] < -arrow.get_height():
                    arrows_to_remove.append(arrow_dict)
                else:
                    screen.blit(arrow, (arrow_dict['x'], arrow_dict['y']))

            # Remove used arrows
            for arrow_dict in arrows_to_remove:
                if arrow_dict in arrows:
                    arrows.remove(arrow_dict)
                    

        else:
            current_time = pygame.time.get_ticks()
            if current_time - transformation_time < transformation_duration:
                # Display meat image for the duration
                screen.blit(meat, (chicken_x, chicken_y))
                
                # Move the chicken down with gravity
                chicken_velocity += gravity  # Apply gravity
                chicken_y += chicken_velocity  # Drop the chicken down
                
                # Check if the chicken has hit the bottom
                if chicken_y >= HEIGHT - meat.get_height():
                    chicken_y = HEIGHT - meat.get_height()  # Ensure it stays at the bottom
                    if not is_bouncing:  # If not already bouncing
                        is_bouncing = True  # Start bouncing
                        chicken_velocity = bounce_velocity  # Set bounce velocity

                # If bouncing, apply bounce effect
                if is_bouncing:
                    chicken_y += chicken_velocity  # Move up
                    chicken_velocity += gravity  # Apply gravity to bounce
                    if chicken_y >= HEIGHT - meat.get_height():  # If it hits the bottom again
                        chicken_y = HEIGHT - meat.get_height()  # Ensure it stays at the bottom
                        is_bouncing = False  # Stop bouncing

            else:
                # Reset the game state after the duration
                game_state = "menu"
                game_over = False
                chicken_x = WIDTH // 2 - 25
                chicken_y = HEIGHT // 2
                chicken_velocity = 0
                chicken = chicken_sprites[0]  # Reset chicken to the first sprite
                # Do not clear eggs, rocks, and magma blocks here
                hawk_x = WIDTH
                hawk_active = False
                pedra_speed = 2
                pedra_spawn_rate = 1000
                rock_hit_score = 0  # Reset rock hit score
                start_time = pygame.time.get_ticks()  # Reset the timer/score

    # Draw rocks and magma blocks even when game is over
    if game_over:
        for pedra_pos in pedras:
            screen.blit(pedra, pedra_pos)
        for magma_pos in magmas:
            screen.blit(magma, magma_pos)

    pygame.display.flip()
    clock.tick(FPS)
